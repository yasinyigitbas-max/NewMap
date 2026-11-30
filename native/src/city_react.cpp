// See city_react.h. The active ragdoll on the new bodies (30 Nov 2026, reports/RAGDOLL STUDY.md).
#ifdef TRAV_IN_GAME
#include "city_react.h"
#include "perf_marks.h"
#include <godot_cpp/classes/resource.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/classes/os.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#include <algorithm>
#include <cmath>

using namespace godot;

static inline vd::V3 v3(const Vector3 &v) { return vd::V3{ (float)v.x, (float)v.y, (float)v.z }; }
static inline Vector3 gv(const vd::V3 &v) { return Vector3(v.x, v.y, v.z); }
static inline float deg(float d) { return d * 0.01745329252f; }

static int mx_bone(Skeleton3D *sk, const char *n) {
	int b = sk->find_bone(String("mixamorig_") + n);
	if (b < 0) b = sk->find_bone(String("mixamorig:") + n);
	return b;
}

// ---------------------------------------------------------------------------------------------- the limits
// q: a part's turn against its parent's standing pose, in the person's frame (x left, y up, z forward). u: the
// part's own direction standing; f: the way its "forward" bend goes; s: its sideways. a: the bend toward f (deg),
// b: the bend toward s (deg), tw: the twist about u (deg). Returns q itself when it is inside every range (nothing is
// changed that does not have to be), else the nearest turn inside them.
static Quaternion clamp_st(const Quaternion &q, const Vector3 &u, const Vector3 &f, const Vector3 &s,
		float a_lo, float a_hi, float b_lo, float b_hi, float tw_lo, float tw_hi, bool *r_clamped = nullptr) {
	const Vector3 d = q.xform(u);
	const float x = std::min(std::max((float)d.dot(s), -1.0f), 1.0f), y = (float)d.dot(u), z = (float)d.dot(f);
	const float be = std::asin(x), al = std::atan2(z, y);
	const Quaternion sw0 = (u.dot(d) > -0.9999f) ? Quaternion(u, d.normalized()) : Quaternion(f, (real_t)Math_PI);
	const Quaternion tw = sw0.inverse() * q;
	float th = 2.0f * std::atan2((float)Vector3(tw.x, tw.y, tw.z).dot(u), (float)tw.w);
	if (th > (float)Math_PI) th -= 2.0f * (float)Math_PI;
	if (th < -(float)Math_PI) th += 2.0f * (float)Math_PI;
	const float alc = std::min(std::max(al, deg(a_lo)), deg(a_hi)), bec = std::min(std::max(be, deg(b_lo)), deg(b_hi)), thc = std::min(std::max(th, deg(tw_lo)), deg(tw_hi));
	if (alc == al && bec == be && thc == th) { if (r_clamped) *r_clamped = false; return q; }
	if (r_clamped) *r_clamped = true;
	const Vector3 dc = (s * std::sin(bec) + (u * std::cos(alc) + f * std::sin(alc)) * std::cos(bec)).normalized();
	const Quaternion sw = (u.dot(dc) > -0.9999f) ? Quaternion(u, dc) : Quaternion(f, (real_t)Math_PI);
	return (sw * Quaternion(u, thc)).normalized();
}

// a hinge: only the turn about its axis is kept, held to [lo, hi] degrees
static Quaternion clamp_hinge(const Quaternion &q, const Vector3 &axis, float lo, float hi) {
	float th = 2.0f * std::atan2((float)Vector3(q.x, q.y, q.z).dot(axis), (float)q.w);
	if (th > (float)Math_PI) th -= 2.0f * (float)Math_PI;
	if (th < -(float)Math_PI) th += 2.0f * (float)Math_PI;
	return Quaternion(axis, std::min(std::max(th, deg(lo)), deg(hi)));
}

// the turn that takes the frame (d0, a0) to the frame (d, a): d the bone's direction, a its hinge axis (both unit,
// perpendicular)
static Basis frame_turn(const Vector3 &d0, const Vector3 &a0, const Vector3 &d, const Vector3 &a) {
	Basis F0, F;
	F0.set_column(0, a0); F0.set_column(1, d0); F0.set_column(2, a0.cross(d0));
	F.set_column(0, a); F.set_column(1, d); F.set_column(2, a.cross(d));
	return F * F0.transposed();
}

