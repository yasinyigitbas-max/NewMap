// Per-system frame timers (Yasin, 20 Nov: "find and fix the slow frames"). Each system's _process / _physics_process opens a
// pm::Scope; the time adds up per system until the rig takes it (CityStream.perf_take(), once a frame) and prints the
// biggest with each slow frame. Plain statics only (a Godot type as a static breaks the library's load on Windows).
#pragma once
#include <atomic>
#include <chrono>

namespace pm {

enum Id { ROOMS, BREAKABLES, CROWD, CROWD_PHYS, TRAFFIC, TRAFFIC_PHYS, AMBIENCE, CAR, PLAYER, PLAYER_PHYS, PED_PHYS, BIKE,
	HUD, TALK, STEPS, ENGINE, GAME, BRK_POOL, BRK_HITS, BRK_CELL, ROOM_GET, ROOM_INST, ROOM_ADD,
	TRAV_BODY, TRAV_CHAR, TRAV_TRAVERSE, TRAV_INTERACT, TRAV_HOLD, TRAV_MODS,
	TB_NARROW, TB_SQUEEZE, TB_STAIRS, TB_MOVE, TB_GROUND, TB_SAMPLE,
	// (29 Nov, drive cost: reports/GAME COST.md) what ran outside any timer. Nested marks are parts of their parent, not
	// added to it: trav_car_step sits inside trav_body (trav_seatfit is a modifier of its own, not in trav_mods); car_brace inside car_forces;
	// crowd_trav inside crowd_phys; ct_benches (the player's seats), ct_make (a body made), ct_loop (the
	// bodies led, each tick) inside crowd_trav; crowd_brain, crowd_near, crowd_draw, crowd_actors inside crowd; crowd_mid inside
	// crowd_draw; crowd_pop inside crowd_brain; crowd_settle inside crowd_pop; trf_drivers inside traffic; trf_loose inside traffic_phys
	TRAV_CAR, TRAV_CAR_STEP, TRAV_SEATFIT, CAR_PHYS, CAR_FORCES, CAR_BRACE, RIDE_POSE,
	CROWD_TRAV, CROWD_DRAW, CROWD_MID, CROWD_BRAIN, CROWD_NEAR, CROWD_ACTORS, CROWD_POP, CROWD_SETTLE,
	CT_BENCHES, CT_MAKE, CT_LOOP,
	TRF_DRIVERS, TRF_LOOSE, STREAM, CAR_LIGHTS, DAMAGE, LAW, PHONE, SHOPS, GAME_PHYS, BIKE_PHYS, PED_MODS,
	// (30 Nov, active_rag) the graded reactions (inside crowd_phys) and their modifier on the new bodies (the brush, the hand-back)
	CROWD_REACT, REACT_MOD,
	TRAV_TREE, TRAV_SKEL,   // (2 Dec) the player's AnimationTree and skeleton (with its add-ons) advanced on his steps (pose_steps)
	N };
inline const char *NAME[N] = { "rooms", "breakables", "crowd", "crowd_phys", "traffic", "traffic_phys", "ambience", "car",
	"player", "player_phys", "ped_phys", "bike", "hud", "talk", "steps", "engine", "game", "brk_pool", "brk_hits", "brk_cell", "room_get", "room_inst", "room_add",
	"trav_body", "trav_char", "trav_traverse", "trav_interact", "trav_hold", "trav_mods",
	"tb_narrow", "tb_squeeze", "tb_stairs", "tb_move", "tb_ground", "tb_sample",
	"trav_car", "trav_car_step", "trav_seatfit", "car_phys", "car_forces", "car_brace", "ride_pose",
	"crowd_trav", "crowd_draw", "crowd_mid", "crowd_brain", "crowd_near", "crowd_actors", "crowd_pop", "crowd_settle",
	"ct_benches", "ct_make", "ct_loop",
	"trf_drivers", "trf_loose", "stream", "car_lights", "damage", "law", "phone", "shops", "game_phys", "bike_phys", "ped_mods",
	"crowd_react", "react_mod", "trav_tree", "trav_skel" };
// (28 Nov night: atomic; with the engine's parallel skeletons on, the traversal's skeleton modifiers (TRAV_MODS) time
// themselves on worker threads, and their times add up here at once: the sum of their thread times)
inline std::atomic<double> acc_ms[N] = {};

struct Scope {
	int id;
	std::chrono::steady_clock::time_point t0;
	explicit Scope(int p_id) : id(p_id), t0(std::chrono::steady_clock::now()) {}
	~Scope() {
		const double d = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
		double was = acc_ms[id].load(std::memory_order_relaxed);
		while (!acc_ms[id].compare_exchange_weak(was, was + d, std::memory_order_relaxed)) {
		}
	}
};

} // namespace pm
