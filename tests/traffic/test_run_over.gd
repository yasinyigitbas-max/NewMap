extends SceneTree
## Getting run over (PLAYTEST_R11 #31, Yasin 30 Nov: "its impossible to get ran over even when i try to do so. traffic is
## hyper aware of the user, getting ran over is impossible even if i jump right in front of them at the last moment.")
##   godot --headless --path . -s res://tests/traffic/test_run_over.gd [-- --dists=4,8,11,14,17,20,24,30,40 --oldplayer --trace --shots=DIR]
## Real time (the traffic steps on its own thread by the clock); the real streets over a flat floor at the road's height;
## the crowd with its active ragdolls on (meta active_rag, as in the game) and the player (CityPlayer) known to it.
## Each trial: a car of the traffic on a straight stretch, not slowing for a junction; the player stands at the kerb
## beside its lane; when the car's nose is D metres from him he jumps into the middle of its lane (stand_at), facing
## across. Then: did the car hit him (his own count, CityPlayer.fall_state: car_hits, and whether his new body went down:
## the ragdoll took it off its feet, body_fall.h; 1 Dec, before: the crowd's count of his hidden old figure), how fast was it
## going when it did, or how far short of him did it stop.
## A driver who reacts like a person needs his reaction time and then his brakes: the stopping distance is
##   v x t_react + v^2 / (2 x 9 m/s^2)   (t_react of that car's driver: 0.9, 1.1 or 1.3 s; the core's hardest braking)
## PASS needs the outcome to follow it: every trial with D shorter than the stopping distance less 3 m is a hit; every
## trial with D longer than it plus 3 m is not; at least two hits and two clean stops among the trials; and when he was
## hit he went down (his body thrown) and was up again within 12 s. (Before 30 Nov no car ever hit him: the drivers saw
## him the moment he moved, braked for where he would be, and a car's move into him was refused outright.)
var traffic: Node3D
var crowd: Node3D
var player: CharacterBody3D
var cam: Camera3D
var floor_body: StaticBody3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var dists: Array = [4.0, 8.0, 11.0, 14.0, 17.0, 20.0, 24.0, 30.0, 40.0]
var trial := 0
var car_id := -1
var spot := Vector3.ZERO     # where he jumps to (the lane's middle)
var kerb := Vector3.ZERO     # where he stands before
var ldir := Vector3.FORWARD
var hits0 := 0
var was_down := false
var down_t := -1.0
var up_t := -1.0
var hit_v := -1.0
var used := {}
var other_hits := 0   # (hits by another car than the one he jumped in front of: none expected)
var min_gap := 1.0e9
var stood_off := 0.0   # (how far from the lane's middle he stood just after the jump)
var closest := 1.0e9   # (the car's middle to his, nearest before any hit)
var box_wait := 0.0
var car_stood := false
var old_player := false
var throw_d := 0.0   # (how far from where he stood he went, the most: his body thrown)
var v_jump := 0.0
var results := []
var shots := ""
var shot_secs := 4.0      # (1 Dec) --shotsecs=S: pictures for S s of each trial (one every S / 20 s); 4 s as before
var shot_n := 0
var tracing := false   # --trace: what the car sees, every quarter second after he jumps
var react := { 0: 0.9, 1: 1.1, 2: 1.3 }   # (the core's t_react by temperament; the test does not know which one a car has: it takes the longest and the shortest)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("RUNOVER   %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--dists="):
			dists = []
			for x in a.trim_prefix("--dists=").split(","): dists.append(float(x))
		if a.begins_with("--shots="): shots = a.trim_prefix("--shots=")
		if a.begins_with("--shotsecs="): shot_secs = float(a.trim_prefix("--shotsecs="))
		if a == "--trace": tracing = true
		if a == "--oldplayer": old_player = true
	if not ClassDB.class_exists(&"CityTraffic"):
		print("RUNOVER ERROR the native module is not built"); print("RESULT FAIL"); quit(1); return
	if shots != "": DirAccess.make_dir_recursive_absolute(shots)
	cam = Camera3D.new(); cam.position = Vector3(0, 30, -600); cam.fov = 70.0; root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic")
	traffic.set(&"max_cars", 24); traffic.set(&"parked", false); traffic.set(&"cyclists", 0); traffic.set(&"buses", false)
	root.add_child(traffic)
	# (2 Dec, the crowd's cut: no crowd; the traffic sees him and his own new body falls, CityPlayer.fall_state)
	if shots != "":
		var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); root.add_child(sun)
		var we := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.6, 0.7, 0.82)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.75, 0.75, 0.78); we.environment = env; root.add_child(we)

