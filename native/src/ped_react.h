// THE GRADED REACTIONS (30 Nov 2026, Yasin: "We need Ragdolls like GTA4 ... Player should be able to brush shoulders
// against the crowd and they shouldn't yell aww I think it's broken and just fall down and unless it's a forceful
// collision, they shouldn't feel that easy, and if it is, we should be affected by it too"). Plain C++, no Godot types:
// what one touch between two people does to each of them. The reasons and sources: reports/RAGDOLL STUDY.md.
//
// One impulse for both: two bodies meet, the one that comes faster along the line between them loses speed, the other
// gains it, by the same impulse J (N s) = reduced mass x (1 + e) x closing speed. A shoulder that only grazes has a
// small closing speed along that line (most of the motion goes past), so the same walk is a brush when it grazes and a
// bump when it meets square on. J decides the grade for the one who is hit, J / his own mass the speed he loses:
//   BRUSH    below BRUSH_J: the feet stay where they are (the upper body leans away and turns, he looks; no step)
//   STAGGER  up to FALL_J:  he steps to catch himself (the balancing body: steps, arms out), then walks on
//   FALL     from FALL_J:   he goes down (the active ragdoll: arms reach for the ground, the neck holds the head), lies
//                           a moment, and gets up with his own take by the way he lies
// Every number below is marked: the study's (reports/RAGDOLL STUDY.md, with its source), or NOT in the study (mine).
#pragma once
#include <cmath>

