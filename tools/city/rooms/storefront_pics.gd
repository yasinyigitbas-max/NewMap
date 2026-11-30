extends SceneTree
## The storefront's picture of its own room (29 Nov 2026, Yasin: "The store front is all black from outside"). The
## rooms' windows are opaque (only the door is cut), so from the street a storefront showed the kit's painted dark
## glass. This photographs the room through each storefront from the pavement - eye height, 8 m out - exactly through
## the storefront's glass rectangle (the camera's near plane past the room's front wall), and the room puts the
## picture on the glass as one plate: the shop as a passer-by sees it, for one quad and no room drawn.
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/storefront_pics.gd -- --room=sd_b_nw
## Reads the room's meta "storefronts": [[name, axis, glass plane, wall_at, s0, s1, y0, y1], ...] (rooms_chains.gd);
## writes interiors/rooms/pics/<room>_<name>.png.
const D := "res://map_dc/coronado/city_kit/interiors/rooms/"
func _init() -> void: _run.call_deferred()
func _run() -> void:
	var room := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--room="): room = a.trim_prefix("--room=")
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.2, 0.2, 0.2)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.85, 0.85, 0.9); env.ambient_light_energy = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var r: Node3D = (load(D + room + ".scn") as PackedScene).instantiate(); root.add_child(r)
	for gi: GeometryInstance3D in r.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
	for l: Light3D in r.find_children("*", "Light3D", true, false): l.distance_fade_enabled = false
	DirAccess.make_dir_recursive_absolute(D + "pics")
	var vp := SubViewport.new(); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(vp)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true
	for sf: Array in r.get_meta("storefronts", []):
		var nm := String(sf[0]); var axis := String(sf[1]); var glass := float(sf[2]); var wall := float(sf[3])
		var s0 := float(sf[4]); var s1 := float(sf[5]); var y0 := float(sf[6]); var y1 := float(sf[7])
		var out := signf(glass - wall)
		var back := 8.0      # the camera, this far out from the glass, at the glass's middle height (about eye height)
		var mid := (s0 + s1) * 0.5; var my := (y0 + y1) * 0.5
		var pos := Vector3(mid, my, glass + out * back) if axis == "z" else Vector3(glass + out * back, my, mid)
		var tgt := Vector3(mid, my, glass) if axis == "z" else Vector3(glass, my, mid)
		cam.position = pos; cam.look_at(tgt)
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.fov = rad_to_deg(2.0 * atan((s1 - s0) * 0.5 / back))
		cam.near = back + absf(glass - wall) + 0.12      # past the room's front wall
		cam.far = 60.0
		var w := 1600; var h := int(w * (y1 - y0) / (s1 - s0)) / 4 * 4
		vp.size = Vector2i(w, h)
		for i in 8: await process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
		_glass(im, int(sf[8]) if sf.size() > 8 else 0)
		var p := D + "pics/%s_%s.png" % [room, nm]
		im.save_png(p); print("STOREFRONT ", p, " ", im.get_size())
	quit()

## glass over the photo: a little darker and cooler, a soft sky reflection falling off downwards, a diagonal sheen,
## the storefront's mullions (n panes) as dark bars
func _glass(im: Image, panes: int) -> void:
	var w := im.get_width(); var h := im.get_height()
	for y in h:
		var refl := 0.16 * (1.0 - float(y) / h)
		for x in w:
			var c := im.get_pixel(x, y)
			var sheen := 0.06 if absf(fposmod(float(x) * 0.6 - float(y) * 1.2, w * 0.45) - w * 0.1) < w * 0.03 else 0.0
			c = c * Color(0.88, 0.92, 0.95) * (1.0 - refl) + Color(0.72, 0.8, 0.9) * (refl + sheen)
			im.set_pixel(x, y, c)
	var bar := maxi(3, w / 220)
	for k in range(0, panes + 1):
		var cx := clampi(int(float(w) * k / maxi(panes, 1)), 0, w - 1)
		for x in range(maxi(0, cx - bar), mini(w, cx + bar)):
			for y in h: im.set_pixel(x, y, Color(0.1, 0.1, 0.11))
	for x in w:
		for y in range(0, bar * 2): im.set_pixel(x, y, Color(0.1, 0.1, 0.11)); im.set_pixel(x, h - 1 - y, Color(0.1, 0.1, 0.11))
