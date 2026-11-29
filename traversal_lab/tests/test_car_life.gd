extends SceneTree
## The car-life flows (28 Nov 2026), each run from start to end on his body in the lab, with TravCar (C++ only:
## native/traversal/src/trav_car.cpp) and a test car made from the game's own car marks (tests/car_prop.gd, the
## Stern G's marks unless -- --car=<id>): get in (driver, passenger), sit, steer, look back, brace and crash, the phone
## at the wheel, get out (calm, hurry, dive from a moving car), hotwire, break the window, both hijacks with a victim
## at the wheel and a passenger, the victim fighting back, NPC drivers idle and on the phone.
## Run:  godot --headless --fixed-fps 60 --path traversal_lab -s res://tests/test_car_life.gd
## What is checked is what each flow must do to be called done; the numbers (how near, how long) are MINE, not the
## study's (the study: "How people get into and out of cars could not be sourced at all"), except the hands, held to
## the study's "hands rest on the edge within about 3 cm" read as a hand on a wheel's rim (the palm point, see hand()).
## Ends with RESULT PASS / FAIL.

const CarProp := preload("res://tests/car_prop.gd")

var lab: Node3D
var body: CharacterBody3D
var tape: Node
var ch: Node
var skel: Skeleton3D
var tc: Node
var car: Node3D
var fails := 0
var keys := {"mx": 0.0, "mz": 0.0, "act": false, "item": 0, "aim": false, "text": false, "call": false}
var car_id := "stern_g"      # (a regular saloon whose wheel was found in its mesh; -- --car=<id> for another)
var seen := {}           # things looked for during a run (phases, acts)
# -- --shots (in a window): a strip of frames per flow, to traversal_lab/review/car_life_lab/
var shots := false
var shot_flow := ""
var shot_pics: Array = []
var shot_t := 0.0
var shot_cam: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
	print("%s  %s" % ["ok  " if cond else "FAIL", what])


func ticks(n: int, watch := Callable()) -> void:
	for i in n:
		var s := {"mx": keys["mx"], "mz": keys["mz"], "yaw": 0.0, "run": false, "jump": false, "crouch": false, "act": keys["act"],
				"item": keys["item"], "aim": keys["aim"] or bool(tc.get(&"aim_wanted")), "text": keys["text"], "call": keys["call"]}
		tape.set(&"tape", [s])
		tape.call(&"replay")
		await physics_frame
		await process_frame
		seen[String(tc.get(&"phase"))] = true
		seen["act:" + String(ch.get(&"_act"))] = true
		if watch.is_valid():
			watch.call()
		if shots and shot_flow != "":
			var at: Vector3 = body.global_position
			shot_cam.current = true
			shot_cam.look_at_from_position(at + Vector3(3.6, 2.2, 2.8), at + Vector3(0, 0.8, 0), Vector3.UP)
			shot_t += 1.0 / 60.0
			if shot_t >= 0.9 and shot_pics.size() < 15:
				shot_t = 0.0
				await RenderingServer.frame_post_draw
				shot_pics.append(root.get_texture().get_image())


## Wait until `cond` holds, at most `most` seconds; true if it did.
func until(cond: Callable, most: float, watch := Callable()) -> bool:
	for i in int(most * 60.0):
		if cond.call():
			return true
		await ticks(1, watch)
	return cond.call()


var fin := {}       # skeleton -> {bone name: world position} as drawn (after the modifiers: skeleton_updated)


func _after(sk: Skeleton3D) -> void:
	var d := {}
	for n in ["Hips", "Head", "LeftHand", "RightHand", "LeftHandMiddle1", "RightHandMiddle1"]:
		d[n] = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_" + n))).origin
	d["head_basis"] = sk.global_transform.basis * sk.get_bone_global_pose(sk.find_bone("mixamorig_Head")).basis
	fin[sk] = d


## A bone where it is drawn (the skeleton gives the animation's pose back after its modifiers have run, so the final
## pose is kept as it is drawn: _after on skeleton_updated)
func bone(sk: Skeleton3D, n: String) -> Vector3:
	if fin.has(sk) and (fin[sk] as Dictionary).has(n):
		return fin[sk][n]
	return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_" + n))).origin


