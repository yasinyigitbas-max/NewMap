// One new body taken over by the active ragdoll and given back (body_fall.h). The crowd's own steps for its new bodies
// (city_crowd_react.cpp: react_start_rag, react_physics modes 2-4, react_end, react_blend_mod), moved here for one body.
#include "body_fall.h"
#ifdef TRAV_IN_GAME
#include "city_react.h"
#include "ped_body.h"
#include "trav_probe.h"

#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/resource.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/variant/callable.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/typed_array.hpp>

#include <algorithm>
#include <cmath>

using namespace godot;

// (the crowd's own: city_crowd_react.cpp)
static constexpr float BLEND_STAND = 0.3f, BLEND_GETUP = 0.45f;
static constexpr float STAGGER_MOST = 6.0f;
static constexpr float LIE_MIN = 0.5f;      // he lies this long before he gets up (the old body's own 0.5 s: CityPed)

static inline uint64_t oid(Object *o) { return o ? (uint64_t)o->get_instance_id() : 0; }

BodyFall::~BodyFall() {
	delete rb;
	if (move) memdelete(move);
}

bool BodyFall::down() const {
	if (mode == 3) return true;
	return mode == 2 && rb && rb->P.state != pb::ST_BALANCE;
}

bool BodyFall::pelvis(Vector3 &r_at) const {
	if (mode != 2 || !rb || !rb->ok) return false;
	r_at = rb->pelvis();
	return true;
}

ReactMod *BodyFall::blend_mod(Skeleton3D *p_sk) {
	if (!bmod && p_sk) { bmod = memnew(ReactMod); bmod->set_name("ReactBlend"); p_sk->add_child(bmod); p_sk->move_child(bmod, 0); bmod->bind_bones(p_sk); }
	return bmod;
}

bool BodyFall::start(CharacterBody3D *p_body, Skeleton3D *p_sk, const Vector3 &p_vel, const Vector3 &p_imp, const Vector3 &p_at, bool p_down, bool p_stay) {
	if (!p_body || !p_sk || busy()) return false;
	if (!rb) rb = new ReactBody();
	if (!rb->map(p_body, p_sk, 1.0f)) return false;
	if (!mod) { mod = memnew(ReactMod); mod->set_name("React"); p_sk->add_child(mod); mod->bind_bones(p_sk); }
	mod->person = p_body;
	// the ground under him
	const Vector3 bp = p_body->get_global_position();
	Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(bp + Vector3(0, 1.0f, 0), bp - Vector3(0, 2.0f, 0), 1);
	const Dictionary h = TRAV_RAY(p_body, q);
	const float ground = h.is_empty() ? (float)bp.y : (float)((Vector3)h["position"]).y;
	const Vector3 v = p_vel;   // (the crowd gave its people their own walk speed when they fell, none when they staggered)
	// the body stands still while this has him: no movement, no animation, no fitting of feet or hands; what was on is put
	// on again afterwards
	off_mods.clear(); hidden.clear();
	const TypedArray<Node> kids = p_sk->get_children();
	for (int c = 0; c < kids.size(); c++) {
		Object *o = kids[c];
		if (SkeletonModifier3D *md = Object::cast_to<SkeletonModifier3D>(o)) { if (md != mod && md != bmod && md->is_active()) { md->set_active(false); off_mods.push_back(oid(md)); } }
		else if (!Object::cast_to<MeshInstance3D>(o)) { if (Node3D *thing = Object::cast_to<Node3D>(o)) if (thing->is_visible()) { thing->set_visible(false); hidden.push_back(oid(thing)); } }
	}
	mod->lean_f = mod->lean_s = mod->twist = mod->look_yaw = mod->look_pitch = 0.0f; if (bmod) bmod->blend_w = 0.0f;
	p_body->set_process_mode(Node::PROCESS_MODE_DISABLED);
	rb->take_over(v, ground);
	worst_slide = 0.0f;
	// the push: on the part nearest where it struck, over a fifth of a second
	int part = pb::B_CHEST; float best = 1e9f;
	for (int k = 0; k < pb::NB; k++) { const float d = (float)rb->part_x(k).distance_squared_to(p_at); if (d < best) { best = d; part = k; } }
	imp = p_imp; imp_n = p_imp.length_squared() > 1e-6f ? 12 : 0; imp_part = part;
	if (p_down) { rb->P.knock_down(); rb->falls++; }
	hard = p_down; stay = p_stay;
	mode = 2; t = 0.0f;
	if (p_down) falls++; else staggers++;
	return true;
}

