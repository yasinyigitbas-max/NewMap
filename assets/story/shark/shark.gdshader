// The shark: one opaque material for body, fins, jaw and teeth (atlas shark_atlas.png, AO baked in). Wet skin: a
// soft specular, no normal map. One texture read a pixel. Fins are single plates: cull off.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float wet = 0.55;          // 0 dry .. 1 just out of the water (the lunge)
void fragment() {
	ALBEDO = texture(atlas, UV).rgb;
	ROUGHNESS = mix(0.75, 0.32, wet);
	SPECULAR = 0.45;
}
