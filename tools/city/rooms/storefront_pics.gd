extends SceneTree
## The storefront's picture of its own room (29 Nov 2026, Yasin: "The store front is all black from outside"). The
## rooms' windows are opaque (only the door is cut), so from the street a storefront showed the kit's painted dark
## glass. This photographs the room through each storefront from the pavement - eye height, 8 m out - exactly through
## the storefront's glass rectangle (the camera's near plane past the room's front wall), and the room puts the
## picture on the glass as one plate: the shop as a passer-by sees it, for one quad and no room drawn.
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/storefront_pics.gd -- --room=sd_b_nw
## Reads the room's meta "storefronts": [[name, axis, glass plane, wall_at, s0, s1, y0, y1], ...] (rooms_chains.gd);
## writes interiors/rooms/pics/<room>_<name>.png.
## (30 Nov, Yasin on R11, shot 11: "inside of the shop isnt shown parallax, just painted over the window static") --faces:
## instead, the five faces of the box behind each storefront (its width + 2 m, the room's floor to its ceiling, from the
## glass back to the first wall behind it, at most 10 m), photographed flat from the room itself as
## tools/city/rooms/fake_room_sets.gd does it for the closed shops: views/<room>_<name>_{back,left,right,floor,ceil}.jpg and
## <room>_<name>_box.json. room_lib.storefront_view draws them with interiors/fake_rooms/fake_room.gdshader: the room in
## depth from any angle. Needs a room built since 30 Nov (meta floor_y, ceil_y).
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/rooms/storefront_pics.gd -- --room=sd_b_nw --faces
##   (--room=all --faces: every room that has storefronts; the side and back faces show what the street sees past them,
##   flattened onto the box: the room goes on beyond the storefront's width)
const D := "res://map_dc/coronado/city_kit/interiors/rooms/"
func _init() -> void: _run.call_deferred()
func _run() -> void:
	var room := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--room="): room = a.trim_prefix("--room=")
	if OS.get_cmdline_user_args().has("--faces"):
		if room == "all":      # (every room with storefronts, one process)
			for f in DirAccess.get_files_at(D):
				if f.ends_with(".scn"): await _faces(f.get_basename())
		else: await _faces(room)
		quit(); return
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

