shader_type canvas_item;
// SKY LITE (30 Nov 2026, reports/SKY REFLECTION.md): the look's sky map (ck_sky_map) blurred about as much as the
// engine's reflection map is at glass's roughness (~10 degrees), laid out as the upper half of the sphere in a square
// (shaders/rt/rt_sky_lite.gdshaderinc ck_hemi_oct). The city's glass and polished metal read it ONCE a pixel instead of
// the engine's map. 32 x 32, drawn by look.gd one frame after the sky map changes (time of day), never per frame:
// 9 reads of the sky map a texel. Below the horizon the engine's sky is the haze: the reads stop at the horizon.
global uniform sampler2D ck_sky_map : filter_linear, repeat_enable;
vec3 sky_at(vec3 d) {
	d.y = max(d.y, 0.02);
	d = normalize(d);
	vec2 uv = vec2(atan(d.x, -d.z) * 0.15915494 + 0.5, 0.5 - asin(clamp(d.y, -1.0, 1.0)) * 0.31830989);
	return textureLod(ck_sky_map, uv, 0.0).rgb;
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	vec2 p = vec2(q.x + q.y, q.x - q.y) * 0.5;
	vec3 d = normalize(vec3(p.x, max(1.0 - abs(p.x) - abs(p.y), 0.0), p.y));
	vec3 t1 = normalize(cross(d, abs(d.y) < 0.99 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0)));
	vec3 t2 = cross(d, t1);
	vec3 c = sky_at(d) * 0.2;
	for (int i = 0; i < 8; i++) {
		float a = float(i) * 0.7853982;
		c += sky_at(d + (t1 * cos(a) + t2 * sin(a)) * 0.12) * 0.1;
	}
	COLOR = vec4(c, 1.0);
}
