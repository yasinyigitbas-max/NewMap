extends SceneTree
## The car-life flows in the GAME (29 Nov 2026): the new character (CityPlayer with set_traversal) and a real CityCar
## (its cut doors, its marks from vehicles/car_marks.json), through CityCar::enter / leave / hijack, the code path the
## HUD's GET IN / GET OUT / TAKE CAR use. C++: native/src/city_car_door.cpp (DR_TRAV_*), native/traversal/src/trav_car.*.
## Headless (checks only):
##   godot --headless --path . --fixed-fps 60 -s res://tests/game/test_car_life.gd
## With a window it also saves a strip of frames per flow to traversal_lab/review/car_life/ (-- --shots):
##   xvfb-run -a godot --path . --rendering-method mobile --resolution 960x540 --fixed-fps 60 -s res://tests/game/test_car_life.gd -- --shots
## Every number here (how near, how long) is mine; RESULT PASS / FAIL at the end.
## NOT covered: the HUD's own button (CityHud::use_do is the same calls) and the traffic's take_car (needs the baked
## city's streets): the hijacked car here is a CityCar set down by the test, as take_car sets one down.

var player: CharacterBody3D
var cam: Camera3D
var fails := 0
var shots := false
var strip: Array = []
var strip_t := 0.0
var flow := ""
var follow: Node3D = null
const OUT_DIR := "res://traversal_lab/review/car_life"


func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
	print("CARLIFE %s %s" % ["ok  " if cond else "FAIL", what])


func _initialize() -> void:
	shots = "--shots" in OS.get_cmdline_user_args()
	_run.call_deferred()


func tick(n := 1) -> void:
	for i in n:
		await physics_frame
		_camera()
		if shots and flow != "":
			strip_t += 1.0 / 60.0
			if strip_t >= 0.9 and strip.size() < 15:
				strip_t = 0.0
				await RenderingServer.frame_post_draw
				strip.append(root.get_texture().get_image())


func _camera() -> void:
	if flow == "" and follow != null:
		return
	var at: Vector3 = follow.global_position if follow else player.global_position
	var b: Node3D = player.call(&"get_traversal_body")
	if b and not follow:
		at = b.global_position
	if shots:
		for c: Camera3D in root.find_children("*", "Camera3D", true, false):
			if c != cam:
				c.current = false
	cam.current = true
	cam.look_at_from_position(at + Vector3(3.4, 2.0, 2.6), at + Vector3(0, 0.8, 0), Vector3.UP)


func begin(name: String, watch: Node3D = null) -> void:
	flow = name
	strip = []
	strip_t = 1.0
	follow = watch
	print("CARLIFE --- ", name)


func end_flow() -> void:
	if shots and strip.size() > 1:
		var w := 320
		var h := 180
		var pic := Image.create(w * mini(strip.size(), 5), h * (1 + (strip.size() - 1) / 5), false, Image.FORMAT_RGB8)
		for k in strip.size():
			var im: Image = strip[k]
			im.convert(Image.FORMAT_RGB8)
			im.resize(w, h)
			pic.blit_rect(im, Rect2i(0, 0, w, h), Vector2i((k % 5) * w, (k / 5) * h))
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
		pic.save_png("%s/%s.png" % [OUT_DIR, flow])
		print("CARLIFE picture %s/%s.png (%d frames, 0.9 s apart)" % [OUT_DIR, flow, strip.size()])
	flow = ""
	follow = null


func until(cond: Callable, most: float) -> bool:
	for i in int(most * 60.0):
		if cond.call():
			return true
		await tick()
	return cond.call()


func key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = down
	Input.parse_input_event(e)


func car_at(model: int, at: Vector3, paint: Color) -> RigidBody3D:
	var c: RigidBody3D = ClassDB.instantiate(&"CityCar")
	root.add_child(c)
	c.call(&"become", model, 0, paint)
	c.global_position = at
	return c


func tcar() -> Node:
	return player.call(&"get_trav_car")


