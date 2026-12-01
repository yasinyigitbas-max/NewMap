// CitySeats: the benches the player can sit on (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md
// section 2, "finds the benches you can sit on -> the places data directly").
// Once a second the 4 nearest free benches within 30 m of the player (the places file, world_places.h) each get a seat
// mark: a node in the group "tl_seat", at the bench's seat (on the ground's height under its pavement point unless nobody
// walks there), facing out, which his sitting (TravInteract) looks for. A bench somebody sits on is not free: the crowd
// given (set_crowd) answers place_taken by name; with no crowd every bench is free.
// Before, the crowd did this (CityCrowd::trav_benches, only with its new bodies on); moved here unchanged, made by the world
// (tools/city/rig/rig.gd).
#pragma once

#include <godot_cpp/classes/node3d.hpp>

#include <cstdint>

namespace godot {

class CitySeats : public Node3D {
	GDCLASS(CitySeats, Node3D)

	uint64_t player_id = 0, crowd_id = 0;
	Node3D *mark[4] = { nullptr, nullptr, nullptr, nullptr };
	int tick = 0;

protected:
	static void _bind_methods();

public:
	void set_player(Object *p_player) { player_id = p_player ? (uint64_t)p_player->get_instance_id() : 0; }
	void set_crowd(Object *p_crowd) { crowd_id = p_crowd ? (uint64_t)p_crowd->get_instance_id() : 0; }
	void _physics_process(double p_delta) override;
};

} // namespace godot