func _car() -> Dictionary:
	for c: Dictionary in traffic.call(&"cars_near", cam.global_position, 500.0):
		if int(c.id) == car_id: return c
	return {}

func _pick() -> bool:
	for c: Dictionary in traffic.call(&"cars_near", cam.global_position, 600.0):
		if int(c.kind) != 0 or float(c.speed) < 8.0 or used.has(int(c.id)): continue   # (a fresh driver each time: one who has seen him before keeps him in mind)
		var d: float = dists[trial]
		var la: Dictionary = traffic.call(&"lane_ahead", int(c.id), d + 2.4)
		if not bool(la.ok) or int(la.right) >= 0: continue   # (the kerb lane: to its right is the pavement, where he waits)
		# a straight stretch with room to stop past him and no junction to slow for
		if float(la.stop_s) - float(la.s) - d < 45.0: continue
		var la2: Dictionary = traffic.call(&"lane_ahead", int(c.id), 0.0)
		var cdir := Vector3(sin(float(c.yaw)), 0, cos(float(c.yaw)))
		if (la.dir as Vector3).dot(cdir) < 0.995: continue
		# (and the first car in its lane up to 15 m past him: no other car ahead of it to hit him first)
		var spot_ := la.at as Vector3; var dir_ := (la.dir as Vector3).normalized(); var clear := true
		for o: Dictionary in traffic.call(&"cars_near", spot_, 80.0):
			if int(o.id) == int(c.id): continue
			var rel := (o.at as Vector3) - (c.at as Vector3)
			var along := rel.dot(dir_); var across := absf(rel.dot(Vector3(dir_.z, 0, -dir_.x)))
			if along > 0.0 and along < d + 2.3 + 15.0 and across < 2.0: clear = false
		if not clear: continue
		car_id = int(c.id); used[car_id] = true; spot = la.at; ldir = (la.dir as Vector3).normalized()
		var right := Vector3(-ldir.z, 0, ldir.x)
		kerb = spot + right * (float(la.half_w) + 1.6)   # (beside its lane, on the kerb side: out of its way)
		return true
	return false

