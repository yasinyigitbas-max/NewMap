// A car's crash parts (28 Nov 2026, Yasin: "what do we need to do to get GTA 4 level cars ... go ahead"): the bonnet, the
// boot lid and the two bumpers of a model rebuilt by tools/vehicles_doors (zh_build.py tags them by their source objects,
// cut_doors.py lifts them out of the CityCar body and writes each about its pivot). Traffic keeps drawing the whole body.
//  - ON: on its pivot, unturned (it looks as the whole body did).
//  - LOOSE: worn by blows near it below LOOSE_HP. It swings on a spring about its pivot: a bonnet flaps up as the car goes
//    faster, a boot lid bounces, a bumper hangs from its left end; braking and bumps shake them.
//  - OFF: worn through (or one very hard blow): a body of its own, thrown off with the car's speed and the blow, that
//    falls, tumbles and is gone after PART_LIFE seconds. Its place on the car is empty.
// Dents (car_paint.gdshader dent_*) are in the body's frame; each part's and door's own material gets them moved into
// its pivot frame, so a dent across a part shows on it too.
#include "city_car.h"

#include <godot_cpp/classes/box_shape3d.hpp>
#include <godot_cpp/classes/collision_shape3d.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/rigid_body3d.hpp>
#include <godot_cpp/classes/scene_tree.hpp>
#include <godot_cpp/classes/scene_tree_timer.hpp>

#include <algorithm>
#include <cmath>

