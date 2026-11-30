// THE NEW PEOPLE (28 Nov, Yasin: "i need the new npcs in", "make all of them replace the old ones"). A first, crippled
// step, said so to him: every NEAR figure of the crowd (the pool of real skeletons, near_max) is drawn as one of the new
// bodies (assets/people/meshy, res://traversal/npc/) on the traversal system: a TravBody with its NPC character and its
// moves, which WALKS AFTER the place the crowd's brain gives its walker (the old figure is still driven there, not
// drawn). What the old figure does beyond walking and standing (sitting, a phone, a fight, lying) is NOT shown on the new
// body yet; while the old figure's own physical body has it (shoved, knocked down) the old figure is drawn. The far
// figures (one MultiMesh of baked poses) are still the old bodies.
// Every number here is mine, none is the study's.
#ifdef TRAV_IN_GAME
#include "city_crowd.h"
#include "perf_marks.h"
#include "city_ped.h"
#include "trav_mirror.h"
#include "trav_probe.h"
#include "ped_crowd.h"
#include <godot_cpp/classes/animation_player.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/viewport.hpp>
#include <godot_cpp/classes/class_db_singleton.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/base_material3d.hpp>
#include <godot_cpp/classes/standard_material3d.hpp>
#include <godot_cpp/classes/texture2d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/classes/time.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/os.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#include <cmath>
#include <algorithm>
#include <unordered_map>

using namespace godot;

static void copy_ground_clear();      // (30 Nov, package A: below)

void CityTravTape::_bind_methods() {
	ClassDB::bind_method(D_METHOD("sample"), &CityTravTape::sample);
}

void CityCrowd::set_trav_people(bool p_on) {
	if (p_on == trav_people) return;
	ClassDBSingleton *db = ClassDBSingleton::get_singleton();
	if (p_on && !(db->class_exists("TravBody") && db->class_exists("TravNpcCharacter"))) return;
	trav_people = p_on;
	if (p_on) { use_new_far(); if (far_new) load_mid(); }      // (look uplift: the far crowd from the new bodies, if their table is there; 29 Nov: the middle tier)
	if (!p_on) {
		copy_ground_clear();
		for (TravNb &t : trav_pool) { if (t.body) t.body->queue_free(); if (t.tape) t.tape->queue_free(); if (t.seat) t.seat->queue_free(); }
		for (TravNb &t : trav_spare) { if (t.body) t.body->queue_free(); if (t.tape) t.tape->queue_free(); if (t.seat) t.seat->queue_free(); }
		for (StaffBody &sb : trav_staff) { TravNb &t = sb.t; if (t.body) t.body->queue_free(); if (t.tape) t.tape->queue_free(); if (t.seat) t.seat->queue_free(); t = TravNb(); sb.dressed = false; }
		trav_seat_busy = -1;
		trav_pool.clear(); trav_spare.clear();
		for (Near &nb : near_pool) if (nb.ped) nb.ped->set_drawn(true);
	}
}

// (29 Nov, the middle tier) the new body a walker IS: the far table's body of his (the middle tier draws the same one), so
// that the full body that takes over from his middle figure is the same person. "" when there is no far table.
String CityCrowd::trav_model_for(int i) const {
	// (30 Nov night, Yasin: "match the correct routines with the correct looks") his cast's own body (npc_NN), whether or
	// not the far figures' table is loaded: before, it came only through that table, and a cast loaded before the table
	// (the rounds' job_sexes) left every role without its body: the near body was then the pool place's, anybody's
	const int cr = i >= 0 ? const_cast<CityCrowd *>(this)->cast_of(i) : -1;
	if (cr >= 0 && cr < (int)cast_roles.size() && !cast_roles[(size_t)cr].id.is_empty()) return cast_roles[(size_t)cr].id;
	const int fb = i >= 0 ? far_body_of(i) : -1;
	return fb >= 0 && fb < (int)far_ids.size() ? far_ids[(size_t)fb] : String();
}

// the model's root (the scene the middle figure's table was baked in) and its skeleton's feet, once the body is built
bool CityCrowd::trav_frame(TravNb &t) {
	if (t.msk) return true;
	if (!t.body) return false;
	Node *ch = t.body->get_node_or_null("Character");
	if (!ch) return false;
	Skeleton3D *sk = Object::cast_to<Skeleton3D>((Object *)ch->get("skel"));
	if (!sk) return false;
	t.msk = sk; t.mroot = Object::cast_to<Node3D>(sk->get_parent());
	t.lf = sk->find_bone("mixamorig_LeftFoot"); t.rf = sk->find_bone("mixamorig_RightFoot");
	return true;
}

// one new body for pool place k, made the first time it is needed (a body is 1 to 2 MB of mesh and picture: not all at once)
// (29 Nov) p_model: whose body (npc_NN, the walker's own: trav_model_for); "" = by the place, as before
// (p_into: made into that one instead: a spare made ahead, trav_people_update)
void CityCrowd::trav_make(int k, const String &p_model, TravNb *p_into) {
	if (!p_into && (int)trav_pool.size() <= k) trav_pool.resize((size_t)k + 1);
	TravNb &t = p_into ? *p_into : trav_pool[(size_t)k];
	if (t.body || t.failed) return;
	pm::Scope _pm(pm::CT_MAKE);   // (29 Nov drive-cost)
	const uint64_t t_start = Time::get_singleton()->get_ticks_usec();
	ResourceLoader *rl = ResourceLoader::get_singleton();
	if (trav_ids.empty()) {
		for (int n = 1; n <= 60; n++) {
			const String id = String("npc_") + String::num_int64(n).pad_zeros(2);
			if (rl->exists(String("res://traversal/npc/") + id + String(".scn"))) trav_ids.push_back(id);
		}
		// (Yasin, 29 Nov: "match npc sounds with genders") the pool place is a man's or a woman's (near_pool[k].female: only
		// walkers of that sex get it, and their voice is of that sex): its new body must be too. A body the list does not
		// know is not used. The list: python -I tools/city/traffic/make_npc_gender.py
		const Variant gv = JSON::parse_string(FileAccess::get_file_as_string("res://characters/meshy_far/npc_female.json"));
		if (gv.get_type() == Variant::DICTIONARY) {
			const Dictionary gd = gv;
			for (const String &id : trav_ids) if (gd.has(id)) trav_ids_sex[(bool)gd[id] ? 1 : 0].push_back(id);
		} else UtilityFunctions::push_warning("CityCrowd: characters/meshy_far/npc_female.json missing: the new bodies are given out whatever their sex");
	}
	if (trav_ids.empty()) { t.failed = true; return; }
	{
		const int sx = k >= 0 && k < (int)near_pool.size() && near_pool[(size_t)k].female ? 1 : 0;
		const std::vector<String> &ids = trav_ids_sex[sx].empty() ? trav_ids : trav_ids_sex[sx];
		t.model = ids[(size_t)((std::max(k, 0) * 7 + 3) % (int)ids.size())];
		if (!p_model.is_empty() && std::find(trav_ids.begin(), trav_ids.end(), p_model) != trav_ids.end()) t.model = p_model;
	}
	trav_build(t, String("res://traversal/npc/") + t.model + String(".scn"), String("TravNpc") + String::num_int64(k >= 0 ? k : 100 + trav_builds));
	const double ms = (double)(Time::get_singleton()->get_ticks_usec() - t_start) / 1000.0;
	trav_builds++; trav_build_ms_sum += ms; trav_build_ms_worst = std::max(trav_build_ms_worst, ms);
}

