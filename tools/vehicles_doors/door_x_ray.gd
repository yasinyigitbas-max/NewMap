extends SceneTree
## door_x_ray.gd -- <car_id> [l|r]: a review picture of one cut door ALONE and of the body's opening beside it, faces
## coloured by what they are (the car's colour-map alpha: paint white, glass blue, trim grey; the cut's own new faces -
## the door's card and edge strip red, the body's jamb magenta), seen from inside the car and from outside.
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 960x540 -s res://tools/vehicles_doors/door_x_ray.gd -- stern_g
## Saves tools/vehicles_doors/review/xray_<id>_<side>.png (six views; the last two from the driver's eyes at the
## windscreen's pillar: the cut body with the door shut, then the whole uncut body).
var cam: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func _tex(id: String) -> Image:
	var cid := "volt_x" if id == "stern_g" else id
	var img := Image.load_from_file(ProjectSettings.globalize_path("res://vehicles/models/cartex/%s_veh_albedo.png" % cid))
	if img and img.is_compressed():
		img.decompress()
	return img


func _coloured(m: ArrayMesh, img: Image, at: Vector3, added := Color(0.9, 0.15, 0.1)) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var U: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
		var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for t in I.size() / 3:
			var i0 := I[t * 3]; var i1 := I[t * 3 + 1]; var i2 := I[t * 3 + 2]
			var col := Color(0.55, 0.55, 0.55)
			if U[i0].is_equal_approx(U[i1]) and U[i0].is_equal_approx(U[i2]):
				col = added
			elif img:
				var u := (U[i0] + U[i1] + U[i2]) / 3.0
				var al := img.get_pixel(posmod(int(u.x * img.get_width()), img.get_width()), posmod(int(u.y * img.get_height()), img.get_height())).a
				col = Color(0.95, 0.95, 0.92) if al > 0.75 else (Color(0.3, 0.55, 0.95) if al > 0.3 else Color(0.42, 0.42, 0.42))
			for i in [i0, i1, i2]:
				st.set_color(col)
				st.set_normal(N[i])
				st.add_vertex(P[i] + at)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	return mi


func _shot(from: Vector3, to: Vector3) -> Image:
	cam.look_at_from_position(from, to, Vector3.UP)
	for k in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.resize(960, 540)
	return im


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var id: String = a[0]
	var sd: String = a[1] if a.size() > 1 else "l"
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 120, 0)
	root.add_child(sun)
	var sun2 := DirectionalLight3D.new()
	sun2.rotation_degrees = Vector3(-30, -60, 0)
	sun2.light_energy = 0.6
	root.add_child(sun2)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.2, 0.22, 0.25)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.5, 0.5, 0.5)
	root.add_child(env)
	cam = Camera3D.new()
	cam.fov = 50.0
	root.add_child(cam)
	cam.current = true
	var img := _tex(id)
	var body: ArrayMesh = load("res://vehicles/models/lod/%s_q_body_cut.res" % id)
	var door: ArrayMesh = load("res://vehicles/models/lod/%s_q_door_%s.res" % [id, sd])
	var hinge: Vector3 = (body.get_meta("doors") as Dictionary)[sd]["hinge"]
	var s := 1.0 if sd == "l" else -1.0
	# the door alone, 4 m off to the side, in its shut place (its hinge frame moved back)
	var off := Vector3(s * 4.0, 0, 0)
	root.add_child(_coloured(door, img, hinge + off))
	var bmi := _coloured(body, img, Vector3.ZERO, Color(0.85, 0.1, 0.85))
	root.add_child(bmi)
	var dm := hinge + off + Vector3(-s * 0.1, 0.0, -0.45)
	var pics: Array = []
	pics.append(await _shot(dm + Vector3(-s * 1.8, 0.2, 0.3), dm))          # the door's inside
	pics.append(await _shot(dm + Vector3(s * 1.8, 0.2, 0.3), dm))           # the door's outside
	var op := hinge + Vector3(0, 0.1, -0.45)
	pics.append(await _shot(op + Vector3(s * 1.7, 0.25, 0.2), op))          # the body's opening, from outside
	var pil := hinge + Vector3(-s * 0.15, 0.35, -0.05)
	pics.append(await _shot(pil + Vector3(s * 1.2, 0.15, -1.1), pil))       # the windscreen's pillar, from beside and behind
	# from the driver's eyes at the windscreen's pillar on his side: the whole body (the traffic's, uncut) and the cut body
	# with its door shut in place
	var mk: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string("res://vehicles/car_marks.json")) as Dictionary).get(id, {})
	if mk.has("seat_hips"):
		var sh: Array = mk["seat_hips"] if sd == "l" else mk["seat_hips_p"]
		var eye := Vector3(float(sh[0]), float(sh[1]) + 0.62, float(sh[2]) - 0.05)
		var at := Vector3(hinge.x - s * 0.12, eye.y + 0.05, hinge.z + 0.25)
		var shut := _coloured(door, img, hinge)
		root.add_child(shut)
		pics.append(await _shot(eye, at))
		shut.queue_free()
		bmi.queue_free()
		var whole := _coloured(load("res://vehicles/models/lod/%s_q_body.res" % id), img, Vector3.ZERO)
		root.add_child(whole)
		pics.append(await _shot(eye, at))
	var g := Image.create(1920, 540 * ((pics.size() + 1) / 2), false, Image.FORMAT_RGB8)
	for k in pics.size():
		g.blit_rect(pics[k], Rect2i(0, 0, 960, 540), Vector2i((k % 2) * 960, (k / 2) * 540))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/vehicles_doors/review"))
	g.save_png("res://tools/vehicles_doors/review/xray_%s_%s.png" % [id, sd])
	print("XRAY saved ", id, " ", sd)
	quit(0)
