// THE GRADED REACTIONS AND THE ACTIVE RAGDOLL, in the crowd (30 Nov 2026; Yasin: "We need Ragdolls like GTA4. Our
// Ragdolls are terrible ... Make sure it's cheap and looks great"). Behind the crowd meta active_rag (rig --activerag),
// off by default. The reasons, the sources and the costs: reports/RAGDOLL STUDY.md.
//
// Every physics tick, for each new body near the player (the pool, at most near_max):
//  - THE TOUCH. His capsule and the player's meet: one impulse for both (ped_react.h). The person: a BRUSH (the upper
//    body's springs, a look at who did it, maybe a word; his feet and his walk go on), a STAGGER (the balancing body on
//    his own skeleton: steps where it must, arms out, then back to his walk) or a FALL (the same body knocked down:
//    the arms reach for the ground, the neck holds the head; lying a moment; up with his own take by the way he lies).
//    The player: the same impulse slows him (his speed along the line between them) and a hard one staggers him (his
//    own hit take, in place).
//  - CARS. A car's box within reach takes him over (the balancing body is pushed by the boxes as before: ped_body.h).
//  - At most RAG_MAX ragdolls at once; everybody else is animation (the brush is a few bone turns).
// Nothing of the player's movement changes unless he is touched: no number of his is read or set otherwise.
#include "city_crowd.h"
#ifdef TRAV_IN_GAME
#include "city_react.h"
#include "ped_react.h"
#include "city_player.h"
#include "trav_probe.h"
#include "perf_marks.h"
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/os.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/resource.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/classes/time.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#include <algorithm>
#include <cmath>

using namespace godot;

// NOT in the study (mine): how many ragdolls at once (the phone budget, reports/RAGDOLL STUDY.md "Budget"); how long no
// new touch is graded after one; how long the hand-backs blend; how long he may stagger before he is handed back anyway
static constexpr int RAG_MAX = 3;
static constexpr float TOUCH_CD = 0.8f;
static constexpr float BLEND_STAND = 0.3f, BLEND_GETUP = 0.45f;
static constexpr float STAGGER_MOST = 6.0f;
static constexpr float LIE_MIN = 0.5f;      // he lies this long before he gets up (the old body's own 0.5 s: CityPed)
static constexpr float LIE_HURT = 6.0f;     // ... hit by a car faster than 8 m/s (the old figure's "hard" knock)
// the brush: how hard the springs are kicked per m/s of speed given (rad/s per m/s): a BRUSH_J graze leans him about
// BRUSH_LEAN_MAX (mine)
static constexpr float LEAN_GAIN = 11.0f, TWIST_GAIN = 18.0f;

static inline uint64_t oid(Object *o) { return o ? (uint64_t)o->get_instance_id() : 0; }

CityCrowd::TravNb *CityCrowd::react_trav_of(int p_walker) {
	if (p_walker < 0) return nullptr;
	for (size_t k = 0; k < near_pool.size() && k < trav_pool.size(); k++)
		if (near_pool[k].walker == p_walker && trav_pool[k].body && trav_pool[k].body->is_visible()) return &trav_pool[k];
	return nullptr;
}

Object *CityCrowd::trav_body_of(int p_walker) {
	TravNb *t = react_trav_of(p_walker);
	return t ? t->body : nullptr;
}

CityCrowd::React *CityCrowd::react_of(CharacterBody3D *p_body, bool p_make) {
	if (!p_body) return nullptr;
	const uint64_t id = oid(p_body);
	for (React &r : reacts) if (r.body_id == id) return &r;
	if (!p_make) return nullptr;
	React r; r.body = p_body; r.body_id = id;
	reacts.push_back(r);
	return &reacts.back();
}

bool CityCrowd::react_has(CharacterBody3D *p_body) const {
	if (!p_body) return false;
	const uint64_t id = oid(p_body);
	for (const React &r : reacts) if (r.body_id == id) return r.mode == 2 || r.mode == 3;
	return false;
}

bool CityCrowd::react_capsule(int p_walker, Vector3 &r_at, bool &r_keep) {
	TravNb *t = react_trav_of(p_walker);
	if (!t) return false;
	React *r = react_of(t->body, false);
	const int i = crowd->find(p_walker);
	const float gy = i >= 0 ? crowd->y[i] : (float)t->body->get_global_position().y;
	if (r && r->mode == 2 && r->rag >= 0 && rag_pool[r->rag]) {
		const ReactBody &rb = *rag_pool[r->rag];
		const Vector3 p = rb.pelvis();
		r_keep = rb.P.state == pb::ST_BALANCE && p.y - gy > 0.6f;   // (lying: nothing to bump)
		r_at = Vector3(p.x, gy + 0.85f, p.z);
		return true;
	}
	if (r && r->mode == 3) { r_keep = false; return true; }
	const Vector3 b = t->body->get_global_position();
	r_at = Vector3(b.x, gy + 0.85f, b.z); r_keep = true;
	return true;
}