func hips_off_seat(c: Node3D, side: int) -> float:
	var b: Node3D = player.call(&"get_traversal_body")
	var sk: Skeleton3D = b.get_node("Character").get(&"skel")
	var hips: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_Hips")).origin
	var a: Array = (c.get_meta(&"car_marks") as Dictionary)["seat_hips" if side == 0 else "seat_hips_p"]
	return hips.distance_to(c.global_transform * Vector3(float(a[0]), float(a[1]), float(a[2])))


## a close look at the broken driver's window (the door's GLASS_OUT shader), from outside it
func window_picture(c: Node3D) -> void:
	var mk: Dictionary = c.get_meta(&"car_marks")
	var wa: Array = mk["window"]
	var w: Vector3 = c.global_transform * Vector3(float(wa[0]), float(wa[1]), float(wa[2]))
	var side := c.global_transform.basis.x
	var keep := follow
	follow = c
	for k in 3:
		for cm: Camera3D in root.find_children("*", "Camera3D", true, false):
			if cm != cam:
				cm.current = false
		cam.current = true
		cam.look_at_from_position(w + side * 1.5 + Vector3(0, 0.25, 0) + c.global_transform.basis.z * 0.5, w, Vector3.UP)
		await process_frame
	await RenderingServer.frame_post_draw
	var im: Image = root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	im.save_png("%s/09_broken_window_close.png" % OUT_DIR)
	print("CARLIFE picture %s/09_broken_window_close.png" % OUT_DIR)
	follow = keep


func get_out() -> bool:
	return await until(func() -> bool: return int(player.get_meta(&"_car").call(&"get_entry_state")) == 0, 20.0)


