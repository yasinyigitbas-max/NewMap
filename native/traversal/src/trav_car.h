// Life in and around a car (28 Nov 2026, the car-life job: "a full set of in-car, phone and car-hijack animations"):
// getting in and out by either front door (calmly, in a hurry, diving out of a moving car), sitting, steering with
// both hands on the wheel, looking back while reversing, bracing for a crash and being hit, hotwiring, breaking a side
// window with an elbow, the phone at the wheel, and both hijacks with the victim's and the passenger's side of them.
// C++ only (his ground rule); there is no script version. It is a node of its own beside TravInteract, which is not
// touched: the lab's stage 23 (the van, TravInteract::_car) and its parity proof are as they were.
//
// A car is any Node3D that carries the meta "car_marks" (its entry of vehicles/car_marks.json: seat, wheel, doors,
// handle, window, stand; car frame +z forward, +x the car's LEFT, the driver's side) and, if it can, the methods
// set_door(open 0..1) (the driver's door) and set_door_right(open 0..1), break_window(side) (CityCar in the game;
// tests/car_prop.gd in the lab).
//
// The study is silent on cars: "How people get into and out of cars could not be sourced at all", and stage 23 "will
// rest on clip measurement alone". What it does say is followed: "Vehicle entry is a chain of named tasks (go to door,
// align, open door, enter seat, close door)"; "Before the move, slide and turn the body over a short fixed time so it
// starts at the clip's native distance from the wall, facing it"; "between hand contact and landing, scale it again
// to reach the measured landing point"; "From hand contact to release, hold the hands on the measured ledge points with
// arm TwoBoneIK3D". Every timing and offset here that is not read off a take is marked NOT in the study.
#pragma once

#include <godot_cpp/classes/animation.hpp>
#include <godot_cpp/classes/animation_library.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <vector>

namespace godot {

// Fitting the seated pose to the car he sits in (29 Nov, Yasin: "sitting in car pose may need to change because he
// didnt fit in the car, his head poked out of the roof and feet were visible under"). The seated takes were made in the
// lab's tall van (hips 0.84 m over the ground, the floor 0.28 m); in a saloon the hips are 0.43 to 0.58 m over the
// ground and the floor 0.26 to 0.35 m: the legs went through the floor, the head through the roof. While he sits, this
// modifier (before the hands are placed): (1) leans his upper body back at the lower back until the top of his head
// is under the roof, at most the study's "lower back ... 31 back", then at the mid-back, at most its 22 back; then each
// hand held on the wheel is brought back to it by an exact two-bone solve of that arm (the elbow on its own side) (this runs after the hands are
// placed: they bend the trunk forward to reach, which would lift the head again); (2) swings each leg up at the hip, its knee bend kept,
// until the ankle is over the floor; the foot keeps its own turn in the world (flat on the floor).
class TravSeatFit : public SkeletonModifier3D {
	GDCLASS(TravSeatFit, SkeletonModifier3D)
public:
	static constexpr double LEAN_MOST_DEG = 31.0;   // the study's lower-back limit, back
	static constexpr double MID_MOST_DEG = 22.0;    // ... and the mid-back's, back (the study: "Mid-back | 26 forward, 22 back")
	static constexpr double HEAD_OVER = 0.23;       // the top of his head over its joint (TravCharacter HEAD_OVER_JOINT)
	static constexpr double SINK_MOST = 0.06;       // over the roof: his hips sink into the cushion this far at most, before he leans (m; mine)
	static constexpr double ROOF_GAP = 0.04;        // kept under the roof (m; mine)
	static constexpr double ANKLE_OVER = 0.10;      // the ankle joint over the floor (m; mine, his shoe)
	double weight = 0.0;
	double roof_y = 1e9, floor_y = -1e9;
	Vector3 lateral = Vector3(1, 0, 0);     // the car's left, world
	Vector3 ahead = Vector3(0, 0, 1);       // the car's front, world
	Vector3 hand_at[2];                     // where the palms are held (on the wheel's rim), world; weight 0 = not held
	double hand_w[2] = { 0.0, 0.0 };
	double lean_deg = 0.0, mid_deg = 0.0, short_by = 0.0, sink = 0.0, leg_deg[2] = { 0.0, 0.0 };       // what was done this tick (tests)
	void _process_modification_with_delta(double p_delta) override;
protected:
	static void _bind_methods() {}
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);
	int _b[12] = { -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1 };      // spine, head, upleg L/R, leg L/R, foot L/R, spine1, hips, arm L/R
	int _hand_b[2] = { -1, -1 }, _fore_b[2] = { -1, -1 }, _knuck_b[2] = { -1, -1 };
};

