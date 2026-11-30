// The birds far away and in flocks: one MultiMesh, one draw for the whole flock, no skeletons, no AnimationPlayer.
// The clips are baked into bird_vat.png (vertex positions per frame, 8 bit inside the box vat_min..vat_max); each
// vertex finds its column through UV2.x. Per instance (MultiMesh custom data, use_custom_data = true):
//   r = clip: 0 flap, 1 glide, 2 perch idle, 3 peck, 4 = flap and glide in turn (a gull over the bay)
//   g = time offset in seconds (so no two birds move together)
//   b = skin: 0 gull, 1 pigeon, 2 crow
//   a = orbit speed in rad/s (0 = stays on its transform; else it circles the transform's origin at orbit_radius,
//       banking into the turn; the radius is in the instance's own units, so it scales with the bird)
// Per vertex: 4 texel fetches (2 frames of 2 clips when blending), ~60 arithmetic steps; the far bird has 71 vertices.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D vat : filter_nearest, repeat_disable;
uniform vec3 vat_min;
uniform vec3 vat_max;
uniform vec4 clip_start;          // first row of clips 0-3 (bird_vat.json)
uniform vec4 clip_len;            // rows of clips 0-3
uniform float fps = 30.0;
uniform float vat_w = 128.0;     // VAT columns
uniform float orbit_radius = 12.0;
uniform float flap_glide_period = 7.0;     // clip 4: seconds per flap + glide cycle (flapping the first 40 %)

vec3 vat_pos(int col, float clip, float t) {
	int c = int(clip);
	float start = c == 0 ? clip_start.x : (c == 1 ? clip_start.y : (c == 2 ? clip_start.z : clip_start.w));
	float len = c == 0 ? clip_len.x : (c == 1 ? clip_len.y : (c == 2 ? clip_len.z : clip_len.w));
	float f = mod(t * fps, len);
	float f0 = floor(f);
	float f1 = mod(f0 + 1.0, len);
	vec3 a = texelFetch(vat, ivec2(col, int(start + f0)), 0).rgb;
	vec3 b = texelFetch(vat, ivec2(col, int(start + f1)), 0).rgb;
	return vat_min + mix(a, b, f - f0) * (vat_max - vat_min);
}

void vertex() {
	vec4 ic = INSTANCE_CUSTOM;
	float t = TIME + ic.g;
	int col = int(UV2.x * vat_w);
	vec3 p;
	if (ic.r > 3.5) {
		float ph = mod(t, flap_glide_period) / flap_glide_period;
		float w = smoothstep(0.36, 0.44, ph) * (1.0 - smoothstep(0.94, 1.0, ph));
		p = mix(vat_pos(col, 0.0, t), vat_pos(col, 1.0, t), w);
	} else {
		p = vat_pos(col, floor(ic.r + 0.5), t);
	}
	if (abs(ic.a) > 0.0001) {
		float s = sign(ic.a);
		float bank = 0.30 * s;
		p = vec3(p.x * cos(bank) - p.y * sin(bank), p.x * sin(bank) + p.y * cos(bank), p.z);
		p.x += orbit_radius * s;
		p.y += sin(t * 0.37 + ic.g) * 0.06 * orbit_radius;
		float ang = -ic.a * t;
		p = vec3(p.x * cos(ang) + p.z * sin(ang), p.y, -p.x * sin(ang) + p.z * cos(ang));
	}
	VERTEX = p;
	float k = floor(ic.b + 0.5);
	UV += vec2(mod(k, 2.0), floor(k * 0.5)) * 0.5;
}
void fragment() {
	ALBEDO = texture(atlas, UV).rgb;
	ROUGHNESS = 0.85;
}
