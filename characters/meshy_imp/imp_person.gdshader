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
uniform sampler2DArray mask_arr : filter_linear_mipmap, repeat_disable;   // (30 Nov: imp_mask.png, G top, B bottoms)
varying flat vec3 v_dt;
varying flat vec3 v_db;
varying flat vec4 v_dw;
// (30 Nov, Yasin: "color variations in their clothes") the clothes re-dyed per person, as the old figures were
// (rb_person.gdshader): the garment's texels (mask: top, bottoms) take the person's colour times the picture's own light
// against the garment's mean (folds and shade kept, highlights to 1.12x at most). A person's colours come in his
// INSTANCE_CUSTOM.w code (CityCrowd::dye_code: 0 = his own clothes; else top + 24 * bottoms + 384 * kind, kind 2 = the
// suits' colours); the garments' means per body in tlum / blum. All off (code 0) unless the crowd's clothes_dye is on.
uniform vec3 tops[24];
uniform vec3 bottoms[16];
uniform vec3 suits[8];
uniform float tlum[48];
uniform float blum[48];
vec3 dye_s(vec3 c) { return pow(max(c, vec3(0.0)), vec3(1.0 / 2.2)); }
vec3 dye_l(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
void dye_of(int code, int body, out vec3 top, out vec3 bot, out vec4 lw) {
	int ti = code % 24, bi = (code / 24) % 16, md = code / 384;
	top = md == 2 ? suits[ti % 8] : tops[ti];
	bot = md == 2 ? top : bottoms[bi];
	int b = clamp(body, 0, 47);
	lw = vec4(tlum[b], blum[b], code > 0 ? 1.0 : 0.0, 0.0);
}
vec3 dye_apply(vec3 lin, float wt, float wb, vec3 top, vec3 bot, vec4 lw) {
	if (lw.z < 0.5 || wt + wb < 0.004) return lin;
	vec3 s = dye_s(lin);
	float lum = (s.r + s.g + s.b) / 3.0;
	float rt = mix(1.0, clamp(lum / max(lw.x, 0.03), 0.4, 1.12), mix(0.35, 0.85, smoothstep(0.06, 0.3, lw.x)));
	float rb = mix(1.0, clamp(lum / max(lw.y, 0.03), 0.4, 1.12), mix(0.35, 0.85, smoothstep(0.06, 0.3, lw.y)));
	vec3 dy = (clamp(top * rt, 0.0, 1.0) * wt + clamp(bot * rb, 0.0, 1.0) * wb) / max(wt + wb, 1e-3);
	return dye_l(mix(s, dy, clamp(wt + wb, 0.0, 1.0)));
}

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
	vec3 dt0, db0; vec4 dw0;
	dye_of(int(INSTANCE_CUSTOM.w + 0.5), int(INSTANCE_CUSTOM.x + 0.5), dt0, db0, dw0);      // (a varying cannot be an out parameter)
	v_dt = dt0; v_db = db0; v_dw = dw0;
	v_f = smoothstep(fade_band.x, fade_band.y, length(tc));
}
void fragment() {
	float dn = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (dn >= v_f) discard;
	vec4 t = texture(albedo_arr, vec3(UV, v_layer));
	ALBEDO = t.rgb;
	if (v_dw.z > 0.5) { vec4 m = texture(mask_arr, vec3(UV, v_layer)); ALBEDO = dye_apply(t.rgb, m.g, m.b, v_dt, v_db, v_dw); }
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	EMISSION = ALBEDO * light_k;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
