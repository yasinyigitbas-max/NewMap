// CityTraffic: the new map's traffic (docs/TRAFFIC_PEOPLE_PORT.md). It owns the traffic core (tc::Sim), the streets
// it runs on (streets.bin, made by StreetGraph), the parked cars and how all of them are drawn. Everything per tick
// and per frame is in here, in C++; the test app's script only creates the node, sets numbers on it and asks for a
// report at the end of a drive.
//
// How it runs:
//  - THE STEP is on a thread of its own (never the engine's pool: physics and drawing run their jobs there), 20 times
//    a second. The main thread only reads the last state it left and blends each car between its last two poses.
//  - EVERY CAR IS A ROW IN A BATCH, no node per car: per model one batch of the near model (a few moving cars right
//    by the camera) and one of the light model (moving cars to mid range, parked cars close by); ONE batch of
//    60-triangle shapes for every far moving car and ONE for every parked car beyond 35 m. The number of draws depends
//    on how many MODELS are in view, not on how many cars.
//  - PARKED CARS never use a detailed model (Yasin: "high detailed ones break the game"). They come and go with the
//    streamed cells (the streamer's cell_in / cell_out), which stalls are taken and by which car is fixed by a seed,
//    and their far batch is sent to the graphics card only when a cell comes or goes.
//  - CARS APPEAR in a ring whose centre runs ahead of the camera by its speed, only on streets whose cell is loaded.
//  - COLLISION: a small pool of box bodies made once at start and only MOVED afterwards, onto the cars nearest the
//    camera's way. Nothing is created or attached while driving.
//  - A CAR THAT IS ABOUT TO BE HIT (by the player's car, or by a car already knocked loose) stops being a row and a box:
//    one of six physical cars made at the start (CityCar, the same springs and tyres the player drives) takes its
//    model, colour, place and speed a moment before the touch, so the knock itself is the engine's: it is shoved, spun,
//    rolled. Its driver brakes; once it stands on its wheels along a lane he drives on (the car is a row again), else
//    it stays where it lies, the traffic goes round it, and it is taken away when the camera is far.
#pragma once

#include "street_build.h"
#include "car_models.h"
#include "traffic_parking.h"
#include "way_floor.h"

#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/resource.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/rid.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <atomic>
#include <mutex>
#include <thread>
#include <vector>

namespace tc {
class Sim;
struct RouteScratch;
}

