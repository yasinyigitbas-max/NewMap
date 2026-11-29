extends SceneTree
## The chains' clerks in their uniforms (29 Nov, Yasin: "do all of the uniforms and put them behind the counters"),
## headless, with the new people on (CityCrowd.set_trav_people: res://traversal/ must be there, sync_to_game.sh):
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_shop_staff.gd [-- --rooms=kfp_ad5ne,m5_ad3se]
## For each room (a chain's room of traffic/room_people.json) set down by a pavement as test_shops.gd does: 1) a cashier
## stands at the staff spot; 2) he is drawn as his own new body (CityCrowd.staff_bodies), the cast's shop clerk the shop
## chose (npc_09 or npc_10; a room's own staff_cast: the police desk's officer, the nurse) 3) wearing the chain's uniform (assets/people/uniforms/<chain>/<npc>_basecolor.jpg) on every
## surface; 4) the room closed, his body is gone.
var crowd: Node3D
var shops: Node
var player: CharacterBody3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var rooms: PackedStringArray = ["kfp_ad5ne", "m5_ad3se", "sd_b_nw", "wc_hs_b2"]
var ri := 0
var spot := Vector3.ZERO
var xf := Transform3D()
var people := {}
var shot_dir := ""      # --shot=DIR: a picture of each clerk from the queue spot (needs a renderer: xvfb-run, opengl3)

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--rooms="): rooms = a.trim_prefix("--rooms=").split(",")
		if a.begins_with("--shot="): shot_dir = a.trim_prefix("--shot=")
	if not ClassDB.class_exists(&"CityShops") or not ClassDB.class_exists(&"TravBody"):
		print("STAFF ERROR the native module (with the traversal classes) is not built"); print("RESULT FAIL"); quit(1); return
	people = JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/traffic/room_people.json")).rooms
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 250); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 18)
	root.add_child(crowd)
	shops = ClassDB.instantiate(&"CityShops")
	root.add_child(shops)
	cam = Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	if shot_dir != "":
		var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.66, 0.7)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.6
		var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
		var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 30, 0); root.add_child(sun)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("STAFF   %s: %s" % ["ok" if ok else "FAIL", what])

func _staff_node() -> Node:
	for c in crowd.get_children():
		if String(c.name).begins_with("TravStaff") and not c.is_queued_for_deletion(): return c
	return null