// the player: the impulse slows him along the line to the person; a hard one staggers him with his own hit take
void CityCrowd::react_player_hit(const Vector3 &p_n, float p_dv, bool p_stagger) {
	CityPlayer *cp = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	CharacterBody3D *ptb = cp ? Object::cast_to<CharacterBody3D>(cp->get_traversal_body()) : nullptr;
	if (!ptb || ptb->get_process_mode() == Node::PROCESS_MODE_DISABLED || (bool)ptb->call("in_move")) return;
	Vector3 hv = ptb->get("hvel");
	const float along = (float)hv.dot(p_n);
	if (along > 0.0f) {
		const float cut = std::min(p_dv, along);
		hv -= p_n * cut;
		ptb->set("hvel", hv);
		react_player_slowed++;
	}
	if (!p_stagger || (int)(int64_t)ptb->get("state") != 0) return;   // (on the ground only: state GROUND)
	static ReactMove *pm_ = nullptr;
	if (!pm_) pm_ = memnew(ReactMove);
	// which of his own hit takes: square in front, the body blow; from a side, the big one of that side (NOT in the
	// study: the takes' names, measured only by name)
	const Vector3 fwd = -ptb->get_global_transform().basis.get_column(2);
	const Vector3 left = Vector3(0, 1, 0).cross(Vector3(fwd.x, 0, fwd.z).normalized());
	const float fr = (float)p_n.dot(Vector3(fwd.x, 0, fwd.z).normalized()), lf = (float)p_n.dot(left);
	const char *act = "fight_hit_body", *clip = "Fight_Hit_Body";
	if (fr < 0.6f) { if (lf > 0.0f) { act = "fight_hit_bl"; clip = "Fight_Hit_Big_L"; } else { act = "fight_hit_br"; clip = "Fight_Hit_Big_R"; } }
	if (!pm_->setup(act, clip)) return;
	pm_->at = ptb->get_global_position();
	pm_->yaw = ptb->get_rotation().y;
	pm_->slide = Vector3(hv.x, 0, hv.z);    // what is left of his speed dies away over slide_t
	pm_->slide_t = 0.15;
	pm_->exit = Vector3();
	ptb->call("begin_move", Callable(pm_, "_path"), String(act));
	react_player_staggered++;
}

// a touch of the player's (or a test's) on the new body t of row p_i
int CityCrowd::react_touch(TravNb &t, int p_i, const Vector3 &p_player_v, const Vector3 &p_from, int p_why, float p_J) {
	const Vector3 b = t.body->get_global_position();
	Vector3 n(b.x - p_from.x, 0, b.z - p_from.z);
	if (n.length() < 1e-4f) return 0;
	n.normalize();
	Vector3 nv = t.body->get("hvel"); nv.y = 0;
	pr::Touch tc;
	tc.nx = (float)n.x; tc.nz = (float)n.z;
	tc.closing = (float)(p_player_v - nv).dot(n);
	Vector3 fwd = -t.body->get_global_transform().basis.get_column(2); fwd.y = 0; fwd.normalize();
	const Vector3 left = Vector3(0, 1, 0).cross(fwd);
	tc.side = (float)(-n).dot(left); tc.front = (float)(-n).dot(fwd);
	// his mass, as the balancing body built from his skeleton has it (72 kg at 1.77 m, as the square of his height):
	// graded for 72 kg, a 54 kg woman was given a third more than she could take
	float mass = pr::PERSON_MASS;
	{
		trav_frame(t);
		if (t.msk) {
			const int ht = t.msk->find_bone("mixamorig_HeadTop_End"), te = t.msk->find_bone("mixamorig_LeftToe_End");
			if (ht >= 0 && te >= 0) {
				const Transform3D W = t.msk->get_global_transform();
				const float h = (float)(W.xform(t.msk->get_bone_global_rest(ht).origin).y - W.xform(t.msk->get_bone_global_rest(te).origin).y);
				if (h > 1.0f && h < 2.3f) mass = 72.0f * (h / 1.77f) * (h / 1.77f);
			}
		}
	}
	pr::Result res = pr::grade(tc, mass, 1.0f);
	if (p_J >= 0.0f) {   // a blow of a given impulse (a fight's last blow, a test)
		tc.closing = 1.0f;
		res = pr::grade(tc, mass, 1.0f);
		const float k = p_J / std::max(res.J, 1e-4f);
		res.J *= k; res.J_given *= k; res.dv_person *= k; res.dv_player = 0.0f; res.player_staggered = false;
		const float j72 = res.J * pr::PERSON_MASS / mass;
		res.grade = j72 < pr::BRUSH_J ? pr::G_BRUSH : (j72 < pr::FALL_J ? pr::G_STAGGER : pr::G_FALL);
	}
	if (res.grade == pr::G_NONE) return 0;
	React *rp = react_of(t.body, true);
	React &r = *rp;
	if (r.mode == 2 || r.mode == 3) return 0;
	r.walker = crowd->id[p_i]; r.cd = TOUCH_CD; r.why = p_why; r.grade = res.grade;
	react_n[res.grade]++;
	if (p_why == 1) react_player_hit(n, res.dv_player, res.player_staggered);   // (a poke of the tests' does not move the player)
	bool rag = res.grade >= pr::G_STAGGER;
	// seated (his own take on a bench, or his walker sits, lies, or is in an act the new body shows by the pose copy):
	// the upper body answers (the brush), no standing ragdoll: his pose is not a standing one (30 Nov, the pictures: a
	// sitter on the test's bare floor was handed to the balancing body and crouched)
	{
		Node *inter = t.body->get_node_or_null("Interact");
		const int a = (int)crowd->act[p_i];
		const bool seated = t.sit != 0 || (inter && (bool)inter->get("seated")) || t.mir.on;
		const bool still_act = a == pc::A_SIT || a == pc::A_DRINK || a == pc::A_LIE_BACK || a == pc::A_LIE_FRONT || a == pc::A_GSIT;
		if (rag && (seated || still_act)) { react_n[res.grade]--; rag = false; res.grade = pr::G_BRUSH; r.grade = res.grade; react_n[pr::G_BRUSH]++; }
	}
	if (rag) {
		int free_slot = -1;
		for (int s = 0; s < RAG_MAX && free_slot < 0; s++) {
			bool used = false;
			for (const React &o : reacts) if (o.mode == 2 && o.rag == s) used = true;
			if (!used) free_slot = s;
		}
		if (free_slot < 0) { rag = false; react_no_rag++; }   // (every ragdoll is busy: a strong brush instead)
	}
	if (!rag) {
		// THE BRUSH: the trunk leans with the push and turns the touched shoulder away, the head looks at who did it
		if (!r.mod) {
			trav_frame(t);
			if (t.msk) { r.mod = memnew(ReactMod); r.mod->set_name("React"); t.msk->add_child(r.mod); r.mod->bind_bones(t.msk); }
		}
		if (!r.mod) return 0;
		r.mod->person = t.body;
		const float dv = std::min(res.dv_person, 0.6f);
		r.lfv += LEAN_GAIN * dv * (float)n.dot(fwd);
		r.lsv += LEAN_GAIN * dv * (float)n.dot(left);
		// the turn: the push along the player's way acts on the touched shoulder (beside his middle): torque about up
		Vector3 vdir = p_player_v - nv; vdir.y = 0;
		if (vdir.length() > 1e-3f) {
			vdir.normalize();
			const Vector3 arm = -n * 0.22f;     // the touched shoulder, toward the player
			r.twv += TWIST_GAIN * dv * (float)arm.cross(vdir).y / 0.22f;
		}
		r.look_t = pr::LOOK_HOLD; r.look_at = p_from;
		r.mode = 1; r.t = 0.0f; r.brushes++;
		// maybe a word (the street's voice: "complain"); one in three, by who he is (NOT in the study: mine)
		if (p_why == 1 && ((crowd->look[p_i] >> 9) % 3u) == (uint32_t)(r.brushes % 3)) emit_signal("crowd_event", pc::E_BUMP, crowd->id[p_i], 0, 0.0);
		return res.grade;
	}
	const Vector3 at(b.x, b.y + 1.25f, b.z);
	react_start_rag(r, t, p_i, n * res.J_given, at, res.grade == pr::G_FALL);
	if (r.mode == 2 && p_why == 1) emit_signal("crowd_event", 16, crowd->id[p_i], 1, 0.0);   // (shoved: "Ow! Hey!", a grudge)
	return res.grade;
}

