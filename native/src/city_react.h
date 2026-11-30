// THE ACTIVE RAGDOLL ON THE NEW BODIES (30 Nov 2026, reports/RAGDOLL STUDY.md). Behind the crowd's switch active_rag
// (rig: --activerag), off by default; off, nothing here is made or run.
//
// Why: until now a person who was pushed was shown through his OLD figure (CityPed, the Rocketbox bones): its balancing
// body (ped_body.h) moved the old skeleton, and the pose copy (trav_mirror.h) put that pose on the new body bone by bone.
// The two skeletons have other proportions and other bone axes, so the legs of the new body did not reach the feet the
// balancing body stood on: knees folded and bent sideways, feet slid and sank (Yasin, 30 Nov: "their legs morph in a
// way that violates the body movement study badly").
// Now the same balancing body (pb::Person, unchanged) is built from the NEW body's own skeleton (its own hip, knee,
// ankle, shoulder heights) and its pose is written onto the new bones directly:
//  - the trunk, the head and the arms take the body's parts' turns, then are held to the study's joint limits;
//  - the legs are solved, not copied: from the hip (where the pelvis puts it) to the ankle (where the balancing body
//    has the foot), with the knee a pure hinge of the bone lengths of this skeleton, bent 0 to 140 degrees, in the plane
//    the balancing body's knee gives. A planted foot stays exactly where it stands.
//  - the ankle and the toes: the foot's turn, held to the ankle's limits.
// Around it: ReactMod, the last modifier of the new body's skeleton: the brush (the upper body leans and turns, the
// head looks) and the hand-back (the pose the ragdoll left blended into the animation over a moment).
#pragma once
#ifdef TRAV_IN_GAME
#include "ped_body.h"
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/quaternion.hpp>
#include <godot_cpp/variant/transform3d.hpp>
#include <vector>

namespace godot {

// The study's joint limits (reports/Hybrid character traversal study.md, "Joint limits for the IK layer"), degrees.
// The frame they are read in: the person's own, x to his left, y up, z forward, from the parent part's standing pose.
namespace rl {
constexpr float KNEE_MAX = 140.0f;        // "Knee | hinge, 0 to about 140 degrees of bend; no visible back-bend"
constexpr float ELBOW_MAX = 145.0f;       // "Elbow | hinge, 0 to about 145 to 150; no back-bend"
constexpr float HIP_FLEX = 130.0f, HIP_EXT = 17.0f, HIP_SPREAD = 50.0f, HIP_CROSS = 30.0f;   // "Hip | flexion about 130, extension about 17; spread 50, cross 30"
constexpr float HIP_TWIST_OUT = 30.0f, HIP_TWIST_IN = 40.0f;                                // "twist 30 out and 40 in (hip extended)"
// the trunk part spans the lower and the mid back: their sums ("Mid-back | 26 forward, 22 back, 30 side, 47 turn each
// way"; "Lower back | 65 forward, 31 back, 30 side, 15 turn each way")
constexpr float SPINE_FWD = 91.0f, SPINE_BACK = 53.0f, SPINE_SIDE = 60.0f, SPINE_TURN = 62.0f;
constexpr float NECK_FWD = 64.0f, NECK_BACK = 63.0f, NECK_SIDE = 49.0f, NECK_TURN = 85.0f;   // "Neck | 64 forward, 63 back, 49 side, 85 turn each way"
// "Ankle | 13 up, 55 to 62 down; tilt 30 in, 20 out". The study disagrees with itself on "up" (its own measurements:
// 26.8 running, 31 down stairs; traversal_lab/study/README.md): the larger of its own numbers is held here, said so.
constexpr float ANKLE_UP = 31.0f, ANKLE_DOWN = 62.0f, ANKLE_IN = 30.0f, ANKLE_OUT = 20.0f;
constexpr float ARM_RAISE = 170.0f;       // "Shoulder | arm raise about 170"
}

class ReactMod;

struct ReactBody {
	pb::Person P;
	Node3D *body = nullptr;      // the new body (TravBody): stood still while this has him
	Skeleton3D *sk = nullptr;
	bool ok = false;
	float leg1[2] = { 0.4f, 0.4f }, leg2[2] = { 0.4f, 0.4f };   // thigh and shin of this skeleton, m (world)
	float scale = 1.0f;          // the skeleton's world scale
	// the bones written, and what turns each: part a, part b and the share of b (spine and neck in between)
	struct Wr { int bone; int a, b; float f; };
	std::vector<Wr> writes;
	std::vector<Basis> rest_c;   // per bone: its standing turn in the person's frame
	std::vector<Vector3> restp_c;   // per bone: where it stands in the person's frame, m
	int hips = -1, b_upleg[2] = { -1, -1 }, b_leg[2] = { -1, -1 }, b_foot[2] = { -1, -1 }, b_toe[2] = { -1, -1 }, b_arm[2] = { -1, -1 }, b_fore[2] = { -1, -1 }, b_hand[2] = { -1, -1 };
	Vector3 c_rest[pb::NB];      // each part's centre standing (the balancing body's own c_rest)
	int drive_bone[pb::NB];
	// told (tests): the largest jump of a bone at the take-over, and of a planted foot in a tick
	float jump_at_start = 0.0f;
	float planted_slide = 0.0f, slide_now = 0.0f; int slide_foot = -1;
	Vector3 ik_end[2], ik_want[2]; float dbg_ik = 0.0f, dbg_draw = 0.0f;   // (told: how far the solve and the drawing miss a planted foot)
	int hip_kept_ground = 0;     // (told) ticks a hip was not held because that put the foot into the ground
	Vector3 foot_was[2]; bool foot_was_on[2] = { false, false };
	float t = 0.0f;              // seconds since it took over
	// the take-over: the clip's own turns of the upper bones between the parts, kept at first and let go over OFF_LEN s
	// (NOT in the study: mine)
	static constexpr float OFF_LEN = 0.5f;
	std::vector<Quaternion> off; std::vector<Basis> took_g; float off_w = 0.0f; bool want_off = false;
	bool is_leg(int b) const;
	// standing, the drawn pelvis's turn that keeps the hips inside their limits: a step a tick and the most (deg), and
	// how long the take-over's own hips (the clip's pose) take to close to the study's limits (s). NOT in the study: mine
	static constexpr float PEL_STEP = 3.0f, PEL_MOST = 25.0f, HIP_EASE = 0.4f;
	float pel_r = 0.0f, pel_y = 0.0f, pel_p = 0.0f, last_dt = 0.0f, hip_ease0 = 0.0f;
	void age(float p_dt);          // the time since the take-over: the offsets let go
	int falls = 0;

