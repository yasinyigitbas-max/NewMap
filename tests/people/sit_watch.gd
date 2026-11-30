extends SceneTree
## PLAYTEST_R11 #3 (Yasin, 30 Nov: "woman sunk in the bench, kept sinking further into the furniture because it was
## looping between sitting on the ground and sitting on furniture animations, but even sitting on furniture animation
## plays sunk in the bench"). Watches ONE person of the crowd sit on ONE street bench of the baked city, windowed:
##   godot --path . --rendering-method mobile --resolution 1280x720 -s res://tests/people/sit_watch.gd -- [--out=OUT/sit_watch] [--secs=40] [--bench=N] [--pick=K] [--view=side|front]
## --pick=K: the K-th nearest walker (another person, so another body of the cast). --view=front: from the front, three quarters.
## Each line also gives each wrist's distance from its thigh (the line hip joint to knee): a hand resting on the
## thigh is about the thigh's own thickness from it; a hand in the air, more.
## The city's own cells (CityStream, runtime/), the crowd with its new bodies (set_trav_people). The nearest walker is
## sent to the bench (set_goal); every 0.25 s one line: his act, whether his body is seated / in a move, the clip, and
## his hips' height over the bench's seat top (the seat top: a ray straight down at the bench's sitting point).
## Pictures every 2 s from 3 m in front of the bench, at eye height.
var st: Node
var crowd: Node3D
var cam: Camera3D
var t := 0.0
var step := 0
var t0 := 0.0
var place := -1
var bench := Vector3.ZERO
var bench_f := Vector3.ZERO
var seat_top := 0.0
var walker := -1
var next_log := 0.0
var next_pic := 0.0
var opt := {"out": "OUT/sit_watch", "secs": "40", "bench": "-1", "pick": "0", "view": "side"}
var lines := PackedStringArray()

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and "=" in a: opt[a.substr(2).get_slice("=", 0)] = a.get_slice("=", 1)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.light_energy = 1.1; sun.shadow_enabled = true; root.add_child(sun)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.72, 0.85)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.75, 0.78, 0.85); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	st = ClassDB.instantiate(&"CityStream"); st.name = "City"; root.add_child(st)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 160); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 8)
	crowd.call(&"attach", st)
	root.add_child(crowd)
	cam = Camera3D.new(); cam.fov = 60.0; cam.near = 0.05; cam.far = 600.0; cam.position = Vector3(0, 30, 0); root.add_child(cam); cam.current = true

func _say(s: String) -> void:
	print("SIT ", s); lines.append(s)

func _hips(body: Node) -> float:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		for nm in ["Hips", "mixamorig:Hips", "mixamorig_Hips", "hips", "pelvis", "Pelvis"]:
			var b := sk.find_bone(nm)
			if b >= 0: return (sk.global_transform * sk.get_bone_global_pose(b)).origin.y
	return NAN

# (the study: "Code that reads a bone in `_process` or `_physics_process` sees the pose before IK; the final pose is
# available only when the `skeleton_updated` or `modification_processed` signals fire") the bones read from the
# finished pose: each body's skeleton hands its last finished pose to `final` when it is updated
var final := {}
func _bone(body: Node, nm: String) -> Vector3:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		var b := sk.find_bone(nm)
		if b < 0: continue
		if not sk.has_meta(&"watched"):
			sk.set_meta(&"watched", true)
			sk.skeleton_updated.connect(func() -> void:
				var d := {}
				for k in sk.get_bone_count(): d[sk.get_bone_name(k)] = (sk.global_transform * sk.get_bone_global_pose(k)).origin
				final[sk.get_instance_id()] = d)
		var fd: Dictionary = final.get(sk.get_instance_id(), {})
		if fd.has(nm): return fd[nm]
		return (sk.global_transform * sk.get_bone_global_pose(b)).origin
	return Vector3(NAN, NAN, NAN)

func _wrist_gap(body: Node, side: String) -> float:
	var h := _bone(body, "mixamorig_%sUpLeg" % side); var k := _bone(body, "mixamorig_%sLeg" % side); var w := _bone(body, "mixamorig_%sHand" % side)
	var d := k - h; var t := clampf((w - h).dot(d) / d.length_squared(), 0.0, 1.0)
	return w.distance_to(h + d * t)

func _who(body: Node) -> String:
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		if mi.skin != null: return mi.mesh.resource_path.get_file() if mi.mesh.resource_path != "" else String(mi.get_parent().get_parent().name)
	return "?"

func _shot(what: String) -> void:
	var dir := ProjectSettings.globalize_path("res://" + String(opt.out))
	DirAccess.make_dir_recursive_absolute(dir)
	root.get_viewport().get_texture().get_image().save_png(dir + "/" + what + ".png")