## The palm point of a hand (as TravHold has it: three quarters of the way from the wrist to the middle knuckle)
func palm(sk: Skeleton3D, side: String) -> Vector3:
	var w := bone(sk, side + "Hand")
	var k := bone(sk, side + "HandMiddle1")
	return w + (k - w) * 0.75


func mark(c: Node3D, k: String) -> Vector3:
	var a: Array = (c.get_meta(&"car_marks") as Dictionary)[k]
	return c.global_transform * Vector3(float(a[0]), float(a[1]), float(a[2]))


func new_car(at: Vector3, yaw_deg := 0.0) -> Node3D:
	var c: Node3D = CarProp.new(car_id)
	lab.add_child(c)
	c.global_position = at
	c.rotation_degrees.y = yaw_deg
	return c


## An NPC body (as the game's crowd makes one: TravBody + its NPC character), with its own TravCar.
func npc(name: String, model := "npc_04") -> Array:
	var b: CharacterBody3D = ClassDB.instantiate(&"TravBody")
	b.name = name
	b.collision_layer = 0
	b.collision_mask = body.collision_mask      # (the lab course is not on the game's world layer alone)
	lab.add_child(b)
	var c: Node = ClassDB.instantiate(&"TravNpcCharacter")
	c.name = "Character"
	c.set(&"body", b)
	c.set(&"model_path", "res://traversal/npc/%s.scn" % model)
	b.add_child(c)
	var t: Node = ClassDB.instantiate(&"TravCar")
	t.name = "Car"
	t.set(&"body", b)
	b.add_child(t)
	if b.has_method(&"show_capsule"):
		b.call(&"show_capsule", false)
	return [b, c, t]


func seat_err(t: Node, c: Node3D, sk: Skeleton3D, side: int) -> float:
	var want := mark(c, "seat_hips" if side == 0 else "seat_hips_p")
	return bone(sk, "Hips").distance_to(want)


func reset_player(at: Vector3) -> void:
	tc.call(&"leave_car")
	if bool(body.call(&"in_move")):
		await ticks(2)
	lab.call(&"place", at)
	body.rotation.y = 0.0
	await ticks(20)


func new_flow(name: String) -> void:
	if shots and shot_flow != "" and shot_pics.size() > 1:
		var w := 320
		var h := 180
		var pic := Image.create(w * mini(shot_pics.size(), 5), h * (1 + (shot_pics.size() - 1) / 5), false, Image.FORMAT_RGB8)
		for k in shot_pics.size():
			var im: Image = shot_pics[k]
			im.convert(Image.FORMAT_RGB8)
			im.resize(w, h)
			pic.blit_rect(im, Rect2i(0, 0, w, h), Vector2i((k % 5) * w, (k / 5) * h))
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://review/car_life_lab"))
		pic.save_png("res://review/car_life_lab/%s.png" % shot_flow)
		print("picture review/car_life_lab/%s.png (%d frames, 0.9 s apart)" % [shot_flow, shot_pics.size()])
	shot_flow = name
	shot_pics = []
	shot_t = 1.0