// a new body: the lab's TravBody with its character (p_model), its interact, traverse (off) and hold parts; hidden and
// still until it is given somebody (the interiors' split of trav_make: the chains' clerks are built here too)
void CityCrowd::trav_build(TravNb &t, const String &p_model, const String &p_name) {
	ClassDBSingleton *db = ClassDBSingleton::get_singleton();
	t.body = Object::cast_to<CharacterBody3D>((Object *)db->instantiate("TravBody"));
	if (!t.body) { t.failed = true; return; }
	t.tape = memnew(CityTravTape);
	add_child(t.tape);
	t.body->set("tape", t.tape);
	t.body->set_name(p_name);
	// (no layer: the crowd's own capsules round the player stand for these people; the world only, so that two of them
	// or a parked car do not jam one that is led along a line)
	t.body->set_collision_layer(0);
	t.body->set_collision_mask(1);
	const char *parts[4][2] = { { "TravNpcCharacter", "Character" }, { "TravInteract", "Interact" }, { "TravTraverse", "Traverse" }, { "TravHold", "Hold" } };
	add_child(t.body);
	for (int j = 0; j < 4; j++) {
		if (!db->class_exists(parts[j][0])) continue;
		Node *n = Object::cast_to<Node>((Object *)db->instantiate(parts[j][0]));
		n->set_name(parts[j][1]);
		n->set("body", t.body);
		if (j == 0) n->set("model_path", p_model);
		// (28 Nov night, Yasin: people "climb over the door", "climb onto tables") no climbing, vaulting or stepping up onto
		// things for a person: they walk where their walker walks. Kerbs still pass under the body's float (0.32 m).
		if (j == 2) n->set("enabled", false);
		t.body->add_child(n);
	}
	if (t.body->has_method("show_capsule")) t.body->call("show_capsule", false);   // (the lab draws the body's capsule: not in the game)
	t.body->set("lite", true);      // (no narrow / squeeze probes for a person of the crowd: trav_body.h)
	t.body->add_to_group("door_opener");      // (the shops' doors open for him as for the player: CityRooms::doors)
	t.base_pace = (float)(double)t.body->get("pace");   // (the body's own pace, set by its character from its legs)
	if (!(t.base_pace > 0.1f)) t.base_pace = 1.0f;
	t.body->set_visible(false);
	t.body->set_process_mode(Node::PROCESS_MODE_DISABLED);
}

// (29 Nov) the chains' clerks: a body of his own for each (made when he is first drawn), freed with him
void CityCrowd::trav_staff_set(int p_walker, const String &p_npc, const String &p_tex) {
	for (StaffBody &s : trav_staff) if (s.walker == p_walker) { s.npc = p_npc; s.tex = p_tex; s.dressed = false; return; }
	StaffBody s; s.walker = p_walker; s.npc = p_npc; s.tex = p_tex;
	trav_staff.push_back(s);
}
void CityCrowd::trav_staff_drop(int p_walker) {
	for (size_t k = 0; k < trav_staff.size(); k++) {
		if (trav_staff[k].walker != p_walker) continue;
		TravNb &t = trav_staff[k].t;
		if (t.body) t.body->queue_free();
		if (t.tape) t.tape->queue_free();
		if (t.seat) t.seat->queue_free();
		trav_staff.erase(trav_staff.begin() + (long)k);
		return;
	}
}
// the uniform over the body's own picture: each surface's material copied with the uniform as its albedo (a surface whose
// material is not a BaseMaterial3D gets a plain one with it). Tried every frame until the model is there.
void CityCrowd::trav_dress(StaffBody &s) {
	if (s.dressed || !s.t.body) return;
	const TypedArray<Node> ms = s.t.body->find_children("*", "MeshInstance3D", true, false);
	if (ms.is_empty()) return;
	if (s.tex.is_empty()) { s.dressed = true; return; }      // (the body in its own clothes: an officer, a nurse)
	Ref<Texture2D> tex = ResourceLoader::get_singleton()->load(s.tex);
	if (tex.is_null()) { UtilityFunctions::push_error("CityCrowd: no uniform picture ", s.tex); s.dressed = true; return; }
	for (int m = 0; m < ms.size(); m++) {
		MeshInstance3D *mi = Object::cast_to<MeshInstance3D>(ms[m]);
		if (!mi || mi->get_mesh().is_null()) continue;
		for (int k = 0; k < mi->get_surface_override_material_count(); k++) {
			// only the body's own picture (<npc>_basecolor): what he holds or wears beside it keeps its own
			Ref<BaseMaterial3D> bm = mi->get_active_material(k);
			if (bm.is_null()) continue;
			Ref<Texture2D> was = bm->get_texture(BaseMaterial3D::TEXTURE_ALBEDO);
			if (was.is_null() || !was->get_path().get_file().begins_with(s.npc + String("_basecolor"))) continue;
			Ref<BaseMaterial3D> nm = bm->duplicate();
			nm->set_texture(BaseMaterial3D::TEXTURE_ALBEDO, tex);
			mi->set_surface_override_material(k, nm);
		}
	}
	s.dressed = true;
}


// The player's seats: once a second the four nearest free benches within 30 m of him are given to the lab's seat
// group, each a point on the ground under the sitter and the way he faces (USE within reach of one: he walks the last
// steps, sits down, sits; the stick held gets him up). The ground's height is read at the bench's pavement point.
void CityCrowd::trav_benches() {
	if (trav_bench_t-- > 0) return;
	trav_bench_t = 60;
	Node3D *pl = player_id ? Object::cast_to<Node3D>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	int pick[4] = { -1, -1, -1, -1 }; float pd[4] = { 1e9f, 1e9f, 1e9f, 1e9f };
	if (pl) {
		const Vector3 at = pl->get_global_position();
		const int np = (int)crowd->places.size();
		for (int k = 0; k < np; k++) {
			const pc::Place &P = crowd->places[(size_t)k];
			if (P.kind != pc::PL_BENCH || crowd->occ[(size_t)k] >= 0) continue;
			const float dx = P.x - at.x, dz = P.z - at.z, d = dx * dx + dz * dz;
			if (d > 30.0f * 30.0f) continue;
			for (int q = 0; q < 4; q++) if (d < pd[q]) { for (int r = 3; r > q; r--) { pd[r] = pd[r - 1]; pick[r] = pick[r - 1]; } pd[q] = d; pick[q] = k; break; }
		}
	}
	for (int q = 0; q < 4; q++) {
		if (pick[q] < 0) { if (trav_bench[q] && trav_bench[q]->is_in_group("tl_seat")) trav_bench[q]->remove_from_group("tl_seat"); continue; }
		if (!trav_bench[q]) { trav_bench[q] = memnew(Node3D); trav_bench[q]->set_meta("desk", false); trav_bench[q]->set_meta("side", Vector3()); add_child(trav_bench[q]); }
		const pc::Place &P = crowd->places[(size_t)pick[q]];
		float y = P.y;
		Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(Vector3(P.ax, P.y + 1.5f, P.az), Vector3(P.ax, P.y - 2.0f, P.az), 1);
		const Dictionary hit = TRAV_RAY(this, rq);
		if (!hit.is_empty() && !P.only_there) y = ((Vector3)hit["position"]).y;   // (29 Nov: a seat nobody walks to has its pavement far off: its own ground, the prop's foot)
		const Vector3 f(std::sin(P.yaw), 0, std::cos(P.yaw));
		trav_bench[q]->set_global_transform(Transform3D(Basis::looking_at(-f, Vector3(0, 1, 0)), Vector3(P.x, y, P.z)));
		if (!trav_bench[q]->is_in_group("tl_seat")) trav_bench[q]->add_to_group("tl_seat");
	}
}

