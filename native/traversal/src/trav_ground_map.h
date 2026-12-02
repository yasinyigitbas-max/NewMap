#pragma once
// The ground map: a TRIAL (2 Dec 2026, Yasin: "yes go ahead with the trial", after "is ground map gonna bake movement
// queries into the map and make calculation job much easier"). Off unless a test turns it on; the game never does.
//
// What it is: the height of the top of the static world, baked once by rays straight down on a fine grid, kept per
// cell (0.25 m) as one plane (a height and two slopes). A cell is "flat" (usable) only when every baked sample in it lies
// on that one plane, so a cell with an edge, a step, a kerb, a wall or a crease in it is never used.
//
// Who asks it (only while it is on):
//   - a ray straight down (trav_probe.h rays_from: the feet's ground rays, the stairs rays, the body's down rays): the
//     answer is the plane's height at that point, or "nothing" when the plane is below the ray's end. The map knows
//     the TOP of the world only, so a ray that begins below that top (under a bridge, inside a box) goes to the engine.
//   - the body's ground probe (TravBody::probe, a 0.15 m sphere cast down): answered only when every cell the sphere can
//     touch is on one plane; then the sphere rests on that plane, worked out as the engine does it.
// Everything else (a ray at a slant, an edge, a cell off the map, a different collision mask) goes to the engine.
// NOT in the study: the study says "Find the ground with your own downward probe every tick" and is silent on where
// the answer comes from; the map and its numbers (0.25 m cells, 4 samples a side, 0.5 mm) are mine.
// Not handled: anything that moves or was not in the world when the map was baked (a car, a breakable, a door).
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector2.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <atomic>
#include <cmath>
#include <cstdint>
#include <vector>

namespace trav {
struct GroundMap {
	double x0 = 0.0, z0 = 0.0, cell = 0.25;
	int nx = 0, nz = 0;
	uint32_t mask = 0;
	std::vector<float> h;        // the cell's plane: its height at the cell's low corner (x0 + i cell, z0 + j cell)
	std::vector<float> a, b;     // and its rise per metre along x and along z
	std::vector<uint8_t> flat;   // 1: every sample in the cell on that plane
	// how the questions went, while on (counted, not judged)
	std::atomic<uint64_t> ray_map{ 0 };      // straight-down rays the map answered
	std::atomic<uint64_t> ray_edge{ 0 };     // straight-down rays it could not (edge, off the map, under the top)
	std::atomic<uint64_t> ray_slant{ 0 };    // rays that were not straight down (never the map's)
	std::atomic<uint64_t> sph_map{ 0 };      // ground probes the map answered
	std::atomic<uint64_t> sph_edge{ 0 };     // ground probes it could not
	// check mode (a test only): every question the map answers is asked of the engine too, the engine's answer is the
	// one used (so he moves as with the map off), and how far the two answers were apart is kept. One thread only.
	bool check = false;
	uint64_t chk_n = 0, chk_hit_differs = 0;
	double chk_dy = 0.0, chk_dn = 0.0;       // the largest height and normal difference where both hit
	double chk_dy_at[3] = { 0.0, 0.0, 0.0 };  // where the largest height difference was (x, y, z)
	int chk_kind = 0;                        // 1 ray, 2 probe: the kind of the largest
	double chk_hd_at[3] = { 0.0, 0.0, 0.0 };  // where the last hit / no hit difference was
	int chk_hd_kind = 0;
	inline void compare(int kind, bool mh, const godot::Vector3 &mp, const godot::Vector3 &mn, bool eh, const godot::Vector3 &ep, const godot::Vector3 &en) {
		chk_n++;
		if (mh != eh) {
			chk_hit_differs++;
			chk_hd_at[0] = mh ? mp.x : ep.x;
			chk_hd_at[1] = mh ? mp.y : ep.y;
			chk_hd_at[2] = mh ? mp.z : ep.z;
			chk_hd_kind = kind * 10 + (mh ? 1 : 0);
			return;
		}
		if (!mh) {
			return;
		}
		const double dy = std::fabs((double)mp.y - (double)ep.y);
		if (dy > chk_dy) {
			chk_dy = dy;
			chk_dy_at[0] = ep.x;
			chk_dy_at[1] = ep.y;
			chk_dy_at[2] = ep.z;
			chk_kind = kind;
		}
		const double dn = (mn - en).length();
		if (dn > chk_dn) {
			chk_dn = dn;
		}
	}