// ---------------------------------------------------------------------------------------------- ReactBody
bool ReactBody::map(Node3D *p_body, Skeleton3D *p_sk, float p_skill) {
	ok = false;
	body = p_body; sk = p_sk;
	if (!body || !sk) return false;
	const char *need[] = { "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand",
		"RightShoulder", "RightArm", "RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot" };
	for (const char *n : need) if (mx_bone(sk, n) < 0) return false;
	const int nn = sk->get_bone_count();
	const Transform3D W = sk->get_global_transform();
	scale = (float)W.basis.get_scale().y;
	auto wrest = [&](int b) { return W.xform(sk->get_bone_global_rest(b).origin); };
	hips = mx_bone(sk, "Hips");
	const char *side[2] = { "Left", "Right" };
	for (int s = 0; s < 2; s++) {
		b_upleg[s] = mx_bone(sk, (String(side[s]) + "UpLeg").utf8().get_data());
		b_leg[s] = mx_bone(sk, (String(side[s]) + "Leg").utf8().get_data());
		b_foot[s] = mx_bone(sk, (String(side[s]) + "Foot").utf8().get_data());
		b_toe[s] = mx_bone(sk, (String(side[s]) + "ToeBase").utf8().get_data());
		b_arm[s] = mx_bone(sk, (String(side[s]) + "Arm").utf8().get_data());
		b_fore[s] = mx_bone(sk, (String(side[s]) + "ForeArm").utf8().get_data());
		b_hand[s] = mx_bone(sk, (String(side[s]) + "Hand").utf8().get_data());
	}
	// the person's frame at rest: x to his left (from the right hip to the left), y up, z forward; the origin on the
	// ground under the hips (the ground: the lowest point of his toes standing)
	Vector3 left = wrest(b_upleg[0]) - wrest(b_upleg[1]); left.y = 0;
	if (left.length() < 1e-4f) return false;
	left.normalize();
	const Vector3 up(0, 1, 0), fwd = left.cross(up).normalized();
	float ground = 1e9f;
	for (int s = 0; s < 2; s++) {
		const int te = mx_bone(sk, (String(side[s]) + "Toe_End").utf8().get_data());
		ground = std::min(ground, (float)wrest(te >= 0 ? te : (b_toe[s] >= 0 ? b_toe[s] : b_foot[s])).y);
	}
	const Vector3 hw = wrest(hips);
	Transform3D C;
	C.basis.set_column(0, left); C.basis.set_column(1, up); C.basis.set_column(2, fwd);
	C.origin = Vector3(hw.x, ground, hw.z);
	const Transform3D Ci = C.affine_inverse();
	const Basis Ct = C.basis.transposed();
	rest_c.assign((size_t)nn, Basis()); restp_c.assign((size_t)nn, Vector3());
	for (int b = 0; b < nn; b++) {
		const Transform3D g = sk->get_bone_global_rest(b);
		rest_c[(size_t)b] = Ct * (W.basis * g.basis).orthonormalized();
		restp_c[(size_t)b] = Ci.xform(W.xform(g.origin));
	}
	auto rp = [&](const char *n) { return v3(restp_c[(size_t)mx_bone(sk, n)]); };
	pb::Rest R;
	// the balancing body's pelvis on the hip joints' line: it holds its pelvis 3 cm over the hip joints and calls a person
	// settled under 8.6 degrees of lean (ped_body.cpp, made on the old skeleton, whose pelvis bone is level with its
	// hips). The mixamo Hips bone stands 8.5 cm higher and 5 cm behind them: built from it, the body sank 9 cm, leaned 9
	// degrees standing still and was never settled (scratch replay, 30 Nov). The bones are still written from the real
	// Hips bone (restp_c), only the body's own part moved.
	R.pelvis = (rp("LeftUpLeg") + rp("RightUpLeg")) * 0.5f; R.pelvis.x = 0.0f; R.waist = rp("Spine1"); R.neck = rp("Neck"); R.head = rp("Head");
	{ const int ht = mx_bone(sk, "HeadTop_End"); R.head_top = ht >= 0 ? (float)restp_c[(size_t)ht].y : R.head.y + 0.19f * scale; }
	for (int s = 0; s < 2; s++) {
		R.shoulder[s] = v3(restp_c[(size_t)b_arm[s]]); R.elbow[s] = v3(restp_c[(size_t)b_fore[s]]); R.wrist[s] = v3(restp_c[(size_t)b_hand[s]]);
		R.hip[s] = v3(restp_c[(size_t)b_upleg[s]]); R.knee[s] = v3(restp_c[(size_t)b_leg[s]]); R.ankle[s] = v3(restp_c[(size_t)b_foot[s]]);
		leg1[s] = (float)(restp_c[(size_t)b_leg[s]] - restp_c[(size_t)b_upleg[s]]).length();
		leg2[s] = (float)(restp_c[(size_t)b_foot[s]] - restp_c[(size_t)b_leg[s]]).length();
	}
	{
		const int te = mx_bone(sk, "LeftToe_End");
		R.toe = te >= 0 ? std::max(0.08f, (float)(restp_c[(size_t)te].z - restp_c[(size_t)b_foot[0]].z)) : 0.17f * scale;
		R.heel = 0.06f * (R.head_top / 1.77f);
	}
	// his mass: 72 kg at the balancing body's 1.77 m, as the square of his height (NOT in the study: mine)
	R.mass = 72.0f * (R.head_top / 1.77f) * (R.head_top / 1.77f);
	P.build(R);
	P.skill = p_skill;
	for (int i = 0; i < pb::NB; i++) c_rest[i] = gv(P.c_rest[i]);
	drive_bone[pb::B_PELVIS] = hips; drive_bone[pb::B_CHEST] = mx_bone(sk, "Spine2"); drive_bone[pb::B_HEAD] = mx_bone(sk, "Head");
	drive_bone[pb::B_UARM_L] = b_arm[0]; drive_bone[pb::B_FARM_L] = b_fore[0]; drive_bone[pb::B_UARM_R] = b_arm[1]; drive_bone[pb::B_FARM_R] = b_fore[1];
	drive_bone[pb::B_THIGH_L] = b_upleg[0]; drive_bone[pb::B_CALF_L] = b_leg[0]; drive_bone[pb::B_FOOT_L] = b_foot[0];
	drive_bone[pb::B_THIGH_R] = b_upleg[1]; drive_bone[pb::B_CALF_R] = b_leg[1]; drive_bone[pb::B_FOOT_R] = b_foot[1];
	// the bones written: each by a part, or between two (the spine's three, the neck), parents before children
	writes.clear();
	auto add = [&](const char *n, int a, int b, float f) { const int bi = mx_bone(sk, n); if (bi >= 0) writes.push_back(Wr{ bi, a, b, f }); };
	add("Hips", pb::B_PELVIS, pb::B_PELVIS, 0.0f);
	add("Spine", pb::B_PELVIS, pb::B_CHEST, 0.33f); add("Spine1", pb::B_PELVIS, pb::B_CHEST, 0.67f); add("Spine2", pb::B_CHEST, pb::B_CHEST, 0.0f);
	add("Neck", pb::B_CHEST, pb::B_HEAD, 0.5f); add("Head", pb::B_HEAD, pb::B_HEAD, 0.0f);
	add("LeftShoulder", pb::B_CHEST, pb::B_CHEST, 0.0f); add("LeftArm", pb::B_UARM_L, pb::B_UARM_L, 0.0f); add("LeftForeArm", pb::B_FARM_L, pb::B_FARM_L, 0.0f); add("LeftHand", pb::B_FARM_L, pb::B_FARM_L, 0.0f);
	add("RightShoulder", pb::B_CHEST, pb::B_CHEST, 0.0f); add("RightArm", pb::B_UARM_R, pb::B_UARM_R, 0.0f); add("RightForeArm", pb::B_FARM_R, pb::B_FARM_R, 0.0f); add("RightHand", pb::B_FARM_R, pb::B_FARM_R, 0.0f);
	add("LeftUpLeg", pb::B_THIGH_L, pb::B_THIGH_L, 0.0f); add("LeftLeg", pb::B_CALF_L, pb::B_CALF_L, 0.0f); add("LeftFoot", pb::B_FOOT_L, pb::B_FOOT_L, 0.0f); add("LeftToeBase", pb::B_FOOT_L, pb::B_FOOT_L, 0.0f);
	add("RightUpLeg", pb::B_THIGH_R, pb::B_THIGH_R, 0.0f); add("RightLeg", pb::B_CALF_R, pb::B_CALF_R, 0.0f); add("RightFoot", pb::B_FOOT_R, pb::B_FOOT_R, 0.0f); add("RightToeBase", pb::B_FOOT_R, pb::B_FOOT_R, 0.0f);
	ok = true;
	return true;
}

