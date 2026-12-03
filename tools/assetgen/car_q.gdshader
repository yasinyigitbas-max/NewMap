shader_type spatial;
// assetgen cars (ag_car.py, ag_carpaint.py): ONE material for the whole car, wheels included, so one draw call.
// colour_map: rgb, alpha = the paint mask (1 where the body colour goes). Vertex COLOR: rgb = the body colour, a = AO.
// emissive_map: rgb = what glows (lights), alpha = roughness. normal_map: seams, handles, grilles, louvres.
// UV2.x = the wheel's number (1 front left, 2 front right, 3 rear left, 4 rear right; 0 = the body): those vertices turn
// about their hub by wheel_spin and, the front ones, about the upright by steer. hubs: the glTF frame (x right, y up,
// +z forward), from the car's report (ag_run: report.json "hubs").
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D emissive_map : filter_linear_mipmap;
uniform float night_glow : hint_range(0.0, 4.0) = 0.0;
uniform float brake : hint_range(0.0, 1.0) = 0.0;
uniform float wheel_spin = 0.0;   // radians: the car's distance / the tyre's radius (set per car by the game)
uniform float steer = 0.0;        // radians, + = to the left
uniform vec3 hub1 = vec3(0.0); uniform vec3 hub2 = vec3(0.0); uniform vec3 hub3 = vec3(0.0); uniform vec3 hub4 = vec3(0.0);

mat3 rot_x(float a) { float c = cos(a), s = sin(a); return mat3(vec3(1, 0, 0), vec3(0, c, s), vec3(0, -s, c)); }
mat3 rot_y(float a) { float c = cos(a), s = sin(a); return mat3(vec3(c, 0, -s), vec3(0, 1, 0), vec3(s, 0, c)); }

void vertex() {
	int w = int(UV2.x + 0.5);
	if (w > 0) {
		vec3 h = w == 1 ? hub1 : w == 2 ? hub2 : w == 3 ? hub3 : hub4;
		mat3 r = rot_x(wheel_spin);
		if (w <= 2) r = rot_y(steer) * r;
		VERTEX = h + r * (VERTEX - h); NORMAL = r * NORMAL; TANGENT = r * TANGENT; BINORMAL = r * BINORMAL;
	}
}

void fragment() {
	vec4 c = texture(color_map, UV); vec4 e = texture(emissive_map, UV);
	float paint = c.a;
	ALBEDO = c.rgb * mix(vec3(1.0), COLOR.rgb, paint) * COLOR.a;
	ROUGHNESS = e.a;
	METALLIC = 0.0;
	SPECULAR = mix(0.5, 0.6, paint);
	CLEARCOAT = paint; CLEARCOAT_ROUGHNESS = 0.08;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	float red = step(0.4, e.r) * step(e.g, 0.2);   // (the tail lights: brighter when braking, by day too)
	EMISSION = e.rgb * (night_glow + red * brake * 2.0);
}