// the hand-back's blend: a modifier of its own, FIRST of the skeleton's (the body's own foot and hand fitting come after
// it and put the feet on the ground; run last, a get-up's blend put a foot 5 cm into the floor)
bool CityCrowd::react_busy(CharacterBody3D *p_body) const {
	if (!p_body) return false;
	const uint64_t id = oid(p_body);
	for (const React &r : reacts) if (r.body_id == id) return r.mode != 0;
	return false;
}

ReactMod *CityCrowd::react_blend_mod(React &r, Skeleton3D *sk) {
	if (!r.bmod && sk) { r.bmod = memnew(ReactMod); r.bmod->set_name("ReactBlend"); sk->add_child(r.bmod); sk->move_child(r.bmod, 0); r.bmod->bind_bones(sk); }
	return r.bmod;
}

void CityCrowd::react_start_rag(React &r, TravNb &t, int p_i, const Vector3 &p_imp, const Vector3 &p_at, bool p_down) {
	int slot = -1;
	for (int s = 0; s < RAG_MAX && slot < 0; s++) {
		bool used = false;
		for (const React &o : reacts) if (&o != &r && o.mode == 2 && o.rag == s) used = true;
		if (!used) slot = s;
	}
	if (slot < 0) { react_no_rag++; return; }
	trav_frame(t);
	if (!t.msk) return;
	if (!rag_pool[slot]) rag_pool[slot] = new ReactBody();
	ReactBody &rb = *rag_pool[slot];
	if (!rb.map(t.body, t.msk, 1.0f)) return;
	if (!r.mod) { r.mod = memnew(ReactMod); r.mod->set_name("React"); t.msk->add_child(r.mod); r.mod->bind_bones(t.msk); }
	r.mod->person = t.body;
	// the ground under him
	const Vector3 bp = t.body->get_global_position();
	Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(bp + Vector3(0, 1.0f, 0), bp - Vector3(0, 2.0f, 0), 1);
	const Dictionary h = TRAV_RAY(this, q);
	const float ground = h.is_empty() ? (float)bp.y : (float)((Vector3)h["position"]).y;
	Vector3 v = t.body->get("hvel"); v.y = 0;
	// the body stands still while this has him: no movement, no animation, no fitting of feet or hands (as the pose
	// copy does it); what was on is put on again afterwards
	r.off_mods.clear(); r.hidden.clear();
	const TypedArray<Node> kids = t.msk->get_children();
	for (int c = 0; c < kids.size(); c++) {
		Object *o = kids[c];
		if (SkeletonModifier3D *md = Object::cast_to<SkeletonModifier3D>(o)) { if (md != r.mod && md != r.bmod && md->is_active()) { md->set_active(false); r.off_mods.push_back(oid(md)); } }
		else if (!Object::cast_to<MeshInstance3D>(o)) { if (Node3D *thing = Object::cast_to<Node3D>(o)) if (thing->is_visible()) { thing->set_visible(false); r.hidden.push_back(oid(thing)); } }
	}
	r.mod->lean_f = r.mod->lean_s = r.mod->twist = r.mod->look_yaw = r.mod->look_pitch = 0.0f; if (r.bmod) r.bmod->blend_w = 0.0f;
	r.lf = r.lfv = r.ls = r.lsv = r.tw = r.twv = 0.0f; r.look_t = 0.0f;
	t.body->set_process_mode(Node::PROCESS_MODE_DISABLED);
	// a stagger starts from the push alone: his own walk he stops himself (the study: "A walk stops in under two steps,
	// with the front leg stiffened and the rear foot left planted"); the balancing body is a standing balance and, given
	// his 1.4 m/s as well, stepped forward three times and gave up (traced 30 Nov). A fall keeps his speed: it carries him.
	if (!p_down) v = Vector3();
	rb.take_over(v, ground);
	r.worst_slide = 0.0f; r.worst_jump = rb.jump_at_start;      // (told, for this reaction)
	// the push: on the part nearest where it struck, over a fifth of a second (ped_test.cpp: "a test shove must last")
	int part = pb::B_CHEST; float best = 1e9f;
	for (int k = 0; k < pb::NB; k++) { const float d = (float)rb.part_x(k).distance_squared_to(p_at); if (d < best) { best = d; part = k; } }
	r.imp = p_imp; r.imp_n = p_imp.length_squared() > 1e-6f ? 12 : 0; r.imp_part = part;
	if (p_down) { rb.P.knock_down(); rb.falls++; }
	r.hard = p_down; r.stay = false;
	r.rag = slot; r.mode = 2; r.t = 0.0f;
	if (p_down) r.falls++; else r.staggers++;
	crowd->to_body(crowd->id[p_i], true, (float)bp.x, (float)bp.z);
	r.walker = crowd->id[p_i];
}

