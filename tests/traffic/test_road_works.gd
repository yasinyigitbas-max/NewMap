extends SceneTree
## Road works in a lane (PLAYTEST_R11 #11, Yasin 30 Nov: "cars just wait endlessly at the road work, they dont attempt
## steering to the other lane, after a long wait, the cars just vanish in front of the player, none of them honk too.")
##   godot --headless --path . -s res://tests/traffic/test_road_works.gd [-- --secs=180 --density=1 --spot=K --trace --shots=DIR]
## Real time (the traffic steps on its own thread by the clock). The real streets; a sewer crew's coned-off manhole is put
## in the middle of a lane of a two-way street with one lane each way, 45 m ahead of a car on it: the SAME box the crowd
## hands the drivers for it (city_crowd.cpp: DYN_OTHER, 3.5 x 3.5 m, standing, on the road). The camera stands on the
## pavement beside the works and looks down the lane at the queue, as Yasin did (shot_13).
## PASS needs:
##   - every car that comes up to the works in their lane goes round them through the other lane, standing first in
##     line (nothing between it and the works) PASS_S seconds at most (0 if it went round on its way up; a car still
##     there in the last PASS_S seconds of the run is not judged); the time from stopping at the back of a queue is
##     printed too;
##   - a horn sounds when a driver is held up longer than the most patient one's 8 s (the horn set played by CityTraffic
##     where the car stands, not only the core's count; every honk of the core within 120 m of the camera is heard);
##   - no car is taken away inside the camera's view (watched here from the outside: a car within 150 m in the frustum
##     that is gone from the list the next frame; and the core's own count).
const PASS_S := 30.0   # (a driver waits for a gap in the other lane: on a busy street 20-25 s)
var traffic: Node3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var secs := 180.0
var density := 1.0   # (the game's; --density=2 doubles the streets' own cars: a longer queue, a busy other lane)
var tracing := false   # --trace: the cars standing near the works, every 2 s
var spot := 0        # --spot=K: the K-th car that qualifies (another street)
var shots := ""
var works := Vector3.ZERO
var wdir := Vector3.FORWARD
var wleft := Vector3.LEFT
var queued := {}      # id -> time it first came within 30 m behind the works in its lane
var stopped := {}     # id -> time it first stood there
var passed := {}      # id -> time it was 4 m beyond the works (after being queued)
var first := {}       # id -> time it first STOOD first in line at the works (nothing between it and them)
var last := {}        # id -> [position, in view]
var vanished := 0
var gone_seen := {}   # id -> [where, when]: gone from the list while in view
var trace_n := 0
var parked_in := 0
var vanished_what := []
var horns0 := 0
var honks0 := 0
var gone0 := 0
var held_most := 0.0
var shot_n := 0
var skip := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("WORKS   %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--secs="): secs = float(a.trim_prefix("--secs="))
		if a.begins_with("--shots="): shots = a.trim_prefix("--shots=")
		if a.begins_with("--density="): density = float(a.trim_prefix("--density="))
		if a.begins_with("--spot="): spot = int(a.trim_prefix("--spot="))
		if a == "--trace": tracing = true
	if not ClassDB.class_exists(&"CityTraffic"):
		print("WORKS ERROR the native module is not built"); print("RESULT FAIL"); quit(1); return
	if shots != "": DirAccess.make_dir_recursive_absolute(shots)
	cam = Camera3D.new(); cam.position = Vector3(0, 30, -600); cam.fov = 70.0; root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic")
	traffic.set(&"max_cars", 40); traffic.set(&"density", density); traffic.set(&"cyclists", 0); traffic.set(&"buses", false)
	root.add_child(traffic)
	if shots != "":
		var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); root.add_child(sun)
		var we := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.6, 0.7, 0.82)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.75, 0.75, 0.78); we.environment = env; root.add_child(we)

func _works_rows() -> PackedFloat32Array:
	# x, y, z, yaw, half length, half width, vx, vz, kind (tc::DYN_OTHER = 3), id, flags (tc::DF_ON_ROAD = 1)
	return PackedFloat32Array([works.x, works.y, works.z, atan2(wdir.x, wdir.z), 1.75, 1.75, 0.0, 0.0, 3.0, 400001.0, 1.0])