namespace godot {

class CityCar;
class RigidBody3D;

class CityTraffic : public Node3D {
	GDCLASS(CityTraffic, Node3D)
public:
	struct RageOut { float x, y, z, yaw; uint32_t serial; int foe; uint32_t foe_serial; };   // foe -5: his car was taken and he runs
private:

public:
	enum { MAX_ROWS = 192, POOL = 24, N_COLOURS = cm::N_COLOURS };

private:
	// ---- the core and its thread
	tc::Sim *sim = nullptr;
	sg::StreetData streets;
	bool ready = false;
	std::thread worker;
	std::mutex mx;
	std::atomic<bool> quit{ false };
	bool threaded = false;
	struct Input {   // what the main thread tells the step (under mx)
		float cx = 0, cy = 0, cz = 0, fx = 0, fz = 1, fov = 74.0f, vx = 0, vz = 0;
		int max_cars = 0;
		float density = 1.0f;
		bool cells_all = true;
		std::vector<uint8_t> cells;
		bool cells_dirty = false;
		bool parked = true;
		bool old_spawn = false;     // (measuring runs, --oldspawn) the ring as before 29 Nov, on foot too
		float hour = 12.0f;         // the game's hour: how often the buses run
		float bus_tph = 0.0f;       // > 0: so many buses an hour on every line whatever the hour (tests)
		bool pc = false;            // the player's car (set_player_car): a box the drivers see, brake for and go round
		float pcx = 0, pcy = 0, pcz = 0, pcyaw = 0, pcvx = 0, pcvz = 0, pchl = 2.2f, pchw = 0.95f;
		// (1 Dec) the player on foot (set_player_on_foot): a box the drivers see wherever he is; before, the crowd's row for him
		bool pw = false;
		float pwx = 0, pwy = 0, pwz = 0, pwvx = 0, pwvz = 0;
		// knocked cars: where each one is (a box the drivers see), which cars and stalls became one, which ask to drive on
		struct LooseBox { uint8_t on = 0; uint32_t serial = 0; float x = 0, y = 0, z = 0, yaw = 0, hl = 2.2f, hw = 0.95f, vx = 0, vz = 0; } lb[6];
		struct Adopt { int slot; uint32_t serial; int model, colour; float x, z, yaw; };
		std::vector<int32_t> kill_ids, kill_stalls;
		std::vector<Adopt> adopt;
		std::vector<float> walkers;   // the crowd's people the drivers must see (DYN_STRIDE floats each): on a road, or waiting to cross
		int bikes = 8;                // cyclists round the camera
		// the game's orders to cars of its own (a taxi, a scene's car): done by the step, answered by ticket
		struct Order { int type, ticket; int32_t car; float ax, az, bx, bz; int side, model; };
		std::vector<Order> orders;
		std::vector<float> panics;   // x, z, r: drivers who heard shots there (CityCrowd::gunshot)
		// (tests, PLAYTEST_E) a made-up car row driven straight at a set speed through the same snapshot and drawing as the
		// real ones: model, start, heading, speed (m/s), braking
		struct TestCar { bool on = false; int model = 2; float x = 0, y = 0, z = 0, yaw = 0, v = 0; bool brake = true; int serial = 0; } test_car;
	} input;
	enum { O_SPAWN = 1, O_DRIVE = 2, O_PULL = 3, O_RELEASE = 4 };
	std::vector<std::pair<int, int>> order_done;   // (under mx) ticket, answer
	std::vector<std::pair<int, int>> answers;      // (main thread) the answers not yet asked for
	int next_ticket = 1;
	int exec_order(const Input::Order &o);         // (the step's thread, or the main thread when there is no thread)
	tc::RouteScratch *route_sc = nullptr;           // (main thread) the map's route searches
	struct AdoptDone { int slot; uint32_t serial; int32_t id; };
	std::vector<AdoptDone> adopt_done;      // (under mx) the step's answers: the row's id, or -1 = it cannot drive on from there
	uint32_t adopted_serial[6] = { 0, 0, 0, 0, 0, 0 };   // (the step's thread) the knock whose car is a row again: its box no longer counts
	uint64_t player_id = 0;
	float player_hl = 2.2f, player_hw = 0.95f;
	std::vector<float> dyn_all;   // (the step's thread) the boxes handed to the core this step
	struct Row {     // one moving car as the step left it: its pose now and before its last move
		int32_t id; uint8_t model, colour, flags, kind;
		float x, y, z, yaw, pitch, px, py, pz, pyaw, ppitch, v, hl, hw, roll, proll, steer;
		float psteer, odo, podo;   // the front wheels' angle before its last move; metres rolled, now and before (the wheels' spin)
		int32_t tu, span;
		int32_t stop;      // a bus standing at a stop with its doors open: the stop's place (places.bin), else -1
	};
	struct Snap {
		int tick = 0, n = 0;
		int64_t t_usec = 0;      // when the step finished
		double clock = 0.0;      // the traffic's own time (the signals run on it)
		float step_us = 0.0f, carry = 0.0f;
		int spawned = 0, despawned = 0, buses = 0, bus_stops = 0;
		int honks = 0, passes = 0, gone_in_view = 0, gone_stuck = 0, gone_in_view_r[10] = { 0 }, let_round = 0, people_hit = 0;
		float gone_in_view_d = 1.0e9f;   // (PLAYTEST_E) the core's counts so far
		Row rows[MAX_ROWS];
	};
	Snap shared, now;           // shared: under mx; now: the main thread's copy
	tp::Parking parking;        // the stalls as the traffic knows them (the step's thread; the test)
	std::vector<tp::Event> park_now;      // (main thread) the ones taken this frame
	std::vector<tp::Event> park_events;   // stalls that changed (under mx): the main thread takes them
	int park_out = 0, park_in = 0;          // (under mx) cars that pulled out / parked, so far
	void step_once(double p_clock);
	void thread_main();