void BodyFall::end(CharacterBody3D *p_body, Skeleton3D *p_sk, bool p_handback) {
	for (uint64_t id : off_mods) if (SkeletonModifier3D *md = Object::cast_to<SkeletonModifier3D>(ObjectDB::get_instance(ObjectID(id)))) md->set_active(true);
	for (uint64_t id : hidden) if (Node3D *n3 = Object::cast_to<Node3D>(ObjectDB::get_instance(ObjectID(id)))) n3->set_visible(true);
	off_mods.clear(); hidden.clear();
	if (!p_body) { mode = 0; return; }
	p_body->set_process_mode(Node::PROCESS_MODE_INHERIT);
	if (!p_handback) return;
	Vector3 at = p_body->get_global_position();
	float face = p_body->get_rotation().y;
	if (rb) {
		at = (rb->foot_w(0) + rb->foot_w(1)) * 0.5f; at.y = rb->ground_w();
		face = std::atan2(-std::sin(rb->heading()), -std::cos(rb->heading()));   // (the new body faces its -Z)
	}
	p_body->set_rotation(Vector3(0, face, 0));
	p_body->call("place", at + Vector3(0, 0.02f, 0));
	// his last pose, written again under the body's new place and turn, is what the walk blends out of
	if (rb && p_sk && blend_mod(p_sk)) { rb->write(); bmod->snap(p_sk); blend = BLEND_STAND; bmod->blend_w = 1.0f; }
	mode = 4; t = 0.0f;
}

void BodyFall::cancel(CharacterBody3D *p_body, Skeleton3D *p_sk) {
	if (mode == 0) return;
	if (mode == 2) end(p_body, p_sk, false);
	mode = 0; t = 0.0f; blend = 0.0f; imp_n = 0;
	if (bmod) bmod->blend_w = 0.0f;
}