// (29 Nov, reports/NPC BODY COST.md) while a new body walks, stands or sits on his own, his old figure is driven by the
// crowd's brain (where it stands, which clip) but nobody draws it or reads its pose: its animation player is paused
// (on the PC bench 0.6 ms of 3.8 a frame for 14 people). When the pose copy needs it again it is first advanced by the
// time it missed, in one step, then runs as before. Off with the bodies' full-pose switch (trav_pose_rate).
void CityCrowd::trav_old_pause(TravNb &t, CityPed *ped, bool p_pause, double p_frames_t) {
	static const StringName OLD_FULL("trav_old_full");      // (the bench's A/B of this alone: tests/people/bench_trav_cost.gd --old-full)
	const bool p_allowed = trav_pose_rate && !has_meta(OLD_FULL);
	if (!ped) return;
	if (t.old_anim_of != ped) {
		if (t.old_paused && t.old_anim) { t.old_anim->advance(t.old_paused_t); if (CityPed *op = Object::cast_to<CityPed>(t.old_anim_of)) op->set_anim_held(false); }
		t.old_paused = false; t.old_paused_t = 0.0;
		const TypedArray<Node> l = ped->find_children("*", "AnimationPlayer", true, false);
		t.old_anim = l.is_empty() ? nullptr : Object::cast_to<AnimationPlayer>((Object *)l[0]);
		t.old_anim_of = ped;
	}
	if (!t.old_anim) return;
	const bool want = p_pause && p_allowed;
	if (want && !t.old_paused) {
		t.old_anim_mode = (int)t.old_anim->get_callback_mode_process();
		if (t.old_anim_mode == (int)AnimationMixer::ANIMATION_CALLBACK_MODE_PROCESS_MANUAL) return;      // (someone else drives it by hand)
		// (29 Nov, reports/GAME COST.md: held by its processing, not by the MANUAL mode, whose switch cleared its caches)
		ped->set_anim_held(true);
		t.old_paused = true; t.old_paused_t = 0.0;
	} else if (want) {
		// (the time it misses: the drawn frames' since the last call, as its own processing would have taken them; its
		// speed scale applies in advance as in its processing)
		t.old_paused_t += p_frames_t;
	} else if (t.old_paused) {
		if (t.old_paused_t > 0.0) t.old_anim->advance(t.old_paused_t);
		ped->set_anim_held(false);
		t.old_paused = false; t.old_paused_t = 0.0;
	}
}

// THE POSE COPY ON THE REAL FLOOR AND ON THE SEAT (30 Nov, play test R11, reports/PLAYTEST_A.md; Yasin: "woman sunk in
// the bench ... police officer sunk in the chair. its a game wide issue not one off", "the guy who is supposed to be on
// foot at the counter is sitting on nothing", "he is sunk to the floor"). The copy puts the body where the OLD figure
// stands (its walker's height: the path's, which in a room or by a step is not the floor) and the hips at the old hips'
// height times the share of the two bodies' hip heights: a sitting pose made for a 0.45 m seat sat 0.1-0.4 m low on the
// shorter new bodies, a standing one had its feet in the floor. Now, after each copied pose:
//  - the floor under him is found (a ray, once per walker and every COPY_FLOOR_S s), and the lowest part of him that
//    rests on something (an ankle, a toe, a knee, the seat of his trousers, his back, his head, a hand: each bone less
//    its flesh) is put on it;
//  - a sitter's hip joints are put at least the thigh's flesh over the seat's top (the seat measured by the seat ray
//    below, or COPY_SEAT_H where the seat's collider is a box up to its back and its top cannot be measured).
// Only while his own clip has him (not his physical body: knocked down, thrown). Every number here is mine.
namespace {
static constexpr float COPY_FLOOR_S = 0.5f;      // how often his floor is looked at again (s)
static constexpr float COPY_SEAT_H = 0.45f;      // a seat's top over the floor when it cannot be measured (m): the kit's chairs and benches
static constexpr float COPY_THIGH = 0.085f;      // the thigh's flesh under the hip joint, for a 1.75 m body (m)
static constexpr float COPY_DOWN = 0.30f;        // the rest of him within this of his feet: he is down on the ground (m)
static constexpr float COPY_FEET_IN = 0.15f;     // ... and his feet may go this far into the floor under him (m)
struct CopyGround {
	int walker = -1; float floor_y = 0.0f; bool floor_ok = false; float again = 0.0f;
	int b_foot[2] = { -1, -1 }, b_toe[2] = { -1, -1 }, b_knee[2] = { -1, -1 }, b_up[2] = { -1, -1 }, b_hand[2] = { -1, -1 }, b_hips = -1, b_spine = -1, b_head = -1;
	float ankle = 0.07f, toe = 0.025f, k = 1.0f;      // the ankle's and toe's height over the sole at rest; the body's size against 1.75 m
	Skeleton3D *sk = nullptr;
	float last_dy = 0.0f;      // (tests) the last lift given
};
static std::unordered_map<uint64_t, CopyGround> copy_ground;
static int copy_bone(Skeleton3D *sk, const char *n) {
	int b = sk->find_bone(String("mixamorig_") + n);
	if (b < 0) b = sk->find_bone(String("mixamorig:") + n);
	return b;
}
}

