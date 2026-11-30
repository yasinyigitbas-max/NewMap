// THE MIDDLE TIER OF THE CROWD (29 Nov 2026; Yasin: "triangle people are still there. fix it for good. i just saw them
// snap into near people. maybe not only far but also mid tier npcs are suffering from that bug").
// Before: the nearest near_max people were full bodies (TravBody + the Meshy body, 1-1.5 ms of CPU each on the phone) and
// EVERYBODY else, a metre from the camera or 200 m off, was a far figure: ~700 triangles of vertex colour, in one of 8 walk
// poses. In the busy centre 67-82 people are within 50 m, so people a few metres away were triangle figures and snapped
// into a full body when one came free.
// Now, with the new people on:
//   FULL    the nearest near_max (the rig: 8), as before
//   MIDDLE  everybody else within mid_out m: the same Meshy body as his full body (the far table's body: one name in all
//           three tiers), cut to ~3,000 triangles, its own picture, skinned on the GPU from a baked table (24 walk frames,
//           16 jog, a 16-frame standing loop, still poses), its walk phase moving with his own steps. ONE draw for all.
//   FAR     beyond mid_in m only; between mid_in and mid_out the far and the middle figure dissolve into each other (the
//           same screen-door number in both shaders: every pixel is one or the other).
// The hand-offs: a full body taking over is set down where its walker is; for mid_hand_s s the middle figure dissolves
// out over it, drawn at the full body's own place, in the full body's own walk phase (read off its feet). Handing back,
// the full body stays seen for mid_hand_s s (city_crowd_trav.cpp) while the middle figure dissolves in over it the same
// way; after that the middle figure eases from where the body stood to where its walker is (a second).
// Every number here is mine; none is the study's.
#include "city_crowd.h"
#include "perf_marks.h"
#include "ped_crowd.h"

#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/rendering_server.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/shader.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/texture_layered.hpp>
#include <godot_cpp/classes/world3d.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <cmath>

using namespace godot;