void BodyFall::step(double p_dt, CharacterBody3D *p_body, Skeleton3D *p_sk, const std::vector<float> &p_cars) {
	const float dt = (float)p_dt;
	t += dt;
	if (mode == 2) {
		if (!rb || !rb->ok || !p_body) { end(p_body, p_sk, false); mode = 0; return; }
		pb::Person &P = rb->P;
		// the ground under the pelvis (the world's only, one ray), the cars near as boxes, the push over its ticks
		{
			const Vector3 p = rb->pelvis();
			Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(p + Vector3(0, 0.12f, 0), p - Vector3(0, 3.0f, 0), 1);
			const Dictionary h = TRAV_RAY(p_body, q);
			if (!h.is_empty()) { const float gy = (float)((Vector3)h["position"]).y; if (gy <= (float)p.y + 0.05f) rb->set_ground_w(gy); }
		}
		{
			int nbx = 0;
			const Vector3 p = rb->pelvis();
			const int nc = (int)p_cars.size() / 7;
			for (int c = 0; c < nc && nbx + 2 <= pb::MAX_BOXES; c++) {
				const float *q = &p_cars[(size_t)c * 7];
				const float dx = q[0] - (float)p.x, dz = q[1] - (float)p.z;
				if (dx * dx + dz * dz > 81.0f) continue;
				const float hl = q[3], hw = q[4], fx = std::sin(q[2]), fz = std::cos(q[2]);
				pb::Box &b0 = P.box[nbx++]; b0.c = vd::V3{ q[0] - (float)rb->O.x, P.gd + 0.535f, q[1] - (float)rb->O.z }; b0.half = vd::V3{ hw, 0.315f, hl }; b0.yaw = q[2]; b0.v = vd::V3{ q[5], 0, q[6] }; b0.yaw_rate = 0;
				const float off = -0.175f * hl;
				pb::Box &b1 = P.box[nbx++]; b1.c = vd::V3{ q[0] + fx * off - (float)rb->O.x, P.gd + 1.15f, q[1] + fz * off - (float)rb->O.z }; b1.half = vd::V3{ hw * 0.9f, 0.3f, 0.375f * hl }; b1.yaw = q[2]; b1.v = vd::V3{ q[5], 0, q[6] }; b1.yaw_rate = 0;
			}
			P.n_box = nbx;
		}
		if (imp_n > 0) {
			const Vector3 im = imp / 12.0f;
			P.impulse(imp_part, P.b[imp_part].x, vd::V3{ (float)im.x, (float)im.y, (float)im.z });
			imp_n--;
		}
		const int was = P.state;
		P.step(dt);
		if (was == pb::ST_BALANCE && P.state != pb::ST_BALANCE) { falls++; hard = true; }
		// the body follows his pelvis (where he is drawn from), then the bones are written
		const Vector3 pel = rb->pelvis();
		p_body->set_global_position(Vector3(pel.x, rb->ground_w(), pel.z));
		rb->age(dt);
		rb->write();
		worst_slide = std::max(worst_slide, rb->planted_slide);
		// on his feet and quiet: handed back; never quiet for STAGGER_MOST: handed back anyway (the old body's rule)
		if (P.state == pb::ST_BALANCE && imp_n == 0 && ((P.settled && t > 0.8f) || t > STAGGER_MOST)) end(p_body, p_sk, true);
		// lying: he gets up with his own take by the way he lies
		else if (P.state == pb::ST_REST && P.t_state > (stay ? lie_hurt : LIE_MIN)) {
			const bool up = P.face_up;
			const char *act = up ? "cl_get_up" : "get_up_front", *clip = up ? "CL_Getting_Up" : "Push_Up_To_Idle";
			if (!move) move = memnew(ReactMove);
			if (!move->setup(act, clip)) { end(p_body, p_sk, true); return; }
			// the take's lying figure laid where he lies: its hips on his, its hips-to-head line along his
			Ref<Resource> cd = ResourceLoader::get_singleton()->load(String("res://traversal/character/clips/") + clip + String(".res"));
			float clip_dir = 0.0f;
			if (cd.is_valid() && p_sk) {
				const PackedStringArray names = cd->get("bones");
				const PackedFloat32Array rot = cd->get("rot");
				const char *chain[6] = { "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head" };
				Basis G; Vector3 v; bool okc = true;
				for (int c = 0; c < 6 && okc; c++) {
					int bi = p_sk->find_bone(String("mixamorig_") + chain[c]); if (bi < 0) bi = p_sk->find_bone(String("mixamorig:") + chain[c]);
					int ci = -1;
					for (int m = 0; m < names.size(); m++) if (bi >= 0 && names[m] == p_sk->get_bone_name(bi)) { ci = m; break; }
					if (bi < 0 || ci < 0 || (ci + 1) * 4 > rot.size()) { okc = false; break; }
					const Quaternion lq(rot[ci * 4], rot[ci * 4 + 1], rot[ci * 4 + 2], rot[ci * 4 + 3]);
					if (c == 0) { const int par = p_sk->get_bone_parent(bi); G = (par >= 0 ? p_sk->get_bone_global_rest(par).basis.orthonormalized() : Basis()) * Basis(lq); }
					else { v += G.xform(p_sk->get_bone_rest(bi).origin); G = G * Basis(lq); }
				}
				if (okc) {
					const Basis sb = (p_body->get_global_transform().affine_inverse() * p_sk->get_global_transform()).basis.orthonormalized();
					const Vector3 d = sb.xform(v);
					clip_dir = std::atan2((float)d.x, (float)d.z);
				}
			}
			const Vector3 hd = rb->part_x(pb::B_HEAD) - pel;
			const float yaw = std::atan2((float)hd.x, (float)hd.z) - clip_dir;
			// the take's own ankles over its first half second: the take is lifted by what its lowest ankle is short of 5 cm
			// over the ground (the crowd's own rule: Push_Up_To_Idle has an ankle 5 cm under its root at the start)
			float lift = 0.0f;
			if (cd.is_valid() && p_sk) {
				const PackedStringArray names = cd->get("bones");
				const PackedFloat32Array rot = cd->get("rot");
				const PackedVector3Array hp = cd->get("hips");
				const int nbn = names.size();
				const char *legs[2][4] = { { "Hips", "LeftUpLeg", "LeftLeg", "LeftFoot" }, { "Hips", "RightUpLeg", "RightLeg", "RightFoot" } };
				int bi[2][4], ci[2][4]; bool okl = nbn > 0;
				for (int sd = 0; sd < 2 && okl; sd++) for (int c = 0; c < 4; c++) {
					bi[sd][c] = p_sk->find_bone(String("mixamorig_") + legs[sd][c]); if (bi[sd][c] < 0) bi[sd][c] = p_sk->find_bone(String("mixamorig:") + legs[sd][c]);
					ci[sd][c] = -1;
					if (bi[sd][c] >= 0) for (int m = 0; m < nbn; m++) if (names[m] == p_sk->get_bone_name(bi[sd][c])) { ci[sd][c] = m; break; }
					if (ci[sd][c] < 0) okl = false;
				}
				const int frames = nbn > 0 ? rot.size() / (nbn * 4) : 0;
				if (okl && frames > 0 && hp.size() >= frames) {
					const Transform3D sib = p_body->get_global_transform().affine_inverse() * p_sk->get_global_transform();
					const int par = p_sk->get_bone_parent(bi[0][0]);
					const Basis root_b = par >= 0 ? p_sk->get_bone_global_rest(par).basis.orthonormalized() : Basis();
					float low = 1e9f;
					for (int f = 0; f < std::min(frames, 16); f++) {
						for (int sd = 0; sd < 2; sd++) {
							Basis G; Vector3 v = hp[f];
							for (int c = 0; c < 4; c++) {
								const int k = (f * nbn + ci[sd][c]) * 4;
								const Quaternion lq(rot[k], rot[k + 1], rot[k + 2], rot[k + 3]);
								if (c == 0) G = root_b * Basis(lq);
								else { v += G.xform(p_sk->get_bone_rest(bi[sd][c]).origin); G = G * Basis(lq); }
							}
							low = std::min(low, (float)sib.xform(v).y);
						}
					}
					if (low < 0.05f) lift = std::min(0.05f - low, 0.2f);
				}
			}
			const Vector3 at(pel.x, rb->ground_w() + lift, pel.z);
			p_body->set_rotation(Vector3(0, yaw, 0));
			p_body->call("place", at + Vector3(0, 0.02f, 0));
			// his lying pose, written again under the body's new place and turn, is what the take blends out of
			if (p_sk && blend_mod(p_sk)) { rb->write(); bmod->snap(p_sk); blend = BLEND_GETUP; bmod->blend_w = 1.0f; }
			end(p_body, p_sk, false);
			move->at = at; move->yaw = yaw; move->slide = Vector3(); move->exit = Vector3();
			p_body->call("begin_move", Callable(move, "_path"), String(act));
			mode = 3; t = 0.0f; getups++;
		}
	} else if (mode == 3) {
		// the take done (or never begun): he is his own again
		if (!p_body || !(bool)p_body->call("in_move") || t > 8.0f) mode = 0;
	} else if (mode == 4) {
		if (blend <= 0.0f) mode = 0;
	}
	// the hand-back blend: the pose the ragdoll left, out over its time
	if (blend > 0.0f) {
		const float len = mode == 3 ? BLEND_GETUP : BLEND_STAND;
		blend = std::max(blend - dt, 0.0f);
		if (bmod) bmod->blend_w = blend / len;
	}
}

#endif