func _process(delta: float) -> bool:
	t += delta
	cam.current = true   # (the player's own camera makes itself current: keep ours)
	match step:
		0:      # traffic about; a floor and the player
			if t < 3.0: return false
			if player == null:
				player = ClassDB.instantiate(&"CityPlayer"); player.position = Vector3(0, -200, -600); root.add_child(player)
				# (as the game sets him up, rig.gd: the traversal body when its files are there (tools/traversal/sync_to_game.sh),
				# and the crowd's near people drawn as the new bodies; --oldplayer: the old figure)
				if not old_player and ResourceLoader.exists("res://traversal/character/library.res"):
					player.call(&"set_traversal", true)
					pass
					print("RUNOVER the player is on the traversal body")
				pass
				if traffic and traffic.has_method(&"set_player_on_foot"): traffic.call(&"set_player_on_foot", player)      # (1 Dec: the drivers see him on foot, no longer through the crowd)
			if not _pick():
				if t > 90.0: _check(false, "no car on a straight stretch came (trial %d)" % trial); _finish(); return true
				return false
			if floor_body == null:
				floor_body = StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
				sh.size = Vector3(3000, 2, 3000); cs.shape = sh; floor_body.add_child(cs); root.add_child(floor_body)
				if shots != "":   # (a road to see: the floor drawn, grey, with a lane line every 3 m)
					var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); mi.mesh = pm; mi.position = Vector3(0, 1.0, 0)
					var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.22, 0.22, 0.24); mi.material_override = fm; floor_body.add_child(mi)
			floor_body.global_position = Vector3(spot.x, spot.y - 1.0, spot.z)
			player.call(&"stand_at", kerb + Vector3(0, 0.05, 0), atan2(-ldir.z, ldir.x))
			hits0 = int(player.call(&"fall_state").get("car_hits", 0))
			was_down = false; down_t = -1.0; up_t = -1.0; hit_v = -1.0; min_gap = 1.0e9; throw_d = 0.0; stood_off = 0.0; closest = 1.0e9; box_wait = 0.0; car_stood = false
			step = 1; t0 = t
		1:      # the car comes: at D metres from him (its nose to his middle) he jumps into its lane
			var c := _car()
			if c.is_empty() or t - t0 > 30.0: car_id = -1; step = 0; return false
			# (the drivers must see him where he stands: the crowd's row for him follows his body while it is down or
			# getting up; moved on before that, the box stayed behind and the next car never saw him)
			var pb = (traffic.call(&"road_stats") as Dictionary).get("player_box", null)
			if pb == null or Vector2((pb as Vector3).x - kerb.x, (pb as Vector3).z - kerb.z).length() > 0.6:
				box_wait += delta
				if box_wait > 20.0: _check(false, "the drivers never saw him at the kerb (box at %s)" % str(pb)); _finish(); return true
				return false
			var at: Vector3 = c.at
			var nose := (spot - at).dot(ldir) - 2.3   # (its nose: its middle + about half a car)
			cam.look_at_from_position(spot + ldir * 1.0 + Vector3(-ldir.z, 0, ldir.x) * 13.0 + Vector3(0, 4.0, 0), spot + ldir * 1.0, Vector3.UP)
			if nose <= float(dists[trial]):
				player.call(&"stand_at", spot + Vector3(0, 0.05, 0), atan2(-ldir.z, ldir.x))
				v_jump = float(c.speed)
				hits0 = int(player.call(&"fall_state").get("car_hits", 0))
				step = 2; t0 = t
		2:      # what happens
			var st: Dictionary = player.call(&"fall_state")      # (1 Dec: his new body's own fall, body_fall.h; before, the crowd's counts of his hidden old figure)
			var c := _car()
			throw_d = maxf(throw_d, Vector2(player.global_position.x - spot.x, player.global_position.z - spot.z).length())
			if t - t0 < 0.35: stood_off = Vector2(player.global_position.x - spot.x, player.global_position.z - spot.z).length()
			if not c.is_empty() and hit_v < 0.0: closest = minf(closest, Vector2((c.at as Vector3).x - player.global_position.x, (c.at as Vector3).z - player.global_position.z).length())
			if not c.is_empty() and not car_stood:   # (until it first stands: after its wait it drives on past)
				var gap := (spot - (c.at as Vector3)).dot(ldir) - 2.3
				min_gap = minf(min_gap, gap)
				if float(c.speed) < 0.2 and t - t0 > 0.3: car_stood = true
			# (a hit of THIS car: the crowd's count went up while this car was within 5 m of him)
			if int(st.get("car_hits", 0)) > hits0 and hit_v < 0.0:
				if not c.is_empty() and (c.at as Vector3).distance_to(player.global_position) < 5.0: hit_v = float(st.get("car_hit_v", 0.0))
				else: other_hits += 1; hits0 = int(st.get("car_hits", 0))
			if tracing and fmod(t - t0, 0.1) < delta and t - t0 < 2.5:
				var la: Dictionary = traffic.call(&"lane_ahead", car_id, 0.0)
				var pb = (traffic.call(&"road_stats") as Dictionary).get("player_box", Vector3())
				var rel := ((pb as Vector3) - ((c.at as Vector3) if not c.is_empty() else Vector3())) if pb != null else Vector3()
				var tb = player.call(&"get_traversal_body") if player.has_method(&"get_traversal_body") else null
				var tbp: Vector3 = (tb as Node3D).global_position if tb != null else Vector3()
				print("RUNOVER trace %.2f s car %d v %.1f why %d hit_t %.1f | his box from the car: %.1f ahead %.1f aside | he (node) is %.1f from his spot, his traversal body %.1f | visible %s | crowd hits %d down %s" % [t - t0, car_id, float(la.get("v", -1)), int(la.get("why", -1)), float(la.get("hit_t", -1)),
					rel.dot(ldir), rel.dot(Vector3(ldir.z, 0, -ldir.x)), Vector2(player.global_position.x - spot.x, player.global_position.z - spot.z).length(), Vector2(tbp.x - spot.x, tbp.z - spot.z).length() if tb != null else -1.0,
					str(player.is_visible_in_tree()), int(st.get("car_hits", 0)) - hits0, str(st.get("down_now", false))])
			if bool(st.get("down_now", false)):
				if not was_down: down_t = t - t0
				was_down = true
			elif was_down and up_t < 0.0: up_t = t - t0
			if shots != "" and fmod(t - t0, shot_secs / 20.0) < delta and t - t0 < shot_secs and shot_n < 200:
				root.get_texture().get_image().save_png("%s/r%d_%03d.png" % [shots, trial, shot_n]); shot_n += 1
			# (after a hit: 5 s more once he is up, so his body has finished getting up where it lay before he is moved on;
			# moved sooner, the box the drivers see for him stayed where his body lay and the next car never saw him)
			if t - t0 > (20.0 if was_down else 5.0) or (was_down and up_t > 0.0 and t - t0 > up_t + 5.0):
				var hit := hit_v >= 0.0
				var v := v_jump
				var stop_short := v * 0.9 + v * v / 18.0
				var stop_long := v * 1.3 + v * v / 18.0
				results.append({ "d": dists[trial], "v": v, "hit": hit, "hit_v": hit_v, "down": was_down, "up": up_t, "gap": min_gap, "lo": stop_short, "hi": stop_long })
				print("RUNOVER trial %d: jumped in %.0f m in front of car %d at %.1f m/s (%.0f km/h; he stood %.1f m off the lane's middle, the car's middle came to %.1f m of his): %s; its stopping distance %.0f-%.0f m" % [trial, dists[trial], car_id, v, v * 3.6, stood_off, closest,
					("HIT at %.1f m/s, he went down %s, carried %.1f m, up again after %.1f s; its nose stopped %.1f m past his spot" % [hit_v, "yes" if was_down else "NO", throw_d, up_t, -min_gap]) if hit else ("stopped %.1f m short of him" % min_gap), stop_short, stop_long])
				player.call(&"stand_at", kerb + Vector3(0, 0.05, 0), atan2(-ldir.z, ldir.x))   # (back on the pavement)
				trial += 1; car_id = -1
				if trial >= dists.size(): _finish(); return true
				step = 0
	return false