float CityCrowd::trav_copy_ground(TravNb &t, const Transform3D &p_at, bool p_seat, int p_walker, double p_dt) {
	if (!t.body || !t.mir.on || !t.mir.sk) return 0.0f;
	CopyGround &g = copy_ground[(uint64_t)t.body->get_instance_id()];
	Skeleton3D *sk = t.mir.sk;
	if (g.sk != sk) {
		g = CopyGround(); g.sk = sk;
		static const char *const SIDE[2] = { "Left", "Right" };
		for (int s = 0; s < 2; s++) {
			g.b_foot[s] = copy_bone(sk, (String(SIDE[s]) + "Foot").utf8().get_data());
			g.b_toe[s] = copy_bone(sk, (String(SIDE[s]) + "ToeBase").utf8().get_data());
			g.b_knee[s] = copy_bone(sk, (String(SIDE[s]) + "Leg").utf8().get_data());
			g.b_up[s] = copy_bone(sk, (String(SIDE[s]) + "UpLeg").utf8().get_data());
			g.b_hand[s] = copy_bone(sk, (String(SIDE[s]) + "Hand").utf8().get_data());
		}
		g.b_hips = copy_bone(sk, "Hips"); g.b_spine = copy_bone(sk, "Spine2"); g.b_head = copy_bone(sk, "Head");
		// heights at rest in the body's frame (its origin is at the soles)
		const Transform3D bs = t.body->get_global_transform().affine_inverse() * sk->get_global_transform();
		const int top = copy_bone(sk, "HeadTop_End");
		if (g.b_foot[0] >= 0) g.ankle = std::max(bs.xform(sk->get_bone_global_rest(g.b_foot[0]).origin).y, 0.03f);
		if (g.b_toe[0] >= 0) g.toe = std::max(bs.xform(sk->get_bone_global_rest(g.b_toe[0]).origin).y, 0.01f);
		if (top >= 0) { const float h = bs.xform(sk->get_bone_global_rest(top).origin).y; if (h > 1.0f && h < 2.3f) g.k = h / 1.75f; }
	}
	// his floor: straight down where his old figure stands, from under a seat's top for a sitter (else from 0.6 m up: a
	// floor a step above the path is found; a table's top is not)
	g.again -= (float)p_dt;
	if (g.walker != p_walker || g.again <= 0.0f) {
		g.walker = p_walker; g.again = COPY_FLOOR_S;
		const float up = p_seat ? 0.22f : 0.6f;
		Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(p_at.origin + Vector3(0, up, 0), p_at.origin - Vector3(0, 1.0f, 0), 1);
		const Dictionary h = TRAV_RAY(this, q);
		g.floor_ok = !h.is_empty();
		if (g.floor_ok) g.floor_y = ((Vector3)h["position"]).y;
	}
	if (!g.floor_ok) return 0.0f;      // (no floor known: as before, at his walker's height)
	const Transform3D S = sk->get_global_transform();
	auto y_of = [&](int b) { return b >= 0 ? S.xform(sk->get_bone_global_pose(b).origin).y : 1e9f; };
	// the lowest part of him that rests on something, each bone less its flesh (mine: an adult's, times his size). His feet
	// apart from the rest: sitting on the ground cross-legged (the beggar) the copied legs, longer than the old figure's,
	// reached under his seat and he sat on his ankles 0.2 m in the air. When the rest of him is down within COPY_DOWN of
	// his feet, the rest of him is what rests (his feet at most COPY_FEET_IN into the floor); standing, his feet.
	float low_f = 1e9f, low_b = 1e9f;
	for (int s = 0; s < 2; s++) {
		low_f = std::min(low_f, y_of(g.b_foot[s]) - g.ankle);
		low_f = std::min(low_f, y_of(g.b_toe[s]) - g.toe);
		low_b = std::min(low_b, y_of(g.b_knee[s]) - 0.06f * g.k);
		low_b = std::min(low_b, y_of(g.b_up[s]) - COPY_THIGH * g.k);
		low_b = std::min(low_b, y_of(g.b_hand[s]) - 0.03f * g.k);
	}
	low_b = std::min(low_b, y_of(g.b_hips) - 0.10f * g.k);
	low_b = std::min(low_b, y_of(g.b_spine) - 0.12f * g.k);
	low_b = std::min(low_b, y_of(g.b_head) - 0.10f * g.k);
	const float low = std::min(low_f, low_b);
	if (low > 1e8f) return 0.0f;
	float dy = g.floor_y - low;
	if (!p_seat && low_b - low_f < COPY_DOWN) dy = std::max(g.floor_y - low_b, g.floor_y - COPY_FEET_IN - low_f);
	if (p_seat && t.seat_ok) {
		// his hip joints on the seat: never lower than its top and the thigh's flesh
		const float seat_top = g.floor_y + (t.seat_dy > 0.0f ? t.seat_dy : COPY_SEAT_H);
		const float joints = std::min(y_of(g.b_up[0]), y_of(g.b_up[1]));
		if (joints < 1e8f) dy = std::max(dy, seat_top + COPY_THIGH * g.k - joints);
	}
	if (std::fabs(dy) > 1.5f) return 0.0f;      // (a floor this far off is not his: left as it was)
	t.body->set_global_position(t.body->get_global_position() + Vector3(0, dy, 0));
	g.last_dy = dy;
	static const StringName COPY_DY("copy_dy");      // (tests: tests/people/test_bodies_on_things.gd reads what was done)
	t.body->set_meta(COPY_DY, Vector4(dy, g.floor_y, low, p_at.origin.y));
	return dy;
}

void CityCrowd::trav_copy_forget(Node *p_body) { if (p_body) copy_ground.erase((uint64_t)p_body->get_instance_id()); }
static void copy_ground_clear() { copy_ground.clear(); }

// (30 Nov, package A) a shop's sitter: the real top of his seat, measured by CityShops from the room's own meshes (the
// room's collision is one box a piece of furniture, up to the chair's back: its seat's top cannot be read from it)
static std::unordered_map<int, float> seat_tops;
void CityCrowd::trav_seat_top(int p_walker, float p_top) {
	if (p_top < -1e8f) { seat_tops.erase(p_walker); return; }
	seat_tops[p_walker] = p_top;
	for (TravNb &t : trav_pool) if (t.walker == p_walker) t.seat_chk = -1;      // (looked at again with it)
	for (StaffBody &sb : trav_staff) if (sb.t.walker == p_walker) sb.t.seat_chk = -1;
}

