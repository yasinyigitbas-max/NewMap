// SKY LITE calibration (tools/city/look/sky_lite_calib.gd): a plain lit ball, the engine's way or (with CK_SKY_LITE)
// the city shaders' lite way (rt_sky_lite.gdshaderinc). Only for the calibration: no game material uses it.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#ifdef CK_SKY_LITE
render_mode ambient_light_disabled;
#endif
#include "res://map_dc/coronado/city_kit/shaders/rt/rt_sky_lite.gdshaderinc"
uniform vec3 alb : source_color = vec3(0.5);
uniform float rough = 0.5;
uniform float metal = 0.0;
uniform float spec = 0.5;
uniform float ao = 1.0;
void fragment() {
	ALBEDO = alb;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = spec;
	AO = ao;
#ifdef CK_SKY_LITE
	EMISSION += ck_lite_light(ALBEDO, ROUGHNESS, METALLIC, spec, AO, NORMAL, VIEW, INV_VIEW_MATRIX);
#endif
}
