// assetgen's building material (2 Dec 2026): the kit's atlas (bld or city), quarter texture set (textures_q).
// One material, one draw, any size of surface in ONE polygon: a tiled face (wall, roof, deck) carries its tile rows in
// UV.y (0 at its base, -1 a row up, ...) and its atlas strip's (v0, v1) in UV2; the shader wraps the rows inside the
// strip. textureGrad with the unwrapped derivatives: no mip seam at a row's edge. Other faces: UV2 = (0, 0), UV as is.
// Colour alpha = roughness. Vertex colour = the region's tint x the baked AO. Emissive = the night window glow.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D emissive_map : source_color, filter_linear_mipmap, repeat_enable;
uniform float night_glow : hint_range(0.0, 4.0) = 0.0;
uniform vec3 glow_tint : source_color = vec3(1.0, 0.8, 0.55);

void fragment() {
	vec2 uv = UV;
	vec2 dx = dFdx(UV), dy = dFdy(UV);
	float span = UV2.y - UV2.x;
	if (span > 0.0) {
		uv.y = UV2.y - fract(-UV.y) * span;
		dx.y *= span; dy.y *= span;
	}
	vec4 c = textureGrad(color_map, uv, dx, dy);
	ALBEDO = c.rgb * COLOR.rgb;
	ROUGHNESS = c.a;
	METALLIC = 0.0;
	NORMAL_MAP = textureGrad(normal_map, uv, dx, dy).rgb;
	EMISSION = textureGrad(emissive_map, uv, dx, dy).rgb * glow_tint * night_glow;
}
