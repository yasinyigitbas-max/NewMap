// The new kit's ONE material for a district (assetgen): ONE colour read a pixel, no normal map, no roughness map, no
// second glow read. The shade is in the vertex colour (COLOR.rgb); the sheet's ALPHA is the night light and COLOR.a
// switches it on or off for a face.
// Rooms behind windows (2 Dec 2026): a window face carries UV2 (where it lies on its room's front, and which room);
// the fragment finds where the eye's ray meets that room's box and reads the room's picture THERE instead of at UV -
// still one read. The window's frame, bars, curtains and the sky in its glass are worked out, not read.
// Damaged forms (3 Dec 2026): a window whose colour number is 7 is BROKEN (teeth of glass at its frame, no curtain, no
// reflection in the hole); a wall face whose UV2.y lies in 1..2 is BURNT: soot stands over every window of its storey,
// worked out from where the pixel lies in its bay (UV2.x) and its storey (UV2.y - 1, from the top) - no texture.
// The room numbers below come from <sheet>_layout.json "rooms" (the game sets them once; these defaults are the old quarter's).
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform float glow_strength : hint_range(0.0, 8.0) = 2.4;
uniform vec3 glow_tint : source_color = vec3(1.0, 0.78, 0.48);
uniform float glow_from_colour : hint_range(0.0, 1.0) = 0.0;
uniform vec4 room_grid = vec4(0.606445, 0.788194, 0.062500, 0.049045);    // rooms upstairs: first tile's corner (u, v), the step to the next (u, v)
uniform vec2 room_tile = vec2(0.058594, 0.045573);                      // a tile's size (u, v)
uniform float room_cols = 6.0;
uniform vec3 room_m = vec3(1.45, 1.55, 3.6);                             // half width, half height, depth in metres
uniform vec4 shop_grid = vec4(0.001953, 0.721788, 0.099609, 0.000000);
uniform vec2 shop_tile = vec2(0.095703, 0.062934);
uniform float shop_cols = 10.0;
uniform vec3 shop_m = vec3(1.25, 1.325, 5.0);
uniform float room_far = 0.5;                                            // the back wall's share of a room's picture
uniform float room_day : hint_range(0.0, 1.0) = 0.62;                    // how light a room is by day
uniform vec3 frame_colour : source_color = vec3(0.90, 0.88, 0.82);
uniform vec3 sky_colour : source_color = vec3(0.60, 0.70, 0.82);
uniform vec3 soot_colour : source_color = vec3(0.16, 0.14, 0.13);
uniform vec2 soot_window = vec2(0.19, 0.29);                             // a burnt wall: the window head and sill, as shares of a storey from its top
uniform float soot_half = 0.2;                                           // half a window's width, as a share of a bay
varying vec3 v_eye;   // from the eye to the surface in the wall's own frame: x along the wall, y up, z out of the wall (metres)

void vertex() {
	if (UV2.y >= 2.0) {
		vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL); vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		vec3 v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - CAMERA_POSITION_WORLD;
		v_eye = vec3(dot(v, t), v.y, dot(v, n));
	} else { v_eye = vec3(0.0, 0.0, -1.0); }
}

