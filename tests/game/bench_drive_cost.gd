extends SceneTree
## What the game costs a frame in the autoplay's phases, on a PC, headless (29 Nov 2026, reports/GAME COST.md):
##   godot --headless --fixed-fps 60 --path . -s res://tests/game/bench_drive_cost.gd -- [options]
## The scene: the real streets (city_kit/traffic/streets.bin) over a flat floor, the crowd at the rig's --olddefaults
## (200 people, density 1, near_max 8), the traffic (40 cars, no parked: they need the streamer's cells), the new
## character (CityPlayer with set_traversal), a CityCar (Stern G) beside him. Then the autoplay's phases:
##   settle 10 s | walk 15 s (W held) | to_car (CityCar.enter until seated) | drive 20 s (W held) | stop (S until it
##   stands, leave, until he is on foot again)
## Per phase: frames, wall ms a frame (all the work of a frame: no drawing headless), the engine's process and physics
## monitors, and every native timer (perf_marks.h) a frame. One BENCH line per number; nothing is judged here.
## Options:
##   --secs=N          drive seconds (20)        --walk=N   walk seconds (15)
##   --traffic=N       moving cars (40; 0 = no traffic)       --wheelmen   the traffic's drivers on (off in the game)
##   --nomid           the crowd's middle tier off (mid_tier false)    --nearmax=N   full bodies (8)
##   --people=N        (200)    --nopeople   no crowd at all
##   --sample          the autoplay's own sampling as in run I3 (its _people() every 0.5 s while walking and driving:
##                     crowd.stats twice, traffic cars_near twice, three find_children sweeps of the whole scene)
##   --sample-walk     that sampling only while walking (as at run E)
##   (--oldspawn is read by the C++ itself: the crowd's and the traffic's spawn as before 29 Nov)
var crowd: Node3D
var traffic: Node3D
var player: CharacterBody3D
var car: RigidBody3D
var stream: Object
var t := 0.0
var t0 := 0.0
var step := 0
var spot := Vector3.ZERO
var ph := ""
var ph_frames := 0
var ph_wall := 0.0
var ph_proc := 0.0
var ph_phys := 0.0
var ph_sys := {}
var ph_ft: PackedFloat32Array = []
var ph_sample_ms := 0.0
var ph_slow := 0          # frames over 3 x the phase's running median-ish mark (slow_ms): the spikes
var ph_slow_sys := {}     # the timers summed over those frames only
var ph_slow_wall := 0.0
var slow_ms := 8.0        # (--slow=N) a frame over N ms (wall) counts as a spike
var last_us := 0
var drive_secs := 20.0
var walk_secs := 15.0
var n_traffic := 40
var wheelmen := false
var nomid := false
var nearmax := 8
var people := 200
var sample := false
var sample_walk := false
var next_sample := 0.0
var start_pos := Vector3.ZERO
var keys := {}
var do_hash := false      # (--hash) every 30 ticks a hash of his body's place and every bone's finished pose, and the car's place
var pose_h := 0
var hooked := false
var hash_n := 0

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--secs="): drive_secs = float(a.substr(7))
		elif a.begins_with("--walk="): walk_secs = float(a.substr(7))
		elif a.begins_with("--traffic="): n_traffic = int(a.substr(10))
		elif a == "--wheelmen": wheelmen = true
		elif a == "--nomid": nomid = true
		elif a.begins_with("--nearmax="): nearmax = int(a.substr(10))
		elif a.begins_with("--people="): people = int(a.substr(9))
		elif a == "--nopeople": people = 0
		elif a == "--sample": sample = true
		elif a == "--sample-walk": sample_walk = true
		elif a.begins_with("--slow="): slow_ms = float(a.substr(7))
		elif a == "--hash": do_hash = true
	if not ClassDB.class_exists(&"TravBody"):
		print("BENCH ERROR the native module is not built with the traversal classes"); quit(1); return
	stream = ClassDB.instantiate(&"CityStream")      # (only for perf_take: never in the tree)
	if n_traffic > 0:
		traffic = ClassDB.instantiate(&"CityTraffic")
		traffic.set(&"max_cars", n_traffic); traffic.set(&"parked", false); traffic.set(&"density", 1.0)
		traffic.set(&"cyclists", 0)
		if traffic.has_method(&"set_wheel_men"): traffic.call(&"set_wheel_men", wheelmen)
		root.add_child(traffic)
	if people > 0 and ClassDB.class_exists(&"CityCrowd"):      # (2 Dec: no crowd since its cut: the bench runs without people)
		crowd = ClassDB.instantiate(&"CityCrowd")
		crowd.set(&"max_people", people); crowd.set(&"hour", 12.5); crowd.set(&"density", 1.0); crowd.set(&"near_max", nearmax)
		crowd.set_meta(&"trav_fixed_clock", true)
		if nomid: crowd.set(&"mid_tier", false)
		if traffic: crowd.call(&"set_traffic", traffic)
		root.add_child(crowd)
	var cam := Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	print("BENCH options: drive %.0f s, walk %.0f s, traffic %d (drivers %s), people %d, near_max %d, mid tier %s, sample %s, oldspawn %s" % [drive_secs, walk_secs, n_traffic, str(wheelmen), people, nearmax, str(not nomid), "drive+walk" if sample else ("walk" if sample_walk else "none"), str("--oldspawn" in OS.get_cmdline_user_args())])