// the ragdoll lets him go: standing (p_handback: he walks on from where he stands, the pose blended out) or from the
// ground (the get-up take starts; react_physics handles it)
void CityCrowd::react_end(React &r, TravNb *t, bool p_handback) {
	if (!t || !t->body) { r.mode = 0; r.rag = -1; return; }
	for (uint64_t id : r.off_mods) if (SkeletonModifier3D *md = Object::cast_to<SkeletonModifier3D>(ObjectDB::get_instance(ObjectID(id)))) md->set_active(true);
	for (uint64_t id : r.hidden) if (Node3D *n3 = Object::cast_to<Node3D>(ObjectDB::get_instance(ObjectID(id)))) n3->set_visible(true);
	r.off_mods.clear(); r.hidden.clear();
	t->body->set_process_mode(Node::PROCESS_MODE_INHERIT);
	if (t->tape) { Dictionary &s = t->tape->s; s["mx"] = 0.0; s["mz"] = 0.0; s["run"] = false; s["act"] = false; }
	t->prev_set = false; t->going = false;
	if (!p_handback) return;
	ReactBody *rb = r.rag >= 0 ? rag_pool[r.rag] : nullptr;
	Vector3 at = t->body->get_global_position();
	float face = t->body->get_rotation().y;
	if (rb) {
		at = (rb->foot_w(0) + rb->foot_w(1)) * 0.5f; at.y = rb->ground_w();
		face = std::atan2(-std::sin(rb->heading()), -std::cos(rb->heading()));   // (the new body faces its -Z)
	}
	t->body->set_rotation(Vector3(0, face, 0));
	t->body->call("place", at + Vector3(0, 0.02f, 0));
	// his last pose, written again under the body's new place and turn, is what the walk blends out of (snapped before the
	// move, it was replayed turned and shifted)
	if (rb && t->msk && react_blend_mod(r, t->msk)) { rb->write(); r.bmod->snap(t->msk); r.blend = BLEND_STAND; r.bmod->blend_w = 1.0f; }
	if (t->tape) t->tape->s["yaw"] = (double)face;
	if (r.walker >= 0) crowd->to_body(r.walker, false, (float)at.x, (float)at.z);
	r.rag = -1; r.mode = 4; r.t = 0.0f;
}

