extends SceneTree
## Clothes of many colours (30 Nov), pictures and a count for Yasin. Needs a renderer (not --headless):
##   xvfb-run -a godot --rendering-driver vulkan --path . -s res://tests/people/clothes_shots.gd -- --out=DIR
## A busy pavement (a street performer's spot nearest the centre, the performer taken away) and people set down along it
## (4-8 m: full bodies, 12-22 m: middle figures, 32-60 m: far cards); each view with the clothes as made (clothes_dye off)
## and re-dyed (on), 0.6 s apart: view 0 all three, view 1 the middle figures (narrow lens), view 2 the far cards.
## The count: of the walkers, how many are dyed, how many wear a uniform body (never dyed) and whether any uniform body
## got a colour (must be 0): RESULT PASS / FAIL.

var crowd: Node
var cam: Camera3D
var floor_: StaticBody3D
var out := "user://clothes_shots"
var at := Vector3.ZERO
var t := 0.0
var step := 0
var t0 := 0.0
var fails := PackedStringArray()

const UNIFORM := ["police_officer_man", "police_officer_woman", "shop_clerk_woman", "shop_clerk_man", "construction_worker", "nurse", "paramedic",
	"firefighter", "courier", "cook", "waitress", "bartender", "mechanic", "street_sweeper", "security_guard", "lifeguard", "navy_sailor", "mime", "hobo", "beggar", "taxi_driver"]

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.substr(6)
	DirAccess.make_dir_recursive_absolute(out)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 220); crowd.set(&"hour", 12.0); crowd.set(&"near_max", 10)
	crowd.set_meta(&"local_peds", true)
	crowd.set_meta(&"clothes_dye", false)
	crowd.call(&"set_weekday", 2)
	root.add_child(crowd)
	var env := WorldEnvironment.new(); var e := Environment.new()
	var sk := Sky.new(); sk.sky_material = ProceduralSkyMaterial.new(); e.sky = sk; e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.environment = e; root.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); root.add_child(sun)
	cam = Camera3D.new(); cam.fov = 60.0; cam.far = 3000.0; root.add_child(cam); cam.current = true
	floor_ = StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(400, 2, 400); cs.shape = sh; floor_.add_child(cs)
	var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); mi.mesh = pm; mi.position.y = 1.0
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.55, 0.55, 0.52); mi.material_override = fm; floor_.add_child(mi)
	mi.visible = false      # (the streets are not flat: a drawn floor hid the people on lower ground; its collision holds the full bodies)
	root.add_child(floor_)

func _shot(name: String) -> void:
	var img := root.get_viewport().get_texture().get_image()
	img.save_png("%s/%s.png" % [out, name]); print("SHOT %s/%s.png" % [out, name])

var placed: Array[int] = []
var yaw := 0.0

## people set down on the pavement round the spot, in three bands seen along one way: 4-8 m (full bodies), 12-22 m (middle
## figures), 32-60 m (far cards); each one stays where he is put
func _place() -> void:
	var pts: PackedVector3Array = crowd.call(&"walk_points", 1.5)
	var near_pts: Array[Vector3] = []
	for p in pts:
		var d := Vector2(p.x - at.x, p.z - at.z).length()
		if d > 3.5 and d < 62.0: near_pts.append(p)
	var best := -1
	for k in 24:      # the way that sees the most pavement
		var a := TAU * k / 24.0; var c := 0
		for p in near_pts:
			var r := atan2(p.x - at.x, p.z - at.z) - a
			r = wrapf(r, -PI, PI)
			if absf(r) < 0.35: c += 1
		if c > best: best = c; yaw = a
	var bands := [[4.0, 8.0, 7], [12.0, 22.0, 10], [32.0, 60.0, 12]]
	var rng := RandomNumberGenerator.new(); rng.seed = 7
	for b: Array in bands:
		var cand: Array[Vector3] = []
		for p in near_pts:
			var d := Vector2(p.x - at.x, p.z - at.z).length()
			if d < b[0] or d > b[1]: continue
			if absf(wrapf(atan2(p.x - at.x, p.z - at.z) - yaw, -PI, PI)) < 0.33: cand.append(p)
		cand.shuffle()
		var got := 0
		for p in cand:
			if got >= b[2]: break
			var id := int(crowd.call(&"place_walker", p, rng.randi() & 0x7FFFFFFF))
			if id < 0: continue
			crowd.call(&"stay", id, 100000.0)
			placed.append(id); got += 1
	print("CLOTHES placed %d people (yaw %.0f deg)" % [placed.size(), rad_to_deg(yaw)])

