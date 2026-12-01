// CityCrowd, the smaller things round the people: twelve collision capsules that stand on the people nearest the
// player (so he bumps into them), umbrellas in rain, towels under the people who lie on the beach, and a quiet murmur
// where a group stands and talks. See city_crowd.h.
#include "perf_marks.h"
#include "city_crowd.h"

#include <godot_cpp/classes/scene_tree.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/resource_loader.hpp>

#include "city_ped.h"
#include "ped_inl.h"

#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/classes/audio_stream_ogg_vorbis.hpp>
#include <godot_cpp/classes/audio_stream_player3d.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/physics_server3d.hpp>
#include <godot_cpp/classes/rendering_server.hpp>
#include <godot_cpp/classes/standard_material3d.hpp>
#include <godot_cpp/classes/shader.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/classes/texture2d.hpp>
#include <godot_cpp/classes/viewport.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/variant/packed_color_array.hpp>
#include <godot_cpp/variant/packed_int32_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>

namespace godot {

namespace {

const int XROW = 16;   // a row of the props' batches: transform 12, colour 4
const float UMB[8][3] = { { 0.08f, 0.08f, 0.09f }, { 0.12f, 0.16f, 0.32f }, { 0.55f, 0.08f, 0.1f }, { 0.1f, 0.3f, 0.2f }, { 0.75f, 0.72f, 0.65f }, { 0.85f, 0.7f, 0.15f }, { 0.3f, 0.3f, 0.33f }, { 0.5f, 0.2f, 0.45f } };
const float TOWEL[6][3] = { { 0.85f, 0.2f, 0.2f }, { 0.15f, 0.4f, 0.75f }, { 0.95f, 0.85f, 0.3f }, { 0.2f, 0.65f, 0.6f }, { 0.9f, 0.9f, 0.88f }, { 0.9f, 0.5f, 0.2f } };

// an umbrella held up: a shallow eight-sided canopy over the walker's head, its stick down to his hand (the figure's
// frame: +x his left, +z ahead; he holds it in his right hand, a little ahead)
Ref<ArrayMesh> umbrella_mesh() {
	PackedVector3Array v, n; PackedInt32Array ix;
	const Vector3 top(-0.18f, 2.28f, 0.14f);
	const float rim_y = 2.05f, r = 0.58f;
	v.push_back(top); n.push_back(Vector3(0, 1, 0));
	for (int k = 0; k < 8; k++) {
		const float a = (float)k * 0.7853982f;
		v.push_back(Vector3(top.x + std::sin(a) * r, rim_y, top.z + std::cos(a) * r));
		n.push_back(Vector3(std::sin(a) * 0.5f, 0.87f, std::cos(a) * 0.5f));
	}
	for (int k = 0; k < 8; k++) { ix.push_back(0); ix.push_back(1 + k); ix.push_back(1 + (k + 1) % 8); }
	// the stick: a thin four-sided rod from the hand to the top
	const int s0 = (int)v.size();
	const float sr = 0.012f, y0 = 1.12f;
	for (int k = 0; k < 4; k++) {
		const float a = (float)k * 1.5707963f;
		const Vector3 o(std::sin(a) * sr, 0, std::cos(a) * sr);
		v.push_back(Vector3(top.x, y0, top.z) + o); n.push_back(o.normalized());
		v.push_back(Vector3(top.x, top.y, top.z) + o); n.push_back(o.normalized());
	}
	for (int k = 0; k < 4; k++) {
		const int a = s0 + k * 2, b = s0 + ((k + 1) % 4) * 2;
		ix.push_back(a); ix.push_back(b); ix.push_back(a + 1); ix.push_back(b); ix.push_back(b + 1); ix.push_back(a + 1);
	}
	Array arr; arr.resize(Mesh::ARRAY_MAX);
	arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = n; arr[Mesh::ARRAY_INDEX] = ix;
	Ref<ArrayMesh> m; m.instantiate();
	m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
	return m;
}

Ref<ArrayMesh> towel_mesh() {
	PackedVector3Array v, n; PackedInt32Array ix;
	const float hw = 0.45f, hl = 1.0f;
	v.push_back(Vector3(-hw, 0.012f, -hl)); v.push_back(Vector3(hw, 0.012f, -hl)); v.push_back(Vector3(hw, 0.012f, hl)); v.push_back(Vector3(-hw, 0.012f, hl));
	for (int k = 0; k < 4; k++) n.push_back(Vector3(0, 1, 0));
	const int q[6] = { 0, 2, 1, 0, 3, 2 };
	for (int k = 0; k < 6; k++) ix.push_back(q[k]);
	Array arr; arr.resize(Mesh::ARRAY_MAX);
	arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = n; arr[Mesh::ARRAY_INDEX] = ix;
	Ref<ArrayMesh> m; m.instantiate();
	m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
	return m;
}

// (30 Nov) a beggar's cardboard sign: 0.6 x 0.3 m, facing +z, its uv the whole card (the shader picks the atlas cell)
Ref<ArrayMesh> sign_mesh() {
	PackedVector3Array v, n; PackedVector2Array uv; PackedInt32Array ix;
	const float hw = 0.30f, hh = 0.15f;
	v.push_back(Vector3(-hw, -hh, 0)); v.push_back(Vector3(hw, -hh, 0)); v.push_back(Vector3(hw, hh, 0)); v.push_back(Vector3(-hw, hh, 0));
	uv.push_back(Vector2(0, 1)); uv.push_back(Vector2(1, 1)); uv.push_back(Vector2(1, 0)); uv.push_back(Vector2(0, 0));   // (read from in front of him: +x is the reader's right)
	for (int k = 0; k < 4; k++) n.push_back(Vector3(0, 0, 1));
	const int q[6] = { 0, 1, 2, 0, 2, 3 };
	for (int k = 0; k < 6; k++) ix.push_back(q[k]);
	Array arr; arr.resize(Mesh::ARRAY_MAX);
	arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = n; arr[Mesh::ARRAY_TEX_UV] = uv; arr[Mesh::ARRAY_INDEX] = ix;
	Ref<ArrayMesh> m; m.instantiate();
	m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
	return m;
}

// (30 Nov night) a traffic cone: eight sides, 0.7 m, a square foot (orange; the colour from the batch)
Ref<ArrayMesh> cone_mesh() {
	PackedVector3Array v, n; PackedInt32Array ix;
	const float rb = 0.17f, ht = 0.70f, foot = 0.22f;
	v.push_back(Vector3(0, ht, 0)); n.push_back(Vector3(0, 1, 0));
	for (int k = 0; k < 8; k++) { const float a = (float)k * 0.7853982f; v.push_back(Vector3(std::sin(a) * rb, 0.04f, std::cos(a) * rb)); n.push_back(Vector3(std::sin(a), 0.3f, std::cos(a)).normalized()); }
	for (int k = 0; k < 8; k++) { ix.push_back(0); ix.push_back(1 + (k + 1) % 8); ix.push_back(1 + k); }
	const int f0 = (int)v.size();
	v.push_back(Vector3(-foot, 0.04f, -foot)); v.push_back(Vector3(foot, 0.04f, -foot)); v.push_back(Vector3(foot, 0.04f, foot)); v.push_back(Vector3(-foot, 0.04f, foot));
	for (int k = 0; k < 4; k++) n.push_back(Vector3(0, 1, 0));
	const int q[6] = { 0, 2, 1, 0, 3, 2 };
	for (int k = 0; k < 6; k++) ix.push_back(f0 + q[k]);
	Array arr; arr.resize(Mesh::ARRAY_MAX);
	arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = n; arr[Mesh::ARRAY_INDEX] = ix;
	Ref<ArrayMesh> m; m.instantiate();
	m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
	return m;
}

const char *const SIGN_SHADER = R"(shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap;
varying float cell;
void vertex() { cell = INSTANCE_CUSTOM.x; }
void fragment() {
	float c = floor(cell + 0.5);
	vec2 at = vec2(mod(c, 2.0), floor(c / 2.0));
	vec2 uv = (at + UV) * vec2(0.5, 0.25);
	vec3 col = texture(atlas, uv).rgb;
	ALBEDO = col;
	ROUGHNESS = 0.95;
}
)";

void put(float *r, float x, float y, float z, float yaw, float s, const float *col) {
	const float c = std::cos(yaw) * s, sn = std::sin(yaw) * s;
	r[0] = c; r[1] = 0.0f; r[2] = sn; r[3] = x;
	r[4] = 0.0f; r[5] = s; r[6] = 0.0f; r[7] = y;
	r[8] = -sn; r[9] = 0.0f; r[10] = c; r[11] = z;
	r[12] = col[0]; r[13] = col[1]; r[14] = col[2]; r[15] = 1.0f;
}

} // namespace

