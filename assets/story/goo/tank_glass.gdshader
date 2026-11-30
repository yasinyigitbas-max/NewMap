// The tank's glass: alpha-blended, no depth write, a faint tint and a Fresnel edge (4 small faces: a few thousand pixels).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_schlick_ggx, shadows_disabled;
void fragment() {
	float f = 1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	ALBEDO = vec3(0.80, 0.90, 0.92);
	ROUGHNESS = 0.05;
	SPECULAR = 0.9;
	ALPHA = 0.07 + f * f * 0.45;
}
