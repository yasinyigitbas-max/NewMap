// CLOTHES OF MANY COLOURS (30 Nov; Yasin: "Make sure the npcs other than who need to wear uniforms have color variations
// in their clothes to avoid being repetitive"). 47 Meshy bodies walk the whole island, so the same white T-shirt and
// blue jeans came by again and again. Now everybody whose body is not a uniform (police, medics, shop and bar staff,
// trades in their work clothes, the mime, the hobo and the beggar: tools/people/make_clothes_masks.py UNIFORM) wears his
// body's top and bottoms re-dyed in his own colours, the old figures' way (rb_person.gdshader): the garment's texels take
// the person's colour times the picture's own light against the garment's mean, so folds, seams and shade stay.
//   - which texels are the top and which the bottoms: characters/meshy_clothes/<id>_clothes.png (G, B), found once by
//     make_clothes_masks.py from each body's picture and where on the body each texel sits; clothes.json per body
//   - whose colours: his look (the same bits the far figures always used: top (h >> 8) % 24, bottoms (h >> 13) % 16 of
//     the casual colours, the suits' colours for the office people), 3 people in 4 (the 4th wears his body as made)
//   - every tier the same person in the same colours: the full body (a dye material on its mesh, trav_dye), the middle
//     figure (INSTANCE_CUSTOM.x + 64 * code, mask array mid_mask), the far card (INSTANCE_CUSTOM.w, imp_mask.png) and the
//     old far figure (its corners carry their garment, rb_person.gdshader)
// Off (the crowd meta clothes_dye / --clothesdye not set): every code is 0 and every body is drawn as made.
#include "city_crowd.h"
#include "ped_crowd.h"
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/shader.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/texture2d.hpp>
#include <godot_cpp/classes/texture2d_array.hpp>
#include <godot_cpp/classes/base_material3d.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

using namespace godot;