	static inline godot::Vector3 normal(double sa, double sb) {
		const double l = std::sqrt(sa * sa + 1.0 + sb * sb);
		return godot::Vector3((float)(-sa / l), (float)(1.0 / l), (float)(-sb / l));
	}
	// the plane under (x, z): false at an edge or off the map
	inline bool at(double x, double z, double &y, double &sa, double &sb) const {
		const double fx = (x - x0) / cell, fz = (z - z0) / cell;
		if (!(fx >= 0.0 && fz >= 0.0)) {
			return false;
		}
		const int i = (int)fx, j = (int)fz;
		if (i >= nx || j >= nz) {
			return false;
		}
		const int k = j * nx + i;
		if (!flat[k]) {
			return false;
		}
		sa = a[k];
		sb = b[k];
		y = h[k] + sa * (x - (x0 + i * cell)) + sb * (z - (z0 + j * cell));
		return true;
	}
	// the same, and every cell within r of (x, z) (the square around a sphere of radius r) on that same plane
	inline bool under_disk(double x, double z, double r, double &y, double &sa, double &sb) const {
		if (!at(x, z, y, sa, sb)) {
			return false;
		}
		const int i0 = (int)std::floor((x - r - x0) / cell), i1 = (int)std::floor((x + r - x0) / cell);
		const int j0 = (int)std::floor((z - r - z0) / cell), j1 = (int)std::floor((z + r - z0) / cell);
		if (i0 < 0 || j0 < 0 || i1 >= nx || j1 >= nz) {
			return false;
		}
		for (int j = j0; j <= j1; j++) {
			for (int i = i0; i <= i1; i++) {
				const int k = j * nx + i;
				if (!flat[k] || std::fabs(a[k] - sa) > 1e-4 || std::fabs(b[k] - sb) > 1e-4) {
					return false;
				}
				const double yc = y + sa * (x0 + i * cell - x) + sb * (z0 + j * cell - z);
				if (std::fabs(h[k] - yc) > 0.0005) {
					return false;
				}
			}
		}
		return true;
	}
	// a ray straight down from `from` to `to`: true when the map knows what it hits (hit, pos, n are then the answer)
	inline bool ray_down(const godot::Vector3 &from, const godot::Vector3 &to, bool &hit, godot::Vector3 &pos, godot::Vector3 &n) const {
		double y, sa, sb;
		if (!at(from.x, from.z, y, sa, sb)) {
			return false;
		}
		const double top = from.y, end = to.y;
		if (y > top - 0.0001 || std::fabs(y - end) < 0.0001) {
			return false;      // (it begins under the top, or the plane is right at its end: the engine's call)
		}
		if (y < end) {
			hit = false;
			return true;
		}
		hit = true;
		pos = godot::Vector3(from.x, (float)y, from.z);
		n = normal(sa, sb);
		return true;
	}
};
// the map in use, or null (the default: every question goes to the engine)
extern GroundMap *g_ground;
} // namespace trav

using namespace godot;

// The test's handle on the map: bake it over a rectangle of the world, turn it on or off, read the counts.
class TravGroundMap : public RefCounted {
	GDCLASS(TravGroundMap, RefCounted)

protected:
	static void _bind_methods();

public:
	// rays straight down from `top` to `bottom` every cell / sub metres over the rectangle from .. from + size (x, z) on
	// `mask`, in the world of `in_world`, inside a physics step. What it found: cells, flat cells, samples hit, ms.
	Dictionary bake(Node3D *in_world, const Vector2 &from, const Vector2 &size, double cell, int sub, double top, double bottom, int mask);
	void set_on(bool on);
	Dictionary stats() const;
	void reset_stats();
	void set_check(bool on);
};
