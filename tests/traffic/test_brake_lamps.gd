extends SceneTree
## Brake lamps on the car's own lamps (PLAYTEST_R11 #29, Yasin 30 Nov: "cars stop lights arent on the models stop light,
## they trail behind at least half a meter as floating red dots").
##   godot --headless --path . -s res://tests/traffic/test_brake_lamps.gd
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 960x540 -s res://tests/traffic/test_brake_lamps.gd -- --shots=DIR
## A made-up car row (CityTraffic.set_test_car) is driven straight, braking, at 30, 60 and 100 km/h through the same
## snapshot, interpolation and drawing as the traffic's own cars, for each of several models. Every frame the camera
## follows it, and CityTraffic.drawn_rows() hands back what was drawn this frame: the model's row and the lamp glows'
## row. From them: where the model's own tail lamps are in the world (the lamps found on its mesh, native/src/veh_lamps.h,
## through the model's row) and where the red glows were drawn (the lamp mesh's rear squares through the lamp row, as
## traffic_lamps.gdshader puts them). PASS needs the glow on the lamp, both sides, at every speed: 6 cm at most (the
## glow sits 3 cm out from the lens so it is not inside the body), and the error not growing with the speed.
## With --shots=DIR (a rendering run, not --headless) one picture of each model at 60 km/h from behind and to one side.
const SPEEDS := [30.0, 60.0, 100.0]
const MODELS := [2, 4, 6, 9, 11, 14]   # stern_g, sakura_t, van, taxi, bus_mini (lamp not found by colour), ambulance
const FRAMES := 45
var traffic: Node3D
var cam: Camera3D
var t := 0.0
var fails := 0
var case_i := 0
var frame := 0
var shots := ""
var errs := []        # this case's errors, m
var report := []
var by_speed := {}    # speed -> worst error over the models
var shot_n := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("LAMPS   %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--shots="): shots = a.trim_prefix("--shots=")
	if not ClassDB.class_exists(&"CityTraffic"):
		print("LAMPS ERROR the native module is not built"); print("RESULT FAIL"); quit(1); return
	if shots != "": DirAccess.make_dir_recursive_absolute(shots)
	cam = Camera3D.new(); cam.position = Vector3(0, 3, -10); cam.fov = 60.0; root.add_child(cam); cam.current = true
	traffic = ClassDB.instantiate(&"CityTraffic")
	traffic.set(&"max_cars", 0); traffic.set(&"parked", false); traffic.set(&"cyclists", 0); traffic.set(&"buses", false)
	root.add_child(traffic)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-35, 150, 0); root.add_child(sun)
	var we := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.32, 0.36, 0.42)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.45, 0.45, 0.5); we.environment = env; root.add_child(we)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 4000); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.16, 0.16, 0.17); fl.material_override = fm; fl.position = Vector3(0, -0.01, 1800); root.add_child(fl)

func _start(i: int) -> void:
	var m: int = MODELS[i / SPEEDS.size()]
	var kmh: float = SPEEDS[i % SPEEDS.size()]
	traffic.call(&"set_test_car", { "model": m, "at": Vector3(0, 0, 0), "yaw": 0.0, "speed": kmh / 3.6, "brake": true })
	errs = []; frame = 0

func _process(delta: float) -> bool:
	t += delta
	if t < 1.0: return false
	if case_i == 0 and frame == 0 and errs.is_empty() and t < 1.05: _start(0)
	var d: Dictionary = traffic.call(&"drawn_rows", 900000)
	if bool(d.get("car_ok", false)) and int(d.get("model", -1)) == int(MODELS[case_i / SPEEDS.size()]):
		var ct: Transform3D = d.car
		var f := ct.basis.z.normalized()
		# behind and to its left, as somebody standing at the kerb sees a car brake past him
		cam.look_at_from_position(ct.origin - f * 5.0 + Vector3(f.z, 0, -f.x) * 1.6 + Vector3(0, 1.5, 0), ct.origin - f * 1.0 + Vector3(0, 0.7, 0), Vector3.UP)
		if bool(d.get("lamp_ok", false)) and d.has("tail_model_l") and frame > 5:
			var el := (d.tail_model_l as Vector3).distance_to(d.tail_glow_l); var er := (d.tail_model_r as Vector3).distance_to(d.tail_glow_r)
			errs.append(maxf(el, er))
			if frame == 6:   # (one line a case: which way it is off, in the car's own frame)
				var off: Vector3 = ct.basis.inverse() * ((d.tail_glow_l as Vector3) - (d.tail_model_l as Vector3))
				report.append("model %d %3.0f km/h: the glow %.2f m %s, %.2f m %s, %.2f m %s of the lamp" % [MODELS[case_i / SPEEDS.size()], SPEEDS[case_i % SPEEDS.size()],
					absf(off.z), "behind" if off.z < 0 else "ahead", absf(off.y), "under" if off.y < 0 else "over", absf(off.x), "out" if off.x > 0 else "in"])
		if shots != "" and frame == 20 and SPEEDS[case_i % SPEEDS.size()] == 60.0:
			root.get_texture().get_image().save_png("%s/lamps_%02d_model%d.png" % [shots, shot_n, MODELS[case_i / SPEEDS.size()]]); shot_n += 1
		frame += 1
	if frame >= FRAMES:
		var kmh: float = SPEEDS[case_i % SPEEDS.size()]
		var worst := 0.0; var mean := 0.0
		for e in errs: worst = maxf(worst, e); mean += e
		mean = mean / maxf(errs.size(), 1)
		print("LAMPS model %d at %3.0f km/h: glow to lamp mean %.3f m, worst %.3f m over %d frames" % [MODELS[case_i / SPEEDS.size()], kmh, mean, worst, errs.size()])
		if errs.is_empty(): fails += 1; print("LAMPS   FAIL: nothing was drawn for it")
		by_speed[kmh] = maxf(float(by_speed.get(kmh, 0.0)), worst)
		case_i += 1
		if case_i >= MODELS.size() * SPEEDS.size():
			_finish(); return true
		_start(case_i)
	return false

func _finish() -> void:
	traffic.call(&"set_test_car", {})
	for l in report: print("LAMPS ", l)
	for kmh in SPEEDS: _check(float(by_speed.get(kmh, 9.0)) <= 0.06, "at %.0f km/h the red glow is on the model's own tail lamp: worst %.2f m (0.06 at most)" % [kmh, float(by_speed.get(kmh, 9.0))])
	_check(float(by_speed.get(100.0, 9.0)) - float(by_speed.get(30.0, 0.0)) <= 0.02, "the error does not grow with the speed (30 km/h %.3f m, 100 km/h %.3f m)" % [float(by_speed.get(30.0, 0.0)), float(by_speed.get(100.0, 9.0))])
	print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	quit(0 if fails == 0 else 1)
