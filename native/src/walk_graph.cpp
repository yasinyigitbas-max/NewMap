// The walk lines for any system (walk_graph.h). load is pc::Crowd::build's reading of the segments, nearest is
// Crowd::nearest_walk, at is Crowd::at, pavement_near is CityCrowd::pavement_near: moved unchanged (ped_crowd.cpp,
// city_crowd.cpp, 1 Dec 2026).
#include "walk_graph.h"
#include "street_build.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

using namespace godot;

namespace walkg {

struct Seg {
	int32_t kind = 0, p0 = 0, np = 0;
	float hw = 0.75f, len = 0.0f, mx = 0.0f, mz = 0.0f;
};

static std::vector<float> pts;      // 3 per point
static std::vector<float> pts_s;    // each point's distance along its line
static std::vector<Seg> segs;
static bool tried = false, ok = false;

static inline float clampf(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }

// the point p_u metres along line S, p_ls to its left, and the way it runs there (Crowd::at)
static void at(const Seg &S, float p_u, float p_ls, int &r_hint, float &r_x, float &r_y, float &r_z, float &r_tx, float &r_tz) {
	const float *P = &pts[(size_t)S.p0 * 3];
	const float *D = &pts_s[S.p0];
	int k = std::min(std::max(r_hint, 0), S.np - 2);
	while (k < S.np - 2 && p_u > D[k + 1]) k++;
	while (k > 0 && p_u < D[k]) k--;
	r_hint = k;
	const float ax = P[k * 3], ay = P[k * 3 + 1], az = P[k * 3 + 2], bx_ = P[k * 3 + 3], by = P[k * 3 + 4], bz_ = P[k * 3 + 5];
	float tx_ = bx_ - ax, tz_ = bz_ - az;
	const float tl = std::sqrt(tx_ * tx_ + tz_ * tz_);
	if (tl > 1.0e-5f) { tx_ /= tl; tz_ /= tl; } else { tx_ = 0.0f; tz_ = 1.0f; }
	const float w = p_u - D[k];   // (may run past either end: the line goes on straight there)
	const float l = D[k + 1] - D[k];
	const float f = l > 1.0e-5f ? clampf(w / l, 0.0f, 1.0f) : 0.0f;
	r_x = ax + tx_ * w + tz_ * p_ls; r_z = az + tz_ * w - tx_ * p_ls; r_y = ay + (by - ay) * f;
	r_tx = tx_; r_tz = tz_;
}

bool load(const String &p_streets) {
	if (tried) return ok;
	tried = true;
	const PackedByteArray sb = FileAccess::get_file_as_bytes(p_streets);
	sg::StreetData d;
	if (sb.size() < 16 || !d.load(sb.ptr(), (size_t)sb.size())) return false;
	pts = d.walk_pts;
	const int nn = (int)d.walk_node.size() / 2, ns = (int)d.walk_seg.size() / 8, np = (int)pts.size() / 3;
	if (nn <= 0 || ns <= 0 || (int)d.walk_seg_f.size() < ns * 2 || ns > 32000) { pts.clear(); return false; }
	segs.assign(ns, Seg()); pts_s.assign(np, 0.0f);
	for (int k = 0; k < ns; k++) {
		const int32_t *q = &d.walk_seg[(size_t)k * 8];
		Seg &S = segs[k];
		S.kind = q[2] ? 1 : 0; S.p0 = q[6]; S.np = q[7];
		S.hw = clampf(d.walk_seg_f[(size_t)k * 2 + 1], 0.5f, 3.0f);
		if (S.np < 2 || S.p0 < 0 || S.p0 + S.np > np || q[0] < 0 || q[1] < 0 || q[0] >= nn || q[1] >= nn) { S.np = 0; continue; }
		float acc = 0.0f;
		for (int p = 1; p < S.np; p++) {
			const float *a = &pts[(size_t)(S.p0 + p - 1) * 3], *b = a + 3;
			acc += std::sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[2] - a[2]) * (b[2] - a[2]));
			pts_s[S.p0 + p] = acc;
		}
		S.len = acc;
		if (S.len < 0.6f) { S.np = 0; continue; }
		int h = 0; float yy, tx_, tz_;
		at(S, S.len * 0.5f, 0.0f, h, S.mx, yy, S.mz, tx_, tz_);
	}
	ok = true;
	return true;
}

