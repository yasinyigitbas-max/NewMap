extends SceneTree
## The sky (30 Nov; C++ CitySky, native/src/city_sky.h), headless:
##   godot --headless --fixed-fps 60 --path . -s res://tests/game/test_sky.gd
## Yasin, 30 Nov: zeppelins with the shops' ads loop round the island without a sound; the Navy jet passes low or high,
## loud. The real streets' crowd round the centre; the sky with it. Checks: four zeppelins (one each side) are made with
## their three levels and move along their loops at about 10 m/s, 170-230 m up; a LOW pass (forced) crosses near the camera, is
## drawn only while it passes, plays its roar near its nearest point, pulls up afterwards, and people in the street
## stop to look up; a HIGH pass plays its roar quieter. Pictures are not taken (headless): how it LOOKS is not checked.
## (1 Dec, the crowd's rebuild, phase 0) `-- --nocrowd`: the sky alone, as in a world with no people: every check the
## same but the people looking up (nobody to look); the sky must not need the crowd.

var crowd: Node
var no_crowd := false
var sky: Node
var t := 0.0
var step := 0
var t0 := 0.0
var fails := 0
var z_at: Array = []
var stared0 := 0
var roar_seen := false
var vis_seen := false
var nearest := 1.0e9
var climb := false
var y_near := 0.0
var cam: Camera3D

func _initialize() -> void:
	if not ClassDB.class_exists(&"CitySky"):
		print("SKY ERROR the native module is not built: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	no_crowd = "--nocrowd" in OS.get_cmdline_user_args() or not ClassDB.class_exists(&"CityCrowd")      # (2 Dec: no crowd since its cut)
	if not no_crowd:
		crowd = ClassDB.instantiate(&"CityCrowd")
		crowd.set(&"max_people", 150); crowd.set(&"density", 3.0)
		root.add_child(crowd)
	CityClock.set_hour(12.5)
	print("SKY %s" % ("the sky alone: no crowd" if no_crowd else "the sky with the crowd"))
	cam = Camera3D.new(); cam.position = Vector3(0, 2, -600); root.add_child(cam); cam.current = true
	sky = ClassDB.instantiate(&"CitySky")
	if crowd: sky.call(&"set_crowd", crowd)
	sky.set(&"jet_every", Vector2(100000, 100000))      # (no pass of its own: the test calls them)
	root.add_child(sky)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("SKY %s: %s" % ["ok" if ok else "FAIL", what])

func _stared() -> int:
	if crowd == null: return 0
	var st: Dictionary = crowd.call(&"stats")
	return int(st.get("stared", 0))

func _physics_process(delta: float) -> bool:
	if sky == null: return true
	t += delta
	var s: Dictionary = sky.call(&"get_state")
	match step:
		0:
			if t < 2.0: return false
			z_at = s.zeppelin_at.duplicate(); t0 = t; step = 1
		1:
			if t - t0 < 10.0: return false
			var zs: Array = s.zeppelin_at
			_check(int(s.zeppelins) == 4 and zs.size() == 4, "four zeppelins made (%d)" % int(s.zeppelins))
			for k in range(mini(zs.size(), z_at.size())):
				var a: Vector3 = z_at[k]; var b: Vector3 = zs[k]
				var sp := Vector2(b.x - a.x, b.z - a.z).length() / (t - t0)
				_check(sp > 6.0 and sp < 14.0 and b.y > 165.0 and b.y < 235.0, "zeppelin %d moves at %.1f m/s, %.0f m up, at (%.0f, %.0f)" % [k, sp, b.y, b.x, b.z])
			_check(bool(s.jet), "the jet is made")
			# (one zeppelin on each side: north, east, south, west of the island)
			if zs.size() == 4:
				var n: Vector3 = zs[0]; var e: Vector3 = zs[1]; var so: Vector3 = zs[2]; var w: Vector3 = zs[3]
				_check(n.z < -1300.0 and e.x > 300.0 and so.z > 0.0 and w.x < -650.0, "one zeppelin on each side: north z %.0f, east x %.0f, south z %.0f, west x %.0f" % [n.z, e.x, so.z, w.x])
			_check(bool(s.liner), "the airliner is made")
			sky.call(&"pass_liner")
			stared0 = _stared()
			sky.call(&"pass_jet", true); t0 = t; step = 2
		2:
			var p: Vector3 = s.jet_at
			if bool(s.passing):
				vis_seen = true
				var d := p.distance_to(cam.global_position)
				if d < nearest: nearest = d; y_near = p.y
				if p.y > y_near + 60.0: climb = true
			if bool(s.roar_playing): roar_seen = true
			if bool(s.passing) or t - t0 < 3.0: return false
			_check(vis_seen and nearest < 450.0, "a low pass crossed near the camera (nearest %.0f m, %.0f m up)" % [nearest, y_near])
			_check(climb, "it pulled up after it passed")
			_check(roar_seen, "its roar played")
			if not no_crowd: _check(_stared() > stared0, "people in the street stopped to look up (%d)" % (_stared() - stared0))
			roar_seen = false; nearest = 1.0e9
			sky.call(&"pass_jet", false); t0 = t; step = 3
		3:
			if bool(s.passing):
				var d := (s.jet_at as Vector3).distance_to(cam.global_position)
				nearest = minf(nearest, d)
			if bool(s.roar_playing): roar_seen = true
			if bool(s.passing) or t - t0 < 3.0: return false
			_check(nearest > 700.0 and roar_seen, "a high pass (nearest %.0f m) and its roar played" % nearest)
			_check(int(s.passes) == 2 and int(s.low_passes) == 1, "two passes, one low (%d, %d)" % [int(s.passes), int(s.low_passes)])
			var la: Vector3 = s.liner_at
			_check(int(s.liners) >= 1 and la.y > 440.0, "the airliner passed high (%d, %.0f m up)" % [int(s.liners), la.y])
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(0 if fails == 0 else 1)
			return true
	return false