	// ---- settings (set by the test app before the node enters the tree, or any time)
	int max_cars = 0;
	bool parked_on = true;
	double density = 1.0;
	bool shadows = true;
	bool bodies_on = true;
	double night = 0.0;
	int debug_car = -1;          // tests: the history of this car is kept and handed back by run_test ("trace")
	String streets_path = "res://map_dc/coronado/city_kit/traffic/streets.bin";
	// the buses: lines made from the map's own bus stops (make_bus_lines)
	String places_path = "res://map_dc/coronado/city_kit/traffic/places.bin";
	bool buses_on = true;
	int bus_model = 11;         // car_models.h: 11 the small bus (7.4 m), 10 the city bus (12.2 m)
	double hour = 12.0, bus_tph = 0.0;
	struct LineInfo { int stops = 0; float metres = 0.0f; bool loop = false; std::vector<int32_t> places; };
	std::vector<LineInfo> lines_info;
	int near_max = 4;            // moving cars drawn with the near model, at most
	double near_r = 22.0, mid_r = 85.0, far_r = 420.0, parked_mid_r = 70.0;
	// (30 Nov, Yasin: parked cars "snap extremely bad right now", "push parked car lod twice") a parked car: the near model
	// within parked_near_r (was near_r, 22), the light model to parked_mid_r (was 35), the box beyond
	double parked_near_r = 44.0;

	// ---- drawing: batches of rows (transform 12 + colour 4 + custom 4 floats)
	struct Batch {
		RID mm, inst;
		int cap = 0, shown = -1;
		PackedFloat32Array buf;
		int n = 0;
		bool dirty = false;
	};
	std::vector<Batch> near_b, mid_b;      // per model
	// The cars right by the camera have their wheels apart: ONE more batch a model, four rows a car (the one wheel mesh,
	// turned about for the right side). The front wheels turn with the driver's hands, all four roll with the road.
	std::vector<Batch> wheel_b;
	struct WheelSet { bool on = false; float h[4][3]; float r = 0.33f; };   // hubs: front left, front right, rear left, rear right (left, up, forward)
	std::vector<WheelSet> wheels;
	std::vector<Ref<Mesh>> mesh_nbody, mesh_wheel;
	std::vector<float> odo_now, odo_prev, steer_now, steer_prev;   // (the step's thread) per place in the core
	std::vector<int32_t> odo_id;
	static void put_wheels(float *w, const float *car_row, const WheelSet &ws, float steer, float odo);
	void mid_wheels(float *row, const Row &r, float t) const;   // (the light model: roll and steer into the row's custom x, y)
	Batch box_moving, box_parked;
	// THE CYCLISTS: one batch of bicycles (a mesh made here: frame in the rider's colour, black tyres), the riders are the
	// crowd's far figures in their riding poses (CityCrowd reads bike_draw: x, y, z, yaw, lean, crank turns, id)
	Batch bike_b;
	Ref<Mesh> mesh_bike;
	Ref<ShaderMaterial> mat_bike;
	std::vector<float> bike_draw;
	WayFloor way_floor;      // a collision floor 3 cm under every lane and junction path (the city's collision has holes)
	int cyclists = 8;
	// cyclists who came off (the step hands them over): the rider is the crowd's (bikes_down_now: 9 floats each: x, y,
	// z, yaw, speed, the car's vx, vz, the bicycle's id, its paint), the bicycle is one of a pool of physical ones
	std::vector<float> downs_shared;   // (under mx)
	std::vector<float> downs_now;      // (main thread) this frame's
	// (PLAYTEST_E, 30 Nov; Yasin: "none of them honk too") the core's honks (x, y, z, model each): the step hands them over,
	// the main thread sounds the car's horn there (the recorded horn sets of the player's car)
	std::vector<float> honks_shared;   // (under mx)
	std::vector<float> honks_now;      // (main thread) this frame's
	int horns_played = 0;
	std::vector<float> gone_log;   // (under mx; tests) the last cars taken away: id, why, x, z
	// (tests) the rows last drawn for one car (drawn_rows): its model's row and its lamps' row, 12 floats each
	mutable int probe_id = -1;
	int probe_model = -1;
	float probe_car[12], probe_lamp[20];
	bool probe_car_ok = false, probe_lamp_ok = false;
	enum { FALLEN = 4 };
	struct Fallen { RigidBody3D *body = nullptr; Ref<ShaderMaterial> mat; bool on = false; float t = 0.0f, slow = 0.0f; Vector3 rest_at; };
	Fallen fallen[FALLEN];
	int fallen_next = 0, bikes_down_n = 0;
	void bike_fall(const float *d);
	Vector3 pc_last;                   // the player's car where it was last frame (its speed when it is not a physical body)
	bool pc_has_last = false;
	uint64_t walker_player_id = 0;     // (1 Dec) the player on foot: set_player_on_foot
	Vector3 pw_last;                   // where he was last frame (his speed)
	bool pw_has_last = false;
	std::vector<float> pw_cars;         // (1 Dec) the cars as boxes, handed to the player on foot (his ragdoll's, CityPlayer::set_cars_near)
	static Ref<Mesh> make_bike_mesh();
	Batch lamps_b;                 // the lamp glows of every car that shows a light (one draw)
	Ref<Mesh> mesh_lamps;
	Ref<ShaderMaterial> mat_lamps;
	double lamps_r = 140.0;        // m: lamps are drawn this far (at night; by day only the brake lights, to 60 m)
	std::vector<Ref<Mesh>> mesh_near, mesh_mid;
	std::vector<char> mesh_mid_light;   // (the light model is the near mesh, drawn with the near material)
	Ref<Mesh> mesh_box;
	Ref<ShaderMaterial> mat_near, mat_mid, mat_box, mat_box_parked;
	std::vector<Ref<ShaderMaterial>> mat_near_m, mat_mid_m;   // per model: the new car textures (car-tex r3) are the model's own
	float box_size[3] = { 1.73f, 1.2f, 4.29f };   // the shared far shape's own size (x, y, z)
	float box_y0 = 0.3f;
	bool gfx = false;
	void make_batch(Batch &b, const Ref<Mesh> &p_mesh, const Ref<ShaderMaterial> &p_mat, int p_cap, bool p_shadow);
	void grow(Batch &b, int p_need);
	void send(Batch &b);
	static void lean_row(float *r, float roll);   // a row already put: the body leans about its own length (near and light models)
	static void put_row(float *r, float x, float y, float z, float yaw, float pitch, float sx, float sy, float sz, const float *col, float c0, float c1, float c2, float c3);
	int warm_frames = 40;        // the first frames: one row of every batch in front of the camera, so its shaders are built behind the loading screen

