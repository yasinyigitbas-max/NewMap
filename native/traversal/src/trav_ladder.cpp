// The ladder move: see trav_ladder.h for what it is, where its numbers come from and what is a stand-in.
#include <algorithm>
#include "trav_ladder.h"
#include "trav_math.h"
#include "trav_probe.h"

#include <cmath>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/core/object.hpp>
#include <godot_cpp/classes/scene_tree.hpp>
#include <godot_cpp/classes/animation.hpp>
#include <godot_cpp/classes/animation_library.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/callable.hpp>
#include <godot_cpp/variant/typed_array.hpp>

using namespace godot;
using namespace trav;

// The poses, until his own ladder clips are baked (NOT the study's clips; each is one of his takes already in the
// library, chosen as the nearest in kind; reports/PLAYTEST_G.md asks Yasin for the five ladder clips on his body):
//   on the rungs going up   : Ascending_Stairs ("stairs_up_walk"), its two steps played over and over
//   on the rungs going down : KM_Stairs_Walk_Down ("stairs_down_walk")
//   getting off at the top  : KM_Climb_Up ("climb_up": hands on the top, the body over it)
//   getting on from the top : Climbing_Down ("climb_down": turns round on the edge and lowers)
static const char *ACT_UP = "stairs_up_walk";
static const char *ACT_DOWN = "stairs_down_walk";
static const char *ACT_OFF_TOP = "climb_up";
static const char *ACT_ON_TOP = "climb_down";
static constexpr double CYCLE_UP = 1.37;     // Ascending_Stairs: the study, Part 3 "Stairs": "Ascending Stairs | 1.37 s | up 0.49 m"
static constexpr double CYCLE_RISE = 0.49;
static constexpr double CYCLE_DOWN = 0.93;   // the study: "Descending Stairs | 0.93 s | down 0.51 m" (KM_Stairs_Walk_Down replaced it)
static constexpr double CYCLE_FALL = 0.51;

// a take's length in his library (the character's own: res://traversal/character/library.res, already loaded by it)
static double take_length(const char *act_clip) {
	static Ref<AnimationLibrary> lib;
	if (lib.is_null()) lib = ResourceLoader::get_singleton()->load("res://traversal/character/library.res");
	if (lib.is_null() || !lib->has_animation(act_clip)) return 1.0;
	return (double)lib->get_animation(act_clip)->get("length");
}

void TravLadder::_bind_methods() {
	ClassDB::bind_method(D_METHOD("_climb", "t"), &TravLadder::_climb);
	ClassDB::bind_method(D_METHOD("take", "ladder", "from_top"), &TravLadder::take);
	ClassDB::bind_method(D_METHOD("set_body", "b"), &TravLadder::set_body);
	ClassDB::bind_method(D_METHOD("get_body"), &TravLadder::get_body);
	ADD_PROPERTY(PropertyInfo(Variant::OBJECT, "body"), "set_body", "get_body");
	ClassDB::bind_method(D_METHOD("set_plays", "n"), &TravLadder::set_plays);
	ClassDB::bind_method(D_METHOD("get_plays"), &TravLadder::get_plays);
	ADD_PROPERTY(PropertyInfo(Variant::INT, "plays"), "set_plays", "get_plays");
	ClassDB::bind_method(D_METHOD("set_phase", "n"), &TravLadder::set_phase);
	ClassDB::bind_method(D_METHOD("get_phase"), &TravLadder::get_phase);
	ADD_PROPERTY(PropertyInfo(Variant::INT, "phase"), "set_phase", "get_phase");
	ClassDB::bind_method(D_METHOD("set_feet", "v"), &TravLadder::set_feet);
	ClassDB::bind_method(D_METHOD("get_feet"), &TravLadder::get_feet);
	ADD_PROPERTY(PropertyInfo(Variant::FLOAT, "feet"), "set_feet", "get_feet");
	ClassDB::bind_method(D_METHOD("set_refused", "v"), &TravLadder::set_refused);
	ClassDB::bind_method(D_METHOD("get_refused"), &TravLadder::get_refused);
	ADD_PROPERTY(PropertyInfo(Variant::STRING, "refused"), "set_refused", "get_refused");
}

