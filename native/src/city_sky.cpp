// CitySky: the zeppelins and the Navy jet over the island. See city_sky.h.
#include "city_sky.h"
#include "city_ambience.h"
#include "city_clock.h"

#include <godot_cpp/classes/audio_stream_player.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/geometry_instance3d.hpp>
#include <godot_cpp/classes/packed_scene.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/viewport.hpp>
#include <godot_cpp/core/class_db.hpp>

#include <cmath>

namespace godot {

namespace {
const char *const DIR = "res://assets/story/aircraft/";
// the island (the walk graph's extent: x -1013..675, z -1615..361)
const float ISLAND_X = -170.0f, ISLAND_Z = -630.0f;

// every mesh under n: drawn only from `from` to `to` metres off the camera, and casting no shadow
void ranges(Node *n, float from, float to) {
	if (GeometryInstance3D *g = Object::cast_to<GeometryInstance3D>(n)) {
		g->set_visibility_range_begin(from); g->set_visibility_range_end(to);
		g->set_cast_shadows_setting(GeometryInstance3D::SHADOW_CASTING_SETTING_OFF);
	}
	for (int k = 0; k < n->get_child_count(); k++) ranges(n->get_child(k), from, to);
}
} // namespace

// One aircraft with its three levels: near to p_mid_at m, mid to p_far_at m, far beyond (to 9 km).
Node3D *CitySky::tiers(const String &p_near, const String &p_mid, const String &p_far, float p_mid_at, float p_far_at) {
	ResourceLoader *rl = ResourceLoader::get_singleton();
	Node3D *root = memnew(Node3D);
	const String files[3] = { p_near, p_mid, p_far };
	const float from[3] = { 0.0f, p_mid_at, p_far_at }, to[3] = { p_mid_at, p_far_at, 9000.0f };
	int made = 0;
	for (int k = 0; k < 3; k++) {
		const String path = String(DIR) + files[k];
		if (!rl->exists(path)) continue;
		Ref<PackedScene> ps = rl->load(path);
		Node *inst = ps.is_valid() ? ps->instantiate() : nullptr;
		if (!inst) continue;
		ranges(inst, from[k], to[k]);
		root->add_child(inst);
		made++;
	}
	if (made == 0) { memdelete(root); return nullptr; }
	add_child(root);
	return root;
}

void CitySky::build() {
	built = true;
	// four zeppelins (Yasin, 30 Nov: "4 zeppelins that can be seen from north south west and east"): each on its own
	// slow loop of 380 m over one side of the island's edge, so one is in the sky whichever way one looks; the two ads
	// in turn, the loops turning the other way each time, at 180-230 m
	const char *const NAMES[2] = { "starducks", "burgerkong" };
	const float EDGE[4][2] = { { ISLAND_X, -1615.0f - 150.0f }, { 675.0f + 150.0f, ISLAND_Z }, { ISLAND_X, 361.0f + 150.0f }, { -1013.0f - 150.0f, ISLAND_Z } };   // north, east, south, west
	for (int z = 0; z < 4; z++) {
		const char *nm = NAMES[z & 1];
		Node3D *n = tiers(vformat("zeppelin_%s_near.glb", nm), vformat("zeppelin_%s_mid.glb", nm), vformat("zeppelin_%s_far.glb", nm), 350.0f, 1300.0f);
		if (!n) continue;
		Zep zp; zp.n = n;
		zp.cx = EDGE[z][0]; zp.cz = EDGE[z][1];
		zp.rx = 380.0f; zp.rz = 380.0f;
		zp.alt = 180.0f + 16.0f * (float)z; zp.dir = (z & 1) ? -1.0f : 1.0f; zp.ph = 1.7f * (float)z;
		zp.w = 10.0f / zp.rx;   // (about 10 m/s along the loop: once round in four minutes)
		n->set_visible(zeppelins_on);
		zeps.push_back(zp);
	}
	// the airliner (Pelican Pacific): high over the island now and then, slow and quiet (no sound of its own yet)
	liner = tiers("airliner_near.glb", "airliner_mid.glb", "airliner_far.glb", 400.0f, 1500.0f);
	if (liner) liner->set_visible(false);
	jet = tiers("jet_navy_near.glb", "jet_navy_mid.glb", "jet_navy_far.glb", 250.0f, 900.0f);
	if (jet) {
		ResourceLoader *rl = ResourceLoader::get_singleton();
		const String bp = String(DIR) + "jet_afterburner.glb";
		if (rl->exists(bp)) {
			Ref<PackedScene> ps = rl->load(bp);
			Node *b = ps.is_valid() ? ps->instantiate() : nullptr;
			if (b) {
				ranges(b, 0.0f, 1500.0f);
				jet->add_child(b);
				// (its flame: the first mesh's instance uniform `thrust`)
				std::vector<Node *> st{ b };
				while (!st.empty() && !burner) { Node *q = st.back(); st.pop_back(); if (GeometryInstance3D *g = Object::cast_to<GeometryInstance3D>(q)) burner = g; for (int k = 0; k < q->get_child_count(); k++) st.push_back(q->get_child(k)); }
			}
		}
		jet->set_visible(false);
	}
	roar = memnew(AudioStreamPlayer);
	add_child(roar);
	ResourceLoader *rl = ResourceLoader::get_singleton();
	for (int k = 0; k < 2; k++) { const String p = vformat("res://audio/amb/navy_jet_flyover_%d.ogg", k + 1); if (rl->exists(p)) roar_s[k] = rl->load(p); }
}

void CitySky::_ready() {
	set_process(true);
	rng ^= (uint32_t)(get_instance_id() & 0xffffffffu);
	if (rng == 0) rng = 1;
	next_jet = 60.0 + 60.0 * rnd();   // (the first soon: whoever starts the game sees one)
}

void CitySky::set_jets(bool p_on) {
	jets_on = p_on; told_ambience = false;
}

void CitySky::set_zeppelins(bool p_on) {
	zeppelins_on = p_on;
	for (Zep &z : zeps) if (z.n) z.n->set_visible(p_on);
}

// A pass in a straight line, its nearest point within 350 m of the camera (on the ground), from 4.5 km before to 4.5 km after
void CitySky::start_pass(const Vector3 &p_cam) {
	if (!jet) return;
	const float a = rnd() * 6.2831853f;
	const Vector3 dir(std::sin(a), 0.0f, std::cos(a));
	const Vector3 side(dir.z, 0.0f, -dir.x);
	const float off = (rnd() - 0.5f) * 700.0f;
	const float alt = low ? 140.0f + 60.0f * rnd() : 800.0f + 700.0f * rnd();
	const float sp = low ? 220.0f : 280.0f;
	const Vector3 near_pt = Vector3(p_cam.x, 0.0f, p_cam.z) + side * off + Vector3(0.0f, alt, 0.0f);
	const float half = 4500.0f;
	p0 = near_pt - dir * half; v = dir * sp;
	plen = 2.0 * half / sp; pt = 0.0; t_near = half / sp;
	pass = true; looked = false;
	near_d = Vector3(off, alt - p_cam.y, 0.0f).length();
	// the roar: its loudest moment (9.4 s into the first clip, 11.5 s into the second) when the sound of the nearest point arrives
	roar_k = rnd() < 0.5f ? 0 : 1;
	static const float PEAK[2] = { 9.4f, 11.5f };
	t_roar = t_near + near_d / 343.0f - PEAK[roar_k];
	jet->set_visible(true);
	if (burner) { burner->set_visible(true); burner->set_instance_shader_parameter("thrust", low ? 0.6f : 0.3f); }
	passes++; if (low) low_passes++;
}

void CitySky::pass_liner() {
	if (!built) build();
	next_liner = 0.0; liners_on = true;
}

void CitySky::pass_jet(bool p_low) {
	if (!built) build();
	Viewport *vp = get_viewport();
	Camera3D *cam = vp ? vp->get_camera_3d() : nullptr;
	low = p_low;
	start_pass(cam ? cam->get_global_position() : Vector3(ISLAND_X, 0.0f, ISLAND_Z));
}

void CitySky::_process(double p_delta) {
	if (!built) build();
	t += p_delta;
	Viewport *vp = get_viewport();
	Camera3D *cam = vp ? vp->get_camera_3d() : nullptr;
	const Vector3 cp = cam ? cam->get_global_position() : Vector3(ISLAND_X, 0.0f, ISLAND_Z);
	Object *crowd = crowd_id ? ObjectDB::get_instance(ObjectID(crowd_id)) : nullptr;   // (1 Dec: any crowd that answers sky_look_up; none: nobody looks up)
	const double hour = clk::hour;   // (1 Dec: the game's one clock, city_clock.h; before, the crowd's hour, 12:00 without a crowd)
	if (ambience_id && !told_ambience) {   // (the ambience's own invisible jets are off while the sky flies real ones)
		if (CityAmbience *am = Object::cast_to<CityAmbience>(ObjectDB::get_instance(ObjectID(ambience_id)))) { am->set_sky_jets(jets_on); told_ambience = true; }
	}
	// the zeppelins: their loops, a slow rise and fall, the nose along the way
	if (zeppelins_on) {
		for (Zep &z : zeps) {
			if (!z.n) continue;
			const float th = z.ph + z.dir * z.w * (float)t;
			const float x = z.cx + z.rx * std::cos(th), zz = z.cz + z.rz * std::sin(th);
			const float vx = -z.rx * std::sin(th) * z.dir, vz = z.rz * std::cos(th) * z.dir;
			const float y = z.alt + 3.0f * std::sin((float)t * 0.11f + z.ph);
			z.n->set_global_transform(Transform3D(Basis(Vector3(0, 1, 0), std::atan2(vx, vz)), Vector3(x, y, zz)));
		}
	}
	// the airliner: a straight pass 450-600 m up at 70 m/s, from 6 km off to 6 km beyond, every liner_every seconds
	if (liner) {
		if (!liner_pass && liners_on) {
			next_liner -= p_delta * ((hour < 6.0 || hour >= 23.0) ? 0.3 : 1.0);
			if (next_liner <= 0.0) {
				next_liner = (double)liner_every.x + (double)(liner_every.y - liner_every.x) * rnd();
				const float a = rnd() * 6.2831853f;
				const Vector3 d(std::sin(a), 0.0f, std::cos(a)), side(d.z, 0.0f, -d.x);
				const Vector3 mid = Vector3(ISLAND_X, 450.0f + 150.0f * rnd(), ISLAND_Z) + side * ((rnd() - 0.5f) * 1200.0f);
				liner_p0 = mid - d * 6000.0f; liner_v = d * 70.0f; liner_t = 0.0; liner_pass = true; liners++;
				liner->set_visible(true);
			}
		}
		if (liner_pass) {
			liner_t += p_delta;
			liner->set_global_transform(Transform3D(Basis::looking_at(-liner_v.normalized(), Vector3(0, 1, 0)), liner_p0 + liner_v * (float)liner_t));
			if (liner_t * 70.0 >= 12000.0) { liner_pass = false; liner->set_visible(false); }
		}
	}
	// the jet
	if (!jets_on && !pass) return;
	if (!pass) {
		next_jet -= p_delta * ((hour < 7.0 || hour >= 22.0) ? 0.15 : 1.0);
		if (next_jet <= 0.0 && cam) {
			next_jet = (double)jet_every.x + (double)(jet_every.y - jet_every.x) * rnd();
			low = rnd() < 0.5f;
			start_pass(cp);
		}
		return;
	}
	pt += p_delta;
	// a low pass pulls up 2 s after its nearest point: its way turns 25 degrees up over 2.5 s, full afterburner
	Vector3 dir = v.normalized();
	if (low && pt > t_near + 2.0) {
		const float k = (float)std::min((pt - t_near - 2.0) / 2.5, 1.0);
		const float pitch = 0.44f * k;
		dir = (Vector3(v.x, 0.0f, v.z).normalized() * std::cos(pitch) + Vector3(0.0f, std::sin(pitch), 0.0f)).normalized();
		if (burner) burner->set_instance_shader_parameter("thrust", 0.6f + 0.4f * k);
	}
	pos = (pt <= t_near + 2.0 || !low) ? p0 + v * (float)pt : pos + dir * v.length() * (float)p_delta;
	jet->set_global_transform(Transform3D(Basis::looking_at(-dir, Vector3(0, 1, 0)), pos));
	if (t_roar > -1.0e8 && pt >= t_roar && roar_s[roar_k].is_valid() && !roar->is_playing()) {
		roar->set_stream(roar_s[roar_k]);
		// (as loud as the clip near; 6 dB down for each doubling of the distance beyond 200 m; a high pass far quieter)
		const float db = near_d <= 200.0f ? 2.0f : 2.0f - 20.0f * std::log10(near_d / 200.0f);
		roar->set_volume_db(std::max(db, -24.0f));
		roar->play(std::max(0.0f, (float)(pt - t_roar)));
		t_roar = -1.0e9;
	}
	// a low pass near the camera: the people in the street stop and look up at it
	if (low && !looked && pt >= t_near - 1.0 && near_d < 400.0f && crowd) {
		looked = true;
		if (crowd->has_method("sky_look_up")) crowd->call("sky_look_up", cp.x, cp.z, 60.0f, v.x, v.z);
	}
	if (pt >= plen) { pass = false; jet->set_visible(false); if (burner) burner->set_visible(false); }
}

Dictionary CitySky::get_state() const {
	Dictionary d;
	d["zeppelins"] = (int)zeps.size(); d["zeppelins_on"] = zeppelins_on; d["jets_on"] = jets_on; d["jet"] = jet != nullptr;
	d["liner"] = liner != nullptr; d["liner_passing"] = liner_pass; d["liners"] = liners; d["liner_at"] = liner ? liner->get_global_position() : Vector3();
	d["passing"] = pass; d["low"] = low; d["passes"] = passes; d["low_passes"] = low_passes; d["next_jet_s"] = next_jet;
	d["jet_at"] = pos; d["roar_playing"] = roar ? roar->is_playing() : false; d["nearest_m"] = near_d;
	Array zp;
	for (const Zep &z : zeps) if (z.n) zp.push_back(z.n->get_global_position());
	d["zeppelin_at"] = zp;
	return d;
}

void CitySky::_bind_methods() {
	ClassDB::bind_method(D_METHOD("set_crowd", "crowd"), &CitySky::set_crowd);
	ClassDB::bind_method(D_METHOD("set_ambience", "ambience"), &CitySky::set_ambience);
	ClassDB::bind_method(D_METHOD("set_zeppelins", "on"), &CitySky::set_zeppelins);
	ClassDB::bind_method(D_METHOD("get_zeppelins"), &CitySky::get_zeppelins);
	ClassDB::bind_method(D_METHOD("set_jets", "on"), &CitySky::set_jets);
	ClassDB::bind_method(D_METHOD("get_jets"), &CitySky::get_jets);
	ClassDB::bind_method(D_METHOD("set_jet_every", "seconds_min_max"), &CitySky::set_jet_every);
	ClassDB::bind_method(D_METHOD("get_jet_every"), &CitySky::get_jet_every);
	ClassDB::bind_method(D_METHOD("pass_jet", "low"), &CitySky::pass_jet);
	ClassDB::bind_method(D_METHOD("set_liners", "on"), &CitySky::set_liners);
	ClassDB::bind_method(D_METHOD("get_liners"), &CitySky::get_liners);
	ClassDB::bind_method(D_METHOD("set_liner_every", "seconds_min_max"), &CitySky::set_liner_every);
	ClassDB::bind_method(D_METHOD("get_liner_every"), &CitySky::get_liner_every);
	ClassDB::bind_method(D_METHOD("pass_liner"), &CitySky::pass_liner);
	ADD_PROPERTY(PropertyInfo(Variant::BOOL, "liners"), "set_liners", "get_liners");
	ADD_PROPERTY(PropertyInfo(Variant::VECTOR2, "liner_every"), "set_liner_every", "get_liner_every");
	ClassDB::bind_method(D_METHOD("get_state"), &CitySky::get_state);
	ADD_PROPERTY(PropertyInfo(Variant::BOOL, "zeppelins"), "set_zeppelins", "get_zeppelins");
	ADD_PROPERTY(PropertyInfo(Variant::BOOL, "jets"), "set_jets", "get_jets");
	ADD_PROPERTY(PropertyInfo(Variant::VECTOR2, "jet_every"), "set_jet_every", "get_jet_every");
}

} // namespace godot
