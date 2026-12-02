// The NEW kit's material with the whole-wall-as-one-polygon trick (spec "walls": "wrap"): as kit_one.gdshader, ONE colour
// read, but a wall on a storey strip is one polygon whose UV.y counts storeys (0 at its base, -1 a storey up) and whose
// strip (v0, v1) is in UV2; the rows are wrapped here and read with textureGrad so no mip seam shows at a row's edge.
// It is kept so a phone test can compare the two ways: this one saves a few triangles a wall and pays textureGrad and a
// second uv on every pixel and vertex. The default (kit_one.gdshader, walls cut a quad a storey) does not need it.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform float glow_strength : hint_range(0.0, 8.0) = 2.4;
uniform vec3 glow_tint : source_color = vec3(1.0, 0.78, 0.48);
uniform float glow_from_colour : hint_range(0.0, 1.0) = 0.0;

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
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	EMISSION = mix(glow_tint, c.rgb, glow_from_colour) * (c.a * COLOR.a * night * glow_strength);
}
