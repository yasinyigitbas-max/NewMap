extends SceneTree
## Pictures of the rounds and the sky (30 Nov), for Yasin to look at. Needs a renderer (not --headless), e.g. in the
## cloud: xvfb-run -a godot --rendering-driver vulkan --path . -s res://tests/people/rounds_shots.gd -- --out=DIR
## One person of each round at work at his spot nearest the centre (CityCrowd.place_round), seen from 4 m at eye
## height after he has been at it 4 s; a beggar with his sign; then the sky (a zeppelin, the jet low, the airliner).
## No city here (the real streets over a flat floor, a plain sky): it shows the people, their clips, their bodies and
## the aircraft, not how they sit in the city.

const ROUNDS := ["hobo", "sweeper", "dancer", "mime", "courier", "postman", "lifeguard", "gardener", "parent", "mechanic", "worker", "vendor", "guard", "attendant", "tourist", "beggar",
	"lineman", "sewer", "painter", "grounds", "ranter", "windows", "smoker", "flyer", "missionary", "patrol"]
const HOUR := { "gardener": 8.5, "windows": 9.0 }

var crowd: Node
var sky: Node
var cam: Camera3D
var floor_: StaticBody3D
var out := "user://rounds_shots"
var k := -1
var who := -1
var at := Vector3.ZERO
var t := 0.0
var t0 := 0.0
var shots := PackedStringArray()

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.substr(6)
	DirAccess.make_dir_recursive_absolute(out)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 60); crowd.set(&"hour", 11.5); crowd.set(&"near_max", 8)
	crowd.set_meta(&"local_peds", true)
	crowd.call(&"set_weekday", 2)
	root.add_child(crowd)
	if crowd.has_method(&"set_trav_people") and ResourceLoader.exists("res://traversal/character/library.res"): crowd.call(&"set_trav_people", true)      # (the new bodies, as in the game)
	var env := WorldEnvironment.new(); var e := Environment.new()
	var sk := Sky.new(); sk.sky_material = ProceduralSkyMaterial.new(); e.sky = sk; e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.environment = e; root.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); root.add_child(sun)
	cam = Camera3D.new(); cam.fov = 60.0; cam.far = 9000.0; root.add_child(cam); cam.current = true
	floor_ = StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(200, 2, 200); cs.shape = sh; floor_.add_child(cs)
	var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); mi.mesh = pm; mi.position.y = 1.0
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.55, 0.55, 0.52); mi.material_override = fm; floor_.add_child(mi)
	root.add_child(floor_)
	sky = ClassDB.instantiate(&"CitySky"); sky.call(&"set_crowd", crowd); sky.set(&"jet_every", Vector2(1e6, 1e6)); sky.set(&"liner_every", Vector2(1e6, 1e6)); root.add_child(sky)

func _shot(name: String) -> void:
	var img := root.get_viewport().get_texture().get_image()
	var p := "%s/%s.png" % [out, name]
	img.save_png(p); shots.append(p)
	print("SHOT %s" % p)

func _process(delta: float) -> bool:
	t += delta
	if k < 0:
		if t < 3.0: return false
		k = 0
	if k < ROUNDS.size():
		var nm: String = ROUNDS[k]
		if who < 0:
			crowd.set(&"hour", float(HOUR.get(nm, 11.5)))
			var d: Dictionary = crowd.call(&"place_round", Vector3(0, 0, -600), nm)
			if d.is_empty(): print("SHOT none for %s" % nm); k += 1; return false
			who = int(d.id); at = d.at; t0 = t
			floor_.position = Vector3(at.x, at.y - 1.0, at.z)
			cam.global_position = at + Vector3(0, 1.6, 4.0); cam.look_at(at + Vector3(0, 0.9, 0))      # (at once: a spot far from the camera is taken away before the next frame)
			return false
		# (in front of him, at eye height: his facing from the crowd)
		var yaw := 0.0
		for p: Dictionary in crowd.call(&"people_near", at, 3.0):
			if int(p.id) == who: yaw = float(p.yaw)
		var f := Vector3(sin(yaw), 0, cos(yaw))
		cam.global_position = at + f * 4.0 + Vector3(0, 1.6, 0) + Vector3(f.z, 0, -f.x) * 1.0
		cam.look_at(at + Vector3(0, 0.9, 0))
		if t - t0 < 4.5: return false
		var body := "no near body"
		for nb: Dictionary in crowd.call(&"near_bodies"):
			if int(nb.walker) == who: body = "near body, clip %s" % String(nb.clip)
		var where := "gone"
		for p: Dictionary in crowd.call(&"people_near", at, 30.0):
			if int(p.id) == who: where = "%.1f m from his spot, mode %d act %d" % [(p.at as Vector3).distance_to(at), int(p.mode), int(p.act)]
		print("SHOT %s: %s; %s; cast %s" % [nm, body, where, String(crowd.call(&"get_cast_of", who))])
		_shot("%02d_%s" % [k, nm])
		crowd.call(&"remove_walker", who)
		who = -1; k += 1; t0 = t
		return false
	var s: Dictionary = sky.call(&"get_state")
	var step := k - ROUNDS.size()
	if step == 0:      # a zeppelin from below, 400 m off
		var z: Vector3 = (s.zeppelin_at as Array)[0]
		cam.global_position = z + Vector3(250, -190, 300); cam.look_at(z)
		if t - t0 > 1.0: _shot("sky_zeppelin_starducks"); k += 1; t0 = t
	elif step == 1:
		var z: Vector3 = (s.zeppelin_at as Array)[1]
		cam.global_position = z + Vector3(-200, -190, 250); cam.look_at(z)
		if t - t0 > 1.0: _shot("sky_zeppelin_burgerkong"); k += 1; t0 = t; sky.call(&"pass_jet", true)
	elif step == 2:      # the jet low, 2 s before it is nearest
		var j: Vector3 = s.jet_at
		cam.global_position = Vector3(j.x, 2, j.z) + Vector3(60, 0, 60); cam.look_at(j)
		if t - t0 > 18.5: _shot("sky_jet_low"); k += 1; t0 = t; sky.call(&"pass_liner")
	elif step == 3:
		var l: Vector3 = s.liner_at
		cam.global_position = l + Vector3(120, -60, 160); cam.look_at(l)
		if t - t0 > 5.0: _shot("sky_airliner"); k += 1
	else:
		print("SHOTS %d" % shots.size()); quit(0); return true
	return false
