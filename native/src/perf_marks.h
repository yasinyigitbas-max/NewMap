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
	TB_NARROW, TB_SQUEEZE, TB_STAIRS, TB_MOVE, TB_GROUND, TB_SAMPLE, N };
inline const char *NAME[N] = { "rooms", "breakables", "crowd", "crowd_phys", "traffic", "traffic_phys", "ambience", "car",
	"player", "player_phys", "ped_phys", "bike", "hud", "talk", "steps", "engine", "game", "brk_pool", "brk_hits", "brk_cell", "room_get", "room_inst", "room_add",
	"trav_body", "trav_char", "trav_traverse", "trav_interact", "trav_hold", "trav_mods",
	"tb_narrow", "tb_squeeze", "tb_stairs", "tb_move", "tb_ground", "tb_sample" };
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