bool ReactBody::is_leg(int b) const {
	for (int s = 0; s < 2; s++) if (b == b_upleg[s] || b == b_leg[s] || b == b_foot[s] || b == b_toe[s]) return true;
	return false;
}

void ReactBody::age(float p_dt) {
	t += p_dt; last_dt = p_dt;
	if (off_w > 0.0f) off_w = std::max(0.0f, off_w - p_dt / OFF_LEN);
}

Quaternion ReactBody::part_q(int i) const { const vd::Q &q = P.b[i].q; return Quaternion(q.x, q.y, q.z, q.w).normalized(); }
Vector3 ReactBody::part_x(int i) const { return gv(P.b[i].x) + O; }
Vector3 ReactBody::pelvis() const { return gv(P.b[pb::B_PELVIS].x) + O; }

void ReactBody::take_over(const Vector3 &p_vel, float p_ground) {
	if (!ok) return;
	const Transform3D W = sk->get_global_transform();
	{ const Vector3 hw = W.xform(sk->get_bone_global_pose(hips).origin); O = Vector3(hw.x, p_ground, hw.z); }
	P.gn = vd::V3{ 0, 1, 0 }; P.gd = 0.0f;
	vd::V3 px[pb::NB], pv[pb::NB]; vd::Q pq[pb::NB];
	Vector3 before[pb::NB];
	for (int i = 0; i < pb::NB; i++) {
		const int b = drive_bone[i];
		const Transform3D now = W * sk->get_bone_global_pose(b);
		const Basis Rb = now.basis.orthonormalized() * rest_c[(size_t)b].inverse();
		const Quaternion q = Rb.get_rotation_quaternion();
		const Vector3 x = now.origin + Rb.xform(c_rest[i] - restp_c[(size_t)b]);
		px[i] = v3(x - O); pq[i] = vd::Q{ (float)q.x, (float)q.y, (float)q.z, (float)q.w }; pv[i] = v3(p_vel);
		before[i] = now.origin;
	}
	// his heading: the pelvis's forward as the pose has it (not the balancing body's last one: that was read here before,
	// 0 for every take-over, and his feet and knees faced the wrong way)
	const Vector3 f = Quaternion(pq[pb::B_PELVIS].x, pq[pb::B_PELVIS].y, pq[pb::B_PELVIS].z, pq[pb::B_PELVIS].w).normalized().xform(Vector3(0, 0, 1));
	if (OS::get_singleton()->get_environment("REACT_DUMP") != "") {
		String o = "REACT_DUMP gd " + String::num(P.gd, 6) + " yaw " + String::num(std::atan2(f.x, f.z), 6);
		for (int i = 0; i < pb::NB; i++) o += vformat(" | %d %f %f %f %f %f %f %f", i, px[i].x, px[i].y, px[i].z, pq[i].x, pq[i].y, pq[i].z, pq[i].w);
		UtilityFunctions::print(o);
	}
	P.start_pose(px, pq, pv, (float)std::atan2(f.x, f.z));
	t = 0.0f; planted_slide = 0.0f; foot_was_on[0] = foot_was_on[1] = false;
	took_g.resize(writes.size());
	for (size_t wi = 0; wi < writes.size(); wi++) took_g[wi] = sk->get_bone_global_pose(writes[wi].bone).basis.orthonormalized();
	want_off = true; off_w = 0.0f; pel_r = 0.0f; pel_y = 0.0f; pel_p = 0.0f; last_dt = 0.0f; hip_ease0 = 0.0f;
	write();
	jump_at_start = 0.0f;
	const Transform3D W2 = sk->get_global_transform();
	for (int i = 0; i < pb::B_THIGH_L; i++) jump_at_start = std::max(jump_at_start, (float)(W2 * sk->get_bone_global_pose(drive_bone[i])).origin.distance_to(before[i]));
}

