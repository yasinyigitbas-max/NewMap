// The sky wall at the edge of the world: paint, not a texture. Sea colour below the painted horizon, sky above, a
// little faded where the real water touches it, the seams of the 2.5 m panels, rust streaks under some seams.
// Lit like any wall (that is the point: up close it is a wall). No texture reads; ~25 arithmetic steps a pixel.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform vec3 sky_top : source_color = vec3(0.36, 0.56, 0.82);
uniform vec3 sky_low : source_color = vec3(0.74, 0.84, 0.92);
uniform vec3 sea_far : source_color = vec3(0.20, 0.36, 0.44);
uniform vec3 sea_near : source_color = vec3(0.16, 0.30, 0.36);
uniform float horizon = 1.2;          // the painted horizon's height over the real water
uniform float panel = 2.5;
varying vec3 v_local;
void vertex() {
	v_local = VERTEX;
}
float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
void fragment() {
	float y = v_local.y;
	vec3 c = y > horizon ? mix(sky_low, sky_top, smoothstep(horizon, 20.0, y)) : mix(sea_near, sea_far, smoothstep(-2.0, horizon, y));
	c = mix(c, vec3(0.82, 0.84, 0.82), 0.35 * (1.0 - smoothstep(0.0, 1.4, abs(y - 0.2))));      // faded at the water
	vec2 p = vec2(v_local.x, y) / panel;
	vec2 f = abs(fract(p) - 0.5);
	float seam = smoothstep(0.485, 0.497, max(f.x, f.y));
	c *= 1.0 - 0.18 * seam;
	float col = floor(p.x);
	float streak = step(0.72, hash(col)) * smoothstep(0.06, 0.0, abs(fract(p.x) - hash(col + 3.0))) * smoothstep(0.0, 0.7, fract(p.y)) * (1.0 - fract(p.y));
	c = mix(c, vec3(0.42, 0.28, 0.20), streak * 0.5);
	ALBEDO = c;
	ROUGHNESS = 0.85;
}
