// See trav_footprints.h.
#include "trav_footprints.h"

#include <cmath>

#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/image_texture.hpp>
#include <godot_cpp/classes/physics_direct_space_state3d.hpp>
#include <godot_cpp/classes/physics_ray_query_parameters3d.hpp>
#include <godot_cpp/classes/quad_mesh.hpp>
#include <godot_cpp/classes/standard_material3d.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/core/class_db.hpp>

using namespace godot;

// The note, B1: print length over height "0.150" (firm sand, walking; 0.147 to 0.152 over sands and speeds); foot
// breadth over length 0.385 (men) and 0.392 (women): 0.39.
static const double LENGTH_OF_HEIGHT = 0.150;
static const double WIDTH_OF_LENGTH = 0.39;
// How a foot is "down" (the audit's own definition, traversal_lab/study/README.md: "within 3 cm of its standing
// height above its surface and its ball moves over the ground slower than 0.4 of the body's speed (or 0.5 m/s)")
static const double DOWN_HEIGHT = 0.03;
static const double DOWN_SPEED = 0.5;
static const double DOWN_OF_BODY = 0.4;
static const double SAME_PRINT = 0.40;      // NOT in the study, mine: a foot coming down within 40 cm of its own last print makes no new one
                                            // (its next print is a stride away: 1.3 m or more walking, the note B1)
static const double LOW_RISE = 0.02;        // NOT in the study, mine: how fast (m/s) the remembered lowest ball height forgets
static const double LIFT = 0.006;           // NOT in the study, mine: how far above the ground a print is drawn (m)
static const double DEEPEST = 0.05;         // NOT in the study, mine: a print this deep (m) is drawn at full darkness

void TravFootprints::_bind_methods() {
}

bool TravFootprints::_get(const StringName &p_name, Variant &r_ret) const {
	if (p_name == StringName("laid")) {
		r_ret = laid;
		return true;
	}
	if (p_name == StringName("record")) {
		r_ret = record;
		return true;
	}
	if (p_name == StringName("height")) {
		r_ret = height;
		return true;
	}
	if (p_name == StringName("life")) {
		r_ret = life;
		return true;
	}
	if (p_name == StringName("pool")) {
		r_ret = pool;
		return true;
	}
	return false;
}

bool TravFootprints::_set(const StringName &p_name, const Variant &p_value) {
	if (p_name == StringName("skel")) {
		skel = Object::cast_to<Skeleton3D>((Object *)p_value);
		_bind();
		return true;
	}
	if (p_name == StringName("body")) {
		body = Object::cast_to<CharacterBody3D>((Object *)p_value);
		return true;
	}
	if (p_name == StringName("height")) {
		height = p_value;
		return true;
	}
	if (p_name == StringName("life")) {
		life = p_value;
		return true;
	}
	if (p_name == StringName("pool")) {
		pool = p_value;
		return true;
	}
	return false;
}

// how deep a foot sinks in each soft surface (m). The note, B2 (Grant et al. 2024, mean heel and big-toe depth): wet
// building sand 2.08 / 3.43 cm, dry building sand 2.68 / 4.26 cm, play sand (loosest) 4.09 / 5.23 cm; here the mean
// of heel and toe. Mud and snow: "not found" in the note; NOT in the study, mine: as dry sand and as loose sand.
double TravFootprints::surface_depth(const String &s) {
	if (s == "sand_wet") {
		return 0.0276;
	}
	if (s == "sand") {
		return 0.0347;
	}
	if (s == "sand_loose") {
		return 0.0466;
	}
	if (s == "mud") {
		return 0.0347;
	}
	if (s == "snow") {
		return 0.0466;
	}
	return 0.0;
}