func _place() -> bool:
	skip = 0
	for c: Dictionary in traffic.call(&"cars_near", cam.global_position, 600.0):
		if int(c.kind) != 0 or float(c.speed) < 6.0: continue
		var la: Dictionary = traffic.call(&"lane_ahead", int(c.id), 45.0)
		if not bool(la.ok) or int(la.opp) < 0 or int(la.left) >= 0 or float(la.half_w) < 1.4: continue
		if float(la.stop_s) - float(la.s) - 45.0 < 25.0: continue   # (not in front of a junction)
		if skip < spot: skip += 1; continue
		works = la.at; wdir = (la.dir as Vector3).normalized(); wleft = Vector3(wdir.z, 0, -wdir.x)
		print("WORKS put at %s on lane %d (half width %.2f, the other lane %.2f wide), car %d %.1f m/s coming" % [str(works), int(la.lane), float(la.half_w), 2.0 * float(la.opp_half_w), int(c.id), float(c.speed)])
		return true
	return false

func _in_view(p: Vector3) -> bool:
	return cam.is_position_in_frustum(p + Vector3(0, 0.8, 0)) and p.distance_to(cam.global_position) < 150.0

func _process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 3.0: return false
			if not _place():
				if t > 60.0: _check(false, "no car on a two-way street with one lane each way came"); step = 2
				return false
			# on the pavement beside the works (to its right), looking back down the lane at the cars coming
			var right := -wleft
			cam.look_at_from_position(works + right * 7.5 + wdir * 6.0 + Vector3(0, 1.7, 0), works - wdir * 22.0 + Vector3(0, 0.5, 0), Vector3.UP)
			traffic.call(&"set_walkers_array", _works_rows())
			var rs: Dictionary = traffic.call(&"road_stats")
			horns0 = int(rs.get("horns_played", 0)); honks0 = int(rs.get("honks", 0)); gone0 = int(rs.get("taken_away_in_view", 0))
			t0 = t; step = 1
		1:
			traffic.call(&"set_walkers_array", _works_rows())
			var now := {}
			var head_along := -1.0e9; var head_id := -1; var head_v := 0.0   # the car first in line behind the works (nothing between it and them)
			for c: Dictionary in traffic.call(&"cars_near", cam.global_position, 400.0):
				var id := int(c.id); var p: Vector3 = c.at
				now[id] = true
				var d := p - works
				var along := d.dot(wdir); var across := d.dot(wleft)
				var heading := Vector3(sin(float(c.yaw)), 0, cos(float(c.yaw))).dot(wdir)
				if heading > 0.5 and along > -30.0 and along < -1.5 and absf(across) < 1.8 and float(c.speed) < 0.5 and not stopped.has(id):
					stopped[id] = t - t0
				if heading > 0.5 and along > -30.0 and along < -1.5 and absf(across) < 1.8 and not queued.has(id):
					queued[id] = t - t0   # (came up to the works in their lane: within 30 m behind them)
				if queued.has(id) and not passed.has(id) and along > 4.0: passed[id] = t - t0
				if heading > 0.5 and along > -40.0 and along < -1.5 and absf(across) < 1.8 and along > head_along: head_along = along; head_id = id; head_v = float(c.speed)
				last[id] = [p, _in_view(p)]
			if head_id >= 0 and queued.has(head_id) and not first.has(head_id) and head_v < 0.5: first[head_id] = t - t0
			for id in last.keys():
				if now.has(id): continue
				if bool(last[id][1]): gone_seen[id] = [last[id][0], t]
				last.erase(id)
			for id in gone_seen.keys():   # (a car that parked in a kerb stall is drawn there: not a car vanishing)
				var gp: Vector3 = gone_seen[id][0]
				if (traffic.call(&"stalls_near", gp, 2.5) as Array).size() > 0: gone_seen.erase(id); continue
				if t - float(gone_seen[id][1]) < 1.0: continue
				var why := -1
				var gl: Dictionary = (traffic.call(&"road_stats") as Dictionary).get("gone", {})
				if gl.has(id): why = int((gl[id] as Vector3).y)
				# (7: it parked in its kerb stall and is drawn there by the stalls; this test has no streamer, so the stall list
				# stalls_near reads is empty: the core's own reason says it)
				if why == 7: parked_in += 1; gone_seen.erase(id); continue
				vanished += 1; vanished_what.append("car %d at %s, %.0f m from the camera, at %.1f s, taken away by the core for reason %d" % [id, str(gp), gp.distance_to(cam.global_position), float(gone_seen[id][1]) - t0, why])
				gone_seen.erase(id)
			if tracing and trace_n < 400 and fmod(t - t0, 2.0) < delta:
				var near_ids := []
				for c: Dictionary in traffic.call(&"cars_near", works, 30.0):
					if float(c.speed) < 0.5: near_ids.append(int(c.id))
				for id in near_ids:
					var la: Dictionary = traffic.call(&"lane_ahead", int(id), 0.0)
					if la.has("man"): print("WORKS trace %.0f s car %d man %d why %d v %.1f lat %.2f wait %.0f stopped_by %d lead %d pass_lat %.2f blocked %.1f rem %.1f pass %s lead %s" % [t - t0, id, int(la.man), int(la.why), float(la.v), float(la.lat), float(la.wait), int(la.stopped_by), int(la.lead), float(la.pass_lat), float(la.blocked_s), float(la.pass_rem), str(la.pass_dbg), str(la.lead_dbg)]); trace_n += 1
			for id in queued.keys():
				if not passed.has(id): held_most = maxf(held_most, (t - t0) - float(queued[id]))
			if shots != "" and fmod(t - t0, 5.0) < delta and shot_n < 40:
				root.get_texture().get_image().save_png("%s/w_%03d.png" % [shots, shot_n]); shot_n += 1
			if t - t0 >= secs: step = 2
		2:
			_finish(); return true
	return false

