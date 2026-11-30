extends SceneTree
## Package A of the R11 play test (reports/PLAYTEST_R11.md, reports/PLAYTEST_A.md): people's bodies on things, in the
## real rooms. Headless (numbers) or with pictures:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_bodies_on_things.gd [-- --rooms=a,b --only=staff]
##   xvfb-run -a godot --rendering-driver vulkan --fixed-fps 60 --path . -s res://tests/people/test_bodies_on_things.gd -- --shots=DIR
## Needs res://traversal/ (bash tools/traversal/sync_to_game.sh) and the native module with the traversal classes.
## Each room of traffic/room_people.json named is set down by a pavement as the game does (its .scn, and its collision as
## the bake makes it: _room_meta in tools/city/bake/bake_runtime.gd - the floor, the inner walls, a box for every piece of
## furniture), then CityShops opens it: the clerk at the staff spot, people already sitting on its seats. For every new
## body drawn (the crowd's TravNpc / TravStaff nodes), measured on its drawn bones:
##  - FEET: the lower foot (ankle bone) against the floor under it: under the floor = sunk (Yasin, #12: "sunk to the floor")
##  - SEAT: a sitter's hip joints (the thighs' top) against the surface under them: below it = sunk into the seat (#3);
##    nothing under them within 0.25 m of the joints = sitting on nothing (#10)
##  - PROP: a standing body whose hips are inside a piece of furniture's box (#13: "woman trapped inside prop")
## One line per body; RESULT PASS when none is sunk, none sits on nothing and none is inside a prop.
var crowd: Node3D
var shops: Node
var player: CharacterBody3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var rooms: PackedStringArray = ["sd_b_nw", "vt_b_ne", "pd_v_se"]
var ri := 0
var spot := Vector3.ZERO
var xf := Transform3D()
var people := {}
var shot_dir := ""
var room_node: Node3D
var room_col: StaticBody3D
var boxes: Array = []      # [AABB in world (the box of a piece of furniture, axis-aligned in the room frame), its transform]
var lines: Array = []
var targets: Array = []     # [name, body position, its facing] for the close-up pictures
var ti := 0

const SEAT_SUNK := 0.02      # the hip joints may be this far below the seat's top (m): the thigh's own flesh is ~0.07 m
const SEAT_AIR := 0.25       # ... and at most this far above it (more: sitting on nothing)
const FOOT_SUNK := 0.02      # the ankle bone may be this far below the floor (it is ~0.07 m over the sole)

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--rooms="): rooms = a.trim_prefix("--rooms=").split(",")
		if a.begins_with("--shots="): shot_dir = a.trim_prefix("--shots=")
	if not ClassDB.class_exists(&"CityShops") or not ClassDB.class_exists(&"TravBody"):
		print("ONTHINGS ERROR the native module (with the traversal classes) is not built"); print("RESULT FAIL"); quit(1); return
	people = JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/traffic/room_people.json")).rooms
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 250); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 18)
	crowd.set_meta(&"trav_fixed_clock", true)
	root.add_child(crowd)
	shops = ClassDB.instantiate(&"CityShops")
	root.add_child(shops)
	cam = Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.66, 0.7)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); sun.light_energy = 0.8; root.add_child(sun)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("ONTHINGS  %s: %s" % ["ok" if ok else "FAIL", what])

func _rel(n: Node3D, top: Node3D) -> Transform3D:
	var x := Transform3D()
	var c: Node = n
	while c != null and c != top:
		if c is Node3D: x = (c as Node3D).transform * x
		c = c.get_parent()
	return x

func _box_faces(a: Vector3, b: Vector3, x: Transform3D) -> PackedVector3Array:
	var f := PackedVector3Array()
	var c := [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z), Vector3(a.x, b.y, a.z), Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
	for quad: Array in [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]:
		f.append(x * c[quad[0]]); f.append(x * c[quad[1]]); f.append(x * c[quad[2]])
		f.append(x * c[quad[0]]); f.append(x * c[quad[2]]); f.append(x * c[quad[3]])
	return f