bool CityCrowd::load_mid() {
	if (mid_on) return true;
	if (!gfx || !mid_want) return false;
	Ref<FileAccess> f = FileAccess::open_compressed(mid_dir + String("mid_people.bin"), FileAccess::READ, FileAccess::COMPRESSION_ZSTD);
	if (f.is_null() || f->get_32() != 0x3244494Du) { UtilityFunctions::push_warning("CityCrowd: no middle tier (", mid_dir, "mid_people.bin): run tools/city/traffic/make_people_mid.gd"); return false; }
	const int tw = (int)f->get_32(), th = (int)f->get_32(), n = (int)f->get_32(), frames = (int)f->get_32(), most = (int)f->get_32(), most2 = (int)f->get_32();
	if (tw <= 0 || th <= 0 || n <= 0 || n > 48 || frames <= 0 || frames > 127 || most <= 0) { UtilityFunctions::push_error("CityCrowd: ", mid_dir, "mid_people.bin is of another make"); return false; }
	for (int c = 0; c < 7; c++) { mid_clip[c][0] = (int)f->get_32(); mid_clip[c][1] = (int)f->get_32(); }
	mid_walk_m = f->get_float(); mid_walk_s = f->get_float(); mid_jog_m = f->get_float(); mid_jog_s = f->get_float(); mid_idle_s = f->get_float();
	if (!(mid_walk_m > 0.3f)) mid_walk_m = 1.45f;
	if (!(mid_jog_m > 0.5f)) mid_jog_m = 2.4f;
	if (!(mid_idle_s > 0.5f)) mid_idle_s = 8.0f;
	PackedFloat32Array heads; heads.resize(288); heads.fill(0.0f);
	mid_bodies.clear();
	int bones = 0;
	for (int k = 0; k < n; k++) {
		MidBody b;
		b.id = f->get_pascal_string(); b.female = (int)f->get_32(); b.height = f->get_float();
		b.nv = (int)f->get_32(); b.nc = (int)f->get_32(); b.nb = (int)f->get_32();
		const int rv = (int)f->get_32(), rc = (int)f->get_32(), rm = (int)f->get_32();
		b.nc2 = (int)f->get_32(); const int rc2 = (int)f->get_32();
		const int nf = (int)f->get_32();
		for (int q = 0; q + 2 < nf; q += 3) { const float x = f->get_float(), y = f->get_float(), z = f->get_float(); b.feet.push_back(Vector3(x, y, z)); }
		if (nf % 3) for (int q = 0; q < nf % 3; q++) f->get_float();
		if (k < 48) { heads[6 * k] = (float)b.nc; heads[6 * k + 1] = (float)rv; heads[6 * k + 2] = (float)rc; heads[6 * k + 3] = (float)rm; heads[6 * k + 4] = (float)b.nc2; heads[6 * k + 5] = (float)rc2; }
		if (bones && b.nb != bones) { UtilityFunctions::push_error("CityCrowd: the middle tier's bodies have different bone counts"); return false; }
		bones = b.nb;
		mid_bodies.push_back(b);
	}
	const PackedByteArray px = f->get_buffer((int64_t)tw * th * 8);
	if (px.size() != (int64_t)tw * th * 8) { UtilityFunctions::push_error("CityCrowd: ", mid_dir, "mid_people.bin is cut short"); return false; }
	ResourceLoader *rl = ResourceLoader::get_singleton();
	Ref<Shader> sh = rl->load(mid_dir + String("mid_person.gdshader"));
	Ref<Resource> alb = rl->load(mid_dir + String("tex/mid_albedo.jpg"));
	if (sh.is_null() || alb.is_null() || !Object::cast_to<TextureLayered>(alb.ptr())) { UtilityFunctions::push_error("CityCrowd: the middle tier's shader or pictures are missing or not imported (", mid_dir, ")"); return false; }
	// far body -> middle body, by name (the far table's order is the middle table's, but a name is the proof)
	mid_of_far.assign(far_ids.size(), -1);
	for (size_t a = 0; a < far_ids.size(); a++)
		for (size_t b = 0; b < mid_bodies.size(); b++) if (mid_bodies[b].id == far_ids[a]) mid_of_far[a] = (int)b;
	int missing = 0;
	for (int m : mid_of_far) missing += m < 0;
	if (far_ids.empty() || missing) UtilityFunctions::push_warning("CityCrowd: ", missing, " of ", (int)far_ids.size(), " far bodies have no middle-tier body: those walkers stay far figures until a full body is theirs");
	mid_tex = ImageTexture::create_from_image(Image::create_from_data(tw, th, false, Image::FORMAT_RGBAH, px));
	mat_mid.instantiate(); mat_mid->set_shader(sh);
	mat_mid->set_shader_parameter("mid_tex", mid_tex); mat_mid->set_shader_parameter("albedo_arr", alb);
	mat_mid->set_shader_parameter("heads", heads); mat_mid->set_shader_parameter("bones", bones);
	mat_mid->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out));
	mat_mid->set_shader_parameter("split_band", Vector2((float)mid_split0, (float)mid_split1));
	mat_mid2 = mat_mid->duplicate();
	mat_mid2->set_shader_parameter("low_level", true);
	mid_mask = Ref<Texture2DArray>();
	dye_apply();      // (30 Nov: the clothes' tables)
	// the two meshes: as many corners as the largest body has, near and far level (positions come from the table)
	auto corners_mesh = [](int p_n) {
		PackedVector3Array v, nn; PackedVector2Array uv;
		v.resize(p_n); nn.resize(p_n); uv.resize(p_n);
		for (int k = 0; k < p_n; k++) { v[k] = Vector3(); nn[k] = Vector3(0, 1, 0); uv[k] = Vector2(); }
		Array arr; arr.resize(Mesh::ARRAY_MAX);
		arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = nn; arr[Mesh::ARRAY_TEX_UV] = uv;
		Ref<ArrayMesh> am; am.instantiate();
		am->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
		am->set_custom_aabb(AABB(Vector3(-1.4f, -0.3f, -1.4f), Vector3(2.8f, 2.6f, 2.8f)));
		return am;
	};
	mid_mesh = corners_mesh(most); mid_mesh2 = corners_mesh(std::max(most2, 3));
	RenderingServer *rs = RenderingServer::get_singleton();
	auto batch = [&](RID &r_mm, RID &r_inst, const Ref<Mesh> &p_mesh, const Ref<ShaderMaterial> &p_mat) {
		r_mm = rs->multimesh_create();
		rs->multimesh_allocate_data(r_mm, MID_MAX, RenderingServer::MULTIMESH_TRANSFORM_3D, false, true);
		rs->multimesh_set_mesh(r_mm, p_mesh->get_rid());
		rs->multimesh_set_visible_instances(r_mm, 0);
		r_inst = rs->instance_create2(r_mm, get_world_3d()->get_scenario());
		rs->instance_set_custom_aabb(r_inst, AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000)));
		rs->instance_geometry_set_material_override(r_inst, p_mat->get_rid());
		rs->instance_geometry_set_cast_shadows_setting(r_inst, RenderingServer::SHADOW_CASTING_SETTING_OFF);
		rs->instance_set_visible(r_inst, false);
	};
	batch(mid_mm, mid_inst, mid_mesh, mat_mid);
	batch(mid_mm2, mid_inst2, mid_mesh2, mat_mid2);
	mid_buf.resize((int64_t)MID_MAX * ROW); mid_buf.fill(0.0f);
	mid_buf2.resize((int64_t)MID_MAX * ROW); mid_buf2.fill(0.0f);
	mid_rows.assign(pc::MAX_PEDS, MidRow());
	mid_shown = 0;
	// the far figures dissolve into the middle tier over the same band (rb_person.gdshader: drawn where dn < f)
	if (mat_far.is_valid()) mat_far->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out));
	mid_on = true;
	// (a full body is taken within near_r + near_fade m and given back past 4 m more: all of it inside the middle figure's
	// solid range, so a hand-back never happens where the middle figure is dissolving into the far card)
	near_r = std::min(near_r, std::max(mid_in - near_fade - 4.0, 6.0));
	load_imp();
	UtilityFunctions::print("CityCrowd: the middle tier on (", n, " bodies, ", frames, " frames, up to ", most / 3, " triangles a body near, ", most2 / 3, " from ", mid_split0, "-", mid_split1, " m; the far figure only beyond ", mid_in, "-", mid_out, " m)");
	return true;
}