// every physics step (CityCrowd::_physics_process): each new body is led to where its old figure stands, sits where it sits (its own
// take), or is given its pose (the pose copy)
void CityCrowd::trav_people_update() {
	pm::Scope _pm(pm::CROWD_TRAV);   // (the slow-frame marks, perf_marks.h; 29 Nov drive-cost)
	if (!trav_people) return;
	// (Yasin, 28 Nov: "there are still npcs from the old version, i need them to be out of the game entirely"; "some near
	// people are also old npcs") with the new people on, an old figure is never drawn: a body not made, not set down or
	// whose pose cannot be copied leaves its walker unseen (set_drawn(false) below), as the far crowd is (CityCrowd::draw)
	{ pm::Scope _b(pm::CT_BENCHES); trav_benches(); }
	static const StringName FIXED_CLOCK("trav_fixed_clock");
	const bool trav_fixed_clock = has_meta(FIXED_CLOCK);
	static const StringName FULL_POSE("trav_full_pose");
	static const bool full_pose_arg = OS::get_singleton()->get_cmdline_user_args().has("--trav-full-pose");
	trav_pose_rate = !full_pose_arg && !has_meta(FULL_POSE);
	const double frames_t = trav_frames_t;
	trav_frames_t = 0.0;
	// (29 Nov) one body of each person of the far table made ahead, one a tick from the start (the walker whose body it
	// is takes it from the spares): a body made in play is a hitch (TravNpcCharacter's _ready, 90-190 ms on the cloud PC)
	if (far_new && trav_warm < (int)far_ids.size()) {
		TravNb sp;
		trav_make(-1, far_ids[(size_t)trav_warm], &sp);
		if (sp.body) trav_spare.push_back(std::move(sp));
		trav_warm++;
	}
	Camera3D *cam3 = get_viewport() ? get_viewport()->get_camera_3d() : nullptr;
	const Vector3 cam = cam3 ? cam3->get_global_position() : Vector3(0, -1e9f, 0);
	const int n = (int)near_pool.size();
	pm::Scope _loop(pm::CT_LOOP);   // (29 Nov drive-cost; ct_make inside it is counted in both)
	for (StaffBody &x : trav_staff) { x.used = false; x.posed = false; }
	for (int k = 0; k < n; k++) {
		Near &nb = near_pool[(size_t)k];
		if (!nb.ped) continue;
		const int i = nb.walker >= 0 ? crowd->find(nb.walker) : -1;
		const int a = i >= 0 ? (int)crowd->act[i] : 0;
		bool shown = i >= 0 && nb.ped->is_visible();
		// (29 Nov) a chain's clerk: his own body in the uniform, and this place's body of the pool put away
		StaffBody *sb = nullptr;
		if (shown) for (StaffBody &x : trav_staff) if (x.walker == nb.walker) sb = &x;
		TravNb *t = nullptr;
		if (sb) {
			if (!sb->t.body && !sb->t.failed) { sb->t.model = sb->npc; trav_build(sb->t, String("res://traversal/npc/") + sb->npc + String(".scn"), String("TravStaff") + String::num_int64(nb.walker)); }
			trav_dress(*sb);
			sb->used = true;
			t = &sb->t;
			if (k < (int)trav_pool.size()) {
				TravNb &pt = trav_pool[(size_t)k];
				if (pt.body && (pt.on || pt.body->is_visible())) {
					if (pt.mir.on) pt.mir.set(pt.body, nb.ped, nb.ped->skeleton(), false);
					pt.body->set_visible(false); pt.body->set_process_mode(Node::PROCESS_MODE_DISABLED); pt.on = false; pt.walker = -1;
				}
			}
		} else {
			// (29 Nov, the middle tier) a body handing its walker back: it stays seen (walking on as it was told last) for
			// leave_t s while his middle figure dissolves in over it (CityCrowd::mid_walker); the place takes nobody new
			// meanwhile. Cut short when its walker has a body again (another place took him).
			if (k < (int)trav_pool.size() && trav_pool[(size_t)k].leave_t > 0.0f) {
				TravNb &lt = trav_pool[(size_t)k];
				lt.leave_t -= (float)frames_t;      // (perf-2x: was a physics tick per drawn frame, 1.5-2x too long at 30-40 fps)
				bool again = false;
				for (int q = 0; q < n; q++) if (q != k && near_pool[(size_t)q].walker == lt.leave_walker && near_pool[(size_t)q].walker >= 0) again = true;
				if (lt.leave_t > 0.0f && !again && crowd->find(lt.leave_walker) >= 0) { nb.ped->set_drawn(false); continue; }
				lt.leave_t = 0.0f; lt.leave_walker = -1;
				lt.body->set_visible(false); lt.body->set_process_mode(Node::PROCESS_MODE_DISABLED); lt.on = false; lt.walker = -1;
				nb.ped->set_drawn(false);
				continue;
			}
			// (the place was given straight to somebody nearer: its body still walks as the one before; that one is handed back
			// first, the same way)
			if (shown && mid_on && k < (int)trav_pool.size()) {
				TravNb &ot = trav_pool[(size_t)k];
				if (ot.body && ot.on && ot.walker >= 0 && ot.walker != nb.walker && !ot.mir.on && ot.sit == 0 && ot.body->is_visible() && mid_hand_s > 0.0 && crowd->find(ot.walker) >= 0) {
					trav_old_pause(ot, nb.ped, false, frames_t);      // (the old figure under it runs again first: merge of the middle tier and the cheaper bodies)
					ot.leave_t = (float)mid_hand_s; ot.leave_walker = ot.walker;
					nb.ped->set_drawn(false);
					continue;
				}
			}
			// (29 Nov) his own body: the one his middle and far figures are. A place whose body is another person's puts it
			// by (a spare, kept made) and takes a spare of his, or makes one; until it is set down he is his middle figure.
			if (shown && (far_new || (i >= 0 && !trav_model_for(i).is_empty()))) {   // (30 Nov night: his own body also without the far table)
				const String want = trav_model_for(i);
				if ((int)trav_pool.size() <= k) trav_pool.resize((size_t)k + 1);
				TravNb *t0 = &trav_pool[(size_t)k];
				if (!want.is_empty() && t0->body && t0->model != want && t0->walker != nb.walker) {
					if (t0->mir.on) t0->mir.set(t0->body, nb.ped, nb.ped->skeleton(), false);
					if (t0->sit && trav_seat_busy == k) trav_seat_busy = -1;
					if (t0->seat && t0->seat->is_in_group("tl_seat")) t0->seat->remove_from_group("tl_seat");
					t0->body->set_visible(false); t0->body->set_process_mode(Node::PROCESS_MODE_DISABLED);
					t0->on = false; t0->walker = -1; t0->sit = 0; t0->sit_t = 0.0f; t0->seat_chk = -1; t0->mir = TravMirror();
					trav_spare.push_back(std::move(*t0));
					*t0 = TravNb();
					trav_swaps++;
					// (the spares kept: at most TRAV_SPARE, the oldest put by goes)
					static const size_t TRAV_SPARE = 32;
					while (trav_spare.size() > TRAV_SPARE) {
						TravNb &o = trav_spare.front();
						if (o.body) { trav_copy_forget(o.body); o.body->queue_free(); }
						if (o.tape) o.tape->queue_free();
						if (o.seat) o.seat->queue_free();
						trav_spare.erase(trav_spare.begin());
					}
				}
				if (!t0->body && !want.is_empty()) {
					for (size_t q = 0; q < trav_spare.size(); q++)
						if (trav_spare[q].model == want) { *t0 = std::move(trav_spare[q]); trav_spare.erase(trav_spare.begin() + (long)q); break; }
				}
				// (a body made in play is a hitch: TravNpcCharacter's _ready took 90-190 ms on the cloud PC, 29 Nov. One of each
				// is made ahead, below; a second of one body is made at most every 2 s, and meanwhile he is his middle figure)
				if (!t0->body && trav_warm >= (int)far_ids.size() && own_clock - trav_last_build > 2.0) { trav_make(k, want); trav_last_build = own_clock; trav_builds_play++; }
			} else if (shown) trav_make(k);
			t = k < (int)trav_pool.size() ? &trav_pool[(size_t)k] : nullptr;
		}
		if (!t || !t->body) { nb.ped->set_drawn(false); continue; }
		if (cam3) trav_lod(*t, cam);
		// (30 Nov, active_rag) his ragdoll or his get-up has him (city_crowd_react.cpp): the crowd leaves his body alone
		if (react_on && react_has(t->body)) { nb.ped->set_drawn(false); if (nb.phone) nb.phone->set_visible(false); if (nb.phone2) nb.phone2->set_visible(false); continue; }
		if (!shown) {
			trav_old_pause(*t, nb.ped, false, frames_t);
			// (29 Nov) handed back to the middle tier with a dissolve (see above); only a body that walks as itself
			if (mid_on && !t->mir.on && t->on && t->walker >= 0 && t->body->is_visible() && t->sit == 0 && mid_hand_s > 0.0) {
				t->leave_t = (float)mid_hand_s; t->leave_walker = t->walker;
				nb.ped->set_drawn(false);
				continue;
			}
			if (t->mir.on) t->mir.set(t->body, nb.ped, nb.ped->skeleton(), false), t->on = false;
			if (t->sit && trav_seat_busy == k) trav_seat_busy = -1;
			t->sit = 0;
			if (t->on || t->body->is_visible()) { t->body->set_visible(false); t->body->set_process_mode(Node::PROCESS_MODE_DISABLED); t->on = false; t->walker = -1; }
			nb.ped->set_drawn(false);
			continue;
		}
		// what his walker does. Walking, standing, waiting, talking, looking, a phone, a thing carried: the new body's own
		// movement. A seat: its own take. Anything else (the ground, lying, a fight, a hug, a wave, ducking, the jump out of
		// a car's way, shoved, knocked down, a medic's work): the pose copy.
		const bool plain = a == pc::A_NONE || a == pc::A_PHONE || a == pc::A_CALL || a == pc::A_WINDOW || a == pc::A_STARE || a == pc::A_WAIT || a == pc::A_TALK || a == pc::A_CHAT || a == pc::A_SHELTER || a == pc::A_DOOR;
		const bool seat_act = a == pc::A_SIT || a == pc::A_DRINK;
		const bool own = nb.ped->get_mode() == CityPed::MODE_ANIM && nb.cpr == 0 && crowd->mode[i] != pc::M_DODGE;
		const Transform3D at = nb.ped->get_global_transform();
		Node *inter = t->body->get_node_or_null("Interact");
		const bool seated_now = inter && (bool)inter->get("seated");
		bool copy = !own || !(plain || seat_act || t->sit != 0);
		if (t->sit != 0 && !own) { copy = true; }      // (knocked off his seat)
		// (29 Nov, the interiors; Yasin: "did you animate the clerks? ... waiting at a counter, picking things up from it and
		// giving things") a shop's people play the shop's clips on the old figure (CityShops: Counter_Idle_Loop behind the
		// till, Counter_Show, Counter_Give, Interact to take); the new body copies its pose while one of them runs
		if (own && is_actor(nb.walker)) {
			const String cc = String(nb.ped->current_clip());
			if (cc.begins_with("ual/Counter_") || cc == "ual/Interact") copy = true;
		}
		// (28 Nov night, Yasin: people "sit on tables instead of chairs") the lab's sit move is a street bench's: stand in front
		// of it, sit back. In a shop or a cafe "in front" is the table, and he walked onto it; there the pose copy sits him on
		// the shop's own seat (where the old figure sits, at the floor's height)
		// (29 Nov, Yasin's phone pictures: a man sitting in the air beside a bench, people at a picnic table "half their
		// body buried" in its benches) every sitter first: is there a seat where he sits (the ray below, once per walker)?
		// None: he stands there, whichever way he would have sat. Only a street bench is sat on with the body's own take
		// (stand in front, sit back); a picnic table's, a cafe's or a yard's seat by the pose copy, set onto the seat's height.
		if (seat_act && t->sit == 0 && t->seat_chk != nb.walker) {
			t->seat_chk = nb.walker; t->seat_ok = true; t->seat_dy = 0.0f;
			const auto st = seat_tops.find(nb.walker);
			if (st != seat_tops.end() && st->second - at.origin.y > 0.2f && st->second - at.origin.y < 2.2f) t->seat_dy = st->second - at.origin.y;      // (measured: no ray)
			else {
			Ref<PhysicsRayQueryParameters3D> sq = PhysicsRayQueryParameters3D::create(at.origin + Vector3(0, 1.6f, 0), at.origin - Vector3(0, 0.3f, 0), 1);
			const Dictionary sh = TRAV_RAY(this, sq);
			const float h = sh.is_empty() ? -1.0f : ((Vector3)sh["position"]).y - at.origin.y;
			// (a bench's collider is its convex hull: straight down at the seat the ray meets the hull's slope up to the
			// backrest, 0.8-0.9 m: still a seat, at its own height; only a hit at seat height moves him)
			// (30 Nov, play test R11, package A: seat_dy is now the seat's top over his feet, 0 = not measured. A room's
			// chair, booth or cinema seat is a box up to its back (the bake: one box a piece of furniture), 0.9-1.4 m: a
			// seat too, at COPY_SEAT_H. Before, a box over 1.0 m was "no seat" and he stood up inside the booth)
			if (h >= 0.25f && h <= 0.7f) t->seat_dy = h;
			else if (!(h > 0.7f && h <= 1.5f)) t->seat_ok = false;
			}
		}
		bool street_bench = false;
		{ const int g = crowd->goal[i]; if (g >= 0 && g < (int)crowd->places.size()) street_bench = crowd->places[g].kind == pc::PL_BENCH && crowd->places[g].sub != 2; }
		if (seat_act && t->sit == 0 && !t->seat_ok) copy = false;
		else if (seat_act && t->sit == 0 && own && (is_actor(nb.walker) || !street_bench)) copy = true;
		else if (seat_act && t->sit == 0 && own) {
			// a seat of his own where the old figure sits, the only one in the lab's group while he takes it (two on a
			// bench would each take the nearer); if his take cannot be begun in 4 s, the pose copy sits him
			if (t->sit_t > 4.0f) copy = true;
			else if (t->on && (trav_seat_busy < 0 || trav_seat_busy == k)) {
				if (!t->seat) { t->seat = memnew(Node3D); t->seat->set_meta("desk", false); t->seat->set_meta("side", Vector3()); add_child(t->seat); }
				const Vector3 b = t->body->get_global_position();
				const Vector3 f = Vector3(at.basis.get_column(2).x, 0, at.basis.get_column(2).z).normalized();
				t->seat->set_global_transform(Transform3D(Basis::looking_at(-f, Vector3(0, 1, 0)), Vector3(at.origin.x, b.y, at.origin.z)));
				const Vector3 stand = inter ? (Vector3)inter->call("_seat_stand", t->seat) : at.origin;
				// (30 Nov, play test R11 #3, package A: "kept sinking further into the furniture because it was looping") the
				// seat's height was his feet's, whatever they were: a body a little low sat a little lower each time round. It
				// is the ground where he stands to sit down; a body not on that ground is set down on it again first.
				Ref<PhysicsRayQueryParameters3D> gq = PhysicsRayQueryParameters3D::create(stand + Vector3(0, 0.8f, 0), stand - Vector3(0, 1.0f, 0), 1);
				const Dictionary gh = TRAV_RAY(this, gq);
				if (!gh.is_empty() && std::fabs(((Vector3)gh["position"]).y - b.y) > 0.08f && b.distance_to(stand) < 1.0f) t->on = false;
				else {
					if (!gh.is_empty()) t->seat->set_global_position(Vector3(at.origin.x, ((Vector3)gh["position"]).y, at.origin.z));
					if (b.distance_to(stand) < 2.3f) { t->seat->add_to_group("tl_seat"); trav_seat_busy = k; t->sit = 1; t->sit_t = 0.0f; }
				}
			}
		}
		if (!seat_act && t->sit == 0) t->sit_t = 0.0f;
		// (28 Nov, Yasin's phone pictures: people sitting in the air, folded on a doorstep, sunk into a sofa) the pose copy
		// sits him where the old figure sits, at its height; the old figures' seats (places.bin, 21 Nov) are not always where
		// a seat is now. Once per walker: a ray down at the seat. A surface 0.25 to 0.7 m over his feet: a seat, and he is
		// set onto it (its height against the 0.45 m the sitting pose is made for, at most 0.2 m either way). None: he
		// stands where the walker sits (no sitting in the air or on the ground).
		if (seat_act && copy) {
			if (!t->seat_ok && t->sit == 0) copy = false;
		} else if (!seat_act) t->seat_chk = -1;
		if (copy) {
			if (t->sit) { if (trav_seat_busy == k) { trav_seat_busy = -1; if (t->seat) t->seat->remove_from_group("tl_seat"); } t->sit = 0; }
			if (!t->body->is_visible()) t->body->set_visible(true);
			trav_old_pause(*t, nb.ped, false, frames_t);      // (his pose is read now: up to date first)
			t->mir.set(t->body, nb.ped, nb.ped->skeleton(), true);
			trav_dye(*t, nb.walker);
			if (t->mir.on && own) trav_copy_ground(*t, at, seat_act, nb.walker, frames_t);      // (30 Nov, package A: on the floor, on the seat)
			if (t->mir.on) { nb.ped->set_drawn(false); if (nb.phone) nb.phone->set_visible(false); if (nb.phone2) nb.phone2->set_visible(false); if (sb) sb->posed = true; }      // (tests: staff_posed)
			else { t->body->set_visible(false); nb.ped->set_drawn(false); }
			t->walker = nb.walker;
			continue;
		}
		if (t->mir.on) t->mir.set(t->body, nb.ped, nb.ped->skeleton(), false), t->on = false;
		bool show = true;
		if (!t->on || t->walker != nb.walker) {
			// set down where the old figure stands, if the ground is there (the streamer's collision reaches less far than
			// the figures do: without ground under him he would fall out of the world)
			// (29 Nov) one who already sits (people found on a bench when the player comes) is set down on the ground in front
			// of his seat, not where he sits: the ray there met the bench's top (its hull, 0.9 m) and he began on top of it,
			// then sat in the air beside it (Yasin's picture). His own take sits him down from there.
			Vector3 o = at.origin;
			if (seat_act && t->seat_ok) o += Vector3(at.basis.get_column(2).x, 0, at.basis.get_column(2).z).normalized() * 0.55f;
			Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(o + Vector3(0, 1.0f, 0), o - Vector3(0, 2.0f, 0), 1);
			const Dictionary hit = TRAV_RAY(this, q);
			if (hit.is_empty()) show = false;
			else {
				const Vector3 p = hit["position"];
				// (29 Nov, Yasin: people "land on wrong direction" at the change of detail and turn round) the old figure faces its
				// +Z, a new body its -Z (TravBody turns to atan2(-x, -z)): set down with the old figure's yaw, he stood backwards.
				// Turned first, then placed (place resets the drawn interpolation: no half-turn drawn); the stick's yaw too, or
				// a body reused from another walker steers by that walker's last heading until this one moves.
				const float face = std::atan2(-at.basis.get_column(2).x, -at.basis.get_column(2).z);
				t->body->set_process_mode(Node::PROCESS_MODE_INHERIT);
				t->body->set_rotation(Vector3(0, face, 0));
				t->body->call("place", p + Vector3(0, 0.02f, 0));
				t->tape->s["yaw"] = (double)face;
				t->on = true; t->walker = nb.walker; t->going = false; t->prev_set = false; t->wv = Vector3();
				if (t->sit) { if (trav_seat_busy == k) { trav_seat_busy = -1; if (t->seat) t->seat->remove_from_group("tl_seat"); } t->sit = 0; }
			}
		}
		if (!show) {
			trav_old_pause(*t, nb.ped, false, frames_t);
			if (t->on || t->body->is_visible()) { t->body->set_visible(false); t->body->set_process_mode(Node::PROCESS_MODE_DISABLED); t->on = false; t->walker = -1; }
			nb.ped->set_drawn(false);
			continue;
		}
		t->body->set_visible(true);
		nb.ped->set_drawn(false);
		trav_dye(*t, nb.walker);      // (30 Nov) his clothes' colours (city_crowd_dye.cpp)
		trav_old_pause(*t, nb.ped, true, frames_t);
		if (nb.phone) nb.phone->set_visible(false);
		if (nb.phone2) nb.phone2->set_visible(false);
		const Vector3 b = t->body->get_global_position();
		const float dx = at.origin.x - b.x, dz = at.origin.z - b.z, d = std::sqrt(dx * dx + dz * dz);
		Dictionary &s = t->tape->s;
		s["mx"] = 0.0; s["mz"] = 0.0; s["run"] = false;
		s["jump"] = false; s["crouch"] = false; s["act"] = false; s["text"] = false; s["call"] = false;
		s["item"] = 0; s["aim"] = false; s["fire"] = false; s["reload"] = false; s["drop"] = false; s["hit"] = false;
		if (t->sit != 0) {
			// 1: the key held until his take has him (the body walks the last steps to it itself); 2: seated for as long
			// as his walker sits; 3: the stick held, which is how he gets up, until he stands
			t->sit_t += (float)frames_t;      // (perf-2x: was 1/60 per drawn frame, 1.5-2x too long at 30-40 fps)
			if (t->sit == 1) {
				s["act"] = true;
				if (seated_now) { t->sit = 2; t->seat->remove_from_group("tl_seat"); if (trav_seat_busy == k) trav_seat_busy = -1; }
				else if (t->sit_t > 8.0f) { t->sit = 0; t->sit_t = 9.0f; t->seat->remove_from_group("tl_seat"); if (trav_seat_busy == k) trav_seat_busy = -1; }
			} else if (t->sit == 2) {
				if (!seat_act) t->sit = 3;
			} else {
				s["mz"] = -1.0; s["yaw"] = (double)std::atan2(-at.basis.get_column(2).x, -at.basis.get_column(2).z);
				if (!seated_now && !(bool)t->body->call("in_move")) { t->sit = 0; t->sit_t = 0.0f; }
			}
			continue;
		}
		// fallen under the world, or left far behind (a walker set somewhere else): set down again next frame
		if (b.y < at.origin.y - 4.0f || d > 6.0f) { t->on = false; continue; }
		// he sets off when the place is 0.4 m ahead of him and stops within 0.12 m of it; the further behind, the faster
		// his walk (0.85 to 1.5 of his own pace, so that he keeps up with a walker of any pace); left 4 m behind he runs
		// (28 Nov night, Yasin: "they walk 3-4 steps, stop then continue walking again") he follows his walker's own motion:
		// its velocity as drawn (smoothed), plus a pull on the gap; he stops only when the walker stops. Before, he set off at
		// 0.4 m behind and stopped at 0.12 m at a pace faster than the walker's: catch up, stop, wait, set off.
		{
			// (29 Nov, tests only: the crowd meta "trav_fixed_clock" takes the physics step's clock instead of the wall
			// clock, so that two runs of tests/people/bench_trav_cost.gd lead every body the same way; never set in the game)
			const double now = trav_fixed_clock ? (double)Engine::get_singleton()->get_physics_frames() / (double)Engine::get_singleton()->get_physics_ticks_per_second()
					: (double)Time::get_singleton()->get_ticks_usec() * 1e-6;
			Vector3 wv;
			if (t->prev_set && now - t->prev_t > 0.001) { wv = (at.origin - t->prev_at) / (float)(now - t->prev_t); wv.y = 0.0f; if (wv.length() > 3.5f) wv = Vector3(); }
			t->wv = t->prev_set ? t->wv.lerp(wv, 0.25f) : wv;
			t->prev_at = at.origin; t->prev_t = now; t->prev_set = true;
		}
		const Vector3 want = t->wv + Vector3(dx, 0.0f, dz) * 1.2f;
		const float wsp = t->wv.length(), sp = want.length();
		if (!t->going && (wsp > 0.15f || d > 0.4f)) t->going = true;
		if (t->going && wsp < 0.05f && d < 0.12f) t->going = false;
		t->body->set("pace", (double)std::min(std::max(sp / 1.45f, 0.5f), 1.6f));      // (the body walks at WALK 1.45 m/s x pace)
		s["mz"] = t->going ? -1.0 : 0.0;
		// (the stick pushed ahead, mz -1, goes along -Z of the view: the view is turned so that -Z points where he heads)
		if (t->going && sp > 0.02f) s["yaw"] = (double)std::atan2(-want.x, -want.z);
		s["run"] = t->going && d > 4.0f;
		// a phone: at his ear on a call, in front of him for a text (the body's own phone holds); a thing carried: the
		// plastic bag, the box or the briefcase in his hand (trav_hold: 2, 3, 1), put away while he is on the phone
		const bool on_phone = a == pc::A_PHONE || a == pc::A_CALL;
		const int ph = !on_phone ? 0 : ((a == pc::A_CALL || !((crowd->look[i] >> 13) & 1u)) ? 2 : 1);
		if ((int)(int64_t)t->body->get("phone") != ph) t->body->set("phone", ph);
		static const int ITEM_OF[3] = { 2, 3, 1 };
		s["item"] = (!on_phone && carries(i) && !sb) ? ITEM_OF[std::min(std::max(carry_kind(i), 0), 2)] : 0;
	}
	// a clerk nobody near draws this frame (gone far, or his figure given to somebody nearer): his body put away
	for (StaffBody &x : trav_staff) {
		if (x.used || !x.t.body) continue;
		if (x.t.on || x.t.body->is_visible()) { x.t.body->set_visible(false); x.t.body->set_process_mode(Node::PROCESS_MODE_DISABLED); x.t.on = false; x.t.walker = -1; }
	}
}

