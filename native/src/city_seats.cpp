// The benches the player can sit on (city_seats.h). The picking is CityCrowd::trav_benches' own, moved unchanged
// (city_crowd_trav.cpp, 1 Dec 2026); the places are the shared ones (world_places.h).
#include "city_seats.h"
#include "world_places.h"
#include "trav_probe.h"

#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/dictionary.hpp>

#include <cmath>

using namespace godot;

void CitySeats::_physics_process(double p_delta) {
	if (tick-- > 0) return;
	tick = 60;
	if (!wplaces::load()) return;
	const std::vector<pc::Place> &places = wplaces::all();
	Node3D *pl = player_id ? Object::cast_to<Node3D>(ObjectDB::get_instance(ObjectID(player_id))) : nullptr;
	Object *crowd = crowd_id ? ObjectDB::get_instance(ObjectID(crowd_id)) : nullptr;
	if (crowd && !crowd->has_method("place_taken")) crowd = nullptr;
	int pick[4] = { -1, -1, -1, -1 }; float pd[4] = { 1e9f, 1e9f, 1e9f, 1e9f };
	if (pl) {
		const Vector3 at = pl->get_global_position();
		const int np = (int)places.size();
		for (int k = 0; k < np; k++) {
			const pc::Place &P = places[(size_t)k];
			if (P.kind != pc::PL_BENCH) continue;
			const float dx = P.x - at.x, dz = P.z - at.z, d = dx * dx + dz * dz;
			if (d > 30.0f * 30.0f) continue;
			if (crowd && (bool)crowd->call("place_taken", k)) continue;   // (somebody of the crowd sits there)
			for (int q = 0; q < 4; q++) if (d < pd[q]) { for (int r = 3; r > q; r--) { pd[r] = pd[r - 1]; pick[r] = pick[r - 1]; } pd[q] = d; pick[q] = k; break; }
		}
	}
	for (int q = 0; q < 4; q++) {
		if (pick[q] < 0) { if (mark[q] && mark[q]->is_in_group("tl_seat")) mark[q]->remove_from_group("tl_seat"); continue; }
		if (!mark[q]) { mark[q] = memnew(Node3D); mark[q]->set_meta("desk", false); mark[q]->set_meta("side", Vector3()); add_child(mark[q]); }
		const pc::Place &P = places[(size_t)pick[q]];
		float y = P.y;
		Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(Vector3(P.ax, P.y + 1.5f, P.az), Vector3(P.ax, P.y - 2.0f, P.az), 1);
		const Dictionary hit = TRAV_RAY(this, rq);
		if (!hit.is_empty() && !P.only_there) y = ((Vector3)hit["position"]).y;   // (29 Nov: a seat nobody walks to has its pavement far off: its own ground, the prop's foot)
		const Vector3 f(std::sin(P.yaw), 0, std::cos(P.yaw));
		mark[q]->set_global_transform(Transform3D(Basis::looking_at(-f, Vector3(0, 1, 0)), Vector3(P.x, y, P.z)));
		if (!mark[q]->is_in_group("tl_seat")) mark[q]->add_to_group("tl_seat");
	}
}

void CitySeats::_bind_methods() {
	ClassDB::bind_method(D_METHOD("set_player", "player"), &CitySeats::set_player);
	ClassDB::bind_method(D_METHOD("set_crowd", "crowd"), &CitySeats::set_crowd);
}
