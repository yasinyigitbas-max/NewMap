#include "trav_ground_map.h"

#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/time.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/core/class_db.hpp>

namespace trav {
GroundMap *g_ground = nullptr;
static GroundMap *g_baked = nullptr;      // the last map baked (kept for the process: a trial, one map)
} // namespace trav

void TravGroundMap::_bind_methods() {
	ClassDB::bind_method(D_METHOD("bake", "in_world", "from", "size", "cell", "sub", "top", "bottom", "mask"), &TravGroundMap::bake);
	ClassDB::bind_method(D_METHOD("set_on", "on"), &TravGroundMap::set_on);
	ClassDB::bind_method(D_METHOD("stats"), &TravGroundMap::stats);
	ClassDB::bind_method(D_METHOD("reset_stats"), &TravGroundMap::reset_stats);
	ClassDB::bind_method(D_METHOD("set_check", "on"), &TravGroundMap::set_check);
}

Dictionary TravGroundMap::bake(Node3D *in_world, const Vector2 &from, const Vector2 &size, double cell, int sub, double top, double bottom, int mask) {
	Dictionary out;
	if (in_world == nullptr || !in_world->is_inside_tree() || !in_world->get_world_3d().is_valid()) {
		out["error"] = "no node in a world";
		return out;
	}
	PhysicsDirectSpaceState3D *s = in_world->get_world_3d()->get_direct_space_state();
	if (s == nullptr) {
		out["error"] = "no space state (not in a physics step?)";
		return out;
	}
	if (cell < 0.01 || sub < 1) {
		out["error"] = "cell or sub too small";
		return out;
	}
	const uint64_t t0 = Time::get_singleton()->get_ticks_usec();
	const int nx = (int)std::ceil(size.x / cell), nz = (int)std::ceil(size.y / cell);
	const int fx = nx * sub + 1, fz = nz * sub + 1;
	const double step = cell / sub;
	std::vector<float> ys((size_t)fx * fz, 0.0f);
	std::vector<uint8_t> got((size_t)fx * fz, 0);
	// the movement's own kind of ray: bodies, no areas, back faces hit, not from inside (trav_probe.h ray_from)
	Ref<PhysicsRayQueryParameters3D> q;
	q.instantiate();
	q->set_collision_mask((uint32_t)mask);
	int hits = 0;
	for (int j = 0; j < fz; j++) {
		for (int i = 0; i < fx; i++) {
			const double x = from.x + i * step, z = from.y + j * step;
			q->set_from(Vector3((float)x, (float)top, (float)z));
			q->set_to(Vector3((float)x, (float)bottom, (float)z));
			const Dictionary r = s->intersect_ray(q);
			if (!r.is_empty()) {
				ys[(size_t)j * fx + i] = ((Vector3)r["position"]).y;
				got[(size_t)j * fx + i] = 1;
				hits++;
			}
		}
	}
	trav::GroundMap *m = new trav::GroundMap();
	m->x0 = from.x;
	m->z0 = from.y;
	m->cell = cell;
	m->nx = nx;
	m->nz = nz;
	m->mask = (uint32_t)mask;
	m->h.assign((size_t)nx * nz, 0.0f);
	m->a.assign((size_t)nx * nz, 0.0f);
	m->b.assign((size_t)nx * nz, 0.0f);
	m->flat.assign((size_t)nx * nz, 0);
	int flat = 0, empty = 0;
	for (int j = 0; j < nz; j++) {
		for (int i = 0; i < nx; i++) {
			const int k = j * nx + i;
			const size_t c00 = (size_t)(j * sub) * fx + i * sub;
			const size_t c10 = c00 + sub;
			const size_t c01 = c00 + (size_t)sub * fx;
			bool ok = got[c00] && got[c10] && got[c01];
			if (!got[c00] && !got[c10] && !got[c01]) {
				empty++;
			}
			const double h0 = ys[c00];
			const double sa = ok ? (ys[c10] - h0) / cell : 0.0;
			const double sb = ok ? (ys[c01] - h0) / cell : 0.0;
			for (int v = 0; ok && v <= sub; v++) {
				for (int u = 0; ok && u <= sub; u++) {
					const size_t c = c00 + (size_t)v * fx + u;
					ok = got[c] && std::fabs(ys[c] - (h0 + sa * u * step + sb * v * step)) <= 0.0005;
				}
			}
			m->h[k] = (float)h0;
			m->a[k] = (float)sa;
			m->b[k] = (float)sb;
			m->flat[k] = ok ? 1 : 0;
			flat += ok ? 1 : 0;
		}
	}
	trav::GroundMap *old = trav::g_baked;
	const bool was_on = trav::g_ground != nullptr;
	trav::g_ground = nullptr;
	trav::g_baked = m;
	delete old;
	if (was_on) {
		trav::g_ground = m;
	}
	out["cells"] = nx * nz;
	out["flat_cells"] = flat;
	out["empty_cells"] = empty;
	out["samples"] = fx * fz;
	out["samples_hit"] = hits;
	out["ms"] = (double)(Time::get_singleton()->get_ticks_usec() - t0) / 1000.0;
	return out;
}

void TravGroundMap::set_on(bool on) {
	trav::g_ground = on ? trav::g_baked : nullptr;
}

Dictionary TravGroundMap::stats() const {
	Dictionary d;
	const trav::GroundMap *m = trav::g_baked;
	if (m == nullptr) {
		return d;
	}
	d["on"] = trav::g_ground != nullptr;
	d["ray_map"] = (int64_t)m->ray_map.load();
	d["ray_edge"] = (int64_t)m->ray_edge.load();
	d["ray_slant"] = (int64_t)m->ray_slant.load();
	d["probe_map"] = (int64_t)m->sph_map.load();
	d["probe_edge"] = (int64_t)m->sph_edge.load();
	if (m->check) {
		d["check_answers"] = (int64_t)m->chk_n;
		d["check_hit_differs"] = (int64_t)m->chk_hit_differs;
		d["check_height_mm"] = m->chk_dy * 1000.0;
		d["check_normal"] = m->chk_dn;
		d["check_where"] = Vector3((float)m->chk_dy_at[0], (float)m->chk_dy_at[1], (float)m->chk_dy_at[2]);
		d["check_kind"] = m->chk_kind == 1 ? "ray" : (m->chk_kind == 2 ? "probe" : "");
		d["check_hit_differs_where"] = Vector3((float)m->chk_hd_at[0], (float)m->chk_hd_at[1], (float)m->chk_hd_at[2]);
		d["check_hit_differs_kind"] = m->chk_hd_kind;
	}
	return d;
}

void TravGroundMap::set_check(bool on) {
	if (trav::g_baked != nullptr) {
		trav::g_baked->check = on;
	}
}

void TravGroundMap::reset_stats() {
	trav::GroundMap *m = trav::g_baked;
	if (m == nullptr) {
		return;
	}
	m->ray_map = 0;
	m->ray_edge = 0;
	m->ray_slant = 0;
	m->sph_map = 0;
	m->sph_edge = 0;
	m->chk_n = 0;
	m->chk_hit_differs = 0;
	m->chk_dy = 0.0;
	m->chk_dn = 0.0;
	m->chk_kind = 0;
	m->chk_hd_kind = 0;
}
