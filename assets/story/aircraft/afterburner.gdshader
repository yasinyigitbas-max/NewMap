// The jet's afterburner: two nested open cones per nozzle (144 triangles in all), alpha-blended (an additive flame
// washes out to white against a day sky), no depth write, no texture.
// The core is white-yellow, the flame orange going to a thin blue, shock diamonds run down it, it flickers, and it
// stretches with `thrust` (instance uniform 0..1: 0 = off, nothing drawn but the cone's pixels; hide the node when
// the burner is off). Brighter where you look through more of it (the edges). ~25 arithmetic steps a pixel.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform float strength = 1.0;
instance uniform float thrust = 1.0;
void vertex() {
	// the flame grows from the nozzle plane (z = -8.35) with thrust, and flickers
	float flick = 0.90 + 0.07 * sin(TIME * 53.0 + VERTEX.x * 7.0) + 0.03 * sin(TIME * 97.0);
	VERTEX.z = -8.35 + (VERTEX.z + 8.35) * mix(0.3, 1.0, thrust) * flick;
	vec2 c = vec2(sign(VERTEX.x) * 0.56, -0.05);
	VERTEX.xy = c + (VERTEX.xy - c) * mix(0.7, 1.0, thrust);
}
void fragment() {
	float v = UV.y;
	bool core = UV.x > 0.5;
	float edge = 1.0 - abs(dot(NORMAL, VIEW));
	vec3 hot = vec3(1.0, 0.92, 0.70);
	vec3 flame = mix(vec3(1.0, 0.55, 0.18), vec3(0.35, 0.45, 1.0), smoothstep(0.35, 0.95, v));
	float diamonds = 0.65 + 0.35 * cos(v * 38.0 - TIME * 4.0);
	float fade = (1.0 - smoothstep(0.6, 1.0, v)) * (0.45 + 0.55 * edge);
	float a = core ? (1.0 - smoothstep(0.2, 1.0, v)) * 0.9 : fade * diamonds * 0.85;
	ALBEDO = (core ? hot : flame) * (1.0 + 0.6 * strength);
	ALPHA = clamp(a * strength * thrust, 0.0, 1.0);
}
