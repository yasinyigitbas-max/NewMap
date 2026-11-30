// See trav_npc.h. Translated from traversal_lab/traversal/npc/body_fit.gd and npc_character.gd, line for line.
#include "trav_npc.h"
#include "trav_body_clear.h"
#include "trav_seat_hands.h"
#include "trav_body.h"
#include "trav_probe.h"

#include <cmath>

#include "trav_math.h"

#include <godot_cpp/classes/animation.hpp>
#include <godot_cpp/classes/animation_tree.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/packed_scene.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/core/class_db.hpp>

using namespace godot;
using namespace trav;

static inline double D(real_t x) { return (double)x; }
static const char *PLAYER = "res://traversal/character/player_v4_rooted.scn";
static const char *LEG[4] = { "UpLeg", "Leg", "Foot", "ToeBase" };

static Skeleton3D *find_skel(Node *n) {
	Skeleton3D *s = Object::cast_to<Skeleton3D>(n);
	if (s) {
		return s;
	}
	for (int i = 0; i < n->get_child_count(); i++) {
		Skeleton3D *c = find_skel(n->get_child(i));
		if (c) {
			return c;
		}
	}
	return nullptr;
}

void TravBodyFit::_bind_methods() {
	ClassDB::bind_method(D_METHOD("bind", "sk"), &TravBodyFit::bind);
}

bool TravBodyFit::_get(const StringName &p_name, Variant &r_ret) const {
	String n = p_name;
	if (n == "leg") {
		r_ret = leg;
		return true;
	}
	if (n == "seat") {
		r_ret = seat;
		return true;
	}
	if (n == "moved") {
		r_ret = moved;
		return true;
	}
	return false;
}

bool TravBodyFit::_set(const StringName &p_name, const Variant &p_value) {
	String n = p_name;
	if (n == "seat") {
		seat = (double)p_value;
		return true;
	}
	return false;
}

// (29 Nov, reports/NPC BODY COST.md) what is read off the player's skeleton is the same for every body: it is read
// once per run and kept. Before, each new body loaded the player's scene and made a whole copy of it (his mesh, his
// skeleton, his animation player) only to read nine numbers: on the PC 15 % of the first 20 s of the crowd bench,
// a hitch each time the crowd made a new body. The numbers kept are the ones read before, so nothing moves otherwise.
struct PlayerLegs {
	bool ok = false;
	Vector3 theirs[2][4];
	double sole_p[2] = { 0.0, 0.0 };
};
static const PlayerLegs &player_legs() {
	static PlayerLegs pl;
	if (!pl.ok) {
		Ref<PackedScene> ps = ResourceLoader::get_singleton()->load(PLAYER);
		Node *scene = ps->instantiate();
		Skeleton3D *p = find_skel(scene);
		const char *side[2] = { "Left", "Right" };
		for (int f = 0; f < 2; f++) {
			for (int k = 0; k < 4; k++) {
				pl.theirs[f][k] = p->get_bone_rest(p->find_bone(vformat("mixamorig_%s%s", side[f], LEG[k]))).origin;
			}
		}
		pl.sole_p[0] = D(p->get_bone_global_rest(p->find_bone("mixamorig_LeftFoot")).origin.y);
		pl.sole_p[1] = D(p->get_bone_global_rest(p->find_bone("mixamorig_LeftToeBase")).origin.y);
		memdelete(scene);
		pl.ok = true;
	}
	return pl;
}

void TravBodyFit::bind(Skeleton3D *sk) {
	const PlayerLegs &pl = player_legs();
	_hips = sk->find_bone("mixamorig_Hips");
	const char *side[2] = { "Left", "Right" };
	for (int f = 0; f < 2; f++) {
		for (int k = 0; k < 4; k++) {
			String name = vformat("mixamorig_%s%s", side[f], LEG[k]);
			_chain[f][k] = sk->find_bone(name);
			_theirs[f][k] = pl.theirs[f][k];
		}
	}
	double mine_len = D(sk->get_bone_rest(_chain[0][1]).origin.length()) + D(sk->get_bone_rest(_chain[0][2]).origin.length());
	leg = mine_len / (D(_theirs[0][1].length()) + D(_theirs[0][2].length()));
	_sole[0] = D(sk->get_bone_global_rest(_chain[0][2]).origin.y);
	_sole[1] = D(sk->get_bone_global_rest(_chain[0][3]).origin.y);
	_sole_p[0] = pl.sole_p[0];
	_sole_p[1] = pl.sole_p[1];
}

