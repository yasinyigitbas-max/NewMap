// Probe 685: the plan's city shader in its simplest form. One colour read, the shade in the vertex colour,
// the engine's lights on top. No normal map, no roughness map, no glow read.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;

void fragment() {
	ALBEDO = texture(tex, UV).rgb * COLOR.rgb;
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
}