void ReactBody::write() {
	if (!ok) return;
	const Transform3D W = sk->get_global_transform();
	const Basis Wr_inv = W.basis.orthonormalized().inverse();
	const Vector3 X(1, 0, 0), Y(0, 1, 0), Z(0, 0, 1);
	Quaternion Q[pb::NB];
	for (int i = 0; i < pb::NB; i++) Q[i] = part_q(i);
	// the trunk and the head, held to the spine's and the neck's limits
	Q[pb::B_CHEST] = Q[pb::B_PELVIS] * clamp_st(Q[pb::B_PELVIS].inverse() * Q[pb::B_CHEST], Y, Z, X, -rl::SPINE_BACK, rl::SPINE_FWD, -rl::SPINE_SIDE, rl::SPINE_SIDE, -rl::SPINE_TURN, rl::SPINE_TURN);
	Q[pb::B_HEAD] = Q[pb::B_CHEST] * clamp_st(Q[pb::B_CHEST].inverse() * Q[pb::B_HEAD], Y, Z, X, -rl::NECK_BACK, rl::NECK_FWD, -rl::NECK_SIDE, rl::NECK_SIDE, -rl::NECK_TURN, rl::NECK_TURN);
	// the arms: the shoulder's raise, the elbow a hinge (the balancing body's own elbow axis: the forearm bends forward)
	for (int s = 0; s < 2; s++) {
		const int ua = s == 0 ? pb::B_UARM_L : pb::B_UARM_R, fa = s == 0 ? pb::B_FARM_L : pb::B_FARM_R;
		const Vector3 du = (restp_c[(size_t)b_fore[s]] - restp_c[(size_t)b_arm[s]]).normalized();
		Quaternion rel = Q[pb::B_CHEST].inverse() * Q[ua];
		const Vector3 d = rel.xform(du);
		const float from_down = std::acos(std::min(std::max((float)-d.y, -1.0f), 1.0f));
		if (from_down > deg(rl::ARM_RAISE)) {
			const Vector3 ax = d.cross(Vector3(0, -1, 0));
			if (ax.length() > 1e-5f) rel = Quaternion(ax.normalized(), from_down - deg(rl::ARM_RAISE)) * rel;
		}
		Q[ua] = Q[pb::B_CHEST] * rel;
		const Vector3 ea = du.cross(Z).normalized();
		Q[fa] = Q[ua] * clamp_hinge(Q[ua].inverse() * Q[fa], ea, 0.0f, rl::ELBOW_MAX);
	}
	// STANDING, the drawn pelvis turns a little (roll, yaw and tilt, up to PEL_MOST each) where that keeps both hips inside
	// the study's limits: the balancing body's own pelvis knows no hip limit, and held there a planted foot left its place
	// (a wide side step crossed one leg past 30 degrees; mid-stride the rear leg stood 20-26 degrees back, the walk
	// clip's own, against the study's 17). A hill-climb, 7 tries a tick, at most PEL_STEP a tick (no jump). At the take-
	// over the hips' limits start as wide as the clip's pose already was and close to the study's over HIP_EASE s.
	const float ease = hip_ease0 > 0.0f ? std::max(0.0f, hip_ease0 * (1.0f - t / HIP_EASE)) : 0.0f;
	auto over = [&](const Quaternion &qp) -> float {
		const Vector3 hw = part_x(pb::B_PELVIS) + qp.xform(restp_c[(size_t)hips] - c_rest[pb::B_PELVIS]);
		const Quaternion pin = qp.inverse();
		float o = 0.0f;
		for (int s = 0; s < 2; s++) {
			const float l1 = leg1[s], l2 = leg2[s];
			const Vector3 H = hw + qp.xform(restp_c[(size_t)b_upleg[s]] - restp_c[(size_t)hips]);
			const Vector3 A = foot_w(s) + Vector3(0, (float)restp_c[(size_t)b_foot[s]].y, 0);
			Vector3 ha = A - H; float dist = (float)ha.length();
			if (dist < 1e-4f) continue;
			const Vector3 dir = ha / dist;
			dist = std::min(dist, (l1 + l2) * 0.9995f);
			Vector3 pole = Vector3(std::sin(P.heading), 0, std::cos(P.heading)); pole -= dir * (float)pole.dot(dir);
			if (pole.length() < 1e-3f) continue;
			pole.normalize();
			const float ca1 = std::min(std::max((l1 * l1 + dist * dist - l2 * l2) / (2.0f * l1 * dist), -1.0f), 1.0f);
			const Vector3 d = pin.xform((dir * ca1 + pole * std::sqrt(std::max(1.0f - ca1 * ca1, 0.0f))).normalized());
			const float be = std::asin(std::min(std::max((float)d.x, -1.0f), 1.0f)) * (s == 0 ? 1.0f : -1.0f), al = std::atan2((float)d.z, (float)-d.y);
			o += std::max(0.0f, -deg(rl::HIP_CROSS) - be) + std::max(0.0f, be - deg(rl::HIP_SPREAD)) + std::max(0.0f, -deg(rl::HIP_EXT) - al) + std::max(0.0f, al - deg(rl::HIP_FLEX));
		}
		return o;
	};
	if (P.state == pb::ST_BALANCE) {
		const Quaternion q0 = Q[pb::B_PELVIS];
		const Vector3 fw = q0.xform(Z), upv = q0.xform(Y), lf = q0.xform(X);
		auto turned = [&](float r, float y, float p) { return (Quaternion(upv, y) * Quaternion(fw, r) * Quaternion(lf, p) * q0).normalized(); };
		if (want_off) hip_ease0 = 0.0f;
		float a[3] = { pel_r, pel_y, pel_p };
		float best = over(turned(a[0], a[1], a[2]));
		if (want_off) { hip_ease0 = best; }   // (the take-over: as wide as the clip's pose already was, rad summed)
		const float st = deg(PEL_STEP), most = deg(PEL_MOST);
		int bk = -1; float bv = 0.0f;
		for (int k = 0; k < 3; k++) for (int sg = -1; sg <= 1; sg += 2) {
			float b2[3] = { a[0], a[1], a[2] };
			b2[k] = std::min(std::max(b2[k] + st * (float)sg, -most), most);
			const float o = over(turned(b2[0], b2[1], b2[2]));
			// better, or as good and nearer to no turn at all
			if (o < best - 1e-5f || (o <= best + 1e-5f && std::fabs(b2[k]) < std::fabs(a[k]) - 1e-6f && bk < 0)) { best = o; bk = k; bv = b2[k]; }
		}
		if (bk >= 0) a[bk] = bv;
		pel_r = a[0]; pel_y = a[1]; pel_p = a[2];
		if (pel_r != 0.0f || pel_y != 0.0f || pel_p != 0.0f) Q[pb::B_PELVIS] = turned(pel_r, pel_y, pel_p);
	} else { pel_r = 0.0f; pel_y = 0.0f; pel_p = 0.0f; }
	// the hips' place: as the pelvis has it
	const Vector3 hipsW = part_x(pb::B_PELVIS) + Q[pb::B_PELVIS].xform(restp_c[(size_t)hips] - c_rest[pb::B_PELVIS]);
	// the legs, solved: hip to ankle with this skeleton's own bone lengths, the knee a hinge in the plane the balancing
	// body's knee gives, bent 0 to KNEE_MAX; the hip held to its limits
	for (int s = 0; s < 2; s++) {
		const int th = s == 0 ? pb::B_THIGH_L : pb::B_THIGH_R, ca = s == 0 ? pb::B_CALF_L : pb::B_CALF_R, fo = s == 0 ? pb::B_FOOT_L : pb::B_FOOT_R;
		const float l1 = leg1[s], l2 = leg2[s];
		const Vector3 H = hipsW + Q[pb::B_PELVIS].xform(restp_c[(size_t)b_upleg[s]] - restp_c[(size_t)hips]);
		Vector3 A;
		if (P.state == pb::ST_BALANCE) A = foot_w(s) + Vector3(0, (float)restp_c[(size_t)b_foot[s]].y, 0);
		else A = part_x(ca) + part_q(ca).xform(restp_c[(size_t)b_foot[s]] - c_rest[ca]);
		const Vector3 Kpb = part_x(th) + part_q(th).xform(restp_c[(size_t)b_leg[s]] - c_rest[th]);
		// standing, a planted foot the leg cannot reach (the balancing body stands its hips at the very end of the reach, and
		// a foot taken over mid-swing is set down on the ground under it) is drawn straight above its place, lifted by
		// what is short, never pulled toward the hip: it does not slide (it was dragged 2-10 cm a tick, 30 Nov)
		if (P.state == pb::ST_BALANCE) {
			const float reach = (l1 + l2) * 0.999f;
			const Vector3 v = A - H; const float hz2 = (float)(v.x * v.x + v.z * v.z);
			if (v.length() > reach && hz2 < reach * reach) A.y = H.y - std::sqrt(reach * reach - hz2);
		}
		Vector3 ha = A - H;
		float dist = (float)ha.length();
		const Vector3 dir = dist > 1e-5f ? ha / dist : Q[pb::B_PELVIS].xform(Vector3(0, -1, 0));
		// the reach: never quite straight (the study: "never let the target be further than the limb's length minus a
		// small margin"), never folded past KNEE_MAX
		const float dmax = (l1 + l2) * 0.9995f;
		const float dmin = std::sqrt(std::max(l1 * l1 + l2 * l2 - 2.0f * l1 * l2 * std::cos(deg(180.0f - rl::KNEE_MAX)), 1e-6f));
		dist = std::min(std::max(dist, dmin), dmax);
		// the knee's side: standing, his heading's forward (as the balancing body places its own knees: ped_body.cpp
		// pose_legs); falling, the front of the balancing body's thigh (its knee is a hinge on the thigh). Off the line
		// hip-ankle. (Not the balancing body's knee's place: on a nearly straight leg that is a few millimetres off the
		// line, any way, and the knee folded sideways or backwards.)
		(void)Kpb;
		Vector3 pole = P.state == pb::ST_BALANCE ? Vector3(std::sin(P.heading), 0, std::cos(P.heading)) : part_q(th).xform(Z);
		pole -= dir * (float)pole.dot(dir);
		if (pole.length() < 0.2f) { pole = Q[pb::B_PELVIS].xform(Z); pole -= dir * (float)pole.dot(dir); }
		if (pole.length() < 1e-3f) pole = Q[pb::B_PELVIS].xform(Z);
		pole.normalize();
		const float ca1 = std::min(std::max((l1 * l1 + dist * dist - l2 * l2) / (2.0f * l1 * dist), -1.0f), 1.0f);
		Vector3 dt = (dir * ca1 + pole * std::sqrt(std::max(1.0f - ca1 * ca1, 0.0f))).normalized();
		// the knee's bend: what the reach needs (the inside angle at the knee from the two bone lengths), 0..KNEE_MAX
		const float cg = std::min(std::max((l1 * l1 + l2 * l2 - dist * dist) / (2.0f * l1 * l2), -1.0f), 1.0f);
		const float bend = std::min(std::max((float)Math_PI - std::acos(cg), 0.0f), deg(rl::KNEE_MAX));
		// the hip's limits, on the thigh against the pelvis (bend forward toward z, spread toward his own side). Held there,
		// the knee keeps its bend in its own plane (the foot then is where that leg reaches)
		{
			const Quaternion pin = Q[pb::B_PELVIS].inverse();
			const Vector3 d = pin.xform(dt);
			const float x = std::min(std::max((float)d.x, -1.0f), 1.0f);
			const float be = std::asin(x), al = std::atan2((float)d.z, (float)-d.y);
			const float out = s == 0 ? 1.0f : -1.0f;   // his own side: +x for the left leg
			const float b_lo = (out > 0 ? -deg(rl::HIP_CROSS) : -deg(rl::HIP_SPREAD)) - ease, b_hi = (out > 0 ? deg(rl::HIP_SPREAD) : deg(rl::HIP_CROSS)) + ease;
			const float alc = std::min(std::max(al, -deg(rl::HIP_EXT) - ease), deg(rl::HIP_FLEX) + ease), bec = std::min(std::max(be, b_lo), b_hi);
			// (a planted foot wins: standing on it, the hip is not held, the pelvis's turn above brings it back inside; held,
			// the foot slid 2-11 cm a tick. Nor is a hip held where that puts the foot into the ground. Told in the report.)
			const bool planted = P.state == pb::ST_BALANCE && P.foot[s].planted;
			if (!planted && (alc != al || bec != be)) {
				const Vector3 dtc = Q[pb::B_PELVIS].xform(Vector3(std::sin(bec), -std::cos(bec) * std::cos(alc), std::cos(bec) * std::sin(alc))).normalized();
				// where the ankle would be with the hip held (the knee's bend kept)
				Vector3 pf2 = pole - dtc * (float)pole.dot(dtc); if (pf2.length() < 1e-3f) pf2 = Q[pb::B_PELVIS].xform(Z);
				const Vector3 ax2 = pf2.normalized().cross(dtc).normalized();
				const Vector3 a2 = H + dtc * l1 + Quaternion(ax2, bend).xform(dtc) * l2;
				if (a2.y > ground_w() + 0.05f) dt = dtc; else hip_kept_ground++;
			}
		}
		// the hinge axis: across the leg's plane, from the knee's front and the thigh (front x thigh: his left when he
		// stands); the shin is the thigh turned about it by the bend
		Vector3 pf = pole - dt * (float)pole.dot(dt);
		if (pf.length() < 1e-3f) { pf = Q[pb::B_PELVIS].xform(Z); pf -= dt * (float)pf.dot(dt); }
		pf.normalize();
		const Vector3 ax = pf.cross(dt).normalized();
		const Vector3 dc = Quaternion(ax, bend).xform(dt);
		ik_end[s] = H + dt * l1 + dc * l2; ik_want[s] = A;
		const Vector3 d0 = (restp_c[(size_t)b_leg[s]] - restp_c[(size_t)b_upleg[s]]).normalized();
		const Vector3 c0 = (restp_c[(size_t)b_foot[s]] - restp_c[(size_t)b_leg[s]]).normalized();
		const Vector3 a0t = (X - d0 * (float)X.dot(d0)).normalized(), a0c = (X - c0 * (float)X.dot(c0)).normalized();
		Q[th] = frame_turn(d0, a0t, dt, ax).get_rotation_quaternion();
		Q[ca] = frame_turn(c0, a0c, dc, ax).get_rotation_quaternion();
		// the foot: its own turn, held to the ankle's limits against the shin (toes up / down, tilt in / out)
		{
			const Quaternion rel = Q[ca].inverse() * Q[fo];
			const float out = s == 0 ? 1.0f : -1.0f;
			// forward toward z; the down bend (toes down) toward -y; the tilt: the outer edge up (+ for the left foot about +z)
			// (held 4 degrees inside toes up, 2 down: the foot's own tilt and turn add to the angle between the shin and the foot;
			// the test measures that angle. NOT in the study: mine)
			const Quaternion c = clamp_st(rel, Z, Vector3(0, -1, 0), X, -(rl::ANKLE_UP - 4.0f), rl::ANKLE_DOWN - 2.0f, -6.0f, 6.0f,
					out > 0 ? -rl::ANKLE_IN : -rl::ANKLE_OUT, out > 0 ? rl::ANKLE_OUT : rl::ANKLE_IN);
			Q[fo] = Q[ca] * c;
			// and the angle between the shin and the foot itself (ankle to toe) against the same standing: toes up at most
			// ANKLE_UP - 1. (The foot points a little outward of the knee's plane: in a deep crouch the turn above read
			// 2-3 degrees less than this angle.) The foot is turned down about the knee's axis by what is over.
			if (b_toe[s] >= 0) {
				const Vector3 f0 = (restp_c[(size_t)b_toe[s]] - restp_c[(size_t)b_foot[s]]).normalized();
				const float a_rest = c0.angle_to(f0);
				for (int it = 0; it < 2; it++) {
					const Vector3 fn = Q[fo].xform(f0);
					const float over = (a_rest - (float)dc.angle_to(fn)) - deg(rl::ANKLE_UP - 1.0f);
					if (over <= 0.0f) break;
					// toes down: the turn about the knee's axis that opens the angle between the shin and the foot
					const float sgn = (float)dc.cross(fn).dot(ax) >= 0.0f ? 1.0f : -1.0f;
					Q[fo] = (Quaternion(ax, sgn * over) * Q[fo]).normalized();
				}
			}
		}
	}
	// write: each bone's turn in the skeleton's frame, then against its parent's
	const int nn = sk->get_bone_count();
	static thread_local std::vector<Basis> G;
	static thread_local std::vector<char> set;
	G.resize((size_t)nn); set.assign((size_t)nn, 0);
	const float keep = off_w > 0.0f ? off_w : 0.0f;
	for (size_t wi = 0; wi < writes.size(); wi++) {
		const Wr &w = writes[wi];
		Quaternion q = w.a == w.b ? Q[w.a] : Q[w.a].slerp(Q[w.b], w.f);
		// (the take-over) the clip's own share of the turns between the parts (its spine's three, its neck, the collar
		// bones, the forearm's twist) kept at first and let go over OFF_LEN: else the upper body jumped 4-7 cm
		if (keep > 0.0f && wi < off.size() && w.bone != hips && !is_leg(w.bone)) q = Quaternion().slerp(off[wi], keep) * q;
		const Basis g = Wr_inv * (Basis(q) * rest_c[(size_t)w.bone]);
		const int par = sk->get_bone_parent(w.bone);
		const Basis gp = par < 0 ? Basis() : (set[(size_t)par] ? G[(size_t)par] : sk->get_bone_global_pose(par).basis.orthonormalized());
		G[(size_t)w.bone] = g; set[(size_t)w.bone] = 1;
		sk->set_bone_pose_rotation(w.bone, (gp.inverse() * g).orthonormalized().get_rotation_quaternion());
		if (w.bone == hips) {
			const Vector3 p = W.affine_inverse().xform(hipsW);
			const Transform3D pg = par < 0 ? Transform3D() : sk->get_bone_global_pose(par);
			sk->set_bone_pose_position(w.bone, pg.affine_inverse().xform(p));
		} else sk->set_bone_pose_position(w.bone, sk->get_bone_rest(w.bone).origin);
	}
	if (want_off) {
		// the first write of a take-over: what each upper bone's turn is short of the pose it took over from
		want_off = false;
		off.assign(writes.size(), Quaternion());
		for (size_t wi = 0; wi < writes.size(); wi++) {
			const Wr &w = writes[wi];
			if (w.bone == hips || is_leg(w.bone)) continue;
			const Quaternion q = w.a == w.b ? Q[w.a] : Q[w.a].slerp(Q[w.b], w.f);
			const Quaternion was = (Basis(W.basis.orthonormalized()) * took_g[wi] * rest_c[(size_t)w.bone].inverse()).get_rotation_quaternion();
			off[wi] = (was * q.inverse()).normalized();
		}
		off_w = 1.0f;
		return write();
	}
	// (told) how far a planted foot moved since the last write, as DRAWN (the foot bone, not the balancing body's foot):
	// must be ~0
	slide_now = 0.0f;
	if (P.state == pb::ST_BALANCE) {
		for (int s = 0; s < 2; s++) {
			const Vector3 fp = W.xform(sk->get_bone_global_pose(b_foot[s]).origin);
			dbg_ik = std::max(dbg_ik, P.foot[s].planted ? (float)Vector3(ik_end[s].x - ik_want[s].x, 0, ik_end[s].z - ik_want[s].z).length() : 0.0f);
			dbg_draw = std::max(dbg_draw, P.foot[s].planted ? (float)Vector3(fp.x - ik_end[s].x, 0, fp.z - ik_end[s].z).length() : 0.0f);
			if (P.foot[s].planted && foot_was_on[s]) { const float sl = (float)Vector3(fp.x - foot_was[s].x, 0, fp.z - foot_was[s].z).length(); planted_slide = std::max(planted_slide, sl); if (sl > slide_now) { slide_now = sl; slide_foot = s; } }
			foot_was[s] = fp; foot_was_on[s] = P.foot[s].planted;
		}
	} else foot_was_on[0] = foot_was_on[1] = false;
}

