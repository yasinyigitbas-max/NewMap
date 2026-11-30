shader_type spatial;
// A closed shop's window showing a room in depth (29 Nov 2026, Yasin: "I want these cheap extras too when the time comes
// to roll out to the city"): one quad on the window's glass, no room drawn. Each pixel's view ray is traced into a box
// behind the glass (RW x RH x RD, the photographed set's size: tools/city/rooms/fake_room_sets.gd) and the face it
// meets is painted from that face's photograph - back wall, side walls, floor, ceiling - so the room shifts in depth
// as you walk past. Unshaded (the photographs carry the room's own light), a soft glass reflection on top.
// The quad: QuadMesh facing +Z (the street), centred on the glass; its size is the glass's.
render_mode unshaded, cull_back, shadows_disabled;

uniform sampler2D tex_back : source_color, filter_linear_mipmap;
uniform sampler2D tex_left : source_color, filter_linear_mipmap;
uniform sampler2D tex_right : source_color, filter_linear_mipmap;
uniform sampler2D tex_floor : source_color, filter_linear_mipmap;
uniform sampler2D tex_ceil : source_color, filter_linear_mipmap;
uniform float room_h = 3.0;
uniform float room_d = 5.0;
uniform vec3 glass_tint : source_color = vec3(0.55, 0.62, 0.68);
uniform float reflect = 0.1;       // how much sky the glass gives back, straight on (more at a glancing angle)
uniform float lit = 0.9;            // the room's lights (1 on; lower for a dark closed shop)
// (30 Nov, package C) the furniture layer of an open shop's storefront (room_lib.storefront_view): the room's furniture
// photographed onto a card at depth mid_d, cut out by its alpha; a ray that meets the card before the box shows it.
// Off for the closed shops (their photographed sets have the furniture on the faces).
uniform bool has_mid = false;
uniform sampler2D tex_mid : source_color, filter_linear_mipmap;
uniform float mid_d = 2.5;
// per window (instance uniforms: one material per set for the whole city)
instance uniform float floor_y = -1.5;     // the room's floor, metres below the glass's centre
instance uniform float room_w = 6.0;       // the room's width (at least the glass's width)
instance uniform float shift_x = 0.0;      // where in the room the glass sits (so neighbouring windows differ)
instance uniform float dim = 1.0;          // this shop's light (a closed one darker)

varying vec3 lpos;
varying vec3 lcam;

void vertex() {
	lpos = VERTEX;
	lcam = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	// (30 Nov, Yasin on build R8: "in an angle room looks totally empty, one degree change and they are full") the quad is
	// 1.2 cm in front of the building's window, which is part of the building's own opaque surface: at street distances the
	// phone's depth buffer cannot tell them apart and the two fought pixel by pixel, the winner changing with the angle.
	// Drawn as if 12 cm nearer the camera (depth only; where it is and what it shows are unchanged): it always wins over
	// its own window, and nothing real stands 12 cm in front of a window's glass.
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 toward = -normalize(vp.xyz);
	POSITION = PROJECTION_MATRIX * vec4(vp.xyz + toward * 0.12, 1.0);
}

void fragment() {
	vec3 p = vec3(lpos.x + shift_x, lpos.y, 0.0);
	vec3 d = normalize(lpos - lcam);
	d.z = min(d.z, -1e-3);
	float hw = room_w * 0.5;
	float tx = ((d.x > 0.0 ? hw : -hw) - p.x) / (abs(d.x) < 1e-5 ? 1e-5 : d.x);
	float ty = ((d.y > 0.0 ? floor_y + room_h : floor_y) - p.y) / (abs(d.y) < 1e-5 ? 1e-5 : d.y);
	float tz = -room_d / d.z;
	float t = min(tz, min(tx, ty));
	vec3 h = p + d * t;
	vec3 c;
	float u_back = (h.x + hw) / room_w;
	float v_wall = 1.0 - (h.y - floor_y) / room_h;
	if (t == tz) {
		c = texture(tex_back, vec2(u_back, v_wall)).rgb;
	} else if (t == tx) {
		if (d.x < 0.0) c = texture(tex_left, vec2(-h.z / room_d, v_wall)).rgb;
		else c = texture(tex_right, vec2(1.0 + h.z / room_d, v_wall)).rgb;
	} else {
		if (d.y < 0.0) c = texture(tex_floor, vec2(u_back, (h.z + room_d) / room_d)).rgb;
		else c = texture(tex_ceil, vec2(u_back, -h.z / room_d)).rgb;
	}
	if (has_mid) {
		float tm = -mid_d / d.z;
		if (tm < t) {
			vec3 hm = p + d * tm;
			vec2 muv = vec2((hm.x + hw) / room_w, 1.0 - (hm.y - floor_y) / room_h);
			if (muv.x > 0.0 && muv.x < 1.0 && muv.y > 0.0 && muv.y < 1.0) {
				vec4 cm = texture(tex_mid, muv);
				if (cm.a > 0.5) { c = cm.rgb; t = tm; }
			}
		}
	}
	// deeper is a little darker (the room's light falls off from the window), the shop's own light, the glass's tint
	c *= mix(1.0, 0.72, clamp(t / (room_d * 1.6), 0.0, 1.0)) * lit * dim;
	c *= mix(vec3(1.0), glass_tint * 1.6, 0.15);
	// the glass: the sky's colour, stronger at a glancing angle (Schlick), a faint vertical streak
	float cosv = clamp(-d.z, 0.0, 1.0);
	float fr = reflect + (1.0 - reflect) * pow(1.0 - cosv, 5.0);
	float streak = 0.5 + 0.5 * sin((lpos.x * 1.7 + lpos.y * 0.35) * 3.0);
	vec3 sky = mix(vec3(0.62, 0.72, 0.82), vec3(0.85, 0.88, 0.9), streak * 0.4);
	ALBEDO = mix(c, sky, clamp(fr * 0.8, 0.0, 0.5));
}
