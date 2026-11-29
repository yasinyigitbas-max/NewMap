// Life in and around a car: see trav_car.h for what it is and which study lines it follows.
#include "trav_car.h"

#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/resource.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <algorithm>
#include <cmath>

using namespace godot;

static const Vector3 UP(0, 1, 0);
static const char *CLIPS = "res://traversal/character/clips/%s.res";
static const char *SKEL_HIPS = "Skeleton3D:mixamorig_Hips";

namespace {
inline double ss(double a, double b, double x) {
	if (b <= a) return x >= b ? 1.0 : 0.0;
	const double k = std::min(std::max((x - a) / (b - a), 0.0), 1.0);
	return k * k * (3.0 - 2.0 * k);
}
inline double clamp01(double x) { return std::min(std::max(x, 0.0), 1.0); }
inline double wrap_pi(double a) { a = std::fmod(a + Math_PI, Math_TAU); if (a < 0.0) a += Math_TAU; return a - Math_PI; }
inline double lerp_angle(double a, double b, double w) { return a + wrap_pi(b - a) * w; }
// the door keys measured on the two takes in the lab (traversal_lab/traversal/moves/interact.gd CAR, degrees of the
// lab's van door); here as a share of the car's own most (its door opens to max_deg)
struct Key { double t, deg; };
const Key DOOR_IN[6] = { { 0.90, 0.0 }, { 1.40, 31.0 }, { 1.70, 48.0 }, { 3.20, 48.0 }, { 3.50, 23.0 }, { 4.10, 0.0 } };
const Key DOOR_OUT[4] = { { 0.60, 0.0 }, { 1.50, 85.0 }, { 3.90, 85.0 }, { 4.40, 0.0 } };
double keyed(const Key *k, int n, double t) {
	if (t <= k[0].t) return k[0].deg;
	for (int i = 0; i < n - 1; i++) if (t < k[i + 1].t) return k[i].deg + (k[i + 1].deg - k[i].deg) * (t - k[i].t) / (k[i + 1].t - k[i].t);
	return k[n - 1].deg;
}
// act key -> clip (the character's ACTS table holds the same; this side needs the clip for its travel and hips)
struct ActClip { const char *act, *clip; };
const ActClip ACT_CLIPS[] = {
	{ "car_in", "Entering_Car" }, { "car_out", "Exiting_Car" }, { "cl_in_p", "Entering_Car_M" }, { "cl_out_p", "Exiting_Car_M" },
	{ "cl_seat", "CL_Seat" }, { "cl_seat_idle", "CL_Seat_Idle" }, { "cl_seat_look", "CL_Seat_Look_Back" },
	{ "cl_seat_hotwire", "CL_Seat_Hotwire" }, { "cl_seat_brace", "CL_Seat_Brace" }, { "cl_seat_crash", "CL_Seat_Crash" },
	{ "cl_seat_hands_up", "CL_Seat_Hands_Up" }, { "cl_seat_cower", "CL_Seat_Cower" }, { "cl_seat_disbelief", "CL_Seat_Disbelief" },
	{ "cl_exit_hands_up", "CL_Exit_Hands_Up" }, { "cl_exit_hands_up_p", "CL_Exit_Hands_Up_M" }, { "cl_pull", "CL_Pull_Out" },
	{ "cl_pulled", "CL_Pulled_Out" }, { "cl_elbow", "CL_Elbow_Window" }, { "cl_dive", "CL_Dive_Out" },
	{ "cl_hands_up_back", "CL_Hands_Up_Back" }, { "cl_get_up", "CL_Getting_Up" }, { "cl_flee", "CL_Run_Look_Back" },
	{ "fight_cross", "Fight_Cross" },
};
}

TravCar::TravCar() {}

void TravCar::_bind_methods() {
	ClassDB::bind_method(D_METHOD("_step", "t"), &TravCar::_step);
	ClassDB::bind_method(D_METHOD("_drawn"), &TravCar::_drawn);
	ClassDB::bind_method(D_METHOD("enter", "car", "side", "how"), &TravCar::enter);
	ClassDB::bind_method(D_METHOD("exit", "how"), &TravCar::exit);
	ClassDB::bind_method(D_METHOD("sit_in", "car", "side"), &TravCar::sit_in);
	ClassDB::bind_method(D_METHOD("brace"), &TravCar::brace);
	ClassDB::bind_method(D_METHOD("crash", "strength"), &TravCar::crash);
	ClassDB::bind_method(D_METHOD("hotwire"), &TravCar::hotwire);
	ClassDB::bind_method(D_METHOD("hijack", "car", "how", "victim", "passenger"), &TravCar::hijack);
	ClassDB::bind_method(D_METHOD("be_hijacked", "by", "how"), &TravCar::be_hijacked);
	ClassDB::bind_method(D_METHOD("pulled_out"), &TravCar::pulled_out);
	ClassDB::bind_method(D_METHOD("fight_back", "on"), &TravCar::fight_back);
	ClassDB::bind_method(D_METHOD("leave_car"), &TravCar::leave_car);
	ClassDB::bind_method(D_METHOD("get_in_car"), &TravCar::get_in_car);
	ClassDB::bind_method(D_METHOD("get_phase"), &TravCar::get_phase);
}

