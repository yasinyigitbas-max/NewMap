// The glass floor of the ship's room: the world far below, as a picture seen through a window (not a texture on the
// floor). The view ray through the glass is carried down `depth` metres and reads the picture there, so the city
// stays put far below while the eye moves; a cloud layer at `cloud_depth` drifts between; Fresnel catches the room's
// light. Unshaded, opaque, 2 texture reads a pixel. `below` takes any top-down picture: in the game, the bake's own
// top-down ground picture of the island (the far world already holds it).
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D below : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;     // G channel: soft cloud noise
uniform float depth = 1500.0;          // metres down to the ground
uniform float world_size = 6000.0;     // metres the picture covers
uniform float cloud_depth = 450.0;
uniform vec3 haze : source_color = vec3(0.58, 0.68, 0.78);
uniform float glass_radius = 1.3;
varying vec3 v_local;
void vertex() {
	v_local = VERTEX;
}
void fragment() {
	vec3 wv = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;        // from the glass to the eye, world
	vec3 d = transpose(mat3(MODEL_MATRIX)) * -wv;             // the ray down through the glass, room frame
	float dy = max(-d.y, 0.08);
	vec2 off = d.xz / dy;
	vec3 city = texture(below, 0.5 + (v_local.xz + off * depth) / world_size).rgb;
	float g = texture(clouds, (v_local.xz + off * cloud_depth) / 700.0 + TIME * vec2(0.004, 0.002)).g;
	float cl = smoothstep(0.60, 0.80, g);
	vec3 col = mix(city, haze, 0.30);
	col = mix(col, vec3(0.93, 0.95, 0.97), cl * 0.75);
	float r = length(v_local.xz) / glass_radius;
	col *= 1.0 - smoothstep(0.82, 1.0, r) * 0.45;
	float fres = pow(1.0 - abs(dot(NORMAL, VIEW)), 4.0);
	ALBEDO = col + vec3(0.55, 0.85, 0.80) * fres * 0.35;
}