// ---------------------------------------------------------------------------------------------- ReactMod
void ReactMod::bind_bones(Skeleton3D *sk) {
	b_spine[0] = mx_bone(sk, "Spine"); b_spine[1] = mx_bone(sk, "Spine1"); b_spine[2] = mx_bone(sk, "Spine2");
	b_neck = mx_bone(sk, "Neck"); b_head = mx_bone(sk, "Head");
	from_hips_bone = mx_bone(sk, "Hips");
}

void ReactMod::snap(Skeleton3D *sk) {
	const int nn = sk->get_bone_count();
	from_rot.resize((size_t)nn);
	for (int b = 0; b < nn; b++) from_rot[(size_t)b] = sk->get_bone_pose_rotation(b);
	if (from_hips_bone >= 0) from_hips = sk->get_bone_pose_position(from_hips_bone);
}

static void turn_global(Skeleton3D *sk, int b, const Quaternion &r) {
	if (b < 0) return;
	const Basis g = sk->get_bone_global_pose(b).basis.orthonormalized();
	const int par = sk->get_bone_parent(b);
	const Basis gp = par < 0 ? Basis() : sk->get_bone_global_pose(par).basis.orthonormalized();
	sk->set_bone_pose_rotation(b, (gp.inverse() * Basis(r) * g).orthonormalized().get_rotation_quaternion());
}