bool TravCar::_get(const StringName &p_name, Variant &r_ret) const {
	const String n = p_name;
#define G(v) if (n == #v) { r_ret = v; return true; }
	G(body) G(character) G(enabled) G(phase) G(last) G(plays) G(in_car) G(engine_on) G(aim_wanted) G(window_broken)
	G(side) G(car) G(steer) G(reversing)
#undef G
	if (n == "hands_w") { r_ret = _hands_w; return true; }
	if (n == "look_w") { r_ret = _look_w; return true; }
	if (n == "seat_act") { r_ret = _seat_act; return true; }
	if (n == "hijack_kind") { r_ret = _hijack; return true; }
	return false;
}

bool TravCar::_set(const StringName &p_name, const Variant &p_value) {
	const String n = p_name;
	if (n == "body") { body = Object::cast_to<CharacterBody3D>((Object *)p_value); return true; }
	if (n == "character") { character = Object::cast_to<Node>((Object *)p_value); return true; }
	if (n == "enabled") { enabled = p_value; return true; }
	if (n == "steer") { steer = std::min(std::max((double)p_value, -1.0), 1.0); return true; }
	if (n == "reversing") { reversing = p_value; return true; }
	if (n == "engine_on") { engine_on = p_value; return true; }
	return false;
}

void TravCar::_ready() {
	if (Engine::get_singleton()->is_editor_hint()) return;
	if (!body) body = Object::cast_to<CharacterBody3D>(get_parent());
	if (body && !character) character = body->get_node_or_null(NodePath("Character"));
	if (character) _lib = character->get("_lib");
	_hook_skeleton();
}

void TravCar::_hook_skeleton() {
	if (_skel || !character) return;
	_skel = Object::cast_to<Skeleton3D>((Object *)character->get("skel"));
	if (!_skel) return;
	const char *h[2] = { "mixamorig_LeftHand", "mixamorig_RightHand" };
	const char *k[2] = { "mixamorig_LeftHandMiddle1", "mixamorig_RightHandMiddle1" };
	for (int i = 0; i < 2; i++) { _bone_hand[i] = _skel->find_bone(h[i]); _bone_knuckle[i] = _skel->find_bone(k[i]); }
	_skel->connect("skeleton_updated", Callable(this, "_drawn"));
}

// the finished pose (after the modifiers): the palm point, as TravHold has it, from the wrist
void TravCar::_drawn() {
	if (!_skel || !car || _hands_w <= 0.0) { _palm_seen[0] = _palm_seen[1] = false; return; }
	const Transform3D sx = _skel->get_global_transform();
	const Basis to_car = _car_xf().basis.inverse();
	for (int i = 0; i < 2; i++) {
		if (_bone_hand[i] < 0 || _bone_knuckle[i] < 0) continue;
		const Vector3 w = sx.xform(_skel->get_bone_global_pose(_bone_hand[i]).origin);
		const Vector3 k = sx.xform(_skel->get_bone_global_pose(_bone_knuckle[i]).origin);
		_palm_off[i] = to_car.xform((k - w) * 0.75f);
		_palm_seen[i] = true;
	}
}

// ---------------------------------------------------------------------------------------------------- the car

Transform3D TravCar::_car_xf() const { return car ? car->get_global_transform().orthonormalized() : Transform3D(); }

Vector3 TravCar::_mark_side(const String &k, int s) const {
	const String key = (s == 1 && _marks.has(k + String("_p"))) ? k + String("_p") : k;
	Array a = _marks.get(key, Array());
	if (a.size() < 3) return _car_xf().origin;
	Vector3 v((real_t)(double)a[0], (real_t)(double)a[1], (real_t)(double)a[2]);
	if (s == 1 && !_marks.has(k + String("_p"))) v.x = -v.x;      // (no twin: the driver's mark mirrored)
	return _car_xf().xform(v);
}

Vector3 TravCar::_mark(const String &k) const { return _mark_side(k, side); }

double TravCar::_car_yaw() const {
	const Vector3 f = _car_xf().basis.get_column(2);
	return _yaw_of(Vector3(f.x, 0, f.z));
}

void TravCar::_door(double open) {
	if (!car) return;
	open = clamp01(open);
	if (side == 0) { if (car->has_method("set_door")) car->call("set_door", open); }
	else if (car->has_method("set_door_right")) car->call("set_door_right", open);
}

// ---------------------------------------------------------------------------------------------------- the takes

String TravCar::_clip_of(const String &act) const {
	for (const ActClip &a : ACT_CLIPS) if (act == a.act) return a.clip;
	return act;
}

double TravCar::_len(const String &act) const {
	Ref<Animation> a = _lib.is_valid() ? _lib->get_animation(_clip_of(act)) : Ref<Animation>();
	return a.is_valid() ? (double)a->get("length") : 1.0;
}

// travel along the take's own line, and its turn, from its ClipData (a mirror image: the same, sideways and turn flipped)
double TravCar::_along(const String &act, double t) const {
	String c = _clip_of(act);
	if (c.ends_with("_M")) c = c.substr(0, c.length() - 2);
	Ref<Resource> cd = ResourceLoader::get_singleton()->load(vformat(CLIPS, c));
	if (cd.is_null()) return 0.0;
	PackedVector3Array h = cd->get("hips");
	const double fps = cd->get("fps");
	Vector3 net = h[h.size() - 1] - h[0]; net.y = 0;
	if (net.length() < 0.02) return 0.0;
	const Vector3 d = net.normalized();
	const double x = std::min(std::max(t * fps, 0.0), (double)h.size() - 1.001);
	const int i = (int)x;
	const Vector3 p = h[i].lerp(h[i + 1], (real_t)(x - i)) - h[0];
	return (double)Vector3(p.x, 0, p.z).dot(d);
}

