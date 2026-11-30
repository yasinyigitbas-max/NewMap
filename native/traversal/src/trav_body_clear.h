// A body's own clearance: keeps its forearms and hands out of its trunk and thighs. For a body whose shape the
// player's clips were not made on (the premade female hero, player_f1, 30 Nov: wider hips, a deeper front), where
// the clips' arm angles put her hands into her thighs and her forearms into her waist. The study's pass bar for
// every clip: "each clip plays with no arm or leg passing through the body".
// Only a body whose scene carries the meta "body_clear" gets one (trav_npc.cpp); the player has none.
#pragma once

#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>
#include <godot_cpp/templates/vector.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <vector>

namespace godot {

class TravBodyClear : public SkeletonModifier3D {
	GDCLASS(TravBodyClear, SkeletonModifier3D)
	struct Pt {
		int bone;
		Vector3 at;             // in the bone's rest space
		Vector3 nrm;
	};
	Vector<Pt> _body;           // points of the trunk and thighs (with their outward normals)
	Vector<Pt> _arm[2];         // points of each forearm and hand
	int _up[2] = { -1, -1 };    // the upper arms (turned to clear)
	int _hand[2] = { -1, -1 };
	double margin = 0.005;      // NOT in the study, mine: how far clear of the skin a cleared point is put (m)
	double most_deg = 30.0;     // NOT in the study, mine: the furthest an upper arm is turned to clear
	double pushed = 0.0;        // the deepest point found this tick, before clearing (m): for tests and the readout
	double left_in = 0.0;       // the deepest point left after clearing (m)
	double cost_us = 0.0;       // what it takes a tick, on average (microseconds)
	// this tick's grid of the trunk's points (kept between ticks so that nothing is allocated each tick)
	Vector3 _lo;
	int _nx = 0, _ny = 0, _nz = 0;
	std::vector<int> _start, _order, _cell, _fill;
	std::vector<int> _bones_body, _bones_arm;
	double _depth(int side, const Vector<Transform3D> &g, const Vector<Vector3> &bw, Vector3 &p, Vector3 &n) const;

protected:
	static void _bind_methods();
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);

public:
	void bind(Skeleton3D *sk);
	void _process_modification_with_delta(double p_delta) override;
};

} // namespace godot
