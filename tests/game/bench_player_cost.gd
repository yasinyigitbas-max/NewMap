extends SceneTree
## What the player's movement costs, and how far a change moves him (2 Dec 2026, Yasin: "is there a way to make our
## traversal system MUCH MUCH CHEAPER? im talking about 10 times or more", then "present after all the savings are done
## and movement is as close to what it is as possible"). Headless, on a PC:
##   godot --headless --fixed-fps 60 --path . -s res://tests/game/bench_player_cost.gd -- --tag=NAME
## The scene: a floor and a short course in a row ahead of him (a raised pavement 0.15 m, six stairs up and six down at
## 0.18 m risers and 0.28 m treads, a 10 degree ramp up and down, a wall along his right side), the game's player on the
## new body (CityPlayer, set_traversal), nobody and nothing else. The phases, the same input every run:
##   empty 3 s (no player: what the engine costs alone) | settle 4 s | stand 8 s | walk 26 s (stick ahead, over the
##   course) | turn 3 s (stick to the side) | run 8 s (stick back, run held) | stop 6 s (stick let go)
## Per phase: wall ms a frame (all the work of a frame; nothing is drawn headless; one physics step a frame at
## --fixed-fps 60), and every native timer (perf_marks.h) a frame. BENCH lines; nothing is judged here.
## The tape: every physics step, his body's place and every bone's finished place in the world (after the skeleton's
## add-ons, read at skeleton_updated) -> OUT/bench/player_<tag>.tape.
##   -- --compare=A,B   reads two tapes and prints, per phase, how far apart the bones and the body are (cm): the largest,
##                      the 99th percentile, the average, and the bone and step of the largest.
##   -- --groundmap[=CELL]  (2 Dec, the ground map TRIAL, native/traversal/src/trav_ground_map.h) bakes the course's ground
##                      at the first step (CELL m, default 0.25, 4 samples a side) and turns the map on: his straight-down
##                      rays and his ground probe read it where it is one plane. Per phase: how many it answered.
const PHASES := ["settle", "stand", "walk", "turn", "run", "stop"]
const SECS := [4.0, 8.0, 26.0, 3.0, 8.0, 6.0]
var tag := "run"
var stream: Object
var player: CharacterBody3D
var skel: Skeleton3D
var body: Node3D
var t := 0.0
var ph := -2            # -2 not started, -1 empty, 0.. PHASES
var ph_t0 := 0.0
var frames := 0
var wall := 0.0
var ft: PackedFloat32Array = []
var sys := {}
var last_us := 0
var tape_pts := PackedVector3Array()   # per step: body, then every bone
var tape_ph := PackedInt32Array()
var bone_names := PackedStringArray()
var step_pose := PackedVector3Array()
var have_pose := false
var local_pose := PackedVector3Array()
var empty_wall := 0.0
var gm_cell := 0.0      # > 0: the ground map trial
var gm_check := false   # --gmcheck: the map's answers are checked against the engine's (the engine's are used)
var gm_landed := false  # --gmlanded: the map is turned on only when he has landed (at "stand"), not from his first step
var gm: Object
var cam: Camera3D

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tag="): tag = a.substr(6)
		if a == "--groundmap": gm_cell = 0.25
		if a.begins_with("--groundmap="): gm_cell = float(a.substr(12))
		if a == "--gmcheck": gm_check = true
		if a == "--gmlanded": gm_landed = true
		if a.begins_with("--compare="):
			_compare(a.substr(10).split(","))
			quit(0); return
	if not ClassDB.class_exists(&"TravBody"):
		print("BENCH ERROR the native module is not built with the movement classes"); quit(1); return
	stream = ClassDB.instantiate(&"CityStream")      # (only for perf_take: never in the tree)
	_box(Vector3(200, 1, 200), Vector3(0, -0.5, 20))
	# a raised pavement 0.15 m, 3 m deep
	_box(Vector3(6, 0.15, 3.0), Vector3(0, 0.075, 6.5))
	# six stairs up (0.18 / 0.28), a 2 m landing, six down
	for i in 6:
		_box(Vector3(6, 0.18 * (i + 1), 0.28), Vector3(0, 0.09 * (i + 1), 10.0 + 0.28 * i + 0.14))
	_box(Vector3(6, 1.08, 2.0), Vector3(0, 0.54, 10.0 + 0.28 * 6 + 1.0))
	for i in 6:
		_box(Vector3(6, 0.18 * (6 - i), 0.28), Vector3(0, 0.09 * (6 - i), 13.68 + 0.28 * i + 0.14))
	# a 10 degree ramp up 4 m, a 2 m top, down 4 m
	var a := deg_to_rad(10.0)
	var h := 4.0 * sin(a)
	_ramp(Vector3(0, h * 0.5, 19.5 + 2.0 * cos(a)), a)
	_box(Vector3(6, h, 2.0), Vector3(0, h * 0.5, 19.5 + 4.0 * cos(a) + 1.0))
	_ramp(Vector3(0, h * 0.5, 19.5 + 4.0 * cos(a) + 2.0 + 2.0 * cos(a)), -a)
	# a wall along his right, 0.9 m off his line, 2.5 m high, the whole course long
	_box(Vector3(0.2, 2.5, 34.0), Vector3(-1.0, 1.25, 17.0))
	cam = Camera3D.new(); cam.position = Vector3(0, 30, 10); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true