namespace {
// (city_crowd.cpp's tables, sRGB: the casual tops and bottoms are their first 24 and 16)
const float DYE_TOPS[24][3] = { { 0.95f, 0.95f, 0.93f }, { 0.08f, 0.11f, 0.24f }, { 0.82f, 0.72f, 0.52f }, { 0.45f, 0.3f, 0.6f }, { 0.2f, 0.55f, 0.56f }, { 0.06f, 0.06f, 0.07f }, { 0.72f, 0.16f, 0.14f }, { 0.35f, 0.5f, 0.75f },
	{ 0.55f, 0.6f, 0.35f }, { 0.9f, 0.78f, 0.3f }, { 0.95f, 0.6f, 0.55f }, { 0.42f, 0.42f, 0.44f }, { 0.25f, 0.35f, 0.25f }, { 0.6f, 0.75f, 0.88f }, { 0.85f, 0.45f, 0.2f }, { 0.55f, 0.25f, 0.35f },
	{ 0.88f, 0.86f, 0.8f }, { 0.15f, 0.25f, 0.45f }, { 0.7f, 0.7f, 0.72f }, { 0.3f, 0.2f, 0.15f }, { 0.95f, 0.85f, 0.7f }, { 0.4f, 0.65f, 0.5f }, { 0.8f, 0.3f, 0.5f }, { 0.2f, 0.2f, 0.22f } };
const float DYE_BOTTOMS[16][3] = { { 0.22f, 0.33f, 0.52f }, { 0.35f, 0.45f, 0.62f }, { 0.62f, 0.54f, 0.38f }, { 0.06f, 0.06f, 0.07f }, { 0.7f, 0.35f, 0.15f }, { 0.4f, 0.4f, 0.42f }, { 0.15f, 0.2f, 0.32f }, { 0.85f, 0.83f, 0.78f },
	{ 0.3f, 0.32f, 0.22f }, { 0.5f, 0.4f, 0.3f }, { 0.18f, 0.18f, 0.2f }, { 0.55f, 0.6f, 0.7f }, { 0.6f, 0.2f, 0.18f }, { 0.25f, 0.4f, 0.55f }, { 0.72f, 0.68f, 0.6f }, { 0.1f, 0.12f, 0.2f } };
const float DYE_SUITS[8][3] = { { 0.1f, 0.13f, 0.24f }, { 0.2f, 0.2f, 0.22f }, { 0.38f, 0.38f, 0.4f }, { 0.3f, 0.22f, 0.16f }, { 0.06f, 0.06f, 0.07f }, { 0.62f, 0.55f, 0.42f }, { 0.15f, 0.22f, 0.18f }, { 0.3f, 0.1f, 0.12f } };

PackedVector3Array tab(const float (*c)[3], int n) {
	PackedVector3Array a;
	for (int k = 0; k < n; k++) a.push_back(Vector3(c[k][0], c[k][1], c[k][2]));
	return a;
}

// the full body's material: the Meshy picture as its own StandardMaterial3D draws it (roughness 0.85), the garments re-dyed
const char *const NEAR_DYE_SHADER = R"(shader_type spatial;
render_mode cull_back;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform sampler2D mask_tex : filter_linear_mipmap;
uniform vec3 top_col = vec3(1.0);
uniform vec3 bot_col = vec3(1.0);
uniform vec2 lums = vec2(0.5);
uniform float roughness = 0.85;
vec3 dye_s(vec3 c) { return pow(max(c, vec3(0.0)), vec3(1.0 / 2.2)); }
vec3 dye_l(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
void fragment() {
	vec3 c = texture(albedo_tex, UV).rgb;
	vec4 m = texture(mask_tex, UV);
	float wt = m.g, wb = m.b;
	if (wt + wb > 0.004) {
		vec3 s = dye_s(c);
		float lum = (s.r + s.g + s.b) / 3.0;
		float rt = mix(1.0, clamp(lum / max(lums.x, 0.03), 0.4, 1.12), mix(0.35, 0.85, smoothstep(0.06, 0.3, lums.x)));
		float rb = mix(1.0, clamp(lum / max(lums.y, 0.03), 0.4, 1.12), mix(0.35, 0.85, smoothstep(0.06, 0.3, lums.y)));
		vec3 dy = (clamp(top_col * rt, 0.0, 1.0) * wt + clamp(bot_col * rb, 0.0, 1.0) * wb) / max(wt + wb, 1e-3);
		c = dye_l(mix(s, dy, clamp(wt + wb, 0.0, 1.0)));
	}
	ALBEDO = c;
	ROUGHNESS = roughness;
}
)";
const int MID_MASK = 128;      // (a middle figure is at most ~60 px tall: 128 px of mask a body, 2 bytes a texel)
} // namespace

void CityCrowd::clothes_load() {
	if (clothes_read) return;
	clothes_read = true;
	const String p = "res://characters/meshy_clothes/clothes.json";
	const Variant v = JSON::parse_string(FileAccess::get_file_as_string(p));
	if (v.get_type() != Variant::DICTIONARY) { UtilityFunctions::push_warning("CityCrowd: no ", p, " (tools/people/make_clothes_masks.py): nobody's clothes are re-dyed"); return; }
	const Dictionary d = v;
	const Array keys = d.keys();
	for (int k = 0; k < keys.size(); k++) {
		const Dictionary b = d[keys[k]];
		ClothesOf c;
		const bool kept = (bool)b.get("uniform", false) || (double)b.get("top_share", 0.0) + (double)b.get("bot_share", 0.0) < 0.01;
		c.mode = kept ? 0 : ((bool)b.get("formal", false) ? 2 : 1);
		c.tl = (float)(double)b.get("top_lum", 0.5); c.bl = (float)(double)b.get("bot_lum", 0.5);
		clothes_ids.push_back(String(keys[k])); clothes_of.push_back(c);
	}
}

const CityCrowd::ClothesOf *CityCrowd::clothes_find(const String &p_id) const {
	for (size_t k = 0; k < clothes_ids.size(); k++) if (clothes_ids[k] == p_id) return &clothes_of[k];
	return nullptr;
}

