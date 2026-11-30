// The ladder move (package G, 30 Nov 2026, reports/PLAYTEST_R11.md #23, Yasin: "none of these stairs are climbable,
// neither are ladders, we need them"). Not part of the script lab: written in C++ only (his ground rule, 27 Nov).
// A child of a TravBody (the player's, or an NPC's), beside its Traverse. It does nothing at all, and makes no physics
// query, while no ladder marker (a Node3D in the group "tl_ladder", made by the bake from the kit's ladders:
// tools/city/bake/climb_col.gd) stands within reach of the body. Near one, it mounts at the bottom (walking into the
// ladder) or at the top (walking off the edge where the ladder is), climbs with the stick (forward up, back down,
// nothing: holds on), and gets off at the top (onto the floor behind the ladder's top) or at the foot (feet on the
// ground). The study's numbers are its ladder clips (Part 3, "Cover, doors, cars, ladders, falls"):
//   "Start Climbing Ladder (feet to 0.99 m), Climbing ladder slow (1.17 m in 2.97 s), Climbing Ladder fast (0.50 m in
//   0.77 s), Climbing To Top ladder (up 1.63 m and off the top), Climbing Down ladder (1.26 m in 2.0 s)"
// Those five clips are NOT on his body (reports/player_v4 clips what arrived.md: batch 4, still to download), so the
// pose is a stand-in from his own takes until they are (see LADDER_* acts below, and reports/PLAYTEST_G.md).
#pragma once

#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector3.hpp>

namespace godot {

class TravLadder : public Node {
	GDCLASS(TravLadder, Node)

public:
	// --- from the study (Part 3, the ladder clips as measured on X Bot)
	static constexpr double START_FEET = 0.99;           // "Start Climbing Ladder (feet to 0.99 m)"
	static constexpr double UP_SPEED = 1.17 / 2.97;       // "Climbing ladder slow (1.17 m in 2.97 s)"
	static constexpr double UP_SPEED_RUN = 0.50 / 0.77;   // "Climbing Ladder fast (0.50 m in 0.77 s)"
	static constexpr double DOWN_SPEED = 1.26 / 2.0;      // "Climbing Down ladder (1.26 m in 2.0 s)"
	static constexpr double TOP_RISE = 1.63;             // "Climbing To Top ladder (up 1.63 m and off the top)"
	// --- the clips' lengths, from the measurement of the same folder (reports/Mixamo clip list by name.md); the study
	//     prints the travel, not these lengths
	static constexpr double START_TIME = 2.03;            // Start Climbing Ladder, 2.03 s
	static constexpr double TOP_TIME = 4.00;              // Climbing To Top ladder, 4.00 s
	// --- NOT in the study (mine, for Yasin to decide)
	static constexpr double REACH = 0.5;                  // the ladder is taken when his middle is this near its rungs' line
	static constexpr double FACING_DEG = 45.0;            // and the stick points at it within this angle
	static constexpr double LOOK_EVERY = 6;               // ticks between looks for a marker (none near: nothing else)
	static constexpr double LOOK_RANGE = 4.0;             // markers further than this are not looked at
	static constexpr double FROM_TOP_TIME = 4.00;         // getting on from the top: Climbing To Top ladder played the other way
	static constexpr double HAND_SPREAD = 0.18;           // each hand this far from the ladder's middle line
	static constexpr double SHOULDER = 1.44;              // the study: "shoulder 1.44 m" (the median US Army man): the hands' rung

	CharacterBody3D *body = nullptr;
	String refused;
	int plays = 0;
	int phase = 0;      // 0 off, 1 getting on at the foot, 2 on the rungs, 3 getting off at the top, 4 getting on from the top
	double feet = 0.0;  // his feet above the ladder's foot (the ground under the lowest rung)

	TravLadder();
	void _physics_process(double dt) override;
	Dictionary _climb(double t);
	bool take(Node3D *p_ladder, bool p_from_top);      // (for an NPC's brain: get on this ladder, at the foot or the top)
	Node3D *nearest() const;
	void set_body(Object *b) { body = Object::cast_to<CharacterBody3D>(b); }
	Object *get_body() const { return body; }
	void set_plays(int n) { plays = n; }
	int get_plays() const { return plays; }
	void set_phase(int n) { phase = n; }
	int get_phase() const { return phase; }
	void set_feet(double v) { feet = v; }
	double get_feet() const { return feet; }
	void set_refused(const String &v) { refused = v; }
	String get_refused() const { return refused; }

protected:
	static void _bind_methods();

private:
	int _tick = 0;
	uint64_t _lad = 0;
	double _pt = 0.0;          // seconds into the present phase
	double _cyc = 0.0;         // the climbing take's time
	double _foot_y = 0.0;      // the ground at the foot
	double _floor_y = 0.0;     // the floor behind the top (NAN: none)
	Vector3 _base;             // the body's place on the ladder at feet 0 (level), in front of the rungs
	Vector3 _out;              // the side it is climbed from
	Vector3 _exit;             // where he stands off the top
	Vector3 _side;             // along the rungs
	double _bottom = 0.0, _top = 0.0, _gap = 0.3, _yaw = 0.0;
	int _dir = 0;              // the stick this tick: +1 up, -1 down, 0 hold
	bool _read(Node3D *m);
	double _ray_y(const Vector3 &from, double down);
	Dictionary _out_dict(const Vector3 &pos, const String &clip, double clip_t, bool done);
	Array _hands_on(double feet_now);
};

} // namespace godot