func _run() -> void:
	var fl := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(400, 2, 400)
	cs.shape = sh
	fl.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = sh.size
	mi.mesh = bm
	fl.add_child(mi)
	fl.position = Vector3(0, -1, 0)
	root.add_child(fl)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 140, 0)
	root.add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.7, 0.88)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.6, 0.6, 0.62)
	root.add_child(env)
	cam = Camera3D.new()
	root.add_child(cam)
	var car := car_at(2, Vector3.ZERO, Color(0.55, 0.12, 0.1))      # stern_g (its wheel found in its mesh)
	player = ClassDB.instantiate(&"CityPlayer")
	player.position = Vector3(2.4, 0.05, -1.0)
	root.add_child(player)
	await tick(20)
	player.call(&"set_traversal", true)
	await tick(30)
	ok(bool(player.call(&"get_traversal")) and tcar() != null, "the new character, with its TravCar")
	ok(car.has_meta(&"car_marks"), "the car carries its marks (vehicles/car_marks.json, stern_g)")
	player.set_meta(&"_car", car)

	# 1. in by the driver's door, the wheel his
	begin("01_get_in", null)
	ok(bool(car.call(&"enter", player)), "1 GET IN asked")
	var door_most := {"v": 0.0}      # (a lambda keeps its own copy of a plain number)
	var seated := await until(func() -> bool:
		door_most["v"] = maxf(float(door_most["v"]), float(car.call(&"get_door")))
		return bool(car.call(&"is_seated")), 25.0)
	ok(seated and bool(car.call(&"get_player")) and float(door_most["v"]) > 0.4, "1 seated, the wheel his (the door opened to %.2f)" % float(door_most["v"]))
	await tick(30)
	ok(float(car.call(&"get_door")) < 0.02, "1 the door shut")
	ok(hips_off_seat(car, 0) < 0.10, "1 his hips %.3f m from the seat mark" % hips_off_seat(car, 0))
	end_flow()

	# 2. steering (the keys: A left, D right) and looking back reversing (S held at a standstill)
	begin("02_steer_and_look_back", car)
	key(KEY_A, true)
	await tick(40)
	var st_l := float(tcar().get(&"steer"))
	key(KEY_A, false)
	key(KEY_D, true)
	await tick(40)
	var st_r := float(tcar().get(&"steer"))
	key(KEY_D, false)
	ok(st_l < -0.9 and st_r > 0.9, "2 the steering reaches his hands (A: %.2f, D: %.2f; + = right)" % [st_l, st_r])
	key(KEY_S, true)
	var looked := await until(func() -> bool: return bool(tcar().get(&"reversing")) and float(tcar().get(&"look_w")) > 0.9, 6.0)
	key(KEY_S, false)
	ok(looked, "2 reversing: he looks back over his right shoulder")
	await tick(60)
	end_flow()

	# 3. a crash: the hit reaction at the wheel
	begin("03_crash", car)
	car.call(&"hit", Vector3(0, 0, -9.0))
	await tick(5)
	ok(String(tcar().get(&"last")) == "crash", "3 a crash (9 m/s): the hit plays at the wheel")
	await tick(120)
	ok(bool(car.call(&"is_seated")), "3 still at the wheel after it")
	end_flow()

	# 3b. bracing before a crash: driven at a wall at 10 m/s; the car sees it coming (CityCar::brace_ahead), he braces, then the hit
	begin("03b_brace_before_crash", car)
	var wall := StaticBody3D.new()
	var wcs := CollisionShape3D.new()
	var wsh := BoxShape3D.new()
	wsh.size = Vector3(6, 2.4, 0.6)
	wcs.shape = wsh
	wall.add_child(wcs)
	var wmi := MeshInstance3D.new()
	var wbm := BoxMesh.new()
	wbm.size = wsh.size
	wmi.mesh = wbm
	wall.add_child(wmi)
	root.add_child(wall)
	wall.global_transform = car.global_transform * Transform3D(Basis(), Vector3(0, 1.2, 14.0))
	var b0 := int(car.call(&"get_braces"))
	ok(b0 == 0, "3b no brace before, with nothing ahead (%d)" % b0)
	var seq := {"brace_at": -1.0, "crash_at": -1.0, "t": 0.0, "p0": int(tcar().get(&"plays"))}
	await until(func() -> bool:
		seq["t"] = float(seq["t"]) + 1.0 / 60.0
		if float(seq["crash_at"]) < 0.0:
			car.linear_velocity = car.global_transform.basis.z * minf(10.0, float(seq["t"]) * 25.0)      # (eased up: a jump in speed reads as a knock)
		var lst := String(tcar().get(&"last"))
		if lst == "brace" and float(seq["brace_at"]) < 0.0:
			seq["brace_at"] = seq["t"]
		if lst == "crash" and float(seq["crash_at"]) < 0.0 and int(tcar().get(&"plays")) > int(seq["p0"]):
			seq["crash_at"] = seq["t"]
		return float(seq["crash_at"]) >= 0.0, 4.0)
	ok(int(car.call(&"get_braces")) > b0 and float(seq["brace_at"]) >= 0.0, "3b he braced before the wall (at %.2f s)" % float(seq["brace_at"]))
	ok(float(seq["crash_at"]) > float(seq["brace_at"]) + 0.2, "3b then the crash hit him (at %.2f s, %.2f s after the brace)" % [float(seq["crash_at"]), float(seq["crash_at"]) - float(seq["brace_at"])])
	await tick(150)
	wall.queue_free()
	car.linear_velocity = Vector3.ZERO
	car.angular_velocity = Vector3.ZERO
	car.global_transform = Transform3D.IDENTITY
	await tick(30)
	ok(bool(car.call(&"is_seated")), "3b still at the wheel after it")
	end_flow()

	# 4. the phone at the wheel (the game's phone: CityHud sets it on the player)
	begin("04_phone_at_wheel", car)
	player.call(&"set_phone", 1)
	await tick(60)
	var chr: Node = (player.call(&"get_traversal_body") as Node).get_node("Character")
	ok(float(chr.get(&"_phone_w")) > 0.9 and float(tcar().get(&"hands_w")) < 0.05, "4 texting at the wheel, hands off it")
	player.call(&"set_phone", 2)
	await tick(60)
	ok(float(chr.get(&"_phone_w")) > 0.9 and float(chr.get(&"_phone_kind")) > 0.9, "4 on a call at the wheel")
	player.call(&"set_phone", 0)
	await tick(40)
	end_flow()

	# 5. out, calmly
	begin("05_get_out_calm", null)
	car.linear_velocity = Vector3.ZERO
	ok(bool(car.call(&"leave")), "5 GET OUT asked (standing)")
	ok(String(tcar().get(&"last")) == "exit_calm", "5 calmly")
	ok(await get_out(), "5 out, on foot")
	var l: Vector3 = car.global_transform.affine_inverse() * player.global_position
	await tick(30)
	ok(player.visible and l.x > 0.8, "5 standing by the driver's door (car frame x %.2f)" % l.x)
	end_flow()

	# 5b. in by the passenger's door (he stands on the car's right): the door, in, across to the wheel, the wheel his
	begin("05b_passenger_door_shuffle", null)
	player.call(&"stand_at", car.global_transform * Vector3(-2.2, 0.05, -0.6), 0.0)
	await tick(20)
	ok(bool(car.call(&"enter", player)), "5b GET IN asked from the car's right")
	ok(int(tcar().get(&"side")) == 1, "5b by the passenger's door")
	var seen := {"shuffle": false, "rdoor": 0.0}
	var sat := await until(func() -> bool:
		if String(tcar().get(&"phase")) == "shuffle":
			seen["shuffle"] = true
		seen["rdoor"] = maxf(float(seen["rdoor"]), float(car.call(&"get_door_right")))
		return bool(car.call(&"is_seated")) and bool(car.call(&"get_player")), 25.0)
	ok(sat and bool(seen["shuffle"]) and float(seen["rdoor"]) > 0.4, "5b in, across to the wheel (the passenger's door opened to %.2f), the wheel his" % float(seen["rdoor"]))
	await tick(30)
	ok(int(tcar().get(&"side")) == 0 and hips_off_seat(car, 0) < 0.10, "5b his hips %.3f m from the driver's seat mark" % hips_off_seat(car, 0))
	ok(float(car.call(&"get_door_right")) < 0.02, "5b the passenger's door shut")
	end_flow()
	car.call(&"leave")
	await get_out()

	# 6. out in a hurry (still rolling) and 7. diving out of a moving car
	for k in 2:
		player.call(&"stand_at", car.global_transform * Vector3(2.2, 0.05, -0.8), 0.0)
		await tick(20)
		car.call(&"enter", player)
		await until(func() -> bool: return bool(car.call(&"is_seated")), 25.0)
		begin("06_get_out_hurry" if k == 0 else "07_dive_out", null if k == 0 else car)
		var fwd := car.global_transform.basis.z
		car.linear_velocity = fwd * (1.6 if k == 0 else 8.0)
		await tick(2)
		ok(bool(car.call(&"leave")), "%d GET OUT asked at %.1f m/s" % [6 + k, car.linear_velocity.length()])
		ok(String(tcar().get(&"last")) == ("exit_hurry" if k == 0 else "exit_dive"), "%d %s" % [6 + k, "in a hurry" if k == 0 else "a dive"])
		if k == 1:
			follow = null
		ok(await get_out(), "%d out, on foot" % (6 + k))
		await tick(60)
		var b: CharacterBody3D = player.call(&"get_traversal_body")
		ok(absf(b.global_position.y) < 0.1 and int(b.get(&"state")) == 0, "%d on the ground a second later" % (6 + k))
		end_flow()
		car.linear_velocity = Vector3.ZERO
		car.angular_velocity = Vector3.ZERO
		await tick(60)

	# 8. a parked car: no key, he hotwires it; 9. a locked one: the elbow through the window first
	for k in 2:
		var pc := car_at(0 if k == 0 else 5, Vector3(12.0 * (k + 1), 0.0, 0.0), Color(0.2, 0.3, 0.5))
		await tick(10)
		pc.set_meta(&"parked_take", true)
		pc.call(&"set_locked", k == 1)
		player.call(&"stand_at", pc.global_transform * Vector3(2.0, 0.05, -0.5), 0.0)
		await tick(20)
		player.set_meta(&"_car", pc)
		begin("08_hotwire" if k == 0 else "09_break_window_hotwire", null)
		ok(bool(pc.call(&"enter", player)), "%d GET IN a %s parked car" % [8 + k, "locked" if k == 1 else "plain"])
		var hot := await until(func() -> bool: return String(tcar().get(&"phase")) == "hotwire", 30.0)
		ok(hot and not bool(pc.call(&"get_player")), "%d hotwiring, the wheel not his yet" % (8 + k))
		ok(await until(func() -> bool: return bool(pc.call(&"is_seated")) and bool(pc.call(&"get_player")), 8.0), "%d the engine runs, the wheel his" % (8 + k))
		if k == 1:
			ok(int(pc.call(&"get_windows_broken")) == 1, "9 the driver's window broke")
			var holed := 0
			for dmi: MeshInstance3D in pc.find_children("*", "MeshInstance3D", false, false):
				if dmi.mesh == null or dmi.mesh.get_surface_count() != 2:
					continue
				var sm := dmi.get_surface_override_material(1) as ShaderMaterial
				if sm and sm.get_shader_parameter(&"glass_gone") != null and float(sm.get_shader_parameter(&"glass_gone")) > 0.5 and (sm.get_shader_parameter(&"glass_hi") as Vector3).y > (sm.get_shader_parameter(&"glass_lo") as Vector3).y:
					holed += 1
			ok(holed == 1, "9 it is drawn broken: one door's pane (its glass surface) set gone, its box set (%d)" % holed)
			if shots:
				await window_picture(pc)
		end_flow()
		pc.call(&"leave")
		await get_out()

	# 10. hijack by hand, a passenger; 11. at gunpoint, a passenger (the pistol in his hand)
	for k in 2:
		var hc := car_at(2, Vector3(0.0, 0.0, 14.0 * (k + 1)), Color(0.8, 0.8, 0.78))
		await tick(10)
		player.call(&"stand_at", hc.global_transform * Vector3(2.6, 0.05, -1.4), 0.0)
		player.set_meta(&"_car", hc)
		if k == 1:
			key(KEY_4, true)
			await tick(3)
			key(KEY_4, false)
		await tick(40)
		begin("10_hijack_pull" if k == 0 else "11_hijack_gunpoint", null)
		ok(bool(hc.call(&"hijack_node", player, "pull" if k == 0 else "gun", false, true)), "%d TAKE CAR (%s, a passenger)" % [10 + k, "by hand" if k == 0 else "at gunpoint"])
		var drv: Node = hc.call(&"get_occupant", 0)
		var pas: Node = hc.call(&"get_occupant", 1)
		ok(drv != null and pas != null, "%d a driver and a passenger are in it (new people)" % (10 + k))
		var dseen := {}
		var pseen := {}
		var aimed := {"yes": false}
		var hold: Node = (player.call(&"get_traversal_body") as Node).get_node_or_null(^"Hold")
		var done := await until(func() -> bool:
			if drv:
				dseen[String(drv.get_node("Car").get(&"phase"))] = true
			if pas:
				pseen[String(pas.get_node("Car").get(&"phase"))] = true
			if hold and bool(hold.get(&"aiming")):
				aimed["yes"] = true
			return bool(hc.call(&"is_seated")), 40.0)
		ok(done, "%d he ends at the wheel" % (10 + k))
		if k == 0:
			ok(dseen.has("pulled") and dseen.has("getup"), "10 the driver pulled out and up (%s)" % str(dseen.keys()))
			ok(pseen.has("out"), "10 the passenger out by his own door (%s)" % str(pseen.keys()))
		else:
			ok(bool(aimed["yes"]), "11 he aimed through the window")
			ok(dseen.has("exit_hands_up"), "11 the driver out with his hands up (%s)" % str(dseen.keys()))
			ok(pseen.has("exit_hands_up"), "11 the passenger too (%s)" % str(pseen.keys()))
		await tick(120)
		end_flow()
		hc.call(&"leave")
		await get_out()
		if k == 1:
			key(KEY_0, true)
			await tick(3)
			key(KEY_0, false)

	# 11c. TAKE CAR from the passenger's side (29 Nov, Yasin: "he should be able to get in and take the car from either door,
	# which ever is nearer"): by hand with a passenger (the passenger pulled out of his door, the driver out of his own in a
	# hurry), and by hand with nobody on that seat (the driver out of his own door); then in by that door, across to the wheel
	for k in 3:
		var rc := car_at(2, Vector3(30.0, 0.0, 14.0 * (k + 1)), Color(0.6, 0.3, 0.2))
		await tick(10)
		player.call(&"stand_at", rc.global_transform * Vector3(-2.6, 0.05, -1.4), 0.0)
		player.set_meta(&"_car", rc)
		if k == 2:
			key(KEY_4, true)
			await tick(3)
			key(KEY_4, false)
		await tick(40)
		begin(["11c_take_from_passenger_side", "11c_take_from_passenger_side_no_passenger", "11c_take_from_passenger_side_gunpoint"][k], null)
		ok(bool(rc.call(&"hijack_node", player, "gun" if k == 2 else "pull", false, k != 1)), "11c TAKE CAR from the car's right, %s" % ["by hand, a passenger", "by hand, no passenger", "at gunpoint, a passenger"][k])
		ok(int(tcar().get(&"side")) == 1, "11c by the passenger's door")
		var rd: Node = rc.call(&"get_occupant", 0)
		var rp: Node = rc.call(&"get_occupant", 1)
		var rdseen := {}
		var rpseen := {}
		var rme := {}
		var rdone := await until(func() -> bool:
			if rd:
				rdseen[String(rd.get_node("Car").get(&"phase"))] = true
			if rp:
				rpseen[String(rp.get_node("Car").get(&"phase"))] = true
			rme[String(tcar().get(&"phase"))] = true
			return bool(rc.call(&"is_seated")), 40.0)
		ok(rdone and int(tcar().get(&"side")) == 0 and rme.has("shuffle"), "11c he ends at the wheel, across from the passenger's door (%s)" % str(rme.keys()))
		if k < 2:
			ok(rdseen.has("out") and not rdseen.has("pulled"), "11c the driver out by his own door in a hurry (%s)" % str(rdseen.keys()))
		else:
			ok(rdseen.has("exit_hands_up") and rpseen.has("exit_hands_up"), "11c both out by their own doors, hands up (%s / %s)" % [str(rdseen.keys()), str(rpseen.keys())])
		if k == 0:
			ok(rpseen.has("pulled"), "11c the passenger pulled out of his door (%s)" % str(rpseen.keys()))
		if k == 1:
			ok(not rme.has("pull"), "11c nobody to pull: no pull played (%s)" % str(rme.keys()))
		end_flow()
		rc.call(&"leave")
		await get_out()
		if k == 2:
			key(KEY_0, true)
			await tick(3)
			key(KEY_0, false)

	# 11a. GET IN only beside the car (29 Nov, Yasin: "he should only be able to use get in animation when very near ... just
	# like in the gta games"): from 35 m it is refused, nobody walks; from beside it he gets in
	var far_car := car_at(2, Vector3(-40.0, 0.0, 60.0), Color(0.4, 0.4, 0.45))
	await tick(10)
	player.call(&"stand_at", far_car.global_transform * Vector3(2.0, 0.05, -35.0), 0.0)
	player.set_meta(&"_car", far_car)
	await tick(30)
	begin("11a_get_in_only_beside", null)
	ok(not bool(far_car.call(&"enter", player)) and String(tcar().get(&"last")) == "too_far" and int(far_car.call(&"get_entry_state")) == 0, "11a GET IN from %.0f m away: refused, nobody walks" % player.global_position.distance_to(far_car.global_position))
	ok(not bool(far_car.call(&"hijack_node", player, "pull", false, true)) and far_car.call(&"get_occupant", 0) == null, "11a TAKE CAR from there: refused, nobody left in it")
	player.call(&"stand_at", far_car.global_transform * Vector3(2.2, 0.05, -0.6), 0.0)
	await tick(30)
	ok(bool(far_car.call(&"enter", player)), "11a GET IN from beside it (%.1f m from its side)" % (absf((far_car.global_transform.affine_inverse() * player.global_position).x) - float((far_car.get_meta(&"car_marks") as Dictionary)["half_w"])))
	ok(await until(func() -> bool: return bool(far_car.call(&"is_seated")), 25.0), "11a seated")
	end_flow()
	far_car.call(&"leave")
	await get_out()

	# 11b. the hijack's people join the crowd: with a crowd in the world (CityCrowd), the pulled-out driver and the passenger,
	# once out and running, are handed to it (a walker each, running on as a robbed driver) and their bodies put away
	var crowd: Node3D = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 30)
	crowd.set(&"hour", 12.5)
	root.add_child(crowd)
	await tick(30)
	var jc := car_at(2, Vector3(0.0, 0.0, 44.0), Color(0.3, 0.5, 0.3))
	await tick(10)
	player.call(&"stand_at", jc.global_transform * Vector3(2.6, 0.05, -1.4), 0.0)
	player.set_meta(&"_car", jc)
	await tick(30)
	begin("11b_hijack_people_join_crowd", null)
	var j0 := int((crowd.call(&"stats") as Dictionary).get("hijacked_joined", -1))
	ok(bool(jc.call(&"hijack_node", player, "pull", false, true)), "11b TAKE CAR (by hand, a passenger), a crowd in the world")
	var joined := await until(func() -> bool: return int(jc.call(&"get_occ_joined")) >= 2, 40.0)
	var st: Dictionary = crowd.call(&"stats")
	ok(joined and jc.call(&"get_occupant", 0) == null and jc.call(&"get_occupant", 1) == null, "11b both handed to the crowd, their bodies put away (%d)" % int(jc.call(&"get_occ_joined")))
	ok(int(st.get("hijacked_joined", -1)) - j0 == 2, "11b the crowd took them in (hijacked_joined %d)" % (int(st.get("hijacked_joined", -1)) - j0))
	await until(func() -> bool: return bool(jc.call(&"is_seated")), 30.0)
	end_flow()
	jc.call(&"leave")
	await get_out()
	crowd.queue_free()
	await tick(5)

	# 12. does he fit in every car? (29 Nov, Yasin: "his head poked out of the roof and feet were visible under"): seated in
	# each car with cut doors, his final drawn pose against the car's own marks: the top of his head under the roof
	# mark, his ankles and toes over the floor mark (the seat fit: TravSeatFit in trav_car.cpp)
	var ids := ["stern_e", "volt_s", "stern_g", "volt_x", "sakura_t", "sakura", "van", "fiamma_r", "fiamma_gt", "taxi",
			"bus_city", "bus_mini", "police_e", "police_x", "ambulance", "utility", "tow", "flatbed", "van_custom"]
	var b: CharacterBody3D = player.call(&"get_traversal_body")
	var sk: Skeleton3D = b.get_node("Character").get(&"skel")
	var drawn := {}
	sk.skeleton_updated.connect(func() -> void:
		for n in ["Head", "LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase", "Hips", "LeftHand", "RightHand", "LeftHandMiddle1", "RightHandMiddle1"]:
			drawn[n] = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_" + n)).origin)
	var pics: Array = []
	for m in ids.size():
		var fc := car_at(m, Vector3(-30.0, 0.0, 0.0), Color(0.75, 0.75, 0.72))
		await tick(5)
		if not fc.has_meta(&"car_marks"):
			fc.queue_free()
			continue
		var mk: Dictionary = fc.get_meta(&"car_marks")
		tcar().call(&"leave_car")
		await tick(3)
		tcar().call(&"sit_in", fc, 0)
		await tick(45)
		var roof := (fc.global_transform * Vector3(0, float(mk["roof"]), 0)).y
		var floor_y := (fc.global_transform * Vector3(0, float(mk["floor"]), 0)).y
		var head_top: float = (drawn["Head"] as Vector3).y + 0.23
		var low := minf(minf((drawn["LeftFoot"] as Vector3).y, (drawn["RightFoot"] as Vector3).y), minf((drawn["LeftToeBase"] as Vector3).y, (drawn["RightToeBase"] as Vector3).y))
		var fit: Object = tcar().get(&"seat_fit")
		ok(head_top <= roof + 0.005 and low >= floor_y - 0.02, "12 %-10s the top of his head %.2f m under the roof mark, his lowest foot joint %.2f m over the floor mark (leaned back %.0f + %.0f deg, sunk %.2f m, legs up %.0f / %.0f deg)" % [ids[m], roof - head_top, low - floor_y, float(fit.get(&"lean_deg")) if fit else -1.0, float(fit.get(&"mid_deg")) if fit else -1.0, float(fit.get(&"sink")) if fit else -1.0, float((fit.get(&"leg_deg") as Array)[0]) if fit else -1.0, float((fit.get(&"leg_deg") as Array)[1]) if fit else -1.0])
		var wc: Array = mk["wheel"]
		var wpos: Vector3 = fc.global_transform * Vector3(float(wc[0]), float(wc[1]), float(wc[2]))
		var reach := 0.0
		for sd in ["Left", "Right"]:
			var pw: Vector3 = drawn[sd + "Hand"]
			var pk: Vector3 = drawn[sd + "HandMiddle1"]
			var pm: Vector3 = pw + (pk - pw) * 0.75
			reach = maxf(reach, absf(pm.distance_to(wpos) - float(mk["wheel_r"])))
		print("CARLIFE INFO 12 %-10s his palms %.2f m off the wheel's rim at worst (the wheel %s)" % [ids[m], reach, str(mk["wheel_how"])])
		if shots:
			fc.call(&"set_door", 1.0)
			await tick(10)
			var seat: Vector3 = drawn["Hips"]
			var side := fc.global_transform.basis.x
			follow = fc
			for k in 3:      # (the player's own camera takes the view back every frame: switched off for the shot)
				for c: Camera3D in root.find_children("*", "Camera3D", true, false):
					if c != cam:
						c.current = false
				cam.current = true
				cam.fov = 50.0
				cam.look_at_from_position(seat + side * 1.9 + Vector3(0, 0.40, 0) - fc.global_transform.basis.z * 0.9, seat + Vector3(0, 0.35, 0.0) + fc.global_transform.basis.z * 0.1, Vector3.UP)
				await process_frame
			await RenderingServer.frame_post_draw
			var im: Image = root.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			im.resize(480, 270)
			pics.append(im)
			follow = null
		tcar().call(&"leave_car")
		fc.queue_free()
		await tick(3)
	if shots and not pics.is_empty():
		var grid := Image.create(480 * 4, 270 * (1 + (pics.size() - 1) / 4), false, Image.FORMAT_RGB8)
		for k in pics.size():
			grid.blit_rect(pics[k], Rect2i(0, 0, 480, 270), Vector2i((k % 4) * 480, (k / 4) * 270))
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
		grid.save_png("%s/12_seated_in_every_car.png" % OUT_DIR)
		print("CARLIFE picture %s/12_seated_in_every_car.png" % OUT_DIR)

	print("CARLIFE RESULT ", "PASS" if fails == 0 else "FAIL (%d)" % fails)
	quit(0 if fails == 0 else 1)