	// ---- parked cars: the stalls of streets.bin, which are taken, and by what
	struct Parked { uint8_t model, colour; };   // model 255 = the stall is empty
	std::vector<Parked> stall_car;
	std::vector<std::vector<int32_t>> cell_stalls;   // per cell of the 64 x 64 grid: its stalls
	std::vector<int32_t> active;                     // taken stalls of the loaded cells
	std::vector<uint8_t> stall_mid;                  // per stall: drawn with the light model now (near the camera)
	std::vector<std::vector<int32_t>> mid_parked;    // per model: stalls drawn with the light model
	size_t band_cursor = 0;
	bool active_dirty = true;
	void seed_stalls();
	void rebuild_active();

	// ---- the streamer (tools/city/bake/city_stream.gd): its cells
	uint64_t streamer_id = 0;
	std::vector<uint8_t> cells;     // 64 x 64, 1 = in
	bool cells_all = true;
	void cell_set(const String &p_key, bool p_in);

	// ---- collision: a pool of box bodies, moved onto the nearest cars
	RID pool_body[POOL], pool_shape[POOL];
	int pool_model[POOL];
	bool pool_made = false;
	struct BodyWant { float d2, x, y, z, yaw, pitch; int model; int32_t id, stall; float v, steer; uint8_t colour; };
	std::vector<BodyWant> body_want;   // filled in _process, used in _physics_process