void fragment() {
	vec2 uv = UV; vec2 gx = dFdx(UV); vec2 gy = dFdy(UV);
	vec2 cell = floor(UV2 * 0.5); bool win = cell.y >= 1.0;
	if (win) {
		vec2 p = ((UV2 - cell * 2.0) - 0.02) / 0.96 * 2.0 - 1.0;         // where on the room's front, -1..1 (y up)
		float shop = step(31.5, cell.x); float idx = cell.x - 32.0 * shop;
		vec3 m = mix(room_m, shop_m, shop);
		vec3 d = vec3(v_eye.x / m.x, v_eye.y / m.y, max(-v_eye.z, 0.001) / m.z);   // the ray into the room (z inward), the room a box -1..1, -1..1, 0..1
		d.xy += step(abs(d.xy), vec2(1e-5)) * 2e-5;
		vec2 txy = (sign(d.xy) - p) / d.xy;
		float tm = min(1.0 / d.z, min(txy.x, txy.y));
		vec3 h = vec3(p, 0.0) + d * tm;                                    // where it meets a wall, the floor, the ceiling or the back
		vec2 q = h.xy / (1.0 + h.z * (1.0 / room_far - 1.0)) * 0.5 + 0.5;  // that place in the room's picture
		vec4 g = mix(room_grid, shop_grid, shop); vec2 ts = mix(room_tile, shop_tile, shop); float cols = mix(room_cols, shop_cols, shop);
		uv = g.xy + g.zw * vec2(mod(idx, cols), floor(idx / cols)) + vec2(q.x, 1.0 - q.y) * ts;
		vec2 pp = (p * 0.5 + 0.5) * ts; gx = dFdx(pp); gy = dFdy(pp);     // (smooth steps for the mip choice: no seams in the room's corners)
	}
	vec4 c = textureGrad(color_map, uv, gx, gy);
	vec3 alb = c.rgb * COLOR.rgb; vec3 glow = mix(glow_tint, c.rgb, glow_from_colour) * (c.a * COLOR.a);
	if (win) {
		float code = cell.y - 1.0; float bars = mod(code, 4.0); float cur = mod(floor(code / 4.0), 4.0);
		vec2 w = UV;                                                      // across the window, 0..1 (y down)
		float cm = cur < 0.5 ? 0.0 : (cur < 1.5 ? step(w.x, 0.24) + step(0.76, w.x) : (cur < 2.5 ? step(w.y, 0.44) : 0.6));
		vec3 inside = mix(c.rgb, COLOR.rgb * (0.82 + 0.18 * sin(w.x * 75.0)), cm);   // the room, or the curtain in front of it (its colour is the vertex colour)
		vec2 e = min(w, 1.0 - w); float fb = 0.0;
		if (bars > 0.5) {
			fb = max(step(e.x, 0.05), step(e.y, 0.032));
			fb = max(fb, bars < 2.5 ? step(abs(w.y - 0.5), 0.016) : max(step(abs(w.x - 0.3333), 0.02), step(abs(w.x - 0.6667), 0.02)));
			if (bars > 1.5) fb = max(fb, bars < 2.5 ? step(abs(w.x - 0.5), 0.025) : step(abs(w.y - 0.5), 0.016));
		}
		float brk = step(6.5, floor(code / 32.0));                          // a broken window: glass only as teeth along the frame
		float teeth = step(min(e.x * 1.6, e.y), 0.05 + 0.20 * abs(fract(w.x * 3.3 + w.y * 4.7 + cell.x * 0.37) - 0.5) * abs(fract(w.x * 7.1 - w.y * 2.9) - 0.5) * 4.0);
		float glass = mix(1.0, teeth, brk);
		float graze = 1.0 - abs(normalize(v_eye).z);
		float refl = clamp(0.06 + 0.34 * graze * graze * graze + 0.05 * step(abs(w.x - w.y * 0.5 - 0.15), 0.06), 0.0, 0.6) * (1.0 - 0.8 * night) * glass;
		alb = mix(mix(inside * room_day, sky_colour, refl), frame_colour, fb);
		glow = inside * glow_tint * (0.95 * max(c.a, 0.35 * cm) * COLOR.a * (1.0 - fb));
	}
	else if (UV2.y >= 1.0) {                                             // a burnt wall: soot from each window's head, widening and thinning to the sill above
		float bx = abs(fract(UV2.x) - 0.5); float sv = UV2.y - 1.0;
		float h = sv < soot_window.x ? soot_window.x - sv : soot_window.x + 1.0 - sv;   // how far above a window's head (shares of a storey)
		float half_w = soot_half + 0.08 + 0.34 * h + 0.03 * sin(sv * 41.0 + UV2.x * 9.0);
		float plume = (1.0 - smoothstep(half_w * 0.5, half_w, bx)) * (1.0 - smoothstep(0.03, 0.62, h));
		alb = mix(alb, soot_colour * (0.6 + 0.4 * c.g), 0.9 * plume); glow *= 1.0 - plume;
	}
	ALBEDO = alb;
	ROUGHNESS = 1.0; METALLIC = 0.0;
	EMISSION = glow * (night * glow_strength);
}
