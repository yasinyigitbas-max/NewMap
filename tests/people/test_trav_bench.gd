extends SceneTree
## The traversal player sits on a bench of the city (28 Nov; C++: CitySeats, TravInteract's seat take), headless:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_trav_bench.gd
## A bench of the places file over a flat floor at its height; he stands 1.6 m in front of it, the act key is pressed:
## he walks the last steps, sits (Interact.seated); the stick pushed, he gets up and walks off.
## (2 Dec, the crowd's cut: the bench is the world's seat finder's mark, CitySeats, beside the first bench of the places
## file (-40.22, -9.27); before, the old crowd's places gave it and the crowd made the seat marks)
const NEAR := Vector3(-37.22, 4.15, -6.27)
var seats: Node
var probe: Node3D
var player: Node3D
var t := 0.0
var step := 0
var fails := 0
var at := Vector3.ZERO
var t0 := 0.0
func _initialize() -> void:
	var cam := Camera3D.new(); cam.position = Vector3(0, 40, -620); root.add_child(cam); cam.current = true
	if not ClassDB.class_exists(&"CitySeats"):
		print("BENCH ERROR the native module has no CitySeats"); print("RESULT FAIL (1)"); quit(1); return
	probe = Node3D.new(); probe.position = NEAR; root.add_child(probe)
	seats = ClassDB.instantiate(&"CitySeats"); root.add_child(seats); seats.call(&"set_player", probe)
func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("BENCH  %s: %s" % ["ok" if ok else "FAIL", what])
func _physics_process(delta: float) -> bool:
	if seats == null: return true
	t += delta
	match step:
		0:
			if t < 2.0: return false
			var best: Node3D = null
			for n in root.get_tree().get_nodes_in_group(&"tl_seat"):
				if best == null or (n as Node3D).global_position.distance_to(NEAR) < best.global_position.distance_to(NEAR): best = n
			_check(best != null, "a free bench's seat mark from the seat finder (at %s)" % (str(best.global_position) if best else "-"))
			if best == null: step = 9; return false
			at = best.global_position
			var f: Vector3 = best.global_transform.basis.z; f.y = 0.0; f = f.normalized()
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(400, 2, 400); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(at.x, at.y - 1.0, at.z); root.add_child(fl)
			player = ClassDB.instantiate(&"CityPlayer"); player.position = at + f * 1.6 + Vector3(0, 0.05, 0); root.add_child(player)
			seats.call(&"set_player", player)
			step = 1; t0 = t
		1:
			if t - t0 < 0.5: return false
			player.call(&"set_traversal", true)
			step = 2; t0 = t
		2:
			if t - t0 < 2.5: return false
			player.call(&"set_use", true); step = 3; t0 = t
		3:
			if t - t0 > 0.3: player.call(&"set_use", false)
			var body: Node3D = player.call(&"get_traversal_body")
			var seated := bool(body.get_node("Interact").get(&"seated"))
			if not seated and t - t0 < 10.0: return false
			_check(seated, "the act key by the bench: he is seated after %.1f s, %.2f m from the bench's place" % [t - t0, Vector2(body.global_position.x - at.x, body.global_position.z - at.z).length()])
			step = 4; t0 = t
		4:
			if t - t0 < 4.0: return false
			player.call(&"set_move", Vector2(0, 1), false); step = 5; t0 = t
		5:
			var body: Node3D = player.call(&"get_traversal_body")
			if t - t0 < 6.0: return false
			_check(not bool(body.get_node("Interact").get(&"seated")) and Vector2(body.global_position.x - at.x, body.global_position.z - at.z).length() > 1.0, "the stick pushed: he got up and walked off (%.2f m from the bench)" % Vector2(body.global_position.x - at.x, body.global_position.z - at.z).length())
			step = 9
		9:
			print("RESULT %s (%d)" % ["PASS" if fails == 0 else "FAIL", fails]); quit(1 if fails else 0); return true
	return false