class TravCar : public Node {
	GDCLASS(TravCar, Node)

public:
	// timings that are not on any take: ALL NOT in the study (mine), to be tuned by eye
	static constexpr double ALIGN_TIME = 0.35;      // slide and turn onto a take's first frame (the study's "short fixed time"; the lab's interact uses 0.35 too)
	static constexpr double WALK_AT = 0.12;         // close enough to a take's start to begin it (m)
	static constexpr double WALK_MOST = 3.0;        // give up walking to a door after this long without getting 0.25 m nearer (s): stuck
	                                                // (29 Nov, the phone's autoplay: a fixed 6 s gave up on a car 30 m away)
	static constexpr double HURRY = 1.6;            // getting out in a hurry: the calm take this many times as fast
	static constexpr double WHEEL_TURN_DEG = 90.0;  // the wheel turns this far at full lock
	static constexpr double WHEEL_TILT_DEG = 20.0;  // the wheel's face leans back this far from upright
	static constexpr double WRIST_BACK = 0.09;      // the wrist held this far back from the rim, toward him (m)
	static constexpr double WRIST_OUT = 0.02;       // ... and this far outside it (m)
	static constexpr double HANDS_FADE = 0.25;      // hands onto / off the wheel (s)
	static constexpr double LOOK_FADE = 0.3;        // into / out of the look back (s)
	static constexpr double BRACE_MOST = 1.2;       // the brace is held this long at most after it was asked for (s)
	static constexpr double HOTWIRE_TIME = 3.97;    // the hotwire take's own length: the engine starts at its end
	static constexpr double DIVE_DRAG = 0.35;       // diving out: his share of the car's speed dies away over this (s)
	static constexpr double DOOR_SNAP = 0.25;       // a door thrown open (hurry, dive, pull) (s)
	static constexpr double PULL_GRAB = 1.30;       // the pull-out take: his hands close on the driver (read off CL_Pull_Out, seed 1)
	static constexpr double PULL_DOOR = 0.50;       // ... the door has been yanked open by then (s)
	static constexpr double PULLED_FROM = 0.0;      // the pulled-out take from here
	static constexpr double THROW_SPREAD_DEG = 40.0; // the victim is thrown out and toward the car's front by this much (so the two do not meet)
	static constexpr double STAND_OUT = 0.65;       // where the hijacker stands: this far out from the door's outer face (m)
	static constexpr double AIM_OUT = 1.10;         // ... aiming through the window: this far out from it (m)
	static constexpr double HANDS_UP_TIME = 1.5;    // the victim at gunpoint: hands up in the seat this long before he gets out (s)
	static constexpr double ELBOW_HIT = 1.40;       // the elbow take: the elbow meets the glass here (read off CL_Elbow_Window, seed 2)
	static constexpr double ELBOW_OUT = 0.45;       // standing side-on this far out from the window (m)
	static constexpr double SHUFFLE_TIME = 1.3;     // in by the passenger's door: across to the driver's seat over this (s)
	static constexpr double SHUFFLE_LIFT = 0.05;    // ... his hips lifted this much at the middle, over the console (m)
	static constexpr double REACH_IN = 1.6;         // GET IN only this near the car's body (m; the HUD offers it within 1.4). Mine.
	static constexpr double REACH_TAKE = 3.0;       // TAKE CAR (a hijack) this near (the HUD finds cars within 2.5). Mine.
	static constexpr double FLEE_TIME = 3.0;        // a victim runs off for this long, then is handed back (s)

	CharacterBody3D *body = nullptr;
	Node *character = nullptr;      // the body's TravCharacter (found as its child "Character" if not set)
	bool enabled = true;

	// what the owner reads (the game, the tests)
	String phase;                   // "" on foot; walk, align, in, shuffle, seated, out, dive, elbow, pull, aim, pulled, getup, flee, fight, hands_up, exit_hands_up, back_away, hotwire
	String last;                    // the last thing begun (tests)
	int plays = 0;
	bool in_car = false;            // seated in it (from the end of getting in to the start of getting out)
	bool engine_on = true;          // false after getting into a parked car with "hotwire", until the hotwire is done
	bool aim_wanted = false;        // at gunpoint: the owner should hold the aim key (TravHold aims only from the input)
	bool window_broken = false;
	int side = 0;                   // 0 the driver's door (the car's left, +x), 1 the passenger's
	Node3D *car = nullptr;
	double steer = 0.0;             // -1 .. 1, + = to the right (the owner sets it every tick while he drives)
	bool reversing = false;         // the owner sets it: he looks back over his right shoulder

protected:
	Dictionary _marks;
	Dictionary _plan;
	double _walked = 0.0;           // seconds since he last got 0.25 m nearer to where he walks
	double _walk_best = 1e9;        // the nearest he has been to it (m)
	double _walk_total = 0.0;       // seconds walking to it (the stick cancels it after the first 0.2)
	bool _walk_stuck(double d, double dt);
	double _off_car(Node3D *p_car) const;       // how far his body is from the car's body (its box from the marks), flat
	std::vector<Vector3> _route;    // corners to walk round the car by, before its door
	String _how;                    // how he gets in / out: "", hotwire, break; calm, hurry, dive
	String _after;                  // what follows the current phase
	Object *_victim = nullptr;      // the victim's TravCar (hijacks)
	Object *_passenger = nullptr;   // the passenger's TravCar (hijacks)
	Object *_against = nullptr;     // the hijacker's TravCar (the victim's side)
	String _hijack;                 // "pull" / "gun" (both sides)
	int _hside = 0;                 // the hijacker's door: 0 the driver's, 1 the passenger's (the nearer one)
	Object *_runner = nullptr;      // taken from the passenger's side by hand: the one who gets out by himself, in a hurry
	uint64_t _runner_id = 0;
	double _hands_w = 0.0;
	double _look_w = 0.0;
	double _brace_t = -1.0;         // seconds since a brace was asked for, or under 0
	double _crash_t = -1.0;         // seconds into the crash take, or under 0
	double _hot_t = -1.0;           // seconds into the hotwire, or under 0
	double _seat_t = 0.0;
	String _seat_act = "cl_seat";

