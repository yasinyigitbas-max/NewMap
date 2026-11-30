// The birds (near, skinned): one material for every bird on screen. Gull, pigeon and crow are three tiles of one
// 512 px atlas; the instance uniform `skin` picks the tile (0 gull, 1 pigeon, 2 crow). Tile 3 is the green eye: its
// two small patches sit inside the head until the watch clips push them out (bones eyefx_L / eyefx_R), so the green
// eye costs nothing until it is seen. Lit (lambert), no specular, no normal map, opaque: one texture read a pixel.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float glow = 2.5;            // the green eye's emission
instance uniform float skin = 1.0;   // 0 gull, 1 pigeon, 2 crow
varying float v_fx;
void vertex() {
	float fx = step(0.5, UV.x) * step(0.5, UV.y);
	float k = floor(skin + 0.5);
	UV += vec2(mod(k, 2.0), floor(k * 0.5)) * 0.5 * (1.0 - fx);
	v_fx = fx;
}
void fragment() {
	vec3 c = texture(atlas, UV).rgb;
	ALBEDO = c;
	ROUGHNESS = 0.85;
	EMISSION = c * glow * v_fx;
}
