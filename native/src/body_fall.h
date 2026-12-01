// BodyFall: one new body (a TravBody) taken over by the active ragdoll, and given back (1 Dec 2026, the crowd's rebuild,
// phase 0). Made for the player hit by a car: until now the crowd knocked down his OLD figure (CityPed), hidden since he
// is the new body, and froze him; the body you see was pushed along upright in front of the car and stood frozen.
//
// The steps are the crowd's own for its new bodies (CityCrowd::react_start_rag, react_physics, react_end in
// city_crowd_react.cpp, 30 Nov; reports/RAGDOLL STUDY.md), moved here for one body, unchanged:
//  - TAKE-OVER: the balancing body (pb::Person, ped_body.h) built from the body's own skeleton (ReactBody, city_react.h);
//    the body stands still (its process off); its skeleton's other modifiers off, things in its hands hidden.
//  - THE RAGDOLL: every tick the ground under the pelvis (one ray), the cars within 9 m as boxes that push him, a push over
//    its ticks; the body follows the pelvis; the bones written. On his feet and quiet: handed back where he stands. Lying:
//    after LIE_MIN (a car faster than 8 m/s: LIE_HURT) he gets up with his own take by the way he lies (face up
//    CL_Getting_Up, face down Push_Up_To_Idle), laid where he lies, his lying pose blended out.
//  - The pose the ragdoll left is blended out (ReactMod, the first modifier) over BLEND_STAND or BLEND_GETUP.
// The new crowd's bodies will use it too.
#pragma once
#ifdef TRAV_IN_GAME

#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <cstdint>
#include <vector>

namespace godot {

struct ReactBody;
class ReactMod;
class ReactMove;

struct BodyFall {
	int mode = 0;               // 0 nothing, 2 the ragdoll has him, 3 getting up (his take), 4 handed back (the blend)
	float t = 0.0f;             // seconds in this mode
	float blend = 0.0f;         // the hand-back blend left (s)
	bool hard = false;          // he fell (not only staggered)
	bool stay = false;          // a hard car hit: he lies LIE_HURT
	int falls = 0, staggers = 0, getups = 0;
	float worst_slide = 0.0f;   // (told) a planted foot's slide
	bool busy() const { return mode == 2 || mode == 3; }
	// the ragdoll has him and he is off his feet, or he is getting up
	bool down() const;
	// where his pelvis is (the ragdoll's), or nothing when it does not have him
	bool pelvis(Vector3 &r_at) const;
	// take him over: every part moving at p_vel (world) at first, p_imp a push on the part nearest p_at over a fifth of a
	// second (the old figure's launch and push, CityPed); p_down knocked down at
	// once; p_stay he lies long. False if no ragdoll could be made (a bone missing).
	bool start(CharacterBody3D *p_body, Skeleton3D *p_sk, const Vector3 &p_vel, const Vector3 &p_imp, const Vector3 &p_at, bool p_down, bool p_stay);
	// how long he lies after a hard hit (p_stay) before he gets up (the crowd's people: 6 s)
	float lie_hurt = 6.0f;
	// a physics tick; p_cars: the cars as CityTraffic::cars_for_people gives them (7 floats each)
	void step(double p_dt, CharacterBody3D *p_body, Skeleton3D *p_sk, const std::vector<float> &p_cars);
	// let him go at once wherever he is (he is put somewhere else: CityPlayer::stand_at); his modifiers and things back
	void cancel(CharacterBody3D *p_body, Skeleton3D *p_sk);
	~BodyFall();

private:
	ReactBody *rb = nullptr;
	ReactMod *mod = nullptr, *bmod = nullptr;
	ReactMove *move = nullptr;
	std::vector<uint64_t> off_mods, hidden;
	Vector3 imp; int imp_n = 0, imp_part = 1;
	void end(CharacterBody3D *p_body, Skeleton3D *p_sk, bool p_handback);
	ReactMod *blend_mod(Skeleton3D *p_sk);
};

} // namespace godot
#endif