func _physics_process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 5.0: return false
			crowd.call(&"set_trav_people", true)
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(0, 0, -620), 300.0)
			if not bool(pv.get("ok", false)): _check(false, "no pavement"); step = 9; return false
			spot = pv.at
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(200, 2, 200); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			var edge: Vector3 = pv.get("edge", Vector3(1, 0, 0))
			var back := -edge
			xf = Transform3D(Basis(Vector3.UP, atan2(-back.x, -back.z)), spot + back * 7.0)
			player = ClassDB.instantiate(&"CityPlayer"); root.add_child(player)
			player.global_position = spot + Vector3(0, 0.1, 0)
			crowd.call(&"set_player", player)
			shops.call(&"set_world", crowd, player)
			step = 1
		1:      # the next room
			if ri >= rooms.size(): step = 9; return false
			var room := rooms[ri]
			# (the room's own frame: its staff spot is where the room puts it; the frame shifted so that spot is 4 m behind
			# the pavement point, on the test's floor and in the camera)
			_check(bool(shops.call(&"open_room", room, xf)), "%s opens (%s)" % [room, String((people.get(room, {}) as Dictionary).get("chain", "no chain"))])
			var inf: Array = shops.call(&"shops_info")
			if inf.size() > 0: cam.global_position = (inf[0].staff as Vector3) + Vector3(0, 6, 3); cam.look_at(inf[0].staff, Vector3.UP)
			step = 2; t0 = t
		2:
			if t - t0 < 3.0: return false
			var room := rooms[ri]
			var chain := String((people.get(room, {}) as Dictionary).get("chain", ""))
			var inf: Array = shops.call(&"shops_info")
			var cash := int(inf[0].get("cashier", -1)) if inf.size() > 0 else -1
			_check(cash >= 0, "%s: a cashier" % room)
			if cash >= 0:
				var at: Vector3 = crowd.call(&"walker_at", cash)
				_check(at.distance_to(inf[0].staff) < 0.6, "%s: at the staff spot (%.2f m off)" % [room, at.distance_to(inf[0].staff)])
			_check(int(crowd.call(&"staff_bodies")) == 1, "%s: drawn as a body of his own (%d)" % [room, int(crowd.call(&"staff_bodies"))])
			# (29 Nov, Yasin: "did you animate the clerks?") behind the counter he moves with the shop's own clip (CityShops:
			# ual/Counter_Idle_Loop), the pose copied onto his body - not the new body's plain idle
			_check(int(crowd.call(&"staff_posed")) == 1, "%s: moves with the counter's clip (the pose copy: %d)" % [room, int(crowd.call(&"staff_posed"))])
			var sn := _staff_node()
			# every surface drawn with the body's own picture must now draw the uniform; anything else he holds keeps its own
			var npc := ""; var dressed := 0; var bare := 0; var other := 0; var tex := ""
			if sn:
				var ch: Node = sn.get_node_or_null("Character")
				if ch: npc = String(ch.get("model_path")).get_file().get_basename()
				var want := "res://assets/people/uniforms/%s/%s_basecolor.jpg" % [chain, npc] if chain != "" else "-"
				for mi: MeshInstance3D in sn.find_children("*", "MeshInstance3D", true, false):
					if mi.mesh == null: continue
					for k in mi.get_surface_override_material_count():
						var m := mi.get_active_material(k) as BaseMaterial3D
						var p := m.albedo_texture.resource_path if m and m.albedo_texture else ""
						if p == want: dressed += 1; tex = p
						elif p.get_file().begins_with(npc + "_basecolor"): bare += 1
						else: other += 1
			_check(sn != null and sn.visible, "%s: his body is shown (%s)" % [room, npc])
			# (29 Nov) a room that names its staff (staff_cast: the police desk's officers, the nurse): one of them, in the
			# body's own clothes; any other room: the cast's shop clerk in the chain's uniform
			var looks: Array = (people.get(room, {}) as Dictionary).get("staff_cast", [])
			if not looks.is_empty():
				var want_npcs := looks.map(func(l): return String(l.npc))
				_check(want_npcs.has(npc), "%s: the body is the room's own (%s of %s)" % [room, npc, str(want_npcs)])
				_check(dressed == 0 and bare > 0, "%s: in the body's own uniform (%d surfaces of it)" % [room, bare])
			else:
				_check(npc == "npc_09" or npc == "npc_10", "%s: the body is a shop clerk's (%s)" % [room, npc])
				_check(dressed > 0 and bare == 0, "%s: in the %s uniform (%d surfaces in it, %d still in his own clothes, %d other things) %s" % [room, chain, dressed, bare, other, tex])
			if shot_dir != "" and inf.size() > 0:
				var q: Vector3 = inf[0].queue; var st: Vector3 = inf[0].staff
				var away := (q - st); away.y = 0; away = away.normalized()
				var side := away.cross(Vector3.UP).normalized()      # (from beside the counter: the queue spot has a customer in it)
				cam.global_position = st + side * 2.2 + away * 0.9 + Vector3(0, 1.5, 0); cam.look_at(st + Vector3(0, 1.0, 0), Vector3.UP); cam.fov = 50; cam.current = true      # (the player brings his own camera)
				step = 6; t0 = t; return false
			step = 3; t0 = t
		6:      # the picture, a moment after the camera came down
			if t - t0 < 0.5: return false
			DirAccess.make_dir_recursive_absolute(shot_dir)
			root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join(rooms[ri] + ".png"))
			step = 3; t0 = t
		3:      # close it: the room leaves (as CityRooms puts it to sleep) - a new CityShops without it
			if t - t0 < 0.2: return false
			shops.queue_free()
			step = 4; t0 = t
		4:
			if t - t0 < 1.0: return false
			_check(int(crowd.call(&"staff_bodies")) == 0 and _staff_node() == null, "%s: closed, his body is gone" % rooms[ri])
			shops = ClassDB.instantiate(&"CityShops"); root.add_child(shops)
			shops.call(&"set_world", crowd, player)
			ri += 1
			step = 1
		9:
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(1 if fails else 0)
			return true
	return false
