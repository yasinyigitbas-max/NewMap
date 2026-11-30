// Foam on the water (the shark's wake, the splash): unshaded, alpha-blended, no depth write, a few hundred pixels.
// The foam texture's left half is the wake (scrolls along the wake), the right half is spray. Vertex colour alpha
// fades the edges; `fade` (instance uniform, 0..1) lets a scene's AnimationPlayer fade one instance out.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D foam : source_color, filter_linear_mipmap, repeat_enable;
uniform float scroll = 0.45;       // wake: texture lengths a second (the right half, spray, does not scroll)
uniform vec3 tint : source_color = vec3(0.92, 0.95, 0.96);
uniform float light = 0.85;        // the game's look can set this with the sun (the sea is unshaded too)
instance uniform float fade = 1.0;
void fragment() {
	vec2 uv = UV;
	if (uv.x < 0.5) {
		uv.y = fract(uv.y - TIME * scroll);
	}
	vec4 f = texture(foam, uv);
	ALBEDO = tint * light;
	ALPHA = f.a * COLOR.a * fade;
}