func _finish() -> void:
	var rs: Dictionary = traffic.call(&"road_stats") if traffic != null else {}
	var judged := 0; var ok_n := 0; var waits := []
	var waited_most := 0.0
	for id in queued.keys():
		var q := float(queued[id])
		var f := float(first.get(id, -1.0))   # (never stood first in line: it went round on its way up)
		if passed.has(id):
			var w := float(passed[id]) - f if f >= 0.0 else 0.0
			waits.append("%d: %.0f s%s" % [id, w, "" if not stopped.has(id) else " (%.0f s from stopping in the queue)" % (float(passed[id]) - float(stopped[id]))])
			judged += 1; waited_most = maxf(waited_most, w)
			if w <= PASS_S: ok_n += 1
		elif f >= 0.0 and secs - f > PASS_S:
			judged += 1; waited_most = maxf(waited_most, secs - f); waits.append("%d: never (first in line at %.0f s)" % [id, f])
		elif f < 0.0 and secs - q > PASS_S:
			judged += 1; waits.append("%d: never (came up at %.0f s)" % [id, q])
	print("WORKS %d cars came up to the works (%d of them stopped), %d judged; standing first in line before going round: %s" % [queued.size(), stopped.size(), judged, ", ".join(waits)])
	print("WORKS taken away in view by reason (0 far, 1 dead end, 2 stuck, 4 bus, 5 left the map, 6 cell gone): %s, the nearest %.0f m" % [str(rs.get("taken_away_in_view_why", [])), float(rs.get("taken_away_in_view_nearest", 0.0))])
	print("WORKS core: drivers who stopped to let one round %d" % int(rs.get("let_round", 0)))
	print("WORKS core: honks %d, passes %d, horns played %d, taken away in view %d, taken away as stuck %d" % [int(rs.get("honks", 0)) - honks0, int(rs.get("passes", 0)), int(rs.get("horns_played", 0)) - horns0, int(rs.get("taken_away_in_view", 0)) - gone0, int(rs.get("taken_away_stuck", 0))])
	_check(judged >= 3, "cars came up to the works in their lane (%d judged, 3 at least; %d had to stop)" % [judged, stopped.size()])
	_check(judged > 0 and ok_n == judged, "every one of them went round through the other lane within %.0f s of standing first in line at the works (%d of %d)" % [PASS_S, ok_n, judged])
	var horns := int(rs.get("horns_played", 0)) - horns0; var honks := int(rs.get("honks", 0)) - honks0
	# (the most patient driver honks after 8 s held up: a horn is due when somebody first in line waited longer)
	_check(waited_most <= 8.0 or horns > 0, "a horn sounded when a driver was held up (the longest wait first in line %.0f s; %d horns, the core's honks %d)" % [waited_most, horns, honks])
	_check(horns == honks, "every honk of the drivers was heard: the horn set played where the car stands (%d of %d)" % [horns, honks])
	_check(vanished == 0, "no car vanished inside the camera's view (%d; %d parked in a kerb stall in view%s)" % [vanished, parked_in, (": " + "; ".join(vanished_what.slice(0, 4))) if vanished > 0 else ""])
	_check(int(rs.get("taken_away_in_view", 0)) - gone0 == 0, "the core took no car away inside the view cone (%d)" % (int(rs.get("taken_away_in_view", 0)) - gone0))
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