Vector3 TravCar::_dir(const String &act) const {
	String c = _clip_of(act);
	const bool m = c.ends_with("_M");
	if (m) c = c.substr(0, c.length() - 2);
	Ref<Resource> cd = ResourceLoader::get_singleton()->load(vformat(CLIPS, c));
	if (cd.is_null()) return Vector3(0, 0, 1);
	PackedVector3Array h = cd->get("hips");
	Vector3 net = h[h.size() - 1] - h[0]; net.y = 0;
	if (net.length() < 0.02) return Vector3();
	net = net.normalized();
	if (m) net.x = -net.x;
	return net;
}

double TravCar::_turn(const String &act, double t) const {
	String c = _clip_of(act);
	const bool m = c.ends_with("_M");
	if (m) c = c.substr(0, c.length() - 2);
	Ref<Resource> cd = ResourceLoader::get_singleton()->load(vformat(CLIPS, c));
	if (cd.is_null()) return 0.0;
	PackedFloat32Array y = cd->get("yaw");
	if (y.size() < 2) return 0.0;
	const double fps = cd->get("fps");
	const double x = std::min(std::max(t * fps, 0.0), (double)y.size() - 1.001);
	const int i = (int)x;
	const double v = (double)y[i] + ((double)y[i + 1] - (double)y[i]) * (x - i);
	return m ? -v : v;
}

// the hips of a take at time t in the body's own axes (the library's hips track under the Root, as the character
// draws it: the model is turned half round under the body, so +z of the model is the body's forward)
Vector3 TravCar::_hips(const String &act, double t) const {
	Ref<Animation> a = _lib.is_valid() ? _lib->get_animation(_clip_of(act)) : Ref<Animation>();
	if (a.is_null()) return Vector3(0, 0.84f, 0);
	const int tr = a->find_track(NodePath(SKEL_HIPS), Animation::TYPE_POSITION_3D);
	if (tr < 0) return Vector3(0, 0.84f, 0);
	const Vector3 p = a->position_track_interpolate(tr, std::min(std::max(t, 0.0), (double)a->get("length")));
	return Vector3(-p.x, p.y, -p.z);
}

double TravCar::_yaw_of(const Vector3 &fwd) const { return std::atan2(-(double)fwd.x, -(double)fwd.z); }
double TravCar::_rot_y() const { return body ? (double)body->get_rotation().y : 0.0; }
Vector3 TravCar::_at_yaw(const Vector3 &v, double yaw) const { return v.rotated(UP, (real_t)yaw); }

// the take's line of travel in the world for a body facing `yaw` (as TravInteract::_line: its +z is ahead)
Vector3 TravCar::_line(const String &act, double yaw) const {
	const Vector3 d = _dir(act);
	if (d.length_squared() < 1e-6) return Vector3();
	const Vector3 fwd(-std::sin(yaw), 0, -std::cos(yaw));
	const Vector3 right = fwd.cross(UP).normalized();
	return (fwd * d.z - right * d.x).normalized();
}

Vector3 TravCar::_seat_pos(const String &act, double t) const {
	return _mark("seat_hips") - _at_yaw(_hips(act, t), _car_yaw());
}

Dictionary TravCar::_out(const Vector3 &pos, double yaw, const String &act, double t, bool free) {
	Dictionary o;
	o["done"] = false;
	o["pos"] = pos;
	o["yaw"] = yaw;
	o["clip"] = act;
	o["clip_t"] = t;
	o["air"] = false;
	o["free"] = free;
	o["landed"] = true;
	return o;
}

// both hands on the rim, the rim turned by the steering (marks wheel_l / wheel_r_hand: ten to two)
Array TravCar::_wheel_hands() const {
	Array hands;
	if (side != 0 || _hands_w <= 0.0) return hands;
	const Transform3D cx = _car_xf();
	const Vector3 w = _mark_side("wheel", 0);
	const Vector3 axis = cx.basis.xform(Vector3(0, 0, 1).rotated(Vector3(1, 0, 0), (real_t)Math::deg_to_rad(-WHEEL_TILT_DEG))).normalized();
	const double a = steer * Math::deg_to_rad(WHEEL_TURN_DEG);
	const char *k[2] = { "wheel_l", "wheel_r_hand" };
	for (int h = 0; h < 2; h++) {
		const Vector3 p = w + (_mark_side(k[h], 0) - w).rotated(axis, (real_t)a);
		// the hold places the wrist; the palm (three quarters of the way to the middle knuckle, as TravHold has it) must be
		// on the rim: the wrist goes where the palm, as last drawn, then lands on it. Before a pose has been seen: a hand's
		// palm back from the rim and a little outside it (the 0.09 and 0.02 are mine, NOT in the study)
		const Vector3 out = (p - w).normalized();
		Vector3 wrist = p - axis * (real_t)WRIST_BACK + out * (real_t)WRIST_OUT;
		if (_palm_seen[h]) wrist = p - cx.basis.xform(_palm_off[h]);       // (the palm, as last drawn, onto the rim)
		Array one;
		one.append((int64_t)h);
		one.append(wrist);
		one.append(_hands_w);
		hands.append(one);
	}
	return hands;
}