void CityCrowd::make_extras() {
	RenderingServer *rs = RenderingServer::get_singleton();
	Ref<StandardMaterial3D> m; m.instantiate();
	m->set_flag(BaseMaterial3D::FLAG_ALBEDO_FROM_VERTEX_COLOR, true);
	m->set_cull_mode(BaseMaterial3D::CULL_DISABLED);
	m->set_roughness(0.85f);
	mat_prop = m;
	mesh_umb = umbrella_mesh(); mesh_towel = towel_mesh();
	for (int k = 0; k < 2; k++) {
		prop_mm[k] = rs->multimesh_create();
		rs->multimesh_allocate_data(prop_mm[k], k ? 128 : 512, RenderingServer::MULTIMESH_TRANSFORM_3D, true, false);
		rs->multimesh_set_mesh(prop_mm[k], (k ? mesh_towel : mesh_umb)->get_rid());
		rs->multimesh_set_visible_instances(prop_mm[k], 0);
		prop_inst[k] = rs->instance_create2(prop_mm[k], get_world_3d()->get_scenario());
		rs->instance_set_custom_aabb(prop_inst[k], AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000)));
		rs->instance_geometry_set_material_override(prop_inst[k], mat_prop->get_rid());
		rs->instance_geometry_set_cast_shadows_setting(prop_inst[k], RenderingServer::SHADOW_CASTING_SETTING_OFF);
		rs->instance_set_visible(prop_inst[k], false);
		prop_buf[k].resize((int64_t)(k ? 128 : 512) * XROW);
		prop_shown[k] = 0;
	}
	{   // (30 Nov) the beggars' signs: one batch with a line of the atlas each (INSTANCE_CUSTOM.x)
		const String tex = "res://assets/people/signs/beggar_signs.png";
		if (ResourceLoader::get_singleton()->exists(tex)) {
			Ref<Shader> sh; sh.instantiate(); sh->set_code(SIGN_SHADER);
			Ref<ShaderMaterial> sm; sm.instantiate(); sm->set_shader(sh);
			sm->set_shader_parameter("atlas", ResourceLoader::get_singleton()->load(tex));
			mat_sign = sm;
			mesh_sign = sign_mesh();
			sign_mm = rs->multimesh_create();
			rs->multimesh_allocate_data(sign_mm, 64, RenderingServer::MULTIMESH_TRANSFORM_3D, false, true);
			rs->multimesh_set_mesh(sign_mm, mesh_sign->get_rid());
			rs->multimesh_set_visible_instances(sign_mm, 0);
			sign_inst = rs->instance_create2(sign_mm, get_world_3d()->get_scenario());
			rs->instance_set_custom_aabb(sign_inst, AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000)));
			rs->instance_geometry_set_material_override(sign_inst, mat_sign->get_rid());
			rs->instance_geometry_set_cast_shadows_setting(sign_inst, RenderingServer::SHADOW_CASTING_SETTING_OFF);
			rs->instance_set_visible(sign_inst, false);
			sign_buf.resize(64 * 16);
			sign_shown = 0;
		}
	}
	{   // (30 Nov night) the cones
		mesh_cone = cone_mesh();
		cone_mm = rs->multimesh_create();
		rs->multimesh_allocate_data(cone_mm, 64, RenderingServer::MULTIMESH_TRANSFORM_3D, true, false);
		rs->multimesh_set_mesh(cone_mm, mesh_cone->get_rid());
		rs->multimesh_set_visible_instances(cone_mm, 0);
		cone_inst = rs->instance_create2(cone_mm, get_world_3d()->get_scenario());
		rs->instance_set_custom_aabb(cone_inst, AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000)));
		rs->instance_geometry_set_material_override(cone_inst, mat_prop->get_rid());
		rs->instance_geometry_set_cast_shadows_setting(cone_inst, RenderingServer::SHADOW_CASTING_SETTING_OFF);
		rs->instance_set_visible(cone_inst, false);
		cone_buf.resize(64 * XROW);
		cone_shown = 0;
	}
	// the capsules round the player: made once, moved afterwards (their layer is 6: the player's body looks at it)
	PhysicsServer3D *ps = PhysicsServer3D::get_singleton();
	const RID space = get_world_3d()->get_space();
	for (int k = 0; k < CAPSULES; k++) {
		cap_shape[k] = ps->capsule_shape_create();
		Dictionary d; d["radius"] = 0.24; d["height"] = 1.7;
		ps->shape_set_data(cap_shape[k], d);
		cap_body[k] = ps->body_create();
		ps->body_set_mode(cap_body[k], PhysicsServer3D::BODY_MODE_STATIC);
		ps->body_add_shape(cap_body[k], cap_shape[k]);
		ps->body_set_collision_layer(cap_body[k], 32);
		ps->body_set_collision_mask(cap_body[k], 0);
		ps->body_set_state(cap_body[k], PhysicsServer3D::BODY_STATE_TRANSFORM, Transform3D(Basis(), Vector3(0, -900.0f - k * 4.0f, 0)));
		ps->body_set_space(cap_body[k], space);
		cap_on[k] = false;
	}
	// the murmur: two voices, set where groups stand and talk
	// (in the app the sound is there as the engine imported it; on the PC without an import, as the file itself)
	Ref<AudioStreamOggVorbis> og;
	if (ResourceLoader::get_singleton()->exists("res://audio/amb/crowd_murmur.ogg")) og = ResourceLoader::get_singleton()->load("res://audio/amb/crowd_murmur.ogg");
	if (og.is_null() && FileAccess::file_exists("res://audio/amb/crowd_murmur.ogg")) og = AudioStreamOggVorbis::load_from_file("res://audio/amb/crowd_murmur.ogg");
	if (og.is_valid()) {
		og->set_loop(true);
		for (int k = 0; k < 2; k++) {
			murmur[k] = memnew(AudioStreamPlayer3D);
			murmur[k]->set_stream(og);
			murmur[k]->set_unit_size(3.0);
			murmur[k]->set_max_distance(22.0);
			murmur[k]->set_volume_db(-9.0);
			add_child(murmur[k]);
		}
	}
	extras = true;
}

