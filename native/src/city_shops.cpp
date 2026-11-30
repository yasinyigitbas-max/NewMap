// CityShops (city_shops.h says what it does).
#include "city_shops.h"
#include "perf_marks.h"
#include <godot_cpp/classes/resource_loader.hpp>

#include "city_crowd.h"
#include "city_game.h"
#include "city_hud.h"
#include "city_player.h"
#include "city_rooms.h"
#include "ped_crowd.h"

#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/capsule_shape3d.hpp>
#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/physics_shape_query_parameters3d.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/classes/os.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/multi_mesh_instance3d.hpp>
#include <godot_cpp/classes/multi_mesh.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/scene_tree.hpp>
#include <godot_cpp/classes/viewport.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <algorithm>
#include <cmath>

using namespace godot;

namespace {
const char *const PEOPLE_JSON = "res://map_dc/coronado/city_kit/traffic/room_people.json";
float rnd() { return (float)UtilityFunctions::randf(); }
const StringName &C_IDLE() { static const StringName s("ual/Counter_Idle_Loop"); return s; }
const StringName &C_SHOW() { static const StringName s("ual/Counter_Show"); return s; }
const StringName &C_GIVE() { static const StringName s("ual/Counter_Give"); return s; }
const StringName &TAKE() { static const StringName s("ual/Interact"); return s; }
const StringName &LOOK() { static const StringName s("ual/Idle_LookAround_Loop"); return s; }
const StringName &IDLE() { static const StringName s("ual/Idle_Loop"); return s; }
const StringName &NO() { static const StringName s("ual/Idle_No_Loop"); return s; }
// the pay: four moves, 1.4 s each: rung up, the money over, the goods over, taken
const float STEP_S = 1.4f;
} // namespace

void CityShops::set_world(Object *p_crowd, Object *p_player) {
	crowd_id = p_crowd ? (uint64_t)p_crowd->get_instance_id() : 0;
	player_id = p_player ? (uint64_t)p_player->get_instance_id() : 0;
}

void CityShops::_ready() {
	if (Engine::get_singleton()->is_editor_hint()) return;
	if (FileAccess::file_exists(PEOPLE_JSON)) {
		const Variant v = JSON::parse_string(FileAccess::get_file_as_string(PEOPLE_JSON));
		if (v.get_type() == Variant::DICTIONARY) { data = ((Dictionary)v).get("rooms", Dictionary()); loaded = true; }
	}
	if (!loaded) UtilityFunctions::push_warning("CityShops: no ", PEOPLE_JSON, " (run tools/city/rooms/room_people.gd)");
	set_process(true);
}

void CityShops::_exit_tree() {
	for (Shop &s : shops) close_shop(s);
	shops.clear();
}

CityShops::Spots CityShops::spots_of(const String &p_room) const {
	Spots sp;
	if (!data.has(p_room)) return sp;
	const Dictionary d = data[p_room];
	auto v3 = [](const Array &a) { return Vector3((float)(double)a[0], 0.0f, (float)(double)a[1]); };
	const Array st = d.get("staff", Array()), qu = d.get("queue", Array()), di = d.get("door_in", Array()), dout = d.get("door_out", Array()), br = d.get("browse", Array());
	if (st.size() < 3 || qu.size() < 3 || di.size() < 2 || dout.size() < 2) return sp;
	sp.kind = d.get("kind", ""); sp.name = d.get("name", ""); sp.chain = d.get("chain", "");
	if (d.get("staff_cast", Variant()).get_type() == Variant::ARRAY) sp.staff_cast = d["staff_cast"];
	sp.staff = v3(st); sp.staff_yaw = (float)(double)st[2];
	sp.queue = v3(qu); sp.queue_yaw = (float)(double)qu[2];
	sp.door_in = v3(di); sp.door_out = v3(dout);
	for (int k = 0; k < br.size(); k++) { const Array b = br[k]; if (b.size() >= 3) { sp.browse.push_back(v3(b)); sp.browse_yaw.push_back((float)(double)b[2]); } }
	const Array se = d.get("seats", Array());
	for (int k = 0; k < se.size(); k++) { const Array b = se[k]; if (b.size() >= 3) { sp.seats.push_back(v3(b)); sp.seat_yaw.push_back((float)(double)b[2]); } }
	sp.ok = true;
	return sp;
}

Vector3 CityShops::w(const Shop &s, const Vector3 &p_local) const { return s.xf.xform(p_local); }
float CityShops::wyaw(const Shop &s, float p_yaw) const {
	const Vector3 f = s.xf.basis.xform(Vector3(std::sin(p_yaw), 0.0f, std::cos(p_yaw)));
	return std::atan2(f.x, f.z);
}

