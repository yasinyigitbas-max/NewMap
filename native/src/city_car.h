// CityCar: a car you can drive (and crash), all C++. The physical car of veh_dyn.h on one of the engine's rigid
// bodies: the engine keeps the body's place and does the crashes; this class works out every force the springs,
// tyres, engine and brakes put on it, 6 small steps inside each physics step, and hands back its speed and spin.
// Written new on Yasin's word, 19 Nov 2026 ("good car physics ... ride exactly like gta 4 if not gta 5").
//
//  - One ray per wheel a physics step (4 a car), against the world only. No VehicleBody3D, no wheel nodes with scripts.
//  - The car's own length, track and wheel size come from its model's wheel positions (the body mesh's "wheels" note),
//    so the physical wheels are where the drawn ones are.
//  - Body and four wheels are drawn apart: the wheels spin, steer and ride their springs.
//  - `player` on: it reads the keys (W A S D or the arrows, Space = handbrake) and a pad (triggers, left stick, A).
//    S brakes and, once the car stands, reverses, as in GTA. Off: `set_controls` drives it (tests, later the traffic's
//    drivers when a traffic car is knocked off its line).
//  - `chase_camera` on: a camera that follows like GTA's (behind the car, swinging round as it turns, wider at speed).
// The test app's script only makes the node and sets these numbers; nothing is called per frame from script.
#pragma once

#include "veh_dyn.h"

#include <godot_cpp/classes/box_shape3d.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/collision_shape3d.hpp>
#include <godot_cpp/classes/input_event.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/classes/physics_direct_body_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/rigid_body3d.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/variant/color.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <vector>

namespace godot {

class CityPed;
class CityPlayer;

class CityCar : public RigidBody3D {
	GDCLASS(CityCar, RigidBody3D)