// his colours: 3 people in 4 re-dyed (the far figures' old rule: (top + 3 bottoms) % 4 != 0); a beggar or a night
// resident, a sailor wears his own (as the far figures' roles did)
int CityCrowd::dye_code(int i, int p_mode) const {
	if (!clothes_dye || p_mode <= 0 || i < 0 || i >= pc::MAX_PEDS || !crowd->alive[i]) return 0;
	if ((crowd->flags[i] & pc::F_RESIDENT) || crowd->pkind[i] == pc::PK_SAILORS) return 0;
	const uint32_t h = crowd->look[i];
	const int px = (int)((h >> 8) % 24u), py = (int)((h >> 13) % 16u);
	if ((px + 3 * py) % 4 == 0) return 0;
	const int ti = p_mode == 2 ? (px + py) % 8 : px;
	return p_mode * 384 + py * 24 + ti;
}

// the tiers' tables: the far figures' per-body dye (rb_person.gdshader dye[] / top_lum / bot_lum of the new bodies), the
// middle tier's and the cards' colour tables, light means and (once) the middle tier's mask array
void CityCrowd::dye_apply() {
	if (clothes_dye) clothes_load();
	const int nf = (int)far_ids.size();
	far_dye_mode.assign((size_t)nf, 0);
	PackedFloat32Array dye, tl, bl;
	for (PackedFloat32Array *a : { &dye, &tl, &bl }) { a->resize(48); a->fill(0.0f); }
	for (int k = 0; k < nf && k < 48; k++) {
		const ClothesOf *c = clothes_dye ? clothes_find(far_ids[(size_t)k]) : nullptr;
		if (!c) continue;
		far_dye_mode[(size_t)k] = c->mode;
		dye[k] = (float)c->mode; tl[k] = c->tl; bl[k] = c->bl;
	}
	if (far_new && mat_far.is_valid()) {
		mat_far->set_shader_parameter("dye", dye); mat_far->set_shader_parameter("top_lum", tl); mat_far->set_shader_parameter("bot_lum", bl);
	}
	const PackedVector3Array tops = tab(DYE_TOPS, 24), bottoms = tab(DYE_BOTTOMS, 16), suits = tab(DYE_SUITS, 8);
	if (mat_imp.is_valid()) {   // (the cards: one layer a far body, the far table's order)
		mat_imp->set_shader_parameter("tops", tops); mat_imp->set_shader_parameter("bottoms", bottoms); mat_imp->set_shader_parameter("suits", suits);
		mat_imp->set_shader_parameter("tlum", tl); mat_imp->set_shader_parameter("blum", bl);
	}
	if (mat_mid.is_valid() && !mid_bodies.empty()) {   // (the middle tier: its own order, by name)
		PackedFloat32Array mtl, mbl;
		mtl.resize(48); mbl.resize(48); mtl.fill(0.5f); mbl.fill(0.5f);
		if (clothes_dye) {
			for (size_t b = 0; b < mid_bodies.size() && b < 48; b++)
				if (const ClothesOf *c = clothes_find(mid_bodies[b].id)) { mtl[(int64_t)b] = c->tl; mbl[(int64_t)b] = c->bl; }
			if (mid_mask.is_null()) {   // R the top, G the bottoms, 128 px a body, in the middle table's order
				ResourceLoader *rl = ResourceLoader::get_singleton();
				TypedArray<Image> layers;
				for (const MidBody &mb : mid_bodies) {
					Ref<Image> out = Image::create(MID_MASK, MID_MASK, false, Image::FORMAT_RG8);
					const String mp = String("res://characters/meshy_clothes/") + mb.id + String("_clothes.png");
					Ref<Texture2D> t = rl->exists(mp) ? Ref<Texture2D>(rl->load(mp)) : Ref<Texture2D>();
					Ref<Image> src = t.is_valid() ? t->get_image() : Ref<Image>();
					if (src.is_valid()) {
						if (src->is_compressed()) src->decompress();
						src->convert(Image::FORMAT_RGB8);
						src->resize(MID_MASK, MID_MASK, Image::INTERPOLATE_BILINEAR);
						for (int y = 0; y < MID_MASK; y++)
							for (int x = 0; x < MID_MASK; x++) { const Color c = src->get_pixel(x, y); out->set_pixel(x, y, Color(c.g, c.b, 0.0f)); }
					}
					out->generate_mipmaps();
					layers.push_back(out);
				}
				mid_mask.instantiate();
				if (mid_mask->create_from_images(layers) != OK) { UtilityFunctions::push_error("CityCrowd: the middle tier's clothes masks could not be made"); mid_mask = Ref<Texture2DArray>(); }
			}
		}
		for (Ref<ShaderMaterial> *m : { &mat_mid, &mat_mid2 }) {
			if (m->is_null()) continue;
			(*m)->set_shader_parameter("tops", tops); (*m)->set_shader_parameter("bottoms", bottoms); (*m)->set_shader_parameter("suits", suits);
			(*m)->set_shader_parameter("tlum", mtl); (*m)->set_shader_parameter("blum", mbl);
			if (mid_mask.is_valid()) (*m)->set_shader_parameter("mask_arr", mid_mask);
		}
	}
#ifdef TRAV_IN_GAME
	for (TravNb &t : trav_pool) t.dye_shown = -1;      // (the full bodies are dressed anew when next drawn)
#endif
}

