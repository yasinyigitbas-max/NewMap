// The story props (alien kit, melee, the Navy's kit, Finch's and Zib's things, feathers, cutscene smalls, the sky
// wall's ladder and door): one opaque material on one 512 atlas; the atlas's alpha 0 = glows (the alien cores, the
// stun rifle's coils, the green feather). Cull off: thin parts (vanes, the lanyard) are single faces.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float glow = 2.6;
uniform float roughness = 0.5;
void fragment() {
	vec4 c = texture(atlas, UV);
	ALBEDO = c.rgb * mix(1.0, 0.4, 1.0 - c.a);
	ROUGHNESS = roughness;
	EMISSION = c.rgb * (1.0 - c.a) * glow;
}
