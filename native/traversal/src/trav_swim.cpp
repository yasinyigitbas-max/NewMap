// See trav_swim.h.
#include "trav_swim.h"
#include "trav_body.h"

#include <cmath>

#include <godot_cpp/classes/animation.hpp>
#include <godot_cpp/classes/animation_library.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/kinematic_collision3d.hpp>
#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_point_query_parameters3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/core/class_db.hpp>

using namespace godot;

// The note, A1: "Beginner ... 1,000m in 30 minutes (3:00/100m pace)" = 0.56 m/s, "Average ... 1,500m in 30 minutes
// (2:00/100m pace)" = 0.83 m/s. The take is a head-up breaststroke, "the slowest of the four official styles" (A2):
// so the beginner pace is its plain pace and the average pace its fast one (that choice is mine).
static const double SWIM = 0.56;
static const double SWIM_FAST = 0.83;
// The note, A3: treading water, "The height of the vertex of the head that could be sustained by the players ranged
// from 0.22 m to 0.42 m": the middle of it. Swimming, "some part of the swimmer's head must break the surface" each
// cycle and recreational swimmers often keep the head out: NOT in the study, mine: the top of the head 0.15 m out.
static const double TREAD_HEAD = 0.32;
static const double SWIM_HEAD = 0.15;
// The note, A5: at chest (xiphoid) depth walking is "0.62" against "0.88" m/s on land: 0.70 of it.
static const double WADE_SHARE = 0.62 / 0.88;
// NOT in the study, mine: how fast he gathers speed in the water (m/s each second), how fast he turns (deg/s), how
// fast the float height follows (m/s), the speed under which he treads, and the depth of water he stands up in
// (the water under his chest by this much: he can stand).
static const double ACCEL = 0.8;
static const double TURN_DEG = 120.0;
static const double FLOAT_RATE = 2.0;
static const double TREAD_UNDER = 0.12;
static const double STAND_MARGIN = 0.10;

static const char *LIBRARY = "res://traversal/character/library.res";

void TravSwim::_bind_methods() {
	ClassDB::bind_method(D_METHOD("_swim", "t"), &TravSwim::_swim);
}

bool TravSwim::_get(const StringName &p_name, Variant &r_ret) const {
	if (p_name == StringName("swimming")) {
		r_ret = swimming;
		return true;
	}
	if (p_name == StringName("water_top")) {
		r_ret = water_top;
		return true;
	}
	if (p_name == StringName("wade")) {
		r_ret = wade;
		return true;
	}
	if (p_name == StringName("body")) {
		r_ret = body;
		return true;
	}
	return false;
}

bool TravSwim::_set(const StringName &p_name, const Variant &p_value) {
	if (p_name == StringName("body")) {
		body = Object::cast_to<Node>((Object *)p_value);
		return true;
	}
	return false;
}

static double take_travel(const Ref<Animation> &a) {
	if (a.is_null()) {
		return 0.0;
	}
	for (int t = 0; t < a->get_track_count(); t++) {
		if (a->track_get_type(t) == Animation::TYPE_POSITION_3D && String(a->track_get_path(t)).ends_with("mixamorig_Hips")) {
			Vector3 p0 = a->position_track_interpolate(t, 0.0);
			Vector3 p1 = a->position_track_interpolate(t, a->get_length());
			return (double)Vector2(p1.x - p0.x, p1.z - p0.z).length();
		}
	}
	return 0.0;
}

void TravSwim::_ready() {
	set_physics_process(true);
	if (body == nullptr) {
		return;
	}
	_chr = body->get_node_or_null(NodePath("Character"));
	if (_chr != nullptr) {
		_skel = Object::cast_to<Skeleton3D>((Object *)_chr->get("skel"));
	}
	if (_skel != nullptr) {
		_chest = _skel->find_bone("mixamorig_Spine2");
		_head_top = _skel->find_bone("mixamorig_HeadTop_End");
	}
	Ref<AnimationLibrary> lib = ResourceLoader::get_singleton()->load(LIBRARY);
	if (lib.is_valid()) {
		if (lib->has_animation("SW_Tread")) {
			_tread_len = (double)lib->get_animation("SW_Tread")->get("length");
		}
		if (lib->has_animation("SW_Breast")) {
			Ref<Animation> a = lib->get_animation("SW_Breast");
			_breast_len = (double)a->get("length");
			double tr = take_travel(a);
			if (tr > 0.1) {
				_breast_native = tr / _breast_len;
			}
		}
	}
}