int CityCrowd::far_body_of(int i) const {
	float pr[4]; int body; float sc;
	person_of(i, pr, body, sc);
	if (!far_new) return -1;
	// (29 Nov, merge of the parks session's cast into the middle tier) his cast's body (by where he is and the hour,
	// city_crowd_cast.cpp) when the roles table has one: his card, middle figure and full body are then all that person
	const int cr = const_cast<CityCrowd *>(this)->cast_of(i);
	if (cr >= 0 && cr < (int)cast_roles.size() && cast_roles[(size_t)cr].far < 0) {   // (30 Nov night) the cast loaded before the far table: its body's place in the table, now
		CastRole &c = const_cast<CityCrowd *>(this)->cast_roles[(size_t)cr];
		for (size_t f = 0; f < far_ids.size(); f++) if (far_ids[f] == c.id) { c.far = (int)f; break; }
	}
	if (cr >= 0 && cr < (int)cast_roles.size() && cast_roles[(size_t)cr].far >= 0) return cast_roles[(size_t)cr].far;
	if (body < 0 || body >= (int)far_map.size()) return -1;
	return far_map[(size_t)body];
}

// (29 Nov night, perf-2x) the crowd meta "perf" (the rig's --perf=N; 0 = as before), the camera's look along the ground,
// whether the frame rate is held at 35 or less, and (PERF_MID_CULL) the camera's frustum: once a frame, from _process.
void CityCrowd::perf_read(Camera3D *p_cam) {
	static const StringName PERF("perf");
	trav_perf = has_meta(PERF) ? (int)(int64_t)get_meta(PERF) : 0;
	{ const int mf = Engine::get_singleton()->get_max_fps(); trav_capped = mf > 0 && mf <= 35; }
	perf_fr_ok = false;
	if (!p_cam) return;
	Vector3 f = -p_cam->get_global_transform().basis.get_column(2); f.y = 0.0f;
	const float l = f.length();
	trav_cam_fwd = l > 1e-4f ? f / l : Vector3(0, 0, -1);
	if (trav_perf & PERF_MID_CULL) {
		const TypedArray<Plane> fr = p_cam->get_frustum();
		if (fr.size() == 6) { for (int k = 0; k < 6; k++) perf_fr[k] = fr[k]; perf_fr_ok = true; }
	}
}

