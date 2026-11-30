extends SceneTree
## The closed shops' fake rooms (29 Nov 2026, Yasin: "I want these cheap extras too when the time comes to roll out to
## the city" - a closed shop's window shows a room in depth, not the kit's dark glass; "go for all other than the bake
## and build"). Five small rooms are built here from the kit's own indoor props (room_lib, the same look as the
## hand-made rooms) and each of their five faces is photographed flat (orthographic): the back wall, the left and right
## walls (only the metre nearest each wall: what stands against it), the floor and the ceiling (no props). The window
## shader (interiors/fake_rooms/fake_room.gdshader) traces each pixel's view ray into a box of this size and paints the
## face it meets - a room seen in depth from any angle, drawn as one quad.
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/fake_room_sets.gd [-- --only=shop]
## Writes interiors/fake_rooms/<set>_{back,left,right,floor,ceil}.jpg. The box: x -3 .. 3, y 0 .. 3, z -5 .. 0
## (RW 6, RH 3, RD 5: fake_room.gdshader's defaults).
const R := preload("res://map_dc/coronado/city_kit/interiors/rooms/room_lib.gd")
const OUT := "res://map_dc/coronado/city_kit/interiors/fake_rooms/"
const RW := 6.0
const RH := 3.0
const RD := 5.0

func _init() -> void: _run.call_deferred()

