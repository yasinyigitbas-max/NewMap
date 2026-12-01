extends SceneTree
## The drivers see the player on foot (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD DESIGN.md section 2,
## "shows drivers that you are on the road -> you, directly to the traffic").
## Before, the crowd put the player into the list of people the drivers watch for (CityCrowd: a DYN_PLAYER row with the
## crowd's own copy of where he is); with no crowd the drivers did not see him on foot at all.
##   --record: the crowd's way (a crowd given the player and the traffic), written to tests/traffic/player_walker_before.json
##   (default): the traffic given the player itself (set_player_on_foot), no crowd; the drivers' box for him must be where
##              the record has it, at each of his places
##   godot --headless --path . -s res://tests/traffic/test_player_walker.gd [-- --record]
## (his place is a plain node moved by the test: what is read is the box the drivers get, CityTraffic.road_stats().player_box)

const FILE := "res://tests/traffic/player_walker_before.json"
const SPOTS := [Vector3(-12.5, 6.15, -606.5), Vector3(-12.5, 6.15, -600.0), Vector3(-6.0, 6.0, -600.0), Vector3(-6.0, 6.0, -590.0)]

var record := false
var traffic: Node
var crowd: Node
var pl: Node3D
var t := 0.0
var t0 := 0.0
var step := -1
var got := {}
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("WALKER %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	record = "--record" in OS.get_cmdline_user_args()
	var cam := Camera3D.new(); cam.position = Vector3(0, 2, -600); root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic"); traffic.set(&"max_cars", 10); root.add_child(traffic)
	pl = Node3D.new(); pl.position = SPOTS[0]; root.add_child(pl)
	if record:
		crowd = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 5); root.add_child(crowd)
		crowd.call(&"set_traffic", traffic); crowd.call(&"set_player", pl)
	elif traffic.has_method(&"set_player_on_foot"):
		traffic.call(&"set_player_on_foot", pl)
	else:
		print("WALKER ERROR the traffic has no set_player_on_foot: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	print("WALKER %s" % ("recording the crowd's way" if record else "the traffic given the player itself: no crowd"))

func _process(delta: float) -> bool:
	t += delta
	if step < 0:
		if t < 3.0: return false
		step = 0; t0 = t
		return false
	if t - t0 < 0.6: return false
	var pb: Variant = (traffic.call(&"road_stats") as Dictionary).get("player_box", null)
	got["spot_%d" % step] = [pb.x, pb.y, pb.z] if pb is Vector3 else null
	print("WALKER at %s the drivers' box for him: %s" % [str(SPOTS[step]), str(pb)])
	step += 1
	if step < SPOTS.size():
		pl.position = SPOTS[step]; t0 = t
		return false
	if record:
		var f := FileAccess.open(FILE, FileAccess.WRITE); f.store_string(JSON.stringify(got, "\t", true)); f.close()
		print("WALKER recorded to %s" % FILE); print("RESULT PASS"); quit(0); return true
	var before: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not (before is Dictionary): _check(false, "the record is in %s" % FILE)
	else:
		for k in before:
			var a: Variant = got.get(k); var b: Variant = before[k]
			var same: bool = (a == null and b == null) or (a != null and b != null and absf(float(a[0]) - float(b[0])) < 0.01 and absf(float(a[1]) - float(b[1])) < 0.01 and absf(float(a[2]) - float(b[2])) < 0.01)
			_check(same, "%s: the drivers' box %s, the crowd's way %s" % [k, str(a), str(b)])
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
	return true