func _process(delta: float) -> bool:
	t += delta
	if cam: st.call(&"update_focus", cam.global_position, false, Vector3.ZERO)
	match step:
		0:
			if t < 2.0: return false
			var want := int(opt.bench)
			var k := 0
			while true:
				var d: Dictionary = crowd.call(&"place_info", k)
				if d.is_empty(): break
				if int(d.kind) == 6 and int(d.sub) != 2 and int(d.taken_by) < 0 and (want < 0 or k == want): place = k; bench = d.at; bench_f = Vector3(sin(float(d.yaw)), 0, cos(float(d.yaw))); break
				k += 1
			if place < 0: _say("no free street bench"); quit(1); return true
			# (Yasin: "that angle doesnt show it clearly, show it from side") from the bench's end, at seat height
			var side := Vector3(bench_f.z, 0, -bench_f.x)
			if String(opt.view) == "front":
				cam.position = bench + bench_f * 1.9 + side * 0.9 + Vector3(0, 1.1, 0)
				cam.look_at(bench + bench_f * 0.25 + Vector3(0, 0.6, 0), Vector3.UP)
			else:
				cam.position = bench + side * 2.4 + bench_f * 0.3 + Vector3(0, 0.75, 0)
				cam.look_at(bench + bench_f * 0.3 + Vector3(0, 0.55, 0), Vector3.UP)
			crowd.call(&"set_trav_people", true)
			_say("bench place %d at %s, facing %s" % [place, str(bench), str(bench_f)])
			step = 1; t0 = t
		1:
			# the city's collision under the bench: a ray straight down at its sitting point
			var q := PhysicsRayQueryParameters3D.create(bench + Vector3(0, 1.5, 0), bench - Vector3(0, 1.0, 0))
			var h := cam.get_world_3d().direct_space_state.intersect_ray(q)
			if h.is_empty():
				if t - t0 > 40.0: _say("no collision at the bench after 40 s"); quit(1); return true
				return false
			seat_top = (h.position as Vector3).y
			var g := PhysicsRayQueryParameters3D.create(bench + bench_f * 0.8 + Vector3(0, 1.5, 0), bench + bench_f * 0.8 - Vector3(0, 2.0, 0))
			var gh := cam.get_world_3d().direct_space_state.intersect_ray(g)
			_say("seat top (ray at the place) %.3f m, ground in front %.3f m, the place's own y %.3f" % [seat_top, (gh.position as Vector3).y if not gh.is_empty() else NAN, bench.y])
			# the walker: the nearest one walking
			var cands := []
			for p: Dictionary in crowd.call(&"people_near", bench, 60.0):
				var dd := (p.at as Vector3).distance_to(bench)
				if int(p.act) == 0 and int(p.mode) == 0 and int(p.party) == 0 and dd > 6.0 and dd < 24.0: cands.append([dd, int(p.id)])
			cands.sort_custom(func(x, y): return x[0] < y[0])
			if cands.size() <= int(opt.pick): return false
			var best: int = cands[int(opt.pick)][1]; var bd: float = cands[int(opt.pick)][0]
			var ok: bool = crowd.call(&"set_goal", best, place, 600.0, false)
			if not ok: return false
			walker = best
			_say("walker %d, %.1f m away, sent to the bench: %s" % [walker, bd, str(ok)])
			step = 2; t0 = t
		2:
			if t >= next_log:
				next_log = t + 0.25
				var me: Dictionary = {}
				for p: Dictionary in crowd.call(&"people_near", bench, 80.0):
					if int(p.id) == walker: me = p
				var body: Node3D = crowd.call(&"trav_body_of", walker)
				var s := "t %5.2f" % (t - t0)
				if not me.is_empty(): s += "  act %d mode %d  walker %.2f m from the place, y %.3f" % [int(me.act), int(me.mode), Vector2((me.at as Vector3).x - bench.x, (me.at as Vector3).z - bench.z).length(), (me.at as Vector3).y]
				if body:
					var it: Node = body.get_node_or_null("Interact")
					var off := body.global_position - bench
					s += "  | body %s  y %.3f  hips over ground %.3f  ahead of the place %+.2f m, along %+.2f m  seated %s in_move %s  last '%s' plays %s auto %s" % ["shown" if body.visible else "hidden", body.global_position.y, _hips(body) - bench.y, off.dot(bench_f), off.dot(Vector3(bench_f.z, 0, -bench_f.x)), str(it.get(&"seated")) if it else "?", str(body.call(&"in_move")), str(it.get(&"last")) if it else "?", str(it.get(&"plays")) if it else "?", str(body.get(&"auto_on"))]
					s += "  wrist-thigh L %.3f R %.3f  body %s" % [_wrist_gap(body, "Left"), _wrist_gap(body, "Right"), _who(body)]
					var ro: Dictionary = body.call(&"get_readout")
					s += "  state %s speed %.2f wish %s squeeze %s spot %s" % [str(ro.get("state")), float(ro.get("speed", 0.0)), str(body.get(&"stick_wish")), str(body.get(&"squeeze")), str(body.get(&"spot_total"))]
				else: s += "  | no full body"
				_say(s)
			if t >= next_pic:
				next_pic = t + 2.0
				_shot("t%03d" % int((t - t0) * 10))
			if t - t0 > float(opt.secs):
				var f := FileAccess.open("res://" + String(opt.out) + "/log.txt", FileAccess.WRITE); f.store_string("\n".join(lines) + "\n"); f.close()
				quit(0); return true
	return false