// THE STAFF SPOT FREE OF FURNITURE (30 Nov, play test R11, reports/PLAYTEST_A.md; Yasin: "woman trapped inside prop",
// the cinema's clerk inside its soda fountain; the police desk's officer stood inside an office chair). A room's staff
// spot (traffic/room_people.json) was laid out before its furniture was last moved. When the shop opens, a body-sized
// upright capsule is tried at the spot against the room's collision (the bake's box for each piece of furniture); if it
// meets one, the nearest free place along his counter (a step back at a time, the counter still within STAFF_REACH m in
// front of him: his clip leans on it), else the nearest free place on his side of it, on the room's floor, within
// STAFF_SEARCH m, is his. STAFF_R: half a body's width; STAFF_BACK: room behind him at a seat's height for the lean of his idle clip (the police
// desk's officer leaned into the office chair behind him). Every number here is mine.
static constexpr float STAFF_WAIT = 3.0f, STAFF_SEARCH = 1.6f, STAFF_R = 0.2f, STAFF_BACK = 0.3f, STAFF_REACH = 1.0f;
int CityShops::staff_spot(Shop &s) {
	World3D *wd = get_viewport() ? get_viewport()->find_world_3d().ptr() : nullptr;
	PhysicsDirectSpaceState3D *ss = wd ? wd->get_direct_space_state() : nullptr;
	if (!ss) return 0;
	const Vector3 st = w(s, s.sp.staff), q = w(s, s.sp.queue);
	auto floor_at = [&](const Vector3 &p, float &r_y) {
		Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(Vector3(p.x, s.floor_y + 0.3f, p.z), Vector3(p.x, s.floor_y - 0.5f, p.z), 1);
		const Dictionary h = ss->intersect_ray(rq);
		if (h.is_empty()) return false;
		r_y = ((Vector3)h["position"]).y;
		return true;
	};
	float fy = 0.0f;
	if (!floor_at(st, fy)) return 0;      // (no floor under the spot: the room's collision is not there yet)
	const Vector3 back_dir(std::sin(wyaw(s, s.sp.staff_yaw)), 0.0f, std::cos(wyaw(s, s.sp.staff_yaw)));      // (he faces it: behind him is -back_dir)
	Ref<CapsuleShape3D> cap; cap.instantiate(); cap->set_radius(STAFF_R); cap->set_height(1.2f);
	Ref<PhysicsShapeQueryParameters3D> pq; pq.instantiate(); pq->set_shape(cap); pq->set_collision_mask(1);
	auto free_at = [&](const Vector3 &p) {
		float y = 0.0f;
		if (!floor_at(p, y) || std::fabs(y - fy) > 0.08f) return false;      // (on the room's own floor, not on a step or a prop)
		pq->set_transform(Transform3D(Basis(), Vector3(p.x, y + 0.35f + 0.6f, p.z)));      // (from 0.35 m up: a rug, a low step is not furniture)
		if (!ss->intersect_shape(pq, 1).is_empty()) return false;
		Ref<PhysicsRayQueryParameters3D> bq = PhysicsRayQueryParameters3D::create(Vector3(p.x, y + 0.6f, p.z), Vector3(p.x, y + 0.6f, p.z) - back_dir * STAFF_BACK, 1);
		return ss->intersect_ray(bq).is_empty();
	};
	// the counter in front of him: something within reach ahead at a counter's height (his clip leans on it)
	const Vector3 fwd = back_dir;
	auto counter_at = [&](const Vector3 &p) {
		Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(Vector3(p.x, fy + 0.9f, p.z), Vector3(p.x, fy + 0.9f, p.z) + fwd * STAFF_REACH, 1);
		return !ss->intersect_ray(rq).is_empty();
	};
	const bool had_counter = counter_at(st);
	if (free_at(st)) { s.staff_moved = 0; return 1; }
	Vector3 qd = q - st; qd.y = 0.0f;
	const float qn = qd.length();
	if (qn > 1e-3f) qd /= qn;
	Vector3 best; float best_d = 1e9f;
	// first along the counter (the same depth, then a step back at a time), with the counter still in front of him
	const Vector3 side = fwd.cross(Vector3(0, 1, 0)).normalized();
	for (int back = 0; back <= 3 && best_d > 1e8f; back++) {
		for (int k = 1; k * 0.15f <= STAFF_SEARCH && best_d > 1e8f; k++) {
			for (int sg = -1; sg <= 1; sg += 2) {
				const Vector3 c = st + side * (float)(sg * k) * 0.15f - fwd * (float)back * 0.15f;
				if (free_at(c) && (!had_counter || counter_at(c))) { best = c; best_d = c.distance_to(st); break; }
			}
		}
	}
	// else anywhere near on his side of it
	for (int ring = 1; best_d > 1e8f && ring * 0.15f <= STAFF_SEARCH; ring++) {
		const float r = ring * 0.15f;
		for (int a = 0; a < 24; a++) {
			const float an = (float)a * (6.2831853f / 24.0f);
			const Vector3 c = st + Vector3(std::sin(an) * r, 0.0f, std::cos(an) * r);
			if (qn > 1e-3f && (c - st).dot(qd) > 0.05f) continue;      // (not toward the customer: he stays behind his counter)
			if (r < best_d && free_at(c)) { best = c; best_d = r; }
		}
	}
	if (best_d > 1e8f) { s.staff_moved = -1; return 1; }
	if (OS::get_singleton()->is_stdout_verbose()) UtilityFunctions::print("CityShops: ", s.room, " staff spot moved out of furniture by ", best.distance_to(st), " m (counter ahead before: ", had_counter, ", now: ", counter_at(best), ")");
	s.sp.staff = s.xf.affine_inverse().xform(Vector3(best.x, st.y, best.z));
	s.staff_moved = 1;
	return 1;
}

