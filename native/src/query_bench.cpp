#include "query_bench.h"
#include "trav_probe.h"

#include <godot_cpp/classes/capsule_shape3d.hpp>
#include <godot_cpp/classes/collision_object3d.hpp>
#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/physics_shape_query_parameters3d.hpp>
#include <godot_cpp/classes/sphere_shape3d.hpp>
#include <godot_cpp/classes/time.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/typed_array.hpp>

#include <cmath>

void QueryBench::_bind_methods() {
	ClassDB::bind_method(D_METHOD("run", "body", "n"), &QueryBench::run);
}

Dictionary QueryBench::run(Node *p_body, int p_n) {
	Dictionary out;
	CollisionObject3D *b = Object::cast_to<CollisionObject3D>(p_body);
	if (b == nullptr || !b->is_inside_tree() || !b->get_world_3d().is_valid()) {
		out["error"] = "no body in a world";
		return out;
	}
	PhysicsDirectSpaceState3D *space = b->get_world_3d()->get_direct_space_state();
	if (space == nullptr) {
		out["error"] = "no space state (not in a physics step?)";
		return out;
	}
	const int n = p_n < 10 ? 10 : p_n;
	const Vector3 at = b->get_global_position();
	const Vector3 up(0, 1, 0);
	const uint32_t mask = 1 | 16;
	TypedArray<RID> ex;
	ex.append(b->get_rid());
	Time *tm = Time::get_singleton();
	auto place = [&](int i) { return at + Vector3(0.3f * std::cos(i * 0.7f), 0.0f, 0.3f * std::sin(i * 0.7f)); };
	volatile double sink = 0.0;
	// each kind run twice; the second count is kept (the first warms what it touches)
	auto time_it = [&](const char *name, auto &&fn) {
		double us = 0.0;
		for (int pass = 0; pass < 2; pass++) {
			const uint64_t t0 = tm->get_ticks_usec();
			for (int i = 0; i < n; i++) {
				fn(i);
			}
			us = (double)(tm->get_ticks_usec() - t0) / (double)n;
		}
		out[name] = us;
	};
	// a ray, made afresh each time and its answer handed back as a Dictionary (how most of the movement asks)
	time_it("ray_new_query", [&](int i) {
		const Vector3 p = place(i);
		Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(p + up, p - up, mask, ex);
		const Dictionary h = space->intersect_ray(q);
		sink = sink + (double)h.size();
	});
	// the same ray, one query object kept and moved
	Ref<PhysicsRayQueryParameters3D> rq = PhysicsRayQueryParameters3D::create(at + up, at - up, mask, ex);
	time_it("ray_kept_query", [&](int i) {
		const Vector3 p = place(i);
		rq->set_from(p + up);
		rq->set_to(p - up);
		const Dictionary h = space->intersect_ray(rq);
		sink = sink + (double)h.size();
	});
	// the movement's own ray (trav_probe.h: one query per thread, the engine's batched rays where it has them)
	time_it("ray_movement", [&](int i) {
		const Vector3 p = place(i);
		const trav::Hit h = TRAV_HIT_FROM(b, p + up, p - up);
		sink = sink + (h.hit ? 1.0 : 0.0);
	});
	// a sphere cast down (the kind of the ground probe), and the contact under a sphere
	Ref<SphereShape3D> sph;
	sph.instantiate();
	sph->set_radius(0.15f);
	Ref<PhysicsShapeQueryParameters3D> sq;
	sq.instantiate();
	sq->set_shape(sph);
	sq->set_collision_mask(mask);
	sq->set_exclude(ex);
	time_it("sphere_cast", [&](int i) {
		const Vector3 p = place(i);
		sq->set_transform(Transform3D(Basis(), p + up * 0.6f));
		sq->set_motion(Vector3(0, -1.0f, 0));
		const PackedFloat32Array f = space->cast_motion(sq);
		sink = sink + (f.size() > 0 ? (double)f[0] : 0.0);
	});
	time_it("sphere_rest_info", [&](int i) {
		const Vector3 p = place(i);
		sq->set_transform(Transform3D(Basis(), p + up * 0.1f));
		sq->set_motion(Vector3());
		const Dictionary r = space->get_rest_info(sq);
		sink = sink + (double)r.size();
	});
	// a standing capsule's overlap (the kind of the narrow / squeeze / can-stand checks)
	Ref<CapsuleShape3D> cap;
	cap.instantiate();
	cap->set_radius(0.25f);
	cap->set_height(1.8f);
	Ref<PhysicsShapeQueryParameters3D> cq;
	cq.instantiate();
	cq->set_shape(cap);
	cq->set_collision_mask(mask);
	cq->set_exclude(ex);
	time_it("capsule_overlap", [&](int i) {
		const Vector3 p = place(i);
		cq->set_transform(Transform3D(Basis(), p + up * 0.95f));
		const TypedArray<Dictionary> r = space->intersect_shape(cq, 1);
		sink = sink + (double)r.size();
	});
	// the movement body's own ground probe, called by name (TravBody probe), as it runs every step
	if (b->has_method("probe")) {
		time_it("movement_ground_probe", [&](int i) {
			const Dictionary g = b->call("probe", place(i));
			sink = sink + (double)g.size();
		});
	}
	// a value of the body read by name (how much of the movement's glue reads its body)
	time_it("read_by_name", [&](int i) {
		const Vector3 v = b->get("velocity");
		sink = sink + (double)v.x + (double)i;
	});
	// a height read from a ground map made ahead of time (512 x 512 heights, 0.25 m apart, a smooth blend of four)
	{
		static PackedFloat32Array hm;
		const int W = 512;
		if (hm.size() != W * W) {
			hm.resize(W * W);
			float *w = hm.ptrw();
			for (int k = 0; k < W * W; k++) {
				w[k] = 0.1f * std::sin(k * 0.013f) + 0.05f * std::cos(k * 0.0007f);
			}
		}
		const float *h = hm.ptr();
		time_it("ground_map_read", [&](int i) {
			const Vector3 p = place(i);
			const float gx = std::fmod(std::fabs(p.x) * 4.0f, (float)(W - 2));
			const float gz = std::fmod(std::fabs(p.z) * 4.0f, (float)(W - 2));
			const int ix = (int)gx, iz = (int)gz;
			const float fx = gx - ix, fz = gz - iz;
			const float a = h[iz * W + ix], c = h[iz * W + ix + 1], d = h[(iz + 1) * W + ix], e = h[(iz + 1) * W + ix + 1];
			sink = sink + (double)((a * (1 - fx) + c * fx) * (1 - fz) + (d * (1 - fx) + e * fx) * fz);
		});
	}
	out["n"] = n;
	out["sink"] = (double)sink;
	return out;
}
