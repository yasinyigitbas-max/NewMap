// A seated person's hands on his own thighs: see trav_seat_hands.h.
#include "trav_seat_hands.h"

#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/skin.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/packed_int32_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>

namespace godot {

void TravSeatHands::_bind_methods() {
}

// The skin round each thigh on this body's own mesh, in its rest pose: the skin points that belong to the thigh
// (their strongest weight is the UpLeg) and lie at ALONG of the way from hip joint to knee (within 3 cm of it, mine).
void TravSeatHands::bind(Skeleton3D *sk, Node *hands) {
	_hands = hands;
	_ok[0] = _ok[1] = false;
	if (sk == nullptr) {
		return;
	}
	MeshInstance3D *mi = nullptr;
	for (int i = 0; i < sk->get_child_count() && mi == nullptr; i++) {
		mi = Object::cast_to<MeshInstance3D>(sk->get_child(i));
	}
	if (mi == nullptr || mi->get_mesh().is_null() || mi->get_skin().is_null()) {
		return;
	}
	Ref<Skin> skin = mi->get_skin();
	Array arr = mi->get_mesh()->surface_get_arrays(0);
	PackedVector3Array v = arr[Mesh::ARRAY_VERTEX];
	PackedVector3Array nr = arr[Mesh::ARRAY_NORMAL];
	PackedInt32Array bo = arr[Mesh::ARRAY_BONES];
	PackedFloat32Array we = arr[Mesh::ARRAY_WEIGHTS];
	if (v.size() == 0 || nr.size() != v.size() || bo.size() < v.size()) {
		return;
	}
	const int per = bo.size() / v.size();
	const char *sides[2] = { "Left", "Right" };
	for (int f = 0; f < 2; f++) {
		_up[f] = sk->find_bone(String("mixamorig_") + sides[f] + "UpLeg");
		_knee[f] = sk->find_bone(String("mixamorig_") + sides[f] + "Leg");
		_hand[f] = sk->find_bone(String("mixamorig_") + sides[f] + "Hand");
		_mid[f] = sk->find_bone(String("mixamorig_") + sides[f] + "HandMiddle1");
		if (_up[f] < 0 || _knee[f] < 0) {
			continue;
		}
		const Transform3D up_rest = sk->get_bone_global_rest(_up[f]);
		const Transform3D inv = up_rest.affine_inverse();
		const Vector3 hip = up_rest.origin, knee = sk->get_bone_global_rest(_knee[f]).origin;
		const float len = (knee - hip).length();
		if (len < 0.1f) {
			continue;
		}
		const Vector3 d = (knee - hip) / len;
		_ring[f].clear();
		_ring_n[f].clear();
		for (int i = 0; i < v.size(); i++) {
			int k_best = 0;
			for (int k = 1; k < per; k++) {
				if (we[i * per + k] > we[i * per + k_best]) {
					k_best = k;
				}
			}
			int bone = skin->get_bind_bone(bo[i * per + k_best]);
			if (bone < 0) {
				bone = sk->find_bone(skin->get_bind_name(bo[i * per + k_best]));
			}
			if (bone != _up[f]) {
				continue;
			}
			const float t = (v[i] - hip).dot(d) / len;
			if (std::fabs(t - (float)ALONG) > 0.03f / len) {
				continue;
			}
			_ring[f].push_back(inv.xform(v[i]));
			_ring_n[f].push_back(inv.basis.xform(nr[i]).normalized());
		}
		_ok[f] = _ring[f].size() >= 4;
	}
}

void TravSeatHands::_process_modification_with_delta(double p_delta) {
	Skeleton3D *sk = get_skeleton();
	if (sk == nullptr || _hands == nullptr || w <= 0.0) {
		return;
	}
	Array hold_at = _hands->get("hold_at");
	Array hold_w = _hands->get("hold_w");
	Array hold_turned = _hands->get("hold_turned");
	Array hold_basis = _hands->get("hold_basis");
	if (hold_at.size() < 2 || hold_w.size() < 2 || hold_turned.size() < 2 || hold_basis.size() < 2) {
		return;
	}
	const Transform3D xf = sk->get_global_transform();
	for (int f = 0; f < 2; f++) {
		if (!_ok[f]) {
			continue;
		}
		const Transform3D g = sk->get_bone_global_pose(_up[f]);
		const Vector3 knee = sk->get_bone_global_pose(_knee[f]).origin;
		const Vector3 along = (knee - g.origin).normalized();
		// the top of the thigh as the leg is posed now: the highest point of the skin round it
		const Transform3D gw = xf * g;
		size_t hi = 0;
		for (size_t k = 1; k < _ring[f].size(); k++) {
			if (gw.xform(_ring[f][k]).y > gw.xform(_ring[f][hi]).y) {
				hi = k;
			}
		}
		const Vector3 top = g.xform(_ring[f][hi]);
		const Vector3 out = g.basis.xform(_ring_n[f][hi]).normalized();
		// the wrist: back from the palm's middle towards the hip by the palm's length, the palm OUT clear of the skin
		const Vector3 wrist = top + out * (real_t)OUT - along * (real_t)PALM;
		hold_at[f] = xf.xform(wrist);
		hold_w[f] = w;
		// (Yasin: "their hands are landing in their thighs") the palm laid flat on the thigh, the fingers towards the
		// knee: the hand turned from its rest (these rigs stand in a T-pose with the palms down, as the hands' own flat
		// hold takes it: trav_mods.cpp TravHandHold) so that its fingers point along the thigh and its palm faces the
		// skin. Through the hands' turned hold (TravHandHold eases into it by the same weight).
		if (_hand[f] >= 0) {
			const Basis rest = sk->get_bone_global_rest(_hand[f]).basis.orthonormalized();
			Vector3 fr = _mid[f] >= 0 ? sk->get_bone_global_rest(_mid[f]).origin - sk->get_bone_global_rest(_hand[f]).origin : rest.get_column(1);
			fr.y = 0.0f;
			const Vector3 down(0, -1, 0);
			Vector3 ft = along - out * along.dot(out);
			if (fr.length() > 1e-4f && ft.length() > 1e-4f) {
				fr.normalize();
				ft.normalize();
				const Basis from(fr, down, fr.cross(down));
				const Basis to(ft, -out, ft.cross(-out));
				hold_basis[f] = (to * from.inverse() * rest).orthonormalized();
				hold_turned[f] = true;
			}
		}
	}
}

} // namespace godot
