// An NPC body on the player's clips: line-for-line translations of traversal_lab/traversal/npc/body_fit.gd and
// npc_character.gd. The reasons for each thing are in the scripts. The player's character is TravCharacter and is
// not changed by these.
#pragma once

#include "trav_character.h"

namespace godot {

class TravBodyFit : public SkeletonModifier3D {
	GDCLASS(TravBodyFit, SkeletonModifier3D)
	double leg = 1.0;
	double seat = 0.0;
	double moved = 0.0;
	int _hips = -1;
	int _chain[2][4];
	Vector3 _theirs[2][4];
	double _sole[2] = { 0.0, 0.0 };
	double _sole_p[2] = { 0.0, 0.0 };

protected:
	static void _bind_methods();
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);

public:
	void bind(Skeleton3D *sk);
	void _process_modification_with_delta(double p_delta) override;
};

class TravNpcCharacter : public TravCharacter {
	GDCLASS(TravNpcCharacter, TravCharacter)
	static constexpr double SEAT_EASE = 0.2;
	SkeletonModifier3D *fit = nullptr;
	double leg = 1.0;
	double _seat = 0.0;
	class TravSeatHands *_seat_hands = nullptr;   // (30 Nov, PLAYTEST_R11 #3) seated hands on his own thighs: trav_seat_hands.h
	// (29 Nov, reports/NPC BODY COST.md; the game's, not the study's) the drawn pose of a person of the crowd far from
	// the camera: his AnimationTree and his skeleton (its modifiers: feet, hands, IK) are advanced once every
	// pose_every physics ticks, by the time of those ticks together, instead of every tick. His body (where he goes)
	// still moves every tick. 1 (every tick) is what it was; the crowd sets it from his distance (city_crowd_trav.cpp)
	int pose_every = 1;
	bool _pose_manual = false;
	int _pose_n = 0;
	double _pose_acc = 0.0;
	double _pose_dt = 0.0;
	bool _pose_fresh = false;
	double _step_acc = 0.0;      // (perf-2x PERF_STEP) the ticks his body skipped, given to its next step
	void _pose_tick(double dt);

protected:
	static void _bind_methods() {}
	bool _set(const StringName &p_name, const Variant &p_value);
	bool _get(const StringName &p_name, Variant &r_ret) const;
	Vector2 _gait_for(double v) override;
	void _measure(double dt) override;

public:
	void _ready() override;
	void _physics_process(double dt) override;
};

} // namespace godot
