extends SceneTree
## The city's sound (C++ CityAmbience) without the crowd (1 Dec 2026, the crowd's rebuild, phase 0: reports/NEW CROWD
## DESIGN.md section 2, "makes the whole sound bed ... -> the game makes it").
##
## Before, the crowd made the sound when it was handed the player, the sound asked the crowd's sea map where the water
## is, and it found grass and hard ground only because the crowd had made the player's footsteps (they load the
## ground's classes). Without the crowd it would have heard no sea and no parks.
##
## The sound's levels are read at four places (the Pacific beach, the bay shore, a park, downtown), each at 10:00,
## 22:00 and 10:00 in rain: the 8 beds (surf, bay, gulls, birds, crickets, wind, traffic hum, rain), what it found
## round the listener (near sea, near bay, grass, hard ground) and its zone.
##   --record: the crowd's way (today's: a crowd, the player's footsteps, the sound joined to the crowd), written to
##             tests/game/city_sound_before.json
##   (default): the sound alone, no crowd and no footsteps; every number must equal the recorded one.
##   godot --headless --path . -s res://tests/game/test_city_sound.gd [-- --record]

const PLACES := [["pacific_beach", Vector3(-640, 2, 490)], ["bay_shore", Vector3(-400, 2, -1665)],
	["park", Vector3(-740, 2, -300)], ["downtown", Vector3(-12.5, 2, -620)]]
const WHEN := [["10:00", 10.0, 0.0], ["22:00", 22.0, 0.0], ["10:00 rain", 10.0, 1.0]]
const KEYS := ["surf", "bay", "gulls", "birds", "crickets", "wind", "traffic", "rain", "near_sea", "near_bay", "green", "hard"]
const FILE := "res://tests/game/city_sound_before.json"

var record := false
var amb: Node
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var pi_ := 0
var wi := -1
var got := {}
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("SOUND %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	record = "--record" in OS.get_cmdline_user_args()
	if not ClassDB.class_exists(&"CityAmbience") or not ClassDB.class_exists(&"CityClock"):
		print("SOUND ERROR the native module is not built: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	cam = Camera3D.new(); cam.position = PLACES[0][1]; root.add_child(cam); cam.current = true
	amb = ClassDB.instantiate(&"CityAmbience")
	if record:      # today's way: the crowd's sea map, and the player's footsteps the crowd made (the ground's classes)
		var crowd: Node = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 5); root.add_child(crowd)
		root.add_child(ClassDB.instantiate(&"FootSteps"))
		if amb.has_method(&"set_crowd"): amb.call(&"set_crowd", crowd)      # (only on a build from before 1 Dec)
	root.add_child(amb)
	CityClock.set_day(5); CityClock.set_hour(10.0); CityClock.set_rain(0.0)
	print("SOUND %s" % ("recording the crowd's way" if record else "the sound alone: no crowd, no footsteps"))

func _process(delta: float) -> bool:
	t += delta
	if t - t0 < (3.5 if wi < 0 else 0.7): return false      # (a new place: its zone must hold 3 s; a new hour or rain: one sample, 0.5 s)
	if wi >= 0:
		var s: Dictionary = amb.call(&"get_state")
		var row := {"zone": int(amb.call(&"get_zone"))}
		for k in KEYS: row[k] = snappedf(float(s[k]), 0.0001)
		got["%s %s" % [PLACES[pi_][0], WHEN[wi][0]]] = row
		print("SOUND %-14s %-10s zone %d | %s" % [PLACES[pi_][0], WHEN[wi][0], row.zone, ", ".join(KEYS.map(func(k): return "%s %.3f" % [k, row[k]]))])
	wi += 1
	if wi >= WHEN.size():
		wi = -1; pi_ += 1
		if pi_ >= PLACES.size(): _finish(); return true
		cam.position = PLACES[pi_][1]
	else:
		CityClock.set_hour(float(WHEN[wi][1])); CityClock.set_rain(float(WHEN[wi][2]))
	t0 = t
	return false

func _finish() -> void:
	if record:
		var f := FileAccess.open(FILE, FileAccess.WRITE); f.store_string(JSON.stringify(got, "\t", true)); f.close()
		print("SOUND recorded %d readings to %s" % [got.size(), FILE])
		print("RESULT PASS"); quit(0); return
	var before: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not (before is Dictionary): _check(false, "the recorded readings are in %s" % FILE)
	else:
		for key in got:
			var a: Dictionary = got[key]; var b: Dictionary = before.get(key, {})
			var diff: Array = []
			for k in a: if not b.has(k) or absf(float(a[k]) - float(b[k])) > 0.0011: diff.append("%s %s (before %s)" % [k, str(a[k]), str(b.get(k, "-"))])
			_check(diff.is_empty(), "%s: the same as the crowd's way%s" % [key, "" if diff.is_empty() else ": " + ", ".join(diff)])
		# (and what the places should sound like, so a zero everywhere cannot pass)
		var g: Dictionary = got
		_check(float(g["pacific_beach 10:00"].surf) > 0.5 and int(g["pacific_beach 10:00"].zone) == 0, "the Pacific beach hears the surf (zone beach)")
		_check(float(g["bay_shore 10:00"].bay) > 0.5 and int(g["bay_shore 10:00"].zone) == 1, "the bay shore hears the bay (zone marina)")
		_check(float(g["park 10:00"].birds) > 0.3 and float(g["park 22:00"].crickets) > 0.3, "the park has birds by day and crickets at night")
		_check(float(g["downtown 10:00"].traffic) > float(g["park 10:00"].traffic), "downtown's traffic hum is louder than the park's")
		_check(float(g["downtown 10:00 rain"].rain) == 1.0, "rain is heard in the rain")
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
