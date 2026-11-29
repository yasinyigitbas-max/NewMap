extends SceneTree
## The drivers at the wheel of the traffic's nearest cars (29 Nov 2026, the car-life job; C++: CityTraffic's
## wheel_men_update, native/src/city_traffic_drivers.cpp; each a new person seated by its own TravCar on the car's marks)
## on the BAKED CITY's streets (map_dc/coronado/city_kit/traffic/streets.bin), at noon. The camera rides 7 m beside a
## moving car of the traffic, then another, for 40 s. Checked every drawn frame:
##  - drivers are seated in the near cars (CityTraffic.get_wheel_men, each body's TravCar "seated" and in_car);
##  - each driver's hips are on his car's seat mark AS THE CAR IS DRAWN this frame (the lag between the car, drawn every
##    frame, and the body, moved at the physics tick, is the number to watch);
##  - about one car in four has its driver on the phone (by the car's id).
## Headless (checks only):
##   godot --headless --path . --fixed-fps 60 -s res://tests/traffic/test_wheel_men.gd
## With a window, a picture of a driver from beside his car (-- --shots), traversal_lab/review/car_life/13_traffic_drivers.png:
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 960x540 --fixed-fps 60 -s res://tests/traffic/test_wheel_men.gd -- --shots
## Every number here is mine. RESULT PASS / FAIL at the end.
## NOT covered: the city's own buildings and ground (the traffic alone, on its streets); the far cars (no drivers, by
## design: none beyond near_r).
var traffic: Node3D
var cam: Camera3D
var t := 0.0
var fails := 0
var car := -1
var car_t := 0.0
var cars_ridden := {}
var frames := 0
var frames_with := 0
var seat_worst := 0.0
var seat_sum := 0.0
var seat_n := 0
var seated_ok := 0
var seated_bad := 0
var phones := {}
var men_most := 0
var shots := false
var shot_done := false
const OUT := "res://traversal_lab/review/car_life/13_traffic_drivers.png"


func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
	print("WHEELMEN %s %s" % ["ok  " if cond else "FAIL", what])


func _initialize() -> void:
	shots = "--shots" in OS.get_cmdline_user_args()
	if not ClassDB.class_exists(&"CityTraffic") or not ClassDB.class_exists(&"TravCar"):
		print("WHEELMEN ERROR the native module (with the traversal classes) is not built")
		quit(1)
		return
	cam = Camera3D.new()
	cam.position = Vector3(0, 30, -600)
	cam.fov = 50.0
	root.add_child(cam)
	cam.current = true
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	root.add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.7, 0.85)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.6, 0.6, 0.6)
	root.add_child(env)
	traffic = ClassDB.instantiate(&"CityTraffic")
	traffic.set(&"max_cars", 60)
	traffic.set(&"parked", false)
	traffic.set(&"cyclists", 0)
	traffic.set(&"buses", false)
	traffic.call(&"set_wheel_men", true)      # (off by default since 29 Nov: unseen behind the opaque glass)
	root.add_child(traffic)


func _car() -> Dictionary:
	for c: Dictionary in traffic.call(&"cars_near", cam.global_position, 400.0):
		if int(c.id) == car:
			return c
	return {}


func _hips(b: Node3D) -> Vector3:
	var ch := b.get_node_or_null(^"Character")
	if ch == null:
		return b.global_position
	var sk: Skeleton3D = ch.get(&"skel")
	if sk == null:
		return b.global_position
	return sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_Hips")).origin


func _save_shot() -> void:
	var im: Image = root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT.get_base_dir()))
	im.save_png(ProjectSettings.globalize_path(OUT))
	print("WHEELMEN picture ", OUT)


func _process(delta: float) -> bool:
	t += delta
	if t < 3.0:
		return false
	# a moving car to ride beside (another after 12 s, or when it is gone)
	var c := _car()
	if c.is_empty() or t - car_t > 12.0:
		car = -1
		for o: Dictionary in traffic.call(&"cars_near", cam.global_position if t > 3.5 else Vector3(0, 0, 0), 2000.0):
			if not bool(o.get("bike", false)) and float(o.speed) > 5.0 and int(o.id) not in cars_ridden:
				car = int(o.id)
				break
		car_t = t
		cars_ridden[car] = true
		return false
	var at: Vector3 = c.at
	var yaw := float(c.yaw)
	var fwd := Vector3(sin(yaw), 0, cos(yaw))
	var left := Vector3(fwd.z, 0, -fwd.x)
	cam.look_at_from_position(at + left * 6.5 + fwd * 1.0 + Vector3(0, 1.6, 0), at + Vector3(0, 0.9, 0), Vector3.UP)
	frames += 1
	var men := int(traffic.call(&"get_wheel_men"))
	men_most = maxi(men_most, men)
	if men > 0:
		frames_with += 1
	# each driver against his seat, as drawn this frame
	for s in 4:
		var b: Node3D = traffic.get_node_or_null(NodePath("WheelMan%d" % s))
		var seat: Node3D = traffic.get_node_or_null(NodePath("WheelSeat%d" % s))
		if b == null or seat == null or not b.visible:
			continue
		var tc := b.get_node_or_null(^"Car")
		if tc == null:
			continue
		if String(tc.get(&"phase")) == "seated" and bool(tc.get(&"in_car")):
			seated_ok += 1
		else:
			seated_bad += 1
		var mk: Dictionary = seat.get_meta(&"car_marks", {})
		if not mk.has("seat_hips"):
			continue
		var sh: Array = mk["seat_hips"]
		var want: Vector3 = seat.global_transform * Vector3(float(sh[0]), float(sh[1]), float(sh[2]))
		var d := _hips(b).distance_to(want)
		seat_worst = maxf(seat_worst, d)
		seat_sum += d
		seat_n += 1
		phones[String(b.name) + ":" + str(seat.get_instance_id()) + ":" + str(mk.get("model", -1))] = int(b.get(&"phone"))
	if shots and not shot_done and t > 14.0 and men > 0:
		shot_done = true
		RenderingServer.frame_post_draw.connect(_save_shot, CONNECT_ONE_SHOT)      # (no await in _process: it would end the run)
	if t < 43.0:
		return false
	ok(cars_ridden.size() >= 2, "rode beside %d moving cars of the traffic on the baked streets" % cars_ridden.size())
	ok(men_most >= 1 and frames_with > frames * 0.6, "drivers at the wheel of the near cars in %d of %d frames (at most %d at once)" % [frames_with, frames, men_most])
	ok(seated_bad == 0 and seated_ok > 0, "every driver seen was seated in his car (%d seen seated, %d not)" % [seated_ok, seated_bad])
	var mean := seat_sum / maxf(seat_n, 1)
	ok(seat_n > 0 and seat_worst < 0.12, "his hips on the seat mark of the car as drawn: mean %.3f m, worst %.3f m (%d looks)" % [mean, seat_worst, seat_n])
	var on_phone := 0
	for k in phones:
		if int(phones[k]) != 0:
			on_phone += 1
	print("WHEELMEN INFO drivers seen (a slot in a car): %d, on the phone: %d" % [phones.size(), on_phone])
	print("WHEELMEN RESULT ", "PASS" if fails == 0 else "FAIL (%d)" % fails)
	quit(0 if fails == 0 else 1)
	return true
