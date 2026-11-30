// SKY LITE (30 Nov 2026, reports/SKY REFLECTION.md). The sky reflection only where it can be seen.
// The engine's sky reflection is ONE read of its radiance map (a blurred copy of the sky) in every lit pixel, walls and
// asphalt included, where it adds a faint sheen of a few per cent. With CK_SKY_LITE (a define the streamer adds at
// run time, like CK_TIERS: CityStream.sky_lite, rig --skylite=0|1) a shader has `render_mode ambient_light_disabled`
// (no read, no ambient from the engine) and adds the same light itself, as EMISSION, at the end of fragment():
//   EMISSION += ck_lite_light(ALBEDO, ROUGHNESS, METALLIC, 0.5, AO, NORMAL, VIEW, INV_VIEW_MATRIX);
//  - the ambient light: the engine's plain colour (look.gd: ambient_light_source COLOR) x AO x albedo x (1 - metal),
//    as the engine does it (ck_sky_amb = that colour in linear x energy; look.gd sets it with the environment's);
//  - the sky's sheen on texels of roughness 0.4 and more (walls, roofs, asphalt, leaves, rough metal): the engine's
//    own terms (reflection vector bent by roughness, horizon, specular occlusion, Lazarov's Fresnel fit), with the
//    blurred sky taken from three colours look.gd works out from the hour's sky (ck_sky_hi straight up, ck_sky_lo at
//    the horizon, ck_sky_dn below it): NO texture read;
//  - on smooth texels (glass, polished metal, roughness under 0.4): one read of the look's soft sky (ck_sky_soft,
//    32 x 32 upper half sphere, blurred about as much as the engine's map at glass's roughness), faded into the three
//    colours between roughness 0.15 and 0.4. Clouds and the sun's glow stay in the windows.
// ck_sky_lite (global): 1 = all of the above; 0 = the ambient only (no sheen, no read): the A/B of the sheen's cost.
// Per lit pixel: ~30 arithmetic steps and no texture read, plus one read of a 4 KB texture on smooth texels; the
// engine's way was one filtered read of its radiance map (and its own ~45 steps) on every lit pixel.
// Not handled (the engine's way did them): the normal map's effect on the sheen (the geometric normal is used),
// reflection probes (there are none in the city), the screen-space roughness limiter.
#ifdef CK_SKY_LITE
global uniform vec3 ck_sky_amb;
global uniform vec3 ck_sky_hi;
global uniform vec3 ck_sky_lo;
global uniform vec3 ck_sky_dn;
global uniform vec3 ck_sky_sunc;      // the sun's glow x its lobe weight (look.gd), added by the reflection's direction
global uniform vec3 ck_sky_sund;      // towards the sun (world)
global uniform float ck_sky_lite;
global uniform sampler2D ck_sky_soft : filter_linear, repeat_disable;

// the upper half of the sphere in a square (world direction, y >= 0); look.gd's soft sky is drawn in the same layout
vec2 ck_hemi_oct(vec3 d) {
	vec2 p = d.xz / (abs(d.x) + abs(d.y) + abs(d.z));
	return vec2(p.x + p.y, p.x - p.y) * 0.5 + 0.5;
}

// the light the engine's ambient and sky reflection gave this texel (n, v: view space, unit length)
vec3 ck_lite_light(vec3 albedo, float rough, float metal, float spec, float ao, vec3 n, vec3 v, mat4 inv_view) {
	vec3 amb = ck_sky_amb * ao;
	vec3 col = amb * albedo * (1.0 - metal);
	if (ck_sky_lite < 0.5) return col;
	vec3 r = mix(reflect(-v, n), n, rough * rough);      // the engine's reflection vector (bent towards the normal)
	float horizon = min(1.0 + dot(r, n), 1.0);
	vec3 rw = mat3(inv_view) * r;
	float ry = rw.y * inversesqrt(max(dot(rw, rw), 1.0e-6));
	vec3 sky = ry >= 0.0 ? mix(ck_sky_lo, ck_sky_hi, ry) : mix(ck_sky_lo, ck_sky_dn, -ry);
	float sd = max(dot(rw, ck_sky_sund), 0.0) * inversesqrt(max(dot(rw, rw), 1.0e-6));
	sky += ck_sky_sunc * (sd * sd);
	if (rough < 0.4) {
		vec3 s = textureLod(ck_sky_soft, ck_hemi_oct(vec3(rw.x, max(rw.y, 0.0), rw.z)), 0.0).rgb;
		s = mix(s, sky, smoothstep(0.0, 0.15, -ry));      // under the horizon the engine's map is plain: the colours, not the horizon's streaks
		sky = mix(s, sky, smoothstep(0.15, 0.4, rough));
	}
	// the engine's specular occlusion: from the brightness of the ambient light (dark corners reflect less)
	float so = min(dot(amb, vec3(0.3, 0.59, 0.11)) * 8.0, 1.0);
	so = max(min((1.0 - rough) * metal * so * 10.0, 1.0), so);
	// the engine's environment BRDF (Lazarov 2013)
	vec3 f0 = mix(vec3(0.16 * spec * spec), albedo, metal);
	vec4 rr = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
	float nv = clamp(dot(n, v), 0.0, 1.0);
	float a004 = min(rr.x * rr.x, exp2(-9.28 * nv)) * rr.x + rr.y;
	vec2 env = vec2(-1.04, 1.04) * a004 + rr.zw;
	vec3 fs = env.x * f0 + env.y * clamp(50.0 * f0.g, metal, 1.0);
	return col + sky * fs * (horizon * horizon * so);
}
#endif