void TravBodyFit::_process_modification_with_delta(double p_delta) {
	TRAV_PM(TRAV_MODS);
	Skeleton3D *sk = get_skeleton();
	if (sk == nullptr || _hips < 0) {
		return;
	}
	Transform3D hips = sk->get_bone_global_pose(_hips);
	double low = INFINITY;
	double low_p = INFINITY;
	for (int f = 0; f < 2; f++) {
		Transform3D g(hips.basis.orthonormalized(), hips.origin);
		for (int k = 0; k < 4; k++) {
			int b = _chain[f][k];
			g = g * Transform3D(Basis(sk->get_bone_pose_rotation(b)), _theirs[f][k]);
			if (k >= 2) {
				low_p = minf(low_p, D(g.origin.y) - _sole_p[k - 2]);
				low = minf(low, D(sk->get_bone_global_pose(b).origin.y) - _sole[k - 2]);
			}
		}
	}
	moved = low - low_p;
	if (seat > 0.0) {
		double joint = 0.0;
		for (int f = 0; f < 2; f++) {
			joint += (D(sk->get_bone_global_pose(_chain[f][0]).origin.y) - D(hips.basis.orthonormalized().xform(_theirs[f][0]).y) - D(hips.origin.y)) * 0.5;
		}
		moved = lerpf(moved, joint, clampf(seat, 0.0, 1.0));
	}
	hips.origin.y = (real_t)(D(hips.origin.y) - moved);
	sk->set_bone_global_pose(_hips, hips);
}

// ------------------------------------------------------------------------------------------------ npc_character.gd

bool TravNpcCharacter::_get(const StringName &p_name, Variant &r_ret) const {
	String n = p_name;
	if (n == "fit") {
		r_ret = fit;
		return true;
	}
	if (n == "leg") {
		r_ret = leg;
		return true;
	}
	if (n == "_seat") {
		r_ret = _seat;
		return true;
	}
	if (n == "pose_every") {
		r_ret = pose_every;
		return true;
	}
	return TravCharacter::_get(p_name, r_ret);
}

bool TravNpcCharacter::_set(const StringName &p_name, const Variant &p_value) {
	if (String(p_name) == "pose_every") {
		pose_every = (int)(int64_t)p_value;
		return true;
	}
	return TravCharacter::_set(p_name, p_value);
}

void TravNpcCharacter::_ready() {
	TravCharacter::_ready();
	fit = memnew(TravBodyFit);
	trav::parallel_safe(fit);
	fit->set_name("BodyFit");
	skel->add_child(fit);
	skel->move_child(fit, 0);
	fit->call("bind", skel);
	leg = (double)fit->get("leg");
	// A body's own arm opening, where its scene carries one (meta "arm_open_deg", written by tools/build_npc.gd
	// --arm_open=): the premade female hero player_f1, whose hips are wider than the body the player's 9 degrees
	// were set on (Yasin, 30 Nov: "it is imperative that player animations play just as good on her as on the
	// male character"). A body without it keeps the player's number, as before.
	if (skel != nullptr && skel->get_parent() != nullptr && skel->get_parent()->has_meta("arm_open_deg")) {
		arm_open_deg = (double)skel->get_parent()->get_meta("arm_open_deg");
	}
	// a body's own clearance (trav_body_clear.h), where its scene asks for one (meta "body_clear"): right after the
	// arm opening, so that hands placed on things after it (ledges, doors, the wheel, holds) keep their places
	if (skel != nullptr && skel->get_parent() != nullptr && (bool)skel->get_parent()->get_meta("body_clear", false)) {
		TravBodyClear *clear = memnew(TravBodyClear);
		trav::parallel_safe(clear);
		clear->set_name("BodyClear");
		skel->add_child(clear);
		Node *arms = skel->get_node_or_null(NodePath("ArmOpen"));
		if (arms != nullptr) {
			skel->move_child(clear, arms->get_index() + 1);
		}
		clear->bind(skel);
	}
	// (30 Nov, PLAYTEST_R11 #3; Yasin: "make sure hands land on the legs ... check for different cast members") a seated
	// person's hands on his own thighs (trav_seat_hands.h): right before the hands' IK, which places them
	if (skel != nullptr && hands != nullptr) {
		_seat_hands = memnew(TravSeatHands);
		trav::parallel_safe(_seat_hands);
		_seat_hands->set_name("SeatHands");
		skel->add_child(_seat_hands);
		skel->move_child(_seat_hands, hands->get_index());
		_seat_hands->bind(skel, hands);
	}
	// His own pace (27 Nov; open since trav84: "the pace is still the player's"): by the square root of his leg's
	// share of the player's. NOT in the study, mine: bodies of different sizes walk alike at the same speed over
	// the square root of leg length (the usual rule of like gaits), and by his whole leg ratio a short body crawled.
	// Found on npc_09 (legs 0.74 of the player's): at the player's pace his walk was the player's at 1.94 m/s, on
	// the edge of the run, and both his feet were off the ground at each change of step.
	if (body != nullptr) {
		body->set("pace", std::sqrt(leg));
	}
}

Vector2 TravNpcCharacter::_gait_for(double v) {
	Vector2 g = TravCharacter::_gait_for(v / leg);
	return Vector2(g.x, (real_t)(D(g.y) * leg));
}