// The far detail (28 Nov night, Yasin: "much more performant ... WITHOUT REDUCING THE VISUAL FIDELITY"). A new body's
// feet and hands are fitted to the ground and to what he holds by eight bone modifiers (foot placing with two rays a foot,
// the leg and arm IK, the foot's turn, the hand's place and hold, the finger grip): measured on the Redmi, 3-8 ms a frame
// for the crowd. Beyond LOD_OFF m from the camera (a person there is under ~60 px tall on the phone) they are switched off:
// his feet and hands move as the clip moves them. Within LOD_ON m they are on again (the foot placing starts afresh after
// the gap: TravFootPlace). The body's own movement, the clip and the body fit (his legs' length) are never switched off.
static const float LOD_OFF = 22.0f, LOD_ON = 18.0f;
static void lod_find(Node *n, const char *const *names, int nn, SkeletonModifier3D **out, int &k) {
	for (int c = 0; c < n->get_child_count(); c++) {
		Node *ch = n->get_child(c);
		if (SkeletonModifier3D *m = Object::cast_to<SkeletonModifier3D>(ch)) {
			const String nm = m->get_name();
			for (int j = 0; j < nn; j++) if (nm == names[j] && k < 8) { out[k++] = m; break; }
		} else lod_find(ch, names, nn, out, k);
	}
}
void CityCrowd::trav_lod(TravNb &t, const Vector3 &cam) {
	if (t.lod_n < 0) {
		Node *ch = t.body->get_node_or_null("Character");
		if (!ch || ch->get_child_count() == 0) return;          // (not built yet: next frame)
		static const char *const NAMES[8] = { "FootPlace", "LegIK", "FootOrient", "HandPlace", "LeftArmIK", "RightArmIK", "HandHold", "FingerGrip" };
		int k = 0;
		lod_find(ch, NAMES, 8, t.lod_mods, k);
		if (k == 0) return;
		t.lod_n = k;
	}
	const Vector3 bp = t.body->get_global_position();
	const float d = bp.distance_to(cam);
	// (29 Nov night, perf-2x: the rig's --perf=N, the crowd meta "perf"; every bit off = as before) PERF_BANDS: his feet
	// and hands fitted only within 12 m (a person beyond is under ~110 px tall on the phone), the pose every 2nd tick
	// beyond 6 m, every 3rd beyond 12 m. PERF_VIEW: out of the view (outside 65 deg of where the camera looks, more than
	// 3 m off) no fitting and the pose every 4th tick (15 a second: what is seen of him is his shadow at most).
	// PERF_FRAME: with the frame rate held at 35 or less, never more than one pose per drawn frame (60 ticks a second
	// against 30 frames: a pose a tick is a pose nobody sees). PERF_SHADOW: his sun shadow only within 10 m (off past 12).
	const bool bands = (trav_perf & PERF_BANDS) != 0;
	bool unseen = false;
	if (trav_perf & PERF_VIEW) {
		const float fx = bp.x - cam.x, fz = bp.z - cam.z, fl = std::sqrt(fx * fx + fz * fz);
		unseen = fl > 3.0f && (fx * trav_cam_fwd.x + fz * trav_cam_fwd.z) < 0.415f * fl;
	}
	// (29 Nov, reports/NPC BODY COST.md; the numbers are mine) his pose (the AnimationTree, the skeleton and its
	// modifiers: on the PC 38 % of what the bodies cost a frame) advanced every POSE2_ON m on every 2nd physics tick,
	// beyond POSE3_ON m every 3rd, by the time of those ticks together (TravNpcCharacter::pose_every); his body still
	// moves every tick. Each band is left 2 m nearer than it is entered.
	{
		const float POSE2_ON = bands ? 6.0f : 12.0f, POSE2_OFF = bands ? 5.0f : 10.0f, POSE3_ON = bands ? 12.0f : 24.0f, POSE3_OFF = bands ? 10.0f : 22.0f;
		int every = std::min(t.lod_every, 3);
		if (every <= 1) every = d > POSE2_ON ? (d > POSE3_ON ? 3 : 2) : 1;
		else if (every == 2) every = d < POSE2_OFF ? 1 : (d > POSE3_ON ? 3 : 2);
		else every = d < POSE2_OFF ? 1 : (d < POSE3_OFF ? 2 : 3);
		if (unseen) every = 4;
		if ((trav_perf & PERF_FRAME) && trav_capped) every = std::max(every, 2);
		// (PERF_STEP) stepped once per drawn frame, his pose_every counts his steps (TravNpcCharacter::_pose_tick): at 30
		// frames a second 2 ticks are one step, so the bands' ticks halve (1 -> 1: a pose every drawn frame near)
		const bool step = (trav_perf & PERF_STEP) && trav_capped;
		if (step != t.lod_step) { t.body->set("step_frames", step); t.lod_step = step; }
		if (step) every = std::max(1, (every + 1) / 2);
		// (PERF_PROBES) a calm body probes the ground every 2nd step when stepped once per drawn frame, else every 3rd tick
		const int pe = (trav_perf & PERF_PROBES) ? (step ? 2 : 3) : 1;
		if (pe != t.lod_probe) { t.body->set("probe_every", pe); t.lod_probe = pe; }
		if (!trav_pose_rate) every = 1;
		if (every != t.lod_every) {
			if (!t.lod_chr) t.lod_chr = t.body->get_node_or_null("Character");
			if (t.lod_chr) { t.lod_chr->set("pose_every", every); t.lod_every = every; }
		}
	}
	if (trav_perf & PERF_SHADOW) {
		if (t.lod_geo_n < 0) {
			t.lod_geo_n = 0;
			std::vector<Node *> st; st.push_back(t.body);
			while (!st.empty() && t.lod_geo_n < 6) {
				Node *n2 = st.back(); st.pop_back();
				if (GeometryInstance3D *g = Object::cast_to<GeometryInstance3D>(n2)) {
					if (g->get_cast_shadows_setting() != GeometryInstance3D::SHADOW_CASTING_SETTING_OFF) t.lod_geo[t.lod_geo_n++] = g;
				}
				for (int c = 0; c < n2->get_child_count(); c++) st.push_back(n2->get_child(c));
			}
		}
		const bool sh = t.lod_shadow ? d < 12.0f : d < 10.0f;
		if (sh != t.lod_shadow) {
			t.lod_shadow = sh;
			for (int j = 0; j < t.lod_geo_n; j++) t.lod_geo[j]->set_cast_shadows_setting(sh ? GeometryInstance3D::SHADOW_CASTING_SETTING_ON : GeometryInstance3D::SHADOW_CASTING_SETTING_OFF);
		}
	}
	const float lon = bands ? 10.0f : LOD_ON, loff = bands ? 12.0f : LOD_OFF;
	const bool far = unseen || (t.lod_far ? d > lon : d > loff);
	// (30 Nov, play test R11 #7, package A: "npcs on phone ... have another phone floating around them") a phone up is
	// drawn where the head and chest put it (TravCharacter::_place_phones); with his hands no longer fitted the clip's
	// hands were up to 0.47 m from it. While he has it up, in view and within PHONE_HANDS_M m, his hands stay fitted.
	static constexpr float PHONE_HANDS_M = 30.0f;      // (mine: a phone is a few pixels past it on the phone's screen)
	const bool phone_hands = !unseen && d < PHONE_HANDS_M && (int)(int64_t)t.body->get("phone") != 0;
	const bool far_hands = far && !phone_hands;
	if (far == t.lod_far && far_hands == t.lod_far_hands) return;
	t.lod_far = far; t.lod_far_hands = far_hands;
	for (int j = 0; j < t.lod_n; j++) {
		const String nm = t.lod_mods[j]->get_name();
		const bool hand = nm == "HandPlace" || nm == "LeftArmIK" || nm == "RightArmIK" || nm == "HandHold" || nm == "FingerGrip";
		t.lod_mods[j]->set_active(!(hand ? far_hands : far));
	}
}
#endif