	vd::Car car;
	int bumps_over = 0;   // (the tests) wheel steps that rode over a downed person
	bool made = false;
	int model = 2, feel = vd::FEEL_IV;
	Color paint = Color(0.55f, 0.57f, 0.6f);
	bool player = false, chase_camera = false;
	float c_throttle = 0, c_brake = 0, c_steer = 0, c_handbrake = 0;
	int dir = 1;
	// touch driving (20 Nov): one finger steers (left half), others press brake / gas / handbrake (right half)
	int t_steer_id = -1;
	float t_steer_x0 = 0, t_steer = 0;
	int t_zone[16] = { 0 };      // per finger index: 0 none, 1 brake, 2 gas
	// the old game's car controls (docs/OLD_CONTROLS_SPEC.md): drawn while the player drives
	class CanvasLayer *hud = nullptr;
	class PanelContainer *hud_gas = nullptr, *hud_brake = nullptr;
	class Label *hud_kmh = nullptr;
	void make_hud();
	Vector3 com;                 // the centre of mass in the node's own frame (the node's origin is on the ground under the car)
	MeshInstance3D *wheel_vis[4] = { nullptr, nullptr, nullptr, nullptr };
	MeshInstance3D *mi_body = nullptr;
	CollisionShape3D *cs_body = nullptr, *cs_top = nullptr;
	Ref<BoxShape3D> sh_body, sh_top;
	Ref<ShaderMaterial> mat;
	bool split = false;          // the model has its wheels apart: they spin, steer and ride their springs
	Vector3 hub_local[4];        // the hubs at rest, node frame
	// THE DRIVER'S DOOR (the car's left, +x): its part of the body, from the front-left wheel and the model's size; how far open
	Vector3 door_lo, door_hi; Vector2 door_hinge; float door = 0.0f;
	// REAL DOORS (27 Nov, Yasin: "make the doors off the existing cars truly openable"): a model whose body was cut by
	// tools/vehicles_doors (its mesh has the meta "doors", and <id>_q_door_l / _r.res exist) has its two front doors as
	// meshes of their own, each on its hinge (its node's origin), swung by set_door / set_door_right; the shader's door
	// (door_open) is then off. Its glass shows the parallax cabin (car_paint.gdshader cabin_*), and an open door shows
	// the cabin box (vehicles/cabin_box.gdshader), drawn only while a door is open.
	bool real_doors = false;
	MeshInstance3D *door_vis[2] = { nullptr, nullptr };   // 0 the driver's (left, +x), 1 the passenger's (right)
	Ref<ShaderMaterial> mat_door[2];
	Vector3 door_pivot[2];
	float door_max_a[2] = { 1.19f, 1.19f };
	float door_rv = 0.0f;                                  // the passenger's door, 0 shut .. 1 open
	// CRASH PARTS (28 Nov, Yasin: GTA IV's cars "hang and come off"; city_car_parts.cpp): a model cut by tools/vehicles_doors
	// with its bonnet, boot lid and bumpers apart (the cut body's meta "parts": pivot, axis, bounds; <id>_q_part_<name>.res)
	// has each on its pivot. A blow near one wears it down: loose (it swings: a bonnet flaps up with speed, a bumper hangs
	// from one end), then off (a body of its own that falls and is gone after a while). repair() puts them back.
	struct Part {
		String name; MeshInstance3D *vis = nullptr; Ref<ShaderMaterial> mat;
		Vector3 pivot, axis, lo, hi; float sgn = 1.0f;   // (sgn: the turn about axis that opens it)
		float hp = 1.0f, ang = 0.0f, vel = 0.0f; int state = 0;   // 0 on, 1 loose, 2 off
		int door = -1;      // (a front door: 0 the driver's, 1 the passenger's - its node is the car's own, door_pose draws it)
		float top = 1.2f;   // how far it swings
	};
	int door_part(int p_door) const;   // its index in parts, or -1
	std::vector<Part> parts;
	float parts_vy = 0.0f;
	void fit_parts(const Ref<Mesh> &p_body, const String &p_base);
	void parts_hit(const Vector3 &p_at, const Vector3 &p_dir, float p_sev);
	void parts_step(double p_delta);
	void part_pose(Part &p);
	void part_off(int p_i, const Vector3 &p_push);
	MeshInstance3D *cabin_vis = nullptr;
	Ref<ShaderMaterial> mat_cabin;
	void door_pose();
	void fit_doors(const Ref<Mesh> &p_body, const String &p_base);
	// SEE-THROUGH WINDOWS (29 Nov, Yasin: "go with your suggestion": the car the player drives and the cars next to it - the
	// CityCars; the traffic's batches keep their opaque glass): the cut body's and the doors' meshes carry their windows as
	// surface 1 (meta glass_surface), drawn by vehicles/car_glass.gdshader (the car material's own code, alpha-blended) with
	// a copy of the surface's material kept in step (sync_glass: paint, maps, dents)
	Ref<ShaderMaterial> mat_glass[3];   // the body's, the left door's, the right door's
	void glass_on(MeshInstance3D *p_mi, const Ref<ShaderMaterial> &p_opaque, Ref<ShaderMaterial> &r_glass);
	void sync_glass();
	// GETTING IN AND OUT (city_car_door.cpp): the driver figure and where it is in the sequence
	enum { DR_NONE, DR_WALK, DR_FACE, DR_OPEN_IN, DR_SIT_IN, DR_TURN_IN, DR_CLOSE_IN, DR_SEATED, DR_OPEN_OUT, DR_TURN_OUT, DR_STAND_OUT, DR_CLOSE_OUT, DR_MX_IN, DR_MX_OUT,
		DR_TRAV_IN, DR_TRAV_SEATED, DR_TRAV_OUT };     // (the traversal character in a car: TravCar, native/traversal/src/trav_car.*)
	// (Yasin, 21 Nov: "make player get in out animations too") Mixamo's Entering_Car and Exiting_Car, each one clip: the root
	// yaw (car frame) that ends the way in seated facing forward / starts the way out so; false when the figure lacks them
	bool mx_car_root(bool p_in, float &r_yaw) const;
	CityPed *driver = nullptr;
	class BikeReach *dr_reach = nullptr;   // his feet on the pedals and hands on the wheel (the bicycle's reach)
	void door_reach(float p_w);
	int dr_state = DR_NONE, dr_k = 0;
	float dr_mx_yaw = 1e9f;   // (Mixamo's way in or out: its root's yaw, car frame; 1e9 the old steps)
	float dr_t = 0.0f, dr_yaw = 0.0f;
	Vector3 dr_at; Transform3D dr_from;
	std::vector<Vector3> dr_path;
	uint64_t dr_player = 0;
	CityPlayer *door_player() const;
	Transform3D door_root(const StringName &p_clip, double p_t, const Vector3 &p_hips, float p_yaw) const;
	void door_update(double p_delta);
	// THE TRAVERSAL CHARACTER IN A CAR (29 Nov, the car-life job): with the new character (CityPlayer::get_trav_car) he
	// gets in, sits, steers, looks back, braces, is hit, gets out (calm, in a hurry, diving out) and hijacks as the
	// traversal system's TravCar plays it on his own body; the old figure (`driver`) is not used. The car's marks
	// (vehicles/car_marks.json, by model id) are its meta "car_marks". The people in a car he hijacks are new NPC bodies
	// with a TravCar of their own (occ[0] the driver, occ[1] a passenger), made for it and put away when they have run.
	void trav_update(double p_delta);
	Node *trav_car() const;
	CharacterBody3D *occ[2] = { nullptr, nullptr };
	double occ_gone[2] = { 0.0, 0.0 };
	int occ_joined = 0;      // hijack people handed to the crowd (tests)
	int get_occ_joined() const { return occ_joined; }
	bool door_gone(int p_side) const { const int dp = door_part(p_side & 1); return dp >= 0 && parts[dp].state == 2; }      // (torn off in a crash)
	CharacterBody3D *make_occupant(int p_side, int p_pick);
	bool window_out[2] = { false, false };
	bool dr_riding = false;
	Vector3 t_seat_world(int p_side) const;
	bool locked = false;
	Camera3D *cam = nullptr;
	Vector3 cam_pos, cam_look;
	float cam_yaw = 0;
	bool cam_set = false;
	Ref<PhysicsRayQueryParameters3D> rq;
	uint32_t wheel_mask = 1;     // what the wheels stand on: the world
	// DAMAGE (the old game's car_damage.gd in C++; Yasin, 19 Nov: "apply the damage to the new cars too"): an impact is
	// a sudden change of the car's flat speed (steps over 1 m/s each, summed; 2.5 m/s and more counts). Each one: a dent
	// in car_paint.gdshader where the blow came in (up to 8; one close by deepens), drawn per pixel with the photo
	// detail (crumpled metal, scratches through the clear coat, bare steel, crazed glass); the health drops with the
	// severity squared: the engine loses power (never below 45 %), the bonnet smokes below 50 %, thick and dark below
	// 20 %; a crash sound by severity (bump / crash / heavy crash with glass), one at most every 0.25 s. repair() undoes it.
	// The new car textures (car-tex r3, the assets branch 19 Nov) are the same shader: the dents show on them as well.
	Ref<ShaderMaterial> mat_wheel;   // (the wheels: their own copy, never dented)
	AABB hull = AABB(Vector3(-0.85f, 0.2f, -2.2f), Vector3(1.7f, 1.2f, 4.4f));
	struct Dent { Vector3 at, push; float r; };
	std::vector<Dent> dents;
	float health = 1.0f, base_torque = -1.0f;
	Vector3 jolt_acc;
	std::vector<Vector3> hits_due;   // (found in _integrate_forces, applied in _physics_process)
	Ref<PhysicsRayQueryParameters3D> brace_rq;   // the new character at the wheel: something solid ahead, soon (brace_ahead)
	int brace_k = 0;
	bool brace_due = false;
	int braces = 0;
	void brace_ahead(PhysicsDirectSpaceState3D *p_ss, const Transform3D &p_t, const Vector3 &p_v);
	int get_braces() const { return braces; }
	int hits = 0;
	double snd_t = -9.0, clock_t = 0.0;
	// the recorded car sounds (el_sfx.h): the door's open / shut, the horn key, the tyres, a crash's after-sounds
	bool door_was_open = false, horn_held = false, wall_touch = false;   // (wall_touch: a side contact this physics step, the player's car)
	double skid_t = -9.0, creak_at = -1.0, sand_t = -9.0;
	int sand_kind = 0;
	const char *sound_class(bool p_horn) const;   // engine: compact | v6 | v8 | diesel | ev; horn: compact | sedan | sport | van | bus
	void drive_sounds(double p_delta);
public:
	void lock_sound();   // (city_car_door.cpp: he walked away, the car locks)
private:
	String last_sound;
	class AudioStreamPlayer3D *snd = nullptr;
	class CPUParticles3D *smoke = nullptr;
	void add_dent(const Vector3 &p_at, const Vector3 &p_push, float p_r);
	void upload_dents();
	void apply_health();
	void crash_sound(float p_sev);
	void set_car_maps();
	// for the tests and a dashboard
	double odo = 0.0;
	float hardest_hit = 0.0f;
	Vector3 last_v;

