extends Node
## AUTOPLAY (28 Nov night): the GAME played by itself on the phone, for a test with no hands on it (the Redmi refuses
## adb taps). Started by the rig app with `--autoplay` (rig.gd; phone_rig.sh run NAME --autoplay): it goes to the game's
## menu (game/boot.tscn), presses New game, and then, printing RIG lines the phone run collects:
##   1. walks ahead 25 s (the W key, as a PC player walks): frame times; people seen as new bodies; old figures seen
##      (a CityPed whose mesh is drawn: must be 0); the far crowd's drawn count (must be 0)
##   2. gets into the start car, drives ahead 20 s: his body's distance from the car as drawn (must stay under 2 m);
##      the streamer's focus distance from the car (must stay near it); frame times while driving
##   3. out again; a traffic car near him taken twice in a row (the second must give nothing: one car per hijack)
## then "RIG plan_done" and the app quits. Every check prints AUTO ok / AUTO FAIL.
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var game: Node
var pl: Node3D
var car: Node3D
var body: Node3D
var st: Node
var crowd: Node
var trf: Node
# frame times per phase
var ph := ""
var ph_frames := 0
var ph_over33 := 0
var ph_over40 := 0
var ph_over50 := 0
var ph_worst := 0.0
var ph_sum := 0.0
var ph_sys := {}          # per system (the streamer's perf_take marks): ms summed over the phase
var ph_proc := 0.0        # the engine's own: process, physics (ms), the GPU (ms), draw calls, summed over the phase
var ph_phys := 0.0
var ph_gpu := 0.0
var ph_draws := 0.0
var ph_tris := 0.0         # (28 Nov) triangles drawn, summed over the phase
var ph_ft: PackedFloat32Array = []   # every frame time of the phase (ms): its median and 95th percentile
# people
var old_most := 0
var old_where := ""
var new_most := 0
var far_most := 0
var ph_near := [0.0, 0.0, 0.0, 0.0, 0.0, 0]   # (29 Nov) summed over the phase's samples: people within 50 m, 150 m, the crowd's target, cars within 50 m, 150 m; samples
var next_sample := 0.0
# driving
var drive_worst := 0.0
var drive_out := 0
var drive_frames := 0
var focus_worst := 0.0
var start_pos := Vector3()
var t_press := 0.0
var dbg_t := 0.0
var walk_check := Vector3()
var turns := 0
var walk_from := Vector3()
var steps_from := -1      # (1 Dec) his footsteps counted when the walk starts (FootSteps.get_steps), -1: no FootSteps node
var hit_ok := false; var hit_down := false      # (1 Dec) the forced car hit after the walk: taken over, seen down
var shot_done := {}

func _shot(tag: String) -> void:      # one picture a phase, in its middle: user://autoplay/<tag>.jpg (phone: run-as ... files/autoplay)
	if shot_done.has(tag): return      # (once each: a readback stalls the frame)
	shot_done[tag] = true
	DirAccess.make_dir_recursive_absolute("user://autoplay")
	get_viewport().get_texture().get_image().save_jpg("user://autoplay/%s.jpg" % tag, 0.8)

func _say(s: String) -> void:
	print("RIG auto " + s)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	_say("%s: %s" % ["ok" if ok else "FAIL", what])

func _key(k: Key, down: bool) -> void:
	var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down
	Input.parse_input_event(e)

