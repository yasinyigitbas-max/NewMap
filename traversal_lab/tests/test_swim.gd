extends SceneTree
## Swimming and wading (Yasin, 30 Nov: "swimming animations again based on the study"). The study is silent on
## swimming; the bars here are the research note's (reports/Swimming and footprints study.md, part A), each quoted,
## or marked as mine where the note gives none.
## On free ground (x 60): water 1.6 m deep over the floor from z 12 to z -6, and a bank rising out of it at 10 degrees
## (z 4 to z -6, up to 1.8 m), then a ledge. He starts in deep water, treads, swims to the bank, stands, wades out.
## Run:  godot --headless --fixed-fps 60 --path traversal_lab -s res://tests/test_swim.gd [-- --npc=player_f1]
const X := 60.0
const TOP := 1.6
var fails := 0
var lab: Node3D
var body: CharacterBody3D
var swim: Node
var sk: Skeleton3D


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, what: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok:
		fails += 1


func _box(at: Vector3, size: Vector3, rot_x := 0.0) -> void:
	var b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	b.add_child(mi)
	lab.add_child(b)
	b.global_position = at
	b.rotation.x = rot_x


func _head_over_water() -> float:
	return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_HeadTop_End")).origin).y - TOP


func _run() -> void:
	if not ClassDB.class_exists(&"TravSwim"):
		print("RESULT FAIL: the C++ library (TravSwim) is not built")
		quit(1)
		return
	lab = (load("res://traversal/main.tscn") as PackedScene).instantiate()
	root.add_child(lab)
	await physics_frame
	body = lab.get(&"body")
	swim = body.get_node_or_null("Swim")
	sk = (lab.get(&"character") as Node).get(&"skel")
	check(swim != null, "the swim node is on the body")
	if swim == null:
		print("RESULT FAIL: 1")
		quit(1)
		return
	# the water
	var water := Area3D.new()
	water.set_meta(&"water", true)
	water.set_meta(&"water_top", TOP)
	var ws := CollisionShape3D.new()
	var wb := BoxShape3D.new()
	wb.size = Vector3(8.0, TOP, 18.0)
	ws.shape = wb
	water.add_child(ws)
	lab.add_child(water)
	water.global_position = Vector3(X, TOP * 0.5, 3.0)
	# the bank: its top runs from (z 4, y 0) up to (z -6, y 1.8); then a ledge at 1.8 m
	var ang := atan2(1.8, 10.0)
	var length := sqrt(1.8 * 1.8 + 100.0)
	var mid := Vector3(X, 0.9, -1.0)
	var n := Vector3(0.0, cos(ang), sin(ang))   # the bank's up side (it rises toward -z)
	_box(mid - n * 0.2, Vector3(6.0, 0.4, length), ang)
	_box(Vector3(X, 0.9, -9.0), Vector3(6.0, 1.8, 6.0))
	var tape: Node = lab.get(&"tape")
	var dry_pace := float(body.get(&"pace"))
	lab.call(&"place", Vector3(X, 0.0, 10.0))
	body.rotation.y = 0.0
	# 1. treading water, no input, 5 s
	var heads := []
	for i in 300:
		await physics_frame
		if i > 180:
			heads.append(_head_over_water())
	check(bool(swim.get(&"swimming")), "in water 1.6 m deep (over his chest) he swims")
	heads.sort()
	var h_mid: float = heads[heads.size() / 2]
	# the note A3: "The height of the vertex of the head that could be sustained by the players ranged from 0.22 m to 0.42 m"
	check(h_mid >= 0.22 and h_mid <= 0.42, "treading: the top of his head %.2f m over the surface (the note: 0.22 to 0.42 m)" % h_mid)
	check(heads[0] > 0.0, "treading: his head never under the surface (lowest %.2f m over it)" % heads[0])
	# 2. swimming forward (toward the bank), plain then fast
	for run in [false, true]:
		tape.call(&"make", [[4.0, 0.0, -1.0, 0.0, run]])
		tape.call(&"replay")
		var z0 := 0.0
		var lows := 9.0
		for i in 240:
			await physics_frame
			if i == 120:
				z0 = body.global_position.z
			if i > 60:
				lows = minf(lows, _head_over_water())
		var v := (z0 - body.global_position.z) / 2.0
		var want := 0.83 if run else 0.56
		# the note A1: beginner "3:00/100m pace" = 0.56 m/s; average "2:00/100m pace" = 0.83 m/s (within 10 %, Yasin's margin)
		check(absf(v - want) <= want * 0.1, "%s: %.2f m/s (the note: %.2f m/s)" % ["swimming fast (run key)" if run else "swimming", v, want])
		check(lows > 0.0, "%s: his head out of the water (lowest %.2f m over it)" % ["swimming fast" if run else "swimming", lows])
	# 3. on to the bank: he stands and wades up it, then walks out
	tape.call(&"make", [[14.0, 0.0, -1.0, 0.0, false]])
	tape.call(&"replay")
	var stood := false
	var wade_pace := -1.0
	var wade_most := 0.0
	var out := false
	for i in 840:
		await physics_frame
		if not bool(swim.get(&"swimming")):
			stood = true
		var w := float(swim.get(&"wade"))
		if stood and w > wade_most:
			wade_most = w
			wade_pace = float(body.get(&"pace"))
		if body.global_position.y > TOP + 0.1 and not bool(swim.get(&"swimming")):
			out = true
	check(stood, "at the bank he stands up out of the swim")
	# the note A5: at chest (xiphoid) depth walking "0.62" against "0.88" m/s on land
	var share := 0.62 / 0.88
	var want_pace := dry_pace * (1.0 - (1.0 - share) * wade_most)
	check(wade_pace > 0.0 and absf(wade_pace - want_pace) < 0.01, "wading in water %.0f %% of the way to his chest: pace %.2f of his dry pace (the note: 0.70 at chest depth, less as it gets shallower)" % [wade_most * 100.0, wade_pace / dry_pace])
	check(out, "he walks up the bank and out of the water (on the ledge at %.2f m)" % body.global_position.y)
	check(absf(float(body.get(&"pace")) - dry_pace) < 0.001, "out of the water his pace is his own again (%.3f)" % float(body.get(&"pace")))
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL: %d" % fails))
	quit(0 if fails == 0 else 1)
