shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The lamps of the traffic's cars: ONE batch for every car that shows a light (CityTraffic, native/src). The mesh is a
// pair of small squares about the origin (UV2.x: +1 the left one, -1 the right one). A row is the car's drawn pose and
// says where its MODEL's own lamps are (PLAYTEST_R11 #29, 30 Nov; native/src/veh_lamps.h, found on each model's mesh by
// tools/city/traffic/make_lamps.gd): custom = (brightness, lamp x, lamp y, lamp z) in the model's frame; z < 0 the tail
// lamps, z > 0 the head lamps. (Until 30 Nov every car's glows sat at made-up places of its box, 0.1-0.4 m behind and
// off its lamps: "floating red dots".) The car models do not mark their lamp texels, so the glow is drawn over the lens.
varying float v_i;
varying float v_front;

void vertex() {
	float lz = INSTANCE_CUSTOM.w;
	v_front = lz > 0.0 ? 1.0 : 0.0;
	v_i = INSTANCE_CUSTOM.x;   // (tail: lights on x 0.6 + braking x 1.6; head: lights on x 1.5)
	// a lamp shows only to the side it faces (headlights forward, tail lights back), fading as the car turns away
	vec3 n = normalize((MODELVIEW_MATRIX * vec4(0.0, 0.0, lz > 0.0 ? 1.0 : -1.0, 0.0)).xyz);
	VERTEX = vec3(UV2.x * INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.z, lz) + VERTEX;
	vec3 p = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_i *= clamp(dot(n, normalize(-p)) * 3.0, 0.0, 1.0);
	if (v_i < 0.01) VERTEX = vec3(0.0);   // nothing to show: no pixels
}

void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float f = clamp(1.0 - dot(d, d), 0.0, 1.0);
	ALBEDO = (v_front > 0.5 ? vec3(1.0, 0.93, 0.78) : vec3(1.0, 0.05, 0.03)) * f * f * v_i;
}