func _make(name: String, fl: String, fl_tint: Color, wall: Color, warm: bool) -> R:
	var r := R.new("fake_" + name, 0.0)
	r.mat("floor", fl, 2.0, fl_tint)
	r.mat("wall", "PaintedPlaster017", 2.0, wall)
	r.mat("ceil", "OfficeCeiling002", 1.2)
	r.plain("skirt", Color(0.15, 0.12, 0.1), 0.5)
	r.plain("light_panel", Color(1.0, 0.98, 0.95), 0.3, 1.4)
	r.plain("pendant_shade", Color(0.2, 0.2, 0.22), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	r.flat("floor", -RW * 0.5, -RD, RW * 0.5, 0.0, 0.0)
	r.flat("ceil", -RW * 0.5, -RD, RW * 0.5, 0.0, RH, false)
	r.wall("wall", "z", -RD, -RW * 0.5, RW * 0.5, 0.0, RH, 1.0)
	r.wall("wall", "x", -RW * 0.5, -RD, 0.0, 0.0, RH, 1.0)
	r.wall("wall", "x", RW * 0.5, -RD, 0.0, 0.0, RH, -1.0)
	for sk: Array in [["z", -RD + 0.01, -RW * 0.5, RW * 0.5], ["x", -RW * 0.5 + 0.01, -RD, 0.0], ["x", RW * 0.5 - 0.01, -RD, 0.0]]:
		if sk[0] == "z": r.box("skirt", Vector3(0.0, 0.05, float(sk[1])), Vector3(RW, 0.1, 0.02))
		else: r.box("skirt", Vector3(float(sk[1]), 0.05, -RD * 0.5), Vector3(0.02, 0.1, RD))
	var col := Color(1.0, 0.86, 0.66) if warm else Color(1.0, 0.98, 0.94)
	for lz: float in [-1.4, -3.6]:
		r.pendant(-1.5, lz, RH, 0.0, col, 0.9, 5.0, true); r.pendant(1.5, lz, RH, 0.0, col, 0.9, 5.0, true)
	return r

func _sets() -> Dictionary:
	var d := {}
	# ---- a shop: shelves along the back, the fridges; a wall shelf on the left; the till on the right
	var r := _make("shop", "Tiles141", Color(0.93, 0.93, 0.9), Color(0.96, 0.95, 0.92), false)
	for gx: float in [-2.4, -1.2, 0.0, 1.2]: r.prop("grocery_shelf", gx, -RD + 0.25, 0.0)
	for fx: float in [2.05, 2.6]: r.prop("drinks_fridge", fx, -RD + 0.4, 0.0)
	for wz: float in [-1.6, -3.2]: r.prop("wall_shelf", -RW * 0.5 + 0.18, wz, 90.0)
	r.prop("grocery_shelf", -RW * 0.5 + 0.25, -4.2, 90.0)
	r.prop("checkout_counter", RW * 0.5 - 0.45, -1.4, -90.0); r.prop("cash_register", RW * 0.5 - 0.4, -1.4, -90.0, 0.95)
	r.prop("magazine_rack", RW * 0.5 - 0.2, -3.2, -90.0)
	d["shop"] = r
	# ---- a cafe: the counter along the back with the espresso machine, the pastry case, the menu; tables on the left
	r = _make("cafe", "WoodFloor034", Color(0.85, 0.72, 0.56), Color(0.95, 0.9, 0.8), true)
	r.prop("shop_counter", -0.9, -RD + 0.45, 0.0); r.prop("shop_counter", 0.92, -RD + 0.45, 0.0)
	r.prop("espresso_machine", -0.9, -RD + 0.4, 180.0, 0.96)
	r.prop("pastry_case", 2.3, -RD + 0.45, 0.0)
	r.prop("menu_board", 0.0, -RD + 0.04, 0.0, 1.9)
	r.prop("wine_backbar", -2.3, -RD + 0.25, 0.0)
	for tz: float in [-1.4, -3.4]:
		r.prop("cafe_table", -RW * 0.5 + 0.45, tz)
		r.prop("cafe_chair", -RW * 0.5 + 0.45, tz - 0.55, 0.0); r.prop("cafe_chair", -RW * 0.5 + 0.45, tz + 0.55, 180.0)
	r.prop("booth_bench", RW * 0.5 - 0.4, -2.2, -90.0)
	r.prop("gallery_frame", RW * 0.5 - 0.04, -3.6, -90.0, 1.3)
	r.prop("potted_plant", RW * 0.5 - 0.35, -0.6)
	d["cafe"] = r
	# ---- an office: a desk at the back with its chair, filing cabinets, a bookcase; the cooler and a board on the right
	r = _make("office", "WoodFloor034", Color(0.62, 0.55, 0.5), Color(0.92, 0.93, 0.94), false)
	r.prop("reception_desk", 0.0, -RD + 0.6, 0.0)
	r.prop("office_chair", 0.0, -RD + 0.15, 180.0)
	r.prop("filing_cabinet", -2.3, -RD + 0.3, 0.0); r.prop("filing_cabinet", -1.75, -RD + 0.3, 0.0)
	r.prop("bookcase", 2.2, -RD + 0.2, 0.0)
	r.prop("whiteboard_wall", -RW * 0.5 + 0.04, -2.6, 90.0, 1.0)
	r.prop("side_chair", -RW * 0.5 + 0.35, -1.2, 90.0); r.prop("side_chair", -RW * 0.5 + 0.35, -1.8, 90.0)
	r.prop("water_cooler", RW * 0.5 - 0.25, -1.2, -90.0)
	r.prop("noticeboard_wall", RW * 0.5 - 0.06, -2.8, -90.0, 1.0)
	r.prop("potted_plant", RW * 0.5 - 0.35, -4.4)
	d["office"] = r
	# ---- clothes: T-shirt walls at the back, rails on the left, the shoe wall on the right
	r = _make("clothes", "WoodFloor034", Color(0.92, 0.86, 0.78), Color(0.97, 0.96, 0.95), false)
	for tw: float in [-1.6, 0.0, 1.6]: r.prop("tshirt_wall", tw, -RD + 0.24, 0.0)
	for cz: float in [-1.4, -3.2]: r.prop("clothes_rack", -RW * 0.5 + 0.5, cz, 90.0)
	r.prop("mannequin", -RW * 0.5 + 0.5, -4.4, 90.0)
	for sz: float in [-1.8, -3.2]: r.prop("shoe_wall", RW * 0.5 - 0.24, sz, -90.0)
	r.prop("shoe_bench", RW * 0.5 - 0.8, -4.3, -90.0)
	d["clothes"] = r
	# ---- empty (for lease): bare primer walls, the boxes the last tenant left, one bare bulb
	r = R.new("fake_empty", 0.0)
	r.mat("floor", "Concrete034", 2.0, Color(0.72, 0.71, 0.69))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.86, 0.85, 0.82))
	r.mat("patch", "PaintedPlaster017", 1.0, Color(0.95, 0.95, 0.94))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(0.85, 0.85, 0.85))
	r.plain("pendant_shade", Color(0.2, 0.2, 0.22), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	r.plain("light_panel", Color(1.0, 0.98, 0.95), 0.3, 1.4)
	r.flat("floor", -RW * 0.5, -RD, RW * 0.5, 0.0, 0.0)
	r.flat("ceil", -RW * 0.5, -RD, RW * 0.5, 0.0, RH, false)
	r.wall("wall", "z", -RD, -RW * 0.5, RW * 0.5, 0.0, RH, 1.0)
	r.wall("wall", "x", -RW * 0.5, -RD, 0.0, 0.0, RH, 1.0)
	r.wall("wall", "x", RW * 0.5, -RD, 0.0, 0.0, RH, -1.0)
	for pt: Vector4 in [Vector4(-1.6, 1.4, 0.9, 0.6), Vector4(0.8, 1.9, 0.6, 0.5), Vector4(2.0, 0.9, 0.7, 0.4)]:      # (filled holes where the shelves were)
		r.box("patch", Vector3(pt.x, pt.y, -RD + 0.006), Vector3(pt.z, pt.w, 0.01))
	r.prop("box_stack", -2.2, -RD + 0.5, 10.0); r.prop("box_open", 1.4, -RD + 0.45, -15.0)
	r.prop("box_moving", -RW * 0.5 + 0.4, -2.0, 30.0)
	r.prop("folding_table_chairs", RW * 0.5 - 0.55, -3.0, -90.0)
	r.pendant(0.0, -2.5, RH, 0.4, Color(1.0, 0.86, 0.66), 0.8, 6.0)
	d["empty"] = r
	return d

func _shot(vp: SubViewport, cam: Camera3D, size: Vector2i, ortho: float, pos: Vector3, rot: Vector3, near: float, far: float, path: String) -> void:
	vp.size = size
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = ortho; cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.position = pos; cam.rotation_degrees = rot; cam.near = near; cam.far = far
	for k in 8: await process_frame
	var img := vp.get_texture().get_image()
	img.save_jpg(ProjectSettings.globalize_path(path), 0.88)
	print("FAKEROOM ", path, " ", img.get_size())

func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = a.trim_prefix("--only=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.1, 0.1, 0.1)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 0.97, 0.92); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var vp := SubViewport.new(); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.own_world_3d = true; root.add_child(vp)
	var we := WorldEnvironment.new(); we.environment = env; vp.add_child(we)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true
	var sets := _sets()
	for nm: String in sets:
		if only != "" and nm != only: continue
		var room: Node3D = (sets[nm] as R).build(); vp.add_child(room)
		for gi: GeometryInstance3D in room.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
		for l: Light3D in room.find_children("*", "Light3D", true, false): l.distance_fade_enabled = false
		var props: Array = room.find_children("Props*", "", false, false) + room.find_children("Goods*", "", false, false)
		var P := OUT + nm + "_"
		# the walls: the camera 1 m out from each wall, looking at it (what stands within the metre is on it)
		await _shot(vp, cam, Vector2i(1024, 512), RH, Vector3(0, RH * 0.5, -RD + 1.6), Vector3(0, 0, 0), 0.02, 1.7, P + "back.jpg")
		await _shot(vp, cam, Vector2i(1024, 614), RH, Vector3(-RW * 0.5 + 1.0, RH * 0.5, -RD * 0.5), Vector3(0, 90, 0), 0.0, 1.1, P + "left.jpg")
		await _shot(vp, cam, Vector2i(1024, 614), RH, Vector3(RW * 0.5 - 1.0, RH * 0.5, -RD * 0.5), Vector3(0, -90, 0), 0.0, 1.1, P + "right.jpg")
		for p: Node in props: (p as Node3D).visible = false
		await _shot(vp, cam, Vector2i(768, 640), RD, Vector3(0, RH - 0.05, -RD * 0.5), Vector3(-90, 0, 0), 0.7, RH, P + "floor.jpg")      # (from under the lamps)
		await _shot(vp, cam, Vector2i(768, 640), RD, Vector3(0, 0.05, -RD * 0.5), Vector3(90, 0, 0), 0.0, RH, P + "ceil.jpg")
		room.queue_free()
		await process_frame
	quit()