// (it runs before the body and its other moves each tick: near a ladder it must have the first look, or the moves for a
// wall take the ladder's prop for a wall to climb; with no ladder near it does nothing, so the order changes nothing)
TravLadder::TravLadder() { set_physics_process_priority(-1); }

// the nearest ladder marker within LOOK_RANGE of the body, or null. No marker in the tree: an empty list, nothing else.
Node3D *TravLadder::nearest() const {
	if (!body || !is_inside_tree()) return nullptr;
	const TypedArray<Node> all = get_tree()->get_nodes_in_group("tl_ladder");
	Node3D *best = nullptr;
	double bd = LOOK_RANGE;
	const Vector3 at = body->get_global_position();
	for (int k = 0; k < all.size(); k++) {
		Node3D *m = Object::cast_to<Node3D>((Object *)all[k]);
		if (!m || !m->is_inside_tree()) continue;
		const Vector3 o = m->get_global_position();
		const double top = (double)m->get_meta("height", 0.0);
		// the distance to the ladder's line (its rungs from the bottom to the top), level and up
		const double y = clampf(at.y, o.y - 1.0, o.y + top + 1.0);
		const double d = Vector3(o.x - at.x, (real_t)(y - at.y), o.z - at.z).length();
		if (d < bd) { bd = d; best = m; }
	}
	return best;
}

double TravLadder::_ray_y(const Vector3 &from, double down) {
	const Dictionary h = TRAV_RAY_FROM(body, from, from - Vector3(0, (real_t)down, 0));
	return h.is_empty() ? NAN : (double)((Vector3)h["position"]).y;
}

// the marker's ladder, in the world: its rungs from _bottom to _top on the line through the marker's place, climbed
// from _out; the ground at its foot; the floor behind its top (if there is one to stand on)
bool TravLadder::_read(Node3D *m) {
	const Transform3D xf = m->get_global_transform();
	Vector3 out = xf.basis.get_column(2);
	out.y = 0;
	if (out.length() < 0.01) return false;
	_out = out.normalized();
	_side = Vector3(0, 1, 0).cross(_out).normalized();
	_bottom = xf.origin.y;
	_top = _bottom + (double)m->get_meta("height", 0.0);
	_gap = (double)m->get_meta("gap", 0.3);
	const Vector3 line(xf.origin.x, 0, xf.origin.z);
	const double r = (double)body->get("RADIUS");
	_base = line + _out * (real_t)r;      // his middle in front of the rungs: the capsule's surface on them
	_foot_y = _ray_y(Vector3(_base.x, (real_t)(_bottom + 0.5), _base.z), 3.0);
	if (std::isnan(_foot_y)) _foot_y = _bottom - _gap;
	// the floor behind the top: a ray down just behind the rungs' line, from above the top rung
	const Vector3 behind = line - _out * (real_t)(r + 0.1);
	_floor_y = _ray_y(Vector3(behind.x, (real_t)(_top + 1.5), behind.z), 2.2);
	if (!std::isnan(_floor_y) && (_floor_y < _top - 1.0 || _floor_y > _top + 1.2)) _floor_y = NAN;
	_exit = Vector3(behind.x, (real_t)(std::isnan(_floor_y) ? _top : _floor_y), behind.z);
	_yaw = std::atan2((double)(_out.x), (double)(_out.z));      // facing the rungs (-_out): yaw = atan2(-m.x, -m.z) with m = -_out
	_lad = m->get_instance_id();
	return true;
}

bool TravLadder::take(Node3D *p_ladder, bool p_from_top) {
	if (!body || !p_ladder || (bool)body->call("in_move")) return false;
	if (!_read(p_ladder)) return false;
	if (p_from_top && std::isnan(_floor_y)) { refused = "nothing to stand on at its top"; return false; }
	phase = p_from_top ? 4 : 1;
	_pt = 0.0;
	_cyc = 0.0;
	feet = p_from_top ? (_floor_y - _foot_y) : 0.0;
	plays += 1;
	refused = "";
	body->call("begin_move", Callable(this, "_climb"), String(p_from_top ? ACT_ON_TOP : ACT_UP));
	return true;
}

