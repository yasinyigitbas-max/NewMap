extends SceneTree
## The game's one clock (1 Dec 2026; native/src/city_clock.h; reports/NEW CROWD DESIGN.md phase 0, the first move out of
## the crowd). The hour, the day, the weekday and the rain live in one place; the game moves it; the crowd, the traffic,
## the sky, the sound and the talk read it. Before, the crowd kept them and the others asked the crowd, so with the crowd
## cut they would have lost the time of day.
##   godot --headless --path . -s res://tests/game/test_one_clock.gd
## Checks, first with no crowd, then with the crowd, then with the crowd gone again:
##   - the traffic reports the clock's hour, and follows it when two game hours pass;
##   - the crowd reports the clock's hour and weekday; setting the crowd's hour or rain sets the one clock (the old tests
##     still set them on the crowd);
##   - past midnight the day turns and the weekday with it.
## Not seen here: the sky and the sound read the same clock in their code (city_sky.cpp, city_ambience.cpp) but show no
## number for a test to read.

var traffic: Node
var crowd: Node
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("CLOCK %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	if not ClassDB.class_exists(&"CityClock") or not ClassDB.class_exists(&"CityTraffic"):
		print("CLOCK ERROR the native module is not built: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	CityClock.set_day(5); CityClock.set_hour(10.0); CityClock.set_rain(0.0)
	cam = Camera3D.new(); cam.position = Vector3(0, 2, -600); root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic"); traffic.set(&"max_cars", 20); root.add_child(traffic)

func _near(a: float, b: float) -> bool:
	return absf(a - b) < 1.0 / 60.0 + 1e-4

func _process(delta: float) -> bool:
	t += delta
	match step:
		0:      # no crowd: the traffic reads the clock
			if t < 3.0: return false
			_check(int(CityClock.get_weekday()) == 2, "day 5 is a Wednesday (weekday %d, 0 = Monday)" % CityClock.get_weekday())
			_check(_near(float(traffic.get(&"hour")), 10.0), "no crowd: the traffic's hour %.3f is the clock's 10:00" % float(traffic.get(&"hour")))
			CityClock.advance(2.0)
			step = 1; t0 = t
		1:
			if t - t0 < 0.5: return false
			_check(_near(float(traffic.get(&"hour")), 12.0), "no crowd, two game hours later: the traffic's hour %.3f is the clock's %.3f" % [float(traffic.get(&"hour")), CityClock.get_hour()])
			# (2 Dec, the crowd's cut: no crowd to join in the middle until the new one; the clock is set directly then)
			if ClassDB.class_exists(&"CityCrowd"): crowd = ClassDB.instantiate(&"CityCrowd"); crowd.set(&"max_people", 40); root.add_child(crowd)
			step = 2; t0 = t
		2:      # with the crowd: it reads the clock, and its old properties set the clock
			if t - t0 < 2.0: return false
			if crowd == null: CityClock.set_hour(14.0); step = 3; t0 = t; return false
			var s: Dictionary = crowd.call(&"stats")
			_check(_near(float(s.hour), 12.0) and int(s.weekday) == 2, "with the crowd: its hour %.3f and weekday %d are the clock's" % [float(s.hour), int(s.weekday)])
			crowd.set(&"hour", 14.0); crowd.set(&"rain", 1.0)
			_check(_near(float(CityClock.get_hour()), 14.0) and float(CityClock.get_rain()) == 1.0, "the crowd's hour and rain properties set the one clock (%.2f, rain %.1f)" % [CityClock.get_hour(), CityClock.get_rain()])
			crowd.set(&"rain", 0.0)
			step = 3; t0 = t
		3:
			if t - t0 < 0.5: return false
			_check(_near(float(traffic.get(&"hour")), 14.0), "with the crowd: the traffic's hour %.3f follows the clock to 14:00" % float(traffic.get(&"hour")))
			CityClock.set_hour(23.5); CityClock.advance(1.0)
			_check(_near(float(CityClock.get_hour()), 0.5) and int(CityClock.get_day()) == 6 and int(CityClock.get_weekday()) == 3, "past midnight: 00:30 of day 6, a Thursday (hour %.2f, day %d, weekday %d)" % [CityClock.get_hour(), CityClock.get_day(), CityClock.get_weekday()])
			step = 4; t0 = t
		4:
			if t - t0 < 0.5: return false
			var s2: Dictionary = crowd.call(&"stats") if crowd else {"hour": CityClock.get_hour(), "weekday": CityClock.get_weekday()}
			_check(_near(float(s2.hour), 0.5) and int(s2.weekday) == 3, "the crowd turns with it: %.3f, weekday %d" % [float(s2.hour), int(s2.weekday)])
			_check(_near(float(traffic.get(&"hour")), 0.5), "the traffic turns with it: %.3f" % float(traffic.get(&"hour")))
			if crowd: crowd.queue_free(); crowd = null
			step = 5; t0 = t
		5:      # the crowd gone again: the clock and the traffic go on without it
			if t - t0 < 0.5: return false
			CityClock.advance(2.0)
			step = 6; t0 = t
		6:
			if t - t0 < 0.5: return false
			_check(_near(float(traffic.get(&"hour")), 2.5), "the crowd gone: the traffic's hour %.3f still follows the clock (%.3f)" % [float(traffic.get(&"hour")), CityClock.get_hour()])
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(0 if fails == 0 else 1)
			return true
	return false
