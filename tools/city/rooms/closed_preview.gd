extends SceneTree
## Preview of the closed shops' extras (29 Nov 2026): a few closed shops of the plan (interiors/closed_extras.json), each
## in its own piece, dressed (interiors/rooms/closed_extras.gd), photographed from the pavement head-on and at an angle
## (the fake room must move in depth as you walk past).
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/closed_preview.gd -- --out=DIR [--ids=a,b]
const CX := preload("res://map_dc/coronado/city_kit/interiors/rooms/closed_extras.gd")
const PLAN := "res://map_dc/coronado/city_kit/interiors/closed_extras.json"
const PIECES := "res://map_dc/coronado/city_kit/pieces/"
func _init() -> void: _run.call_deferred()

func _contracts() -> Dictionary:
	var ms := {}
	for f in DirAccess.get_files_at("res://map_dc/coronado/city_kit/interiors/"):
		if f.begins_with("room_contracts") and f.ends_with(".json"):
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/interiors/" + f))
			ms.merge(d.get("models", d))
	return ms

func _run() -> void:
	var out := "user://closed_preview"; var ids: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--ids="): ids = a.trim_prefix("--ids=").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PLAN)).rooms
	var cs := _contracts()
	if ids.is_empty():      # one of each kind of dressing
		var seen := {}
		for id: String in plan:
			var k := String(plan[id].set) + "+" + String(plan[id].sign)
			if not seen.has(k): seen[k] = true; ids.append(id)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.74, 0.86)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.shadow_enabled = true; root.add_child(sun)
	var cam := Camera3D.new(); cam.fov = 55; root.add_child(cam); cam.current = true
	for id: String in ids:
		var e: Dictionary = plan[id]
		var ps := load(PIECES + String(e.piece) + ".scn") as PackedScene
		if ps == null: print("PREVIEW no piece ", e.piece); continue
		var piece: Node3D = ps.instantiate(); root.add_child(piece)
		var b := piece.get_node_or_null("Buildings/" + String(e.label)) as Node3D
		if b == null: print("PREVIEW no building ", e.label); piece.queue_free(); continue
		b.add_child(CX.dress(e, cs[String(e.model)]))
		var bx: Transform3D = b.global_transform
		var mid := 0.0
		if e.get("bay") != null: mid = (float(e.bay[0]) + float(e.bay[1])) * 0.5
		var wins := CX.windows(e, cs[String(e.model)])
		if not wins.is_empty(): mid = float(wins[0].along) if wins.size() == 1 else (float(wins[0].along) + float(wins[-1].along)) * 0.5
		var fz := 0.0
		for wd: Dictionary in wins: fz = maxf(fz, float(wd.plane))
		for v: Array in [["front", Vector3(mid, 1.7, fz + 8.0), Vector3(mid, 1.9, fz)], ["angle", Vector3(mid + 6.0, 1.7, fz + 5.0), Vector3(mid - 1.0, 1.7, fz)]]:
			cam.global_position = bx * (v[1] as Vector3); cam.look_at(bx * (v[2] as Vector3), Vector3.UP)
			for k in 10: await process_frame
			root.get_viewport().get_texture().get_image().save_png(out.path_join("%s_%s.png" % [id, v[0]]))
		print("PREVIEW ", id, " ", e.set, " ", e.sign, " windows ", wins.size())
		piece.queue_free(); await process_frame
	quit()
