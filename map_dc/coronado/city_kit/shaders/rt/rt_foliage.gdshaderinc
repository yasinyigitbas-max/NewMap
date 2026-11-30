// Runtime bake (18 Nov): trees, palms, shrubs, hedges and the kit's other cut-out props (chain-link panels).
// Replaces the kit's StandardMaterial (same textures, roughness, two-sided, alpha cut) and adds:
//  - wind: the crown sways and the leaves flutter, the trunk's foot stays put (vertex shader only, no extra draw);
//  - the per-object distance window (see rt_prop.gdshaderinc);
//  - alpha that keeps its coverage when mipmaps average the leaves away (distant crowns stay full).
// World-space vertices. RT_MERGED: CUSTOM0.xyz = the plant's foot (mesh space). RT_CUT: alpha cut-out.
// The plant atlases (and the two prop pages with cut-out panels) are layers of runtime_tex/arr_fol_*.png: one material
// for every plant of a batch. Per plant: page, wind amount (0 = stiff: fences), normal map or not.
//   RT_MERGED: CUSTOM0 (half floats) = xyz the foot, w = page * 16 + (wind + 2 * normal map) * 2;   MultiMesh: INSTANCE_CUSTOM = (page, wind, normal map, -)
// RT_CROWN (30 Nov, bake --crowns; tools/city/foliage/make_crowns.py, reports/TREE CROWNS.md): the OPAQUE part of a
// crown model: bark (vertex colour alpha 1: drawn as always) and the solid inner crown (colour alpha 0). The solid
// crown is drawn in the tree's own leaf picture: UV = the corner of a square of the page with dense leaves; the
// square is mirror-tiled over the crown, projected three ways in the tree's rest space (so it does not swim in the
// wind), the picture's gaps darker (depth), the vertex colour its occlusion. Its material draws before the cards
// (render_priority), so the cards' pixels behind it fail the depth test before they are shaded.
#ifdef CK_SKY_LITE
render_mode ambient_light_disabled;      // (sky lite: no engine ambient / reflection read; rt_sky_lite.gdshaderinc adds them back)
#endif
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_tier.gdshaderinc"
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_sky_lite.gdshaderinc"
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_city_light.gdshaderinc"
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray normal_arr : hint_normal, filter_linear_mipmap, repeat_disable;
varying flat float v_page;
varying flat float v_hasn;
#ifdef RT_CROWN
varying float v_core;
varying vec3 v_rest;
varying vec3 v_ao;
uniform float core_tile_m = 0.65;      // metres of crown one square of leaves covers
uniform float core_square = 0.125;     // the square's size on the page (UV)
uniform float core_gap = 0.28;         // how dark the picture's gaps are (the crown's depth)
uniform vec3 core_tint = vec3(0.94, 0.97, 0.92);
#endif
#ifdef CK_TIERS
varying vec2 v_tw;
#endif
uniform float roughness = 0.85;
uniform float scissor = 0.5;
uniform float range_begin = 0.0;
uniform float range_end = 60.0;
uniform float sway_height = 8.0;      // a crown this high above the foot sways the full amount
global uniform float ck_wind_strength;
global uniform vec2 ck_wind_dir;

void vertex() {
#ifdef RT_MERGED
	vec3 pivot = (MODEL_MATRIX * vec4(CUSTOM0.xyz, 1.0)).xyz;
	v_page = floor(CUSTOM0.w / 16.0); float fl2 = floor((CUSTOM0.w - v_page * 16.0) / 2.0 + 0.5);      // w = page * 16 + (wind + 2 * normal map) * 2
	float wind_amount = mod(fl2, 2.0); v_hasn = step(1.5, fl2);
#else
	vec3 pivot = MODEL_MATRIX[3].xyz;
	v_page = INSTANCE_CUSTOM.x; float wind_amount = INSTANCE_CUSTOM.y; v_hasn = INSTANCE_CUSTOM.z;
#endif
	float d = distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz, pivot);
#ifdef RT_CROWN
	v_core = 1.0 - step(0.5, COLOR.a); v_rest = VERTEX - pivot; v_ao = COLOR.rgb;