// A SEAT'S REAL PLACE AND TOP (30 Nov, play test R11, reports/PLAYTEST_A.md; Yasin: "sunk in the bench ... sunk in the
// chair. its a game wide issue", "sitting on nothing"). The room's collision is one box a piece of furniture (the bake),
// as high as the chair's back: the seat's own top is not in it; and a room's seat spots (traffic/room_people.json) are
// not always over a seat (the police desk's lie under the desk's edge: he sat on the desk). Looked at once a seat, before
// anybody is sent to it: vertical lines against the triangles of the room's own meshes (the room's node: the parent of
// its collision body "room_col") at the spot and in rings round it out to SEAT_SEARCH m; the first place whose highest
// surface is a seat (SEAT_LO-SEAT_HI m over the foot of its piece of furniture: not a table, nothing over it) and is one also
// 8 cm round it is the seat: the spot is moved there and the crowd sits him on its top (CityCrowd::trav_seat_top).
static constexpr float SEAT_SEARCH = 0.5f, SEAT_LO = 0.3f, SEAT_HI = 0.72f;
static bool tri_down(const Vector3 &o, const Vector3 &a, const Vector3 &b, const Vector3 &c, float &r_y) {
	// a vertical line down through o (x, z) against the triangle: the height where it meets it
	const float d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z);
	if (std::fabs(d) < 1e-9f) return false;
	const float l1 = ((b.z - c.z) * (o.x - c.x) + (c.x - b.x) * (o.z - c.z)) / d;
	const float l2 = ((c.z - a.z) * (o.x - c.x) + (a.x - c.x) * (o.z - c.z)) / d;
	const float l3 = 1.0f - l1 - l2;
	if (l1 < 0.0f || l2 < 0.0f || l3 < 0.0f) return false;
	r_y = l1 * a.y + l2 * b.y + l3 * c.y;
	return true;
}
int CityShops::seat_top(Shop &s, int p_seat, float &r_y) {
	if (p_seat < 0 || p_seat >= (int)s.sp.seats.size()) return 2;
	if ((int)s.seat_top.size() != (int)s.sp.seats.size()) { s.seat_top.assign(s.sp.seats.size(), 0.0f); s.seat_top_st.assign(s.sp.seats.size(), 0); }
	if (s.seat_top_st[(size_t)p_seat] != 0) { r_y = s.seat_top[(size_t)p_seat]; return s.seat_top_st[(size_t)p_seat]; }
	World3D *wd = get_viewport() ? get_viewport()->find_world_3d().ptr() : nullptr;
	PhysicsDirectSpaceState3D *ss = wd ? wd->get_direct_space_state() : nullptr;
	if (!ss) return 0;
	const Vector3 at = w(s, s.sp.seats[(size_t)p_seat]);
	Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(Vector3(at.x, s.floor_y + 1.6f, at.z), Vector3(at.x, s.floor_y - 0.5f, at.z), 1);
	const Dictionary h = ss->intersect_ray(rq);
	if (h.is_empty()) return 0;      // (the room's collision not there yet)
	Node *col = Object::cast_to<Node>((Object *)h.get("collider", Variant()));
	Node3D *room = col && String(col->get_name()) == String("room_col") ? Object::cast_to<Node3D>(col->get_parent()) : nullptr;
	s.seat_top_st[(size_t)p_seat] = 3;
	if (!room) return 3;      // (no room's node to measure: unknown, sat as before)
	s.seat_top_st[(size_t)p_seat] = 2;
	// the triangles near the spot, in the world, from the floor up to 2.6 m over the room's origin (23 of the 55 rooms draw
	// their floor 0.2-1.3 m over it), each with the foot of its piece of furniture (its box's bottom: what it stands on)
	const float R = SEAT_SEARCH + 0.2f, lo = s.floor_y + 0.1f, hi = s.floor_y + 2.6f;
	std::vector<Vector3> tris; std::vector<float> foot;
	auto take = [&](const Ref<Mesh> &m, const Transform3D &x) {
		if (m.is_null()) return;
		const AABB wb = x.xform(m->get_aabb());
		if (at.x + R < wb.position.x || at.x - R > wb.position.x + wb.size.x || at.z + R < wb.position.z || at.z - R > wb.position.z + wb.size.z) return;
		if (wb.position.y > hi || wb.position.y + wb.size.y < lo) return;
		const PackedVector3Array f = m->get_faces();
		const Vector3 *fp = f.ptr();
		for (int64_t k = 0; k + 2 < f.size(); k += 3) {
			const Vector3 a = x.xform(fp[k]), b = x.xform(fp[k + 1]), c = x.xform(fp[k + 2]);
			if (std::max({ a.x, b.x, c.x }) < at.x - R || std::min({ a.x, b.x, c.x }) > at.x + R || std::max({ a.z, b.z, c.z }) < at.z - R || std::min({ a.z, b.z, c.z }) > at.z + R) continue;
			if (std::max({ a.y, b.y, c.y }) < lo || std::min({ a.y, b.y, c.y }) > hi) continue;
			tris.push_back(a); tris.push_back(b); tris.push_back(c); foot.push_back(wb.position.y);
		}
	};
	// the room's furniture only (its node "Props"; merged for the phone into props_one / props_two, still under it): the
	// shell has surfaces of its own over the floor (a plinth at 0.3 m was taken for a seat)
	Node *props = room->get_node_or_null(NodePath("Props"));
	if (!props) { s.seat_top_st[(size_t)p_seat] = 3; return 3; }
	const TypedArray<Node> gs = props->find_children("*", "GeometryInstance3D", true, false);
	for (int g = 0; g < gs.size(); g++) {
		GeometryInstance3D *gi = Object::cast_to<GeometryInstance3D>((Object *)gs[g]);
		if (!gi || !gi->is_visible_in_tree()) continue;      // (what is drawn: a hidden helper mesh is no seat)
		if (MeshInstance3D *mi = Object::cast_to<MeshInstance3D>(gi)) take(mi->get_mesh(), mi->get_global_transform());
		else if (MultiMeshInstance3D *mm = Object::cast_to<MultiMeshInstance3D>(gi)) {
			Ref<MultiMesh> mmr = mm->get_multimesh();
			if (mmr.is_null()) continue;
			const Transform3D gx = mm->get_global_transform();
			const int vis = mmr->get_visible_instance_count() < 0 ? mmr->get_instance_count() : mmr->get_visible_instance_count();
			for (int i = 0; i < vis; i++) {
				const Transform3D x = gx * mmr->get_instance_transform(i);
				if (Vector2(x.origin.x - at.x, x.origin.z - at.z).length() < R + 1.5f) take(mmr->get_mesh(), x);
			}
		}
	}
	// the highest surface over a point, and the foot of what it belongs to; -1e9 none
	auto top_at = [&](float x, float z, float &r_foot) {
		float best = -1e9f, y;
		const Vector3 o(x, 0.0f, z);
		for (size_t k = 0; k + 2 < tris.size(); k += 3)
			if (tri_down(o, tris[k], tris[k + 1], tris[k + 2], y) && y >= lo && y <= hi && y > best) { best = y; r_foot = foot[k / 3]; }
		return best;
	};
	auto seat_at = [&](float x, float z, float &r_top) {
		float ft = 0.0f, f2 = 0.0f;
		r_top = top_at(x, z, ft);
		if (r_top < ft + SEAT_LO || r_top > ft + SEAT_HI) return false;
		static const float OFF[4][2] = { { 0.08f, 0.0f }, { -0.08f, 0.0f }, { 0.0f, 0.08f }, { 0.0f, -0.08f } };
		for (const auto &o : OFF) { const float t2 = top_at(x + o[0], z + o[1], f2); if (std::fabs(t2 - r_top) > 0.06f) return false; }
		return true;
	};
	float top = 0.0f;
	Vector3 found; bool ok = false;
	if (seat_at(at.x, at.z, top)) { found = at; ok = true; }
	for (int ring = 1; !ok && ring * 0.1f <= SEAT_SEARCH + 1e-4f; ring++) {
		const float r = ring * 0.1f;
		float best_t = 0.0f; float best_d = 1e9f; Vector3 best_p;
		for (int a = 0; a < 16; a++) {
			const float an = (float)a * (6.2831853f / 16.0f);
			const float x = at.x + std::sin(an) * r, z = at.z + std::cos(an) * r;
			float t2;
			if (seat_at(x, z, t2) && r < best_d) { best_d = r; best_p = Vector3(x, at.y, z); best_t = t2; }
		}
		if (best_d < 1e8f) { found = best_p; top = best_t; ok = true; }
	}
	if (!ok) return 2;
	s.sp.seats[(size_t)p_seat] = s.xf.affine_inverse().xform(found);
	s.seat_top[(size_t)p_seat] = top; s.seat_top_st[(size_t)p_seat] = 1;
	r_y = top;
	return 1;
}