// The print's picture: a flat-soled trainer (both heroes wear them), toe at the top. Darker at the forefoot than at
// the heel: "The toe end is deeper than the heel in every sand" (the note, B2). Tread lines across the sole.
static Ref<ImageTexture> print_texture() {
	const int W = 48, H = 128;
	Ref<Image> img = Image::create(W, H, false, Image::FORMAT_RGBA8);
	for (int y = 0; y < H; y++) {
		for (int x = 0; x < W; x++) {
			double u = (x + 0.5) / W * 2.0 - 1.0;          // -1 .. 1 across
			double v = (y + 0.5) / H;                        // 0 toe .. 1 heel
			// the sole: a wide forefoot, a narrower waist, a rounded heel
			double half = v < 0.12 ? std::sqrt(MAX(0.0, 1.0 - std::pow((0.12 - v) / 0.12, 2.0))) * 0.92
					: v < 0.45 ? 0.95
					: v < 0.68 ? 0.95 - (v - 0.45) / 0.23 * 0.22
					: v < 0.88 ? 0.73 + (v - 0.68) / 0.20 * 0.07
					: std::sqrt(MAX(0.0, 1.0 - std::pow((v - 0.88) / 0.12, 2.0))) * 0.80;
			double edge = half - std::abs(u);
			double a = edge > 0.0 ? MIN(1.0, edge / 0.12) : 0.0;
			double depth = 0.62 + 0.38 * (1.0 - v);          // heel 0.62 of the toe's darkness (2.08/3.43 .. 4.09/5.23: 0.61 to 0.78)
			double tread = (std::fmod(v * 22.0, 1.0) < 0.35) ? 0.82 : 1.0;
			img->set_pixel(x, y, Color(1, 1, 1, (float)(a * depth * tread)));
		}
	}
	img->generate_mipmaps();
	return ImageTexture::create_from_image(img);
}

void TravFootprints::_bind() {
	if (skel == nullptr) {
		return;
	}
	const char *sides[2] = { "Left", "Right" };
	for (int f = 0; f < 2; f++) {
		_foot[f] = skel->find_bone(String("mixamorig_") + sides[f] + "Foot");
		_toe[f] = skel->find_bone(String("mixamorig_") + sides[f] + "ToeBase");
	}
	if (_foot[0] >= 0) {
		_ankle_rest = skel->get_bone_global_rest(_foot[0]).origin.y;
	}
}

void TravFootprints::_ready() {
	set_physics_process(true);
	double len = LENGTH_OF_HEIGHT * height;
	Ref<QuadMesh> quad;
	quad.instantiate();
	quad->set_size(Vector2((real_t)(WIDTH_OF_LENGTH * len), (real_t)len));
	quad->set_orientation(PlaneMesh::FACE_Y);
	Ref<StandardMaterial3D> mat;
	mat.instantiate();
	mat->set_transparency(BaseMaterial3D::TRANSPARENCY_ALPHA);
	mat->set_shading_mode(BaseMaterial3D::SHADING_MODE_PER_PIXEL);
	mat->set_albedo(Color(0.16f, 0.12f, 0.08f, 1.0f));   // NOT in the study, mine: the shadow colour of pressed sand
	mat->set_texture(BaseMaterial3D::TEXTURE_ALBEDO, print_texture());
	mat->set_flag(BaseMaterial3D::FLAG_ALBEDO_FROM_VERTEX_COLOR, true);
	mat->set_cull_mode(BaseMaterial3D::CULL_DISABLED);
	mat->set_roughness(1.0f);
	quad->set_material(mat);
	_mm.instantiate();
	_mm->set_transform_format(MultiMesh::TRANSFORM_3D);
	_mm->set_use_colors(true);
	_mm->set_mesh(quad);
	_mm->set_instance_count(pool);
	_mm->set_visible_instance_count(0);
	_mmi = memnew(MultiMeshInstance3D);
	_mmi->set_multimesh(_mm);
	_mmi->set_as_top_level(true);
	_mmi->set_cast_shadows_setting(GeometryInstance3D::SHADOW_CASTING_SETTING_OFF);
	add_child(_mmi);
	_mmi->set_global_transform(Transform3D());
	_born.resize(pool);
	_strength.resize(pool);
	for (int i = 0; i < pool; i++) {
		_born.write[i] = -1.0;
		_strength.write[i] = 0.0;
	}
	_bind();
}