func _phase(name: String) -> void:
	if ph != "" and ph_frames > 0:
		var sft := ph_ft.duplicate(); sft.sort()
		var med := sft[sft.size() / 2] if not sft.is_empty() else 0.0
		var p95 := sft[mini(sft.size() - 1, int(sft.size() * 0.95))] if not sft.is_empty() else 0.0
		_say("frames %s: %d frames, mean %.1f ms, median %.1f ms, p95 %.1f ms, worst %.0f ms, over 33 ms %d, over 40 ms %d, over 50 ms %d" % [ph, ph_frames, ph_sum / ph_frames, med, p95, ph_worst, ph_over33, ph_over40, ph_over50])
		var f := float(ph_frames)
		var top: Array = ph_sys.keys(); top.sort_custom(func(a, b) -> bool: return float(ph_sys[a]) > float(ph_sys[b]))
		var parts: PackedStringArray = []
		for k in top.slice(0, 14): parts.append("%s %.2f" % [k, float(ph_sys[k]) / f])
		_say("cost %s (ms a frame): process %.1f, physics %.1f, gpu %.1f, draw calls %.0f, triangles %.0fk | systems: %s" % [ph, ph_proc / f, ph_phys / f, ph_gpu / f, ph_draws / f, ph_tris / f / 1000.0, ", ".join(parts)])
		# (30 Nov, memory) where the memory stands at the end of each phase (rig.gd mem_line)
		var rg: Node = null
		for c in get_tree().root.get_children(): if c.has_method(&"mem_line"): rg = c
		if not rg:
			for c2 in get_tree().root.find_children("*", "Node3D", true, false): if c2.has_method(&"mem_line"): rg = c2; break
		if rg: _say(String(rg.call(&"mem_line", ph)))
		if rg and ph == "walk": rg.call(&"tex_list", ph)
	if ph != "" and int(ph_near[5]) > 0:
		var ns := float(ph_near[5])
		_say("round him %s: people within 50 m %.1f, within 150 m %.1f (the crowd wants %.0f) | cars within 50 m %.1f, within 150 m %.1f" % [ph, ph_near[0] / ns, ph_near[1] / ns, ph_near[2] / ns, ph_near[3] / ns, ph_near[4] / ns])
	ph_near = [0.0, 0.0, 0.0, 0.0, 0.0, 0]
	ph = name; ph_frames = 0; ph_over33 = 0; ph_over40 = 0; ph_over50 = 0; ph_worst = 0.0; ph_sum = 0.0
	ph_sys = {}; ph_proc = 0.0; ph_phys = 0.0; ph_gpu = 0.0; ph_draws = 0.0; ph_tris = 0.0; ph_ft = []

func _people(sweep := true) -> void:
	if crowd and pl:
		var cs: Dictionary = crowd.call(&"stats")
		ph_near[0] += float(cs.get("within_50", 0)); ph_near[1] += float(cs.get("within_150", 0)); ph_near[2] += float(cs.get("target", 0))
		if trf:
			ph_near[3] += float((trf.call(&"cars_near", pl.global_position, 50.0) as Array).size()); ph_near[4] += float((trf.call(&"cars_near", pl.global_position, 150.0) as Array).size())
		ph_near[5] = int(ph_near[5]) + 1
	# (29 Nov, reports/GAME COST.md) while driving only the counts above: the sweeps below (old figures, far figures, new
	# bodies: every node of the scene, in script) feed checks judged after the walk, and at run E (the drive's yardstick)
	# the drive had no sampling at all; in I3 they ran twice a second in the measured drive
	if not sweep: return
	far_most = maxi(far_most, int((crowd.call(&"stats") as Dictionary).get("drawn", 0))) if crowd else far_most
	var old := 0
	var scene := get_tree().current_scene
	for p in scene.find_children("*", "CityPed", true, false):
		var n := p as Node3D
		if not n.is_visible_in_tree(): continue
		for m in n.find_children("*", "MeshInstance3D", true, false):
			if (m as Node3D).is_visible_in_tree():
				old += 1
				if old_where == "": old_where = "%s %.0f m from him" % [str(n.name), n.global_position.distance_to(pl.global_position)]
				break
	old_most = maxi(old_most, old)
	var nb := 0
	for b in scene.find_children("*", "TravBody", true, false):
		if (b as Node3D).is_visible_in_tree() and b != body: nb += 1
	new_most = maxi(new_most, nb)