	// ---- knocked cars (see the top of this file)
	enum { LOOSE = 6 };
	struct LooseCar {
		CityCar *car = nullptr;
		bool on = false, parked = false;
		int model = 0, colour = 0;
		uint32_t serial = 0;
		float rest_t = 0, age = 0, ask_cd = 0;
		// ROAD RAGE (Yasin, 19 Nov): hit by the player's car (by_player), or by another knocked car (hit_by: its slot and
		// serial); once it stands, its driver gets out (driver_out: the car never drives on again)
		bool by_player = false, driver_out = false;
		// CAR ALARMS (Yasin's GTA IV list): a parked car that is knocked and moves rings for 20 s
		class AudioStreamPlayer3D *alarm = nullptr; float alarm_t = 0.0f; bool alarm_rang = false;
		// TAKEN (hijack): the player took it from its driver; it is his car now (never braked, never asked back) until he leaves it far behind
		bool taken = false;
		int hit_by = -1; uint32_t hit_by_serial = 0;
	};
	LooseCar loose[LOOSE];
	std::vector<RageOut> rage_out;
	void driver_out(int k, int p_foe, uint32_t p_foe_serial);
	bool knock_on = true;
	int knock_feel = 0;
	uint32_t loose_serial = 0;
	std::vector<Ref<Resource>> keep_models;   // every model's body and wheels, held so that a knock loads nothing
	struct Hidden { int32_t id; int frames; bool seen; };
	// the buses' recorded stop sounds near the listener (el_sfx.h): air brake, kneel beep, doors open as it stands at a
	// stop, doors close as it leaves
	std::vector<std::pair<int, int>> bus_stopped;   // (row id, the stop it stands at)
	int bus_sounds = 0, bus_frame = 0;
	void bus_stop_sounds(const Vector3 &p_listener);
	std::vector<Hidden> hidden;      // rows that are a physical car now: not drawn, no box, until the step has dropped them
	struct KnockCount { int moving = 0, parked = 0, rejoined = 0, drivers_out = 0, taken_away = 0, no_slot = 0, refused = 0, alarms = 0; } kc;
	bool knock(BodyWant &w);
	void loose_update(double p_delta);
	void loose_put_away(int k);

	// ---- counters for the report
	struct Count {
		int frames = 0;
		double main_us = 0, main_us_worst = 0, step_us = 0, step_us_worst = 0;
		double moving = 0, near = 0, mid = 0, box = 0, parked_mid = 0, parked_all = 0, batches = 0, carry = 0;
		int moving_most = 0, steps = 0;
		int uploads = 0;
		int park_out = 0, park_in = 0;
	} cnt;
	Vector3 last_cam;
	bool has_last_cam = false;
	float vel_x = 0, vel_z = 0;

protected:
	static void _bind_methods();

public:
	CityTraffic();
	~CityTraffic();

	void _ready() override;
	void _exit_tree() override;
	void _process(double p_delta) override;
	void _physics_process(double p_delta) override;

	// Reads streets.bin and builds the core on it. false = no file, or not a streets file.
	bool load_streets(const String &p_path);
	bool is_built() const { return ready; }
	// What the core made of the streets: lanes, paths, conflict pairs, dead ends, build time
	Dictionary street_stats() const;
	// The streamer whose cells the cars follow (its signals cell_in / cell_out). Without one every street counts.
	void attach(Object *p_streamer);
	void _on_cell_in(const String &p_key);
	void _on_cell_out(const String &p_key);
	// The car the player drives (any Node3D; a RigidBody3D gives its speed too): the traffic sees it as a moving box.
	// null = none.
	void set_player_car(Object *p_car, double p_half_len, double p_half_w);
	// (1 Dec, the crowd's rebuild, phase 0) the player on foot: the drivers see him wherever he is (before, through the crowd)
	void set_player_on_foot(Object *p_player) { walker_player_id = p_player ? (uint64_t)p_player->get_instance_id() : 0; pw_has_last = false; }
	// For the crowd (CityCrowd, C++ only, main thread). The cars as boxes, 7 floats each (x, z, yaw, half length, half
	// width, vx, vz): the traffic's rows, the knocked cars, the player's car. The people the drivers must see
	// (DYN_STRIDE floats each). The traffic's own clock, which its signals run on.
	void cars_for_people(std::vector<float> &r_cars) const;
	static constexpr int BIKE_STRIDE = 8;
	const std::vector<float> &bikes_drawn() const { return bike_draw; }   // 8 a cyclist: x, y, z, yaw, lean, crank turns, id, paint
	static const float *bike_paint(int p_colour);   // a cyclist's bicycle paint (linear rgb)
	// the cyclists the crowd draws as near riders (on a rig of their own): the batch leaves their bicycles out
	std::vector<int> bike_hide;
	void hide_bikes(const std::vector<int> &p_ids) { bike_hide = p_ids; }
	const std::vector<float> &bikes_down_now() const { return downs_now; }
	// ROAD RAGE: the drivers who got out (the crowd takes them: a person at the door). foe: -1 the player (his car hit it),
	// -2 the driver who did the hitting (he is gone for), else the slot of the car that hit it (foe_serial: that car's)
	void take_rage(std::vector<RageOut> &p_out) { p_out.swap(rage_out); rage_out.clear(); }   // 9 a cyclist who came off this frame
	// the bicycle (mesh and shader) for the player's own (CityBike): the same as the traffic's
	static Ref<Mesh> bike_mesh() { return make_bike_mesh(); }
	static String bike_shader_code();
	Dictionary bike_stats() const;
	// (audits) every lane and junction path as points p_step metres apart, at the road's height
	PackedVector3Array lane_points(double p_step) const;
	PackedVector2Array map_lines() const;   // the phone's map: every driven lane and junction path as (x, z) pairs
	// (audits) the same with a row of points across each lane and junction path, from -p_half to +p_half (p_across apart)
	PackedVector3Array lane_points_across(double p_step, double p_half, double p_across) const;
	void set_walkers(const float *p_dyn, int p_n);
	// (PLAYTEST_E, 30 Nov) the tests: the same rows the crowd hands over (DYN_STRIDE floats each), from a script
	void set_walkers_array(const PackedFloat32Array &p_dyn) { set_walkers(p_dyn.ptr(), (int)(p_dyn.size() / 11)); }
	// (tests) the lane a car is on and the lane's middle `ahead` metres further on (read without the step's lock: a test's look)
	Dictionary lane_ahead(int p_id, double p_ahead) const;
	// (tests) honks, horns heard, passes, cars taken away in view
	Dictionary road_stats() const;
	// (tests) the rows drawn last frame for one car: its model's row and its lamps' row (the transforms), and where its
	// tail and head lamps are on the model
	Dictionary drawn_rows(int p_id) const;
	// (tests) the made-up car row: set_test_car({model, at, yaw, speed, brake}) starts it (id TEST_CAR_ID), {} stops it
	void set_test_car(const Dictionary &p_d);
	enum { TEST_CAR_ID = 900000 };
	double signal_clock() const { return now.clock; }
	bool has_clock() const { return threaded; }
	// One line for the test app's log: what was drawn and what it cost since the last call
	String report();

