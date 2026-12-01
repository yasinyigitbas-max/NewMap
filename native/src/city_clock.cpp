// The game's one clock for GDScript (city_clock.h).
#include "city_clock.h"

using namespace godot;

void CityClock::_bind_methods() {
	ClassDB::bind_static_method("CityClock", D_METHOD("get_hour"), &CityClock::get_hour);
	ClassDB::bind_static_method("CityClock", D_METHOD("set_hour", "hour"), &CityClock::set_hour);
	ClassDB::bind_static_method("CityClock", D_METHOD("get_day"), &CityClock::get_day);
	ClassDB::bind_static_method("CityClock", D_METHOD("set_day", "day"), &CityClock::set_day);
	ClassDB::bind_static_method("CityClock", D_METHOD("get_weekday"), &CityClock::get_weekday);
	ClassDB::bind_static_method("CityClock", D_METHOD("set_weekday", "weekday"), &CityClock::set_weekday);
	ClassDB::bind_static_method("CityClock", D_METHOD("get_rain"), &CityClock::get_rain);
	ClassDB::bind_static_method("CityClock", D_METHOD("set_rain", "rain"), &CityClock::set_rain);
	ClassDB::bind_static_method("CityClock", D_METHOD("advance", "hours"), &CityClock::advance);
}
