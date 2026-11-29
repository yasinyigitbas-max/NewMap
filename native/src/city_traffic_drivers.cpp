// The drivers at the wheel of the nearest moving cars (29 Nov 2026, the car-life job: "Drivers sitting idle and using a
// phone at the wheel"). Until now nobody was drawn in a traffic car. The cars of the near-model band (the few nearest,
// within near_r: CityTraffic draws them with their near model) get a driver: one of the new people (res://traversal/npc,
// a TravBody with its NPC character, lite, no collision layer, as the crowd makes them), seated by its own TravCar
// (native/traversal/src/trav_car.*) on the car's marks (vehicles/car_marks.json). A seat is a small node of its own that
// follows the row's pose as drawn (put_row's axes); the driver's TravCar reads it like any car. One car in four (by its
// id) has a driver on the phone: texting or on a call. All of these choices are mine.
// Cheap on purpose: at most four (the near band's own count), the lite body, none beyond near_r (the crowd turns its
// modifiers off past 22 m; nothing is drawn here beyond it either). A slot left empty is hidden and not processed.
#include "city_traffic.h"
#include "perf_marks.h"

#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/class_db_singleton.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/resource_loader.hpp>

#include "car_models.h"

#include <cmath>
#include <vector>

namespace godot {

namespace {
const Dictionary &marks_all() {
	static Dictionary *all = nullptr;      // (never destroyed: a static Godot value outlives the engine and aborts the quit)
	if (!all) {
		all = new Dictionary();
		const Variant v = JSON::parse_string(FileAccess::get_file_as_string("res://vehicles/car_marks.json"));
		if (v.get_type() == Variant::DICTIONARY) *all = v;
	}
	return *all;
}
const std::vector<String> &npc_ids() {
	static std::vector<String> *ids_p = new std::vector<String>();
	std::vector<String> &ids = *ids_p;
	if (ids.empty()) {
		ResourceLoader *rl = ResourceLoader::get_singleton();
		for (int n = 1; n <= 60; n++) {
			const String id = String("npc_") + String::num_int64(n).pad_zeros(2);
			if (rl->exists(String("res://traversal/npc/") + id + String(".scn"))) ids.push_back(id);
		}
	}
	return ids;
}
}

void CityTraffic::wheel_men_update(const int32_t *p_rows, const float (*p_pose)[8], int p_n) {
	pm::Scope _pm(pm::TRF_DRIVERS);   // (the slow-frame marks, perf_marks.h; 29 Nov drive-cost)
	ClassDBSingleton *db = ClassDBSingleton::get_singleton();
	const bool can = wheel_men_on && db->class_exists("TravBody") && db->class_exists("TravNpcCharacter") && db->class_exists("TravCar") && !npc_ids().empty();
	bool used[4] = { false, false, false, false };
	bool taken[16] = { false };
	if (can) {
		// keep a driver in the car he is in; seat the rest in the cars left
		for (int pass = 0; pass < 2; pass++) {
			for (int q = 0; q < p_n && q < 16; q++) {
				if (taken[q]) continue;
				const Row &r = now.rows[p_rows[q]];
				if (r.model >= cm::N_MODELS) continue;
				const Dictionary mk = marks_all().get(cm::MODELS[r.model].id, Dictionary());
				if (!mk.has("seat_hips")) continue;
				int slot = -1;
				for (int s = 0; s < 4 && slot < 0; s++) if (!used[s] && (pass == 0 ? wheel_men[s].id == r.id : wheel_men[s].id < 0 || wheel_men[s].id == -2)) slot = s;
				if (pass == 1 && slot < 0) for (int s = 0; s < 4 && slot < 0; s++) if (!used[s] && wheel_men[s].id != r.id) {
					bool still = false;     // (a slot whose car is still near stays with it)
					for (int k = 0; k < p_n; k++) if (now.rows[p_rows[k]].id == wheel_men[s].id) still = true;
					if (!still) slot = s;
				}
				if (slot < 0) continue;
				WheelMan &w = wheel_men[slot];
				used[slot] = true; taken[q] = true;
				if (!w.body) {     // made once, kept
					w.seat = memnew(Node3D);
					w.seat->set_name(String("WheelSeat") + String::num_int64(slot));
					add_child(w.seat);
					w.seat->set_as_top_level(true);
					w.body = Object::cast_to<CharacterBody3D>((Object *)db->instantiate("TravBody"));
					w.body->set_name(String("WheelMan") + String::num_int64(slot));
					w.body->set_collision_layer(0);
					w.body->set_collision_mask(0);
					add_child(w.body);
					const char *parts[2][2] = { { "TravNpcCharacter", "Character" }, { "TravCar", "Car" } };
					for (int j = 0; j < 2; j++) {
						Node *n = Object::cast_to<Node>((Object *)db->instantiate(parts[j][0]));
						n->set_name(parts[j][1]);
						n->set("body", w.body);
						if (j == 0) n->set("model_path", String("res://traversal/npc/") + npc_ids()[(size_t)((slot * 11 + 5) % (int)npc_ids().size())] + String(".scn"));
						w.body->add_child(n);
					}
					if (w.body->has_method("show_capsule")) w.body->call("show_capsule", false);
					w.body->set("lite", true);
				}
				// the seat where the car is drawn (put_row's axes: left, up, forward)
				const float *p = p_pose[p_rows[q]];
				const float cpi = std::cos(p[4]), spi = std::sin(p[4]), cy = std::cos(p[3]), sy = std::sin(p[3]);
				const Vector3 f(sy * cpi, spi, cy * cpi);
				Vector3 l(f.z, 0.0f, -f.x);
				if (l.length() < 1e-4f) l = Vector3(cy, 0.0f, -sy);
				l.normalize();
				const Vector3 u = f.cross(l);
				// (29 Nov, run on the baked streets: tests/traffic/test_wheel_men.gd) the body is moved at the physics tick from the
				// seat as it was then; the car is drawn every frame: between ticks the driver trailed his car by a tick's travel
				// (0.38 m on average when drawn faster than the ticks). He is carried with his seat here, every drawn frame; the next
				// tick puts him where his move says, on the same seat.
				const Transform3D seat_was = w.seat->get_global_transform();
				const Transform3D seat_now(Basis(l, u, f), Vector3(p[0], p[1], p[2]));
				w.seat->set_global_transform(seat_now);
				if (w.id == r.id && w.model == (int)r.model) {
					w.body->set_global_transform(seat_now * seat_was.affine_inverse() * w.body->get_global_transform());
					// a new driver is shown once a tick has put him in his seat (before it he stood where the slot's last car was)
					if (!w.body->is_visible() && Engine::get_singleton()->get_physics_frames() > w.shown_at + 1) w.body->set_visible(true);
				}
				if (w.id != r.id || w.model != (int)r.model) {
					w.seat->set_meta("car_marks", mk);
					w.body->set_visible(false);
					w.shown_at = Engine::get_singleton()->get_physics_frames();
					w.body->set_process_mode(Node::PROCESS_MODE_INHERIT);
					if (Node *tc = w.body->get_node_or_null(NodePath("Car"))) { tc->call("leave_car"); tc->call("sit_in", w.seat, 0); }
					// one car in four: its driver on the phone, texting or on a call (by its id; mine)
					const uint32_t h = (uint32_t)r.id * 2654435761u;
					w.body->set("phone", (h >> 28) < 2 ? 1 : ((h >> 28) < 4 ? 2 : 0));
					w.id = r.id; w.model = (int)r.model;
				}
			}
		}
	}
	for (int s = 0; s < 4; s++) {
		if (used[s] || !wheel_men[s].body) continue;
		WheelMan &w = wheel_men[s];
		if (w.id == -1) continue;
		if (Node *tc = w.body->get_node_or_null(NodePath("Car"))) tc->call("leave_car");
		w.body->set_visible(false);
		w.body->set_process_mode(Node::PROCESS_MODE_DISABLED);
		w.id = -1; w.model = -1;
	}
}

} // namespace godot
