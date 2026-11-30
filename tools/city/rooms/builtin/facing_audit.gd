extends SceneTree
## Facing audit (29 Nov 2026, Yasin: "mostly props facing the wrong way"). Renders every prop the built-in interiors use
## (interiors/builtin/furniture_sets.json), each ALONE at yaw 0, from four sides: +Z, +X, -Z, -X, a 3/4 view from above.
## A red arrow on the floor points along the prop's +Z: the side fill_bay turns toward the slot's user (the customer at
## a counter, the sitter at a desk, the room for a wall item). The pictures go to OUT/<prop>_<z|x|nz|nx>.png and are
## put together, with labels, by facing_sheets.py; the verdicts go into interiors/builtin/prop_fronts.json.
##   xvfb-run -a godot --rendering-driver opengl3 --path . -s res://tools/city/rooms/builtin/facing_audit.gd -- --out=DIR [--props=a,b]
const BL := preload("res://tools/city/rooms/builtin/builtin_lib.gd")
const K := preload("res://tools/city/pilot/kit_lib.gd")

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var out := "user://facing_audit"; var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--props="): only = a.trim_prefix("--props=").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	create_timer(1800.0).timeout.connect(func() -> void: print("FACING watchdog"); quit(2))
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.66, 0.7)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); root.add_child(sun)
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true; cam.fov = 40.0
	var floor_mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(12, 12); floor_mi.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.78, 0.76, 0.72); floor_mi.material_override = fm; root.add_child(floor_mi)
	# the +Z arrow: a shaft and a head, flat on the floor
	var red := StandardMaterial3D.new(); red.albedo_color = Color(0.95, 0.08, 0.08); red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var shaft := MeshInstance3D.new(); var sb := BoxMesh.new(); sb.size = Vector3(0.08, 0.01, 0.7); shaft.mesh = sb; shaft.material_override = red; root.add_child(shaft)
	var head := MeshInstance3D.new(); var hp := PrismMesh.new(); hp.size = Vector3(0.3, 0.3, 0.01); head.mesh = hp; head.material_override = red
	head.rotation_degrees = Vector3(-90, 0, 0); root.add_child(head)
	var names := {}
	if only.is_empty():
		var sets: Dictionary = BL.sets()
		for k: String in sets:
			if k.begins_with("_"): continue
			var st: Dictionary = sets[k]
			for slot: String in st:
				if slot.begins_with("_") or slot == "required" or not (st[slot] is Array): continue
				for v: Variant in st[slot]: names[String(v)] = true
	else:
		for v in only: names[v] = true
	var res := {}
	var keys := names.keys(); keys.sort()
	for nm: String in keys:
		var f := BL.prop_file(nm)
		if f == "": print("FACING no file ", nm); res[nm] = {"file": ""}; continue
		var inst: Node = BL.glb_scene(f)
		var src := K._first_mesh(inst)
		if src == null: print("FACING no mesh ", nm); inst.free(); continue
		var mi := MeshInstance3D.new(); mi.mesh = src.mesh; mi.transform = src.transform; root.add_child(mi)
		var ab := mi.transform * src.mesh.get_aabb(); var c := ab.get_center(); var r := maxf(ab.size.length() * 0.5, 0.35)
		floor_mi.position = Vector3(c.x, ab.position.y - 0.002, c.z)
		var az := ab.end.z + 0.15
		shaft.position = Vector3(c.x, ab.position.y + 0.004, az + 0.35); head.position = Vector3(c.x, ab.position.y + 0.005, az + 0.85)
		var views := {"z": Vector3(0, 0, 1), "x": Vector3(1, 0, 0), "nz": Vector3(0, 0, -1), "nx": Vector3(-1, 0, 0)}
		for vk: String in views:
			var d: Vector3 = views[vk]
			# a 3/4 view: from that side, a little to its left, from above
			var side := d.rotated(Vector3.UP, deg_to_rad(25.0))
			cam.position = c + side * r * 2.9 + Vector3(0, r * 1.5, 0); cam.look_at(c + Vector3(0, -r * 0.1, 0))
			sun.global_transform = Transform3D(Basis(), Vector3.ZERO); sun.look_at(-(side + Vector3(0, 1.4, 0)).normalized())
			for i in 4: await process_frame
			await RenderingServer.frame_post_draw
			var im := root.get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
			var s := mini(im.get_width(), im.get_height())
			im = im.get_region(Rect2i((im.get_width() - s) / 2, (im.get_height() - s) / 2, s, s)); im.resize(320, 320)
			im.save_png(out + "/" + nm + "_" + vk + ".png")
		res[nm] = {"file": f, "size": [snappedf(ab.size.x, 0.01), snappedf(ab.size.y, 0.01), snappedf(ab.size.z, 0.01)]}
		mi.free(); inst.free()
		print("FACING ", nm)
	var fo := FileAccess.open(out + "/facing.json", FileAccess.WRITE); fo.store_string(JSON.stringify(res, " ", true)); fo.close()
	print("FACING done ", res.size())
	quit(0)
