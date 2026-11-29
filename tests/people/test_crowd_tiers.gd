extends SceneTree
## The crowd's three tiers (29 Nov, the middle tier: native/src/city_crowd_mid.cpp). Headless or windowed:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_crowd_tiers.gd [-- --at=x,z --near=8 --seconds=40 --people=300 --nomid]
## The crowd round the town centre with the new people on; a camera at eye height walks along the pavement at a walk.
## Every frame the crowd's counters: no far figure within 10 m, none inside the middle tier's band (mid_in, 22 m), the
## middle tier drawn, the full bodies at most near_max, hand-offs, bodies built and how long the slowest build took.
## The crowd's main-thread cost a frame (its own report) is printed.
var crowd: Node3D
var cam: Camera3D
var t := 0.0
var fails := 0
var step := 0
var opt := {"at": "0,-600", "near": "8", "seconds": "40", "people": "300"}
var nomid := false
var path_at := Vector3.ZERO
var path_yaw := 0.0
var walked := 0.0
var far10 := 0; var far_in := 0; var mid10 := 0; var mid_most := 0; var full_most := 0; var mid_sum := 0.0; var full_sum := 0.0; var frames := 0
var n50_most := 0
var main_ms: Array = []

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
	cam = Camera3D.new(); cam.fov = 74.0; cam.position = Vector3(xz[0], 40, xz[1]); root.add_child(cam); cam.current = true

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("TIERS  %s: %s" % ["ok" if ok else "FAIL", what])

func _process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	match step:
		0:
			if t < 1.0: return false
			var pv: Dictionary = crowd.call(&"pavement_near", cam.position, 60.0)
			_check(bool(pv.get("ok", false)), "a pavement near the start (%s)" % str(pv.get("at", "-")))
			if not bool(pv.get("ok", false)): step = 9; return false
			path_at = pv.at; path_yaw = float(pv.yaw)
			cam.position = path_at + Vector3(0, 1.65, 0)
			crowd.call(&"set_trav_people", true)
			var st: Dictionary = crowd.call(&"stats")
			_check(bool(st.get("mid_on", false)) != nomid, "the middle tier is %s" % ("on" if bool(st.get("mid_on", false)) else "off"))
			step = 1; t = 0.0
		1:
			# a walk along the street (east, then back west after 30 m), at the pavement's height
			var nxt := path_at + Vector3(1.4 * delta * (1.0 if fmod(t, 43.0) < 21.5 else -1.0), 0, 0)
			var pv: Dictionary = crowd.call(&"pavement_near", nxt, 6.0)
			if bool(pv.get("ok", false)): nxt.y = float(pv.at.y)
			walked += Vector2(nxt.x - path_at.x, nxt.z - path_at.z).length(); path_at = nxt
			cam.position = path_at + Vector3(0, 1.65, 0)
			cam.rotation = Vector3(-0.08, -PI * 0.5 if fmod(t, 43.0) < 21.5 else PI * 0.5, 0)
			if t < 3.0: return false      # (the hand-offs of the start settle)
			var st: Dictionary = crowd.call(&"stats")
			frames += 1
			far10 = maxi(far10, int(st.far_within_10)); far_in = maxi(far_in, int(st.get("far_inside_mid", 0)))
			mid10 = maxi(mid10, int(st.get("mid_within_10", 0))); mid_most = maxi(mid_most, int(st.get("mid_drawn", 0))); full_most = maxi(full_most, int(st.get("full_drawn", 0)))
			mid_sum += int(st.get("mid_drawn", 0)); full_sum += int(st.get("full_drawn", 0))
			n50_most = maxi(n50_most, int(st.within_50))
			if frames % 300 == 0:
				var rep := String(crowd.call(&"report"))
				var m := rep.find("main thread a frame: avg ")
				if m >= 0: main_ms.append(rep.substr(m + 25).get_slice(" ", 0))
				print("TIERS  t %.0f s: cards %d (%d within 24 m)" % [t, int(st.get("cards_drawn", 0)), int(st.get("cards_within_24", 0))])
				print("TIERS  t %.0f s: %d within 50 m, full %d, middle %d (%d within 10 m), far within 10 m %d, inside the band %d; hand-offs in %d back %d (cut %d); bodies built %d (slowest %.1f ms, avg %.1f), swapped %d, spare %d" % [t, int(st.within_50), int(st.get("full_drawn", 0)), int(st.get("mid_drawn", 0)), int(st.get("mid_within_10", 0)), int(st.far_within_10), int(st.get("far_inside_mid", 0)), int(st.get("hand_in", 0)), int(st.get("hand_out", 0)), int(st.get("hand_out_cut", 0)), int(st.get("bodies_built", 0)), float(st.get("body_build_ms_worst", 0)), float(st.get("body_build_ms_avg", 0)), int(st.get("bodies_swapped", 0)), int(st.get("bodies_spare", 0))])
			if t < float(opt.seconds): return false
			var st2: Dictionary = crowd.call(&"stats")
			print("TIERS  walked %.0f m; most within 50 m %d; full bodies most %d (avg %.1f); middle figures most %d (avg %.1f), most within 10 m %d; the crowd's main thread a frame (avg, per 5 s): %s ms" % [walked, n50_most, full_most, full_sum / maxf(frames, 1), mid_most, mid_sum / maxf(frames, 1), mid10, ", ".join(main_ms)])
			_check(far10 == 0, "no far figure within 10 m of the camera (most %d)" % far10)
			if not nomid:
				_check(far_in == 0, "no far figure inside the middle tier's band (most %d)" % far_in)
				_check(mid_most > 0, "the middle tier drawn (most %d)" % mid_most)
				_check(int(st2.get("far_within_10_most", -1)) == 0, "the crowd's own count: no far figure within 10 m (most %d)" % int(st2.get("far_within_10_most", -1)))
			_check(full_most <= int(opt.near), "full bodies at most near_max (%d of %s)" % [full_most, opt.near])
			step = 9
		9:
			print("RESULT %s (%d)" % ["PASS" if fails == 0 else "FAIL", fails]); quit(1 if fails else 0); return true
	return false