func _key(k: Key, down: bool) -> void:
	if keys.get(k, false) == down: return
	keys[k] = down
	var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down
	Input.parse_input_event(e)

func _phase(name: String) -> void:
	if ph != "" and ph_frames > 0:
		var f := float(ph_frames)
		var s := ph_ft.duplicate(); s.sort()
		print("BENCH_PHASE %-7s frames %d | wall %.3f ms a frame (median %.3f, p95 %.3f, worst %.1f) | process %.3f | physics %.3f | autoplay sampling %.3f" % [ph, ph_frames, ph_wall / f, s[s.size() / 2], s[mini(s.size() - 1, int(s.size() * 0.95))], s[s.size() - 1], ph_proc / f, ph_phys / f, ph_sample_ms / f])
		var top: Array = ph_sys.keys(); top.sort_custom(func(a, b) -> bool: return float(ph_sys[a]) > float(ph_sys[b]))
		for k in top: print("BENCH_MARK %-7s %-14s %8.4f ms a frame" % [ph, k, float(ph_sys[k]) / f])
		if crowd:
			var cs: Dictionary = crowd.call(&"stats")
			var line := ""
			for k in ["bodies_built", "bodies_built_in_play", "body_build_ms_worst", "bodies_swapped", "bodies_spare", "hand_in", "hand_out", "full_most", "mid_most", "cards_most", "spawned", "left"]:
				line += "%s %s, " % [k, str(cs.get(k, "-"))]
			print("BENCH_CROWD %-7s %s" % [ph, line])
		if car:
			print("BENCH_CAR %-7s km/h now %.0f, metres %.0f" % [ph, float((car.call(&"get_state") as Dictionary).get("kmh", 0.0)), float((car.call(&"get_state") as Dictionary).get("metres", 0.0))])
		print("BENCH_SLOW %-7s %d frames over %.0f ms (%.1f ms each on average)" % [ph, ph_slow, slow_ms, ph_slow_wall / maxf(ph_slow, 1)])
		var st: Array = ph_slow_sys.keys(); st.sort_custom(func(a, b) -> bool: return float(ph_slow_sys[a]) > float(ph_slow_sys[b]))
		for k in st.slice(0, 12): print("BENCH_SLOWMARK %-7s %-14s %8.3f ms in a slow frame" % [ph, k, float(ph_slow_sys[k]) / maxf(ph_slow, 1)])
	ph = name; ph_frames = 0; ph_wall = 0.0; ph_proc = 0.0; ph_phys = 0.0; ph_sys = {}; ph_ft = []; ph_sample_ms = 0.0
	ph_slow = 0; ph_slow_sys = {}; ph_slow_wall = 0.0
	stream.call(&"perf_take")      # (what came before this phase)
	last_us = Time.get_ticks_usec()

# the autoplay's _people() of run I3 (tools/city/rig/autoplay.gd), as it is there
func _people() -> void:
	var u0 := Time.get_ticks_usec()
	if crowd and player:
		var cs: Dictionary = crowd.call(&"stats")
		var _a := float(cs.get("within_50", 0)) + float(cs.get("within_150", 0)) + float(cs.get("target", 0))
		if traffic:
			var _b := (traffic.call(&"cars_near", player.global_position, 50.0) as Array).size() + (traffic.call(&"cars_near", player.global_position, 150.0) as Array).size()
	var _far := int((crowd.call(&"stats") as Dictionary).get("drawn", 0)) if crowd else 0
	var old := 0
	var scene: Node = root
	for p in scene.find_children("*", "CityPed", true, false):
		var n := p as Node3D
		if not n.is_visible_in_tree(): continue
		for m in n.find_children("*", "MeshInstance3D", true, false):
			if (m as Node3D).is_visible_in_tree():
				old += 1
				break
	var nb := 0
	for b in scene.find_children("*", "TravBody", true, false):
		if (b as Node3D).is_visible_in_tree(): nb += 1
	ph_sample_ms += (Time.get_ticks_usec() - u0) / 1000.0

func _process(delta: float) -> bool:
	if ph != "":
		var now := Time.get_ticks_usec()
		var ms := (now - last_us) / 1000.0
		last_us = now
		ph_frames += 1; ph_wall += ms; ph_ft.append(ms)
		ph_proc += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		ph_phys += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		var d: Dictionary = stream.call(&"perf_take")
		for k in d: ph_sys[k] = float(ph_sys.get(k, 0.0)) + float(d[k])
		if ms > slow_ms:
			ph_slow += 1; ph_slow_wall += ms
			for k in d: ph_slow_sys[k] = float(ph_slow_sys.get(k, 0.0)) + float(d[k])
		if (ph == "walk" and (sample or sample_walk)) or (ph == "drive" and sample):
			if t >= next_sample: _people(); next_sample = t + 0.5
	return false

