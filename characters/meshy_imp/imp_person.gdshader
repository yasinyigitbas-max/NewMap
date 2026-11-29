// THE FAR CROWD AS PICTURE CARDS (29 Nov; Yasin: "make the tiers from scratch if necessary and make the triangle people
// disappear"). tools/city/traffic/make_people_imp.gd renders each Meshy body from 8 directions in its poses; CityCrowd
// draws every person beyond the middle tier as one card of one MultiMesh (city_crowd_mid.cpp). The card turns about
// the upright to the camera and shows the picture from the direction the camera sees him from; a lying person is a
// card flat on the ground (seen from above).
// INSTANCE_CUSTOM: x body (layer), y pose (0-7 walk frames, 8 standing, 9 sitting, 10 crouching, 11 lying on the back,
// 12 on the front), z his yaw. The instance's transform holds only where he stands.
// Drawn where the middle figure is not: the screen-door number of mid_person.gdshader, the card where dn < f.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 fade_band = vec2(24.0, 30.0);
uniform ivec2 cell = ivec2(32, 64);
uniform ivec2 layer_px = ivec2(320, 576);
uniform int cols = 10;
uniform float light_k = 0.0;
varying flat float v_layer;
varying float v_f;
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	int pose = int(INSTANCE_CUSTOM.y + 0.5);
	float yaw = INSTANCE_CUSTOM.z;
	vec3 tc = CAMERA_POSITION_WORLD - o;
	vec2 f = length(tc.xz) > 1e-4 ? normalize(tc.xz) : vec2(0.0, 1.0);
	int c;
	vec3 lv = VERTEX - o;      // (world_vertex_coords: the quad's corner arrives moved to where he stands; the quad: x -0.5..0.5, y 0..2 m)
	float u = lv.x + 0.5, v = 1.0 - lv.y * 0.5;
	if (pose >= 11) {
		// flat on the ground, along his yaw: the card's top is the head (-z of his frame on his back, +z on his front)
		float lz = (pose == 11 ? -1.0 : 1.0) * (lv.y - 1.0);
		vec3 ax = vec3(cos(yaw), 0.0, -sin(yaw)), az = vec3(sin(yaw), 0.0, cos(yaw));
		VERTEX = o + ax * lv.x + az * lz + vec3(0.0, 0.04, 0.0);
		NORMAL = vec3(0.0, 1.0, 0.0);
		c = 11 * 8 + (pose - 11);
	} else {
		vec3 right = vec3(f.y, 0.0, -f.x);
		VERTEX = o + right * lv.x + vec3(0.0, lv.y, 0.0);
		NORMAL = normalize(vec3(f.x, 0.35, f.y));
		float rel = atan(tc.x, tc.z) - yaw;
		int d = int(floor(rel / (TAU / 8.0) + 0.5));
		d = ((d % 8) + 8) % 8;
		c = clamp(pose, 0, 10) * 8 + d;
	}
	vec2 px = vec2(float((c % cols) * cell.x) + u * float(cell.x), float((c / cols) * cell.y) + v * float(cell.y));
	UV = px / vec2(layer_px);
	v_layer = INSTANCE_CUSTOM.x;
	v_f = smoothstep(fade_band.x, fade_band.y, length(tc));
}
void fragment() {
	float dn = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (dn >= v_f) discard;
	vec4 t = texture(albedo_arr, vec3(UV, v_layer));
	ALBEDO = t.rgb;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	EMISSION = ALBEDO * light_k;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
