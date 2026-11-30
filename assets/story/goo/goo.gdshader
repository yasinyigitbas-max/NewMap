// Goo (and the puddle, assets/story/puddle): green jelly that looks see-through but is OPAQUE (no sorting, no overdraw, no screen read).
// The look: a deep green body, a bright rim where the surface turns away (Fresnel), bubbles "inside" read from a small
// noise texture at two depths with a little view parallax, a sharp wet highlight, and a wobble of the surface in the
// vertex shader (no CPU). Per pixel: 3 texture reads + ~30 arithmetic steps. Per vertex: 3 sines.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_enable;     // goo_color.png (alpha 0 = eye)
uniform sampler2D bubbles : filter_linear_mipmap, repeat_enable;                // goo_noise.png (R bubbles, G cloud)
uniform vec3 deep : source_color = vec3(0.03, 0.26, 0.05);
uniform vec3 glow : source_color = vec3(0.40, 1.0, 0.28);
uniform float rim = 0.9;
uniform float inner = 0.7;
uniform float bubble_scale = 5.0;       // bubbles per metre (/ the Goo's own scale: small Goo, smaller bubbles)
instance uniform float wobble_amp = 0.006;   // metres; 0 = still (the tank), more when it lands
uniform float glow_mul = 1.0;                // the puddle's material uses less glow (it lies flat in the light)
uniform float ripple_amp = 0.0;              // the puddle's material: rings running out from the middle (metres; 0 = off)
varying vec3 v_local;
void vertex() {
	v_local = VERTEX;
	float w = sin(TIME * 5.3 + VERTEX.y * 30.0 + VERTEX.x * 17.0) * 0.6 + sin(TIME * 3.1 + VERTEX.z * 23.0) * 0.4;
	VERTEX += NORMAL * w * wobble_amp;
	float r = length(VERTEX.xz);
	VERTEX.y += sin(r * 34.0 - TIME * 5.0) * ripple_amp * smoothstep(0.004, 0.02, VERTEX.y) * (1.0 - smoothstep(0.3, 0.8, r) * 0.6);
}
void fragment() {
	vec4 c = texture(skin, UV);
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float f = (1.0 - nv) * (1.0 - nv);
	vec2 par = VIEW.xy * 0.05;
	vec3 p = v_local * bubble_scale;
	float b1 = texture(bubbles, p.xy + p.z * 0.37 - par + TIME * vec2(0.0, 0.04)).r;
	float b2 = texture(bubbles, p.zy * 1.7 + p.x * 0.5 - par * 2.0 - TIME * vec2(0.01, 0.07)).r;
	float cloud = texture(bubbles, p.xz * 0.6 - par).g;
	ALBEDO = mix(c.rgb, mix(deep, c.rgb, 0.45 + 0.55 * f) * (0.8 + 0.4 * cloud), c.a);     // alpha 0: the eyes
	ROUGHNESS = 0.10;
	SPECULAR = 0.75;
	EMISSION = glow * c.a * glow_mul * (f * rim * 0.55 + (b1 * 0.30 + b2 * 0.18) * inner * (1.0 - f) + cloud * 0.08);
}