// ---------------------------------------------------------------------------------------------------- asking

void TravCar::_begin(String ph) {
	phase = ph;
	_plan["t0"] = -1.0;
	last = ph;
	plays++;
	if (body && !(bool)body->call("in_move")) body->call("begin_move", Callable(this, "_step"), String("cl_seat"));
}

bool TravCar::enter(Node3D *p_car, int p_side, const String &p_how) {
	if (!enabled || !body || !p_car || !p_car->has_meta("car_marks") || (bool)body->call("in_move")) return false;
	return _plan_entry(p_car, p_side, p_how);
}

bool TravCar::_plan_entry(Node3D *p_car, int p_side, const String &p_how) {
	car = p_car; side = p_side; _how = p_how;
	_marks = car->get_meta("car_marks");
	engine_on = !p_how.contains("hotwire");
	_plan = Dictionary();
	const String act = side == 0 ? "car_in" : "cl_in_p";
	// where the take must start so that it ends with his hips on the seat, facing the car's front
	const double L = _len(act);
	const double yaw_end = _car_yaw();
	const double yaw0 = yaw_end - _turn(act, L);
	Vector3 end_hips = _mark("seat_hips");
	Vector3 start = end_hips - _at_yaw(_hips(act, L), yaw_end) - _line(act, yaw0) * (real_t)_along(act, L);
	start.y = _car_xf().origin.y + (real_t)(double)_marks.get("ground", 0.0);
	_plan["act"] = act;
	_plan["start"] = start;
	_plan["yaw0"] = yaw0;
	_plan["yaw_end"] = yaw_end;
	// his hips come down onto this seat, not the lab van's: the difference is put in as they come down
	_plan["dy"] = (double)end_hips.y - ((double)start.y + (double)_hips(act, L).y);
	_plan["h0"] = (double)_hips(act, 0.0).y;
	_plan["hL"] = (double)_hips(act, L).y;
	_walked = 0.0;
	if (p_how.contains("break") && !window_broken) {
		// side-on to the window, his right side to it (the elbow take strikes out to his right)
		const Transform3D cx = _car_xf();
		const Vector3 out_dir = cx.basis.xform(Vector3(side == 0 ? 1.0f : -1.0f, 0, 0)).normalized();
		Vector3 at = _mark("window") + out_dir * (real_t)ELBOW_OUT;
		at.y = start.y;
		const Vector3 face = side == 0 ? cx.basis.get_column(2) : -cx.basis.get_column(2);
		_plan["elbow_at"] = at;
		_plan["elbow_yaw"] = _yaw_of(Vector3(face.x, 0, face.z));
		phase = "walk";
		_after = "elbow";
	} else {
		phase = "walk";
		_after = "align";
	}
	last = "enter";
	return true;
}

bool TravCar::sit_in(Node3D *p_car, int p_side) {
	if (!body || !p_car || !p_car->has_meta("car_marks")) return false;
	car = p_car; side = p_side;
	_marks = car->get_meta("car_marks");
	_plan = Dictionary();
	in_car = true;
	_seat_act = side == 0 ? "cl_seat" : "cl_seat_idle";
	_hands_w = side == 0 ? 1.0 : 0.0;
	if ((bool)body->call("in_move")) { phase = "seated"; _plan["t0"] = -1.0; return true; }
	_begin("seated");
	return true;
}

bool TravCar::exit(const String &p_how) {
	if (phase != "seated" && phase != "hotwire") return false;
	_how = p_how;
	in_car = false;
	_plan.erase("out_start"); _plan.erase("dive_start");
	if (p_how == "dive") {
		Vector3 v;
		if (car && car->has_method("get_linear_velocity")) v = car->call("get_linear_velocity");
		_plan["car_v"] = Vector3(v.x, 0, v.z);
		phase = "dive";
	} else {
		phase = "out";
	}
	_plan["t0"] = -1.0;
	last = "exit_" + p_how;
	plays++;
	return true;
}

void TravCar::brace() { if (phase == "seated") _brace_t = 0.0; }

void TravCar::crash(double p_strength) {
	if (phase == "seated" && p_strength > 0.0) { _crash_t = 0.0; _brace_t = -1.0; last = "crash"; plays++; }
}

bool TravCar::hotwire() {
	if (phase != "seated" || engine_on) return false;
	phase = "hotwire";
	_hot_t = 0.0;
	last = "hotwire";
	plays++;
	return true;
}

bool TravCar::hijack(Node3D *p_car, const String &p_how, Object *p_victim, Object *p_passenger) {
	if (!enabled || !body || !p_car || !p_car->has_meta("car_marks") || (bool)body->call("in_move")) return false;
	car = p_car; side = 0;
	_marks = car->get_meta("car_marks");
	_victim = p_victim; _passenger = p_passenger; _hijack = p_how;
	_plan = Dictionary();
	const Transform3D cx = _car_xf();
	const Vector3 out_dir = cx.basis.xform(Vector3(1, 0, 0)).normalized();
	const real_t gy = cx.origin.y + (real_t)(double)_marks.get("ground", 0.0);
	if (p_how == "gun") {
		Vector3 at = _mark("window") + out_dir * (real_t)AIM_OUT;
		at.y = gy;
		_plan["stand"] = at;
	} else {
		Vector3 at = _mark("handle") + out_dir * (real_t)STAND_OUT;
		at.y = gy;
		_plan["stand"] = at;
	}
	_plan["face"] = _yaw_of(-out_dir);
	phase = "walk";
	_after = p_how == "gun" ? "aim" : "pull";
	_walked = 0.0;
	last = "hijack_" + p_how;
	plays++;
	return true;
}