void ReactMod::_process_modification_with_delta(double p_delta) {
	Skeleton3D *sk = get_skeleton();
	if (!sk || !busy()) return;
	pm::Scope _pm(pm::REACT_MOD);
	if (blend_w > 0.0f && (int)from_rot.size() == sk->get_bone_count()) {
		const float k = 1.0f - std::min(blend_w, 1.0f);
		for (int b = 0; b < (int)from_rot.size(); b++) sk->set_bone_pose_rotation(b, from_rot[(size_t)b].slerp(sk->get_bone_pose_rotation(b), k));
		if (from_hips_bone >= 0) sk->set_bone_pose_position(from_hips_bone, from_hips.lerp(sk->get_bone_pose_position(from_hips_bone), k));
	}
	if (lean_f == 0.0f && lean_s == 0.0f && twist == 0.0f && look_yaw == 0.0f && look_pitch == 0.0f) return;
	// his own axes in the skeleton's frame (the new body faces its -Z)
	const Basis Sr = sk->get_global_transform().basis.orthonormalized().inverse();
	Basis pb_ = person ? person->get_global_transform().basis.orthonormalized() : sk->get_global_transform().basis.orthonormalized();
	Vector3 fwd = -pb_.get_column(2); fwd.y = 0; if (fwd.length() < 1e-4f) fwd = Vector3(0, 0, -1); fwd.normalize();
	const Vector3 upw(0, 1, 0), leftw = upw.cross(fwd);
	const Vector3 up = Sr.xform(upw).normalized(), left = Sr.xform(leftw).normalized(), fw = Sr.xform(fwd).normalized();
	// the lean and the turn shared over the spine (most in its upper part: the study, "the lower back only 15", the
	// mid-back 47), the look over the neck and the head ("most of the turn in the neck")
	static const float LEAN[3] = { 0.25f, 0.35f, 0.40f }, TURN[3] = { 0.15f, 0.40f, 0.45f };
	for (int k = 0; k < 3; k++) {
		const Quaternion r = Quaternion(up, twist * TURN[k]) * Quaternion(left, lean_f * LEAN[k]) * Quaternion(fw, -lean_s * LEAN[k]);
		turn_global(sk, b_spine[k], r);
	}
	if (look_yaw != 0.0f || look_pitch != 0.0f) {
		turn_global(sk, b_neck, Quaternion(up, look_yaw * 0.6f) * Quaternion(left, look_pitch * 0.6f));
		turn_global(sk, b_head, Quaternion(up, look_yaw * 0.4f) * Quaternion(left, look_pitch * 0.4f));
	}
}