namespace godot {

namespace {
const float LOOSE_HP = 0.55f;   // worn below this: loose
const float REACH = 0.7f;       // a blow wears the parts within this of where it came in (m, body frame)
const float WEAR = 0.075f;      // health a blow of 1 m/s takes off a part it lands on
const float TEAR = 17.0f;       // a blow this hard (m/s) tears a part it lands on straight off
const double PART_LIFE = 40.0;  // seconds a part that came off lies about
float box_dist(const Vector3 &p, const Vector3 &lo, const Vector3 &hi, const Vector3 &ldir) {
	Vector3 d;
	for (int k = 0; k < 3; k++) d[k] = std::max(std::max(lo[k] - p[k], 0.0f), p[k] - hi[k]);
	d.y *= 0.4f;   // (the blow's point sits at the hull's middle height; a bumper takes a front or back blow at any height)
	// (the blow is known by its direction only: its point is the middle of that face of the hull. Along the face it may have
	// come in anywhere: a side blow along the length - a van's door is well ahead of its middle - a front blow across)
	if (std::fabs(ldir.x) > std::fabs(ldir.z)) d.z *= 0.35f; else d.x *= 0.35f;
	return d.length();
}
}

int CityCar::door_part(int p_door) const {
	for (int i = 0; i < (int)parts.size(); i++) if (parts[i].door == p_door) return i;
	return -1;
}

void CityCar::fit_parts(const Ref<Mesh> &p_body, const String &p_base) {
	for (Part &p : parts) if (p.vis && p.door < 0) { p.vis->queue_free(); p.vis = nullptr; }   // (a door's node is the car's)
	parts.clear();
	// (29 Nov) the two front doors are crash parts too: loose they swing out (more in a turn and with speed), off they fall
	for (int i = 0; i < 2 && real_doors; i++) {
		if (!door_vis[i] || door_vis[i]->get_mesh().is_null()) continue;
		Part p;
		p.name = i == 0 ? "door_l" : "door_r"; p.door = i;
		p.vis = door_vis[i]; p.mat = mat_door[i];
		p.pivot = door_pivot[i]; p.axis = Vector3(0, 1, 0);
		p.sgn = i == 0 ? -1.0f : 1.0f;   // (as door_pose: the driver's door opens by a turn of minus about +y)
		p.top = door_max_a[i];
		const AABB ab = door_vis[i]->get_mesh()->get_aabb();
		p.lo = door_pivot[i] + ab.position; p.hi = door_pivot[i] + ab.position + ab.size;
		parts.push_back(p);
	}
	if (p_body.is_null() || !p_body->has_meta("parts")) return;
	ResourceLoader *rl = ResourceLoader::get_singleton();
	const Dictionary pd = p_body->get_meta("parts");
	const Array names = pd.keys();
	for (int i = 0; i < names.size(); i++) {
		const String nm = names[i];
		const String path = p_base + String("_q_part_") + nm + String(".res");
		if (!rl->exists(path)) continue;
		const Ref<Mesh> m = rl->load(path);
		if (m.is_null()) continue;
		const Dictionary d = pd[nm];
		Part p;
		p.name = nm;
		p.pivot = d.get("pivot", Vector3()); p.axis = d.get("axis", Vector3(1, 0, 0));
		p.lo = d.get("lo", Vector3()); p.hi = d.get("hi", Vector3());
		// which way opens it: the bonnet's free edge is ahead of its hinge (+z), lifting it is a turn of minus about +x; the
		// boot lid's is behind (-z): plus; a bumper hangs from its left end (+x), its right end drops: plus about +z
		p.sgn = nm == String("hood") ? -1.0f : 1.0f;
		p.vis = memnew(MeshInstance3D);
		p.vis->set_name(String("Part_") + nm);
		p.vis->set_mesh(m);
		if (mat.is_valid()) { p.mat = mat->duplicate(); p.vis->set_material_override(p.mat); }
		add_child(p.vis);
		parts.push_back(p);
		part_pose(parts.back());
	}
	upload_dents();
}

void CityCar::part_pose(Part &p) {
	if (!p.vis) return;
	if (p.door >= 0) { door_pose(); return; }   // (a door: its opening and its looseness, together)
	p.vis->set_transform(Transform3D(Basis(p.axis.normalized(), p.sgn * p.ang), p.pivot));
	p.vis->set_visible(p.state < 2);
}

void CityCar::parts_hit(const Vector3 &p_at, const Vector3 &p_dir, float p_sev) {
	const Vector3 ldir = get_global_transform().basis.inverse().xform(p_dir);
	for (int i = 0; i < (int)parts.size(); i++) {
		Part &p = parts[i];
		if (p.state >= 2) continue;
		const float d = box_dist(p_at, p.lo, p.hi, ldir);
		if (d > REACH) continue;
		const float near = 1.0f - 0.5f * d / REACH;   // (the blow's point is the hull's middle: half the wear at the reach's edge)
		p.hp -= p_sev * WEAR * near;
		if (p.hp <= 0.0f || (p_sev >= TEAR && near > 0.6f)) { part_off(i, p_dir * (p_sev * 0.25f)); continue; }
		if (p.hp < LOOSE_HP && p.state == 0) { p.state = 1; p.vel += 3.0f + p_sev * 0.2f; }   // (it springs open as it comes loose)
		else if (p.state == 1) p.vel += p_sev * 0.25f;
	}
}

// the loose ones swing: a spring to where it hangs (a bonnet: further up the faster the car goes), damped; braking, speeding
// up and bumps drive it
void CityCar::parts_step(double p_delta) {
	if (parts.empty()) return;
	const float dt = (float)std::min(p_delta, 0.05);
	const Vector3 v = get_linear_velocity();
	const float ay = dt > 0.0f ? (v.y - parts_vy) / dt : 0.0f;
	parts_vy = v.y;
	const float sp = std::fabs(car.speed);
	for (Part &p : parts) {
		if (p.state != 1) continue;
		if (p.door >= 0) {
			// a loose door hangs a little open and swings: out in a turn away from its side, out as the car speeds up
			// (it trails), shut as it brakes; at speed swung right out it tears off
			if (dr_state != DR_NONE && dr_state != DR_SEATED && dr_state != DR_TRAV_SEATED) continue;   // (getting in or out: the door is in his hand)
			const float side = p.door == 0 ? 1.0f : -1.0f;   // (the driver's door is on +x)
			const float drive = (car.lat_g * side) * 12.0f + car.long_g * 6.0f - ay * 0.05f;
			p.vel += (-14.0f * (p.ang - 0.22f) - 2.2f * p.vel + drive) * dt;
			p.ang += p.vel * dt;
			if (p.ang < 0.0f) { p.ang = 0.0f; p.vel = -p.vel * 0.3f; }
			if (p.ang > p.top) {
				if (sp > 20.0f && p.vel > 2.0f) { part_off((int)(&p - parts.data()), get_global_transform().basis.get_column(0) * side * 2.0f); continue; }
				p.ang = p.top; p.vel = -p.vel * 0.25f;
			}
			door_pose();
			continue;
		}
		const bool lid = p.name == String("hood") || p.name == String("trunk");
		float rest, top;
		if (p.name == String("hood")) { rest = 0.10f + std::min(sp * 0.035f, 0.95f); top = 1.25f; }   // (the wind under it)
		else if (lid) { rest = 0.18f; top = 1.35f; }
		else { rest = 0.16f + std::min(sp * 0.004f, 0.1f); top = 0.55f; }
		const float drive = (lid ? (p.name == String("hood") ? -car.long_g : car.long_g) * 9.0f : 0.0f) - ay * (lid ? 0.08f : 0.12f);
		p.vel += (-38.0f * (p.ang - rest) - 4.5f * p.vel + drive) * dt;
		p.ang += p.vel * dt;
		if (p.ang < 0.0f) { p.ang = 0.0f; p.vel = -p.vel * 0.35f; }   // (it slams down on its seat and bounces)
		if (p.ang > top) { p.ang = top; p.vel = -p.vel * 0.3f; }
		part_pose(p);
	}
}

void CityCar::part_off(int p_i, const Vector3 &p_push) {
	Part &p = parts[p_i];
	if (p.state >= 2 || !p.vis) return;
	const Transform3D at = p.vis->get_global_transform();
	p.state = 2;
	part_pose(p);
	Node *world = get_parent();
	if (!world || !is_inside_tree()) return;
	const Ref<Mesh> m = p.vis->get_mesh();
	const AABB ab = m.is_valid() ? m->get_aabb() : AABB(Vector3(-0.5f, -0.05f, -0.3f), Vector3(1.0f, 0.1f, 0.6f));
	RigidBody3D *rb = memnew(RigidBody3D);
	rb->set_mass(p.name.begins_with("bump") ? 12.0f : 16.0f);
	CollisionShape3D *cs = memnew(CollisionShape3D);
	Ref<BoxShape3D> bx; bx.instantiate();
	bx->set_size(Vector3(std::max(ab.size.x, 0.05f), std::max(ab.size.y, 0.05f), std::max(ab.size.z, 0.05f)));
	cs->set_shape(bx); cs->set_position(ab.get_center());
	rb->add_child(cs);
	MeshInstance3D *mi = memnew(MeshInstance3D);
	mi->set_mesh(m);
	if (p.mat.is_valid()) mi->set_material_override(p.mat->duplicate());   // (its dents go with it)
	rb->add_child(mi);
	world->add_child(rb);
	rb->set_global_transform(at);
	rb->add_collision_exception_with(this);   // (it leaves the car it came off; it still lands on the road)
	const Vector3 up = get_global_transform().basis.get_column(1);
	rb->set_linear_velocity(get_linear_velocity() * 0.85f + p_push + up * 1.6f);
	rb->set_angular_velocity(Vector3((float)(hits % 3) - 1.0f, 0.6f, (float)(hits % 2) * 2.0f - 1.0f) * 2.2f);
	if (SceneTree *tree = get_tree()) {
		Ref<SceneTreeTimer> tm = tree->create_timer(PART_LIFE);
		tm->connect("timeout", Callable(rb, "queue_free"));
	}
}

Dictionary CityCar::get_parts() const {
	Dictionary d;
	for (const Part &p : parts) d[p.name] = p.state;
	return d;
}

} // namespace godot
