// Far ground (19 Nov): the ground of every cell of the island - streets, pavements, grass, plazas - as one mesh in the
// far world, so streets are there before their cell loads (until now a cell's ground came from nothing over a plane).
// Per cell a 200 m patch on a 20 m grid that follows the ground's heights, drawn with ONE top-down picture of the
// whole island's real ground (bake_runtime.gd _build_far_ground renders it: 1.25 m a texel, VRAM-compressed, mipmaps).
// A patch collapses (no pixel) in the frame its cell is in: the cell's own ground then lies where it was.
// Per pixel: one texture read, lit like the ground (no normal map, no extras). UV = place in the picture,
// UV2.y = the cell, as in rt_far.
shader_type spatial;
render_mode cull_back;
#ifdef CK_SKY_LITE
render_mode ambient_light_disabled;      // (sky lite: no engine ambient / reflection read; rt_sky_lite.gdshaderinc adds them back)
#endif
uniform sampler2D ground_top : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float roughness = 0.9;
global uniform sampler2D ck_cells_loaded;
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_city_light.gdshaderinc"
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_sky_lite.gdshaderinc"
void vertex() {
	float code = floor(UV2.y + 0.5);
	float cell_in = texelFetch(ck_cells_loaded, ivec2(int(mod(code, 64.0)), int(floor(code / 64.0))), 0).r;
	if (cell_in > 0.0) VERTEX = vec3(0.0);
}
void fragment() {
	ALBEDO = texture(ground_top, UV).rgb;
	ROUGHNESS = roughness;
	if (ck_city_light > 0.0) {      // the city's sky and far shadow (rt_city_light)
		vec3 cl = ck_city_light_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, vec3(0.0, 1.0, 0.0), CAMERA_POSITION_WORLD);
		AO = cl.x; ALBEDO *= ck_city_shade(cl.y, vec3(0.0, 1.0, 0.0));
	}
#ifdef CK_SKY_LITE
	EMISSION += ck_lite_light(ALBEDO, ROUGHNESS, METALLIC, 0.5, AO, NORMAL, VIEW, INV_VIEW_MATRIX);      // (sky lite: the engine's ambient, the sky's sheen)
#endif
}