void TravFootprints::_lay(int side, const Vector3 &at, const Vector3 &fwd, const Vector3 &up, double strength) {
	int i = _next;
	_next = (_next + 1) % pool;
	Vector3 y = up.normalized();
	Vector3 z = -(fwd - y * fwd.dot(y)).normalized();   // the quad's -z is its top: the toe
	Vector3 x = y.cross(z).normalized();
	if (side == 0) {
		x = -x;                                         // the left print is the right one mirrored
	}
	_mm->set_instance_transform(i, Transform3D(Basis(x, y, z), at + y * (real_t)LIFT));
	// (for tests: where it was laid, which foot, which way the toe points; the last `pool` prints)
	Dictionary r;
	r["at"] = at;
	r["side"] = side;
	r["toe"] = -z;
	r["strength"] = strength;
	record.push_back(r);
	if (record.size() > pool) {
		record.pop_front();
	}
	_mm->set_instance_color(i, Color(1, 1, 1, (float)strength));
	_born.write[i] = _clock;
	_strength.write[i] = strength;
	_mm->set_visible_instance_count(MAX(_mm->get_visible_instance_count(), i + 1));
	laid++;
}

void TravFootprints::_physics_process(double dt) {
	_clock += dt;
	if (skel == nullptr || _foot[0] < 0 || _foot[1] < 0 || _toe[0] < 0 || _toe[1] < 0 || !is_inside_tree()) {
		return;
	}
	Transform3D sk = skel->get_global_transform();
	double body_speed = body != nullptr ? (double)Vector2(body->get_velocity().x, body->get_velocity().z).length() : 0.0;
	Ref<World3D> world = get_world_3d();
	PhysicsDirectSpaceState3D *space = world.is_valid() ? world->get_direct_space_state() : nullptr;
	for (int f = 0; f < 2; f++) {
		Vector3 ankle = sk.xform(skel->get_bone_global_pose(_foot[f]).origin);
		Vector3 toe = sk.xform(skel->get_bone_global_pose(_toe[f]).origin);
		Vector3 ball = toe;
		double speed = _has_prev ? (double)Vector2(ball.x - _prev[f].x, ball.z - _prev[f].z).length() / MAX(dt, 1e-6) : 0.0;
		_prev[f] = ball;
		bool down = false;
		Dictionary hit;
		if (space != nullptr) {
			Ref<PhysicsRayQueryParameters3D> q = PhysicsRayQueryParameters3D::create(ankle + Vector3(0, 0.3f, 0), ankle - Vector3(0, 0.6f, 0));
			if (body != nullptr) {
				TypedArray<RID> ex;
				ex.push_back(body->get_rid());
				q->set_exclude(ex);
			}
			hit = space->intersect_ray(q);
		}
		if (!hit.is_empty()) {
			Vector3 g = hit["position"];
			// the ball's height over the ground, against the lowest it has been lately: a body's planted ball need not
			// sit at its standing height (player_f1's sits 4 to 5 cm over it walking, her soles on the ground)
			double over = (double)(ball.y - g.y);
			_low[f] = MIN(_low[f] + LOW_RISE * dt, over);
			down = over < _low[f] + DOWN_HEIGHT && speed < MAX(DOWN_SPEED, DOWN_OF_BODY * body_speed);
			if (down && !_down[f]) {
				Object *col = hit["collider"];
				String surface = col != nullptr && col->has_meta("surface") ? String(col->get_meta("surface")) : String();
				double depth = surface_depth(surface);
				Vector3 flat_ankle(ankle.x, g.y, ankle.z);
				Vector3 flat_toe(toe.x, g.y, toe.z);
				Vector3 fwd = flat_toe - flat_ankle;
				if (depth > 0.0 && fwd.length() > 0.02 && (laid == 0 || _last_at[f].distance_to(flat_ankle) > SAME_PRINT)) {
					// the print's middle: the ankle sits over the back third of a shoe; the toe joint over its front third
					Vector3 mid = flat_ankle.lerp(flat_toe, 0.5f);
					_lay(f, mid, fwd.normalized(), hit["normal"], MIN(1.0, depth / DEEPEST));
					_last_at[f] = flat_ankle;
				}
			}
		}
		_down[f] = down;
	}
	_has_prev = true;
	// fading, four times a second
	_fade_acc += dt;
	if (_fade_acc >= 0.25) {
		_fade_acc = 0.0;
		for (int i = 0; i < _mm->get_visible_instance_count(); i++) {
			if (_born[i] < 0.0) {
				continue;
			}
			double k = 1.0 - (_clock - _born[i]) / life;
			if (k <= 0.0) {
				_born.write[i] = -1.0;
				_mm->set_instance_color(i, Color(1, 1, 1, 0));
			} else {
				_mm->set_instance_color(i, Color(1, 1, 1, (float)(_strength[i] * k)));
			}
		}
	}
}
