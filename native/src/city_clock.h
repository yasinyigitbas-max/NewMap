// THE GAME'S ONE CLOCK (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2, "keeps the hour,
// weekday and rain -> a game clock (sky, traffic, shops, sound read it)").
//
// Before, the crowd kept the hour, the weekday and the rain, and the sky, the sound, the talk and the traffic read them
// from the crowd. The game (CityGame) kept an hour of its own, which the rig copied into the crowd and the traffic every
// 2 s. Nobody set the weekday, so the crowd lived every day as a Wednesday.
//
// Now there is one clock. The game moves it (one game hour is ten real minutes; day 1 is Saturday 24 Oct 2026, saved with
// the slot). Without the game (the rig's measuring runs, the tests) it stands where it is set. Every system reads it here;
// GDScript sets and reads it through CityClock's static methods.
//
// Plain statics only (a Godot type as a static breaks the library's load on Windows: perf_marks.h).
#pragma once

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/core/class_db.hpp>

#include <algorithm>
#include <cmath>

namespace clk {

inline double hour = 12.0;   // the time of day, 0 to 24
// The game's day count; day 1 is Saturday 24 Oct 2026. It starts on day 5 (a Wednesday) when nothing sets it, so a run
// without the game lives the same day as the crowd did before (its weekday 2).
inline int day = 5;
inline double rain = 0.0;    // 0 dry .. 1 raining

// The weekday, 0 Monday .. 6 Sunday (the crowd's own count: ped_goals.cpp).
inline int weekday() { return ((day + 4) % 7 + 7) % 7; }
inline void set_hour(double p_h) { hour = std::fmod(std::fmod(p_h, 24.0) + 24.0, 24.0); }
inline void set_day(int p_d) { day = std::max(p_d, 1); }
// The same week, on the day with that weekday (0 Monday .. 6 Sunday).
inline void set_weekday(int p_w) {
	day += ((p_w % 7) + 7) % 7 - weekday();
	if (day < 1) day += 7;
}
// Moves the clock on by p_hours; the day turns at midnight.
inline void advance(double p_hours) {
	hour += p_hours;
	while (hour >= 24.0) { hour -= 24.0; day++; }
}

} // namespace clk

namespace godot {

// The clock for GDScript (the rig, the tests): CityClock.set_hour(10.0), CityClock.get_weekday(), ...
class CityClock : public Object {
	GDCLASS(CityClock, Object)

protected:
	static void _bind_methods();

public:
	static double get_hour() { return clk::hour; }
	static void set_hour(double p_h) { clk::set_hour(p_h); }
	static int get_day() { return clk::day; }
	static void set_day(int p_d) { clk::set_day(p_d); }
	static int get_weekday() { return clk::weekday(); }
	static void set_weekday(int p_w) { clk::set_weekday(p_w); }
	static double get_rain() { return clk::rain; }
	static void set_rain(double p_r) { clk::rain = std::clamp(p_r, 0.0, 1.0); }
	static void advance(double p_hours) { clk::advance(p_hours); }
};

} // namespace godot
