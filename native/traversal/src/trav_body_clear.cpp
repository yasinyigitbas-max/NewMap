// See trav_body_clear.h.
#include "trav_body_clear.h"

#include <cmath>
#include <vector>

#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/skin.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/classes/time.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/packed_int32_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>

using namespace godot;

// NOT in the study, mine (all three): how many points stand for the trunk and thighs and for each forearm and hand
// (enough to find a hand in a thigh to about 2 cm on a 16,000-triangle body), and how far from the nearest trunk
// point an arm point is still taken to be near enough to be inside.
static const int BODY_POINTS = 2500;
static const int ARM_POINTS = 400;
static const double REACH = 0.07;
static const int PASSES = 4;
static const double HANDS_TOGETHER = 0.35;     // NOT in the study, mine: hands this near are holding one thing: cleared together (m)

void TravBodyClear::_bind_methods() {
	ClassDB::bind_method(D_METHOD("bind", "sk"), &TravBodyClear::bind);
}

bool TravBodyClear::_get(const StringName &p_name, Variant &r_ret) const {
	if (p_name == StringName("pushed")) {
		r_ret = pushed;
		return true;
	}
	if (p_name == StringName("cost_us")) {
		r_ret = cost_us;
		return true;
	}
	if (p_name == StringName("left_in")) {
		r_ret = left_in;
		return true;
	}
	if (p_name == StringName("margin")) {
		r_ret = margin;
		return true;
	}
	if (p_name == StringName("most_deg")) {
		r_ret = most_deg;
		return true;
	}
	return false;
}

bool TravBodyClear::_set(const StringName &p_name, const Variant &p_value) {
	if (p_name == StringName("margin")) {
		margin = p_value;
		return true;
	}
	if (p_name == StringName("most_deg")) {
		most_deg = p_value;
		return true;
	}
	return false;
}

static bool ends(const String &s, const char *t) {
	return s.ends_with(String(t));
}

void TravBodyClear::bind(Skeleton3D *sk) {
	_body.clear();
	_arm[0].clear();
	_arm[1].clear();
	MeshInstance3D *mi = nullptr;
	for (int i = 0; i < sk->get_child_count(); i++) {
		mi = Object::cast_to<MeshInstance3D>(sk->get_child(i));
		if (mi) {
			break;
		}
	}
	if (mi == nullptr || mi->get_mesh().is_null() || mi->get_skin().is_null()) {
		return;
	}
	const char *sides[2] = { "Left", "Right" };
	for (int f = 0; f < 2; f++) {
		_up[f] = sk->find_bone(String("mixamorig_") + sides[f] + "Arm");
		_hand[f] = sk->find_bone(String("mixamorig_") + sides[f] + "Hand");
	}
	Ref<Skin> skin = mi->get_skin();
	Array arr = mi->get_mesh()->surface_get_arrays(0);
	PackedVector3Array v = arr[Mesh::ARRAY_VERTEX];
	PackedVector3Array nr = arr[Mesh::ARRAY_NORMAL];
	PackedInt32Array bo = arr[Mesh::ARRAY_BONES];
	PackedFloat32Array we = arr[Mesh::ARRAY_WEIGHTS];
	if (v.size() == 0 || nr.size() != v.size()) {
		return;
	}
	int per = bo.size() / v.size();
	Vector<Pt> body, arm[2];
	for (int i = 0; i < v.size(); i++) {
		int best = 0;
		for (int k = 1; k < per; k++) {
			if (we[i * per + k] > we[i * per + best]) {
				best = k;
			}
		}
		int bind = bo[i * per + best];
		int bone = skin->get_bind_bone(bind);
		if (bone < 0) {
			bone = sk->find_bone(skin->get_bind_name(bind));
		}
		if (bone < 0) {
			continue;
		}
		String n = sk->get_bone_name(bone);
		Transform3D inv = sk->get_bone_global_rest(bone).affine_inverse();
		Pt p{ bone, inv.xform(v[i]), inv.basis.xform(nr[i]).normalized() };
		if (ends(n, "_Hips") || ends(n, "_Spine") || ends(n, "_Spine1") || ends(n, "_Spine2") || ends(n, "_LeftUpLeg") || ends(n, "_RightUpLeg")) {
			body.push_back(p);
		} else {
			for (int f = 0; f < 2; f++) {
				if (n.begins_with(String("mixamorig_") + sides[f] + "ForeArm") || n.begins_with(String("mixamorig_") + sides[f] + "Hand")) {
					arm[f].push_back(p);
				}
			}
		}
	}
	// evenly thinned, every n-th
	int step = MAX(1, body.size() / BODY_POINTS);
	for (int i = 0; i < body.size(); i += step) {
		_body.push_back(body[i]);
	}
	for (int f = 0; f < 2; f++) {
		int s2 = MAX(1, arm[f].size() / ARM_POINTS);
		for (int i = 0; i < arm[f].size(); i += s2) {
			_arm[f].push_back(arm[f][i]);
		}
	}
	// which bones each part reads
	std::vector<bool> in_body(sk->get_bone_count(), false), in_arm(sk->get_bone_count(), false);
	for (const Pt &p : _body) {
		in_body[p.bone] = true;
	}
	for (int f = 0; f < 2; f++) {
		for (const Pt &p : _arm[f]) {
			in_arm[p.bone] = true;
		}
		in_arm[_up[f]] = true;
		in_arm[_hand[f]] = true;
	}
	_bones_body.clear();
	_bones_arm.clear();
	for (int i = 0; i < sk->get_bone_count(); i++) {
		if (in_body[i]) {
			_bones_body.push_back(i);
		}
		if (in_arm[i]) {
			_bones_arm.push_back(i);
		}
	}
}