void TravLadder::_physics_process(double dt) {
	if (!body || Engine::get_singleton()->is_editor_hint()) return;
	if (phase != 0 || (bool)body->call("in_move")) return;
	// a marker near him is looked for every LOOK_EVERY ticks; while one is near, it is checked every tick
	Node3D *m = _lad ? Object::cast_to<Node3D>(ObjectDB::get_instance(ObjectID(_lad))) : nullptr;
	if (++_tick % (int)LOOK_EVERY == 0 || (_lad && !m)) {
		m = nearest();
		_lad = m ? m->get_instance_id() : 0;
	}
	if (!m) return;
	if ((int)(int64_t)body->get("state") != 0) return;
	Vector3 wish = body->get("stick_wish");
	wish.y = 0;
	if (wish.length() < 0.05) return;
	wish = wish.normalized();
	const Transform3D xf = m->get_global_transform();
	Vector3 out = xf.basis.get_column(2); out.y = 0;
	if (out.length() < 0.01) return;
	out = out.normalized();
	const Vector3 at = body->get_global_position();
	const Vector3 line(xf.origin.x, at.y, xf.origin.z);
	const double h = (double)m->get_meta("height", 0.0);
	const double width = (double)m->get_meta("width", 0.5);
	const Vector3 d = at - line;
	const double across = absf((double)(d.dot(Vector3(0, 1, 0).cross(out).normalized())));
	const double face = rad_to_deg(std::acos(clampf((double)(wish.dot(-out)), -1.0, 1.0)));
	// at the foot: in front of the rungs, near them, walking at them
	if (at.y < xf.origin.y + 0.5 && (double)(d.dot(out)) > 0.0 && (double)(d.dot(out)) < REACH + (double)body->get("RADIUS") && across < width * 0.5 + 0.1 && face < FACING_DEG) {
		take(m, false);
		return;
	}
	// at the top: behind the top rung (on the floor it leads to), walking off over it
	const double back = rad_to_deg(std::acos(clampf((double)(wish.dot(out)), -1.0, 1.0)));
	if (absf((double)(at.y) - (xf.origin.y + h)) < 1.2 && (double)(d.dot(out)) < 0.0 && (double)(d.dot(out)) > -REACH - (double)body->get("RADIUS") && across < width * 0.5 + 0.1 && back < FACING_DEG) {
		take(m, true);
	}
}

Array TravLadder::_hands_on(double feet_now) {
	// each hand on the rung nearest the shoulders' height, the two a rung apart while climbing (the leading one
	// changes with the step), on the rungs' line
	Array out;
	const double sh = _foot_y + feet_now + SHOULDER;
	const double lift = std::fmod(std::max(_cyc, 0.0), 1.0) < 0.5 ? 1.0 : 0.0;
	for (int f = 0; f < 2; f++) {
		double y = _bottom + std::round((sh - _bottom) / _gap) * _gap + (f == (int)lift ? _gap * (_dir != 0 ? 1.0 : 0.0) : 0.0);
		y = clampf(y, _bottom, _top);
		const Vector3 line = _base - _out * (real_t)(double)body->get("RADIUS");
		Array one;
		one.append((int64_t)f);
		one.append(Vector3(line.x, (real_t)y, line.z) + _side * (real_t)(f == 0 ? -HAND_SPREAD : HAND_SPREAD));
		one.append(1.0);
		out.append(one);
	}
	return out;
}

Dictionary TravLadder::_out_dict(const Vector3 &pos, const String &clip, double clip_t, bool done) {
	Dictionary o;
	o["pos"] = pos;
	o["yaw"] = _yaw;
	o["clip"] = clip;
	o["clip_t"] = clip_t;
	o["air"] = false;
	o["free"] = true;          // the feet are the take's (no ground under them to fit to)
	o["done"] = done;
	o["exit"] = Vector3();
	return o;
}

