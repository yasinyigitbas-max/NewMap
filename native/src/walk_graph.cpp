// The walk lines for any system (walk_graph.h). Graph::build is pc::Crowd::build's graph (the crowd's own cell grid and
// signal clock left out), at is Crowd::at, nearest is Crowd::nearest_walk, pavement_near is CityCrowd::pavement_near,
// map_lines is CityCrowd::map_lines: moved unchanged (ped_crowd.cpp, city_crowd.cpp, 1 Dec 2026).
#include "walk_graph.h"
#include "street_build.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>

#include <algorithm>
#include <cmath>

using namespace godot;

namespace walkg {

static inline float clampf(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }

bool Graph::build(const sg::StreetData &d) {
	ok = false;
	node_xz = d.walk_node; pts = d.walk_pts;
	const int nn = (int)node_xz.size() / 2, ns = (int)d.walk_seg.size() / 8, np = (int)pts.size() / 3;
	if (nn <= 0 || ns <= 0 || (int)d.walk_seg_f.size() < ns * 2 || ns > 32000) { segs.clear(); return false; }
	segs.assign(ns, Seg()); pts_s.assign(np, 0.0f); node_segs.assign(nn, std::vector<int32_t>());
	for (int k = 0; k < ns; k++) {
		const int32_t *q = &d.walk_seg[(size_t)k * 8];
		Seg &S = segs[k];
		S.a = q[0]; S.b = q[1]; S.kind = q[2] ? 1 : 0; S.zone = std::min(std::max(q[3], 0), 4); S.node = q[4]; S.phase = q[5]; S.p0 = q[6]; S.np = q[7];
		S.hw = clampf(d.walk_seg_f[(size_t)k * 2 + 1], 0.5f, 3.0f);
		if (S.np < 2 || S.p0 < 0 || S.p0 + S.np > np || S.a < 0 || S.b < 0 || S.a >= nn || S.b >= nn) { S.np = 0; continue; }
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
		node_segs[S.a].push_back(k); node_segs[S.b].push_back(k);
	}
	// a crossing's line runs from the middle of one pavement to the middle of the other: the kerb at each end is that
	// pavement's half width away (the usable half width + the quarter metre kept clear of the kerb)
	for (Seg &S : segs) {
		if (S.np < 2 || S.kind != 1) continue;
		for (int end = 0; end < 2; end++) {
			// the kerb it leaves from belongs to the pavement that runs ACROSS it (along the street it crosses): of the
			// pavements meeting at its end, the one most square to it (two pavements of different width meet at a corner)
			const int node = end ? S.b : S.a;
			const float *C = &pts[(size_t)(S.p0 + (end ? S.np - 2 : 0)) * 3];
			float cx = C[3] - C[0], cz = C[5] - C[2];
			const float cl = std::sqrt(cx * cx + cz * cz);
			if (cl > 1.0e-5f) { cx /= cl; cz /= cl; }
			float hwm = 0.75f, best = 2.0f;
			for (int k : node_segs[node]) {
				const Seg &P = segs[k];
				if (P.np < 2 || P.kind != 0) continue;
				const float *Q = &pts[(size_t)(P.p0 + (P.a == node ? 0 : P.np - 2)) * 3];
				float qx = Q[3] - Q[0], qz = Q[5] - Q[2];
				const float ql = std::sqrt(qx * qx + qz * qz);
				if (ql < 1.0e-5f) continue;
				const float along = std::fabs((qx * cx + qz * cz) / ql);
				if (along < best) { best = along; hwm = P.hw; }
			}
			(end ? S.kb : S.ka) = clampf(hwm + 0.25f, 0.6f, std::min(3.3f, S.len * 0.3f));
		}
	}
	ok = true;
	return true;
}

void Graph::at(const Seg &S, float p_u, float p_ls, int &r_hint, float &r_x, float &r_y, float &r_z, float &r_tx, float &r_tz) const {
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

int Graph::nearest(float p_x, float p_z, float max_d, float &r_u, float &r_d, float &r_px, float &r_pz, float &r_py) const {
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

// ---- the shared graph
static Graph shared;
static bool tried = false;

bool load(const String &p_streets) {
	if (tried) return shared.ok;
	tried = true;
	const PackedByteArray sb = FileAccess::get_file_as_bytes(p_streets);
	sg::StreetData d;
	if (sb.size() < 16 || !d.load(sb.ptr(), (size_t)sb.size())) return false;
	return shared.build(d);
}

bool loaded() { return shared.ok; }
const Graph &graph() { return shared; }

Dictionary pavement_near(const Vector3 &p_at, double p_max_d) {
	Dictionary d; d["ok"] = false;
	if (!shared.ok) return d;
	float su = 0, dd = 0, ax = 0, az = 0, ay = 0;
	const int k = shared.nearest(p_at.x, p_at.z, (float)p_max_d, su, dd, ax, az, ay);
	if (k < 0) return d;
	int h = 0; float x, y, z, tx, tz;
	shared.at(shared.segs[k], su, 0.0f, h, x, y, z, tx, tz);
	d["ok"] = true; d["at"] = Vector3(x, y, z); d["yaw"] = std::atan2(tx, tz);
	d["half_width"] = shared.segs[k].hw;
	d["side"] = Vector3(tz, 0, -tx);   // (left of the way it runs; which side the road is on is the caller's to try)
	return d;
}

bool usable_pavement(int p_seg) {
	return shared.ok && p_seg >= 0 && p_seg < (int)shared.segs.size() && shared.segs[p_seg].np >= 2 && shared.segs[p_seg].kind == 0;
}

PackedVector2Array map_lines(int p_kind) {
	PackedVector2Array out;
	for (size_t k = 0; k < shared.segs.size(); k++) {
		const Seg &S = shared.segs[k];
		// (a line with no points to walk: the crowd's own map_lines read past its start there, points of another line)
		if (S.kind != p_kind || S.np < 2) continue;
		const int m = std::max(1, (int)(S.len / 6.0f));
		int h = 0; float x, y, z, tx, tz, px = 0, pz = 0;
		for (int q = 0; q <= m; q++) {
			shared.at(S, S.len * (float)q / (float)m, 0.0f, h, x, y, z, tx, tz);
			if (q > 0) { out.push_back(Vector2(px, pz)); out.push_back(Vector2(x, z)); }
			px = x; pz = z;
		}
	}
	return out;
}

PackedVector3Array walk_points(double p_step) {
	PackedVector3Array out;
	const float step = std::max((float)p_step, 0.25f);
	for (size_t k = 0; k < shared.segs.size(); k++) {
		const Seg &S = shared.segs[k];
		if (S.np < 2) continue;   // (the crowd's own read past such a line's start: points of another line)
		const int m = std::max(1, (int)(S.len / step));
		int h = 0; float x, y, z, tx, tz;
		for (int q = 0; q <= m; q++) { shared.at(S, S.len * (float)q / (float)m, 0.0f, h, x, y, z, tx, tz); out.push_back(Vector3(x, y, z)); }
	}
	return out;
}

Dictionary walk_points_across(double p_step, double p_across, double p_margin) {
	PackedVector3Array out; PackedByteArray kinds;
	const float step = std::max((float)p_step, 0.25f), across = std::max((float)p_across, 0.1f);
	for (size_t k = 0; k < shared.segs.size(); k++) {
		const Seg &S = shared.segs[k];
		if (S.np < 2) continue;
		const float half = std::max(S.hw - (float)p_margin, 0.0f);
		const int m = std::max(1, (int)(S.len / step)), na = std::max(1, (int)std::ceil(2.0f * half / across));
		int h = 0; float x, y, z, tx, tz;
		for (int q = 0; q <= m; q++)
			for (int a = 0; a <= na; a++) {
				shared.at(S, S.len * (float)q / (float)m, -half + 2.0f * half * (float)a / (float)na, h, x, y, z, tx, tz);
				out.push_back(Vector3(x, y, z)); kinds.push_back((uint8_t)(S.kind == 1 ? 1 : 0));
			}
	}
	Dictionary d; d["points"] = out; d["kinds"] = kinds;
	return d;
}

} // namespace walkg

void WalkGraph::_bind_methods() {
	ClassDB::bind_static_method("WalkGraph", D_METHOD("pavement_near", "at", "max_distance"), &WalkGraph::pavement_near);
	ClassDB::bind_static_method("WalkGraph", D_METHOD("map_lines", "kind"), &WalkGraph::map_lines);
	ClassDB::bind_static_method("WalkGraph", D_METHOD("walk_points", "step"), &WalkGraph::walk_points);
	ClassDB::bind_static_method("WalkGraph", D_METHOD("walk_points_across", "step", "across", "margin"), &WalkGraph::walk_points_across);
}
