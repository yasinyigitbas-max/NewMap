// THE WALK LINES for any system (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2,
// "finds where a new game sets you down -> the walk graph directly"). The pavements and crossings of streets.bin
// (tools/city/traffic/make_streets.gd): lines of points between corner nodes, each with its half width, its zone, and for
// a crossing its signal phase and how far its kerbs are from its ends.
// Before, only the crowd read them (pc::Crowd::build), and a new game, the phone map and the places' bake asked the crowd.
// Now the graph is built here: walkg::Graph (the bake builds its own from the streets it is given), and one shared graph
// read once from the game's streets.bin for the new game's start, the crowd's pavement_near, the phone map, and later
// the new crowd. The building, the nearest line and the point along it are the crowd's own code, moved unchanged
// (ped_crowd.cpp: Crowd::build, nearest_walk, at). Plain statics only (a Godot type as a static breaks the library's
// load on Windows).
#pragma once

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_vector2_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <cstdint>
#include <vector>

namespace sg { struct StreetData; }

namespace walkg {

// one line of the walk graph (pc::Seg's fields, the crowd's own)
struct Seg {
	int32_t a = 0, b = 0;       // walk graph nodes
	int32_t kind = 0;           // 0 pavement, 1 crossing
	int32_t zone = 0;           // 0 quiet, 1 ordinary, 2 busy (high street, centre, strip), 3 the promenade, 4 a main road
	int32_t node = -1;          // a crossing's junction (its signal clock), -1 = none
	int32_t phase = -1;         // the clock phase of the traffic it crosses, -1 = no signal
	int32_t p0 = 0, np = 0;     // its points (np 0: a line too short or broken: not walked)
	float len = 0, hw = 0.75f;  // length, half width people may use
	float mx = 0, mz = 0;       // its middle
	float ka = 1.0f, kb = 1.0f; // a crossing: how far from its two ends the kerbs are (the pavement's half width there)
};

struct Graph {
	std::vector<float> node_xz;   // 2 per node: x, z
	std::vector<float> pts;       // 3 per point
	std::vector<float> pts_s;     // each point's distance along its line
	std::vector<Seg> segs;
	std::vector<std::vector<int32_t>> node_segs;
	bool ok = false;
	// built from a streets file's data (Crowd::build's graph); false if it has no walk lines
	bool build(const sg::StreetData &p_d);
	// the point p_u metres along line S, p_ls to its left, and the way it runs there (Crowd::at)
	void at(const Seg &S, float p_u, float p_ls, int &r_hint, float &r_x, float &r_y, float &r_z, float &r_tx, float &r_tz) const;
	// the nearest pavement line (crossings left out) within max_d (Crowd::nearest_walk): its number, or -1
	int nearest(float p_x, float p_z, float max_d, float &r_u, float &r_d, float &r_px, float &r_pz, float &r_py) const;
};

// THE SHARED GRAPH: read once from the game's streets (the first call's path wins). True when it is there.
bool load(const godot::String &p_streets = "res://map_dc/coronado/city_kit/traffic/streets.bin");
bool loaded();
const Graph &graph();
// The nearest pavement (crossings left out) within p_max_d of p_at: {ok, at, yaw, half_width, side}; "side" is the
// left of the way the line runs (which side the road is on is the caller's to try). {ok: false} when none.
godot::Dictionary pavement_near(const godot::Vector3 &p_at, double p_max_d);
// Whether line p_seg is a usable pavement (a place in the places file leaves from one: Crowd::set_places' rule).
bool usable_pavement(int p_seg);
// The phone's map: pavements (0) or crossings (1) as (x, z) pairs, a point every 6 m or so along each line
// (CityCrowd::map_lines, moved; lines too short to walk are left out).
godot::PackedVector2Array map_lines(int p_kind);
// (tools: the collision-hole audit) a point every p_step m along every line (CityCrowd::walk_points, moved), and the same
// swept across each line's width less p_margin every p_across m: {points, kinds (0 pavement, 1 crossing)}
// (CityCrowd::walk_points_across, moved; lines too short to walk are left out)
godot::PackedVector3Array walk_points(double p_step);
godot::Dictionary walk_points_across(double p_step, double p_across, double p_margin);

} // namespace walkg

namespace godot {

// The walk lines for GDScript (the tests): WalkGraph.pavement_near(at, max_d), WalkGraph.map_lines(kind)
class WalkGraph : public Object {
	GDCLASS(WalkGraph, Object)

protected:
	static void _bind_methods();

public:
	static Dictionary pavement_near(const Vector3 &p_at, double p_max_d) { walkg::load(); return walkg::pavement_near(p_at, p_max_d); }
	static PackedVector2Array map_lines(int p_kind) { walkg::load(); return walkg::map_lines(p_kind); }
	static PackedVector3Array walk_points(double p_step) { walkg::load(); return walkg::walk_points(p_step); }
	static Dictionary walk_points_across(double p_step, double p_across, double p_margin) { walkg::load(); return walkg::walk_points_across(p_step, p_across, p_margin); }
};

} // namespace godot