func _on_skel(sk: Skeleton3D) -> void:
	var buf := PackedFloat32Array()
	for i in sk.get_bone_count():
		var p := sk.get_bone_global_pose(i)
		for v in [p.origin, p.basis.x, p.basis.y, p.basis.z]: buf.append_array([v.x, v.y, v.z])
	pose_h = hash([pose_h, Engine.get_physics_frames(), buf.to_byte_array()])

func _hash_tick() -> void:
	if not do_hash or player == null or ph == "": return
	var b: Node3D = player.call(&"get_traversal_body")
	if b == null: return
	if not hooked:
		var sk: Skeleton3D = b.get_node("Character").get(&"skel")
		if sk: sk.skeleton_updated.connect(_on_skel.bind(sk)); hooked = true
	if Engine.get_physics_frames() % 30 == 0:
		hash_n += 1
		print("BENCH_HASH %s %d %d" % [ph, hash_n, hash([pose_h, b.global_transform, car.global_transform if car else Transform3D()])])

func _physics_process(delta: float) -> bool:
	t += delta
	_hash_tick()
	match step:
		0:
			if t < 6.0: return false
			if crowd:
				for p: Dictionary in crowd.call(&"people_near", Vector3(0, 0, -620), 200.0):
					if int(p.mode) == 0 and int(p.state) == 0 and float(p.speed) > 0.9:
						spot = p.at; break
			if spot == Vector3.ZERO: spot = Vector3(0, 0, -620)
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(3000, 2, 3000); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			car = ClassDB.instantiate(&"CityCar")
			root.add_child(car)
			car.call(&"become", 2, 0, Color(0.55, 0.12, 0.1))      # stern_g, as tests/game/test_car_life.gd
			car.global_position = spot + Vector3(0, 0.05, 0)
			player = ClassDB.instantiate(&"CityPlayer")
			player.position = spot + Vector3(2.4, 0.05, -1.0)
			root.add_child(player)
			step = 1; t0 = t
		1:
			if t - t0 < 0.4: return false
			player.call(&"set_traversal", true)
			player.set_meta(&"_car", car)
			if crowd: crowd.call(&"set_player", player); crowd.call(&"set_trav_people", true)
			if traffic and traffic.has_method(&"set_player"): traffic.call(&"set_player", player)
			if traffic and traffic.has_method(&"set_player_on_foot"): traffic.call(&"set_player_on_foot", player)      # (1 Dec: the drivers see him on foot, no longer through the crowd)
			_phase("settle"); step = 2; t0 = t
		2:
			if t - t0 < 10.0: return false
			_phase("walk"); _key(KEY_W, true); step = 3; t0 = t
		3:
			if t - t0 < walk_secs: return false
			_key(KEY_W, false)
			# put beside the car, as the autoplay does (I3)
			var hw := float((car.get_meta(&"car_marks") as Dictionary).get("half_w", 0.9)) if car.has_meta(&"car_marks") else 0.9
			var beside: Vector3 = car.global_transform * Vector3(hw + 0.6, 0.1, 0.0)
			var tb: Node3D = player.call(&"get_traversal_body")
			for n: Node3D in [tb, player]:
				if n == null: continue
				n.global_position = beside
				if n is CharacterBody3D: (n as CharacterBody3D).velocity = Vector3.ZERO
			_phase("to_car"); step = 4; t0 = t
		4:
			if t - t0 < 1.0: return false
			var ok := bool(car.call(&"enter", player))
			print("BENCH enter asked: %s" % str(ok))
			if traffic and traffic.has_method(&"set_player_car"):
				var mk: Dictionary = car.get_meta(&"car_marks") if car.has_meta(&"car_marks") else {}
				traffic.call(&"set_player_car", car, float(mk.get("half_len", 2.2)), float(mk.get("half_w", 0.9)))
			step = 5; t0 = t
		5:
			if not bool(car.call(&"is_seated")) and t - t0 < 40.0: return false
			print("BENCH seated: %s (%.1f s)" % [str(car.call(&"is_seated")), t - t0])
			start_pos = car.global_position
			_phase("drive"); _key(KEY_W, true); step = 6; t0 = t
		6:
			if t - t0 < drive_secs: return false
			_key(KEY_W, false); _key(KEY_S, true)
			print("BENCH drove %.0f m" % car.global_position.distance_to(start_pos))
			_phase("stop"); step = 7; t0 = t
		7:
			if absf(float((car.call(&"get_state") as Dictionary).get("kmh", 0.0))) > 2.0 and t - t0 < 10.0: return false
			_key(KEY_S, false); car.call(&"leave"); step = 8
		8:
			if bool(player.call(&"is_frozen")) and t - t0 < 30.0: return false
			print("BENCH on foot again: %s" % str(not bool(player.call(&"is_frozen"))))
			_phase(""); step = 99
			print("BENCH done")
			quit(0)
	return false
