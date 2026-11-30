// Footprints on soft ground (Yasin, 30 Nov: "give both male and female heros footprints on applicable surfaces like
// sand"). For both heroes and any body: a print is laid where a foot comes down on a surface that says it is soft
// (meta "surface" on its collider: "sand", "sand_wet", "sand_loose", "snow", "mud"), and fades away.
// The numbers follow reports/Swimming and footprints study.md (part B); the ones it does not give are marked.
// Drawn as quads of one MultiMesh (one draw call for the whole trail), not as Decals: on the Mobile renderer "only 8
// decals can be applied on each individual Mesh resource" (Godot docs, same note B4), and a beach is one mesh.
#pragma once

#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/multi_mesh.hpp>
#include <godot_cpp/classes/multi_mesh_instance3d.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector3.hpp>

namespace godot {

class TravFootprints : public Node3D {
	GDCLASS(TravFootprints, Node3D)
	Skeleton3D *skel = nullptr;
	CharacterBody3D *body = nullptr;
	double height = 1.81;           // the body's height (m): the print's size follows it
	double life = 90.0;             // NOT in the study or the note, mine (the note: how long prints last "Not found"): seconds a print takes to fade
	int pool = 64;                  // NOT in the study, mine: prints kept per body (the oldest is reused)
	int laid = 0;                   // prints laid so far (for tests)
	Array record;                   // the last prints: {at, side, toe, strength} (for tests)
	MultiMeshInstance3D *_mmi = nullptr;
	Ref<MultiMesh> _mm;
	int _foot[2] = { -1, -1 };
	int _toe[2] = { -1, -1 };
	double _ankle_rest = 0.1;       // the ankle joint's height over the sole, standing (m)
	bool _down[2] = { false, false };
	double _low[2] = { 1.0, 1.0 };  // each ball's lowest height over the ground lately (m)
	Vector3 _last_at[2];
	Vector3 _prev[2];
	bool _has_prev = false;
	double _clock = 0.0;
	Vector<double> _born;
	Vector<double> _strength;
	int _next = 0;
	double _fade_acc = 0.0;
	void _bind();
	void _lay(int side, const Vector3 &at, const Vector3 &fwd, const Vector3 &up, double strength);

protected:
	static void _bind_methods();
	bool _get(const StringName &p_name, Variant &r_ret) const;
	bool _set(const StringName &p_name, const Variant &p_value);

public:
	static double surface_depth(const String &surface);
	void _ready() override;
	void _physics_process(double dt) override;
};

} // namespace godot
