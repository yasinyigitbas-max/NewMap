// The ship's beam: an open cone (48 triangles), additive, no depth write, front faces only. Brighter at its edges
// (where you look through more of it), bands running down, fading toward the ground. `power` (instance) 0..1.
// Mind the pixels: it is a big see-through shape; full screen it costs one extra blend per pixel.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;
uniform vec3 col : source_color = vec3(0.35, 1.0, 0.42);
uniform float strength = 0.85;
instance uniform float power = 1.0;
void fragment() {
	float v = UV.y;                                   // 0 at the ship, 1 at the far end
	float edge = 1.0 - abs(dot(NORMAL, VIEW));
	float bands = 0.72 + 0.28 * sin(v * 42.0 - TIME * 6.0);
	float a = (0.18 + edge * edge * 0.9) * bands * (1.0 - v * 0.55) * smoothstep(1.0, 0.9, v) * smoothstep(0.0, 0.04, v);
	ALBEDO = col * a * strength * power;
}