void CityCrowd::react_physics(double p_dt) {
	pm::Scope _pm(pm::CROWD_REACT);   // (the slow-frame marks: inside crowd_phys)
	const int64_t t0 = (int64_t)Time::get_singleton()->get_ticks_usec();
	const float dt = (float)p_dt;
	// records of bodies that are gone
	for (size_t q = 0; q < reacts.size();) {
		if (!ObjectDB::get_instance(ObjectID(reacts[q].body_id))) { reacts.erase(reacts.begin() + (long)q); continue; }
		q++;
	}
	CityPlayer *cp = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	CharacterBody3D *ptb = cp ? Object::cast_to<CharacterBody3D>(cp->get_traversal_body()) : nullptr;
	const bool p_on = ptb && ptb->is_visible_in_tree() && ptb->get_process_mode() != Node::PROCESS_MODE_DISABLED;
	const Vector3 pp = p_on ? ptb->get_global_position() : Vector3();
	const Vector3 pv = p_on ? (Vector3)ptb->get("hvel") : Vector3();
	const int nc = (int)cars.size() / 7;
	for (size_t k = 0; k < near_pool.size() && k < trav_pool.size(); k++) {
		Near &nb = near_pool[k];
		TravNb &t = trav_pool[k];
		if (nb.walker < 0 || !t.body || !t.body->is_visible()) continue;
		const int i = crowd->find(nb.walker);
		if (i < 0) continue;
		React *r = react_of(t.body, false);
		if (r && r->walker != nb.walker && r->mode != 2 && r->mode != 3) { r->walker = nb.walker; r->mode = r->mode == 1 ? 0 : r->mode; r->cd = 0.0f; }
		if (r && (r->mode == 2 || r->mode == 3)) continue;
		const Vector3 b = t.body->get_global_position();
		// the player touches him
		if (p_on && (!r || r->cd <= 0.0f) && std::fabs(b.y - pp.y) < 1.2f) {
			const float dx = (float)(b.x - pp.x), dz = (float)(b.z - pp.z);
			if (dx * dx + dz * dz < pr::TOUCH_DIST * pr::TOUCH_DIST) react_touch(t, i, pv, pp, 1);
		}
		r = react_of(t.body, false);
		if (r && (r->mode == 2 || r->mode == 3)) continue;
		// a car reaches him (the old figure's own test, CityPed MODE_ANIM: its side within arm's length, moving)
		for (int c = 0; c < nc; c++) {
			const float *q = &cars[(size_t)c * 7];
			const float vx = q[5], vz = q[6];
			if (vx * vx + vz * vz < 0.09f) continue;
			const float cy = std::cos(q[2]), sy = std::sin(q[2]);
			const float ddx = (float)b.x - q[0], ddz = (float)b.z - q[1];
			const float lx = ddx * cy - ddz * sy, lz = ddx * sy + ddz * cy;
			if (std::fabs(lx) < q[4] + 0.35f && std::fabs(lz) < q[3] + 0.35f) {
				React &rr = *react_of(t.body, true);
				rr.why = 3;
				react_start_rag(rr, t, i, Vector3(), b + Vector3(0, 1.0f, 0), false);
				if (rr.mode == 2) { react_car_falls++; if (std::sqrt(vx * vx + vz * vz) > 8.0f) rr.stay = true; }
				break;
			}
		}
	}
	int n_rag = 0;
	for (React &r : reacts) {
		r.cd -= dt; r.t += dt;
		TravNb *t = nullptr;
		for (size_t k = 0; k < trav_pool.size(); k++) if (trav_pool[k].body == r.body) t = &trav_pool[k];
		if (!t) for (StaffBody &sb : trav_staff) if (sb.t.body == r.body) t = &sb.t;
		if (r.mode == 1) {
			// the springs (ped_react.h), held inside the brush's most
			pr::Spring a{ r.lf, r.lfv }, s{ r.ls, r.lsv }, w{ r.tw, r.twv };
			a.step(dt); s.step(dt); w.step(dt);
			r.lf = std::min(std::max(a.x, -pr::BRUSH_LEAN_MAX), pr::BRUSH_LEAN_MAX); r.lfv = a.v;
			r.ls = std::min(std::max(s.x, -pr::BRUSH_LEAN_MAX), pr::BRUSH_LEAN_MAX); r.lsv = s.v;
			r.tw = std::min(std::max(w.x, -pr::BRUSH_TWIST_MAX), pr::BRUSH_TWIST_MAX); r.twv = w.v;
			// the look: toward who did it, at most LOOK_MAX, turned at LOOK_SPEED; held LOOK_HOLD, then back
			r.look_t -= dt;
			float want = 0.0f;
			if (r.look_t > 0.0f && t && t->body) {
				Vector3 to = r.look_at - t->body->get_global_position(); to.y = 0;
				Vector3 fwd = -t->body->get_global_transform().basis.get_column(2); fwd.y = 0;
				if (to.length() > 0.05f && fwd.length() > 0.05f) {
					to.normalize(); fwd.normalize();
					want = std::atan2((float)fwd.cross(to).y, (float)fwd.dot(to));   // + to his left
					want = std::min(std::max(want, -pr::LOOK_MAX), pr::LOOK_MAX);
				}
			}
			const float stepw = pr::LOOK_SPEED * dt;
			r.look_yaw += std::min(std::max(want - r.look_yaw, -stepw), stepw);
			if (r.mod) { r.mod->lean_f = r.lf; r.mod->lean_s = r.ls; r.mod->twist = r.tw; r.mod->look_yaw = r.look_yaw; }
			if (a.quiet() && s.quiet() && w.quiet() && r.look_t <= 0.0f && std::fabs(r.look_yaw) < 0.01f) {
				r.mode = 0;
				if (r.mod) { r.mod->lean_f = r.mod->lean_s = r.mod->twist = r.mod->look_yaw = 0.0f; }
			}
		} else if (r.mode == 2) {
			ReactBody *rb = r.rag >= 0 ? rag_pool[r.rag] : nullptr;
			if (!rb || !t || !t->body || !rb->ok) { r.mode = 0; r.rag = -1; continue; }
			n_rag++;
			struct RagClock { double &acc; int64_t t0; ~RagClock() { acc += (double)((int64_t)Time::get_singleton()->get_ticks_usec() - t0); } } rag_clock{ react_rag_us, (int64_t)Time::get_singleton()->get_ticks_usec() };
			pb::Person &P = rb->P;
			// the ground under the pelvis (the world's only, one ray), the cars near as boxes, the push over its ticks
			{
				const Vector3 p = rb->pelvis();
				Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(p + Vector3(0, 0.12f, 0), p - Vector3(0, 3.0f, 0), 1);
				const Dictionary h = TRAV_RAY(this, q);
				if (!h.is_empty()) { const float gy = (float)((Vector3)h["position"]).y; if (gy <= (float)p.y + 0.05f) rb->set_ground_w(gy); }
			}
			{
				int nbx = 0;
				const Vector3 p = rb->pelvis();
				for (int c = 0; c < nc && nbx + 2 <= pb::MAX_BOXES; c++) {
					const float *q = &cars[(size_t)c * 7];
					const float dx = q[0] - (float)p.x, dz = q[1] - (float)p.z;
					if (dx * dx + dz * dz > 81.0f) continue;
					const float hl = q[3], hw = q[4], fx = std::sin(q[2]), fz = std::cos(q[2]);
					pb::Box &b0 = P.box[nbx++]; b0.c = vd::V3{ q[0] - (float)rb->O.x, P.gd + 0.535f, q[1] - (float)rb->O.z }; b0.half = vd::V3{ hw, 0.315f, hl }; b0.yaw = q[2]; b0.v = vd::V3{ q[5], 0, q[6] }; b0.yaw_rate = 0;
					const float off = -0.175f * hl;
					pb::Box &b1 = P.box[nbx++]; b1.c = vd::V3{ q[0] + fx * off - (float)rb->O.x, P.gd + 1.15f, q[1] + fz * off - (float)rb->O.z }; b1.half = vd::V3{ hw * 0.9f, 0.3f, 0.375f * hl }; b1.yaw = q[2]; b1.v = vd::V3{ q[5], 0, q[6] }; b1.yaw_rate = 0;
				}
				P.n_box = nbx;
			}
			if (r.imp_n > 0) {
				const Vector3 im = r.imp / 12.0f;
				P.impulse(r.imp_part, P.b[r.imp_part].x, vd::V3{ (float)im.x, (float)im.y, (float)im.z });
				r.imp_n--;
			}
			const int was = P.state;
			P.step(dt);
			if (was == pb::ST_BALANCE && P.state != pb::ST_BALANCE) { r.falls++; r.hard = true; }
			// the body follows his pelvis (where he is drawn from), then the bones are written
			const Vector3 pel = rb->pelvis();
			t->body->set_global_position(Vector3(pel.x, rb->ground_w(), pel.z));
			rb->age(dt);
			rb->write();
			r.worst_slide = std::max(r.worst_slide, rb->planted_slide);
			if (r.walker >= 0) crowd->to_body(r.walker, true, (float)pel.x, (float)pel.z);
			// on his feet and quiet: he walks on; never quiet for STAGGER_MOST: handed back anyway (the old body's rule)
			if (P.state == pb::ST_BALANCE && r.imp_n == 0 && ((P.settled && r.t > 0.8f) || r.t > STAGGER_MOST)) react_end(r, t, true);
			// lying: he gets up with his own take by the way he lies
			else if (P.state == pb::ST_REST && P.t_state > (r.stay ? LIE_HURT : LIE_MIN)) {
				const bool up = P.face_up;
				const char *act = up ? "cl_get_up" : "get_up_front", *clip = up ? "CL_Getting_Up" : "Push_Up_To_Idle";
				if (!r.move) r.move = memnew(ReactMove);
				if (!r.move->setup(act, clip)) { react_end(r, t, true); continue; }
				// the take's lying figure laid where he lies: its hips on his (the take is drawn with its hips over the body at
				// its first moment), its hips-to-head line along his
				Ref<Resource> cd = ResourceLoader::get_singleton()->load(String("res://traversal/character/clips/") + clip + String(".res"));
				float clip_dir = 0.0f;
				if (cd.is_valid() && t->msk) {
					const PackedStringArray names = cd->get("bones");
					const PackedFloat32Array rot = cd->get("rot");
					const char *chain[6] = { "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head" };
					Basis G; Vector3 v; bool okc = true;
					for (int c = 0; c < 6 && okc; c++) {
						int bi = t->msk->find_bone(String("mixamorig_") + chain[c]); if (bi < 0) bi = t->msk->find_bone(String("mixamorig:") + chain[c]);
						int ci = -1;
						for (int m = 0; m < names.size(); m++) if (names[m] == t->msk->get_bone_name(bi)) { ci = m; break; }
						if (bi < 0 || ci < 0 || (ci + 1) * 4 > rot.size()) { okc = false; break; }
						const Quaternion lq(rot[ci * 4], rot[ci * 4 + 1], rot[ci * 4 + 2], rot[ci * 4 + 3]);
						if (c == 0) { const int par = t->msk->get_bone_parent(bi); G = (par >= 0 ? t->msk->get_bone_global_rest(par).basis.orthonormalized() : Basis()) * Basis(lq); }
						else { v += G.xform(t->msk->get_bone_rest(bi).origin); G = G * Basis(lq); }
					}
					if (okc) {
						// into the body's frame (the skeleton inside the body as it stands)
						const Basis sb = (t->body->get_global_transform().affine_inverse() * t->msk->get_global_transform()).basis.orthonormalized();
						const Vector3 d = sb.xform(v);
						clip_dir = std::atan2((float)d.x, (float)d.z);
					}
				}
				const Vector3 hd = rb->part_x(pb::B_HEAD) - pel;
				const float yaw = std::atan2((float)hd.x, (float)hd.z) - clip_dir;
				// the take's own ankles over its first half second, from its baked frames (forward kinematics on this
				// skeleton): Push_Up_To_Idle has an ankle 5 cm under its root at the start. The take is lifted by what its
				// lowest ankle is short of 5 cm over the ground (NOT in the study: the 5 cm is mine, a little under an ankle's
				// own height).
				float lift = 0.0f;
				if (cd.is_valid() && t->msk) {
					const PackedStringArray names = cd->get("bones");
					const PackedFloat32Array rot = cd->get("rot");
					const PackedVector3Array hp = cd->get("hips");
					const int nbn = names.size();
					const char *legs[2][4] = { { "Hips", "LeftUpLeg", "LeftLeg", "LeftFoot" }, { "Hips", "RightUpLeg", "RightLeg", "RightFoot" } };
					int bi[2][4], ci[2][4]; bool okl = nbn > 0;
					for (int sd = 0; sd < 2 && okl; sd++) for (int c = 0; c < 4; c++) {
						bi[sd][c] = t->msk->find_bone(String("mixamorig_") + legs[sd][c]); if (bi[sd][c] < 0) bi[sd][c] = t->msk->find_bone(String("mixamorig:") + legs[sd][c]);
						ci[sd][c] = -1;
						if (bi[sd][c] >= 0) for (int m = 0; m < nbn; m++) if (names[m] == t->msk->get_bone_name(bi[sd][c])) { ci[sd][c] = m; break; }
						if (ci[sd][c] < 0) okl = false;
					}
					const int frames = nbn > 0 ? rot.size() / (nbn * 4) : 0;
					if (okl && frames > 0 && hp.size() >= frames) {
						const Transform3D sib = t->body->get_global_transform().affine_inverse() * t->msk->get_global_transform();
						const int par = t->msk->get_bone_parent(bi[0][0]);
						const Basis root_b = par >= 0 ? t->msk->get_bone_global_rest(par).basis.orthonormalized() : Basis();
						float low = 1e9f;
						for (int f = 0; f < std::min(frames, 16); f++) {
							for (int sd = 0; sd < 2; sd++) {
								Basis G; Vector3 v = hp[f];
								for (int c = 0; c < 4; c++) {
									const int k = (f * nbn + ci[sd][c]) * 4;
									const Quaternion lq(rot[k], rot[k + 1], rot[k + 2], rot[k + 3]);
									if (c == 0) G = root_b * Basis(lq);
									else { v += G.xform(t->msk->get_bone_rest(bi[sd][c]).origin); G = G * Basis(lq); }
								}
								low = std::min(low, (float)sib.xform(v).y);
							}
						}
						if (low < 0.05f) lift = std::min(0.05f - low, 0.2f);
					}
				}
				const Vector3 at(pel.x, rb->ground_w() + lift, pel.z);
				t->body->set_rotation(Vector3(0, yaw, 0));
				t->body->call("place", at + Vector3(0, 0.02f, 0));
				// his lying pose, written again under the body's new place and turn, is what the take blends out of
				if (t->msk && react_blend_mod(r, t->msk)) { rb->write(); r.bmod->snap(t->msk); r.blend = BLEND_GETUP; r.bmod->blend_w = 1.0f; }
				react_end(r, t, false);
				r.move->at = at; r.move->yaw = yaw; r.move->slide = Vector3(); r.move->exit = Vector3();
				t->body->call("begin_move", Callable(r.move, "_path"), String(act));
				r.rag = -1; r.mode = 3; r.t = 0.0f; r.getups++;
			}
		} else if (r.mode == 3) {
			if (!t || !t->body) { r.mode = 0; continue; }
			// the walker waits where he gets up; the take done (or never begun), he walks on
			const Vector3 at = t->body->get_global_position();
			if (r.walker >= 0) crowd->to_body(r.walker, true, (float)at.x, (float)at.z);
			if (!(bool)t->body->call("in_move") || r.t > 8.0f) {
				if (r.walker >= 0) crowd->to_body(r.walker, false, (float)at.x, (float)at.z);
				if (t->tape) t->tape->s["yaw"] = (double)t->body->get_rotation().y;
				t->prev_set = false; t->going = false;
				r.mode = 0;
			}
		} else if (r.mode == 4) {
			if (r.blend <= 0.0f) r.mode = 0;
		}
		// the hand-back blend: the pose the ragdoll left, out over its time
		if (r.blend > 0.0f) {
			const float len = r.mode == 3 ? BLEND_GETUP : BLEND_STAND;
			r.blend = std::max(r.blend - dt, 0.0f);
			if (r.bmod) r.bmod->blend_w = r.blend / len;
		}
	}
	react_rag_most = std::max(react_rag_most, (float)n_rag);
	react_rag_body_ticks += n_rag;
	if (n_rag > 0) react_rag_ticks++;
	react_ticks++;
	react_us += (double)((int64_t)Time::get_singleton()->get_ticks_usec() - t0);
}

