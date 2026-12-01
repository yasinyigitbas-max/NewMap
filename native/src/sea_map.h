// THE SEA MAP for any system (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2). The water's
// depth round the island from tools/city/look/sea_map.png + .json (make_sea.py: 8 m a texel; green = water, red = depth).
// Before, only the crowd read it (CityCrowd::load_sea, sea_depth), and the city's sound asked the crowd where the water
// was; with the crowd cut the sound would have heard no sea. Now it is read once here; the crowd (until it goes) and the
// sound ask it.
// Plain statics only (a Godot type as a static breaks the library's load on Windows: perf_marks.h).
#pragma once

#include <godot_cpp/variant/string.hpp>

namespace seamap {

// Reads the map once (the first call's path wins; on the main thread: it loads a texture). Later calls do nothing.
void load(const godot::String &p_png = "res://tools/city/look/sea_map.png");
// Whether the map was read (the crowd sends people swimming only then).
bool loaded();
// Metres of water at a place (0 = land, or the map not read).
float depth(float p_x, float p_z);

} // namespace seamap