// where the body is, each tick of the move (the body's begin_move calls it with the move's time; the ladder keeps its
// own clock, for the stick decides how far he goes)
Dictionary TravLadder::_climb(double t) {
	const double dt = 1.0 / 60.0;
	_pt += dt;
	Vector3 w = body->get("stick_wish");
	w.y = 0;
	const double dot = w.length() > 0.05 ? (double)(w.normalized().dot(-_out)) : 0.0;
	_dir = dot > 0.5 ? 1 : (dot < -0.5 ? -1 : 0);
	const bool run = (bool)body->get("run_asked");
	const double reach_top = (std::isnan(_floor_y) ? _top : _floor_y) - _foot_y;      // feet on the floor at the top
	Vector3 pos = _base;
	if (phase == 1) {      // getting on at the foot: the feet to the first rungs ("feet to 0.99 m")
		const double k = clampf(_pt / START_TIME, 0.0, 1.0);
		feet = START_FEET * k;
		pos.y = (real_t)(_foot_y + feet);
		_cyc = k * START_FEET / CYCLE_RISE;
		Dictionary o = _out_dict(pos, ACT_UP, std::fmod(_cyc, 1.0) * CYCLE_UP, false);
		o["yaw"] = lerp_angle((double)body->get_rotation().y, _yaw, clampf(_pt / 0.2, 0.0, 1.0));
		o["hand"] = _hands_on(feet);
		if (k >= 1.0) { phase = 2; _pt = 0.0; }
		return o;
	}
	if (phase == 2) {      // on the rungs
		const double v = _dir > 0 ? (run ? UP_SPEED_RUN : UP_SPEED) : (_dir < 0 ? DOWN_SPEED : 0.0);
		feet += _dir * v * dt;
		if (_dir > 0) _cyc += v * dt / CYCLE_RISE;
		else if (_dir < 0) _cyc += v * dt / CYCLE_FALL;
		if (feet <= 0.0) {      // feet on the ground: off at the foot
			feet = 0.0;
			pos.y = (real_t)_foot_y;
			phase = 0;
			Dictionary o = _out_dict(pos, ACT_DOWN, 0.0, true);
			return o;
		}
		// the top: from feet TOP_RISE below the floor, the take that goes up and off it
		if (!std::isnan(_floor_y) && feet >= reach_top - TOP_RISE) { phase = 3; _pt = 0.0; }
		if (std::isnan(_floor_y)) feet = std::min(feet, _top - _foot_y - SHOULDER + 0.3);      // (no floor: he stops with his hands on the top rung)
		pos.y = (real_t)(_foot_y + feet);
		const bool down = _dir < 0;
		Dictionary o = _out_dict(pos, down ? ACT_DOWN : ACT_UP, std::fmod(std::max(_cyc, 0.0), 1.0) * (down ? CYCLE_DOWN : CYCLE_UP), false);
		o["hand"] = _hands_on(feet);
		return o;
	}
	if (phase == 3) {      // off at the top: up TOP_RISE and over onto the floor
		const double k = clampf(_pt / TOP_TIME, 0.0, 1.0);
		const double f0 = reach_top - TOP_RISE;
		feet = f0 + TOP_RISE * k;
		pos = _base.lerp(Vector3(_exit.x, 0, _exit.z), (real_t)clampf((k - 0.5) / 0.5, 0.0, 1.0));
		pos.y = (real_t)(_foot_y + feet);
		Dictionary o = _out_dict(pos, ACT_OFF_TOP, k * take_length("KM_Climb_Up"), k >= 1.0);
		if (k < 0.6) o["hand"] = _hands_on(f0);
		if (k >= 1.0) { phase = 0; o["pos"] = _exit; }
		return o;
	}
	if (phase == 4) {      // on from the top: the same, the other way
		const double k = clampf(_pt / FROM_TOP_TIME, 0.0, 1.0);
		feet = reach_top - TOP_RISE * k;
		pos = Vector3(_exit.x, 0, _exit.z).lerp(_base, (real_t)clampf(k / 0.5, 0.0, 1.0));
		pos.y = (real_t)(_foot_y + feet);
		Dictionary o = _out_dict(pos, ACT_ON_TOP, k * take_length("Climbing_Down"), false);
		o["yaw"] = lerp_angle((double)body->get_rotation().y, _yaw, clampf(_pt / 1.0, 0.0, 1.0));
		if (k > 0.4) o["hand"] = _hands_on(feet);
		if (k >= 1.0) { phase = 2; _pt = 0.0; }
		return o;
	}
	phase = 0;
	return _out_dict(body->get_global_position(), ACT_UP, 0.0, true);
}
