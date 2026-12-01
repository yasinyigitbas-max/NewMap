extends SceneTree
## The walk lines (pavements and crossings of streets.bin) for any system (1 Dec 2026, the crowd's rebuild, phase 0:
## reports/NEW CROWD DESIGN.md section 2, "finds where a new game sets you down -> the walk graph directly";
## native/src/walk_graph.h).
##
## Before, a new game asked the crowd for the pavement nearest the city centre (CityCrowd.pavement_near), and the crowd
## answered from the walk lines it had read; with no crowd, a new game set nobody down.
##
## The nearest pavement is asked at 117 points over the island (every 250 m), each within 400, 60 and 2 m, and the new
## game's own three questions (the centre within 400 m, then 3 m out on each side to find the road):
##   --record: asked of the crowd (today's way), written to tests/game/walk_graph_before.json
##   (default): asked of the walk lines alone (WalkGraph.pavement_near), no crowd; every answer (found or not, the spot,
##              the direction, the pavement's half width, the side) must equal the recorded one.
##   godot --headless --path . -s res://tests/game/test_walk_graph.gd [-- --record]

const FILE := "res://tests/game/walk_graph_before.json"
const START := Vector3(0, 0, -600)      # (CityGame's start_centre)

var record := false
var crowd: Node
var t := 0.0
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("WALK %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	record = "--record" in OS.get_cmdline_user_args()
	if record:
		crowd = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 5); root.add_child(crowd)
	elif not ClassDB.class_exists(&"WalkGraph"):
		print("WALK ERROR the native module has no WalkGraph: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	print("WALK %s" % ("recording the crowd's answers" if record else "the walk lines alone: no crowd"))

func _ask(at: Vector3, r: float) -> Dictionary:
	if record: return crowd.call(&"pavement_near", at, r)
	return ClassDB.class_call_static(&"WalkGraph", &"pavement_near", at, r)

func _row(pv: Dictionary) -> Dictionary:
	if not bool(pv.get("ok", false)): return {"ok": false}
	var a: Vector3 = pv.at; var s: Vector3 = pv.side
	return {"ok": true, "x": a.x, "y": a.y, "z": a.z, "yaw": float(pv.yaw), "hw": float(pv.half_width), "sx": s.x, "sz": s.z}

func _process(delta: float) -> bool:
	t += delta
	if t < 3.0: return false
	var got := {}
	for ix in range(13):
		for iz in range(9):
			var at := Vector3(-1700.0 + ix * 250.0, 0.0, -1600.0 + iz * 250.0)
			for r in [400.0, 60.0, 2.0]:
				got["%.0f,%.0f,%.0f" % [at.x, at.z, r]] = _row(_ask(at, r))
	# the new game's own questions (CityGame::place_start): the centre within 400 m, then 3 m out on each side
	var pv := _ask(START, 400.0)
	got["start"] = _row(pv)
	if bool(pv.get("ok", false)):
		var hw := float(pv.get("half_width", 0.75)); var side: Vector3 = pv.side; var at0: Vector3 = pv.at
		got["start_side_a"] = _row(_ask(at0 + side * (hw + 2.0), 2.0))
		got["start_side_b"] = _row(_ask(at0 - side * (hw + 2.0), 2.0))
	var found := 0
	for k in got: if bool(got[k].ok): found += 1
	print("WALK %d questions, %d found a pavement; the start: %s" % [got.size(), found, str(got["start"])])
	if record:
		var f := FileAccess.open(FILE, FileAccess.WRITE); f.store_string(JSON.stringify(got, "\t", true)); f.close()
		print("WALK recorded to %s" % FILE)
		print("RESULT PASS"); quit(0); return true
	var before: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not (before is Dictionary): _check(false, "the recorded answers are in %s" % FILE)
	else:
		var differ: Array = []
		for k in before:
			var a: Dictionary = got.get(k, {}); var b: Dictionary = before[k]
			var same := a.has("ok") and bool(a.ok) == bool(b.ok)
			if same and bool(b.ok):
				for f in ["x", "y", "z", "yaw", "hw", "sx", "sz"]: if absf(float(a[f]) - float(b[f])) > 1e-4: same = false
			if not same: differ.append(k)
		_check(got.size() == (before as Dictionary).size(), "as many questions as recorded (%d, %d)" % [got.size(), (before as Dictionary).size()])
		_check(differ.is_empty(), "every answer the same as the crowd's (%d of %d differ%s)" % [differ.size(), (before as Dictionary).size(), (": " + ", ".join(differ.slice(0, 8))) if not differ.is_empty() else ""])
		_check(bool(got["start"].ok), "a new game's centre has a pavement within 400 m")
		_check(found > 100, "pavements found across the island (%d answers)" % found)
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
	return true
