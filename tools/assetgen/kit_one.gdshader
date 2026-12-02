// The NEW kit's material (3 Dec 2026, reports/FOUNDATION PLAN.md 2.3 and 5.1): ONE colour read a pixel.
// No normal map, no roughness map, no second read for the glow: the relief is painted into the colour sheet, the shade is
// baked into the vertex colour (COLOR.rgb = tint x corner shade), and the sheet's ALPHA is the night light (a lit pane,
// a lamp's glass, a neon tube): it comes with the same read. The engine adds its light grid and one shadow read.
//   glow_from_colour = 0: the glow has one tint (the district sheet: warm windows);
//   glow_from_colour = 1: the glow has the texel's own colour (the sign sheet: neon in its paint's colour).
// COLOR.a switches a face's glow (1 = as painted, 0 = never lit).
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform float glow_strength : hint_range(0.0, 8.0) = 2.4;
uniform vec3 glow_tint : source_color = vec3(1.0, 0.78, 0.48);
uniform float glow_from_colour : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 c = texture(color_map, UV);
	ALBEDO = c.rgb * COLOR.rgb;
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	EMISSION = mix(glow_tint, c.rgb, glow_from_colour) * (c.a * COLOR.a * night * glow_strength);
}