	void set_max_cars(int p_n) { max_cars = p_n; }
	void set_cyclists(int p_n) { cyclists = p_n < 0 ? 0 : p_n; }
	int get_cyclists() const { return cyclists; }
	// THE WAY ON THE MAP by road, from the traffic's own route finder (A*): {ok, metres, points (PackedVector3Array, the
	// way's line), lanes}. p_bike: the ways a bike rides. Main thread, any time; the traffic runs on meanwhile.
	Dictionary route(const Vector3 &p_from, const Vector3 &p_to, bool p_bike = false) const;
	// Cars of the game's own (a taxi, a scene's car), routed by the same finder; each call returns a ticket and the step
	// answers it (order_result: -9 not yet, -1 refused, else the car's id for spawn_driver, 1 for the others)
	int spawn_driver(const Vector3 &p_from, const Vector3 &p_to, int p_model, int p_paint = -1);   // p_paint >= 0: that colour, and it drives boldly (the police, an ambulance)
	// where a car of the traffic is now (the main thread's copy): false if there is no such car
	bool car_pose(int32_t p_id, Vector3 &r_at, float &r_yaw, float &r_speed) const;
	int drive_car_to(int p_car, const Vector3 &p_to);
	int pull_car_over(int p_car, const Vector3 &p_to, int p_side);
	int let_car_go(int p_car);
	// SHOTS (Yasin's GTA IV list: "cars flee from gunfire"): every driver within p_radius of p_at drives off as hard as
	// he dares (the boldest temper: quickest off the line, shortest gaps, fastest), from now on. The guns will call it.
	void panic(const Vector3 &p_at, double p_radius, double p_seconds);
	int panicked = 0;
	// TAKING A CAR (Yasin's GTA IV list: "driver reacts when you take their car"): the moving car nearest p_at within
	// p_r going slower than p_max_v (its id, -1 none); and taking it: it becomes a physical car where it is, stopped, its
	// driver gets out at his door and either goes for the player (p_fight) or runs off shouting. Returns the car (a
	// CityCar, in the group "vehicles"), null if it cannot be.
	int32_t car_to_take(const Vector3 &p_at, double p_r, double p_max_v) const;
	Object *take_car(int32_t p_id, bool p_fight);
	// (29 Nov) the traversal character takes the car himself (CityCar::hijack seats its own NPC driver): no crowd driver
	bool take_quiet = false;
	// (29 Nov, the car-life job) the drivers of the nearest moving cars (the near-model band, near_r): new people sat at the
	// wheel, idle or on the phone (city_traffic_drivers.cpp); -- they follow the row's drawn pose; set_wheel_men(false) off
	struct WheelMan { class CharacterBody3D *body = nullptr; Node3D *seat = nullptr; int32_t id = -1; int model = -1; uint64_t shown_at = 0; };
	WheelMan wheel_men[4];
	// (29 Nov, the phone's measurement after the merge: walking 20.7 -> 24.6 ms a frame, the skeleton modifiers 6.2 -> 9.9 ms)
	// off until the traffic's glass lets them be seen (opaque by Yasin's rule of 27 Nov: they cost four bodies, seen by no one)
	bool wheel_men_on = false;
	void wheel_men_update(const int32_t *p_rows, const float (*p_pose)[8], int p_n);
	void set_wheel_men(bool p_on) { wheel_men_on = p_on; }
	int get_wheel_men() const { int n = 0; for (const WheelMan &w : wheel_men) if (w.id >= 0) n++; return n; }
	void set_take_quiet(bool p_on) { take_quiet = p_on; }
	int cars_taken = 0;
	int order_result(int p_ticket);
	int get_max_cars() const { return max_cars; }
	void set_parked(bool p_on) { parked_on = p_on; active_dirty = true; }
	bool get_parked() const { return parked_on; }
	// the buses
	void make_bus_lines();
	Array bus_lines() const;
	void buses_at_stops(std::vector<float> &r_buses) const;   // 7 a bus: its stop's place, x, z, yaw, half length, half width, id
	void set_hour(double p_hour);
	double get_hour() const { return hour; }
	void set_bus_tph(double p_tph);
	double get_bus_tph() const { return bus_tph; }
	void set_buses(bool p_on) { buses_on = p_on; }
	bool get_buses() const { return buses_on; }
	void set_places_path(const String &p_p) { places_path = p_p; }
	String get_places_path() const { return places_path; }
	void set_bus_model(int p_m) { bus_model = p_m; }
	int get_bus_model() const { return bus_model; }
	void set_density(double p_d) { density = p_d; }
	double get_density() const { return density; }
	void set_shadows(bool p_on) { shadows = p_on; }
	bool get_shadows() const { return shadows; }
	void set_bodies(bool p_on) { bodies_on = p_on; }
	bool get_bodies() const { return bodies_on; }
	void set_night(double p_n) { night = p_n; }
	double get_night() const { return night; }
	void set_knock(bool p_on) { knock_on = p_on; }
	bool get_knock() const { return knock_on; }
	void set_knock_feel(int p_f) { knock_feel = p_f; }
	int get_knock_feel() const { return knock_feel; }
	// for the tests: the moving cars and the parked ones round a point, and what became of the knocked ones
	Array cars_near(const Vector3 &p_at, double p_r) const;
	Array stalls_near(const Vector3 &p_at, double p_r) const;
	Dictionary knock_stats() const;
	void set_debug_car(int p_id) { debug_car = p_id; }
	int get_debug_car() const { return debug_car; }
	void set_streets_path(const String &p_path) { streets_path = p_path; }
	String get_streets_path() const { return streets_path; }

	// A run with no drawing, for the checks (tests/traffic): p_cars cars round p_cam for p_minutes of traffic time,
	// stepped as the game steps it (20 times a second). p_whole_city: cars everywhere on the map, every car stepped
	// every tick (the hardest case for the junctions), else as in the game (a ring round the camera, far cars stepped
	// less often). p_stuck_rule: the core's "a car that stands a minute unseen is taken away" rule on or off.
	// p_density: 1 = as many cars as the streets carry at their busiest hour (up to p_cars); 2 = twice that, and so on.
	// Returns counts: overlapping car pairs (must be 0), cars standing over 2 minutes not at a red light, the state
	// hash (the same seed must give the same hash), the time a step takes.
	Dictionary run_test(int p_cars, double p_minutes, int64_t p_seed, const Vector3 &p_cam, bool p_whole_city, bool p_stuck_rule, double p_density, bool p_parking = false);
};

} // namespace godot
