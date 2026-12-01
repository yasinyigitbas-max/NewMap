// THE WALK LINES for any system (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2,
// "finds where a new game sets you down -> the walk graph directly"). The pavements and crossings of streets.bin
// (tools/city/traffic/make_streets.gd): lines of points between corner nodes, each with its half width.
// Before, only the crowd read them (pc::Crowd::build), and a new game asked the crowd for the pavement nearest the city
// centre (CityCrowd::pavement_near): with no crowd, nobody was set down. Now they are read once here; the new game asks
// them, the crowd's own pavement_near too (one answer), and later the phone map and the new crowd.
// The reading, the nearest line and the point along it are the crowd's own code, moved unchanged (ped_crowd.cpp:
// Crowd::build, nearest_walk, at). Plain statics only (a Godot type as a static breaks the library's load on Windows).
#pragma once

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_vector2_array.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector3.hpp>

namespace walkg {

// Reads the walk lines once (the first call's path wins). Later calls do nothing. True when they are there.
bool load(const godot::String &p_streets = "res://map_dc/coronado/city_kit/traffic/streets.bin");
bool loaded();
// The nearest pavement (crossings left out) within p_max_d of p_at: {ok, at, yaw, half_width, side}; "side" is the
// left of the way the line runs (which side the road is on is the caller's to try). {ok: false} when none.
godot::Dictionary pavement_near(const godot::Vector3 &p_at, double p_max_d);
// Whether line p_seg is a usable pavement (a place in the places file leaves from one: Crowd::set_places' rule).
bool usable_pavement(int p_seg);
// The phone's map: pavements (0) or crossings (1) as (x, z) pairs, a point every 6 m or so along each line
// (CityCrowd::map_lines, moved; lines too short to walk are left out).
godot::PackedVector2Array map_lines(int p_kind);

} // namespace walkg

namespace godot {

// The walk lines for GDScript (the tests): WalkGraph.pavement_near(at, max_d)
class WalkGraph : public Object {
	GDCLASS(WalkGraph, Object)

protected:
	static void _bind_methods();

public:
	static Dictionary pavement_near(const Vector3 &p_at, double p_max_d) { walkg::load(); return walkg::pavement_near(p_at, p_max_d); }
	static PackedVector2Array map_lines(int p_kind) { walkg::load(); return walkg::map_lines(p_kind); }
};

} // namespace godot