## ------------------------------------------------------------------------------------------------- the faces (--faces)
func _faces(room: String) -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.1, 0.1, 0.1)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 0.97, 0.92); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var vp := SubViewport.new(); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.own_world_3d = true; root.add_child(vp)
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true
	var holder := Node3D.new(); vp.add_child(holder)
	var r: Node3D = (load(D + room + ".scn") as PackedScene).instantiate(); holder.add_child(r)
	if not r.has_meta(&"floor_y") or not r.has_meta(&"ceil_y"):
		print("STOREFRONT %s: built before 30 Nov (no floor_y / ceil_y): rebuild the room first" % room); vp.queue_free(); return
	for gi: GeometryInstance3D in r.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
	for l: Light3D in r.find_children("*", "Light3D", true, false): l.distance_fade_enabled = false
	for nn: String in ["BrandStreet", "BrandGlass", "LightSeal", "Signs"]:
		var g := r.find_child(nn, true, false) as Node3D
		if g: g.visible = false
	for v: Node in r.find_children("View_*", "", true, false): (v as Node3D).visible = false
	var fy := float(r.get_meta(&"floor_y")) + 0.02; var cy := float(r.get_meta(&"ceil_y"))
	var floors: Array = r.get_meta(&"floors", []); var boxes: Array = r.get_meta(&"boxes", [])
	var props: Array = r.find_children("Props", "", false, false) + r.find_children("Goods", "", false, false)
	for sf: Array in r.get_meta("storefronts", []):
		var nm := String(sf[0]); var axis := String(sf[1]); var glass := float(sf[2]); var wall := float(sf[3])
		var s0 := float(sf[4]); var s1 := float(sf[5])
		var out := signf(glass - wall); var mid := (s0 + s1) * 0.5
		var n := (Vector3(0, 0, 1) if axis == "z" else Vector3(1, 0, 0)) * out
		var xa := Vector3.UP.cross(n)
		# the depth: from the glass inward to the first wall the room builds across the storefront, else its floor's end
		var far := 0.0      # (the far edge of the room's floors, seen from this glass)
		for f: Array in floors:
			var e := (float(f[1]) if out > 0 else float(f[3])) if axis == "z" else (float(f[0]) if out > 0 else float(f[2]))
			far = maxf(far, absf(glass - e))
		for b: Array in boxes:
			if not String(b[6]).begins_with("wall") or float(b[1]) - float(b[4]) * 0.5 > fy + 0.3 or float(b[4]) < 1.0: continue
			var a0 := (float(b[0]) - float(b[3]) * 0.5) if axis == "z" else (float(b[2]) - float(b[5]) * 0.5)
			var a1 := (float(b[0]) + float(b[3]) * 0.5) if axis == "z" else (float(b[2]) + float(b[5]) * 0.5)
			if minf(a1, s1) - maxf(a0, s0) < 0.2: continue      # (any wall standing behind part of the glass: the street sees it)
			var cc := float(b[2]) if axis == "z" else float(b[0]); var hh := (float(b[5]) if axis == "z" else float(b[3])) * 0.5
			var dist := (glass - (cc + hh)) if out > 0 else ((cc - hh) - glass)
			if dist > 0.8: far = minf(far, dist)
		var Dd := clampf(far, 2.5, 10.0); var W := maxf(s1 - s0 + 2.0, 4.0); var Hh := maxf(cy - fy, 2.2)
		# the storefront's frame: origin on the glass at its middle, the floor at y 0, +Z out to the street
		var L := Transform3D(Basis(xa, Vector3.UP, n), (Vector3(mid, fy, glass) if axis == "z" else Vector3(glass, fy, mid)))
		holder.transform = L.affine_inverse()
		var P := D + "views/%s_%s_" % [room, nm]
		await _shot(vp, cam, Vector2i(512, maxi(64, int(512.0 * Hh / W))), Hh, Vector3(0, Hh * 0.5, -Dd + 1.6), Vector3(0, 0, 0), 0.02, 30.0, P + "back.jpg")
		await _shot(vp, cam, Vector2i(512, maxi(64, int(512.0 * Hh / Dd))), Hh, Vector3(-W * 0.5 + 1.0, Hh * 0.5, -Dd * 0.5), Vector3(0, 90, 0), 0.0, 30.0, P + "left.jpg")
		await _shot(vp, cam, Vector2i(512, maxi(64, int(512.0 * Hh / Dd))), Hh, Vector3(W * 0.5 - 1.0, Hh * 0.5, -Dd * 0.5), Vector3(0, -90, 0), 0.0, 30.0, P + "right.jpg")
		# the furniture layer: the room's things between 0.3 m and (card + 1.5 m) behind the glass, flat onto a card at
		# depth Md, on a transparent ground (nothing of the room's build: walls, floor, ceiling hidden)
		var Md := clampf(Dd * 0.4, 1.5, 3.5)
		var hid: Array = []
		for gi: GeometryInstance3D in r.find_children("*", "GeometryInstance3D", true, false):
			var under := false; var q: Node = gi
			while q != null and q != r:
				if String(q.name) in ["Props", "Goods"]: under = true
				q = q.get_parent()
			if not under and gi.visible: gi.visible = false; hid.append(gi)
		vp.transparent_bg = true; env.background_mode = Environment.BG_CLEAR_COLOR
		await _shot(vp, cam, Vector2i(512, maxi(64, int(512.0 * Hh / W))), Hh, Vector3(0, Hh * 0.5, -0.3), Vector3(0, 0, 0), 0.0, Md + 1.2, P + "mid.png", true)
		vp.transparent_bg = false; env.background_mode = Environment.BG_COLOR
		for gi2: GeometryInstance3D in hid: gi2.visible = true
		for p: Node in props: (p as Node3D).visible = false
		await _shot(vp, cam, Vector2i(384, maxi(64, int(384.0 * Dd / W))), Dd, Vector3(0, Hh - 0.05, -Dd * 0.5), Vector3(-90, 0, 0), 0.7, Hh, P + "floor.jpg")
		await _shot(vp, cam, Vector2i(384, maxi(64, int(384.0 * Dd / W))), Dd, Vector3(0, 0.05, -Dd * 0.5), Vector3(90, 0, 0), 0.0, Hh, P + "ceil.jpg")
		for p: Node in props: (p as Node3D).visible = true
		var jf := FileAccess.open(P + "box.json", FileAccess.WRITE)
		jf.store_string(JSON.stringify({"w": snappedf(W, 0.01), "h": snappedf(Hh, 0.01), "d": snappedf(Dd, 0.01), "mid_d": snappedf(Md, 0.01), "floor_y": snappedf(fy, 0.001), "made_by": "tools/city/rooms/storefront_pics.gd --faces"}, " ")); jf.close()
		print("STOREFRONT %s %s: box %.1f x %.1f x %.1f m (w h d)" % [room, nm, W, Hh, Dd])
	vp.queue_free()
	await process_frame

func _shot(vp: SubViewport, cam: Camera3D, size: Vector2i, ortho: float, pos: Vector3, rot: Vector3, near: float, far: float, path: String, alpha := false) -> void:
	vp.size = size
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = ortho; cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.position = pos; cam.rotation_degrees = rot; cam.near = near; cam.far = far
	for _i in 4: await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	if alpha: img.convert(Image.FORMAT_RGBA8); img.save_png(ProjectSettings.globalize_path(path)); return
	img.convert(Image.FORMAT_RGB8)
	img.save_jpg(ProjectSettings.globalize_path(path), 0.85)