// in water at this point: the surface over it
bool TravSwim::_water_at(const Vector3 &p, double &top) const {
	Node3D *b3 = Object::cast_to<Node3D>(body);
	if (b3 == nullptr || !b3->is_inside_tree()) {
		return false;
	}
	Ref<World3D> w = b3->get_world_3d();
	PhysicsDirectSpaceState3D *space = w.is_valid() ? w->get_direct_space_state() : nullptr;
	if (space == nullptr) {
		return false;
	}
	Ref<PhysicsPointQueryParameters3D> q;
	q.instantiate();
	q->set_position(p);
	q->set_collide_with_areas(true);
	q->set_collide_with_bodies(false);
	TypedArray<Dictionary> hits = space->intersect_point(q, 8);
	for (int i = 0; i < hits.size(); i++) {
		Dictionary h = hits[i];
		Object *c = h["collider"];
		if (c != nullptr && (bool)c->get_meta("water", false)) {
			top = (double)c->get_meta("water_top", 0.0);
			return true;
		}
	}
	return false;
}

// the floor (bottom) under a point, from a height down; -1e9 when there is none within 6 m
double TravSwim::_floor_under(const Vector3 &p, double from_y) const {
	CharacterBody3D *cb = Object::cast_to<CharacterBody3D>(body);
	if (cb == nullptr) {
		return -1e9;
	}
	Ref<World3D> w = cb->get_world_3d();
	PhysicsDirectSpaceState3D *space = w.is_valid() ? w->get_direct_space_state() : nullptr;
	if (space == nullptr) {
		return -1e9;
	}
	Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(Vector3(p.x, (real_t)from_y, p.z), Vector3(p.x, (real_t)(from_y - 6.0), p.z));
	TypedArray<RID> ex;
	ex.push_back(cb->get_rid());
	q->set_exclude(ex);
	Dictionary h = space->intersect_ray(q);
	return h.is_empty() ? -1e9 : (double)((Vector3)h["position"]).y;
}

void TravSwim::_physics_process(double dt) {
	CharacterBody3D *cb = Object::cast_to<CharacterBody3D>(body);
	if (cb == nullptr || _skel == nullptr || _chest < 0) {
		return;
	}
	TravBody *tb = Object::cast_to<TravBody>(body);
	bool in_move = tb ? tb->in_move() : (bool)body->call("in_move");
	if (swimming) {
		if (!in_move) {
			swimming = false;   // (the move ended: he stood up, or something else took over)
		}
		return;
	}
	Vector3 at = cb->get_global_position();
	double top = 0.0;
	bool wet = _water_at(at + Vector3(0, 0.05f, 0), top) && top > (double)at.y;
	double chest = (double)(_skel->get_global_transform().xform(_skel->get_bone_global_pose(_chest).origin).y - at.y);
	double chest_rest = (double)_skel->get_bone_global_rest(_chest).origin.y;
	if (wet) {
		water_top = top;
		wade = CLAMP((top - (double)at.y) / MAX(0.3, chest_rest), 0.0, 1.0);
		if (!_pace_kept) {
			_pace_dry = (double)body->get("pace");
			_pace_kept = true;
		}
		body->set("pace", _pace_dry * (1.0 - (1.0 - WADE_SHARE) * wade));
		// the water over his chest: he swims
		if (!in_move && top > (double)at.y + MAX(chest, chest_rest * 0.6)) {
			swimming = true;
			Vector3 hv = tb ? tb->hvel : (Vector3)body->get("hvel");
			_vel = Vector3(hv.x, 0, hv.z).limit_length((real_t)SWIM);
			_yaw = (double)cb->get_global_rotation().y;
			_y = (double)at.y;
			_last_t = 0.0;
			body->call("begin_move", Callable(this, "_swim"), "swim_tread");
		}
	} else {
		wade = 0.0;
		if (_pace_kept) {
			body->set("pace", _pace_dry);
			_pace_kept = false;
		}
	}
}

