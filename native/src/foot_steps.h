// FootSteps: the sound of a figure's feet on what it walks on (B16, Yasin 20 Nov: "add footsteps to the game based on
// terrain"; standing rule: game systems in C++).
//  - WHEN: each foot bone of the watched body (the new body's, set_body; or an old CityPed's) is followed every frame; a
//    step is the moment a foot comes down to its
//    own low mark (a running minimum of its height over the figure's feet, rising slowly so slopes and stairs keep up)
//    while the figure moves. Walking, running, stairs, the crowd's near bodies: the same rule, no clip tables.
//  - ON WHAT: the bake's surface-class map (far/ground_class.bin + .json, one byte every 2.5 m: hard, grass, sand,
//    dirt), loaded once for all FootSteps. (Decks and piers - wood - are not told apart yet: the bake gives every body
//    the same kind of name.)
//  - THE SOUNDS: audio/steps (Kenney, CC0), five of each kind, a random one each step, pitch and loudness varied a
//    little; louder when running. Two 3D players per figure, used in turn.
// Plain use: add as a child of the figure's owner, set_figure(ped). The test app (CityCrowd::set_player) gives the
// player one; near bodies of the crowd get theirs from the crowd, quieter.
#pragma once
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/audio_stream.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>
#include <godot_cpp/variant/string.hpp>
#include <cstdint>
#include <vector>

namespace godot {

class AudioStreamPlayer3D;

class FootSteps : public Node3D {
	GDCLASS(FootSteps, Node3D)
public:
	enum { HARD = 0, GRASS, SAND, DIRT, WOOD, N_KINDS };
private:
	uint64_t fig_id = 0;
	// (1 Dec) or the new body's feet: a body (its place is the feet's base) and the skeleton under it with these foot bones
	uint64_t body_id = 0, skel_id = 0;
	String foot_name[2];
	// the step rule: the low mark rises so fast (m/s), a foot lifted this far above it is armed, it lands back within this.
	// The old figures' clips: 0.25 / 0.06 / 0.025. (1 Dec) the new bodies lift a foot only about 8 cm, slowly, in the steady
	// walk: the old rule's mark kept up with it and never armed (0 steps walking); theirs 0.08 / 0.04 / 0.02 (a step every
	// 0.52 s at 1.45 m/s, about 3 a second running; traced on a flat floor)
	float rise = 0.25f, arm = 0.06f, land = 0.025f;
	int bone[2] = { -1, -1 };
	float low[2] = { 1e9f, 1e9f }, prev_h[2] = { 0, 0 };
	bool armed[2] = { false, false };
	double cool[2] = { 0, 0 };
	Vector3 last_pos; bool has_last = false;
	float speed = 0.0f;
	AudioStreamPlayer3D *pl[2] = { nullptr, nullptr };
	int next_pl = 0;
	float volume_db = -6.0f;
	int steps = 0, last_kind = -1, last_i = -1, runs = 0;
	uint32_t rng = 0x9e3779b9u;
	// shared by every FootSteps of the run
	// (plain C++ statics only: a Godot type built as a static runs its constructor when the library loads, before the
	// engine is connected, and the module fails to load - Windows error 1114, seen 20 Nov)
	static std::vector<uint8_t> cls;
	static int cw, ch;
	static float cx0, cz0, ctex;
	static bool cls_tried;
	static Ref<AudioStream> (*snd)[5];   // made on first use, never destroyed (the engine is gone before statics die)
	static bool snd_tried;
	static void load_shared();
	float rnd() { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return (float)(rng & 0xffffff) / 16777216.0f; }
	void step(int p_foot, const Vector3 &p_at);
protected:
	static void _bind_methods();
public:
	static int class_at(float p_x, float p_z);
	static void load_classes();   // (1 Dec) the ground's classes for class_at, without a FootSteps node (the city's sound)
	void set_figure(Object *p_ped);
	// (1 Dec, the crowd's rebuild, phase 0) the new body's feet: p_body (the TravBody) and the skeleton found under it that
	// has these foot bones (the new bodies: mixamorig_LeftFoot / mixamorig_RightFoot); before, only an old figure (CityPed),
	// and with the new body the player's old figure never moved: no steps at all
	void set_body(Object *p_body, const String &p_left, const String &p_right);
	void set_volume_db(double p_db) { volume_db = (float)p_db; }
	// B16 (Yasin, 20 Nov: "i think our footsteps dont play in the game yet"): the player's own steps played at -12 dB walking,
	// 3.5-4 m from the camera (3 m unit size, distance filter), soft samples under the ambience and the engine: not heard.
	// His own: no distance fall-off, louder (as his engine, B30); the crowd's stay quiet and 3D
	void set_own(bool p_own);
	bool own = false;
	double get_volume_db() const { return volume_db; }
	int get_steps() const { return steps; }
	int get_run_steps() const { return runs; }
	int get_last_kind() const { return last_kind; }
	void _ready() override;
	void _process(double p_delta) override;
};

} // namespace godot
