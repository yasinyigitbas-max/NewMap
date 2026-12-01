extends SceneTree
## The phone map's pavements, crossings and shops without the crowd (1 Dec 2026, the crowd's rebuild, phase 0:
## reports/NEW CROWD DESIGN.md section 2, "gives the phone map its pavements and shops -> the walk graph and the rooms
## index directly"). Before, the map (CityHud) asked the crowd: its walk lines for the pavements and crossings, its places
## for the shops and their names (and the player's home); with no crowd the map had none of them.
##   --record: asked of the crowd (today's way), written to tests/game/map_places_before.json
##   (default): asked of the shared readers alone (WalkGraph.map_lines, WorldPlaces.map_rooms / room_name), no crowd;
##              every line, pin and name must be the same as recorded
##   godot --headless --path . -s res://tests/game/test_map_places.gd [-- --record]

const FILE := "res://tests/game/map_places_before.json"

var record := false
var crowd: Node
var t := 0.0
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("MAP %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	record = "--record" in OS.get_cmdline_user_args()
	if record:
		crowd = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 5); root.add_child(crowd)
	elif not ClassDB.class_exists(&"WorldPlaces"):
		print("MAP ERROR the native module has no WorldPlaces: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	print("MAP %s" % ("recording the crowd's map" if record else "the shared readers alone: no crowd"))

func _lines(kind: int) -> PackedVector2Array:
	if record: return crowd.call(&"map_lines", kind)
	return ClassDB.class_call_static(&"WalkGraph", &"map_lines", kind)

func _rooms() -> PackedVector3Array:
	if record: return crowd.call(&"map_rooms")
	return ClassDB.class_call_static(&"WorldPlaces", &"map_rooms")

func _name(i: int) -> String:
	if record: return crowd.call(&"room_name", i)
	return ClassDB.class_call_static(&"WorldPlaces", &"room_name", i)

# (a line list is thousands of points: its count, sums and first and last 40 points stand for it)
func _sig(a: PackedVector2Array) -> Dictionary:
	var sx := 0.0; var sz := 0.0
	for p in a: sx += p.x; sz += p.y
	var head: Array = []; var tail: Array = []
	for i in range(mini(40, a.size())): head.append([a[i].x, a[i].y])
	for i in range(maxi(0, a.size() - 40), a.size()): tail.append([a[i].x, a[i].y])
	return {"n": a.size(), "sx": sx, "sz": sz, "head": head, "tail": tail}

func _process(delta: float) -> bool:
	t += delta
	if t < 3.0: return false
	var got := {"walks": _sig(_lines(0)), "crossings": _sig(_lines(1))}
	var rooms := _rooms(); var rl: Array = []; var names: Array = []
	for i in range(rooms.size()):
		rl.append([rooms[i].x, rooms[i].y, rooms[i].z]); names.append(_name(i))
	got["rooms"] = rl; got["names"] = names
	print("MAP pavement segments %d, crossing segments %d, pins %d (the last: %s)" % [int(got.walks.n) / 2, int(got.crossings.n) / 2, rl.size(), str(names.back()) if not names.is_empty() else "-"])
	if record:
		var f := FileAccess.open(FILE, FileAccess.WRITE); f.store_string(JSON.stringify(got, "\t", true)); f.close()
		print("MAP recorded to %s" % FILE); print("RESULT PASS"); quit(0); return true
	var b: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not (b is Dictionary): _check(false, "the record is in %s" % FILE)
	else:
		for k in ["walks", "crossings"]:
			var x: Dictionary = got[k]; var y: Dictionary = b[k]
			var same: bool = int(x.n) == int(y.n) and absf(float(x.sx) - float(y.sx)) < 0.5 and absf(float(x.sz) - float(y.sz)) < 0.5
			for part in ["head", "tail"]:
				for i in range(mini((x[part] as Array).size(), (y[part] as Array).size())):
					if absf(float(x[part][i][0]) - float(y[part][i][0])) > 1e-3 or absf(float(x[part][i][1]) - float(y[part][i][1])) > 1e-3: same = false
			_check(same, "%s: %d points (recorded %d), sums %.1f / %.1f (recorded %.1f / %.1f)" % [k, int(x.n), int(y.n), float(x.sx), float(x.sz), float(y.sx), float(y.sz)])
		var rs := (got.rooms as Array).size() == (b.rooms as Array).size()
		if rs:
			for i in range((got.rooms as Array).size()):
				for c in 3: if absf(float(got.rooms[i][c]) - float(b.rooms[i][c])) > 1e-3: rs = false
		_check(rs, "the map's pins (shops and home): %d, recorded %d, every place and kind the same" % [(got.rooms as Array).size(), (b.rooms as Array).size()])
		_check(got.names == b.names, "the pins' names the same (%d)" % (got.names as Array).size())
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
	return true
