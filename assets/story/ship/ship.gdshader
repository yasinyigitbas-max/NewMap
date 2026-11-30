// The ship, outside and inside: one opaque material on one 1024 atlas. The atlas's alpha marks what glows (rim lights,
// the emitter under the hull, the dome, screens, the light strip, the portholes' sky): those pixels take their light
// from EMISSION. `lights_on` dims every glow at once (the tired ship in chapter 4). One texture read a pixel.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float glow = 3.0;
uniform float metal = 0.35;
uniform float lights_on = 1.0;
void fragment() {
	vec4 c = texture(atlas, UV);
	float g = (1.0 - c.a) * lights_on;
	ALBEDO = c.rgb * mix(1.0, 0.35, g);
	METALLIC = metal * c.a;
	ROUGHNESS = 0.38;
	EMISSION = c.rgb * g * glow;
}