// the victim's (and the passenger's) side: told by the hijacker
void TravCar::be_hijacked(Object *p_by, const String &p_how) {
	_against = p_by; _hijack = p_how;
	if (phase != "seated") return;
	if (p_how == "gun") { _seat_act = "cl_seat_hands_up"; _seat_t = 0.0; _hands_w = 0.0; _plan["gun_t"] = 0.0; }
	else if (side == 1) { _seat_act = "cl_seat_cower"; _seat_t = 0.0; _plan["cower_t"] = 0.0; }
	else { _seat_act = "cl_seat_disbelief"; _seat_t = 0.0; _hands_w = 0.0; }
	last = "hijacked_" + p_how;
}

void TravCar::pulled_out() {
	if (phase != "seated") return;
	in_car = false;
	_door(1.0);
	phase = "pulled";
	_plan["t0"] = -1.0;
	_plan["from"] = body->get_global_position();
	last = "pulled";
	plays++;
}

void TravCar::fight_back(bool p_on) { _plan["fight"] = p_on; }

void TravCar::leave_car() {
	in_car = false; phase = ""; car = nullptr; _hands_w = 0.0; aim_wanted = false;
}

// ---------------------------------------------------------------------------------------------------- every tick

bool TravCar::_walk_to(const Vector3 &to, double dt) {
	_walked += dt;
	Vector3 off = to - body->get_global_position();
	off.y = 0;
	if (_walked > WALK_MOST || ((bool)body->get("stick_held") && _walked > 0.2)) {
		body->set("auto_on", false);
		phase = ""; _after = "";
		last = "walk_given_up";
		return false;
	}
	if (off.length() > WALK_AT) {
		body->set("auto_on", true);
		body->set("auto_to", to);
		return false;
	}
	body->set("auto_on", false);
	return true;
}

void TravCar::_physics_process(double dt) {
	if (!enabled || !body || Engine::get_singleton()->is_editor_hint()) return;
	if (_lib.is_null() && character) _lib = character->get("_lib");
	if (!_skel) _hook_skeleton();
	if (phase == "walk") {
		Vector3 to;
		if (_after == "elbow") to = _plan["elbow_at"];
		else if (_after == "pull" || _after == "aim") to = _plan["stand"];
		else {
			// the take's first frame: his body where the take starts
			to = _plan["start"];
		}
		if (_walk_to(to, dt)) {
			_plan["from"] = body->get_global_position();
			_plan["yaw_from"] = _rot_y();
			if (_after == "aim") {
				phase = "aim";
				_plan["aim_t"] = 0.0;
				aim_wanted = true;
				if (_victim) _victim->call("be_hijacked", this, String("gun"));
				if (_passenger) _passenger->call("be_hijacked", this, String("gun"));
			} else {
				_begin(_after);
				if (_after == "pull") {
					if (_victim) _victim->call("be_hijacked", this, String("pull"));
					if (_passenger) _passenger->call("be_hijacked", this, String("pull"));
				}
			}
		}
		return;
	}
	if (phase == "aim") {
		// standing at the window, facing it, the gun held up (TravHold, from the input: aim_wanted); not a move
		const double face = _plan["face"];
		Vector3 r = body->get_rotation();
		r.y = (real_t)lerp_angle(r.y, face, std::min(dt / ALIGN_TIME, 1.0));
		body->set_rotation(r);
		_plan["aim_t"] = (double)_plan["aim_t"] + dt;
		const String vp = _victim ? (String)_victim->get("phase") : String();
		// held until the driver has got out and backed away from the door
		if ((double)_plan["aim_t"] > 1.0 && (!_victim || vp == "back_away" || vp == "flee" || vp == "")) {
			aim_wanted = false;
			// then in, the usual way (the door is open)
			enter(car, 0, "");
		}
	}
}

