// Swimming and wading for both heroes (30 Nov; Yasin: "swimming animations again based on the study"). The study is
// silent on swimming: the numbers follow reports/Swimming and footprints study.md (part A), with what it does not give
// marked as mine. Water is an Area3D with the meta "water" (true) and "water_top" (the surface's height, m).
// - Wading: in water up to the chest, the walking pace falls with depth to the note's 70 % at chest depth (A5).
// - Swimming: once the water is over the chest the body floats (a move of its own, begun on the body): treading water
//   with the head top 0.22 to 0.42 m over the surface (A3), a head-up breaststroke when the stick is held, faster with
//   the run key; it walks out where the water is shallow enough to stand in.
// Only C++ (no script version). Without water nothing here does anything.
#pragma once

#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector3.hpp>

namespace godot {

class TravBody;

class TravSwim : public Node {
	GDCLASS(TravSwim, Node)
	Node *body = nullptr;
	Node *_chr = nullptr;
	Skeleton3D *_skel = nullptr;
	int _chest = -1;
	int _head_top = -1;
	bool swimming = false;          // (read by tests and the readout)
	double water_top = 0.0;         // the surface over the body, while in water
	double wade = 0.0;              // 0 dry .. 1 water at the chest (read by tests)
	double _pace_dry = 1.0;
	bool _pace_kept = false;
	Vector3 _vel;
	double _yaw = 0.0;
	double _y = 0.0;
	double _last_t = 0.0;
	double _tread_t = 0.0;
	double _breast_t = 0.0;
	double _tread_len = 3.0;
	double _breast_len = 4.5;
	double _breast_native = 0.47;   // the breaststroke take's own travel over its length (m/s), read from the take
	bool _water_at(const Vector3 &p, double &top) const;
	double _floor_under(const Vector3 &p, double from_y) const;

protected:
	static void _bind_methods();
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);

public:
	void _ready() override;
	void _physics_process(double dt) override;
	Dictionary _swim(double t);
};

} // namespace godot