void CityCrowd::free_extras() {
	if (!extras) return;
	RenderingServer *rs = RenderingServer::get_singleton();
	PhysicsServer3D *ps = PhysicsServer3D::get_singleton();
	for (int k = 0; k < 2; k++) { if (prop_inst[k].is_valid()) rs->free_rid(prop_inst[k]); if (prop_mm[k].is_valid()) rs->free_rid(prop_mm[k]); prop_inst[k] = RID(); prop_mm[k] = RID(); murmur[k] = nullptr; }
	if (sign_inst.is_valid()) rs->free_rid(sign_inst);
	if (cone_inst.is_valid()) rs->free_rid(cone_inst);
	if (cone_mm.is_valid()) rs->free_rid(cone_mm);
	cone_inst = RID(); cone_mm = RID();
	if (sign_mm.is_valid()) rs->free_rid(sign_mm);
	sign_inst = RID(); sign_mm = RID();
	for (int k = 0; k < CAPSULES; k++) { ps->free_rid(cap_body[k]); ps->free_rid(cap_shape[k]); }
	extras = false;
}

// Every frame: who carries an umbrella, who lies on a towel, where the murmur is.
void CityCrowd::extras_update(double p_alpha) {
	if (!extras) return;
	RenderingServer *rs = RenderingServer::get_singleton();
	float *wu = prop_buf[0].ptrw(), *wt = prop_buf[1].ptrw();
	float *ws = sign_mm.is_valid() ? sign_buf.ptrw() : nullptr;
	int nu = 0, ntw = 0, nsg = 0, ncn = 0;
	float *wc = cone_mm.is_valid() ? cone_buf.ptrw() : nullptr;
	static const float ORANGE[3] = { 0.95f, 0.38f, 0.06f };
	const bool wet = clk::rain > 0.5;
	const float alpha = (float)p_alpha;
	Vector3 talk[2]; float talk_d[2] = { 1.0e9f, 1.0e9f };
	Viewport *vp = get_viewport();
	Camera3D *cam = vp ? vp->get_camera_3d() : nullptr;
	const Vector3 ear = cam ? cam->get_global_transform().origin : Vector3();
	for (int i = 0; i < crowd->hi; i++) {
		if (!crowd->alive[i] || (crowd->flags[i] & pc::F_HIDDEN) || crowd->mode[i] == pc::M_BODY) continue;
		const float a = std::min(std::max(((float)(crowd->tick - crowd->tu[i]) + alpha) / (float)std::max((int)crowd->span[i], 1), 0.0f), 1.0f);
		const float x = crowd->px[i] + (crowd->x[i] - crowd->px[i]) * a, y = crowd->py[i] + (crowd->y[i] - crowd->py[i]) * a, z = crowd->pz[i] + (crowd->z[i] - crowd->pz[i]) * a;
		const int act = crowd->act[i];
		const bool down = crowd->mode[i] == pc::M_STAY && (act == pc::A_SIT || act == pc::A_GSIT || act == pc::A_LIE_BACK || act == pc::A_LIE_FRONT || act == pc::A_DRINK || act == pc::A_BEG);
		// two people in five have an umbrella with them when it rains (always the same ones); children walk under their parents'
		if (wet && !down && nu < 512 && (crowd->look[i] >> 24) % 5u < 2u && !(crowd->pkind[i] == pc::PK_FAMILY && crowd->slot[i] >= 2) && crowd->flee_t[i] <= 0.0f)
			put(wu + (size_t)(nu++) * XROW, x, y, z, crowd->yaw[i], 1.0f, UMB[(crowd->look[i] >> 14) % 8u]);
		// who lies on the beach lies on a towel
		if (crowd->mode[i] == pc::M_STAY && (act == pc::A_LIE_BACK || act == pc::A_LIE_FRONT) && ntw < 128) {
			const float yw = crowd->yaw[i] + lie_yaw;
			const float cy = std::cos(crowd->yaw[i]), sy = std::sin(crowd->yaw[i]);
			put(wt + (size_t)(ntw++) * XROW, x + lie_c.x * cy + lie_c.z * sy, y, z - lie_c.x * sy + lie_c.z * cy, yw, 1.0f, TOWEL[(crowd->look[i] >> 16) % 6u]);
		}
		// (30 Nov) a beggar sitting with his hand out: his sign stands propped up in front of him, leaning back, its line
		// fixed by who he is (Yasin: "some funny posters in beggars hands")
		if (ws && act == pc::A_BEG && crowd->mode[i] == pc::M_STAY && nsg < 64) {
			const float yw = crowd->yaw[i], cy = std::cos(yw), sy = std::sin(yw);
			const Basis b = Basis(Vector3(0, 1, 0), yw) * Basis(Vector3(1, 0, 0), -0.26f);
			const Vector3 at(x + sy * 0.48f, y + 0.30f, z + cy * 0.48f);
			float *r = ws + (size_t)(nsg++) * 16;
			r[0] = b.rows[0][0]; r[1] = b.rows[0][1]; r[2] = b.rows[0][2]; r[3] = at.x;
			r[4] = b.rows[1][0]; r[5] = b.rows[1][1]; r[6] = b.rows[1][2]; r[7] = at.y;
			r[8] = b.rows[2][0]; r[9] = b.rows[2][1]; r[10] = b.rows[2][2]; r[11] = at.z;
			r[12] = (float)((crowd->look[i] >> 5) % 8u); r[13] = r[14] = r[15] = 0.0f;
		}
		// (30 Nov night) a sewer crew at an open manhole: four cones round it (the manhole is 0.55 m in front of him)
		if (wc && crowd->job[i] == pc::JOB_SEWER && crowd->mode[i] == pc::M_STAY && act == pc::A_WORK && ncn + 4 <= 64) {
			const float fy = crowd->yaw[i], mx = x + std::sin(fy) * 0.55f, mz = z + std::cos(fy) * 0.55f;
			for (int c = 0; c < 4; c++) {
				const float a = fy + 0.785398f + (float)c * 1.5707963f;
				put(wc + (size_t)(ncn++) * XROW, mx + std::sin(a) * 1.5f, y, mz + std::cos(a) * 1.5f, a, 1.0f, ORANGE);
			}
		}
		// where a group stands and talks (its leader), the nearest two
		if (crowd->leader[i] == i && crowd->psize[i] >= 2 && (act == pc::A_CHAT || act == pc::A_TALK)) {
			const float d2 = (float)Vector3(x, y, z).distance_squared_to(ear);
			const int k = d2 < talk_d[0] ? 0 : (d2 < talk_d[1] ? 1 : -1);
			if (k == 0) { talk[1] = talk[0]; talk_d[1] = talk_d[0]; }
			if (k >= 0) { talk[k] = Vector3(x, y + 1.5f, z); talk_d[k] = d2; }
		}
	}
	if (wc) {
		if (ncn > 0) rs->multimesh_set_buffer(cone_mm, cone_buf);
		if (ncn != cone_shown) { rs->multimesh_set_visible_instances(cone_mm, ncn); rs->instance_set_visible(cone_inst, ncn > 0); cone_shown = ncn; }
	}
	if (ws) {
		if (nsg > 0) rs->multimesh_set_buffer(sign_mm, sign_buf);
		if (nsg != sign_shown) { rs->multimesh_set_visible_instances(sign_mm, nsg); rs->instance_set_visible(sign_inst, nsg > 0); sign_shown = nsg; }
	}
	const int counts[2] = { nu, ntw };
	for (int k = 0; k < 2; k++) {
		if (counts[k] > 0) rs->multimesh_set_buffer(prop_mm[k], prop_buf[k]);
		if (counts[k] != prop_shown[k]) { rs->multimesh_set_visible_instances(prop_mm[k], counts[k]); rs->instance_set_visible(prop_inst[k], counts[k] > 0); prop_shown[k] = counts[k]; }
	}
	for (int k = 0; k < 2; k++) {
		if (!murmur[k]) continue;
		const bool on = talk_d[k] < 22.0f * 22.0f;
		if (on) { murmur[k]->set_global_position(talk[k]); if (!murmur[k]->is_playing()) murmur[k]->play((float)(k * 7)); }
		else if (murmur[k]->is_playing()) murmur[k]->stop();
	}
	cnt.umbrellas += nu;
}