// the move: called by the body every tick with the seconds since it began
Dictionary TravCar::_step(double t) {
	double t0 = _plan.get("t0", -1.0);
	if (t0 < 0.0) { t0 = t; _plan["t0"] = t; }
	const double tau = t - t0;
	const double dt = 1.0 / 60.0;
	const double cy = car ? _car_yaw() : _rot_y();

	if (phase == "align" || phase == "in") {
		const String act = _plan["act"];
		const Vector3 start = _plan["start"];
		const double yaw0 = _plan["yaw0"];
		if (phase == "align") {
			// the study: "slide and turn the body over a short fixed time so it starts at the clip's native distance"
			const double u = ss(0.0, ALIGN_TIME, tau);
			Dictionary o = _out(((Vector3)_plan["from"]).lerp(start, (real_t)u), lerp_angle(_plan["yaw_from"], yaw0, u), act, 0.0, false);
			if (tau >= ALIGN_TIME) { phase = "in"; _plan["t0"] = t; }
			return o;
		}
		const double L = _len(act);
		const double ct = std::min(tau, L);
		Vector3 pos = start + _line(act, yaw0) * (real_t)_along(act, ct);
		// the hips' way down onto the seat: his seat, not the take's (the share of the way down made so far)
		const double h0 = _plan["h0"], hL = _plan["hL"];
		const double down = std::fabs(h0 - hL) > 0.05 ? clamp01((h0 - (double)_hips(act, ct).y) / (h0 - hL)) : ss(0.5 * L, L, ct);
		pos.y += (real_t)((double)_plan["dy"] * down);
		// the take's own door keys (as measured in the lab), the hand that opens it is the take's own
		const double maxd = std::max((double)Dictionary(_marks.get(side == 0 ? "door_l" : "door_r", Dictionary())).get("max_deg", 68.0), 1.0);
		_door(keyed(DOOR_IN, 6, ct) / maxd);
		Dictionary o = _out(pos, yaw0 + _turn(act, ct), act, ct, true);
		if (tau >= L) {
			// seated: from the take's last pose into the seated hold (both have his hips on the seat)
			phase = "seated"; _plan["t0"] = t; in_car = true;
			_seat_act = side == 0 ? "cl_seat" : "cl_seat_idle";
			_door(0.0);
			if (_how.contains("hotwire") && !engine_on) hotwire();
		}
		return o;
	}

	if (phase == "elbow") {
		const String act = "cl_elbow";
		if (!_plan.has("elbow_go")) { _plan["elbow_go"] = true; _plan["t0"] = t; }
		const double u = ss(0.0, ALIGN_TIME, tau);
		Vector3 at = ((Vector3)_plan["from"]).lerp((Vector3)_plan["elbow_at"], (real_t)u);
		const double ct = std::min(tau, _len(act));
		if (!window_broken && ct >= ELBOW_HIT) {
			window_broken = true;
			if (car && car->has_method("break_window")) car->call("break_window", side);
		}
		Dictionary o = _out(at, lerp_angle(_plan["yaw_from"], _plan["elbow_yaw"], u), act, ct, false);
		if (tau >= _len(act)) {
			o["done"] = true; o["exit"] = Vector3();
			// then the door, the usual way (walk to the take's start)
			phase = "walk"; _after = "align"; _walked = 0.0;
		}
		return o;
	}

	if (phase == "pull") {
		const String act = "cl_pull";
		const double L = _len(act);
		const double u = ss(0.0, ALIGN_TIME, tau);
		const Vector3 at = ((Vector3)_plan["from"]).lerp((Vector3)_plan["stand"], (real_t)u);
		const double ct = std::min(tau, L);
		_door(ss(PULL_DOOR - DOOR_SNAP, PULL_DOOR, ct));
		if (ct >= PULL_GRAB && !(bool)_plan.get("grabbed", false)) {
			_plan["grabbed"] = true;
			if (_victim) _victim->call("pulled_out");
			if (_passenger) _passenger->call("exit", String("hurry"));
		}
		Dictionary o = _out(at, lerp_angle(_plan["yaw_from"], _plan["face"], u), act, ct, false);
		if (tau >= L) {
			o["done"] = true; o["exit"] = Vector3();
			_plan_entry(car, 0, "");      // (the door is open; he walks to the take's start and gets in)
		}
		return o;
	}

	if (phase == "seated" || phase == "hotwire") {
		if (car == nullptr) { Dictionary o = _out(body->get_global_position(), _rot_y(), "cl_seat", 0.0, true); o["done"] = true; o["exit"] = Vector3(); return o; }
		_seat_t += dt;
		String act = _seat_act;
		double ct = std::min(_seat_t, _len(act));
		bool hands = side == 0 && (act == "cl_seat" || act == "cl_seat_look");
		// the look back while reversing (driver only)
		_look_w = std::min(std::max(_look_w + (reversing && side == 0 ? dt : -dt) / LOOK_FADE, 0.0), 1.0);
		if (side == 0 && _seat_act == "cl_seat") {
			if (_look_w > 0.5) { act = "cl_seat_look"; ct = std::min(_seat_t, _len(act)); }
		}
		if (_seat_act == "cl_seat" && _look_w <= 0.0) _seat_t = std::min(_seat_t, 0.1);
		if (_seat_act == "cl_seat_idle" || _seat_act == "cl_seat_disbelief" || _seat_act == "cl_seat_cower") ct = std::fmod(_seat_t, _len(act));
		if (_brace_t >= 0.0) {
			_brace_t += dt;
			act = "cl_seat_brace"; ct = std::min(_brace_t, 0.9); hands = false;       // (arms out by 0.9 s on the take)
			if (_brace_t > BRACE_MOST) _brace_t = -1.0;
		}
		if (_crash_t >= 0.0) {
			_crash_t += dt;
			act = "cl_seat_crash"; ct = _crash_t; hands = false;
			if (_crash_t >= _len(act)) _crash_t = -1.0;
		}
		if (phase == "hotwire") {
			_hot_t += dt;
			act = "cl_seat_hotwire"; ct = std::min(_hot_t, _len(act)); hands = false;
			if (_hot_t >= HOTWIRE_TIME) { phase = "seated"; engine_on = true; _hot_t = -1.0; last = "hotwired"; }
		}
		// the victim at gunpoint: hands up, then out by himself
		if (_seat_act == "cl_seat_hands_up" && _plan.has("gun_t")) {
			_plan["gun_t"] = (double)_plan["gun_t"] + dt;
			if ((double)_plan["gun_t"] > HANDS_UP_TIME) { in_car = false; phase = "exit_hands_up"; _plan["t0"] = t; _plan.erase("gun_t"); }
		}
		if (_seat_act == "cl_seat_cower" && _plan.has("cower_t")) _plan["cower_t"] = (double)_plan["cower_t"] + dt;
		// the phone at the wheel takes his hands off it (the phone layer: TravCharacter)
		if ((int64_t)body->get("phone") != 0) hands = false;
		_hands_w = std::min(std::max(_hands_w + (hands ? dt : -dt) / HANDS_FADE, 0.0), 1.0);
		Dictionary o = _out(_seat_pos(act, ct), cy, act, ct, true);
		o["hand"] = _wheel_hands();
		return o;
	}

	if (phase == "out" || phase == "exit_hands_up") {
		const bool hands_up = phase == "exit_hands_up";
		const String act = hands_up ? (side == 0 ? "cl_exit_hands_up" : "cl_exit_hands_up_p") : (side == 0 ? "car_out" : "cl_out_p");
		const double pace = (_how == "hurry" && !hands_up) ? HURRY : 1.0;
		const double L = _len(act);
		const double ct = std::min(tau * pace, L);
		if (!_plan.has("out_start")) {
			// the take's first frame has his hips on the seat; it is turned so that at its start he faces the car's front
			const double yaw0 = cy - _turn(act, 0.0);
			Vector3 start = _mark("seat_hips") - _at_yaw(_hips(act, 0.0), yaw0);
			const real_t gy = _car_xf().origin.y + (real_t)(double)_marks.get("ground", 0.0);
			_plan["out_dy"] = (double)start.y - (double)gy;
			start.y = gy;
			_plan["out_start"] = start;
			_plan["out_yaw0"] = yaw0;
			_plan["out_h0"] = (double)_hips(act, 0.0).y;
			_plan["out_hL"] = (double)_hips(act, L).y;
		}
		const Vector3 start = _plan["out_start"];
		const double yaw0 = _plan["out_yaw0"];
		Vector3 pos = start + _line(act, yaw0) * (real_t)_along(act, ct);
		const double h0 = _plan["out_h0"], hL = _plan["out_hL"];
		const double seated = std::fabs(hL - h0) > 0.05 ? clamp01(1.0 - ((double)_hips(act, ct).y - h0) / (hL - h0)) : 1.0 - ss(0.0, 0.5 * L, ct);
		pos.y += (real_t)((double)_plan["out_dy"] * seated);
		const double maxd = std::max((double)Dictionary(_marks.get(side == 0 ? "door_l" : "door_r", Dictionary())).get("max_deg", 68.0), 1.0);
		_door(std::min(keyed(DOOR_OUT, 4, ct) / maxd, 1.0));
		Dictionary o = _out(pos, yaw0 + _turn(act, ct), act, ct, ct < 0.5 * L);
		if (ct >= L) {
			o["done"] = true; o["exit"] = Vector3();
			_door(0.0);
			if (hands_up || _against) {
				phase = hands_up ? "back_away" : "flee";
				_plan["t0"] = -1.0; _plan.erase("out_start");
				_plan["flee_from"] = (Vector3)o["pos"];
				_plan["flee_yaw"] = (double)o["yaw"];
				_begin(phase);
				o["done"] = false;
			} else {
				phase = ""; car = nullptr;
			}
		}
		return o;
	}

	if (phase == "dive") {
		const String act = "cl_dive";
		const double L = _len(act);
		const double ct = std::min(tau, L);
		if (!_plan.has("dive_start")) {
			// he goes out sideways through the door (the take dives to his left: the driver's door; the passenger's
			// side is the same take facing backward, so that its left is the car's right)
			const double yaw0 = side == 0 ? cy : wrap_pi(cy + Math_PI);
			Vector3 start = _mark("seat_hips") - _at_yaw(_hips(act, 0.0), yaw0);
			start.y = _car_xf().origin.y + (real_t)(double)_marks.get("ground", 0.0);
			_plan["dive_start"] = start;
			_plan["dive_yaw"] = yaw0;
			_plan["drift"] = Vector3();
		}
		_door(ss(0.0, DOOR_SNAP, ct));
		// the car's speed, dying away (NOT in the study: a person thrown from a moving car is not in it)
		const Vector3 v0 = _plan.get("car_v", Vector3());
		_plan["drift"] = (Vector3)_plan["drift"] + v0 * (real_t)(std::exp(-tau / DIVE_DRAG) * dt);
		const double yaw0 = _plan["dive_yaw"];
		Vector3 pos = (Vector3)_plan["dive_start"] + _line(act, yaw0) * (real_t)_along(act, ct) + (Vector3)_plan["drift"];
		Dictionary o = _out(pos, yaw0 + _turn(act, ct), act, ct, ct < 0.4 * L);
		if (tau >= L) { o["done"] = true; o["exit"] = Vector3(); phase = ""; car = nullptr; }
		return o;
	}

	if (phase == "pulled") {
		// dragged out sideways from the seat and thrown down beside the car: his body slides from the seat to the
		// door's outside while the take starts, then the take carries him (its travel turned so that it goes out
		// from the car and toward its front, THROW_SPREAD_DEG)
		const String act = "cl_pulled";
		const double L = _len(act);
		const double ct = std::min(PULLED_FROM + tau, L);
		const Transform3D cx = _car_xf();
		if (!_plan.has("pulled_start")) {
			Vector3 out_dir = cx.basis.xform(Vector3(side == 0 ? 1.0f : -1.0f, 0, 0));
			const Vector3 fr = cx.basis.get_column(2);
			Vector3 away = (out_dir * (real_t)std::cos(Math::deg_to_rad(THROW_SPREAD_DEG)) + fr * (real_t)std::sin(Math::deg_to_rad(THROW_SPREAD_DEG))).normalized();
			away.y = 0;
			// the body turned so that the take's own line of travel points along `away` (it travels backward: he
			// faces the car as he is thrown from it)
			const double ya = _yaw_of(away);
			const Vector3 l = _line(act, ya);
			const double yaw = l.length_squared() > 1e-6 ? ya + std::atan2((double)l.cross(away).y, (double)l.dot(away)) : ya;
			Vector3 out_at = _mark("handle") + out_dir.normalized() * 0.35f;
			out_at.y = cx.origin.y + (real_t)(double)_marks.get("ground", 0.0);
			_plan["pulled_start"] = out_at;
			_plan["pulled_yaw"] = yaw;
		}
		const double yaw = _plan["pulled_yaw"];
		const double u = ss(0.0, 0.45, tau);
		Vector3 pos = ((Vector3)_plan["from"]).lerp((Vector3)_plan["pulled_start"], (real_t)u) + _line(act, yaw) * (real_t)_along(act, ct);
		Dictionary o = _out(pos, lerp_angle(cy, yaw, u) + _turn(act, ct), act, ct, tau < 0.45);
		if (ct >= L) {
			phase = "getup"; _plan["t0"] = t;
			_plan["getup_at"] = pos;
			_plan["getup_yaw"] = (double)o["yaw"];
			_door(1.0);
		}
		return o;
	}

	if (phase == "getup") {
		const String act = "cl_get_up";
		const double L = _len(act);
		const double ct = std::min(tau, L);
		Dictionary o = _out((Vector3)_plan["getup_at"], (double)_plan["getup_yaw"] + _turn(act, ct), act, ct, false);
		if (tau >= L) {
			_plan["flee_from"] = (Vector3)o["pos"];
			_plan["flee_yaw"] = (double)o["yaw"];
			phase = (bool)_plan.get("fight", false) ? "fight" : "flee";
			_plan["t0"] = t;
		}
		return o;
	}

	if (phase == "back_away") {
		// at gunpoint, out of the car: he backs off with his hands up, facing the gun, then runs
		const String act = "cl_hands_up_back";
		const double L = _len(act);
		const double ct = std::min(tau, L);
		Vector3 from = _plan["flee_from"];
		double yaw = _plan["flee_yaw"];
		if (_against) {
			Node3D *h = Object::cast_to<Node3D>((Object *)_against->get("body"));
			if (h && !_plan.has("faced")) {
				Vector3 to = h->get_global_position() - from; to.y = 0;
				if (to.length() > 0.1) { _plan["faced"] = true; _plan["flee_yaw"] = _yaw_of(to); yaw = _plan["flee_yaw"]; }
			}
		}
		Dictionary o = _out(from + _line(act, yaw) * (real_t)_along(act, ct), yaw + _turn(act, ct), act, ct, false);
		if (tau >= L) {
			phase = "flee"; _plan["t0"] = t;
			_plan["flee_from"] = (Vector3)o["pos"];
			_plan["flee_yaw"] = wrap_pi(yaw + Math_PI);      // (turned round to run)
		}
		return o;
	}

	if (phase == "flee") {
		// running off, looking back (the take's own pace and line), then handed back to the body
		const String act = "cl_flee";
		const double L = _len(act);
		const double yaw = _plan["flee_yaw"];
		const double loops = std::floor(tau / L);
		const double ct = tau - loops * L;
		const Vector3 per = _line(act, yaw) * (real_t)_along(act, L);
		Dictionary o = _out((Vector3)_plan["flee_from"] + per * (real_t)loops + _line(act, yaw) * (real_t)_along(act, ct), yaw, act, ct, false);
		if (tau >= FLEE_TIME) {
			o["done"] = true;
			o["exit"] = _line(act, yaw) * (real_t)(_along(act, L) / L);
			phase = ""; car = nullptr; _against = nullptr;
		}
		return o;
	}

	if (phase == "fight") {
		// fighting back: he turns on the one who took his car and throws a punch (the character's own fight take)
		const String act = "fight_cross";
		const double L = _len(act);
		double yaw = _plan["flee_yaw"];
		if (_against) {
			Node3D *h = Object::cast_to<Node3D>((Object *)_against->get("body"));
			if (h) { Vector3 to = h->get_global_position() - (Vector3)_plan["flee_from"]; to.y = 0; if (to.length() > 0.1) yaw = _yaw_of(to); }
		}
		Dictionary o = _out(_plan["flee_from"], yaw, act, std::min(tau, L), false);
		if (tau >= L) { o["done"] = true; o["exit"] = Vector3(); phase = ""; car = nullptr; }
		return o;
	}

	// nothing to do: hand the body back
	Dictionary o = _out(body->get_global_position(), _rot_y(), "cl_seat", 0.0, false);
	o["done"] = true;
	o["exit"] = Vector3();
	return o;
}