int CityCrowd::react_poke(int p_walker, const Vector3 &p_vel, const Vector3 &p_from) {
	TravNb *t = react_trav_of(p_walker);
	const int i = crowd ? crowd->find(p_walker) : -1;
	if (!t || i < 0 || !react_on) return -1;
	React *r = react_of(t->body, false);
	if (r && (r->mode == 2 || r->mode == 3)) return -2;
	return react_touch(*t, i, p_vel, p_from, 4);
}

int CityCrowd::react_hit(int p_walker, const Vector3 &p_impulse, bool p_down) {
	TravNb *t = react_trav_of(p_walker);
	const int i = crowd ? crowd->find(p_walker) : -1;
	if (!t || i < 0 || !react_on) return -1;
	React *r = react_of(t->body, false);
	if (r && (r->mode == 2 || r->mode == 3)) return -2;
	const Vector3 b = t->body->get_global_position();
	const Vector3 from = b - Vector3(p_impulse.x, 0, p_impulse.z).normalized();
	if (p_down) {
		React &rr = *react_of(t->body, true);
		rr.why = 2; react_n[pr::G_FALL]++;
		react_start_rag(rr, *t, i, p_impulse, b + Vector3(0, 1.25f, 0), true);
		return pr::G_FALL;
	}
	return react_touch(*t, i, Vector3(), from, 2, (float)p_impulse.length());
}