void CityShops::place_cashier(Shop &s) {
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	if (!cr) return;
	const String &p_room = s.room;
	s.cashier = cr->actor_place(w(s, s.sp.staff), 0, wyaw(s, s.sp.staff_yaw), 9);
	if (s.cashier < 0) return;
	cr->actor_stand(s.cashier, wyaw(s, s.sp.staff_yaw), C_IDLE(), -1.0, 0);
	// (29 Nov, Yasin: "do all of the uniforms and put them behind the counters") a chain's room: its clerk is one of the
	// cast's two shop clerks in the chain's uniform (tools/city/rooms/brands/make_uniform.py). Which of the two: the room's
	// name decides, so a branch always has the same one.
	// (29 Nov, Yasin: "go for all") a room that names who works there (staff_cast: the police desk's officers, the
	// emergency check-in's nurse): one of them, by the room's name, in the body's own clothes (their uniform is modelled)
	if (!s.sp.staff_cast.is_empty()) {
		const Dictionary who = s.sp.staff_cast[(int64_t)(p_room.hash() % (uint32_t)s.sp.staff_cast.size())];
		const String npc = who.get("npc", "");
		if (!npc.is_empty()) cr->set_actor_look(s.cashier, npc, String(), (bool)who.get("female", false));
	} else if (!s.sp.chain.is_empty()) {
		const bool her = (p_room.hash() & 1u) == 0u;
		const String npc = her ? String("npc_09") : String("npc_10");
		const String tex = String("res://assets/people/uniforms/") + s.sp.chain + String("/") + npc + String("_basecolor.jpg");
		if (ResourceLoader::get_singleton()->exists(tex)) cr->set_actor_look(s.cashier, npc, tex, her);
	}
}

void CityShops::open_shop(const String &p_room, const Transform3D &p_xf) {
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	if (!cr) return;
	Shop s; s.room = p_room; s.xf = p_xf; s.sp = spots_of(p_room);
	if (!s.sp.ok) return;
	s.floor_y = p_xf.origin.y + 0.02f;   // (the room's floor: 2 cm over its piece's ground, the interiors' rule)
	// (30 Nov, package A) the clerk is set down where no piece of furniture is (staff_spot); while the room's collision is
	// not there yet he waits for it, at most STAFF_WAIT s, and is then set down at the room's own spot as before
	if (staff_spot(s) == 0) s.staff_wait = STAFF_WAIT;
	else { place_cashier(s); if (s.cashier < 0) return; }
	s.next = 1.0f + 4.0f * rnd();
	static const char *const SERVES[] = { "cafe", "restaurant", "bar", "bakery", "fast_food", "diner", "ice_cream", "taqueria", "canteen", "taproom", "panaderia", "coffee" };
	for (const char *k : SERVES) if (s.sp.kind == k) s.serves = true;
	// people already sitting: about a third of the seats (one at least where there are seats), four at most
	s.seat_taken.assign(s.sp.seats.size(), 0);
	shops.push_back(s);
	if (shops.back().staff_wait <= 0.0f) place_sitters(shops.back());      // (else once the room's collision is there: shop_update)
}

// people already sitting: about a third of the seats (one at least where there are seats), four at most; (30 Nov,
// package A) each on a seat found in the room (seat_top: the spot moved onto it), none where no seat is
void CityShops::place_sitters(Shop &sh) {
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	if (!cr) return;
	const int want = std::min((int)sh.sp.seats.size() == 0 ? 0 : std::max(1, (int)sh.sp.seats.size() / 3), 4);
	for (int k = 0, tries = 0; k < want && tries < want + 8; tries++) {
		const int st = free_seat(sh);
		if (st < 0) break;
		float top = 0.0f;
		if (seat_top(sh, st, top) == 2) { sh.seat_taken[st] = 1; seat_tops_none++; continue; }      // (no seat there: nobody sits on nothing)
		const int wk = cr->actor_place(w(sh, sh.sp.seats[st]), 0, wyaw(sh, sh.sp.seat_yaw[st]), CityCrowd::R_SITTER);
		if (wk >= 0) seat(sh, wk, st, 30.0f + 90.0f * rnd(), true);
		k++;
	}
}

bool CityShops::open_room(const String &p_room, const Transform3D &p_xf) {
	const size_t n = shops.size();
	open_shop(p_room, p_xf);
	if (shops.size() == n) return false;
	shops.back().manual = true;
	return true;
}

void CityShops::close_shop(Shop &s) {
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	if (!cr) return;
	if (s.cashier >= 0) cr->actor_release(s.cashier);
	for (Customer &c : s.cust) if (c.walker >= 0 && cr->is_actor(c.walker)) cr->actor_release(c.walker);
	for (Sitter &t : s.sit) if (t.walker >= 0 && cr->is_actor(t.walker)) cr->actor_release(t.walker);
	s.cashier = -1; s.cust.clear(); s.sit.clear();
	CityPlayer *pl = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	if (s.pay_who == -1 && pl) pl->set_frozen(false);
}