	Ref<AnimationLibrary> _lib;
	// the things pointed at are checked by their object ids at every entry point (a car or a person can be freed while
	// this one lives: the game puts its hijack people away, a scene is torn down)
	uint64_t _car_id = 0, _victim_id = 0, _passenger_id = 0, _against_id = 0;
	void _alive();
	// where each palm ended up from its wrist in the last drawn pose (car frame), read on skeleton_updated: the next
	// wrist is placed so that the palm lands on the rim
	Vector3 _palm_off[2];
	bool _palm_seen[2] = { false, false };
	int _bone_hand[2] = { -1, -1 }, _bone_knuckle[2] = { -1, -1 };
	class Skeleton3D *_skel = nullptr;
	void _drawn();
	class TravSeatFit *_fit = nullptr;
	double _fit_w = 0.0;
	void _seat_fit(double dt, bool on);
	void _hook_skeleton();

	static void _bind_methods();
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);

	// the car's frame
	Transform3D _car_xf() const;
	Vector3 _mark(const String &k) const;           // a point of the marks, in the world (for the passenger, the _p twin)
	Vector3 _mark_side(const String &k, int s) const;
	double _car_yaw() const;                         // the body yaw that faces the car's front
	void _door(double open);
	// a take: its travel and turn (ClipData, mirrored for _M), the hips in the body's own axes (the library's tracks)
	String _clip_of(const String &act) const;
	double _len(const String &act) const;
	double _along(const String &act, double t) const;
	Vector3 _dir(const String &act) const;
	double _turn(const String &act, double t) const;
	Vector3 _hips(const String &act, double t) const;
	// (29 Nov, reports/GAME COST.md) a take's ClipData read once: its hips and yaw arrays and fps, by clip name (without
	// _M). The same numbers as loading it again each call (ResourceLoader's cache gives the same resource), without
	// the load and the arrays' copies three times a tick (about 1.2 ms a tick getting in or out, cloud PC)
	struct ClipNums { bool ok = false; PackedVector3Array hips; PackedFloat32Array yaw; double fps = 0.0; };
	mutable std::vector<std::pair<String, ClipNums>> _clip_nums;
	const ClipNums &_nums(const String &c) const;
	Vector3 _line(const String &act, double yaw) const;
	Vector3 _at_yaw(const Vector3 &v, double yaw) const;
	double _yaw_of(const Vector3 &fwd) const;
	double _rot_y() const;

	Dictionary _out(const Vector3 &pos, double yaw, const String &act, double t, bool free);
	Vector3 _seat_pos(const String &act, double t) const;     // the body's place that puts this take's hips on the seat
	void _begin(String ph);
	bool _walk_to(const Vector3 &to, double dt);
	bool _plan_entry(Node3D *p_car, int p_side, const String &p_how);
	Array _wheel_hands() const;

public:
	TravCar();
	void _ready() override;
	void _physics_process(double dt) override;
	Dictionary _step(double t);

	// the player and NPCs
	bool enter(Node3D *p_car, int p_side, const String &p_how);     // walk to the door and get in ("" / hotwire / break; + "shuffle": by the passenger's door, then across to the wheel)
	bool exit(const String &p_how);                                 // calm / hurry / dive
	bool sit_in(Node3D *p_car, int p_side);                         // put straight into the seat (NPC drivers, passengers, victims)
	void brace();
	void crash(double p_strength);
	bool hotwire();
	// hijacks: the player's side, and the victim's and the passenger's (called by the hijacker)
	bool hijack(Node3D *p_car, const String &p_how, Object *p_victim, Object *p_passenger);
	void be_hijacked(Object *p_by, const String &p_how);
	void pulled_out();
	void fight_back(bool p_on);
	void leave_car();       // put away at once (tests, the game's own leave)
	bool get_in_car() const { return in_car; }
	String get_phase() const { return phase; }
};

} // namespace godot
