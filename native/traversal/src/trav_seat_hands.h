// A seated person's hands on his own thighs (PLAYTEST_R11 #3 follow-up, Yasin 30 Nov: "also make sure hands land on
// the legs if thy are supposed to be there, they are suspended in air now, check for different cast members as their
// proportions are wildly different"). The sitting take was made on the player's body; on a body of other proportions
// its hands hang in the air over the thighs. (Its thighs are also turned out more or less on each body, so the top of
// the thigh is found each tick: the highest point of the skin round it, as the leg is posed now.) The study: "From hand contact to release, hold the hands on the measured
// ledge points with arm `TwoBoneIK3D`, faded in and out by `influence`. Body proportions differ from the capture, so
// without this the hands will miss." Here the measured points are on the body itself: the top of each thigh, found
// once on the body's own mesh. Each tick, at modifier time (the finished pose of the legs), the point is handed to
// the hands' IK (TravHandPlace's hold) with the weight the NPC character sets.
// NPC bodies only (trav_npc.cpp makes it); the player has none. Placed right before HandPlace.
#pragma once

#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <vector>

namespace godot {

class TravSeatHands : public SkeletonModifier3D {
	GDCLASS(TravSeatHands, SkeletonModifier3D)
	// NOT in the study, mine: where on the thigh the palm rests (share of the way from hip joint to knee), how far
	// out of the skin the palm's middle is put, and how far the palm's middle is from the wrist joint (TravHandPlace's
	// PALM, the same 8 cm the hands' other holds use)
	static constexpr double ALONG = 0.62;
	static constexpr double OUT = 0.035;      // (30 Nov, Yasin: "their hands are landing in their thighs": 0.02 was in)
	static constexpr double PALM = 0.08;
	int _up[2] = { -1, -1 };       // the thighs (UpLeg)
	int _knee[2] = { -1, -1 };     // the shins (Leg): the knee joint
	int _hand[2] = { -1, -1 };     // the hands, and the middle finger's first joint (the way the fingers point)
	int _mid[2] = { -1, -1 };
	std::vector<Vector3> _ring[2];   // the skin round each thigh at ALONG, in its UpLeg bone's rest space ...
	std::vector<Vector3> _ring_n[2]; // ... and its outward direction there: each tick the highest point is its top
	bool _ok[2] = { false, false };
	Node *_hands = nullptr;

protected:
	static void _bind_methods();

public:
	double w = 0.0;                // set each tick by TravNpcCharacter: 0 = the take's own hands
	void bind(Skeleton3D *sk, Node *hands);
	bool found(int side) const { return side >= 0 && side < 2 && _ok[side]; }
	void _process_modification_with_delta(double p_delta) override;
};

} // namespace godot