func _drawn() -> void:      # just before the frame is drawn: his body against the car, as seen
	if car == null or body == null or not body.visible: return
	drive_frames += 1
	var d := body.global_position.distance_to(car.global_position)
	drive_worst = maxf(drive_worst, d)
	if d > 2.0: drive_out += 1

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_say("start: to the game's menu, New game")

func _process(delta: float) -> void:
	t += delta
	if ph != "":
		var ms := delta * 1000.0
		ph_frames += 1; ph_sum += ms; ph_worst = maxf(ph_worst, ms); ph_ft.append(ms)
		if ms > 33.4: ph_over33 += 1
		if ms > 40.0: ph_over40 += 1      # (perf-2x: at 30 fps every frame is ~33.3 ms; over 40 is a missed slot)
		if ms > 50.0: ph_over50 += 1
		ph_proc += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		ph_phys += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		# (the GPU time is read on one frame in 30: each read makes the render thread catch up, which costs a frame itself)
		if ph_frames % 30 == 1:
			ph_gpu += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()) * 30.0
		ph_draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		ph_tris += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		if st and st.has_method(&"perf_take"):
			var d: Dictionary = st.call(&"perf_take")
			for k in d: ph_sys[k] = float(ph_sys.get(k, 0.0)) + float(d[k])
	match step:
		0:
			game = get_tree().root.find_child("Game", true, false)
			if game == null or t < 3.0: return
			_shot("menu")      # (the menu as the player sees it first: its text size on this screen)
			# its own empty saves (with saves, New game opens the slot picker first; and the player's own saves stay untouched)
			game.set(&"saves_dir", "user://autoplay_saves/")
			DirAccess.make_dir_recursive_absolute("user://autoplay_saves")
			for f in DirAccess.get_files_at("user://autoplay_saves/"): DirAccess.remove_absolute("user://autoplay_saves/" + f)
			game.call(&"press", "menu.new_game"); step = 1; t0 = t; t_press = t
		1:
			# (the menu may not take a press yet: pressed again every 4 s until the city starts to come, seen as the rig's world)
			if get_tree().root.find_child("Rig", true, false) == null and t - t_press > 4.0 and t - t0 < 60.0:
				var ok = game.call(&"press", "menu.new_game"); t_press = t
				_say("New game pressed again: %s; screen %s; scene %s" % [str(ok), str(game.call(&"current_screen")), str(get_tree().current_scene.name if get_tree().current_scene else "none")])
			if (game.call(&"get_start_info") as Dictionary).is_empty() and t - t0 < 240.0: return
			var scene := get_tree().current_scene
			for c in scene.get_children():
				if c.get_class() == "CityPlayer": pl = c
			for n in scene.find_children("*", "CityStream", true, false): st = n
			for n in scene.find_children("*", "CityCrowd", true, false): crowd = n
			for n in scene.find_children("*", "CityTraffic", true, false): trf = n
			car = scene.get_node_or_null(^"StartCar")
			_check(pl != null and car != null and st != null, "the new game: player, start car, streamer (%.0f s from New game)" % (t - t0))
			if pl == null or car == null or st == null: _end(); return
			body = pl.call(&"get_traversal_body") if pl.has_method(&"get_traversal_body") else null
			_check(body != null, "he is the new character (traversal body)")
			_phase("settle"); step = 2; t0 = t
		2:
			if t - t0 < 8.0: return
			# (1 Dec) the game's one clock (native/src/city_clock.h): a new game is 09:00 on day 1, a Saturday (weekday 5,
			# 0 = Monday); the crowd and the traffic read the same hour (before, the crowd kept its own and the rig copied it)
			if ClassDB.class_exists(&"CityClock"):
				var gh := float(game.call(&"get_hour")); var ch := float(ClassDB.class_call_static(&"CityClock", &"get_hour"))
				var crh := float((crowd.call(&"stats") as Dictionary).get("hour", -1.0)) if crowd else -1.0
				var cwd := int((crowd.call(&"stats") as Dictionary).get("weekday", -1)) if crowd else -1
				var th := float(trf.get(&"hour")) if trf else -1.0
				# (2 Dec, the crowd's cut: with no crowd its hour and weekday are not asked; the clock's own weekday is)
				if crowd == null: crh = ch; cwd = int(ClassDB.class_call_static(&"CityClock", &"get_weekday"))
				var same := absf(gh - ch) < 0.001 and absf(crh - ch) < 0.02 and absf(th - ch) < 0.02
				_check(same and int(game.call(&"get_day")) == 1 and cwd == 5, "one clock: the game %.3f, the clock %.3f, the crowd %.3f (weekday %d), the traffic %.3f, day %d" % [gh, ch, crh, cwd, th, int(game.call(&"get_day"))])
			# (1 Dec) the city's sound is the world's, not the crowd's (before, the crowd made it), and it plays the place
			var amb_n := get_tree().current_scene.get_node_or_null(^"Ambience")
			var amb_in_crowd := crowd != null and crowd.get_node_or_null(^"Ambience") != null
			var sa: Dictionary = amb_n.call(&"get_state") if amb_n and amb_n.has_method(&"get_state") else {}
			_check(amb_n != null and not amb_in_crowd and float(sa.get("traffic", 0.0)) > 0.0, "the city's sound is the world's, not the crowd's: zone %d, traffic hum %.2f, birds %.2f, surf %.2f, bay %.2f" % [int(amb_n.call(&"get_zone")) if amb_n else -9, float(sa.get("traffic", 0.0)), float(sa.get("birds", 0.0)), float(sa.get("surf", 0.0)), float(sa.get("bay", 0.0))])
			# (the start puts his bicycle just ahead of him: turned away from it, he walks on the pavement, not into it)
			var bike: Node3D = get_tree().current_scene.get_node_or_null(^"StartBike")
			if bike and pl.has_method(&"set_view"):
				var away := pl.global_position - bike.global_position; away.y = 0.0
				if away.length() > 0.1:
					var yaw := atan2(away.x, away.z)
					pl.call(&"set_view", yaw, yaw, 0.0)
			walk_from = pl.global_position
			var fs0: Node = pl.get_node_or_null(^"FootSteps"); steps_from = int(fs0.call(&"get_steps")) if fs0 else -1
			_phase("walk"); _key(KEY_W, true); step = 3; t0 = t
		3:
			if t >= next_sample: _people(); next_sample = t + 0.5
			if t - t0 > 12.0: _shot("walk")
			if t >= dbg_t:      # stuck against something (a post, a wall): turned a quarter to the right, as a player steers round
				dbg_t = t + 3.0
				if pl.global_position.distance_to(walk_check) < 1.0 and pl.has_method(&"set_view"):
					var v: Array = pl.call(&"get_view")
					pl.call(&"set_view", float(v[0]) - PI * 0.5, float(v[1]) - PI * 0.5, 0.0); turns += 1
				walk_check = pl.global_position
			if t - t0 < 25.0: return
			_key(KEY_W, false)
			_check(old_most == 0, "no old figure seen while walking (most %d at once%s)" % [old_most, (", first: " + old_where) if old_where != "" else ""])
			if crowd:
				var cs3: Dictionary = crowd.call(&"stats")
				_say("the new tiers while walking: cards most %d, middle figures most %d, full bodies most %d (cards on %s, middle on %s)" % [int(cs3.get("cards_most", -1)), int(cs3.get("mid_most", -1)), int(cs3.get("full_most", -1)), str(cs3.get("cards_on", "?")), str(cs3.get("mid_on", "?"))])
			# (30 Nov, the gate on package G: the far crowd is the far CARDS since 29 Nov - "drawn" counts the old far figures,
			# 0 whenever the cards are on, so this check failed on every build with the cards and passed only on R11, the
			# build whose cards were off. Either way of drawing the far crowd counts)
			var cards_most := int((crowd.call(&"stats") as Dictionary).get("cards_most", 0)) if crowd else 0
			if crowd == null: _say("no people until the new crowd (phase 1): the far crowd and the people near him are not checked")      # (2 Dec, the crowd's cut)
			if crowd: _check(far_most > 0 or cards_most > 0, "the far crowd is drawn, from the new bodies (most %d far figures, %d cards)" % [far_most, cards_most])      # (29 Nov, Yasin: "far people are supposed to be drawn.. just with the new npc bodies")
			if crowd: _check(new_most > 0, "new people seen near him (most %d at once)" % new_most)
			if crowd:      # (29 Nov, Yasin: "triangle people are still there ... i just saw them snap into near people") a far figure
				# drawn close to the camera is a triangle person: within 10 m there must be none
				var cs2: Dictionary = crowd.call(&"stats")
				_say("far figures near the camera while walking: most %d within 10 m, most %d within 24 m" % [int(cs2.get("far_within_10_most", -1)), int(cs2.get("far_within_24_most", -1))])
				_check(int(cs2.get("far_within_10_most", -1)) == 0, "no far figure within 10 m of the camera (most %d)" % int(cs2.get("far_within_10_most", -1)))
			_check(pl.global_position.distance_to(walk_from) > 10.0, "he walked (%.0f m in 25 s, %d turns where he was stuck)" % [pl.global_position.distance_to(walk_from), turns])
			# (1 Dec) his footsteps while he walked: FootSteps follows his old figure's feet (CityCrowd::set_player made it), and with
			# the new body that figure is never moved (CityPlayer::_physics_process returns before it): about 1.8 steps a second expected
			var fs1: Node = pl.get_node_or_null(^"FootSteps")
			var walked_steps := (int(fs1.call(&"get_steps")) - steps_from) if fs1 and steps_from >= 0 else -1
			_check(walked_steps >= 20, "his footsteps while he walked: %d steps in 25 s (about 45 expected; -1: no FootSteps node)" % walked_steps)
			# (1 Dec) a car's hit on his new body, given through the traffic's own door (CityPlayer.car_hit, 10 m/s along his
			# view): it must take him down and give him back, up again, within 12 s (body_fall.h; before, the crowd knocked down
			# his hidden old figure and the body you see was pushed along upright)
			if pl.has_method(&"car_hit"):
				var vw: Array = pl.call(&"get_view") if pl.has_method(&"get_view") else [0.0]
				hit_ok = bool(pl.call(&"car_hit", Vector3(-sin(float(vw[0])), 0, -cos(float(vw[0]))) * 10.0))
				hit_down = false
				_phase("car_hit"); step = 31; t0 = t
			else:
				_phase("to_car"); step = 4; t0 = t
		31:
			if bool((pl.call(&"fall_state") as Dictionary).get("down_now", false)): hit_down = true
			if bool(pl.call(&"is_falling")) and t - t0 < 20.0: return
			_check(hit_ok and hit_down and t - t0 <= 12.0, "a car's hit takes his new body down and gives it back: taken %s, down %s, up again after %.1f s" % [str(hit_ok), str(hit_down), t - t0])
			_phase("to_car"); step = 4; t0 = t
		4:
			if t - t0 < 2.0: return
			# (29 Nov, Yasin: "he should only be able to use get in animation when very near": GET IN is refused from afar, so he is
			# put beside the start car first (TravCar takes the nearer front door), as a player walks back to it; the walk itself is measured above)
			var far_d := car.global_position.distance_to(pl.global_position)
			var hw := float((car.get_meta(&"car_marks") as Dictionary).get("half_w", 0.9)) if car.has_meta(&"car_marks") else 0.9
			# (1 Dec) on the car's pavement side (the side nearer where the walk began, on the pavement): on its road side passing
			# traffic boxed him in at the door (Yasin watched it, 1 Dec), and since cars truly knock his new body down there it
			# would fail the car's entry for the traffic, not for the entry
			var side_a: Vector3 = car.global_transform * Vector3(hw + 0.6, 0.1, 0.0)
			var side_b: Vector3 = car.global_transform * Vector3(-(hw + 0.6), 0.1, 0.0)
			var beside: Vector3 = side_a if side_a.distance_to(walk_from) <= side_b.distance_to(walk_from) else side_b
			var tb: Node3D = pl.call(&"get_traversal_body") if pl.has_method(&"get_traversal_body") else null
			for n: Node3D in [tb, pl]:      # (the traversal body is the one that walks; the player follows it)
				if n == null: continue
				n.global_position = beside
				if n is CharacterBody3D: (n as CharacterBody3D).velocity = Vector3.ZERO
			_say("put beside the start car (it was %.0f m away)" % far_d)
			step = 41; t0 = t
		41:
			if t - t0 < 1.0: return
			_check(bool(car.call(&"enter", pl)), "he goes to get into the start car (%.1f m away)" % car.global_position.distance_to(pl.global_position)); step = 5; t0 = t
		5:
			if t - t0 > 2.0: _shot("to_car_a")
			if t - t0 > 6.0: _shot("to_car_b")
			if not bool(car.call(&"is_seated")) and t - t0 < 40.0: return
			_check(bool(car.call(&"is_seated")), "seated in the car (%.0f s)" % (t - t0))
			start_pos = car.global_position
			RenderingServer.frame_pre_draw.connect(_drawn)
			_phase("drive"); _key(KEY_W, true); step = 6; t0 = t
		6:
			if st: focus_worst = maxf(focus_worst, (st.call(&"get_focus") as Vector3).distance_to(car.global_position))
			if t >= next_sample: _people(false); next_sample = t + 0.5
			if t - t0 > 10.0: _shot("drive")
			if t - t0 < 20.0: return
			_key(KEY_W, false); _key(KEY_S, true)
			RenderingServer.frame_pre_draw.disconnect(_drawn)
			_check(car.global_position.distance_to(start_pos) > 30.0, "the car drove (%.0f m)" % car.global_position.distance_to(start_pos))
			_check(drive_frames > 0 and drive_out == 0, "his body stayed in the car as drawn: %d of %d frames over 2 m, worst %.1f m" % [drive_out, drive_frames, drive_worst])
			_check(focus_worst < 80.0, "the city streams round the car (focus at most %.0f m from it)" % focus_worst)
			_phase("stop"); step = 7; t0 = t
		7:
			if absf(float((car.call(&"get_state") as Dictionary).get("kmh", 0.0))) > 2.0 and t - t0 < 10.0: return
			_key(KEY_S, false); car.call(&"leave"); step = 8; t0 = t
		8:
			if bool(pl.call(&"is_frozen")) and t - t0 < 20.0: return
			_check(not bool(pl.call(&"is_frozen")), "out of the car, on foot")
			_phase("hijack"); step = 9; t0 = t
		9:      # a traffic car near him, taken twice in a row: the second take must give nothing
			if trf == null: _say("no traffic: hijack not tried"); _end(); return
			var id := int(trf.call(&"car_to_take", pl.global_position, 60.0, 40.0))
			if id == -1:      # (-2 - stall: a parked car, 28 Nov: parked cars can be taken too)
				if t - t0 < 30.0: return
				_say("no traffic car within 60 m in 30 s: hijack not tried"); _end(); return
			var a: Object = trf.call(&"take_car", id, false)
			var b: Object = trf.call(&"take_car", id, false)
			_check(a != null, ("a parked car is taken (stall %d)" % (-2 - id)) if id <= -2 else ("a traffic car is taken (row %d)" % id))
			_check(b == null, "taking the same car again gives nothing (one car per hijack)")
			_end(); return

func _end() -> void:
	_phase("")
	_say("RESULT %s (%d failed)" % ["PASS" if fails == 0 else "FAIL", fails])
	print("RIG plan_done")
	step = 99
	get_tree().quit()