// the deepest point of one arm inside the trunk or thighs, in this pose: its depth (m, > 0 inside), where it is and
// which way out. The trunk's points are kept in a flat grid of cells REACH wide (built once a tick), so each arm
// point near the body looks at 27 cells; one outside the grid's box is not near the body at all.
double TravBodyClear::_depth(int side, const Vector<Transform3D> &g, const Vector<Vector3> &bw, Vector3 &p_out, Vector3 &n_out) const {
	double worst = 0.0;
	double second = 0.0;        // (the worst point but one: a single stray point at a seam does not move the arm)
	for (int i = 0; i < _arm[side].size(); i++) {
		const Pt &a = _arm[side][i];
		Vector3 p = g[a.bone].xform(a.at);
		int cx = (int)std::floor((p.x - _lo.x) / REACH), cy = (int)std::floor((p.y - _lo.y) / REACH), cz = (int)std::floor((p.z - _lo.z) / REACH);
		if (cx < -1 || cy < -1 || cz < -1 || cx > _nx || cy > _ny || cz > _nz) {
			continue;
		}
		double near = REACH * REACH;
		int at = -1;
		for (int dz = -1; dz <= 1; dz++) {
			int z = cz + dz;
			if (z < 0 || z >= _nz) {
				continue;
			}
			for (int dy = -1; dy <= 1; dy++) {
				int y = cy + dy;
				if (y < 0 || y >= _ny) {
					continue;
				}
				for (int dx = -1; dx <= 1; dx++) {
					int x = cx + dx;
					if (x < 0 || x >= _nx) {
						continue;
					}
					int c = (z * _ny + y) * _nx + x;
					for (int k = _start[c]; k < _start[c + 1]; k++) {
						int j = _order[k];
						double d = (double)(bw[j] - p).length_squared();
						if (d < near) {
							near = d;
							at = j;
						}
					}
				}
			}
		}
		if (at < 0) {
			continue;
		}
		const Pt &b = _body[at];
		Vector3 q = bw[at];
		Vector3 n = g[b.bone].basis.xform(b.nrm).normalized();
		double depth = -(double)(p - q).dot(n);
		if (depth > worst) {
			second = worst;
			worst = depth;
			p_out = p;
			n_out = n;
		} else if (depth > second) {
			second = depth;
		}
	}
	return second;
}

