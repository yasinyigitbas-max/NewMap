// THE PLACES for any system (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2). The places
// file (places.bin, tools/city/traffic/make_places.gd; its format is ped_places.h): homes, shops, the beach, parks, bus
// stops, benches, cafes... each with where one ends up and the pavement one leaves from, and the shops' names; and the
// player's home (map_dc/coronado/city_kit/player_home.json).
// Before, only the crowd read them (CityCrowd::load, Crowd::set_places), and the phone map (its shops) and the player's
// benches asked the crowd; with no crowd there were none. Now they are read once here, kept by the same rule as the crowd
// kept them (a place must leave from a usable pavement of the walk lines, walk_graph.h); the map and the benches ask
// them, the crowd's own map_rooms / room_name too (one answer), and later the new crowd.
// Plain statics only (a Godot type as a static breaks the library's load on Windows).
#pragma once

#include "ped_places.h"

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/string.hpp>

#include <string>
#include <vector>

namespace wplaces {

// Reads the places once (the first call's path wins; the walk lines are read first). True when they are there.
bool load(const godot::String &p_places = "res://map_dc/coronado/city_kit/traffic/places.bin");
bool loaded();
// The places kept, in the file's order (the crowd's own numbering of them: Crowd::places before its work spots).
const std::vector<pc::Place> &all();
// The shops' names (Place::name is an index into it).
const std::vector<std::string> &names();
// The phone's map: every shop as (x, z, its kind), then the player's home as (x, z, 100) (CityCrowd::map_rooms, moved).
godot::PackedVector3Array map_rooms();
// The name of pin p_i of map_rooms (CityCrowd::room_name, moved).
godot::String room_name(int p_i);

} // namespace wplaces

namespace godot {

// The places for GDScript (the tests): WorldPlaces.map_rooms(), WorldPlaces.room_name(i)
class WorldPlaces : public Object {
	GDCLASS(WorldPlaces, Object)

protected:
	static void _bind_methods();

public:
	static PackedVector3Array map_rooms() { wplaces::load(); return wplaces::map_rooms(); }
	static String room_name(int p_i) { wplaces::load(); return wplaces::room_name(p_i); }
};

} // namespace godot
