extends SceneTree
## A car's crash parts (C++: city_car_parts.cpp; tools/vehicles_doors cuts them; Yasin, 28 Nov: GTA IV level cars, "go
## ahead"): the bonnet, boot lid and bumpers of a rebuilt car come loose, then off, from blows near them.
##   godot --path . --rendering-method mobile --resolution 960x540 -s res://tests/car/test_car_parts.gd [-- --model=0]
## (the blows are along the car's own axes: it may have turned a little on the floor)
## Checks (on the parts the model has: not every one has a boot lid or a bonnet of its own): it has crash parts, all on; a
## front blow of 9 m/s leaves the rear ones on and loosens a front one (the bumper, else the bonnet); a second front blow of
## 14 m/s tears the front bumper off (a falling body in the world) and the bonnet is loose or off; a rear blow of 18 m/s
## takes the rear bumper off; repair() puts every part back on; a side blow of 9 m/s loosens the driver's door (the
## passenger's stays on), one of 16 m/s tears it off, repair() puts it back. Pictures: OUT/car_parts.png
## (whole; the front loose; front parts off; the rear; the part on the ground; repaired).
var car: Node3D
var cam: Camera3D
var t := 0.0
var step := 0
var fails := 0
var shots: Array = []
var model := 0

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("PARTS  %s: %s" % ["ok" if ok else "FAIL", what])

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--model="): model = int(a.substr(8))
	var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(200, 2, 200); cs.shape = sh; fl.add_child(cs)
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = sh.size; mi.mesh = bm; fl.add_child(mi); fl.position = Vector3(0, -1, 0); root.add_child(fl)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 140, 0); sun.shadow_enabled = true; root.add_child(sun)
	var env := WorldEnvironment.new(); env.environment = Environment.new()
	var sky := Sky.new(); sky.sky_material = ProceduralSkyMaterial.new(); env.environment.background_mode = Environment.BG_SKY; env.environment.sky = sky
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color(0.62, 0.66, 0.72); env.environment.ambient_light_energy = 0.75; root.add_child(env)
	if not ClassDB.class_exists(&"CityCar"):
		print("PARTS  FAIL: CityCar missing (native module not built)"); quit(1); return
	car = ClassDB.instantiate(&"CityCar")
	car.set_model(model)
	car.set_paint(Color(0.55, 0.06, 0.05))
	root.add_child(car)
	cam = Camera3D.new(); cam.fov = 50; root.add_child(cam)

func _shoot(from: Vector3, at: Vector3) -> void:
	cam.position = from; cam.look_at(at)

func _loose_bodies() -> int:
	var n := 0
	for c in root.get_children():
		if c is RigidBody3D and c != car: n += 1
	return n

func _process(delta: float) -> bool:
	t += delta
	if t < 0.5: return false
	t = 0.0
	var p: Dictionary = car.get_parts()
	match step:
		0:
			_check(p.size() >= 1, "crash parts (%s)" % [p])
			_check(p.values().all(func(s): return s == 0), "all on")
			_shoot(Vector3(4.6, 1.8, 4.2), Vector3(0, 0.6, 0.6))
		1:
			shots.append(root.get_texture().get_image())
			car.hit(car.global_transform.basis * Vector3(0, 0, -9.0))      # (a front blow: the car's speed changed backwards)
		2:
			_check(p.get("bump_r", 0) == 0 and p.get("trunk", 0) == 0, "a front blow leaves the rear on (%s)" % [p])
			var front: int = max(p.get("bump_f", 0), p.get("hood", 0))
			if p.has("bump_f") or p.has("hood"): _check(front >= 1, "a front part loose (%s)" % [p])
		3:
			shots.append(root.get_texture().get_image())
			car.hit(car.global_transform.basis * Vector3(0, 0, -14.0))
		4:
			if p.has("bump_f"): _check(p["bump_f"] == 2, "a second front blow tears the bumper off (%s)" % [p])
			if p.has("hood"): _check(p["hood"] >= 1, "the bonnet loose or off (%s)" % [p])
			if p.has("bump_f") or p.has("hood"): _check(_loose_bodies() >= 1, "a part fell into the world (%d bodies)" % _loose_bodies())
		5:
			shots.append(root.get_texture().get_image())
			car.hit(car.global_transform.basis * Vector3(0, 0, 18.0))      # (a rear blow)
			_shoot(Vector3(-4.2, 1.8, -4.6), Vector3(0, 0.6, -0.6))
		6:
			if p.has("bump_r"): _check(p["bump_r"] == 2, "a hard rear blow takes the rear bumper off (%s)" % [p])
		7:
			shots.append(root.get_texture().get_image())
			var lowest := 9.0
			for c in root.get_children():
				if c is RigidBody3D and c != car: lowest = min(lowest, (c as Node3D).global_position.y)
			_check(lowest < 1.0, "the parts that came off lie low (lowest %.2f m)" % lowest)
			_shoot(Vector3(5.5, 2.6, 0.5), Vector3(0, 0.3, 0.5))
		8:
			shots.append(root.get_texture().get_image())
			car.repair()
			_shoot(Vector3(4.6, 1.8, 4.2), Vector3(0, 0.6, 0.6))
		9:
			_check(p.values().all(func(s): return s == 0), "repair() puts them back (%s)" % [p])
			shots.append(root.get_texture().get_image())
			car.hit(car.global_transform.basis * Vector3(-9.0, 0, 0))      # (a blow on the driver's side, +x: the car is pushed to -x)
			_shoot(Vector3(4.4, 1.7, 2.8), Vector3(0, 0.7, 0))
		10:
			if p.has("door_l"):
				_check(p["door_l"] >= 1, "a side blow loosens the driver's door (%s)" % [p])
				_check(p.get("door_r", 0) == 0, "the passenger's door stays on (%s)" % [p])
			shots.append(root.get_texture().get_image())
			car.hit(car.global_transform.basis * Vector3(-16.0, 0, 0))
		11:
			if p.has("door_l"):
				_check(p["door_l"] == 2, "a harder one tears it off (%s)" % [p])
				_check(car.get_node_or_null("DoorL") != null and not (car.get_node("DoorL") as Node3D).visible, "the door that came off is not drawn on the car")
			shots.append(root.get_texture().get_image())
			car.repair()
		12:
			if p.has("door_l"):
				_check(p["door_l"] == 0 and (car.get_node("DoorL") as Node3D).visible, "repair() puts the door back")
			var w: int = shots[0].get_width(); var h: int = shots[0].get_height()
			var strip := Image.create(w * 2, h * 5, false, shots[0].get_format())
			for i in shots.size():
				strip.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i((i % 2) * w, (i / 2) * h))
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://OUT"))
			strip.save_png("res://OUT/car_parts.png")
			print("PARTS  RESULT %s (%d fails)" % ["PASS" if fails == 0 else "FAIL", fails])
			quit(1 if fails else 0)
			return true
	step += 1
	return false