func _look(k: int) -> void:
	cam.fov = 60.0 if k == 0 else 14.0
	cam.global_position = at + Vector3(0, 1.7, 0)
	var dist: float = [20.0, 17.0, 45.0][k]
	cam.look_at(at + Vector3(sin(yaw) * dist, 1.0 if k > 0 else 1.2, cos(yaw) * dist))

func _count() -> void:
	var n := 0; var dyed := 0; var uni := 0; var uni_dyed := 0
	var tops := {}
	var roles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://characters/meshy_far/npc_roles.json"))
	var no_body := 0
	for p: Dictionary in crowd.call(&"people_near", at, 400.0):
		var id := int(p.id)
		var body := String(crowd.call(&"get_cast_of", id))      # (his body, npc_NN; its role in npc_roles.json)
		var role := String((roles.get(body, {}) as Dictionary).get("role", ""))
		if role == "": no_body += 1
		var code := int(crowd.call(&"get_dye_code", id))
		if code < 0: continue
		n += 1
		var u := role in UNIFORM
		if u: uni += 1
		if code > 0:
			dyed += 1; tops[code % 24 + 100 * (code / 24 % 16)] = true
			if u: uni_dyed += 1; fails.append("%s (walker %d) is dyed (%d)" % [role, id, code])
	print("CLOTHES %d walkers: %d re-dyed (%.0f%%), %d different colour pairs; %d in a uniform body, %d of them dyed; %d without a body of the cast" % [n, dyed, 100.0 * dyed / maxf(n, 1), tops.size(), uni, uni_dyed, no_body])
	if uni == 0: fails.append("no uniform body seen: the check of the uniforms saw nothing")
	if n < 50: fails.append("only %d walkers" % n)
	if dyed < (n - uni) / 3: fails.append("only %d of %d re-dyed" % [dyed, n])

func _process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 1.0: return false
			crowd.call(&"set_trav_people", true)      # (after the crowd's first frames, as tests/people/tier_shots.gd: the far and middle tiers come with it)
			if t < 2.0: return false
			var d: Dictionary = crowd.call(&"place_round", Vector3(0, 0, -600), "dancer")
			if d.is_empty(): print("CLOTHES no busy spot"); quit(1); return true
			at = d.at; crowd.call(&"remove_walker", int(d.id))
			floor_.position = Vector3(at.x, at.y - 1.1, at.z)
			_place(); _look(0); step = 1; t0 = t
		1, 2, 3:
			var k := step - 1
			_look(k)
			if t - t0 < (8.0 if k == 0 else 0.8): return false
			crowd.set_meta(&"clothes_dye", false)
			if t - t0 < (8.6 if k == 0 else 1.4): return false
			_shot("view_%d_off" % k)
			step += 10; t0 = t
		11, 12, 13:
			crowd.set_meta(&"clothes_dye", true)
			if t - t0 < 0.6: return false
			_shot("view_%d_on" % (step - 11))
			if step == 11: _count()
			step = step - 9; t0 = t
		4:
			print("CLOTHES %s" % ("RESULT PASS" if fails.is_empty() else "RESULT FAIL: " + "; ".join(fails)))
			quit(0 if fails.is_empty() else 1); return true
	return false