bool loaded() { return ok; }

// the nearest pavement line (crossings left out) within max_d (Crowd::nearest_walk)
static int nearest(float p_x, float p_z, float max_d, float &r_u, float &r_d, float &r_px, float &r_pz, float &r_py) {
	int best = -1;
	float bd = max_d * max_d;
	for (int k = 0; k < (int)segs.size(); k++) {
		const Seg &S = segs[k];
		if (S.np < 2 || S.kind != 0) continue;
		const float mx_ = S.mx - p_x, mz_ = S.mz - p_z, reach = S.len * 0.5f + max_d + 20.0f;   // (a bent pavement's middle is not on its chord)
		if (mx_ * mx_ + mz_ * mz_ > reach * reach) continue;
		const float *P = &pts[(size_t)S.p0 * 3];
		for (int q = 0; q + 1 < S.np; q++) {
			const float ax = P[q * 3], az = P[q * 3 + 2], dx = P[q * 3 + 3] - ax, dz = P[q * 3 + 5] - az, l2 = dx * dx + dz * dz;
			if (l2 < 1.0e-8f) continue;
			const float t = clampf(((p_x - ax) * dx + (p_z - az) * dz) / l2, 0.0f, 1.0f);
			const float ex = p_x - (ax + dx * t), ez = p_z - (az + dz * t), e2 = ex * ex + ez * ez;
			if (e2 < bd) {
				bd = e2; best = k;
				r_u = pts_s[S.p0 + q] + t * std::sqrt(l2); r_px = ax + dx * t; r_pz = az + dz * t; r_py = P[q * 3 + 1] + (P[q * 3 + 4] - P[q * 3 + 1]) * t;
			}
		}
	}
	r_d = best >= 0 ? std::sqrt(bd) : max_d;
	return best;
}

Dictionary pavement_near(const Vector3 &p_at, double p_max_d) {
	Dictionary d; d["ok"] = false;
	if (!ok) return d;
	float su = 0, dd = 0, ax = 0, az = 0, ay = 0;
	const int k = nearest(p_at.x, p_at.z, (float)p_max_d, su, dd, ax, az, ay);
	if (k < 0) return d;
	int h = 0; float x, y, z, tx, tz;
	at(segs[k], su, 0.0f, h, x, y, z, tx, tz);
	d["ok"] = true; d["at"] = Vector3(x, y, z); d["yaw"] = std::atan2(tx, tz);
	d["half_width"] = segs[k].hw;
	d["side"] = Vector3(tz, 0, -tx);   // (left of the way it runs; which side the road is on is the caller's to try)
	return d;
}

bool usable_pavement(int p_seg) {
	return ok && p_seg >= 0 && p_seg < (int)segs.size() && segs[p_seg].np >= 2 && segs[p_seg].kind == 0;
}

PackedVector2Array map_lines(int p_kind) {
	PackedVector2Array out;
	for (size_t k = 0; k < segs.size(); k++) {
		const Seg &S = segs[k];
		// (a line with no points to walk: the crowd's own map_lines read past its start there, points of another line)
		if (S.kind != p_kind || S.np < 2) continue;
		const int m = std::max(1, (int)(S.len / 6.0f));
		int h = 0; float x, y, z, tx, tz, px = 0, pz = 0;
		for (int q = 0; q <= m; q++) {
			at(S, S.len * (float)q / (float)m, 0.0f, h, x, y, z, tx, tz);
			if (q > 0) { out.push_back(Vector2(px, pz)); out.push_back(Vector2(x, z)); }
			px = x; pz = z;
		}
	}
	return out;
}

} // namespace walkg

void WalkGraph::_bind_methods() {
	ClassDB::bind_static_method("WalkGraph", D_METHOD("pavement_near", "at", "max_distance"), &WalkGraph::pavement_near);
	ClassDB::bind_static_method("WalkGraph", D_METHOD("map_lines", "kind"), &WalkGraph::map_lines);
}