void CityCrowd::mid_put(float *r, const Transform3D &p_xf, int p_body, float p_frame, int p_start, int p_len, float p_op, int p_dye) const {
	const Basis &b = p_xf.basis;
	r[0] = b.rows[0].x; r[1] = b.rows[0].y; r[2] = b.rows[0].z; r[3] = p_xf.origin.x;
	r[4] = b.rows[1].x; r[5] = b.rows[1].y; r[6] = b.rows[1].z; r[7] = p_xf.origin.y;
	r[8] = b.rows[2].x; r[9] = b.rows[2].y; r[10] = b.rows[2].z; r[11] = p_xf.origin.z;
	r[12] = (float)(p_body + 64 * p_dye); r[13] = p_frame;   // (30 Nov: + 64 * his clothes' code, mid_person.gdshader)
	// (PLAYTEST_R11 #28) the loop and the opacity: the clothes edit left these two inside the comment above, so every
	// middle figure had opacity 0 and the shader discarded all of him (people within ~30 m were not drawn at all)
	r[14] = (float)(p_start + 128 * std::max(p_len, 1)); r[15] = p_op;
}

float CityCrowd::mid_phase_of(int p_body, Skeleton3D *p_sk, int p_lf, int p_rf, bool p_jog) const {
	if (!p_sk || p_lf < 0 || p_rf < 0 || p_body < 0 || p_body >= (int)mid_bodies.size()) return -1.0f;
	const MidBody &B = mid_bodies[(size_t)p_body];
	const int c = p_jog ? 1 : 0, n = mid_clip[c][1];
	const int f0 = p_jog ? mid_clip[0][1] : 0;      // (the feet are stored walk frames first, then jog frames)
	if (n <= 1 || f0 + n > (int)B.feet.size()) return -1.0f;
	const Vector3 d = p_sk->get_bone_global_pose(p_lf).origin - p_sk->get_bone_global_pose(p_rf).origin;
	int best = 0; float bd = 1e9f;
	for (int q = 0; q < n; q++) { const float e = (B.feet[(size_t)(f0 + q)] - d).length_squared(); if (e < bd) { bd = e; best = q; } }
	return ((float)best + 0.5f) / (float)n;
}