func _finish() -> void:
	var hits := 0; var clean := 0; var wrong := []
	for r: Dictionary in results:
		if bool(r.hit): hits += 1
		else: clean += 1
		if float(r.d) < float(r.lo) - 3.0 and not bool(r.hit): wrong.append("%.0f m at %.0f km/h: not hit (it should be: it needs %.0f m)" % [r.d, float(r.v) * 3.6, r.lo])
		if float(r.d) > float(r.hi) + 3.0 and bool(r.hit): wrong.append("%.0f m at %.0f km/h: hit (it had %.0f m to stop)" % [r.d, float(r.v) * 3.6, r.hi])
		# (2 Dec) a hit faster than 2.5 m/s knocks him down (the rule, CityPlayer::car_hit: the old crowd's own); a slower touch
		# (a car that nearly stopped) is a bump: he may stay on his feet
		if bool(r.hit) and float(r.hit_v) > 2.5 and (not bool(r.down) or float(r.up) < 0.0 or float(r.up) > 12.0): wrong.append("%.0f m: hit but %s" % [r.d, "he never went down" if not bool(r.down) else "he was not up again within 12 s"])
	print("RUNOVER %d trials: %d hits, %d stops (hits by other cars than the one he jumped at: %d)" % [results.size(), hits, clean, other_hits])
	_check(results.size() >= 5, "enough trials (%d)" % results.size())
	_check(hits >= 2, "a car hits him when he jumps in too late for it to stop (%d hits)" % hits)
	_check(clean >= 2, "a car stops for him when he jumps in far enough ahead (%d stops)" % clean)
	_check(wrong.is_empty(), "the outcome follows the stopping distance (reaction + braking)%s" % ("" if wrong.is_empty() else ": " + "; ".join(wrong)))
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