#endif
#ifdef CK_TIERS
	float ck_s = CK_FAR_M * ck_cell_ramp(pivot);      // see rt_tier.gdshaderinc
	v_tw = ck_weights(d, min(range_begin, ck_s), min(range_end, ck_s));
	if (v_tw.x <= 0.0 || v_tw.y <= 0.0) {
#else
	if (d < range_begin || d >= range_end) {
#endif
		VERTEX = pivot;
	} else if (wind_amount > 0.0) {
		float ws = ck_wind_strength * wind_amount;
		float h = max(VERTEX.y - pivot.y, 0.0);
		float hn = min(h / sway_height, 1.5);
		float ph = dot(pivot.xz, vec2(0.37, 0.53));
		float gust = 0.6 + 0.4 * sin(TIME * 0.35 + ph * 0.21);
		float bend = (sin(TIME * 1.1 + ph) * 0.6 + sin(TIME * 2.3 + ph * 1.7) * 0.25 + 0.35) * gust;
		float r = length(VERTEX.xz - pivot.xz);
		float fl = sin(TIME * 4.7 + VERTEX.x * 1.3 + VERTEX.z * 1.7 + VERTEX.y * 0.9) * 0.025 * smoothstep(0.3, 2.0, r) * smoothstep(0.5, 2.5, h);
		VERTEX.xz += ck_wind_dir * (bend * hn * hn * 0.12 + fl) * ws;
		VERTEX.y += fl * 0.6 * ws;
	}
}

void fragment() {
#ifdef CK_TIERS
	CK_DITHER
#endif
	vec3 uvw = vec3(UV, floor(v_page + 0.5));
#ifdef RT_CROWN
	vec4 t;
	if (v_core > 0.5) {      // the solid crown: three projections of the mirrored leaf square, blended by the normal
		vec3 wn = abs(normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
		vec3 bw = wn * wn; bw *= bw; bw /= (bw.x + bw.y + bw.z);
		vec3 q = v_rest / core_tile_m;
		vec2 qa = q.zy; vec2 qb = q.xz; vec2 qc = q.xy;
		vec2 ma = 1.0 - abs(1.0 - mod(qa, 2.0)); vec2 mb = 1.0 - abs(1.0 - mod(qb, 2.0)); vec2 mc = 1.0 - abs(1.0 - mod(qc, 2.0));
		float s = core_square; float pg = floor(v_page + 0.5);
		t = textureGrad(albedo_arr, vec3(UV + ma * s, pg), dFdx(qa) * s, dFdy(qa) * s) * bw.x
		  + textureGrad(albedo_arr, vec3(UV + mb * s, pg), dFdx(qb) * s, dFdy(qb) * s) * bw.y
		  + textureGrad(albedo_arr, vec3(UV + mc * s, pg), dFdx(qc) * s, dFdy(qc) * s) * bw.z;
		t.rgb *= mix(core_gap, 1.0, t.a) * v_ao * core_tint;
	} else {
		t = texture(albedo_arr, uvw);
	}
#else
	vec4 t = texture(albedo_arr, uvw);
#endif
	ALBEDO = t.rgb;
	ROUGHNESS = roughness;
	if (ck_city_light > 0.0) {      // the city's sky and far shadow (rt_city_light)
		vec3 cwn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 cl = ck_city_light_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, cwn, CAMERA_POSITION_WORLD);
		AO = cl.x; ALBEDO *= ck_city_shade(cl.y, cwn);
	}
#ifndef CK_CHEAP
	vec3 nm = vec3(0.5, 0.5, 1.0);
#ifdef RT_CROWN
	if (v_hasn > 0.5 && v_core < 0.5) nm = texture(normal_arr, uvw).rgb;
#else
	if (v_hasn > 0.5) nm = texture(normal_arr, uvw).rgb;
#endif
	NORMAL_MAP = nm;
#endif
// CK_CHEAP: no normal map; CK_OPAQUE: the cut-out drawn solid (both only for the drawing census, never baked in)
#ifndef CK_OPAQUE
#ifdef RT_CUT
	vec2 ts = vec2(textureSize(albedo_arr, 0).xy);
	vec2 dx = dFdx(UV * ts); vec2 dy = dFdy(UV * ts);
	float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy))));
#ifdef CK_CUT_DISCARD      // cloud pictures only (never baked in): the cloud's software Vulkan (llvmpipe) draws Godot's
	// alpha-scissor pipeline black; the same alpha test as a discard draws what the phone draws
	if (clamp(t.a * (1.0 + lod * 0.3), 0.0, 1.0) < scissor) discard;
#else
	ALPHA = clamp(t.a * (1.0 + lod * 0.3), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = scissor;
#endif
#endif
#endif
#ifdef CK_SKY_LITE
	EMISSION += ck_lite_light(ALBEDO, ROUGHNESS, METALLIC, 0.5, AO, NORMAL, VIEW, INV_VIEW_MATRIX);      // (sky lite: the engine's ambient, the sky's sheen)
#endif
}
