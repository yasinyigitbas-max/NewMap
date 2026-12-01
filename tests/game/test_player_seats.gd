extends SceneTree
## The benches the player can sit on, without the crowd (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD
## DESIGN.md section 2, "finds the benches you can sit on -> the places data directly").
## Before, the crowd found them (CityCrowd::trav_benches, with its new bodies on): once a second the 4 nearest free benches
## within 30 m of the player got a seat mark (a node in the group "tl_seat") that his sitting (TravInteract) looks for;
## with no crowd there were none.
##   --record: the crowd's way (a crowd with no people, its new bodies on, given the player), written to
##             tests/game/player_seats_before.json, with the places it was tried at (beside 4 benches of the places file)
##   (default): the seat finder alone (CitySeats, the world's), no crowd; at each place the seat marks must be the same
##   godot --headless --path . -s res://tests/game/test_player_seats.gd [-- --record]

const FILE := "res://tests/game/player_seats_before.json"
const PL_BENCH := 6

var record := false
var crowd: Node
var seats: Node
var pl: Node3D
var spots: Array = []
var t := 0.0
var t0 := 0.0
var step := -1
var got := {}
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("SEATS %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	record = "--record" in OS.get_cmdline_user_args()
	var cam := Camera3D.new(); cam.position = Vector3(0, 2, -600); root.add_child(cam); cam.current = true
	pl = Node3D.new(); pl.position = Vector3(-12.5, 6.15, -606.5); root.add_child(pl)
	if record:
		crowd = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 0); root.add_child(crowd)
		crowd.call(&"set_player", pl); crowd.call(&"set_trav_people", true)
	elif ClassDB.class_exists(&"CitySeats"):
		seats = ClassDB.instantiate(&"CitySeats"); root.add_child(seats); seats.call(&"set_player", pl)
		var b: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
		if b is Dictionary: spots = (b as Dictionary).get("spots", [])
	else:
		print("SEATS ERROR the native module has no CitySeats: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	print("SEATS %s" % ("recording the crowd's way" if record else "the seat finder alone: no crowd"))

func _marks() -> Array:
	var out: Array = []
	for n in root.get_tree().get_nodes_in_group(&"tl_seat"):
		var x: Transform3D = (n as Node3D).global_transform
		out.append([snappedf(x.origin.x, 0.001), snappedf(x.origin.y, 0.001), snappedf(x.origin.z, 0.001), snappedf(x.basis.z.x, 0.001), snappedf(x.basis.z.z, 0.001)])
	out.sort()
	return out

func _physics_process(delta: float) -> bool:
	t += delta
	if step < 0:
		if t < 3.0: return false
		if record:      # beside 4 benches spread over the places file
			var benches: Array = []
			for k in range(20000):
				var d: Dictionary = crowd.call(&"place_info", k)
				if d.is_empty(): break
				if int(d.kind) == PL_BENCH: benches.append(d.at)
			for i in 4:
				var b: Vector3 = benches[(benches.size() * i) / 4]
				spots.append([b.x + 3.0, b.y, b.z + 3.0])
			print("SEATS %d benches in the places; tried beside 4 of them" % benches.size())
		step = 0; pl.position = Vector3(spots[0][0], spots[0][1], spots[0][2]); t0 = t
		return false
	if t - t0 < 1.6: return false      # (the finder looks once a second)
	got["spot_%d" % step] = _marks()
	print("SEATS at %s: %d seat marks %s" % [str(spots[step]), (got["spot_%d" % step] as Array).size(), str(got["spot_%d" % step]).left(160)])
	step += 1
	if step < spots.size():
		pl.position = Vector3(spots[step][0], spots[step][1], spots[step][2]); t0 = t
		return false
	if record:
		got["spots"] = spots
		var f := FileAccess.open(FILE, FileAccess.WRITE); f.store_string(JSON.stringify(got, "\t", true)); f.close()
		print("SEATS recorded to %s" % FILE); print("RESULT PASS"); quit(0); return true
	var b: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	var marks := 0
	for k in got:
		var a: Array = got[k]; var r: Array = b.get(k, [])
		marks += a.size()
		# (within 2 mm: the record file keeps the rounded numbers with their own last digits)
		var same := a.size() == r.size()
		if same:
			for i in a.size():
				for c in 5: if absf(float(a[i][c]) - float(r[i][c])) > 0.002: same = false
		_check(same, "%s: %d seat marks, the crowd's way %d, every place and way the same" % [k, a.size(), r.size()])
	_check(marks > 0, "seat marks found at all (%d)" % marks)
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
	return true