void TravNpcCharacter::_measure(double dt) {
	if (_pose_manual) {
		// (the pose advanced every few ticks: what the tree's root moved is measured against the time it was advanced
		// by, once per advance; in between, the last measure stands)
		if (!_pose_fresh) {
			return;
		}
		_pose_fresh = false;
		dt = _pose_dt;
	}
	TravCharacter::_measure(dt);
	_measured *= leg;
}

// See pose_every (trav_npc.h). Called at the end of his tick, where his AnimationTree would have been processed next
// (it is inside the Character, after it in the tree's order).
void TravNpcCharacter::_pose_tick(double dt) {
	if (tree == nullptr || skel == nullptr) {
		return;
	}
	// (perf-2x PERF_STEP) a body stepped once per drawn frame: his tree is always advanced here, by the steps' time
	// (in its own physics mode the tree would still run every tick); pose_every then counts his steps, not ticks
	const TravBody *stb = Object::cast_to<TravBody>(body);
	const bool by_steps = stb && stb->step_frames;
	if (pose_every <= 1 && !by_steps) {
		if (_pose_manual) {
			// back to every tick: what was not yet shown, and this tick, are advanced now (a node whose processing is
			// switched on during the physics pass is first processed in the next one: SceneTree::_process_group)
			tree->advance(_pose_acc + dt);
			skel->advance(_pose_acc + dt);
			tree->set_callback_mode_process(AnimationMixer::ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS);
			skel->set_modifier_callback_mode_process(Skeleton3D::MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS);
			_pose_manual = false;
			_pose_acc = 0.0;
			_pose_n = 0;
			_pose_fresh = false;
		}
		return;
	}
	if (!_pose_manual) {
		tree->set_callback_mode_process(AnimationMixer::ANIMATION_CALLBACK_MODE_PROCESS_MANUAL);
		skel->set_modifier_callback_mode_process(Skeleton3D::MODIFIER_CALLBACK_MODE_PROCESS_MANUAL);
		_pose_manual = true;
		_pose_acc = 0.0;
		_pose_n = 0;
	}
	_pose_acc += dt;
	if (++_pose_n >= (pose_every < 1 ? 1 : pose_every)) {
		// the tree first (it sets the bones), then the skeleton's modifiers, with the time of the ticks together (a
		// skeleton that is not advanced runs its modifiers with no time at all: FootPlace divides by it)
		tree->advance(_pose_acc);
		skel->advance(_pose_acc);
		_pose_dt = _pose_acc;
		_pose_fresh = true;
		_pose_acc = 0.0;
		_pose_n = 0;
	}
}

void TravNpcCharacter::_physics_process(double dt) {
	// (perf-2x PERF_STEP) his body skipped this tick: so does he; its next step brings him the time
	if (const TravBody *sb = Object::cast_to<TravBody>(body)) {
		if (sb->step_frames) {
			if (sb->step_skip) {
				_step_acc += dt;
				return;
			}
			dt += minf(_step_acc, 0.1);
			_step_acc = 0.0;
		} else {
			_step_acc = 0.0;
		}
	}
	TravCharacter::_physics_process(dt);
	if (body == nullptr) {
		return;
	}
	double want = 0.0;
	bool seated = _act == "sit_idle" || _act == "sit_type" || _act == "type_to_sit";
	bool to_seat = _act == "sit_down" || _act == "sit_up" || _act == "car_in" || _act == "car_out";
	if (_mode == "move" && seated) {
		want = 1.0;
	} else if (_mode == "move" && to_seat && ACTS.has(_act)) {
		Ref<Animation> a = _lib->get_animation((String)ACTS[_act]);
		int t = a->find_track(NodePath("Skeleton3D:mixamorig_Hips"), Animation::TYPE_POSITION_3D);
		if (t >= 0) {
			double alen = (double)a->get("length");
			double h0 = D(a->position_track_interpolate(t, 0.0).y);
			double h1 = D(a->position_track_interpolate(t, alen).y);
			double h = D(a->position_track_interpolate(t, clampf(_act_t, 0.0, alen)).y);
			if (absf(h1 - h0) > 0.05) {
				want = clampf((maxf(h0, h1) - h) / absf(h1 - h0), 0.0, 1.0);
			}
		}
	}
	_seat = move_toward(_seat, want, dt / SEAT_EASE);
	fit->set("seat", _seat);
	// the hands on the thighs while he sits on a bench or a chair with nothing in them: as far as he is seated (sitting
	// down and getting up fade it in and out). Not at a desk (typing), not with a phone or a thing in his hands.
	if (_seat_hands != nullptr) {
		const bool bench = _mode == "move" && (_act == "sit_idle" || _act == "sit_down" || _act == "sit_up");
		const bool busy = _phone_w > 0.0 || item_w[0] > 0.0 || item_w[1] > 0.0;
		_seat_hands->w = bench && !busy ? _seat : 0.0;
	}
	_pose_tick(dt);
}
