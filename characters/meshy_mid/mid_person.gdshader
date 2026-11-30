// THE MIDDLE TIER OF THE CROWD (29 Nov; tools/city/traffic/make_people_mid.gd makes its table, CityCrowd::draw fills
// its one MultiMesh). Every person between the full bodies and the far figures: the same Meshy body, cut down to ~3,000
// triangles, its own picture, skinned HERE from a table of skin matrices (no skeleton, no AnimationPlayer on the CPU).
// The mesh is only a count of corners; each corner fetches its vertex from mid_tex:
//   per body (the uniform heads, 6 a body: the table's half floats are not exact past 2048): corners, first vertex
//   row, first corner row, first matrix row, the far level's corners, its first corner row
// Two levels (29 Nov: Yasin, "there are still triangle people in every pic"): the NEAR one is the body's whole mesh, the
// FAR one (low_level, its own MultiMesh) Godot's simplified level; they dissolve into each other over split_band, and
// the far level into the old far figure over fade_band (that one is drawn where dn < f).
//   vertex v: 4 texels (pos.xyz uv.x) (normal.xyz uv.y) (four bones) (their weights)
//   corner c: texel c/2, (hi, lo) of its vertex in .xy (even c) or .zw (odd c)
//   frame f, bone b: texels 3 (f * bones + b) .. +2 from the first matrix row: the rows of the 3x4 skin matrix
// INSTANCE_CUSTOM: x body, y frame (fraction = between this frame and the next of the loop), z loop start + 128 * loop
// length, w how much of it is shown (a hand-off to or from the full body: 0..1).
// Shown where the far figure is not: the same screen-door number as rb_person.gdshader's, so the two dissolve into each
// other over fade_band (the far figure is drawn where dn < f, this one where dn >= f).
shader_type spatial;
render_mode cull_back;
uniform sampler2D mid_tex : filter_nearest, repeat_disable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 fade_band = vec2(75.0, 85.0);
uniform vec2 split_band = vec2(22.0, 27.0);
uniform bool low_level = false;
uniform float light_k = 0.0;
varying flat vec2 v_lo;    // texture layer, how much is shown
uniform sampler2DArray mask_arr : filter_linear_mipmap, repeat_disable;   // (R top, G bottoms: CityCrowd::dye_apply builds it)
varying flat vec3 v_dt;    // (30 Nov) the top's colour, the bottoms', the light means and whether he is dyed
varying flat vec3 v_db;
varying flat vec4 v_dw;
// (30 Nov, Yasin: "color variations in their clothes") the clothes re-dyed per person, as the old figures were
// (rb_person.gdshader): the garment's texels (mask: top, bottoms) take the person's colour times the picture's own light
// against the garment's mean (folds and shade kept, highlights to 1.12x at most). A person's colours come in his
// INSTANCE_CUSTOM code (CityCrowd::dye_code: 0 = his own clothes; else top + 24 * bottoms + 384 * kind, kind 2 = the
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

varying vec2 v_f;   // the band of the screen-door number this level is drawn in

vec4 tex_at(int i, int row, int w) { return texelFetch(mid_tex, ivec2(i % w, row + i / w), 0); }
uniform int bones = 66;
uniform float heads[288];
mat4 skin_m(int b, int f, int row, int w) {
	int i = 3 * (f * bones + b);
	vec4 r0 = tex_at(i, row, w), r1 = tex_at(i + 1, row, w), r2 = tex_at(i + 2, row, w);
	return mat4(vec4(r0.x, r1.x, r2.x, 0.0), vec4(r0.y, r1.y, r2.y, 0.0), vec4(r0.z, r1.z, r2.z, 0.0), vec4(r0.w, r1.w, r2.w, 1.0));
}
void vertex() {
	int W = textureSize(mid_tex, 0).x;
	int bx = int(INSTANCE_CUSTOM.x + 0.5);
	int body = bx % 64;      // (30 Nov: + 64 * his clothes' code)
	vec3 dt0, db0; vec4 dw0;
	dye_of(bx / 64, body, dt0, db0, dw0);      // (a varying cannot be an out parameter)
	v_dt = dt0; v_db = db0; v_dw = dw0;
	vec4 hd = vec4(heads[6 * body], heads[6 * body + 1], heads[6 * body + 2], heads[6 * body + 3]);
	if (low_level) { hd.x = heads[6 * body + 4]; hd.z = heads[6 * body + 5]; }
	int nc = int(hd.x + 0.5);
	v_lo = vec2(float(body), clamp(INSTANCE_CUSTOM.w, 0.0, 1.0));
	if (VERTEX_ID >= nc) {
		VERTEX = vec3(0.0); NORMAL = vec3(0.0, 1.0, 0.0); UV = vec2(0.0);
	} else {
		vec4 ct = tex_at(VERTEX_ID / 2, int(hd.z + 0.5), W);
		vec2 hl = (VERTEX_ID % 2 == 0) ? ct.xy : ct.zw;
		int vi = int(hl.x + 0.5) * 1024 + int(hl.y + 0.5);
		int rv = int(hd.y + 0.5);
		vec4 a = tex_at(vi * 4, rv, W), n = tex_at(vi * 4 + 1, rv, W), bi = tex_at(vi * 4 + 2, rv, W), bw = tex_at(vi * 4 + 3, rv, W);
		int packed = int(INSTANCE_CUSTOM.z + 0.5);
		int start = packed % 128, len = max(packed / 128, 1);
		float fp = INSTANCE_CUSTOM.y;
		int f0 = int(floor(fp + 1e-4));
		float fr = clamp(fp - float(f0), 0.0, 1.0);
		int f1 = start + (f0 - start + 1) % len;
		int rm = int(hd.w + 0.5);
		mat4 m = mat4(0.0);
		for (int k = 0; k < 4; k++) {
			float w = bw[k];
			if (w <= 0.0) continue;
			int b = int(bi[k] + 0.5);
			m += (len > 1 ? skin_m(b, f0, rm, W) * (1.0 - fr) + skin_m(b, f1, rm, W) * fr : skin_m(b, f0, rm, W)) * w;
		}
		VERTEX = (m * vec4(a.xyz, 1.0)).xyz;
		NORMAL = normalize(mat3(m) * n.xyz);
		UV = vec2(a.w, n.w);
	}
	float dist = length((MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz - CAMERA_POSITION_WORLD);
	float fs = smoothstep(split_band.x, split_band.y, dist), ff = smoothstep(fade_band.x, fade_band.y, dist);
	v_f = low_level ? vec2(ff, fs) : vec2(max(fs, ff), 1.0);
}
void fragment() {
	float dn = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	if (dn < v_f.x || dn - v_f.x >= (v_f.y - v_f.x) * v_lo.y) discard;
	vec4 t = texture(albedo_arr, vec3(UV, v_lo.x));
	ALBEDO = t.rgb;
	if (v_dw.z > 0.5) { vec4 m = texture(mask_arr, vec3(UV, v_lo.x)); ALBEDO = dye_apply(t.rgb, m.r, m.g, v_dt, v_db, v_dw); }
	EMISSION = ALBEDO * light_k;
	ROUGHNESS = 0.8;
	SPECULAR = 0.35;
}