// what a shop of a kind sells, and for how much (English; the helper language in r_tr)
String CityShops::price_item(const String &p_kind, int &r_price, String &r_tr) const {
	struct It { const char *kinds; const char *en; const char *tr; int price; };
	static const It ITEMS[] = {
		{ "cafe,coffee", "a coffee", "bir kahve", 4 }, { "bakery,panaderia,pastry", "some bread", "ekmek", 3 },
		{ "restaurant,diner,taqueria,fast_food,canteen,drive_thru", "a meal", "bir yemek", 9 },
		{ "bar,taproom,liquor,venue", "a drink", "bir içecek", 6 }, { "ice_cream", "an ice cream", "bir dondurma", 4 },
		{ "store,corner_shop,corner,bodega,grocery,discount,gas,market", "a snack", "atıştırmalık", 3 },
		{ "pharmacy,clinic,physio", "some medicine", "ilaç", 7 }, { "books,library,print", "a book", "bir kitap", 12 },
		{ "clothes,thrift,workwear", "a shirt", "bir gömlek", 20 }, { "shoes", "a pair of shoes", "bir çift ayakkabı", 35 },
		{ "sport,bike,bikes,gym", "a water bottle", "bir su şişesi", 5 }, { "souvenir,gallery", "a postcard", "bir kartpostal", 2 },
		{ "keys", "a key", "bir anahtar", 5 }, { "cleaners,laundry,laundromat,dry_cleaner", "clean clothes", "temiz giysiler", 8 },
	};
	for (const It &it : ITEMS) {
		const PackedStringArray ks = String(it.kinds).split(",");
		for (int k = 0; k < ks.size(); k++) if (p_kind == ks[k]) { r_price = it.price; r_tr = String::utf8(it.tr); return String(it.en); }
	}
	r_price = 5; r_tr = String::utf8("bir şey");
	return String("something");
}

bool CityShops::can_buy() const {
	CityPlayer *pl = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	if (!pl || !pl->is_visible_in_tree() || pl->is_frozen()) return false;
	const Vector3 pp = pl->get_global_position();
	for (const Shop &s : shops) {
		if (s.cashier < 0 || s.pay_who != -2) continue;
		const Vector3 q = w(s, s.sp.queue);
		if (Vector2(pp.x - q.x, pp.z - q.z).length() < 1.0f && std::fabs(pp.y - q.y) < 1.5f) return true;
	}
	return false;
}

bool CityShops::buy() {
	CityPlayer *pl = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	if (!pl || !can_buy()) return false;
	const Vector3 pp = pl->get_global_position();
	for (Shop &s : shops) {
		const Vector3 q = w(s, s.sp.queue);
		if (s.cashier < 0 || s.pay_who != -2 || Vector2(pp.x - q.x, pp.z - q.z).length() >= 1.0f) continue;
		if (purchase_screen) return open_purchase(s.cashier);
		s.pay_who = -1; s.pay_t = 0.0f; s.pay_step = 0; s.custom = false;
		buys++;
		return true;
	}
	return false;
}

bool CityShops::is_cashier(int p_walker) const {
	for (const Shop &s : shops) if (s.cashier == p_walker && p_walker >= 0) return true;
	return false;
}

// THE PURCHASE SCREEN's hook: the cashier waits for the player, facing him; the screen is told what the shop is
bool CityShops::open_purchase(int p_cashier) {
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	for (Shop &s : shops) {
		if (s.cashier != p_cashier || p_cashier < 0) continue;
		if (s.pay_who != -2) return false;   // (busy with a customer)
		s.pay_who = -3; s.pay_t = 0.0f; s.pay_step = 0;
		if (cr) cr->actor_stand(s.cashier, wyaw(s, s.sp.staff_yaw), C_IDLE(), -1.0, 0);
		int price = 0; String tr; const String item = price_item(s.sp.kind, price, tr);
		Dictionary d;
		d["room"] = s.room; d["kind"] = s.sp.kind; d["name"] = s.sp.name; d["cashier"] = s.cashier; d["item"] = item; d["item_tr"] = tr; d["price"] = price;
		screens++;
		emit_signal("purchase_requested", d);
		return true;
	}
	return false;
}

bool CityShops::complete_purchase(const String &p_item, const String &p_item_tr, int p_price) {
	for (Shop &s : shops) {
		if (s.pay_who != -3) continue;
		s.custom = true; s.c_item = p_item; s.c_tr = p_item_tr; s.c_price = std::max(p_price, 0);
		s.pay_who = -1; s.pay_t = 0.0f; s.pay_step = 0;
		buys++;
		return true;
	}
	return false;
}

void CityShops::cancel_purchase() {
	for (Shop &s : shops) if (s.pay_who == -3) { s.pay_who = -2; s.pay_t = 0.0f; s.pay_step = 0; }
}

