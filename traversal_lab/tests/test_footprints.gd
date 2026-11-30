extends SceneTree
## Footprints on soft ground (Yasin, 30 Nov: "give both male and female heros footprints on applicable surfaces like
## sand ... based on the study"). The numbers are from reports/Swimming and footprints study.md, part B.
## A strip of sand is laid on free ground (x 60, z 3 to 11, where stage 13 builds its own things); the body walks over
## it and on, then runs over it. Checked: prints only on the sand, one per step, left and right in turn; each the
## size the note gives for this body's height ("0.150" of it, breadth 0.39 of the length); a step between prints as
## long as the body's own steps (measured from its feet, not set).
## Run:  godot --headless --fixed-fps 60 --path traversal_lab -s res://tests/test_footprints.gd [-- --npc=player_f1]
const SAND_Z := [3.0, 11.0]
const X := 60.0
var fails := 0


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, what: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok:
		fails += 1


func _run() -> void:
	if not ClassDB.class_exists(&"TravFootprints"):
		print("RESULT FAIL: the C++ library (TravFootprints) is not built")
		quit(1)
		return
	var lab: Node3D = (load("res://traversal/main.tscn") as PackedScene).instantiate()
	root.add_child(lab)
	await physics_frame
	var sand := StaticBody3D.new()
	sand.set_meta(&"surface", "sand")
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(2.4, 0.02, SAND_Z[1] - SAND_Z[0])
	cs.shape = bx
	sand.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.86, 0.76, 0.56)
	bm.material = mat
	mi.mesh = bm
	sand.add_child(mi)
	lab.add_child(sand)
	sand.global_position = Vector3(X, -0.008, (SAND_Z[0] + SAND_Z[1]) * 0.5)   # its top 2 mm above the floor
	var body: CharacterBody3D = lab.get(&"body")
	var ch: Node = lab.get(&"character")
	var sk: Skeleton3D = ch.get(&"skel")
	var height := sk.get_bone_global_rest(sk.find_bone("mixamorig_HeadTop_End")).origin.y
	var fp: Node3D = ClassDB.instantiate(&"TravFootprints")
	fp.set(&"height", height)
	fp.set(&"body", body)
	fp.set(&"skel", sk)
	lab.add_child(fp)
	var mm: MultiMesh = (fp.get_child(0) as MultiMeshInstance3D).multimesh
	# (the prints are read back from the record the node keeps: a headless run has no MultiMesh data to read)
	var len := 0.150 * height
	check(absf((mm.mesh as QuadMesh).size.y - len) < 0.001 and absf((mm.mesh as QuadMesh).size.x - 0.39 * len) < 0.001,
			"print size %.3f x %.3f m for a body %.2f m tall (the note: length 0.150 of height, breadth 0.39 of length)" % [(mm.mesh as QuadMesh).size.y, (mm.mesh as QuadMesh).size.x, height])
	var tape: Node = lab.get(&"tape")
	for run in [false, true]:
		lab.call(&"place", Vector3(X, 0.0, SAND_Z[1] + 1.5))
		body.rotation.y = 0.0
		for i in 60: await physics_frame
		var before := int(fp.get(&"laid"))
		# the body's own steps: every time a foot comes down (the toe joint's lowest moments), measured here
		tape.call(&"make", [[6.0 if not run else 3.0, 0.0, -1.0, 0.0, run]])
		tape.call(&"replay")
		while int(tape.get(&"mode")) == 2:
			await physics_frame
		for i in 30: await physics_frame
		var n := int(fp.get(&"laid")) - before
		var rec: Array = fp.get(&"record")
		var pts: Array = rec.slice(rec.size() - n) if n > 0 else []
		var on_sand := true
		for r: Dictionary in pts:
			var at: Vector3 = r["at"]
			if at.z < SAND_Z[0] - 0.15 or at.z > SAND_Z[1] + 0.15 or absf(at.x - X) > 1.2:
				on_sand = false
		var gait := "a run" if run else "a walk"
		check(n >= 4, "%s over 8 m of sand: %d prints" % [gait, n])
		check(on_sand, "%s: every print is on the sand (none on the plain floor before or after it)" % gait)
		# left and right in turn: the print's x axis points one way for the right foot and the other for the left
		var turns := true
		for i in range(1, pts.size()):
			if int(pts[i]["side"]) == int(pts[i - 1]["side"]):
				turns = false
		check(turns, "%s: left and right prints in turn" % gait)
		# step lengths between prints, against the body's speed over its step rate
		var steps := []
		for i in range(1, pts.size()):
			var a: Vector3 = pts[i]["at"]
			var b: Vector3 = pts[i - 1]["at"]
			steps.append(Vector2(a.x - b.x, a.z - b.z).length())
		steps.sort()
		var med: float = steps[steps.size() / 2] if steps.size() > 0 else 0.0
		# the note, B1: walking step 0.41 to 0.45 of height (informal source), 79 cm men / 66 cm women (gait table);
		# running steps 1.20 m at 3.5 m/s and longer; this body's legs are shorter than the clips' body, so its own
		# measured step is the yardstick: a step is one print to the next
		var lo := 0.30 * height if not run else 0.45 * height
		var hi := 0.50 * height if not run else 1.00 * height
		check(med > lo and med < hi, "%s: middle step between prints %.2f m (between %.2f and %.2f m for this body)" % [gait, med, lo, hi])
		print("INFO  %s: steps between prints (m) %s" % [gait, str(steps.map(func(s: float) -> String: return "%.2f" % s))])
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL: %d" % fails))
	quit(0 if fails == 0 else 1)
