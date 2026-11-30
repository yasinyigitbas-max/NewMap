extends SceneTree
## PLAYTEST_R11 #3, indoors (Yasin, 30 Nov: "police officer sunk in the chair. its a game wide issue not one off").
## Opens one walk-in room on a flat floor (CityShops.open_room, as tests/people/test_shop_life.gd does), lets its people
## sit at its seats, and looks at each sitter from the side, windowed:
##   godot --path . --rendering-method mobile --resolution 1280x720 -s res://tests/people/chair_watch.gd -- [--room=pd_v_se] [--out=OUT/chair_watch]
## For each sitter one line: his body, his hips' height over the floor and over the seat under him (a ray straight
## down at his place, from the finished pose), and a picture from his side at seat height.
var crowd: Node3D
var shops: Node
var player: CharacterBody3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var xf := Transform3D.IDENTITY
var opt := {"room": "pd_v_se", "out": "OUT/chair_watch"}
var sitters: Array = []
var si := 0
var final := {}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and "=" in a: opt[a.substr(2).get_slice("=", 0)] = a.get_slice("=", 1)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 120); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 18)
	root.add_child(crowd)
	shops = ClassDB.instantiate(&"CityShops")
	root.add_child(shops)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-60, 30, 0); root.add_child(sun)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.5, 0.55, 0.6)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.85, 0.85, 0.85); env.ambient_light_energy = 1.0
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	cam = Camera3D.new(); cam.fov = 60.0; cam.near = 0.05; cam.position = Vector3(0, 40, -620); root.add_child(cam); cam.current = true

func _say(s: String) -> void: print("CHAIR ", s)

# (the study: "the final pose is available only when the `skeleton_updated` or `modification_processed` signals fire")
func _bone(body: Node, nm: String) -> Vector3:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		var b := sk.find_bone(nm)
		if b < 0: continue
		if not sk.has_meta(&"watched"):
			sk.set_meta(&"watched", true)
			sk.skeleton_updated.connect(func() -> void:
				var d := {}
				for k in sk.get_bone_count(): d[sk.get_bone_name(k)] = (sk.global_transform * sk.get_bone_global_pose(k)).origin
				final[sk.get_instance_id()] = d)
		var fd: Dictionary = final.get(sk.get_instance_id(), {})
		return fd.get(nm, (sk.global_transform * sk.get_bone_global_pose(b)).origin)
	return Vector3(NAN, NAN, NAN)

func _who(body: Node) -> String:
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		if mi.skin != null and mi.mesh.resource_path != "": return mi.mesh.resource_path.get_file().get_slice(".", 0)
	return "?"

func _physics_process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 4.0: return false
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(0, 0, -620), 300.0)
			var spot: Vector3 = pv.at
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(200, 2, 200); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			var back: Vector3 = -(pv.get("edge", Vector3(1, 0, 0)) as Vector3)
			xf = Transform3D(Basis(Vector3.UP, atan2(-back.x, -back.z)), spot + back * 7.0)
			player = ClassDB.instantiate(&"CityPlayer"); root.add_child(player)
			player.global_position = spot + Vector3(0, 0.1, 0)
			# (Yasin, 30 Nov: "thats the old character in the window, never use it again") the new character, always
			player.call(&"set_traversal", true)
			crowd.call(&"set_player", player)
			shops.call(&"set_world", crowd, player)
			_say("room %s opens: %s" % [opt.room, str(shops.call(&"open_room", String(opt.room), xf))])
			crowd.call(&"set_trav_people", true)
			step = 1; t0 = t
		1:
			if t - t0 < 6.0: return false
			var a: Array = shops.call(&"shops_info")
			if a.is_empty(): _say("no shop"); quit(1); return true
			sitters = (a[0] as Dictionary).get("sitters", [])
			_say("%d sitting" % sitters.size())
			if sitters.is_empty(): quit(1); return true
			si = 0; step = 2; t0 = t
		2:
			if si >= sitters.size() or si >= 6: quit(0); return true
			var w := int((sitters[si] as Dictionary).walker)
			var me: Dictionary = {}
			for p: Dictionary in crowd.call(&"people_near", xf.origin, 40.0):
				if int(p.id) == w: me = p
			if me.is_empty(): si += 1; return false
			var at: Vector3 = me.at
			var f := Vector3(sin(float(me.yaw)), 0, cos(float(me.yaw)))
			var side := Vector3(f.z, 0, -f.x)
			cam.global_position = at + side * 1.9 + f * 0.4 + Vector3(0, 0.75, 0)
			cam.look_at(at + f * 0.2 + Vector3(0, 0.6, 0), Vector3.UP)
			if t - t0 < 2.5: return false
			var body: Node3D = crowd.call(&"trav_body_of", w)
			var q := PhysicsRayQueryParameters3D.create(at + Vector3(0, 1.2, 0), at - Vector3(0, 0.3, 0))
			if body: q.exclude = [body.get_rid()]
			var h := cam.get_world_3d().direct_space_state.intersect_ray(q)
			var seat_y: float = (h.position as Vector3).y if not h.is_empty() else NAN
			var line := "sitter %d walker %d act %d" % [si, w, int(me.act)]
			if body:
				var hips := _bone(body, "mixamorig_Hips")
				line += "  body %s  hips over floor %.3f  seat (ray) %.3f over floor  hips over seat %+.3f" % [_who(body), hips.y - xf.origin.y, seat_y - xf.origin.y, hips.y - seat_y]
			else: line += "  no full body"
			_say(line)
			var dir := ProjectSettings.globalize_path("res://" + String(opt.out)); DirAccess.make_dir_recursive_absolute(dir)
			root.get_viewport().get_texture().get_image().save_png(dir + "/%s_sitter%d.png" % [opt.room, si])
			si += 1; t0 = t
	return false