func _box(size: Vector3, at: Vector3) -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; c.shape = s
	b.add_child(c); b.position = at; root.add_child(b)

func _ramp(at: Vector3, ang: float) -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(6, 0.4, 4.0); c.shape = s
	b.add_child(c); b.position = at - Vector3(0, 0.2 * cos(ang), 0); b.rotation = Vector3(-ang, 0, 0); root.add_child(b)

func _begin(p: int) -> void:
	if ph >= -1 and frames > 0:
		var nm: String = "empty" if ph == -1 else PHASES[ph]
		var f := float(frames)
		var s := ft.duplicate(); s.sort()
		var timed := 0.0
		for k in sys: timed += float(sys[k])
		print("BENCH_PHASE %-6s frames %d | wall %.3f ms a frame (median %.3f, p95 %.3f) | timed %.3f | wall above the empty scene %.3f" % [nm, frames, wall / f, s[s.size() / 2], s[mini(s.size() - 1, int(s.size() * 0.95))], timed / f, wall / f - empty_wall])
		if ph == -1: empty_wall = wall / f
		var top: Array = sys.keys(); top.sort_custom(func(x, y) -> bool: return float(sys[x]) > float(sys[y]))
		for k in top:
			if float(sys[k]) / f >= 0.0005: print("BENCH_MARK %-6s %-14s %8.4f ms a frame" % [nm, k, float(sys[k]) / f])
		if gm:
			var g: Dictionary = gm.call(&"stats")
			var rm := int(g.get("ray_map", 0)); var re := int(g.get("ray_edge", 0)); var rs := int(g.get("ray_slant", 0))
			var pm := int(g.get("probe_map", 0)); var pe := int(g.get("probe_edge", 0))
			print("BENCH_GROUNDMAP %-6s straight-down rays: map %d, engine %d (%.0f %% map) | slanted rays (engine) %d | ground probes: map %d, engine %d (%.0f %% map)" % [
					nm, rm, re, 100.0 * rm / maxf(rm + re, 1), rs, pm, pe, 100.0 * pm / maxf(pm + pe, 1)])
			if gm_check:
				print("BENCH_GMCHECK %-6s %d answers checked | hit / no hit differs %d (last: kind %d at %s) | largest height apart %.4f mm (%s at %s) | largest normal apart %.6f" % [
						nm, int(g.get("check_answers", 0)), int(g.get("check_hit_differs", 0)), int(g.get("check_hit_differs_kind", 0)), g.get("check_hit_differs_where", Vector3()),
						float(g.get("check_height_mm", 0.0)), g.get("check_kind", ""), g.get("check_where", Vector3()), float(g.get("check_normal", 0.0))])
	if gm: gm.call(&"reset_stats")
	ph = p; ph_t0 = t; frames = 0; wall = 0.0; ft = []; sys = {}
	if gm and gm_landed and p == 1: gm.call(&"set_on", true)
	stream.call(&"perf_take")
	last_us = Time.get_ticks_usec()

func _process(_delta: float) -> bool:
	if ph >= -1:
		var now := Time.get_ticks_usec()
		var ms := (now - last_us) / 1000.0
		last_us = now
		frames += 1; wall += ms; ft.append(ms)
		var d: Dictionary = stream.call(&"perf_take")
		for k in d: sys[k] = float(sys.get(k, 0.0)) + float(d[k])
	return false

func _on_skel() -> void:
	# the finished pose (after the skeleton's add-ons), in the skeleton's own space: read only here (outside its update the
	# skeleton hands back the clips' pose without the add-ons)
	for i in skel.get_bone_count():
		local_pose[i] = skel.get_bone_global_pose(i).origin
	have_pose = true