int CityCrowd::get_dye_code(int p_id) {
	const int i = crowd ? crowd->find(p_id) : -1;
	if (i < 0) return -1;
	if (clothes_dye) clothes_load();
#ifdef TRAV_IN_GAME
	const ClothesOf *c = clothes_find(trav_model_for(i));
	return dye_code(i, c ? c->mode : 0);
#else
	return 0;
#endif
}

#ifdef TRAV_IN_GAME
// a full body shown for a walker: his colours on its mesh (a dye material made once per body, its picture and mask the
// body's own); his own clothes (code 0): the body's own material back
void CityCrowd::trav_dye(TravNb &t, int p_walker_id) {
	if (!t.body) return;
	const int i = crowd->find(p_walker_id);
	int code = 0;
	const ClothesOf *c = nullptr;
	if (clothes_dye && i >= 0) {
		clothes_load();
		c = clothes_find(t.model);
		code = c ? dye_code(i, c->mode) : 0;
	}
	if (code == t.dye_shown) return;
	if (!t.dye_mi) {
		if (code == 0) { t.dye_shown = 0; return; }
		if (!trav_frame(t) || !t.msk) return;
		Node *from = t.mroot ? (Node *)t.mroot : (Node *)t.msk;
		const TypedArray<Node> ms = from->find_children("*", "MeshInstance3D", true, false);
		if (ms.size() > 0) t.dye_mi = Object::cast_to<MeshInstance3D>(ms[0]);
		if (!t.dye_mi) { t.dye_shown = code; return; }
	}
	if (code == 0) { t.dye_mi->set_material_override(Ref<Material>()); t.dye_shown = 0; return; }
	if (t.dye_mat.is_null()) {
		Ref<BaseMaterial3D> own = t.dye_mi->get_active_material(0);
		ResourceLoader *rl = ResourceLoader::get_singleton();
		const String mp = String("res://characters/meshy_clothes/") + t.model + String("_clothes.png");
		if (own.is_null() || !rl->exists(mp)) { t.dye_shown = code; return; }
		if (dye_shader.is_null()) { dye_shader.instantiate(); dye_shader->set_code(NEAR_DYE_SHADER); }   // (a member: a static Ref outlives the engine at exit)
		t.dye_mat.instantiate(); t.dye_mat->set_shader(dye_shader);
		t.dye_mat->set_shader_parameter("albedo_tex", own->get_texture(BaseMaterial3D::TEXTURE_ALBEDO));
		t.dye_mat->set_shader_parameter("mask_tex", rl->load(mp));
		t.dye_mat->set_shader_parameter("roughness", own->get_roughness());
		t.dye_mat->set_shader_parameter("lums", Vector2(c->tl, c->bl));
	}
	const int ti = code % 24, bi = (code / 24) % 16, md = code / 384;
	const float *tc = md == 2 ? DYE_SUITS[ti % 8] : DYE_TOPS[ti];
	const float *bc = md == 2 ? tc : DYE_BOTTOMS[bi];
	t.dye_mat->set_shader_parameter("top_col", Vector3(tc[0], tc[1], tc[2]));
	t.dye_mat->set_shader_parameter("bot_col", Vector3(bc[0], bc[1], bc[2]));
	t.dye_mi->set_material_override(t.dye_mat);
	t.dye_shown = code;
}
#endif
