extends SceneTree
## Review pictures (29 Nov, Yasin: "make the inner side of the doors cleaner? they look like patch work, also the cabin
## beam in front of the driver is lost in some of them"): for every car with cut doors, two views: the driver's door
## open, seen from behind it (its inner face); the windscreen's driver-side pillar from the driver's eyes (the door shut), and from
## outside with the open door hidden.
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 960x540 -s res://tests/car/door_inner_shots.gd [-- --only=stern_g]
## Saves tools/vehicles_doors/review/door_inner_<id>.png (two views side by side) and door_inner_all.png (a grid).
const IDS := ["stern_e", "volt_s", "stern_g", "volt_x", "sakura_t", "sakura", "van", "fiamma_r", "fiamma_gt", "taxi",
		"bus_city", "bus_mini", "police_e", "police_x", "ambulance", "utility", "tow", "flatbed", "van_custom"]
const OUT := "res://tools/vehicles_doors/review"
var cam: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func _shot(from: Vector3, to: Vector3) -> Image:
	cam.look_at_from_position(from, to, Vector3.UP)
	for k in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im


func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.substr(7)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, 150, 0)
	root.add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.7, 0.88)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.62, 0.62, 0.64)
	root.add_child(env)
	cam = Camera3D.new()
	cam.fov = 55.0
	root.add_child(cam)
	cam.current = true
	var grid: Array = []
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for m in IDS.size():
		if only != "" and IDS[m] != only:
			continue
		var c: RigidBody3D = ClassDB.instantiate(&"CityCar")
		c.freeze = true
		root.add_child(c)
		c.call(&"become", m, 0, Color(0.75, 0.75, 0.72))
		await process_frame
		if not bool(c.call(&"has_real_doors")) or not c.has_meta(&"car_marks"):
			c.queue_free()
			continue
		c.call(&"set_door", 1.0)
		var mk: Dictionary = c.get_meta(&"car_marks")
		var dl: Dictionary = mk["door_l"]
		var h: Array = dl["hinge"]
		var hinge := Vector3(float(h[0]), float(h[1]), float(h[2]))
		var dlen := float(dl["len"])
		var dh := float(dl["height"])
		# the open door's inner face: from behind the door, out to the side and back, looking at its middle
		var ang := deg_to_rad(float(dl["max_deg"]))
		var door_mid := hinge + Vector3(sin(ang), 0, -cos(ang)) * dlen * 0.5 + Vector3(0, -dh * 0.1, 0)
		var a := await _shot(door_mid + Vector3(-0.2, 0.25, -1.9), door_mid)
		# the windscreen's driver-side pillar: from the driver's eyes, and from outside with the open door hidden
		var wa: Array = mk["wheel"]
		var sh: Array = mk["seat_hips"]
		var pillar := Vector3(hinge.x - 0.12, float(wa[1]) + 0.3, hinge.z - 0.1)
		var eye := Vector3(float(sh[0]), float(sh[1]) + 0.62, float(sh[2]) - 0.05)
		c.call(&"set_door", 0.0)      # (seated, the door is shut: what the driver sees)
		var b := await _shot(eye, pillar)
		c.call(&"set_door", 1.0)
		var doors: Array = []
		for mi: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh and mi.mesh.resource_path.contains("_q_door_l"):
				mi.visible = false
				doors.append(mi)
		var d := await _shot(pillar + Vector3(1.7, 0.0, -0.9), pillar + Vector3(-0.2, -0.15, 0.0))
		for mi: MeshInstance3D in doors:
			mi.visible = true
		var pic := Image.create(1920, 1080, false, Image.FORMAT_RGB8)
		pic.blit_rect(a, Rect2i(0, 0, 960, 540), Vector2i(0, 0))
		pic.blit_rect(b, Rect2i(0, 0, 960, 540), Vector2i(960, 0))
		pic.blit_rect(d, Rect2i(0, 0, 960, 540), Vector2i(0, 540))
		pic.save_png("%s/door_inner_%s.png" % [OUT, IDS[m]])
		pic.resize(960, 540)
		grid.append([IDS[m], pic])
		print("DOORSHOT ", IDS[m])
		c.queue_free()
		await process_frame
	if grid.size() > 1:
		var g := Image.create(960 * 2, 540 * ((grid.size() + 1) / 2), false, Image.FORMAT_RGB8)
		for k in grid.size():
			g.blit_rect(grid[k][1], Rect2i(0, 0, 960, 540), Vector2i((k % 2) * 960, (k / 2) * 540))
		g.save_png("%s/door_inner_all.png" % OUT)
	print("DOORSHOT done")
	quit(0)