	// build the balancing body from this body's skeleton (as it stands now: its rest, its place); false if a bone is missing
	bool map(Node3D *p_body, Skeleton3D *p_sk, float p_skill);
	// THE LOCAL FRAME (30 Nov): the balancing body works in a frame of its own whose origin is where it took over. Its
	// small position steps (8 a frame) in 32-bit floats lost their precision 670 m out in the city (0.06 mm a step): a
	// replay of the same take-over stood near the origin and fell there from standing still (scratch test, 30 Nov).
	Vector3 O;
	Vector3 foot_w(int s) const { return Vector3(P.foot[s].p.x, P.foot[s].p.y, P.foot[s].p.z) + O; }
	float ground_w() const { return P.gd + (float)O.y; }
	void set_ground_w(float y) { P.gd = y - (float)O.y; }
	// it takes over from the pose the new body shows now, with its speed, on the ground at p_ground (world)
	void take_over(const Vector3 &p_vel, float p_ground);
	// the bones follow the balancing body
	void write();
	// what the balancing body's parts are now (world): its turn from standing, its centre
	Quaternion part_q(int i) const;
	Vector3 part_x(int i) const;
	Vector3 pelvis() const;
	float heading() const { return P.heading; }
};

// The last modifier of a new body's skeleton (made by the crowd when active_rag is on): it changes nothing unless told.
class ReactMod : public SkeletonModifier3D {
	GDCLASS(ReactMod, SkeletonModifier3D)
protected:
	static void _bind_methods() {}
public:
	// the brush, in the person's own frame (rad): lean forward (+) / back, lean to his left (+) / right, turn to his left (+)
	float lean_f = 0, lean_s = 0, twist = 0;
	// the look: how far his head is turned to his left (+) and down (+) (rad), how much of it is on
	float look_yaw = 0, look_pitch = 0;
	// the hand-back: the pose the ragdoll left (each bone's turn and the hips' place, local), blended out over blend_len
	std::vector<Quaternion> from_rot; Vector3 from_hips; int from_hips_bone = -1;
	float blend_w = 0.0f;
	Node3D *person = nullptr;    // whose frame the brush is in (the new body: he faces his -Z)
	int b_spine[3] = { -1, -1, -1 }, b_neck = -1, b_head = -1;
	void bind_bones(Skeleton3D *sk);
	// snap the skeleton's pose now as the pose to blend from
	void snap(Skeleton3D *sk);
	bool busy() const { return blend_w > 0.0f || lean_f != 0.0f || lean_s != 0.0f || twist != 0.0f || look_yaw != 0.0f || look_pitch != 0.0f; }
	void _process_modification_with_delta(double p_delta) override;
};

// A move for a TravBody (begin_move): a take played where it was put, turned by the take's own turn and carried by its
// own travel (the way TravCar plays its takes), with a slide at the start that dies away (the player's stagger). For
// the get-up from the ground and the player's stagger. NOT a script: its _path is C++.
class ReactMove : public Object {
	GDCLASS(ReactMove, Object)
protected:
	static void _bind_methods();
public:
	Vector3 at, slide;           // where, and a speed at the start (m/s) that dies away over slide_t
	double yaw = 0.0, len = 1.0, slide_t = 0.15;
	String act;                  // the take's key in the character's ACTS
	PackedVector3Array hips; PackedFloat32Array turn; double fps = 30.0;
	bool done = false;
	Vector3 exit;
	// p_clip: the take's file name (res://traversal/character/clips/<p_clip>.res); false if it is not there
	bool setup(const String &p_act, const String &p_clip);
	Dictionary _path(double p_t);
};

} // namespace godot
#endif