// ---------------------------------------------------------------------------------------------- ReactMove
void ReactMove::_bind_methods() {
	ClassDB::bind_method(D_METHOD("_path", "t"), &ReactMove::_path);
}

bool ReactMove::setup(const String &p_act, const String &p_clip) {
	act = p_act;
	Ref<Resource> cd = ResourceLoader::get_singleton()->load(String("res://traversal/character/clips/") + p_clip + String(".res"));
	if (cd.is_null()) return false;
	hips = cd->get("hips"); turn = cd->get("yaw"); fps = (double)cd->get("fps");
	const int frames = (int)cd->get("frames");
	if (frames < 2 || fps <= 0.0) return false;
	len = (double)(frames - 1) / fps;
	done = false;
	return true;
}

Dictionary ReactMove::_path(double p_t) {
	const double ct = std::min(std::max(p_t, 0.0), len);
	// the take's own travel along its line and its own turn (as TravCar::_along, _line and _turn have them)
	Vector3 pos = at;
	if (hips.size() >= 2) {
		Vector3 net = hips[hips.size() - 1] - hips[0]; net.y = 0;
		if (net.length() >= 0.02f) {
			const Vector3 d = net.normalized();
			const double x = std::min(std::max(ct * fps, 0.0), (double)hips.size() - 1.001);
			const int i = (int)x;
			const Vector3 p = hips[i].lerp(hips[i + 1], (real_t)(x - i)) - hips[0];
			const double along = (double)Vector3(p.x, 0, p.z).dot(d);
			const Vector3 fwd(-std::sin(yaw), 0, -std::cos(yaw));
			const Vector3 right = fwd.cross(Vector3(0, 1, 0)).normalized();
			pos += (fwd * d.z - right * d.x).normalized() * (real_t)along;
		}
	}
	double y = yaw;
	if (turn.size() >= 2) {
		const double x = std::min(std::max(ct * fps, 0.0), (double)turn.size() - 1.001);
		const int i = (int)x;
		y += (double)turn[i] + ((double)turn[i + 1] - (double)turn[i]) * (x - i);
	}
	if (slide.length_squared() > 0.0f) pos += slide * (real_t)(slide_t * (1.0 - std::exp(-p_t / slide_t)));
	Dictionary o;
	done = p_t >= len;
	o["done"] = done;
	o["pos"] = pos;
	o["yaw"] = y;
	o["clip"] = act;
	o["clip_t"] = ct;
	o["air"] = false;
	o["free"] = false;
	o["landed"] = true;
	o["exit"] = exit;
	return o;
}

#endif
