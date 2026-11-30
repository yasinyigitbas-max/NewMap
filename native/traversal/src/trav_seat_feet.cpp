#include "trav_seat_feet.h"

#include <godot_cpp/core/math.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/quaternion.hpp>

#include <algorithm>
#include <cmath>

namespace godot {

bool TravSeatFeet::_get(const StringName &p_name, Variant &r_ret) const {
	if (String(p_name) == "lowered") { Array a; a.push_back(lowered[0]); a.push_back(lowered[1]); r_ret = a; return true; }
	return false;
}

void TravSeatFeet::_process_modification_with_delta(double p_delta) {
	(void)p_delta;
	lowered[0] = lowered[1] = 0.0;
	Skeleton3D *sk = get_skeleton();
	if (!sk || !character) return;
	const double lift = (double)character->get_position().y;
	if (lift < LEAST) return;
	if (_b[0] < 0) {
		const char *n[6] = { "mixamorig_LeftUpLeg", "mixamorig_RightUpLeg", "mixamorig_LeftLeg", "mixamorig_RightLeg", "mixamorig_LeftFoot", "mixamorig_RightFoot" };
		for (int i = 0; i < 6; i++) _b[i] = sk->find_bone(n[i]);
	}
	const Transform3D xf = sk->get_global_transform();
	const Transform3D inv = xf.affine_inverse();
	for (int s = 0; s < 2; s++) {
		const int up = _b[s], knee = _b[2 + s], foot = _b[4 + s];
		if (up < 0 || knee < 0 || foot < 0) continue;
		const Transform3D hip = sk->get_bone_global_pose(up);
		const Transform3D kn = sk->get_bone_global_pose(knee);
		const Transform3D ft = sk->get_bone_global_pose(foot);
		const Vector3 A = hip.origin, B = kn.origin, C = ft.origin;
		// where the ankle should be: straight below where the take puts it, by the raise (world down, skeleton frame)
		const Vector3 T = inv.xform(xf.xform(C) - Vector3(0.0f, (real_t)lift, 0.0f));
		const double la = (double)(B - A).length(), lb = (double)(C - B).length();
		if (la < 1e-4 || lb < 1e-4) continue;
		Vector3 at = T - A;
		double d = (double)at.length();
		if (d < 1e-4) continue;
		const Vector3 dir = at / (real_t)d;
		d = std::min(std::max(d, std::fabs(la - lb) + 1e-4), la + lb - 1e-4);      // (out of reach: as far as the leg goes)
		// the knee in its own plane: the side of the hip-to-ankle line it bends toward now
		Vector3 pole = (B - A) - dir * (B - A).dot(dir);
		if (pole.length() < 1e-5f) continue;
		pole.normalize();
		const double x = (la * la - lb * lb + d * d) / (2.0 * d);
		const double h = std::sqrt(std::max(la * la - x * x, 0.0));
		const Vector3 B2 = A + dir * (real_t)x + pole * (real_t)h;
		const Vector3 T2 = A + dir * (real_t)d;
		// the thigh turned at the hip so that its knee goes to B2
		Transform3D g1 = hip;
		g1.basis = Basis(Quaternion((B - A).normalized(), (B2 - A).normalized())) * hip.basis;
		sk->set_bone_global_pose(up, g1);
		// the shin turned at the knee so that its ankle goes to T2
		Transform3D g2 = sk->get_bone_global_pose(knee);
		const Vector3 C1 = sk->get_bone_global_pose(foot).origin;
		if ((C1 - g2.origin).length() > 1e-5f && (T2 - g2.origin).length() > 1e-5f) {
			g2.basis = Basis(Quaternion((C1 - g2.origin).normalized(), (T2 - g2.origin).normalized())) * g2.basis;
			sk->set_bone_global_pose(knee, g2);
		}
		// the foot: its own turn in the world kept (flat as the take has it)
		Transform3D g3 = sk->get_bone_global_pose(foot);
		g3.basis = ft.basis;
		sk->set_bone_global_pose(foot, g3);
		lowered[s] = (double)(xf.xform(C).y - xf.xform(g3.origin).y);
	}
}

}