// The capsules stand on the people nearest the player (within 8 m): he bumps into them.
void CityCrowd::_physics_process(double p_delta) {
	pm::Scope _pm(pm::CROWD_PHYS);   // (the slow-frame marks, perf_marks.h)
	if (strike_due) {      // the player's blow (player_fight): the damage system's sweep, where the world can be asked
		strike_due = false;
		Object *by = strike_by ? ObjectDB::get_instance(ObjectID(strike_by)) : nullptr;
		if (by && is_inside_tree()) if (Object *dmg = get_tree()->get_first_node_in_group("city_damage")) dmg->call("strike", strike_a, strike_b, 0.1, 10.0, 1, by);
	}
	if (crowd) for (Actor &a : actors) {   // the actors' ground (actors_update): here, where the world's collision can be asked
		a.ground_t -= (float)p_delta;
		if (a.ground_t > 0.0f || a.seated) continue;
		a.ground_t = 0.25f;
		const int i = crowd->find(a.walker);
		if (i < 0 || crowd->mode[i] == pc::M_BODY) continue;
		const float gy = ground_y(Vector3(crowd->x[i], crowd->y[i], crowd->z[i]), crowd->y[i]);
		if (std::fabs(gy - crowd->y[i]) < 1.0f) { crowd->y[i] = gy; crowd->py[i] = gy; }
	}
#ifdef TRAV_IN_GAME
	// the new bodies (city_crowd_trav.cpp): here, not after near_update in the drawn frame: they ask the ground where a body is
	// set down, and on the phone the world's collision answers only in the physics step (28 Nov: asked in the frame, no new
	// body was ever shown there)
	// once a drawn frame, on the first physics step after it (a slow frame is followed by several steps: run on each, its
	// cost grew with the slowness, 28 Nov night)
	if (ready && trav_due) { trav_due = false; trav_people_update(); }
	if (ready && react_on) react_physics(p_delta);      // (30 Nov, active_rag: city_crowd_react.cpp)
#endif
	if (!extras || !ready) return;
	cap_steps++;
	PhysicsServer3D *ps = PhysicsServer3D::get_singleton();
	int pick[CAPSULES]; float pd[CAPSULES]; int n = 0;
	if (crowd->has_player) {
		for (int i = 0; i < crowd->hi; i++) {
			// (a person in his balancing body too, while he stands: Yasin, 20 Nov: "we can just pass thru npcs": bumped, a person
			// was handed to his body and his capsule went, and the player walked through him)
			if (!crowd->alive[i] || (crowd->flags[i] & pc::F_HIDDEN)) continue;
			const float dx = crowd->x[i] - crowd->pl_x, dz = crowd->z[i] - crowd->pl_z, d2 = dx * dx + dz * dz;
			if (d2 > 64.0f) continue;
#ifdef TRAV_IN_GAME
			if (trav_people) {   // (with the new people only the seen ones are there to bump into: an unseen walker has no capsule)
				bool seen = false;
				for (size_t k = 0; k < near_pool.size() && k < trav_pool.size(); k++) if (near_pool[k].walker == crowd->id[i] && trav_pool[k].body && trav_pool[k].body->is_visible()) seen = true;
				if (!seen) continue;
			}
#endif
			int at = n < CAPSULES ? n++ : -1;
			if (at < 0) { int worst = 0; for (int q = 1; q < CAPSULES; q++) if (pd[q] > pd[worst]) worst = q; if (pd[worst] > d2) at = worst; }
			if (at >= 0) { pick[at] = i; pd[at] = d2; }
		}
	}
	for (int k = 0; k < CAPSULES; k++) {
		if (k < n) {
			const int i = pick[k];
			const bool low = crowd->mode[i] == pc::M_STAY && (crowd->act[i] == pc::A_LIE_BACK || crowd->act[i] == pc::A_LIE_FRONT);
			Vector3 at(crowd->x[i], crowd->y[i] + (low ? -0.5f : 0.85f), crowd->z[i]);
			bool keep = true;
#ifdef TRAV_IN_GAME
			bool by_rag = false;
			if (react_on) by_rag = react_capsule(crowd->id[i], at, keep);   // (30 Nov, active_rag: on the new body he is drawn as, his ragdoll's pelvis while it has him; lying, none)
			if (by_rag) {} else
#endif
			if (crowd->mode[i] == pc::M_BODY) {   // on his body: where it is, while it stands (lying, nothing to bump)
				keep = false;
				for (const Near &nb : near_pool) {
					if (nb.walker != crowd->id[i] || !nb.ped) continue;
					const Vector3 b = nb.ped->body_at();
					if (b.y - crowd->y[i] > 0.6f) { at = Vector3(b.x, crowd->y[i] + 0.85f, b.z); keep = true; }
				}
			}
			if (keep) { ps->body_set_state(cap_body[k], PhysicsServer3D::BODY_STATE_TRANSFORM, Transform3D(Basis(), at)); cap_on[k] = true; }
			else if (cap_on[k]) { ps->body_set_state(cap_body[k], PhysicsServer3D::BODY_STATE_TRANSFORM, Transform3D(Basis(), Vector3(0, -900.0f - k * 4.0f, 0))); cap_on[k] = false; }
		} else if (cap_on[k]) {
			ps->body_set_state(cap_body[k], PhysicsServer3D::BODY_STATE_TRANSFORM, Transform3D(Basis(), Vector3(0, -900.0f - k * 4.0f, 0)));
			cap_on[k] = false;
		}
	}
}

} // namespace godot