Dictionary CityCrowd::react_state(int p_walker) {
	Dictionary d;
	TravNb *t = react_trav_of(p_walker);
	d["shown"] = t != nullptr;
	if (!t) return d;
	React *r = react_of(t->body, false);
	d["mode"] = r ? r->mode : 0;
	d["grade"] = r ? r->grade : 0;
	d["t"] = r ? r->t : 0.0f;
	d["falls"] = r ? r->falls : 0; d["staggers"] = r ? r->staggers : 0; d["brushes"] = r ? r->brushes : 0; d["getups"] = r ? r->getups : 0;
	d["worst_slide"] = r ? r->worst_slide : 0.0f; d["worst_jump"] = r ? r->worst_jump : 0.0f;
	d["lean"] = r ? Vector3(r->lf, r->ls, r->tw) : Vector3();
	d["look_yaw"] = r ? r->look_yaw : 0.0f;
	if (r && r->mode == 2 && r->rag >= 0 && rag_pool[r->rag]) {
		const pb::Person &P = rag_pool[r->rag]->P;
		d["state"] = P.state; d["steps"] = P.steps; d["tilt_deg"] = P.tilt * 57.2958f; d["face_up"] = P.face_up;
		d["pelvis"] = rag_pool[r->rag]->pelvis();
		d["dbg_ik"] = rag_pool[r->rag]->dbg_ik; d["dbg_draw"] = rag_pool[r->rag]->dbg_draw;
		d["slide_now"] = rag_pool[r->rag]->slide_now; d["slide_foot"] = rag_pool[r->rag]->slide_foot;
		d["swing"] = (P.foot[0].planted ? 0 : 1) + (P.foot[1].planted ? 0 : 2);
		const vd::V3 c = P.com(), cv = P.com_v(), cop = P.pressing_at();
		const Vector3 O = rag_pool[r->rag]->O;
		d["com"] = Vector3(c.x, c.y, c.z) + O; d["com_v"] = Vector3(cv.x, cv.y, cv.z); d["cop"] = Vector3(cop.x, cop.y, cop.z) + O;
		d["foot0"] = rag_pool[r->rag]->foot_w(0); d["foot1"] = rag_pool[r->rag]->foot_w(1);
		d["planted"] = (P.foot[0].planted ? 1 : 0) + (P.foot[1].planted ? 2 : 0); d["gd"] = rag_pool[r->rag]->ground_w(); d["strength"] = P.strength;
	}
	const int i = crowd->find(p_walker);
	d["walker_mode"] = i >= 0 ? (int)crowd->mode[i] : -1;
	d["in_move"] = (bool)t->body->call("in_move");
	d["move_clip"] = t->body->get("move_clip");
	return d;
}