void TravBodyClear::_process_modification_with_delta(double p_delta) {
	Skeleton3D *sk = get_skeleton();
	if (sk == nullptr || _body.is_empty() || _up[0] < 0 || _up[1] < 0) {
		return;
	}
	uint64_t t0 = Time::get_singleton()->get_ticks_usec();
	struct Took {
		double &into;
		uint64_t t0;
		~Took() { into = into * 0.95 + (double)(Time::get_singleton()->get_ticks_usec() - t0) * 0.05; }
	} took{ cost_us, t0 };
	int nb = sk->get_bone_count();
	Vector<Transform3D> g;
	g.resize(nb);
	double turned[2] = { 0.0, 0.0 };
	pushed = 0.0;
	left_in = 0.0;
	// the trunk and thighs do not move while the arms are cleared: placed, and put in the grid, once a tick
	for (int i : _bones_body) {
		g.write[i] = sk->get_bone_global_pose(i);
	}
	Vector<Vector3> bw;
	bw.resize(_body.size());
	Vector3 lo(1e9, 1e9, 1e9), hi(-1e9, -1e9, -1e9);
	for (int j = 0; j < _body.size(); j++) {
		Vector3 w = g[_body[j].bone].xform(_body[j].at);
		bw.write[j] = w;
		lo = lo.min(w);
		hi = hi.max(w);
	}
	_lo = lo;
	_nx = (int)((hi.x - lo.x) / REACH) + 1;
	_ny = (int)((hi.y - lo.y) / REACH) + 1;
	_nz = (int)((hi.z - lo.z) / REACH) + 1;
	int cells = _nx * _ny * _nz;
	_start.assign(cells + 1, 0);
	_cell.resize(_body.size());
	for (int j = 0; j < _body.size(); j++) {
		int c = ((int)((bw[j].z - lo.z) / REACH) * _ny + (int)((bw[j].y - lo.y) / REACH)) * _nx + (int)((bw[j].x - lo.x) / REACH);
		_cell[j] = c;
		_start[c + 1]++;
	}
	for (int c = 0; c < cells; c++) {
		_start[c + 1] += _start[c];
	}
	_order.resize(_body.size());
	_fill.assign(_start.begin(), _start.end() - 1);
	for (int j = 0; j < _body.size(); j++) {
		_order[_fill[_cell[j]]++] = j;
	}
	for (int pass = 0; pass < PASSES; pass++) {
		for (int i : _bones_arm) {
			g.write[i] = sk->get_bone_global_pose(i);
		}
		Vector3 p[2], n[2];
		double d[2];
		for (int f = 0; f < 2; f++) {
			d[f] = _depth(f, g, bw, p[f], n[f]);
		}
		if (pass == 0) {
			pushed = MAX(d[0], d[1]);
		}
		left_in = MAX(d[0], d[1]);
		if (d[0] <= 0.0 && d[1] <= 0.0) {
			break;
		}
		// each arm turned at its upper arm so that its deepest point comes out along the skin's normal; with the hands
		// together (holding one thing) the arm that is in furthest leads, and the other hand is moved as far as the
		// leading hand was, so that what they hold stays in both
		bool together = g[_hand[0]].origin.distance_to(g[_hand[1]].origin) < HANDS_TOGETHER;
		int lead = d[0] >= d[1] ? 0 : 1;
		Vector3 lead_moved;
		for (int k = 0; k < 2; k++) {
			int f = together ? (k == 0 ? lead : 1 - lead) : k;
			Vector3 at, move;
			if (together && k == 1) {
				at = g[_hand[f]].origin;
				move = lead_moved;
			} else if (d[f] > 0.0) {
				at = p[f];
				move = n[f] * (real_t)(d[f] + margin);
			} else {
				continue;
			}
			if (move.length_squared() < 1e-8) {
				continue;
			}
			Transform3D up = g[_up[f]];
			Vector3 r = at - up.origin;
			Vector3 axis = r.cross(move);
			if (axis.length() < 1e-6 || r.length() < 0.05) {
				continue;
			}
			double sin_a = MAX(0.3, (double)axis.length() / ((double)r.length() * (double)move.length()));
			double ang = (double)move.length() / ((double)r.length() * sin_a);
			double room = Math::deg_to_rad(most_deg) - turned[f];
			ang = MIN(ang, MAX(0.0, room));
			if (ang <= 0.0) {
				continue;
			}
			turned[f] += ang;
			Basis turn(axis.normalized(), (real_t)ang);
			if (together && k == 0) {
				Vector3 h = g[_hand[f]].origin - up.origin;
				lead_moved = turn.xform(h) - h;
			}
			up.basis = turn * up.basis;
			sk->set_bone_global_pose(_up[f], up);
		}
	}
}
