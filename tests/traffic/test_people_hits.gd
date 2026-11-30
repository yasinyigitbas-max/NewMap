extends SceneTree
## People run over in ordinary city flow (PLAYTEST_E #31's side check): drivers now take a reaction time before they
## brake for a person who steps into their lane, and a move into a person is no longer refused. That must not turn the
## crowd's own road crossings into run-overs. The traffic and the crowd (active ragdolls on, as in the game) round the
## camera for SECS seconds, nobody steered; prints the crowd's own count of people hit by cars, and the core's.
##   godot --headless --path . -s res://tests/traffic/test_people_hits.gd [-- --secs=180 --at=x,z]
## PASS needs at most 1 person hit by a car in the run (the crowd's people look before they cross; a hit now and then
## is a person who stepped out too late, which is what a driver with a reaction time does).
var traffic: Node3D
var crowd: Node3D
var cam: Camera3D
var t := 0.0
var secs := 180.0
var at := Vector3(0, 30, -600)

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--secs="): secs = float(a.trim_prefix("--secs="))
		if a.begins_with("--at="): var p := a.trim_prefix("--at=").split(","); at = Vector3(float(p[0]), 30, float(p[1]))
	cam = Camera3D.new(); cam.position = at; cam.rotation_degrees = Vector3(-30, 0, 0); root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic")
	traffic.set(&"max_cars", 40); traffic.set(&"parked", true)
	root.add_child(traffic)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 300); crowd.set(&"hour", 12.5)
	crowd.set_meta(&"active_rag", true)
	root.add_child(crowd)
	crowd.call(&"set_traffic", traffic)

func _process(delta: float) -> bool:
	t += delta
	if t < secs: return false
	var st: Dictionary = crowd.call(&"stats")
	var rs: Dictionary = traffic.call(&"road_stats") if traffic.has_method(&"road_stats") else {}
	var hits := int(st.get("cars_hit_people", 0))
	print("PEOPLEHITS %.0f s at %s: people hit by cars (the crowd's count) %d; the core's touches of a person at speed %s; people about %s" % [secs, str(Vector2(at.x, at.z)), hits, str(rs.get("people_hit", "-")), str(st.get("alive", st.get("people", "?")))])
	print("RESULT %s" % ("PASS" if hits <= 1 else "FAIL"))
	quit(0 if hits <= 1 else 1)
	return true