void CityCrowd::mid_walker(int i, const Vector3 &p_at, float p_yaw, int p_pose, int p_slot, bool p_leaving, float p_d2, int &n_mid) {
	pm::Scope _pm(pm::CROWD_MID);   // (the slow-frame marks, perf_marks.h; 29 Nov drive-cost)
	if (i < 0 || i >= (int)mid_rows.size()) return;
	MidRow &R = mid_rows[(size_t)i];
	const int id = crowd->id[i];
	const float dt = (float)std::min(std::max(draw_dt, 0.0), 0.1);
	const bool moving = p_pose < 8;
	const bool jog = moving && crowd->v[i] > 1.9f;
	if (R.id != id) { R = MidRow(); R.id = id; R.ph = std::fmod(crowd->odo[i], jog ? mid_jog_m : mid_walk_m) / (jog ? mid_jog_m : mid_walk_m); R.op = 1.0f; }
	// his walk phase moves with his own steps as drawn (the brain's odometer moves 20 times a second: a stutter)
	if (R.has_last && moving) {
		const float dx = p_at.x - R.last.x, dz = p_at.z - R.last.z, d = std::min(std::sqrt(dx * dx + dz * dz), 1.0f);
		R.ph = R.ph + d / (jog ? mid_jog_m : mid_walk_m);
		R.ph -= std::floor(R.ph);
	}
	R.last = p_at; R.has_last = true;
	const int fb_i = far_body_of(i);
	const int mb = fb_i >= 0 && fb_i < (int)mid_of_far.size() ? mid_of_far[(size_t)fb_i] : -1;
	const int dye = clothes_dye && fb_i >= 0 && fb_i < (int)far_dye_mode.size() ? dye_code(i, far_dye_mode[(size_t)fb_i]) : 0;   // (30 Nov)
	// what he shows: a loop and where in it, or a still pose
	int clip = 2;
	switch (p_pose) {
		case 9: clip = 3; break;
		case 12: clip = 4; break;
		case 10: clip = 5; break;
		case 11: clip = 6; break;
		default: clip = moving ? (jog ? 1 : 0) : 2; break;
	}
	const int start = mid_clip[clip][0], len = std::max(mid_clip[clip][1], 1);
	float frame = (float)start;
	if (clip <= 1) frame = (float)start + R.ph * (float)len;
	else if (clip == 2) { const float u = (float)(own_clock / (double)mid_idle_s) + (float)((crowd->look[i] >> 9) % 97u) / 97.0f; frame = (float)start + (u - std::floor(u)) * (float)len; }
	// (the near level within mid_split1 m, the far level from mid_split0 m: both in the band, dissolving)
	const bool lv_near = p_d2 < (float)(mid_split1 * mid_split1), lv_far = p_d2 > (float)(mid_split0 * mid_split0);
	auto put = [&](const Transform3D &xf, float op) {
		if (mb < 0 || op <= 0.001f) return;
		// (perf-2x PERF_MID_CULL) the batch's bounds are the whole island, so the renderer never culls a figure: one out of
		// the camera's frustum (a 1.3 m ball round his middle, wholly outside one plane) is not put in the batch at all
		if (perf_fr_ok) {
			const Vector3 c = xf.origin + Vector3(0, 0.9f, 0);
			bool out = false;
			for (int k = 0; k < 6 && !out; k++) out = perf_fr[k].distance_to(c) > 1.3f;
			if (out) return;
		}
		const float fr = std::min(frame, (float)(start + len) - 0.001f);
		bool any = false;
		if (lv_near && n_mid < MID_MAX) { mid_put(mid_buf.ptrw() + (size_t)n_mid * ROW, xf, mb, fr, start, len, std::min(op, 1.0f), dye); n_mid++; any = true; }
		if (lv_far && n_mid2 < MID_MAX) { mid_put(mid_buf2.ptrw() + (size_t)n_mid2 * ROW, xf, mb, fr, start, len, std::min(op, 1.0f), dye); n_mid2++; mid2_drawn++; any = true; }
		if (!any) return;
		mid_drawn++;
		mid_within_10 += p_d2 < 100.0f; mid_within_24 += p_d2 < 576.0f;
	};
	const Transform3D own(Basis(Vector3(0, 1, 0), p_yaw), p_at);
#ifdef TRAV_IN_GAME
	if (p_slot >= 0 && p_slot < (int)trav_pool.size()) {
		TravNb &t = trav_pool[(size_t)p_slot];
		trav_frame(t);
		const Transform3D bx = t.mroot ? t.mroot->get_global_transform() : own;
		if (moving && t.msk) { const float ph = mid_phase_of(mb, t.msk, t.lf, t.rf, jog); if (ph >= 0.0f) { R.ph = ph; frame = (float)start + R.ph * (float)len; } }
		if (!p_leaving) {
			// FULL: his body is seen; the middle figure he was dissolves out over it
			if (!R.full) { R.full = true; hand_in++; R.op = R.drawn ? 1.0f : 0.0f; }
			if (R.op > 0.0f) { put(bx, R.op); R.op -= dt / (float)mid_hand_s; }
			R.off = Vector3(); R.off_yaw = 0.0f; R.drawn = false;
			full_drawn++;
			return;
		}
		// HANDING BACK: the body is still seen, the middle figure dissolves in over it, where it is
		if (R.full) { R.full = false; hand_out++; R.op = 0.0f; }
		R.op = std::min(1.0f, R.op + dt / (float)mid_hand_s);
		put(bx, R.op);
		R.off = bx.origin - p_at; R.off.y = 0.0f;
		{ const Vector3 fz = bx.basis.get_column(2); R.off_yaw = std::remainder(std::atan2(fz.x, fz.z) - p_yaw, 6.2831853f); }
		R.drawn = true;
		return;
	}
#endif
	if (R.full) { R.full = false; hand_out_cut++; }      // (its body went at once: no dissolve was possible)
	// the middle figure of his own: where he is (eased from where his full body stood, after a hand-back)
	const float k = std::exp(-3.0f * dt);
	R.off *= k; R.off_yaw *= k;
	if (R.off.length_squared() > 4.0f) { R.off = Vector3(); R.off_yaw = 0.0f; }
	R.op = 1.0f;
	R.drawn = p_d2 < (float)(mid_out * mid_out);
	if (!R.drawn) return;
	put(Transform3D(Basis(Vector3(0, 1, 0), p_yaw + R.off_yaw), p_at + R.off), 1.0f);
}

