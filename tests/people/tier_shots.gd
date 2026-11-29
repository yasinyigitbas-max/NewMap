extends SceneTree
## Pictures of the crowd's tiers (29 Nov, the middle tier: native/src/city_crowd_mid.cpp). Windowed (it draws):
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 1280x720 -s res://tests/people/tier_shots.gd -- --out=reports/crowd_mid_tier [--near=8] [--nomid] [--tag=NAME]
## (tier "card": the far card of his body, 29 Nov; "band": middle figure and card dissolving into each other)
## The crowd round the town centre, the new people on, over a plain grey floor at the pavement's height (no city: the
## streamer is not run here). One walker is followed; the camera stands 3, 10, 20 and 30 m from him (beside him, a
## little ahead), at eye height, and takes two pictures: the game's lens (74 degrees) and a narrow one on him (the
## tier is chosen by distance, so the narrow lens shows the same figure the player sees, larger). Each file's name
## says the distance, the lens and the tier he was drawn in (full / mid / far / band / handoff).
## Then one street picture at eye height. Cloud pictures: no shadows, plain light (lavapipe).
var crowd: Node3D
var cam: Camera3D
var t := 0.0
var step := 0
var opt := {"at": "0,-600", "near": "8", "out": "reports/crowd_mid_tier", "people": "300", "tag": ""}
var nomid := false
var target := -1
var dists := [3.0, 10.0, 20.0, 30.0, 50.0]
var di := 0
var t0 := 0.0
var start := Vector3.ZERO
var shots: Array = []

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--nomid": nomid = true
		elif a.begins_with("--") and "=" in a: opt[a.substr(2).get_slice("=", 0)] = a.get_slice("=", 1)
	var xz := String(opt.at).split_floats(",")
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", int(opt.people)); crowd.set(&"hour", 12.5); crowd.set(&"near_max", int(opt.near))
	if nomid: crowd.set(&"mid_tier", false)
	if opt.has("density"): crowd.set(&"density", float(opt.density))
	if opt.has("split"): var sp := String(opt.split).split_floats(","); crowd.set(&"mid_split", Vector2(sp[0], sp[1]))
	root.add_child(crowd)
	cam = Camera3D.new(); cam.fov = 74.0; cam.near = 0.08; cam.far = 600.0; cam.position = Vector3(xz[0], 40, xz[1]); root.add_child(cam); cam.current = true
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.light_energy = 1.1; root.add_child(sun)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.72, 0.85)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.75, 0.78, 0.85); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)

func _process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	match step:
		0:
			if t < 1.0: return false
			var pv: Dictionary = crowd.call(&"pavement_near", cam.position, 60.0)
			if not bool(pv.get("ok", false)): print("SHOTS no pavement near the start"); quit(1); return true
			start = pv.at
			var floor := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(600, 600); floor.mesh = pm
			var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.45, 0.45, 0.43); fm.roughness = 0.95; floor.material_override = fm
			floor.position = start - Vector3(0, 0.03, 0); root.add_child(floor)
			cam.position = start + Vector3(0, 1.65, 0)
			crowd.call(&"set_trav_people", true)
			step = 1; t0 = t
		1:
			# settle: every body made ahead, the hand-offs of the start done
			var st: Dictionary = crowd.call(&"stats")
			if (int(st.get("bodies_made_ahead", 0)) < 24 and not nomid) or t - t0 < 6.0: return false
			# the walker followed: walking, 6-16 m from the camera
			var best := -1; var bd := 1e9
			for p: Dictionary in crowd.call(&"people_near", cam.position, 16.0):
				var d := Vector2(p.at.x - cam.position.x, p.at.z - cam.position.z).length()
				if float(p.speed) > 0.6 and d > 4.0 and absf(d - 9.0) < bd: bd = absf(d - 9.0); best = int(p.id)
			if best < 0: return false
			target = best; step = 2; t0 = t; di = 0
			print("SHOTS following walker %d" % target)
		2:
			var p := _target()
			if p.is_empty(): print("SHOTS lost the walker"); step = 4; return false
			var d: float = dists[di]
			var f := Vector3(sin(float(p.yaw)), 0, cos(float(p.yaw)))
			var side := Vector3(f.z, 0, -f.x)
			var at: Vector3 = p.at
			var eye := at + (side * 0.8 + f * 0.6).normalized() * d + Vector3(0, 1.6, 0)
			cam.position = eye
			cam.look_at(at + Vector3(0, 1.0, 0), Vector3.UP)
			var narrow := t - t0 > 1.6
			cam.fov = rad_to_deg(2.0 * atan(1.3 / d)) if narrow else 74.0
			if t - t0 > 1.5 and not has_meta("wide_%d" % di): set_meta("wide_%d" % di, true); _shot("%02dm_wide" % int(d))
			if t - t0 > 2.2: _shot("%02dm_narrow" % int(d)); di += 1; t0 = t
			if di >= dists.size(): step = 3; t0 = t
		3:
			cam.fov = 74.0
			# the street: from eye height, towards the most people within 80 m
			var sum := Vector3.ZERO; var nn := 0
			for p2: Dictionary in crowd.call(&"people_near", start, 80.0): sum += p2.at; nn += 1
			cam.position = start + Vector3(0, 1.65, 0)
			if nn > 0:
				var c := sum / nn; c.y = cam.position.y - 0.3
				if c.distance_to(cam.position) > 1.0: cam.look_at(c, Vector3.UP)
			if t - t0 > 1.5: _shot("street"); step = 4
		4:
			print("SHOTS %d pictures in %s: %s" % [shots.size(), opt.out, ", ".join(shots)])
			quit(0); return true
	return false

func _target() -> Dictionary:
	for p: Dictionary in crowd.call(&"people_near", cam.position, 60.0):
		if int(p.id) == target: return p
	return {}

func _shot(what: String) -> void:
	const TIER := ["none", "full", "mid", "card", "band", "handoff"]
	var tier := int(crowd.call(&"tier_of", target)) if target >= 0 else 0
	var img := root.get_viewport().get_texture().get_image()
	var dir := ProjectSettings.globalize_path("res://" + String(opt.out))
	DirAccess.make_dir_recursive_absolute(dir)
	var nm := "%s%s_%s.png" % [String(opt.tag) + ("_" if opt.tag != "" else ""), what, TIER[clampi(tier, 0, 5)]]
	img.save_png(dir + "/" + nm)
	if what == "street":
		var st: Dictionary = crowd.call(&"stats")
		print("SHOTS street: draw calls %d, triangles %d in the frame; full %d, middle %d, cards %d, old far figures within 24 m %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), int(st.get("full_drawn", 0)), int(st.get("mid_drawn", 0)), int(st.get("cards_drawn", 0)), int(st.get("far_within_24", 0))])
	shots.append(nm)