Dictionary CityCrowd::react_stats() const {
	Dictionary d;
	d["on"] = react_on;
	d["brushes"] = react_n[1]; d["staggers"] = react_n[2]; d["falls"] = react_n[3];
	d["player_slowed"] = react_player_slowed; d["player_staggered"] = react_player_staggered;
	d["no_ragdoll_free"] = react_no_rag; d["car_hits"] = react_car_falls;
	d["ticks"] = react_ticks; d["ragdoll_ticks"] = react_rag_ticks; d["ragdolls_most"] = react_rag_most;
	d["us_total"] = react_us;
	d["ms_a_tick"] = react_ticks > 0 ? react_us / 1000.0 / (double)react_ticks : 0.0;
	d["ragdoll_body_ticks"] = react_rag_body_ticks;
	d["ms_a_ragdoll_tick"] = react_rag_body_ticks > 0 ? react_rag_us / 1000.0 / (double)react_rag_body_ticks : 0.0;   // one ragdoll's tick: its ray, its boxes, its body, its bones
	return d;
}

#else
int CityCrowd::react_poke(int, const Vector3 &, const Vector3 &) { return -1; }
int CityCrowd::react_hit(int, const Vector3 &, bool) { return -1; }
Dictionary CityCrowd::react_state(int) { return Dictionary(); }
Dictionary CityCrowd::react_stats() const { return Dictionary(); }
Object *CityCrowd::trav_body_of(int) { return nullptr; }
#endif