// The far cards (29 Nov): their pictures and how they are cut (make_people_imp.gd's imp_meta.json), one MultiMesh of
// quads. Bodies by name: the same order as the far table, checked.
bool CityCrowd::load_imp() {
	if (imp_on) return true;
	const Variant mv = JSON::parse_string(FileAccess::get_file_as_string(imp_dir + String("imp_meta.json")));
	if (mv.get_type() != Variant::DICTIONARY) { UtilityFunctions::push_warning("CityCrowd: no far cards (", imp_dir, "imp_meta.json): run tools/city/traffic/make_people_imp.gd; the far crowd stays the old far figures"); return false; }
	const Dictionary m = mv;
	const Array ids = m.get("bodies", Array());
	if (ids.size() != (int64_t)far_ids.size()) { UtilityFunctions::push_error("CityCrowd: the far cards are of other bodies than the far table"); return false; }
	for (int k = 0; k < ids.size(); k++) if (String(ids[k]) != far_ids[(size_t)k]) { UtilityFunctions::push_error("CityCrowd: the far cards' bodies are in another order than the far table's"); return false; }
	ResourceLoader *rl = ResourceLoader::get_singleton();
	Ref<Shader> sh = rl->load(imp_dir + String("imp_person.gdshader"));
	Ref<Resource> alb = rl->load(imp_dir + String("imp_albedo.png"));
	if (sh.is_null() || alb.is_null() || !Object::cast_to<TextureLayered>(alb.ptr())) { UtilityFunctions::push_error("CityCrowd: the far cards' shader or pictures are missing or not imported (", imp_dir, ")"); return false; }
	const Array cell = m.get("cell", Array()), lay = m.get("layer", Array());
	mat_imp.instantiate(); mat_imp->set_shader(sh);
	mat_imp->set_shader_parameter("albedo_arr", alb);
	mat_imp->set_shader_parameter("cell", Vector2i((int)cell[0], (int)cell[1]));
	mat_imp->set_shader_parameter("layer_px", Vector2i((int)lay[0], (int)lay[1]));
	mat_imp->set_shader_parameter("cols", (int)m.get("cols", 10));
	mat_imp->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out));
	{   // (30 Nov) the cards' clothes masks (make_people_imp.gd --mask), if made: the cards re-dyed as the bodies are
		const String mp = imp_dir + String("imp_mask.png");
		if (rl->exists(mp)) { Ref<Resource> mk = rl->load(mp); if (mk.is_valid() && Object::cast_to<TextureLayered>(mk.ptr())) mat_imp->set_shader_parameter("mask_arr", mk); }
	}
	{   // one quad, 1 m across and 2 m up from the feet (the shader turns it)
		PackedVector3Array v; v.push_back(Vector3(-0.5f, 0, 0)); v.push_back(Vector3(0.5f, 0, 0)); v.push_back(Vector3(0.5f, 2, 0)); v.push_back(Vector3(-0.5f, 2, 0));
		PackedVector3Array nn; for (int k = 0; k < 4; k++) nn.push_back(Vector3(0, 0, 1));
		PackedInt32Array ix; for (int q : { 0, 2, 1, 0, 3, 2 }) ix.push_back(q);
		Array arr; arr.resize(Mesh::ARRAY_MAX);
		arr[Mesh::ARRAY_VERTEX] = v; arr[Mesh::ARRAY_NORMAL] = nn; arr[Mesh::ARRAY_INDEX] = ix;
		Ref<ArrayMesh> am; am.instantiate();
		am->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, arr);
		am->set_custom_aabb(AABB(Vector3(-1.2f, -0.2f, -1.2f), Vector3(2.4f, 2.4f, 2.4f)));
		imp_mesh = am;
	}
	RenderingServer *rs = RenderingServer::get_singleton();
	imp_mm = rs->multimesh_create();
	rs->multimesh_allocate_data(imp_mm, pc::MAX_PEDS, RenderingServer::MULTIMESH_TRANSFORM_3D, false, true);
	rs->multimesh_set_mesh(imp_mm, imp_mesh->get_rid());
	rs->multimesh_set_visible_instances(imp_mm, 0);
	imp_inst = rs->instance_create2(imp_mm, get_world_3d()->get_scenario());
	rs->instance_set_custom_aabb(imp_inst, AABB(Vector3(-4000, -200, -4000), Vector3(8000, 600, 8000)));
	rs->instance_geometry_set_material_override(imp_inst, mat_imp->get_rid());
	rs->instance_geometry_set_cast_shadows_setting(imp_inst, RenderingServer::SHADOW_CASTING_SETTING_OFF);
	rs->instance_set_visible(imp_inst, false);
	imp_buf.resize((int64_t)pc::MAX_PEDS * ROW); imp_buf.fill(0.0f);
	imp_on = true;
	UtilityFunctions::print("CityCrowd: the far crowd as cards of the bodies (", ids.size(), " bodies; from ", mid_in, "-", mid_out, " m)");
	return true;
}