func _run() -> void:
	shots = "--shots" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--car="):
			car_id = a.trim_prefix("--car=")
	lab = (load("res://traversal/main.tscn") as PackedScene).instantiate()
	root.add_child(lab)
	for i in 5:
		await physics_frame
	body = lab.get(&"body")
	tape = lab.get(&"tape")
	ch = lab.get(&"character")
	skel = ch.get(&"skel")
	skel.skeleton_updated.connect(_after.bind(skel))
	ok(ClassDB.class_exists(&"TravCar"), "the C++ class TravCar is there (the library is built)")
	tc = ClassDB.instantiate(&"TravCar")
	tc.name = "Car"
	tc.set(&"body", body)
	body.add_child(tc)
	print("car: ", car_id)
	shot_cam = Camera3D.new()
	lab.add_child(shot_cam)
	var base := Vector3(40.0, 0.0, 40.0)
	# the ground of the car area (the course has none here): one slab, the top at y 0
	var ground := StaticBody3D.new()
	var gs := CollisionShape3D.new()
	var gb := BoxShape3D.new()
	gb.size = Vector3(40.0, 1.0, 80.0)
	gs.shape = gb
	ground.add_child(gs)
	lab.add_child(ground)
	ground.global_position = base + Vector3(0.0, -0.5, 25.0)
	car = new_car(base)
	await ticks(5)

	# ---------------------------------------------------------------- 1. get in by the driver's door, sit
	await new_flow("01_get_in_by_the_driver_s_door_sit")
	await reset_player(base + Vector3(3.0, 0.0, -1.0))
	ok(bool(tc.call(&"enter", car, 0, "")), "1 get in: asked")
	var got := await until(func() -> bool: return bool(tc.get(&"in_car")), 14.0)
	ok(got, "1 get in: seated in the end (phases seen: %s)" % str(seen.keys().filter(func(k: String) -> bool: return not k.begins_with("act:"))))
	ok(seen.has("act:car_in"), "1 get in: played Entering_Car")
	ok(float(car.get(&"door_most")[0]) > 0.4 and float(car.get(&"door")[0]) < 0.05, "1 get in: the driver's door opened (most %.2f) and is shut again" % float(car.get(&"door_most")[0]))
	await ticks(20)
	var se := seat_err(tc, car, skel, 0)
	ok(se < 0.08, "1 seated: his hips %.3f m from the seat mark (under 0.08)" % se)
	var hf := Vector3(-sin(body.rotation.y), 0, -cos(body.rotation.y))
	ok(hf.dot(car.global_transform.basis.z) > 0.97, "1 seated: he faces the car's front")

	# ---------------------------------------------------------------- 2. steering: both hands on the rim, turning with it
	await new_flow("02_steering_both_hands_on_the_rim_turning_w")
	var worst := 0.0
	var lh_low := 9.0
	var lh_high := -9.0
	for st in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		tc.set(&"steer", st)
		await ticks(30)
		var w := mark(car, "wheel")
		for side in ["Left", "Right"]:
			var p := palm(skel, side)
			# on the rim: its distance from the wheel's middle against the rim's radius
			var r := float((car.get_meta(&"car_marks") as Dictionary)["wheel_r"])
			worst = maxf(worst, absf(p.distance_to(w) - r))
			if OS.get_cmdline_user_args().has("--debug"):
				print("  steer %.1f %s palm off rim %.3f; shoulder to wheel %.2f" % [st, side, absf(p.distance_to(w) - r), bone(skel, side + "Hand").distance_to(w)])
		var lh := palm(skel, "Left").y
		if OS.get_cmdline_user_args().has("--debug"):
			var wl := mark(car, "wheel_l") - w
			var wr := mark(car, "wheel_r_hand") - w
			print("  rim points (wheel frame, steer 0): L %s R %s; palms now L %s R %s; wrists L %s R %s" % [wl, wr, palm(skel, "Left") - w, palm(skel, "Right") - w, bone(skel, "LeftHand") - w, bone(skel, "RightHand") - w])
			print("  steer %.1f palm L %s R %s wheel %s hands_w %.2f act %s" % [st, palm(skel, "Left"), palm(skel, "Right"), w, float(tc.get(&"hands_w")), String(ch.get(&"_act"))])
		lh_low = minf(lh_low, lh)
		lh_high = maxf(lh_high, lh)
	ok(worst < 0.03, "2 steering: each palm %.3f m off the rim at worst (the study's 3 cm)" % worst)
	ok(lh_high - lh_low > 0.08, "2 steering: the left hand goes round with the wheel (%.2f m up and down over full lock)" % (lh_high - lh_low))
	tc.set(&"steer", 0.0)

	# ---------------------------------------------------------------- 3. looking back while reversing
	await new_flow("03_looking_back_while_reversing")
	tc.set(&"reversing", true)
	await ticks(60)
	var head_f := (bone(skel, "HeadTop_End") - bone(skel, "Head")) if skel.find_bone("mixamorig_HeadTop_End") >= 0 else Vector3()
	var nose: Vector3 = (fin[skel]["head_basis"] as Basis) * Vector3(0, 0, 1)
	var turn := rad_to_deg(Vector2(hf.x, hf.z).angle_to(Vector2(nose.x, nose.z)))
	ok(String(ch.get(&"_act")) == "cl_seat_look" and absf(turn) > 45.0, "3 look back: the look-back pose, his head turned %.0f degrees from ahead" % turn)
	tc.set(&"reversing", false)
	await ticks(40)
	ok(String(ch.get(&"_act")) == "cl_seat", "3 look back: back to the seated hold")

	# ---------------------------------------------------------------- 4. brace, crash
	await new_flow("04_brace_crash")
	tc.call(&"brace")
	await ticks(20)
	ok(String(ch.get(&"_act")) == "cl_seat_brace", "4 brace: playing")
	tc.call(&"crash", 1.0)
	await ticks(10)
	ok(String(ch.get(&"_act")) == "cl_seat_crash", "4 crash: the hit plays")
	await until(func() -> bool: return String(ch.get(&"_act")) == "cl_seat", 5.0)
	ok(String(ch.get(&"_act")) == "cl_seat" and bool(tc.get(&"in_car")), "4 crash: back in the seated hold, still in the car")

	# ---------------------------------------------------------------- 5. the phone at the wheel
	await new_flow("05_the_phone_at_the_wheel")
	keys["text"] = true
	await ticks(3)
	keys["text"] = false
	await ticks(60)
	ok(float(ch.get(&"_phone_w")) > 0.9 and float(tc.get(&"hands_w")) < 0.05, "5 phone seated: texting (phone %.2f), hands off the wheel (%.2f)" % [float(ch.get(&"_phone_w")), float(tc.get(&"hands_w"))])
	keys["text"] = true
	await ticks(3)
	keys["text"] = false
	await ticks(60)
	ok(float(ch.get(&"_phone_w")) < 0.1 and float(tc.get(&"hands_w")) > 0.9, "5 phone seated: put away, hands back on the wheel")

	# ---------------------------------------------------------------- 6. out, calmly
	await new_flow("06_out_calmly")
	car.set(&"door_most", [0.0, 0.0])
	ok(bool(tc.call(&"exit", "calm")), "6 get out calmly: asked")
	var t0 := Time.get_ticks_msec()
	var out := await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)
	var calm_s := float(Time.get_ticks_msec() - t0)
	ok(out and String(tc.get(&"phase")) == "", "6 get out calmly: done, on foot")
	ok(seen.has("act:car_out"), "6 get out calmly: played Exiting_Car")
	var lp: Vector3 = car.global_transform.affine_inverse() * body.global_position
	await ticks(60)
	ok(lp.x > 0.9 and absf(body.global_position.y - car.global_position.y) < 0.05 and int(body.get(&"state")) == 0, "6 get out calmly: standing on the ground outside the driver's door (%.2f m to the car's left), a second later" % lp.x)
	ok(float(car.get(&"door_most")[0]) > 0.4 and float(car.get(&"door")[0]) < 0.05, "6 get out calmly: the door opened and was shut behind him")

	# ---------------------------------------------------------------- 7. the passenger's door, in and out
	await new_flow("07_the_passenger_s_door_in_and_out")
	await reset_player(base + Vector3(-3.0, 0.0, -1.0))
	car.set(&"door_most", [0.0, 0.0])
	ok(bool(tc.call(&"enter", car, 1, "")), "7 passenger: asked")
	got = await until(func() -> bool: return bool(tc.get(&"in_car")), 14.0)
	ok(got and seen.has("act:cl_in_p"), "7 passenger: in by the passenger's door (the take mirrored)")
	await ticks(20)
	se = seat_err(tc, car, skel, 1)
	ok(se < 0.08 and float(car.get(&"door_most")[1]) > 0.4 and float(car.get(&"door_most")[0]) < 0.01, "7 passenger: hips %.3f m from the passenger seat; only the right door moved" % se)
	ok(float(tc.get(&"hands_w")) < 0.01, "7 passenger: hands not on the wheel")
	tc.call(&"exit", "calm")
	out = await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)
	lp = car.global_transform.affine_inverse() * body.global_position
	ok(out and lp.x < -0.9, "7 passenger: out on the car's right side (%.2f m)" % lp.x)

	# ---------------------------------------------------------------- 8. out in a hurry
	await new_flow("08_out_in_a_hurry")
	await reset_player(base + Vector3(3.0, 0.0, -1.0))
	tc.call(&"enter", car, 0, "")
	await until(func() -> bool: return bool(tc.get(&"in_car")), 14.0)
	await ticks(10)
	tc.call(&"exit", "hurry")
	t0 = Time.get_ticks_msec()
	var n_hurry := 0
	while bool(body.call(&"in_move")) and n_hurry < 600:
		await ticks(1)
		n_hurry += 1
	ok(n_hurry > 0 and n_hurry < 600, "8 hurry: out in %.2f s (the calm take is %.2f s; asked for %.1f times as fast)" % [n_hurry / 60.0, 5.80, 1.6])
	ok(absf(n_hurry / 60.0 - 5.80 / 1.6) < 0.3, "8 hurry: the take's length over 1.6, within 0.3 s")

	# ---------------------------------------------------------------- 9. dive out of a moving car
	await new_flow("09_dive_out_of_a_moving_car")
	await reset_player(base + Vector3(3.0, 0.0, -1.0))
	tc.call(&"enter", car, 0, "")
	await until(func() -> bool: return bool(tc.get(&"in_car")), 14.0)
	await ticks(10)
	car.set(&"velocity", car.global_transform.basis.z * 6.0)
	await ticks(30)
	var fit: Object = tc.get(&"seat_fit")
	var sunk := float(fit.get(&"sink")) if fit else 0.0
	var hips_in := seat_err(tc, car, skel, 0) - sunk
	ok(hips_in < 0.10, "9 dive: rides along at 6 m/s in his seat (hips %.3f m from it, his %.2f m sink into the cushion taken off)" % [hips_in, sunk])
	tc.call(&"exit", "dive")
	out = await until(func() -> bool: return not bool(body.call(&"in_move")), 8.0)
	car.set(&"velocity", Vector3.ZERO)
	lp = car.global_transform.affine_inverse() * body.global_position
	ok(out and seen.has("act:cl_dive"), "9 dive: dived out and is on his feet again")
	ok(lp.x > 1.0 and lp.z < -1.5, "9 dive: left behind the car on its left (%.2f m out, %.2f m behind its middle)" % [lp.x, -lp.z])
	await ticks(60)
	ok(absf(body.global_position.y - car.global_position.y) < 0.08 and int(body.get(&"state")) == 0, "9 dive: on the ground, a second later")
	car.global_position = base
	car.rotation = Vector3.ZERO

	# ---------------------------------------------------------------- 10. hotwire a parked car
	await new_flow("10_hotwire_a_parked_car")
	await reset_player(base + Vector3(3.0, 0.0, -1.0))
	tc.call(&"enter", car, 0, "hotwire")
	await until(func() -> bool: return bool(tc.get(&"in_car")), 14.0)
	ok(not bool(tc.get(&"engine_on")), "10 hotwire: seated, the engine not running")
	await ticks(30)
	ok(String(ch.get(&"_act")) == "cl_seat_hotwire", "10 hotwire: under the dash")
	await until(func() -> bool: return bool(tc.get(&"engine_on")), 6.0)
	ok(bool(tc.get(&"engine_on")) and String(tc.get(&"last")) == "hotwired", "10 hotwire: the engine runs")
	tc.call(&"exit", "calm")
	await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)

	# ---------------------------------------------------------------- 11. a locked car: the elbow through the window
	await new_flow("11_a_locked_car_the_elbow_through_the_windo")
	await reset_player(base + Vector3(3.0, 0.0, 0.5))
	tc.set(&"window_broken", false)
	tc.call(&"enter", car, 0, "break")
	got = await until(func() -> bool: return bool(tc.get(&"in_car")), 20.0)
	ok(got and seen.has("act:cl_elbow"), "11 break the window: the elbow, then in")
	ok(int(car.get(&"windows_broken")) == 1, "11 break the window: the window broke once (the car was told: %d)" % int(car.get(&"windows_broken")))
	tc.call(&"exit", "calm")
	await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)

	# ---------------------------------------------------------------- 12. hijack (a): pulled out by hand, a passenger
	await new_flow("12_hijack_a_pulled_out_by_hand_a_passenger")
	var car2 := new_car(base + Vector3(0, 0, 12.0))
	var v := npc("Victim", "npc_04")
	var p := npc("Passenger", "npc_01")
	await ticks(10)
	ok(bool(v[2].call(&"sit_in", car2, 0)) and bool(p[2].call(&"sit_in", car2, 1)), "12 hijack by hand: a driver and a passenger seated")
	await ticks(30)
	var vsk: Skeleton3D = v[1].get(&"skel")
	vsk.skeleton_updated.connect(_after.bind(vsk))
	var v_seat := seat_err(v[2], car2, vsk, 0)
	ok(v_seat < 0.12, "12 the NPC driver sits at the wheel (hips %.3f m from the seat mark; his own body's fit)" % v_seat)
	await reset_player(base + Vector3(3.0, 0.0, 11.0))
	ok(bool(tc.call(&"hijack", car2, "pull", v[2], p[2])), "12 hijack by hand: asked")
	var vseen := {}
	var pseen := {}
	var vwatch := func() -> void:
		vseen[String(v[2].get(&"phase"))] = true
		pseen[String(p[2].get(&"phase"))] = true
	got = await until(func() -> bool: return bool(tc.get(&"in_car")) and String(v[2].get(&"phase")) == "", 30.0, vwatch)
	ok(got, "12 hijack by hand: he ends at the wheel, the driver gone")
	ok(vseen.has("pulled") and vseen.has("getup") and vseen.has("flee"), "12 the driver: pulled out, got up, ran (%s)" % str(vseen.keys()))
	ok(pseen.has("out") and pseen.has("flee"), "12 the passenger: out by his own door in a hurry and ran (%s)" % str(pseen.keys()))
	var vl: Vector3 = car2.global_transform.affine_inverse() * (v[0] as Node3D).global_position
	ok(Vector2(vl.x, vl.z).length() > 3.0, "12 the driver ended %.1f m from the car's middle" % Vector2(vl.x, vl.z).length())
	ok(seat_err(tc, car2, skel, 0) < 0.08, "12 he is in the driver's seat")
	tc.call(&"exit", "calm")
	await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)

	# ---------------------------------------------------------------- 13. hijack (b): at gunpoint, a passenger
	await new_flow("13_hijack_b_at_gunpoint_a_passenger")
	var car3 := new_car(base + Vector3(0, 0, 24.0))
	var v2 := npc("Victim2", "npc_03")
	var p2 := npc("Passenger2", "npc_04")
	await ticks(10)
	v2[2].call(&"sit_in", car3, 0)
	p2[2].call(&"sit_in", car3, 1)
	await ticks(20)
	await reset_player(base + Vector3(3.0, 0.0, 23.0))
	keys["item"] = 4      # the pistol (TravHold's own hold)
	await ticks(30)
	ok(bool(tc.call(&"hijack", car3, "gun", v2[2], p2[2])), "13 hijack at gunpoint: asked (the pistol in his hand)")
	var hold: Node = body.get_node_or_null(^"Hold")
	var aimed := {"yes": false}
	vseen = {}
	pseen = {}
	var gwatch := func() -> void:
		vseen[String(v2[2].get(&"phase"))] = true
		pseen[String(p2[2].get(&"phase"))] = true
		seen["act_v:" + String(v2[1].get(&"_act"))] = true
		if hold and bool(hold.get(&"aiming")):
			aimed["yes"] = true
		if OS.get_cmdline_user_args().has("--debug") and String(tc.get(&"phase")) == "aim" and Engine.get_physics_frames() % 30 == 0:
			print("  aim: wanted %s item %s aiming %s in_move %s" % [str(tc.get(&"aim_wanted")), str(hold.get(&"item")), str(hold.get(&"aiming")), str(body.call(&"in_move"))])
	got = await until(func() -> bool: return bool(tc.get(&"in_car")) and String(v2[2].get(&"phase")) == "", 30.0, gwatch)
	ok(got, "13 hijack at gunpoint: he ends at the wheel, the driver gone")
	ok(bool(aimed["yes"]), "13 he aimed through the window (TravHold aiming, the pistol's hold)")
	ok(seen.has("act_v:cl_seat_hands_up") and vseen.has("exit_hands_up") and vseen.has("back_away") and vseen.has("flee"), "13 the driver: hands up, out by himself with them up, backed off, ran (%s)" % str(vseen.keys()))
	ok(pseen.has("exit_hands_up") and pseen.has("flee"), "13 the passenger: hands up, out with them up, ran (%s)" % str(pseen.keys()))
	keys["item"] = 0
	tc.call(&"exit", "calm")
	await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)

	# ---------------------------------------------------------------- 14. the victim fights back
	await new_flow("14_the_victim_fights_back")
	var car4 := new_car(base + Vector3(0, 0, 36.0))
	var v3 := npc("Victim3", "npc_01")
	await ticks(10)
	v3[2].call(&"sit_in", car4, 0)
	v3[2].call(&"fight_back", true)
	await ticks(20)
	await reset_player(base + Vector3(3.0, 0.0, 35.0))
	tc.call(&"hijack", car4, "pull", v3[2], null)
	vseen = {}
	var fwatch := func() -> void:
		vseen[String(v3[2].get(&"phase"))] = true
		seen["act_f:" + String(v3[1].get(&"_act"))] = true
	await until(func() -> bool: return String(v3[2].get(&"phase")) == "" and vseen.has("getup"), 20.0, fwatch)
	ok(vseen.has("fight") and seen.has("act_f:fight_cross"), "14 the driver fights back: up, then a punch at him (%s)" % str(vseen.keys()))
	await until(func() -> bool: return bool(tc.get(&"in_car")), 15.0)
	tc.call(&"exit", "calm")
	await until(func() -> bool: return not bool(body.call(&"in_move")), 10.0)

	# ---------------------------------------------------------------- 15. NPC drivers: idle at the wheel, on the phone
	await new_flow("15_npc_drivers_idle_at_the_wheel_on_the_pho")
	var car5 := new_car(base + Vector3(8, 0, 0))
	var d1 := npc("Driver1", "npc_03")
	await ticks(10)
	d1[2].call(&"sit_in", car5, 0)
	await ticks(40)
	ok(String(d1[1].get(&"_act")) == "cl_seat" and float(d1[2].get(&"hands_w")) > 0.9, "15 an NPC driver sits idle with his hands on the wheel")
	d1[0].set(&"phone", 2)
	await ticks(60)
	ok(float(d1[1].get(&"_phone_w")) > 0.9 and float(d1[2].get(&"hands_w")) < 0.05, "15 the NPC driver on a call at the wheel (phone %.2f)" % float(d1[1].get(&"_phone_w")))
	d1[0].set(&"phone", 1)
	await ticks(60)
	ok(float(d1[1].get(&"_phone_w")) > 0.9 and float(d1[1].get(&"_phone_kind")) < 0.1, "15 the NPC driver texting at the wheel")

	# ---------------------------------------------------------------- 16. a person standing in the street on the phone
	await new_flow("16_a_person_standing_in_the_street_on_the_p")
	var s1 := npc("Stander", "npc_04")
	s1[0].call(&"place", base + Vector3(3.0, 0.0, -1.0))
	await ticks(30)
	s1[0].set(&"phone", 1)
	await ticks(60)
	print("  stander: state %d mode %s act %s phone %d phone_w %.2f at %s" % [int(s1[0].get(&"state")), str(s1[1].get(&"_mode")), str(s1[1].get(&"_act")), int(s1[0].get(&"phone")), float(s1[1].get(&"_phone_w")), str(s1[0].global_position)])
	ok(float(s1[1].get(&"_phone_w")) > 0.9, "16 a person standing, texting (the body's own phone hold)")
	s1[0].set(&"phone", 2)
	await ticks(60)
	ok(float(s1[1].get(&"_phone_w")) > 0.9 and float(s1[1].get(&"_phone_kind")) > 0.9, "16 ... and on a call")

	await new_flow("")
	print("RESULT ", "PASS" if fails == 0 else "FAIL (%d)" % fails)
	quit(0 if fails == 0 else 1)
