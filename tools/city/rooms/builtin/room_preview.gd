extends SceneTree
## A built-in interior as the bake fills it (BuiltinLib.fill_bay), alone, in two pictures: a cut-away from above (the
## camera's near plane under the ceiling) and an eye-height view from inside the door. For before / after shots.
##   xvfb-run -a godot --rendering-driver opengl3 --path . -s res://tools/city/rooms/builtin/room_preview.gd -- \
##       --model=commercial/com_bank --bay=0 --kind=bank [--t=A] [--mirror] --out=DIR/name
const BL := preload("res://tools/city/rooms/builtin/builtin_lib.gd")

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var model := ""; var bay := 0; var kind := ""; var t := ""; var mirror := false; var out := "user://room_preview"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--model="): model = a.trim_prefix("--model=")
		if a.begins_with("--bay="): bay = int(a.trim_prefix("--bay="))
		if a.begins_with("--kind="): kind = a.trim_prefix("--kind=")
		if a.begins_with("--t="): t = a.trim_prefix("--t=")
		if a == "--mirror": mirror = true
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
	create_timer(300.0).timeout.connect(func() -> void: print("PREVIEW watchdog"); quit(2))
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var it: Node3D = (load(BL.bay_path(model, bay)) as PackedScene).instantiate()
	if t == "":
		var kn := it.get_node_or_null(NodePath("Slots/" + kind))
		if kn == null or kn.get_child_count() == 0: print("PREVIEW no templates for ", kind); quit(1); return
		t = String(kn.get_child(0).name)
	var fl: Array = (it.get_meta(&"floors", []) as Array)[0]
	var fy := float(it.get_meta(&"floor_y", 0.02))
	var ent: Array = (it.get_meta(&"entrances", []) as Array)[0]
	it.free()
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.3, 0.32, 0.36)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.75
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-60, 30, 0); sun.light_energy = 0.6; root.add_child(sun)
	var bld := MeshInstance3D.new(); bld.mesh = BL.compose_near(model, [bay]); root.add_child(bld)
	var room := BL.fill_bay(model, bay, kind, t, mirror, 0, "preview", "preview")
	root.add_child(room)
	for gi: GeometryInstance3D in room.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true
	var x0 := float(fl[0]); var z0 := float(fl[1]); var x1 := float(fl[2]); var z1 := float(fl[3])
	var c := Vector3((x0 + x1) * 0.5, fy, (z0 + z1) * 0.5)
	# 1. from above, cut under the ceiling
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = maxf(x1 - x0, z1 - z0) + 1.0
	cam.position = c + Vector3(0, 30, 0); cam.rotation_degrees = Vector3(-90, 0, 0); cam.near = 30.0 - 2.3; cam.far = 40.0
	await _shot(out + "_top.png")
	# 2. eye height inside the door, looking to the back
	cam.projection = Camera3D.PROJECTION_PERSPECTIVE; cam.fov = 70.0; cam.near = 0.05; cam.far = 60.0
	var dx := (float(ent[2]) + float(ent[3])) * 0.5
	cam.position = Vector3(dx, fy + 1.6, z1 - 0.4); cam.look_at(Vector3(c.x, fy + 1.0, z0))
	await _shot(out + "_door.png")
	print("PREVIEW %s bay %d %s/%s -> %s" % [model, bay, kind, t, out])
	quit(0)

func _shot(path: String) -> void:
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.save_png(path)