// the pay at the counter, for a customer or the player: rung up, the money over, the goods over, taken (four moves)
void CityShops::pay_update(Shop &s, double p_delta) {
	CityCrowd *cr = Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id)));
	CityPlayer *pl = player_id ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	if (!cr || s.pay_who == -2 || s.pay_who == -3) return;   // (nobody paying; the purchase screen open: he waits)
	const float sy = wyaw(s, s.sp.staff_yaw), qy = wyaw(s, s.sp.queue_yaw);
	const bool player = s.pay_who == -1;
	s.pay_t += (float)p_delta;
	if (s.no_money && s.pay_t < 2.2f) return;   // (he shakes his head a moment, then it is over)
	const int step = s.no_money ? 3 : (int)(s.pay_t / STEP_S);
	if (step == s.pay_step && s.pay_t > 0.05f) return;
	s.pay_step = step;
	int price = 0; String tr; String item = price_item(s.sp.kind, price, tr);
	if (player && s.custom) { item = s.c_item; tr = s.c_tr; price = s.c_price; }
	CityGame *g = CityGame::get();
	if (player && step == 0 && g && g->get_money() < price) {   // not enough: he shakes his head
		cr->actor_stand(s.cashier, sy, NO(), -1.0, 0);
		if (CityHud *h = Object::cast_to<CityHud>(g->get_hud())) h->note(String("Not enough money (") + item + String(": $") + String::num_int64(price) + String(")"), String::utf8("Paran yetmiyor"), 2.5);
		refused++; s.no_money = true; s.pay_t = 0.0f;
		return;
	}
	switch (step) {
		case 0:   // rung up
			cr->actor_stand(s.cashier, sy, C_SHOW(), -2.0, 8101 + (int)(s.pay_t * 0.0f) + sales * 4);
			if (player && pl) pl->act(IDLE(), STEP_S, qy);
			break;
		case 1:   // the money over
			cr->actor_stand(s.cashier, sy, C_IDLE(), -1.0, 0);
			if (player && pl) pl->act(C_GIVE(), STEP_S, qy);
			else cr->actor_stand(s.pay_who, qy, C_GIVE(), -2.0, 8102 + sales * 4);
			break;
		case 2:   // the goods over
			cr->actor_stand(s.cashier, sy, C_GIVE(), -2.0, 8103 + sales * 4);
			if (player && pl) pl->act(TAKE(), STEP_S, qy);
			else cr->actor_stand(s.pay_who, qy, TAKE(), -2.0, 8104 + sales * 4);
			break;
		default:  // done
			if (player && g && !s.no_money) {
				g->add_money(-price);
				if (CityHud *h = Object::cast_to<CityHud>(g->get_hud())) h->note(String("Bought ") + item + String("  -$") + String::num_int64(price), tr + String::utf8(" aldın"), 2.5);
			}
			cr->actor_stand(s.cashier, sy, C_IDLE(), -1.0, 0);
			sales++;
			for (Customer &c : s.cust) {
				if (c.walker != s.pay_who) continue;
				int st = s.serves && rnd() < 0.6f ? free_seat(s) : -1;
				if (st >= 0) { float top = 0.0f; if (seat_top(s, st, top) == 2) { s.seat_taken[st] = 1; seat_tops_none++; st = -1; } }      // (30 Nov, package A: only to a real seat)
				if (st >= 0) {   // with what he bought, to a free seat a while
					Sitter t; t.walker = c.walker; t.seat = st; t.st = S_GO; t.stay = 25.0f + 50.0f * rnd();
					s.seat_taken[st] = 1; s.sit.push_back(t);
					cr->actor_go(c.walker, w(s, s.sp.seats[st]), 1.2, 0.15);
					if (CityCrowd::Actor *a = cr->actor_of(c.walker)) a->role = CityCrowd::R_SITTER;
					c.st = C_GONE;   // (a sitter now)
				} else { c.st = C_OUT; c.t = 0.0f; cr->actor_go(c.walker, w(s, s.sp.door_in), 1.3, 0.35); }
			}
			s.pay_who = -2; s.pay_t = 0.0f; s.pay_step = 0; s.no_money = false;
			break;
	}
}

void CityShops::shop_update(Shop &s, double p_delta) {
	CityCrowd *cr = Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id)));
	if (!cr) return;
	const float dt = (float)p_delta;
	if (s.staff_wait > 0.0f) {      // (30 Nov, package A) his spot looked at once the room's collision is there
		s.staff_wait -= dt;
		if (staff_spot(s) == 1 || s.staff_wait <= 0.0f) { s.staff_wait = 0.0f; place_cashier(s); place_sitters(s); }
		return;
	}
	if (s.cashier >= 0 && !cr->walker_alive(s.cashier)) s.cashier = -1;
	if (s.cashier < 0) return;
	// a new customer now and then, at the door
	s.next -= dt;
	if (s.next <= 0.0f && (int)s.cust.size() < MAX_CUSTOMERS) {
		const Vector3 at = w(s, s.sp.door_out), in = w(s, s.sp.door_in);
		const int c = cr->actor_place(at, 0, std::atan2(in.x - at.x, in.z - at.z), 10);
		if (c >= 0) { Customer cu; cu.walker = c; cu.st = C_IN; s.cust.push_back(cu); cr->actor_go(c, in, 1.25, 0.3); customers_in++; }
		s.next = 8.0f + 10.0f * rnd();
	}
	for (Customer &c : s.cust) {
		if (c.st == C_GONE) continue;
		if (!cr->walker_alive(c.walker) || !cr->is_actor(c.walker)) { c.st = C_GONE; continue; }
		c.t += dt;
		switch (c.st) {
			case C_IN:   // in at the door: to a shelf, or straight to the counter if there is none
				if (cr->actor_arrived(c.walker) || c.t > 12.0f) {
					if (!s.sp.browse.empty()) { c.spot = (int)(rnd() * (float)s.sp.browse.size()) % (int)s.sp.browse.size(); cr->actor_go(c.walker, w(s, s.sp.browse[c.spot]), 1.2, 0.25); c.st = C_BROWSE; }
					else { cr->actor_go(c.walker, w(s, s.sp.queue), 1.2, 0.2); c.st = C_QUEUE; }
					c.t = 0.0f;
				}
				break;
			case C_BROWSE:   // at the shelf: he looks along it a while
				if (cr->actor_arrived(c.walker) || c.t > 15.0f) {
					cr->actor_stand(c.walker, wyaw(s, s.sp.browse_yaw[c.spot]), LOOK(), -1.0, 0);
					c.look = 4.0f + 5.0f * rnd(); c.looks++; c.st = C_LOOK; c.t = 0.0f;
				}
				break;
			case C_LOOK:
				if (c.t > c.look) {
					if (c.looks < 2 && s.sp.browse.size() > 1 && rnd() < 0.5f) { c.spot = (c.spot + 1 + (int)(rnd() * (float)(s.sp.browse.size() - 1))) % (int)s.sp.browse.size(); cr->actor_go(c.walker, w(s, s.sp.browse[c.spot]), 1.2, 0.25); c.st = C_BROWSE; }
					else c.st = C_QUEUE;
					c.t = 0.0f;
					if (c.st == C_QUEUE) {   // to the counter, or behind whoever is at it
						bool taken = s.pay_who != -2;
						for (const Customer &o : s.cust) if (&o != &c && (o.st == C_QUEUE || o.st == C_PAY)) taken = true;
						const Vector3 q = w(s, s.sp.queue), back = s.xf.basis.xform(Vector3(-std::sin(s.sp.queue_yaw), 0.0f, -std::cos(s.sp.queue_yaw)));
						if (taken) { cr->actor_go(c.walker, q + back * 1.1f, 1.2, 0.2); c.st = C_WAIT; }
						else cr->actor_go(c.walker, q, 1.2, 0.2);
					}
				}
				break;
			case C_WAIT: {   // behind the one at the counter: forward when it is free
				bool taken = s.pay_who != -2;
				for (const Customer &o : s.cust) if (&o != &c && (o.st == C_QUEUE || o.st == C_PAY)) taken = true;
				if (cr->actor_arrived(c.walker) && cr->actor_role(c.walker) == 10) cr->actor_stand(c.walker, wyaw(s, s.sp.queue_yaw), IDLE(), -1.0, 0);
				if (!taken) { cr->actor_go(c.walker, w(s, s.sp.queue), 1.0, 0.2); c.st = C_QUEUE; c.t = 0.0f; }
			} break;
			case C_QUEUE:   // at the counter: his turn when the cashier is free
				if ((cr->actor_arrived(c.walker) || c.t > 15.0f) && s.pay_who == -2) {
					cr->actor_stand(c.walker, wyaw(s, s.sp.queue_yaw), IDLE(), -1.0, 0);
					s.pay_who = c.walker; s.pay_t = 0.0f; s.pay_step = 0; c.st = C_PAY; c.t = 0.0f;
				}
				break;
			case C_OUT:   // out of the door, onto the pavement, and on his way as anybody
				if (c.t < 30.0f && cr->actor_arrived(c.walker) && cr->walker_at(c.walker).distance_to(w(s, s.sp.door_in)) < 0.6f) { cr->actor_go(c.walker, w(s, s.sp.door_out), 1.3, 0.3); c.t = 30.0f; }
				else if (c.t > 30.0f && (cr->actor_arrived(c.walker) || c.t > 45.0f)) { cr->actor_free(c.walker); c.st = C_GONE; customers_out++; }
				break;
			default: break;
		}
	}
	s.cust.erase(std::remove_if(s.cust.begin(), s.cust.end(), [](const Customer &c) { return c.st == C_GONE; }), s.cust.end());
	pay_update(s, p_delta);
	sit_update(s, p_delta);
}