func _physics_process(delta: float) -> bool:
	t += delta
	if ph == -2:
		if gm_cell > 0.0:
			gm = ClassDB.instantiate(&"TravGroundMap")
			# the course and round it: x -5 .. 5, z -15 .. 40; rays from 10 m down to -5 m on his probes' mask (city_player.cpp: 1 | 16)
			var r: Dictionary = gm.call(&"bake", cam, Vector2(-5, -15), Vector2(10, 55), gm_cell, 4, 10.0, -5.0, 1 | 16)
			print("BENCH_GROUNDMAP baked: %s" % r)
			gm.call(&"set_on", not gm_landed)
			gm.call(&"set_check", gm_check)
		print("BENCH physics engine: %s" % ProjectSettings.get_setting("physics/3d/physics_engine"))
		_begin(-1)
		return false
	if ph == -1:
		if t - ph_t0 < 3.0: return false
		player = ClassDB.instantiate(&"CityPlayer")
		player.position = Vector3(0, 0.05, 0)
		root.add_child(player)
		player.call(&"set_traversal", true)
		body = player.call(&"get_traversal_body")
		if body == null:
			print("BENCH ERROR no movement body under the player"); quit(1); return true
		_begin(0)
		return false
	if skel == null:
		var ch := body.get_node_or_null("Character")
		if ch: skel = ch.get(&"skel")
		if skel:
			skel.skeleton_updated.connect(_on_skel)
			for i in skel.get_bone_count(): bone_names.append(skel.get_bone_name(i))
			step_pose.resize(skel.get_bone_count() + 1)
			local_pose.resize(skel.get_bone_count())
	# the tape: what is shown at this tick, every tick: the last finished pose, where the skeleton is now. (This runs before
	# the nodes' step: for a skeleton finished every tick it is where skeleton_updated left it; one finished every 2nd tick
	# (TravBody pose_steps) is shown carried on with its body between.)
	if skel and have_pose:
		var xf := skel.global_transform
		for i in skel.get_bone_count():
			step_pose[i + 1] = xf * local_pose[i]
		step_pose[0] = body.global_position
		tape_pts.append_array(step_pose)
		tape_ph.append(ph)
	var pt := t - ph_t0
	if pt >= SECS[ph]:
		if ph + 1 >= PHASES.size():
			_begin(PHASES.size())
			_save()
			quit(0); return true
		_begin(ph + 1)
		pt = 0.0
	match PHASES[ph]:
		"settle", "stand": player.call(&"set_move", Vector2.ZERO, false)
		"walk": player.call(&"set_move", Vector2(0, 1), false)
		"turn": player.call(&"set_move", Vector2(1, 0), false)
		"run": player.call(&"set_move", Vector2(0, -1), true)
		"stop": player.call(&"set_move", Vector2.ZERO, false)
	return false

func _save() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://OUT/bench"))
	var path := ProjectSettings.globalize_path("res://OUT/bench/player_%s.tape" % tag)
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_var({"names": bone_names, "pts": tape_pts, "ph": tape_ph})
	f.close()
	var end: Vector3 = body.global_position
	print("BENCH_TAPE %s: %d steps, %d bones, he ended at %s -> %s" % [tag, tape_ph.size(), bone_names.size(), end, path])

func _compare(pair: PackedStringArray) -> void:
	var tapes := []
	for nm in pair:
		var f := FileAccess.open(ProjectSettings.globalize_path("res://OUT/bench/player_%s.tape" % nm), FileAccess.READ)
		if f == null:
			print("COMPARE ERROR no tape %s" % nm); return
		tapes.append(f.get_var()); f.close()
	var A: Dictionary = tapes[0]; var B: Dictionary = tapes[1]
	var names: PackedStringArray = A.names
	var nb := names.size() + 1
	var pa: PackedVector3Array = A.pts; var pb: PackedVector3Array = B.pts
	var pha: PackedInt32Array = A.ph; var phb: PackedInt32Array = B.ph
	var n := mini(pha.size(), phb.size())
	print("COMPARE %s (%d steps) against %s (%d steps), %d bones" % [pair[0], pha.size(), pair[1], phb.size(), names.size()])
	for p in PHASES.size():
		var ds := PackedFloat32Array()
		var body_most := 0.0
		var most := 0.0; var most_bone := ""; var most_step := -1
		var steps := 0
		for s in n:
			if pha[s] != p: continue
			steps += 1
			if phb[s] != p: continue
			body_most = maxf(body_most, pa[s * nb].distance_to(pb[s * nb]))
			for b in range(1, nb):
				var d := pa[s * nb + b].distance_to(pb[s * nb + b])
				ds.append(d)
				if d > most: most = d; most_bone = names[b - 1]; most_step = s
		if ds.is_empty(): continue
		var sum := 0.0
		for d in ds: sum += d
		ds.sort()
		print("COMPARE %-6s %4d steps | bones apart: largest %.2f cm (%s, step %d), 99th %.2f cm, average %.3f cm | body apart: largest %.2f cm" % [
				PHASES[p], steps, most * 100.0, most_bone.trim_prefix("mixamorig_"), most_step, ds[int(ds.size() * 0.99)] * 100.0, sum / ds.size() * 100.0, body_most * 100.0])