## the room and its collision, as the game's bake makes it (_room_meta): the floor, the inner walls, a box per prop
func _room_in(nm: String) -> void:
	room_node = (load("res://map_dc/coronado/city_kit/interiors/rooms/%s.scn" % nm) as PackedScene).instantiate()
	room_node.transform = xf
	root.add_child(room_node)
	var faces := PackedVector3Array()
	faces.append_array(_box_faces(Vector3(-40, -1, -40), Vector3(40, 0, 40), Transform3D()))      # the floor (the room's own box bottom)
	for sd: Array in room_node.get_meta(&"solids", []):
		faces.append_array(_box_faces(Vector3(float(sd[0]), 0.0, float(sd[1])), Vector3(float(sd[2]), float(sd[4]) if sd.size() > 4 else 2.8, float(sd[3])), Transform3D()))
	boxes.clear()
	var props := room_node.get_node_or_null(^"Props")
	if props:
		for n: Node in props.find_children("*", "GeometryInstance3D", true, false):
			var nxf := _rel(n as Node3D, room_node)
			var bl: Array = []
			if n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh and (n as MultiMeshInstance3D).multimesh.mesh:
				var mm := (n as MultiMeshInstance3D).multimesh
				for i in mm.instance_count: bl.append([mm.mesh.get_aabb(), nxf * mm.get_instance_transform(i), String(n.name)])
			elif n is MeshInstance3D and (n as MeshInstance3D).mesh:
				bl.append([(n as MeshInstance3D).mesh.get_aabb(), nxf, String(n.name)])
			for bx: Array in bl:
				_exact((n as MeshInstance3D).mesh if n is MeshInstance3D else (n as MultiMeshInstance3D).multimesh.mesh, xf * (bx[1] as Transform3D), String(bx[2]))
				var ab: AABB = bx[0]
				if ab.size.y < 0.25: continue
				faces.append_array(_box_faces(ab.position, ab.end, bx[1]))
				boxes.append(bx)
	var cs := ConcavePolygonShape3D.new(); cs.backface_collision = true; cs.set_faces(faces)
	room_col = StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = cs; room_col.add_child(c)
	room_col.name = "room_col"; room_node.add_child(room_col)      # (as CityRooms has it: the room's node, its collision body "room_col" under it)
	_exact_floor(xf.origin.y)
	var shell := room_node.get_node_or_null(^"shell") as MeshInstance3D      # (the drawn floor: 23 of 55 rooms draw it 0.2-1.3 m over the room's origin)
	if shell: _exact(shell.mesh, xf * _rel(shell, room_node), "shell")

## (the test's own measure, not the game's) each piece of furniture's real shape on layer 2: the seat's top, the floor
var exact: Array = []
func _exact(m: Mesh, x: Transform3D, nm := "") -> void:
	if m == null: return
	var sb := StaticBody3D.new(); sb.collision_layer = 2; sb.collision_mask = 0; sb.name = nm
	var c := CollisionShape3D.new(); var sh := m.create_trimesh_shape()
	if sh == null: return
	(sh as ConcavePolygonShape3D).backface_collision = true
	c.shape = sh; sb.add_child(c); sb.transform = x; root.add_child(sb); exact.append(sb)
func _exact_floor(y: float) -> void:
	var sb := StaticBody3D.new(); sb.collision_layer = 2; sb.collision_mask = 0
	var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(200, 1, 200); c.shape = b; sb.add_child(c)
	sb.position = Vector3(xf.origin.x, y - 0.5, xf.origin.z); root.add_child(sb); exact.append(sb)

func _ray(from: Vector3, to: Vector3, mask := 1) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, mask)
	return root.get_world_3d().direct_space_state.intersect_ray(q)