namespace pr {

enum Grade { G_NONE = 0, G_BRUSH = 1, G_STAGGER = 2, G_FALL = 3 };

// The people. Masses: NOT in the study (mine): a person of the crowd 72 kg at 1.75 m (the balancing body's own
// standard, ped_body.h Rest::mass); the player 80 kg.
constexpr float PLAYER_MASS = 80.0f;
constexpr float PERSON_MASS = 72.0f;
// How much of the closing speed is given back: two soft bodies that do not bounce. NOT in the study (mine).
constexpr float RESTITUTION = 0.1f;
// The grades for a person of 72 kg, in N s (scaled by his mass and his balance: skill 1 = an able adult).
// BRUSH_J: the balancing body takes 15 N s without a step and steps once at 30 (native/tests/ped_test.cpp, measured
// 30 Nov); a still-standing person keeps the feet planted while the centre of mass, pushed, stays over the feet
// (RAGDOLL STUDY, "Push recovery"): at 72 kg and BRUSH_J the speed given is 0.31 m/s.
constexpr float BRUSH_J = 22.0f;
// FALL_J: the balancing body catches a shove of 120 N s from behind in 3 steps and goes down at 170 (ped_test.cpp);
// sideways it went down at 80 already. 130 N s at 72 kg is 1.8 m/s given. NOT in the study as a number (mine, from
// the body's own test); the study's sources give the stepping limit as a lean or a speed, see the report.
constexpr float FALL_J = 130.0f;
// Sideways a person cannot step as far (a step across the other leg): the most a stagger may take sideways before
// it is a fall. From ped_test.cpp: 30 N s from the side is held, 80 is a fall. NOT in the study (mine).
constexpr float SIDE_STAGGER_MAX_J = 55.0f;
// The player is graded by the speed he loses: over PLAYER_STAGGER_DV he is staggered (his own hit take, in place).
// NOT in the study (mine): about what a head-on run into a standing person gives him (4 m/s: 2.1 m/s lost).
constexpr float PLAYER_STAGGER_DV = 1.2f;
// The two capsules: the player's (TravBody RADIUS 0.25) and a person's (city_crowd_extra.cpp, 0.24); touching = their
// centres within the sum and a hand's width (NOT in the study, mine: the capsules stop the player at 0.49 m)
constexpr float TOUCH_DIST = 0.25f + 0.24f + 0.06f;

struct Touch {
	float nx = 0, nz = 0;      // the line between them, from the player to the person (flat, unit)
	float closing = 0;         // how fast they come together along it (m/s; under 0 they part)
	float side = 0;            // which side of the person was touched: + his left, - his right (-1..1)
	float front = 0;           // + from in front of him, - from behind (-1..1)
};

struct Result {
	int grade = G_NONE;
	float J = 0;               // the impulse along the line (N s), the same for both
	float dv_person = 0;       // the speed he is given (m/s)
	float dv_player = 0;       // the speed the player loses (m/s)
	bool player_staggered = false;
	float J_given = 0;         // what the balancing body is given (a sideways stagger capped, see SIDE_STAGGER_MAX_J)
};

// p_skill: the person's balance (ped_body.h Person::skill: 1 an able adult, 0.6 old or frail, 1.3 an athlete)
inline Result grade(const Touch &t, float p_mass, float p_skill, float p_player_mass = PLAYER_MASS) {
	Result r;
	if (t.closing <= 0.0f) return r;
	const float mu = p_mass * p_player_mass / (p_mass + p_player_mass);
	r.J = mu * (1.0f + RESTITUTION) * t.closing;
	r.dv_person = r.J / p_mass;
	r.dv_player = r.J / p_player_mass;
	r.player_staggered = r.dv_player > PLAYER_STAGGER_DV;
	const float k = (p_mass / PERSON_MASS) * (p_skill > 0.2f ? p_skill : 0.2f);   // a heavier, steadier person takes more
	const float j72 = r.J / k;
	if (j72 < BRUSH_J) r.grade = G_BRUSH;
	else if (j72 < FALL_J) r.grade = G_STAGGER;
	else r.grade = G_FALL;
	// sideways: the body is given at most SIDE_STAGGER_MAX_J across him while it staggers (a stagger stays a stagger);
	// the rest of a hard side blow makes it a fall
	const float across = std::fabs(t.side);
	r.J_given = r.J;
	if (r.grade == G_STAGGER && across > 0.5f) {
		const float cap = (SIDE_STAGGER_MAX_J + (FALL_J - SIDE_STAGGER_MAX_J) * (1.0f - across) * 2.0f) * k;
		if (r.J > cap) r.J_given = cap;
	}
	return r;
}

// THE BRUSH: the upper body answers a graze without a step, as a damped spring (the trunk leans with the push and comes
// back; the shoulder that was hit turns away). One spring per angle, critically damped a little under: it peaks about
// 0.15 s after the touch and is back in under a second. NOT in the study (mine): the frequency and damping.
constexpr float BRUSH_HZ = 1.6f;
constexpr float BRUSH_DAMP = 0.75f;
// how far a brush of BRUSH_J may lean and turn him (rad): the spine's share of the study's limits (RAGDOLL STUDY,
// "Joint limits": lower back 15 turn, mid-back 47 turn; 26 + 65 forward). NOT the limits themselves: mine, kept far
// inside them (a graze is small).
constexpr float BRUSH_LEAN_MAX = 0.16f;    // 9 degrees
constexpr float BRUSH_TWIST_MAX = 0.30f;   // 17 degrees
struct Spring {
	float x = 0, v = 0;
	void kick(float dv) { v += dv; }
	void step(float dt) {
		const float w = 6.2831853f * BRUSH_HZ;
		// semi-implicit Euler is enough at 30-60 Hz for 10 rad/s
		v += (-w * w * x - 2.0f * BRUSH_DAMP * w * v) * dt;
		x += v * dt;
	}
	bool quiet() const { return std::fabs(x) < 0.002f && std::fabs(v) < 0.01f; }
};

// The look: a person brushed turns his head to who did it, and looks away again. Study, Joint limits: "Share a look
// across spine, neck and head with most of the turn in the neck and almost none in the lower back, and cap head turn
// speed well under the 137 to 272 degrees a second measured for deliberate on-the-spot turns."
constexpr float LOOK_SPEED = 1.6f;     // rad/s: 92 degrees a second, well under 137 (mine, under the study's cap)
constexpr float LOOK_MAX = 1.2f;       // rad: 69 degrees, inside the neck's 85 (mine)
constexpr float LOOK_HOLD = 1.3f;      // s he looks (mine)

} // namespace pr
