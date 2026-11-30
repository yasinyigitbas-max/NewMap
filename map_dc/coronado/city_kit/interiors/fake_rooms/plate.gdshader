shader_type spatial;
// A sign on a closed shop's glass or door (SORRY WE'RE CLOSED, FOR LEASE ...; interiors/rooms/closed_extras.gd). (30 Nov,
// Yasin on build R8: "even the sorry we are closed signs change with that single degree change") it was a plain
// StandardMaterial3D 2-3 cm off the door / glass, which are part of the building's opaque surface: the two fought in the
// depth buffer, the winner changing with the angle. Same picture, unshaded, cut out; drawn as if 12 cm nearer the camera
// (depth only: where it is and what it shows are unchanged), like the fake rooms (fake_room.gdshader).
render_mode unshaded, cull_back, shadows_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform float pull = 0.12;      // metres drawn nearer the camera (a storefront's decals: 0.16, in front of its room view's 0.12)

void vertex() {
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * vec4(vp.xyz - normalize(vp.xyz) * pull, 1.0);
}

void fragment() {
	vec4 c = texture(tex, UV);
	ALBEDO = c.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