int CityShops::free_seat(const Shop &s) const {
	std::vector<int> fr;
	for (int k = 0; k < (int)s.seat_taken.size(); k++) if (!s.seat_taken[k]) fr.push_back(k);
	if (fr.empty()) return -1;
	return fr[(size_t)(rnd() * (float)fr.size()) % fr.size()];
}

// he sits: on the seat's spot, the floor's height, a sitting clip of his own (idle, a drink, a word, the phone)
void CityShops::seat(Shop &s, int p_walker, int p_seat, float p_stay, bool p_placed) {
	CityCrowd *cr = Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id)));
	if (!cr) return;
	static const StringName SITS[6] = { StringName("ual/Sitting_Idle_Loop"), StringName("ual/Sitting_Idle02_Loop"), StringName("ual/Sitting_Drink_Loop"), StringName("ual/Sitting_Talking_Loop"), StringName("ual/Sitting_Phone_Loop"), StringName("ual/Sitting_Text_Loop") };
	const int pick = (int)(rnd() * 6.0f) % 6;
	const StringName &clip = (s.serves && rnd() < 0.5f) ? SITS[2] : SITS[pick];
	cr->actor_seat(p_walker, s.floor_y, wyaw(s, s.sp.seat_yaw[p_seat]), clip);
	if (p_placed) { Sitter t; t.walker = p_walker; t.seat = p_seat; t.st = S_SIT; t.stay = p_stay; s.sit.push_back(t); }
	s.seat_taken[p_seat] = 1;
	sat_down++;
}

void CityShops::sit_update(Shop &s, double p_delta) {
	CityCrowd *cr = Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id)));
	if (!cr) return;
	static const StringName RISE("ual/Sitting_Exit");
	for (Sitter &t : s.sit) {
		if (t.st == S_DONE) continue;
		if (!cr->walker_alive(t.walker) || !cr->is_actor(t.walker)) { if (t.seat >= 0) s.seat_taken[t.seat] = 0; t.st = S_DONE; continue; }
		CityCrowd::Actor *a = cr->actor_of(t.walker);
		if (a && a->talking) continue;   // (talked to: he stays put)
		t.t += (float)p_delta;
		switch (t.st) {
			case S_GO:   // to his seat with what he bought
				if (cr->actor_arrived(t.walker) || t.t > 15.0f) { seat(s, t.walker, t.seat, t.stay, false); t.st = S_SIT; t.t = 0.0f; }
				break;
			case S_SIT:
				if (!t.top_sent) {      // (30 Nov, package A) his seat's real top, once the room is there to measure
					float top = 0.0f;
					const int st = seat_top(s, t.seat, top);
					if (st != 0) {
						t.top_sent = true;
#ifdef TRAV_IN_GAME
						if (st == 1) { cr->trav_seat_top(t.walker, top); seat_tops_sent++; }
#endif
					}
				}
				if (t.t > t.stay) { cr->actor_stand(t.walker, wyaw(s, s.sp.seat_yaw[t.seat]), RISE, -2.0, 7301 + got_up); t.st = S_RISE; t.t = 0.0f; }
				break;
			case S_RISE:   // up out of the seat; then out of the door
				if (t.t > 1.3f) {
#ifdef TRAV_IN_GAME
					cr->trav_seat_top(t.walker, -1e9f);
#endif
					if (a) a->seated = false;
					s.seat_taken[t.seat] = 0;
					cr->actor_go(t.walker, w(s, s.sp.door_in), 1.3, 0.35);
					t.st = S_LEAVE; t.t = 0.0f; got_up++;
				}
				break;
			case S_LEAVE:
				if (cr->actor_arrived(t.walker) || t.t > 20.0f) { cr->actor_go(t.walker, w(s, s.sp.door_out), 1.3, 0.3); t.st = S_GO + 10; t.t = 0.0f; }
				break;
			default:   // (13) out on the pavement: on his way as anybody
				if (cr->actor_arrived(t.walker) || t.t > 15.0f) { cr->actor_free(t.walker); t.st = S_DONE; customers_out++; }
				break;
		}
	}
	s.sit.erase(std::remove_if(s.sit.begin(), s.sit.end(), [](const Sitter &t) { return t.st == S_DONE; }), s.sit.end());
}