func _bodies() -> Array:
	var l := []
	for c in crowd.get_children():
		var nm := String(c.name)
		if (nm.begins_with("TravNpc") or nm.begins_with("TravStaff")) and (c as Node3D).visible and not c.is_queued_for_deletion(): l.append(c)
	return l

func _bone(sk: Skeleton3D, n: String) -> Vector3:
	var b := sk.find_bone("mixamorig_" + n)
	if b < 0: b = sk.find_bone("mixamorig:" + n)
	return sk.global_transform * sk.get_bone_global_pose(b).origin if b >= 0 else Vector3(0, -1e9, 0)

## the props' boxes a point is inside (in the room's frame), the counter's top excepted (the clerk's hands rest on it)
func _inside_prop(p: Vector3) -> String:
	for bx: Array in boxes:
		var ab: AABB = bx[0]
		var lp: Vector3 = (xf * (bx[1] as Transform3D)).affine_inverse() * p
		if ab.grow(-0.02).has_point(lp): return String(bx[2])
	return ""

func _measure(room: String) -> void:
	var walkers: Array = crowd.call(&"near_bodies")
	var floor_y := xf.origin.y
	for b: Node3D in _bodies():
		var ch: Node = b.get_node_or_null("Character")
		var sk: Skeleton3D = ch.get("skel") if ch else null
		if sk == null: continue
		# whose body: the nearest walker shown
		var act := -1; var wk := -1; var best := 9.0
		for w: Dictionary in walkers:
			var d := Vector2((w.at as Vector3).x - b.global_position.x, (w.at as Vector3).z - b.global_position.z).length()
			if d < best: best = d; act = int(w.act); wk = int(w.walker)
		var hips := _bone(sk, "Hips")
		var lu := _bone(sk, "LeftUpLeg"); var ru := _bone(sk, "RightUpLeg")
		var lf := _bone(sk, "LeftFoot"); var rf := _bone(sk, "RightFoot")
		var joints := (lu + ru) * 0.5
		var model := String(ch.get("model_path")).get_file().get_basename()
		var clip := ""
		var fmode := -1; var phys := false; var pel := Vector3.ZERO
		for w: Dictionary in walkers: if int(w.walker) == wk: clip = String(w.clip); fmode = int(w.figure_mode); phys = bool(w.in_physical_body); pel = w.pelvis
		var copy := b.process_mode == Node.PROCESS_MODE_DISABLED      # (the pose copy stops the body's own processing)
		var tag := "%s %s %s walker %d act %d %s %s" % [room, b.name, model, wk, act, "copy" if copy else "own", clip]
		if b.has_meta(&"copy_dy"): tag += " (lift %s)" % str(b.get_meta(&"copy_dy"))
		var off := b.global_transform.affine_inverse() * joints
		tag += " {hip joints from his feet's spot: side %.2f, ahead %.2f}" % [off.x, -off.z]
		tag += " [figure mode %d%s, old pelvis %.2f over the room floor, body at %.2f]" % [fmode, " physical" if phys else "", pel.y - floor_y, b.global_position.y - floor_y]
		var f0 := fails
		# the floor under the lower foot
		var low := lf if lf.y < rf.y else rf
		# the drawn floor under him: the room's shell (or the test's floor outside it); the room's collision floor is the bake's,
		# at the room's origin - where the two differ, standing on the collision floor is not package A's to fix: told apart
		var fh := _ray(Vector3(low.x, floor_y + 1.6, low.z), Vector3(low.x, floor_y - 0.5, low.z), 2)
		var drawn: float = floor_y
		if not fh.is_empty() and String((fh.collider as Node).name) == "shell": drawn = (fh.position as Vector3).y
		var fy := floor_y
		var ch2 := _ray(Vector3(low.x, low.y + 0.25, low.z), low - Vector3(0, 1.0, 0), 1)      # (the collision floor he stands on)
		if not ch2.is_empty() and absf((ch2.position as Vector3).y - floor_y) < 0.05: fy = (ch2.position as Vector3).y
		if absf(drawn - fy) > 0.05: print("ONTHINGS  note: %s: the drawn floor is %.2f m over the room's collision floor here (the bake's room collision: not package A)" % [tag, drawn - fy])
		var sitting := hips.y - minf(lf.y, rf.y) < 0.55      # (the hips within 0.55 m of the feet: down, not standing)
		var seat_line := ""
		if sitting and joints.y - fy > 0.25:
			# a seat under the thighs: the surface under the hip joints (starting 0.3 m over them)
			var sh := _ray(joints + Vector3(0, 0.15, 0), joints - Vector3(0, 0.8, 0), 2)
			var sy: float = (sh.position as Vector3).y if not sh.is_empty() else -1e9
			var gap := joints.y - sy
			seat_line = "hip joints %.3f m over the seat's top (%.2f over the floor)" % [gap, sy - fy] if sy > -1e8 else "no seat under the hips"
			_check(sy > -1e8 and sy - fy > 0.2 and gap >= -SEAT_SUNK and gap <= SEAT_AIR, "%s: SEAT %s" % [tag, seat_line])
		elif sitting:
			_check(joints.y - fy >= 0.04, "%s: DOWN on the floor, hip joints %.3f m over it" % [tag, joints.y - fy])
		_check(low.y - fy >= -FOOT_SUNK, "%s: FEET lower ankle %.3f m over the floor" % [tag, low.y - fy])
		var pr := _inside_prop(hips) if not sitting else ""
		_check(pr == "", "%s: PROP hips inside a piece of furniture: %s" % [tag, pr if pr != "" else "none"])
		if (fails > f0 or sitting) and targets.size() < 40: targets.append(["%s_w%d" % [room, wk], b.global_position, -b.global_transform.basis.z])