Dictionary TravSwim::_swim(double t) {
	CharacterBody3D *cb = Object::cast_to<CharacterBody3D>(body);
	double dt = MAX(0.0, t - _last_t);
	_last_t = t;
	Dictionary r;
	Vector3 at = cb->get_global_position();
	// the stick, as the body reads it (its sample of this tick)
	TravBody *tb = Object::cast_to<TravBody>(body);
	Dictionary s = tb ? tb->last_sample : (Dictionary)body->get("last_sample");
	double mx = (double)s.get("mx", 0.0), mz = (double)s.get("mz", 0.0), yaw_in = (double)s.get("yaw", 0.0);
	Vector3 stick = Vector3((real_t)mx, 0, (real_t)mz).rotated(Vector3(0, 1, 0), (real_t)yaw_in).limit_length(1.0);
	Vector3 want = stick * (real_t)((bool)s.get("run", false) ? SWIM_FAST : SWIM);
	_vel = _vel.move_toward(want, (real_t)(ACCEL * dt));
	Vector3 step = _vel * (real_t)dt;
	// walls and banks stop him: the step is tried first, and slid along what it meets
	if (step.length_squared() > 1e-10) {
		Ref<KinematicCollision3D> hit = cb->move_and_collide(step, true);
		if (hit.is_valid()) {
			step = step.slide(hit->get_normal());
			_vel = _vel.slide(hit->get_normal());
		}
	}
	Vector3 to = at + step;
	double speed = (double)_vel.length();
	if (speed > 0.05) {
		double want_yaw = std::atan2((double)_vel.x, (double)_vel.z);
		double d = std::remainder(want_yaw - _yaw, Math_TAU);
		double most = Math::deg_to_rad(TURN_DEG) * dt;
		_yaw += CLAMP(d, -most, most);
	}
	// afloat: the top of his head over the surface (treading higher, swimming lower), from this pose
	double head_over = _head_top >= 0 ? (double)(_skel->get_global_transform().xform(_skel->get_bone_global_pose(_head_top).origin).y - at.y) : 1.6;
	double k = CLAMP(speed / SWIM, 0.0, 1.0);
	double want_y = water_top + (TREAD_HEAD + (SWIM_HEAD - TREAD_HEAD) * k) - head_over;
	_y = _y + CLAMP(want_y - _y, -FLOAT_RATE * dt, FLOAT_RATE * dt);
	// where the bottom comes up under him so that he can stand with his chest out of the water, he stands up
	double top = water_top;
	bool still_water = _water_at(Vector3(to.x, (real_t)(water_top - 0.05), to.z), top);
	double floor_y = _floor_under(to, water_top + 0.5);
	double chest_rest = _chest >= 0 ? (double)_skel->get_bone_global_rest(_chest).origin.y : 1.3;
	bool stand = !still_water || (floor_y > -1e8 && water_top - floor_y < chest_rest - STAND_MARGIN);
	// the takes: treading when slow, the breaststroke when moving, its beat following his speed over the take's own
	if (speed < TREAD_UNDER) {
		_tread_t = std::fmod(_tread_t + dt, _tread_len);
		r["clip"] = "swim_tread";
		r["clip_t"] = _tread_t;
	} else {
		_breast_t = std::fmod(_breast_t + dt * speed / MAX(0.1, _breast_native), _breast_len);
		r["clip"] = "swim_breast";
		r["clip_t"] = _breast_t;
	}
	r["pos"] = Vector3(to.x, (real_t)(stand && floor_y > -1e8 ? floor_y : _y), to.z);
	r["yaw"] = _yaw;
	r["air"] = false;
	r["free"] = true;
	r["done"] = stand;
	r["exit"] = Vector3(_vel.x, 0, _vel.z);
	if (stand) {
		swimming = false;
	}
	return r;
}