	void make();
	void fit();
	void read_player();

protected:
	static void _bind_methods();

public:
	void _ready() override;
	void _input(const Ref<InputEvent> &p_event) override;
	void _integrate_forces(PhysicsDirectBodyState3D *p_state) override;
	void _process(double p_delta) override;
	void _physics_process(double p_delta) override;

	void set_model(int p_model) { model = p_model; }
	int get_model() const { return model; }
	static String engine_class_for(int p_model);   // same mapping as sound_class(false): compact | v6 | v8 | diesel | ev
	void set_feel(int p_feel) { feel = p_feel; }
	int get_feel() const { return feel; }
	void set_paint(const Color &p_c) { paint = p_c; }
	Color get_paint() const { return paint; }
	void set_player(bool p_on) { player = p_on; }
	// the player gets in (the wheel, the pedals and the chase camera are his) / out (the handbrake on, its camera off)
	void take_wheel(bool p_on);
	void set_door(float p_open);   // 0 shut .. 1 open
	void set_door_right(float p_open);   // the passenger's door (cars with real doors), 0 shut .. 1 open
	float get_door_right() const { return door_rv; }
	bool has_real_doors() const { return real_doors; }
	bool enter(CityPlayer *p_player);   // he walks to the door, opens it, sits in, closes it: then the wheel is his
	bool leave();                       // stopped: the door opens, he gets out, stands by it as the player
	bool enter_node(Node3D *p_player);
	// the traversal character's hijack of this car: its driver (and a passenger, if any) are seated in it, and he takes
	// it by hand ("pull") or at gunpoint ("gun"); fight: the driver fights back once he is up
	bool hijack(CityPlayer *p_player, const String &p_how, bool p_fight, bool p_passenger);
	bool hijack_node(Node3D *p_player, const String &p_how, bool p_fight, bool p_passenger);
	void set_locked(bool p_on) { locked = p_on; }
	bool get_locked() const { return locked; }
	void break_window(int p_side);
	int get_windows_broken() const { return (window_out[0] ? 1 : 0) + (window_out[1] ? 1 : 0); }
	Object *get_occupant(int p_side) const { return occ[p_side & 1]; }
	int get_entry_state() const { return dr_state; }
	Vector3 get_driver_hips() const;   // (the tests) the driver figure's hips as drawn, world
	bool is_seated() const { return dr_state == DR_SEATED || dr_state == DR_TRAV_SEATED; }
	bool view_in_car() const { return (dr_state >= DR_OPEN_IN && dr_state <= DR_STAND_OUT) || dr_state == DR_MX_IN || dr_state == DR_MX_OUT || dr_state == DR_TRAV_IN || dr_state == DR_TRAV_OUT; }   // (the player's camera: opening the door .. getting up out)
	float get_door() const { return door; }
	Vector3 door_spot() const;     // node frame: where a person stands to get in (beside the door, on the ground)
	Vector3 seat_hips() const;     // node frame: the driver's hips on his seat
	bool get_player() const { return player; }
	const vd::Car &dyn() const { return car; }   // (the engine sound reads the revs, the gear, the pedal)
	void set_chase_camera(bool p_on) { chase_camera = p_on; }
	bool get_chase_camera() const { return chase_camera; }
	void set_wheel_mask(int p_mask) { wheel_mask = (uint32_t)p_mask; }
	int get_wheel_mask() const { return (int)wheel_mask; }

	// Pedals and wheel when no player drives: 0..1, 0..1, -1 (right) .. 1 (left), 0..1; reverse = the reverse gear
	void set_controls(double p_throttle, double p_brake, double p_steer, double p_handbrake, bool p_reverse);
	// A car of a pool takes another model, feel and paint (no node is made or freed), is set down with a speed, is taken away
	void become(int p_model, int p_feel, const Color &p_paint);
	void launch(const Transform3D &p_at, const Vector3 &p_velocity);
	void put_away(const Vector3 &p_where);
	bool is_split() const { return split; }
	// an impact: dv = the car's change of speed from it (world frame); the tests call it as a crash would
	void hit(const Vector3 &p_dv);
	void repair();
	Dictionary get_damage() const;
	Dictionary get_parts() const;   // name -> 0 on, 1 loose, 2 off
	bool is_damaged() const { return !dents.empty() || health < 0.999f; }
	// speed m/s, km/h, revs, gear, side and forward g, each wheel's load / slip / on the ground, metres driven, hardest knock (g)
	Dictionary get_state() const;
	// the car's half length, half width, speed along x and z: what the traffic needs to see it as a box
	const vd::Car &physics() const { return car; }
};

} // namespace godot