func _physics_process(delta: float) -> bool:
	t += delta
	match step:
		0:
			if t < 5.0: return false
			crowd.call(&"set_trav_people", true)
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(0, 0, -620), 300.0)
			if not bool(pv.get("ok", false)): _check(false, "no pavement"); step = 9; return false
			spot = pv.at
			var edge: Vector3 = pv.get("edge", Vector3(1, 0, 0))
			var back := -edge
			xf = Transform3D(Basis(Vector3.UP, atan2(-back.x, -back.z)), spot + back * 12.0 + Vector3(0, 0.02, 0))
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(200, 2, 200); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			player = ClassDB.instantiate(&"CityPlayer"); root.add_child(player)
			player.global_position = spot + Vector3(0, 0.1, 0)
			crowd.call(&"set_player", player)
			shops.call(&"set_world", crowd, player)
			step = 1
		1:
			if ri >= rooms.size(): step = 9; return false
			_room_in(rooms[ri])
			_check(bool(shops.call(&"open_room", rooms[ri], xf)), "%s opens" % rooms[ri])
			var inf: Array = shops.call(&"shops_info")
			if inf.size() > 0: player.global_position = (inf[0].queue as Vector3) + Vector3(0, 0.1, 0)      # (the player at the queue: the room's people are near him)
			cam.global_position = xf * Vector3(0, 6.0, 0.01); cam.look_at(xf.origin, Vector3.UP)      # (the camera over the room: who is near is drawn as a body)
			step = 2; t0 = t
		2:
			if t - t0 < 6.0: return false
			var inf0: Array = shops.call(&"shops_info")
			if inf0.size() > 0: print("ONTHINGS  %s: staff spot %s (moved: %s); seats' tops measured %s, none found %s" % [rooms[ri], str(inf0[0].staff), str(inf0[0].get("staff_moved", "-")), str(inf0[0].get("seat_tops_sent", "-")), str(inf0[0].get("seat_tops_none", "-"))])
			if inf0.size() > 0:
				for e: Dictionary in inf0[0].sitters:
					var wa: Vector3 = crowd.call(&"walker_at", int(e.walker))
					var sp: Vector3 = e.get("at", Vector3.ZERO)
					var eh := _ray(sp + Vector3(0, 1.2, 0), sp - Vector3(0, 0.5, 0), 2)
					print("ONTHINGS     the real surface there: %s" % ("%.2f (%s)" % [(eh.position as Vector3).y - xf.origin.y, (eh.collider as Node).name] if not eh.is_empty() else "none"))
					print("ONTHINGS  %s: sitter %d at seat %d: seat %s top %.2f over the floor, his walker %.2f m from it" % [rooms[ri], int(e.walker), int(e.seat), str(e.get("at", "-")), float(e.get("top", 0.0)) - xf.origin.y, wa.distance_to(e.get("at", wa)) if e.has("at") else -1.0])
			_measure(rooms[ri])
			if shot_dir != "":
				var inf: Array = shops.call(&"shops_info")
				var st: Vector3 = inf[0].staff; var q: Vector3 = inf[0].queue
				var away := (q - st); away.y = 0; away = away.normalized()
				var side := away.cross(Vector3.UP).normalized()
				cam.global_position = st + side * 2.4 + away * 1.6 + Vector3(0, 1.9, 0); cam.look_at(st + Vector3(0, 0.8, 0), Vector3.UP); cam.fov = 60; cam.current = true
				step = 6; t0 = t; return false
			if targets.size() > 0 and shot_dir == "": targets.clear()
			step = 3; t0 = t
		6:
			if t - t0 < 0.4: return false
			DirAccess.make_dir_recursive_absolute(shot_dir)
			root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join(rooms[ri] + "_staff.png"))
			step = 7; t0 = t; ti = 0
		7:      # a close-up of each body flagged or sitting: from beside him and a little in front, at chest height
			if ti > 0 and t - t0 < 0.3: return false
			if ti > 0: root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join(String(targets[ti - 1][0]) + ".png"))
			if ti >= targets.size(): targets.clear(); step = 3; t0 = t; return false
			var p: Vector3 = targets[ti][1]; var fw: Vector3 = targets[ti][2]; fw.y = 0; fw = fw.normalized() if fw.length() > 0.1 else Vector3(0, 0, 1)
			var sd := fw.cross(Vector3.UP).normalized()
			var best_c := p + fw * 1.6 + sd * 1.4 + Vector3(0, 1.25, 0); var best_l := -1.0
			for k in 8:      # (the side with the longest free line to him: not inside a wall or a cabinet)
				var a := k * TAU / 8.0
				var dir := (fw * cos(a) + sd * sin(a)).normalized()
				var want := p + dir * 2.0 + Vector3(0, 1.3, 0)
				var h := _ray(p + Vector3(0, 0.9, 0), want)
				var l := 2.0 if h.is_empty() else (h.position as Vector3).distance_to(p + Vector3(0, 0.9, 0)) - 0.1
				if cos(a) > 0.0: l += 0.3      # (from in front of him if it can be)
				if l > best_l: best_l = l; best_c = p + Vector3(0, 0.9, 0) + (want - p - Vector3(0, 0.9, 0)).normalized() * minf(l, 2.2)
			cam.global_position = best_c; cam.look_at(p + Vector3(0, 0.55, 0), Vector3.UP); cam.fov = 60
			ti += 1; t0 = t
		3:
			shops.queue_free()
			for e in exact: e.queue_free()
			exact.clear()
			if room_node: room_node.queue_free()
			step = 4; t0 = t
		4:
			if t - t0 < 1.0: return false
			shops = ClassDB.instantiate(&"CityShops"); root.add_child(shops)
			shops.call(&"set_world", crowd, player)
			ri += 1
			step = 1
		9:
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(1 if fails else 0)
			return true
	return false