void CityShops::_process(double p_delta) {
	pm::Scope _pm(pm::SHOPS);   // (the slow-frame marks, perf_marks.h; 29 Nov drive-cost)
	CityCrowd *cr = crowd_id ? Object::cast_to<CityCrowd>(ObjectDB::get_instance(ObjectID(crowd_id))) : nullptr;
	if (!cr || !loaded) return;
	Vector3 cam;
	if (Viewport *vp = get_viewport()) if (Camera3D *c = vp->get_camera_3d()) cam = c->get_global_position();
	// which shops: the awake rooms nearest the camera (CityRooms), now and then
	scan_t -= (float)p_delta;
	if (scan_t <= 0.0f) {
		scan_t = 0.5f;
		CityRooms *rooms = nullptr;
		if (!rooms_id && get_tree()) { const TypedArray<Node> rs = get_tree()->get_nodes_in_group("city_rooms"); if (rs.size() > 0) rooms_id = Object::cast_to<Node>(rs[0])->get_instance_id(); }
		rooms = rooms_id ? Object::cast_to<CityRooms>(ObjectDB::get_instance(ObjectID(rooms_id))) : nullptr;
		std::vector<std::pair<String, Transform3D>> awake;
		if (rooms) rooms->awake_rooms(awake);
		struct Want { float d; int k; };
		std::vector<Want> want;
		for (int k = 0; k < (int)awake.size(); k++) {
			if (!data.has(awake[k].first)) continue;
			const float d = awake[k].second.origin.distance_to(cam);
			if (d < SHOP_M) want.push_back(Want{ d, k });
		}
		std::sort(want.begin(), want.end(), [](const Want &a, const Want &b) { return a.d < b.d; });
		if ((int)want.size() > MAX_SHOPS) want.resize(MAX_SHOPS);
		for (Shop &s : shops) {
			if (s.manual) continue;
			bool keep = false;
			for (const Want &q : want) if (awake[q.k].first == s.room && awake[q.k].second.origin.distance_squared_to(s.xf.origin) < 1.0f) keep = true;
			if (!keep) { close_shop(s); s.room = String(); }
		}
		shops.erase(std::remove_if(shops.begin(), shops.end(), [](const Shop &s) { return s.room.is_empty(); }), shops.end());
		for (const Want &q : want) {
			bool have = false;
			for (const Shop &s : shops) if (s.room == awake[q.k].first && s.xf.origin.distance_squared_to(awake[q.k].second.origin) < 1.0f) have = true;
			if (!have) open_shop(awake[q.k].first, awake[q.k].second);
		}
	}
	for (Shop &s : shops) shop_update(s, p_delta);
}

Array CityShops::shops_info() const {
	Array r;
	for (const Shop &s : shops) {
		Dictionary d;
		d["room"] = s.room; d["kind"] = s.sp.kind; d["cashier"] = s.cashier; d["paying"] = s.pay_who; d["step"] = s.pay_step;
		d["staff"] = w(s, s.sp.staff); d["queue"] = w(s, s.sp.queue); d["door_out"] = w(s, s.sp.door_out);
		Array cs; for (const Customer &c : s.cust) { Dictionary e; e["walker"] = c.walker; e["state"] = c.st; cs.push_back(e); }
		d["customers"] = cs;
		Array ss; for (const Sitter &t : s.sit) { Dictionary e; e["walker"] = t.walker; e["state"] = t.st; e["seat"] = t.seat; if (t.seat >= 0 && t.seat < (int)s.sp.seats.size()) e["at"] = w(s, s.sp.seats[(size_t)t.seat]); if (t.seat >= 0 && t.seat < (int)s.seat_top.size()) e["top"] = s.seat_top[(size_t)t.seat]; ss.push_back(e); }
		d["sitters"] = ss; d["seats"] = (int)s.sp.seats.size(); d["serves"] = s.serves; d["staff_moved"] = s.staff_moved; d["seat_tops_sent"] = seat_tops_sent; d["seat_tops_none"] = seat_tops_none;
		r.push_back(d);
	}
	return r;
}

Dictionary CityShops::stats() const {
	Dictionary d;
	d["shops"] = (int)shops.size(); d["sales"] = sales; d["buys"] = buys; d["refused"] = refused; d["customers_in"] = customers_in; d["customers_out"] = customers_out; d["sat_down"] = sat_down; d["got_up"] = got_up; d["screens"] = screens; d["loaded"] = loaded; d["rooms_known"] = data.size();
	return d;
}

void CityShops::_bind_methods() {
	ClassDB::bind_method(D_METHOD("set_world", "crowd", "player"), &CityShops::set_world);
	ClassDB::bind_method(D_METHOD("can_buy"), &CityShops::can_buy);
	ClassDB::bind_method(D_METHOD("buy"), &CityShops::buy);
	ClassDB::bind_method(D_METHOD("open_room", "room", "xf"), &CityShops::open_room);
	ClassDB::bind_method(D_METHOD("shops_info"), &CityShops::shops_info);
	ClassDB::bind_method(D_METHOD("stats"), &CityShops::stats);
	ClassDB::bind_method(D_METHOD("set_purchase_screen", "on"), &CityShops::set_purchase_screen);
	ClassDB::bind_method(D_METHOD("get_purchase_screen"), &CityShops::get_purchase_screen);
	ClassDB::bind_method(D_METHOD("open_purchase", "cashier"), &CityShops::open_purchase);
	ClassDB::bind_method(D_METHOD("complete_purchase", "item", "item_tr", "price"), &CityShops::complete_purchase);
	ClassDB::bind_method(D_METHOD("cancel_purchase"), &CityShops::cancel_purchase);
	ClassDB::bind_method(D_METHOD("is_cashier", "walker"), &CityShops::is_cashier);
	ADD_PROPERTY(PropertyInfo(Variant::BOOL, "purchase_screen"), "set_purchase_screen", "get_purchase_screen");
	ADD_SIGNAL(MethodInfo("purchase_requested", PropertyInfo(Variant::DICTIONARY, "shop")));
}
