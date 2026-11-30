extends SceneTree
## PLAYTEST_R11 #3, indoors (Yasin, 30 Nov: "police officer sunk in the chair. its a game wide issue not one off"), and
## the old figures' removal step 1 (reports/OLD FIGURE REMOVAL PLAN.md). DIRECT (Yasin, 30 Nov: no long waits on city
## views; no bake, this branch's own files): one hand-made room straight from git (interiors/rooms/<room>.scn, the same
## room traffic/room_people.json's seats were read from) put on a flat floor, its people seated by CityShops.open_room
## at the same place, the camera beside a seat from the first frame.
##   godot --path . --rendering-method mobile --resolution 1280x720 -s res://tests/people/chair_room.gd -- [--room=pd_v_se] [--out=OUT/chair_room]
## For each sitter one line: his body, the take he plays, whether it is his own sit, his hips over the floor and over
## what is under them (a ray straight down from his hips, from the finished pose), and a picture from his side.
var crowd: Node3D
var shops: Node
var player: CharacterBody3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var xf := Transform3D.IDENTITY
var opt := {"room": "pd_v_se", "out": "OUT/chair_room"}
var sitters: Array = []
var si := 0
var final := {}
var floor_w := 0.0      # the room's floor, world height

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

func _say(s: String) -> void: print("CHAIRR ", s)

# (the study: "the final pose is available only when the `skeleton_updated` or `modification_processed` signals fire")
func _bone(body: Node, nm: String) -> Vector3:
	# (1 Dec) the body's posed skeleton: the one that carries its modifiers (SeatFeet among them); a body has others
	var sks: Array = body.find_children("*", "Skeleton3D", true, false)
	sks.sort_custom(func(x: Skeleton3D, y: Skeleton3D) -> bool: return x.get_node_or_null(^"SeatFeet") != null and y.get_node_or_null(^"SeatFeet") == null)
	for sk: Skeleton3D in sks:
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
	if cam and not cam.current: cam.make_current()      # (the player brings his own camera: this test's camera is the one shown)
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
			crowd.call(&"set_player", player)
			shops.call(&"set_world", crowd, player)
			var rs: PackedScene = load("res://map_dc/coronado/city_kit/interiors/rooms/%s.scn" % opt.room)
			var rn: Node3D = rs.instantiate(); rn.transform = xf; root.add_child(rn); room_node = rn
			# the room's collision as the game has it: layer 1, double-sided, under the room's root (CityRooms)
			var col := StaticBody3D.new(); col.name = "room_col"; col.collision_layer = 1; col.collision_mask = 0
			var cps := ConcavePolygonShape3D.new(); cps.backface_collision = true; var fc := _bake_room_faces(rn); fc.append_array(CityRooms.drawn_floor_faces(rn)); cps.set_faces(fc)      # (+ the game's added floor, CityRooms)
			var ccs := CollisionShape3D.new(); ccs.shape = cps; col.add_child(ccs); rn.add_child(col)
			# (for measuring only: the room's drawn meshes as collision on layer 8, which nobody walks on and only this
			# test's rays see: the rooms' chairs have no collision of their own)
			for mi: MeshInstance3D in rn.find_children("*", "MeshInstance3D", true, false):
				if mi.mesh == null: continue
				var sb := StaticBody3D.new(); sb.collision_layer = 1 << 7; sb.collision_mask = 0
				var csh := CollisionShape3D.new(); csh.shape = mi.mesh.create_trimesh_shape(); sb.add_child(csh); mi.add_child(sb)
			# (the room's furniture - chairs, benches, desks - is drawn by MultiMeshInstance3D, one node per kind of prop:
			# each copy gets its own measuring body at that copy's place)
			for mm: MultiMeshInstance3D in rn.find_children("*", "MultiMeshInstance3D", true, false):
				if mm.multimesh == null or mm.multimesh.mesh == null: continue
				var shp := mm.multimesh.mesh.create_trimesh_shape()
				for k in mm.multimesh.instance_count:
					var sb := StaticBody3D.new(); sb.collision_layer = 1 << 7; sb.collision_mask = 0
					var csh := CollisionShape3D.new(); csh.shape = shp; sb.add_child(csh)
					sb.transform = mm.multimesh.get_instance_transform(k); mm.add_child(sb)
			player.call(&"set_traversal", true)      # (Yasin, 30 Nov: the new character, always)
			# the room's DRAWN floor: the lowest of its shell's faces
			var shn := rn.get_node_or_null(^"shell") as MeshInstance3D
			floor_w = xf.origin.y + 0.02
			if shn and shn.mesh:
				var lo := 1e9
				for v in shn.mesh.get_faces(): lo = minf(lo, (shn.transform * v).y)
				floor_w = xf.origin.y + lo
			_say("room %s (hand-made, from git), its floor %.3f m over its placement, opens: %s" % [opt.room, floor_w - xf.origin.y, str(shops.call(&"open_room", String(opt.room), xf, rn))])
			cam.global_position = xf.origin + Vector3(0, 1.6, 0); cam.look_at(xf.origin + xf.basis.z * 3.0 + Vector3(0, 1.0, 0), Vector3.UP)
			crowd.call(&"set_trav_people", true)
			step = 1; t0 = t
		1:
			if t - t0 < 2.5: return false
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
			if player: player.global_position = me.at + Vector3(sin(float(me.yaw)), 0, cos(float(me.yaw))) * 3.0 + Vector3(0, 0.3, 0)
			var at: Vector3 = me.at
			var f := Vector3(sin(float(me.yaw)), 0, cos(float(me.yaw)))
			var side := Vector3(f.z, 0, -f.x)
			# (1 Dec: a booth against a wall put the camera behind the wall) from his side if the view is clear (layer 1: the
			# room's walls and furniture boxes), else his other side, else from in front, half-left, half-right
			var cdir := side
			for cd: Vector3 in [side, -side, f, (f + side).normalized(), (f - side).normalized()]:
				var vq := PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.8, 0), at + cd * 1.9 + Vector3(0, 0.75, 0), 1)
				if cam.get_world_3d().direct_space_state.intersect_ray(vq).is_empty(): cdir = cd; break
			cam.global_position = at + cdir * 1.9 + f * 0.2 + Vector3(0, 0.75, 0)
			cam.look_at(at + f * 0.2 + Vector3(0, 0.6, 0), Vector3.UP)
			# (1 Dec) his finished pose is read in the skeleton's skeleton_updated signal: watched from now on, so that by
			# the time he is measured it holds the pose after the modifiers (the feet, the hands), not the take's own
			var pre: Node3D = crowd.call(&"trav_body_of", w)
			if pre: _bone(pre, "mixamorig_Hips")
			if t - t0 < (16.0 if si == 0 else 3.0): return false      # (the first: they walk the last steps and sit down)
			var body: Node3D = crowd.call(&"trav_body_of", w)
			var ss := cam.get_world_3d().direct_space_state
			var line := "sitter %d walker %d act %d  AT A SCREEN %s" % [si, w, int(me.act), str((sitters[si] as Dictionary).get("at_pc", "?"))]
			if body:
				var it: Node = body.get_node_or_null("Interact"); var chr: Node = body.get_node_or_null("Character")
				var hp := _bone(body, "mixamorig_Hips")
				var tl := _bone(body, "mixamorig_LeftToeBase"); var tr := _bone(body, "mixamorig_RightToeBase")
				# the seat's surface under his hips: the room's own meshes (layer 8), a ray from 1 m over the room's floor
				var mq := PhysicsRayQueryParameters3D.create(Vector3(hp.x, floor_w + 1.0, hp.z), Vector3(hp.x, floor_w - 0.05, hp.z), 1 << 7)
				var mh := ss.intersect_ray(mq)
				var seat_s: float = (mh.position as Vector3).y if not mh.is_empty() else NAN
				line += "  body %s  seated %s (%s)  take %s  phone %s" % [_who(body), str(it.get(&"seated")) if it else "?", str(it.get(&"sit_phase")) if it else "?", str(chr.get(&"sit_take")) if chr else "?", str(body.get(&"phone"))]
				# the game's collision floor (layer 1) just in front of him, and the player's feet (he stands 3 m in front)
				var cq := PhysicsRayQueryParameters3D.create(at + f * 0.7 + Vector3(0, floor_w - at.y + 0.5, 0), at + f * 0.7 + Vector3(0, floor_w - at.y - 0.8, 0), 1)
				cq.exclude = [body.get_rid()]
				var ch := ss.intersect_ray(cq)
				line += "  | collision floor in front of him %+.3f  player's feet %+.3f" % [((ch.position as Vector3).y - floor_w) if not ch.is_empty() else NAN, (player.global_position.y - floor_w) if player else NAN]
				# (1 Dec, Yasin: "find out" why 3 of 4 never sit) where his body is against his seat spot, and which furniture
				# boxes (the game's collision) hold his body, his seat spot, and the point 0.55 m in front of it where a body
				# is set down for one who sits (city_crowd_trav.cpp)
				var bp := body.global_position
				# his seat as the crowd made it (a Node3D child of the crowd with metas "desk" and "side", at his seat spot)
				var dk := "?"
				for sn: Node in crowd.get_children():
					if sn is Node3D and sn.has_meta(&"desk") and Vector2((sn as Node3D).global_position.x - at.x, (sn as Node3D).global_position.z - at.z).length() < 0.05: dk = "desk, side %s" % str(sn.get_meta(&"side")) if bool(sn.get_meta(&"desk")) else "in front"
				line += "  | sits from: %s" % dk
				# (1 Dec) the seated-feet step (TravSeatFeet, "SeatFeet" on his skeleton): the raise it reads (his Character node's
				# height over his body), how far it brought each ankle down, its place among the skeleton's modifiers
				var sfn: Node = null; var order: Array = []; var nsk := 0
				for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
					for mc: Node in sk.get_children(): if mc is SkeletonModifier3D: order.append(String(mc.name))
					nsk += 1
					if sk.get_node_or_null(^"SeatFeet"): sfn = sk.get_node(^"SeatFeet")
				var chn := body.get_node_or_null(^"Character") as Node3D
				line += "  | FEET: skeletons %d, Character y %s, SeatFeet %s lowered %s, mods %s" % [nsk, str(chn.position.y) if chn else "?", "found" if sfn else "MISSING", str(sfn.get(&"lowered")) if sfn else "-", ",".join(order)]
				# (not seated) his TravInteract's own stand point for that seat, and whether the seat is offered (group tl_seat)
				if it and not bool(it.get(&"seated")):
					for sn: Node in crowd.get_children():
						if sn is Node3D and sn.has_meta(&"desk") and Vector2((sn as Node3D).global_position.x - at.x, (sn as Node3D).global_position.z - at.z).length() < 0.05:
							var stp: Vector3 = it.call(&"_seat_stand", sn)
							line += "  stand point %.2f m from his body (needs 0.12), seat offered %s, seat height vs body %+.3f" % [Vector2(stp.x - body.global_position.x, stp.z - body.global_position.z).length(), str(sn.is_in_group(&"tl_seat")), (sn as Node3D).global_position.y - body.global_position.y]
				# the game's set-down ray for him (city_crowd_trav.cpp: from 1 m over the point 0.55 m in front of his seat spot,
				# at his walker's height, down 3 m, layer 1) and the floor collision under his body now (layer 1, from 0.5 m
				# over the drawn floor): each as height over the drawn floor
				var o := at + f * 0.55
				var sdq := PhysicsRayQueryParameters3D.create(o + Vector3(0, 1.0, 0), o - Vector3(0, 2.0, 0), 1); sdq.exclude = [body.get_rid()]
				var sdh := ss.intersect_ray(sdq)
				var ufq := PhysicsRayQueryParameters3D.create(Vector3(bp.x, floor_w + 0.5, bp.z), Vector3(bp.x, floor_w - 0.8, bp.z), 1); ufq.exclude = [body.get_rid()]
				var ufh := ss.intersect_ray(ufq)
				line += "  | his walker at %+.3f  set-down ray hits %+.3f  collision under his body %+.3f" % [at.y - floor_w, ((sdh.position as Vector3).y - floor_w) if not sdh.is_empty() else NAN, ((ufh.position as Vector3).y - floor_w) if not ufh.is_empty() else NAN]
				line += "  | body from his seat spot %.2f m (ahead %+.2f, side %+.2f)  INSIDE: body [%s]  seat spot [%s]  set-down point [%s]" % [Vector2(bp.x - at.x, bp.z - at.z).length(), (bp - at).dot(f), (bp - at).dot(side), _inside(bp), _inside(at), _inside(at + f * 0.55)]
				line += "  | OVER THE DRAWN FLOOR: his ground %+.3f  hips %.3f  toes L %+.3f R %+.3f  seat surface under hips %.3f  hips over the seat %+.3f" % [body.global_position.y - floor_w, hp.y - floor_w, tl.y - floor_w, tr.y - floor_w, seat_s - floor_w, hp.y - seat_s]
			else: line += "  no full body"
			_say(line)
			var dir := ProjectSettings.globalize_path("res://" + String(opt.out)); DirAccess.make_dir_recursive_absolute(dir)
			root.get_viewport().get_texture().get_image().save_png(dir + "/%s_sitter%d.png" % [opt.room, si])
			si += 1; t0 = t
	return false

# ---- the room's collision as the game has it (runtime/rooms/<room>_col.res, loaded by CityRooms on layer 1) ----
# An EXACT COPY of this branch's bake code (tools/city/bake/bake_runtime.gd: _room_meta's faces, _room_box, _col_box,
# _room_rel), because that script cannot be run for one room: loading it starts the whole city bake (its _init).
# If the bake's code changes, this copy must change with it.
func _bake_room_faces(rn: Node3D) -> PackedVector3Array:
	var faces := PackedVector3Array()
	var lo := Vector3(1e9, 1e9, 1e9); var hi := -lo
	var sh := rn.get_node_or_null(^"shell") as MeshInstance3D
	if sh and sh.mesh:
		var fs := sh.mesh.get_faces()
		var sxf := _room_rel(sh, rn)
		for v in fs: var w := sxf * v; lo = lo.min(w); hi = hi.max(w)
	faces.append_array(_room_box(rn, lo, hi))
	var ytop := maxf(hi.y, 2.6) if hi.y > -1e8 else 3.2
	for sd: Array in rn.get_meta(&"solids", []):
		faces.append_array(_col_box(Vector3(float(sd[0]), 0.0, float(sd[1])), Vector3(float(sd[2]), float(sd[4]) if sd.size() > 4 else ytop, float(sd[3]))))
	for wb: Array in rn.get_meta(&"walk_boxes", []):
		var wc := Vector3(float(wb[0]), float(wb[1]), float(wb[2])); var wh := Vector3(float(wb[3]), float(wb[4]), float(wb[5])) * 0.5
		faces.append_array(_col_box(wc - wh, wc + wh))
	var props := rn.get_node_or_null(^"Props")
	if props:
		var boxes: Array = []
		for n: Node in props.find_children("*", "GeometryInstance3D", true, false):
			var nxf := _room_rel(n as Node3D, rn)
			if n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh and (n as MultiMeshInstance3D).multimesh.mesh:
				var mm := (n as MultiMeshInstance3D).multimesh
				for i in mm.instance_count: boxes.append([mm.mesh.get_aabb(), nxf * mm.get_instance_transform(i)])
			elif n is MeshInstance3D and (n as MeshInstance3D).mesh:
				boxes.append([(n as MeshInstance3D).mesh.get_aabb(), nxf])
		for bx: Array in boxes:
			var ab: AABB = bx[0]
			if ab.size.y < 0.25: continue
			var bxf: Transform3D = bx[1]
			var c := [ab.position, ab.position + Vector3(ab.size.x, 0, 0), ab.position + Vector3(ab.size.x, 0, ab.size.z), ab.position + Vector3(0, 0, ab.size.z)]
			var t4 := []
			for q: Vector3 in c: t4.append(bxf * q)
			for q2: Vector3 in c: t4.append(bxf * (q2 + Vector3(0, ab.size.y, 0)))
			for quad: Array in [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]:
				faces.append(t4[quad[0]]); faces.append(t4[quad[1]]); faces.append(t4[quad[2]])
				faces.append(t4[quad[0]]); faces.append(t4[quad[2]]); faces.append(t4[quad[3]])
	return faces
func _room_box(rn: Node3D, lo: Vector3, hi: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	var quad := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
		out.append(a); out.append(b); out.append(c); out.append(a); out.append(c); out.append(d)
	var fl: Array = rn.get_meta(&"floors", [])
	if fl.is_empty(): return out
	var x0 := 1e9; var z0 := 1e9; var x1 := -1e9; var z1 := -1e9
	for f: Array in fl:
		x0 = minf(x0, float(f[0])); z0 = minf(z0, float(f[1])); x1 = maxf(x1, float(f[2])); z1 = maxf(z1, float(f[3]))
		quad.call(Vector3(float(f[0]), 0.0, float(f[1])), Vector3(float(f[2]), 0.0, float(f[1])), Vector3(float(f[2]), 0.0, float(f[3])), Vector3(float(f[0]), 0.0, float(f[3])))
	var y0 := 0.0; var y1 := maxf(hi.y, 2.6) if hi.y > -1e8 else 3.2
	# the door gaps: [axis, wall at, from, to, top]
	var gaps: Array = []
	var ops: Array = rn.get_meta(&"openings", [])
	for e: Array in rn.get_meta(&"entrances", []):
		var top := 2.4
		for o: Array in ops:
			if o.size() >= 7 and String(o[6]) == "door" and String(o[0]) == String(e[0]) and absf(float(o[1]) - float(e[1])) < 0.05 and absf(float(o[2]) - float(e[2])) < 0.05: top = float(o[5])
		gaps.append([String(e[0]), float(e[1]), float(e[2]), float(e[3]), top])
	# the four walls: [axis, at, along from, along to]; a wall "z" stands at z = at and runs along x
	for w: Array in [["z", z0, x0, x1], ["z", z1, x0, x1], ["x", x0, z0, z1], ["x", x1, z0, z1]]:
		var cuts: Array = []
		for g: Array in gaps:
			if String(g[0]) == String(w[0]) and absf(float(g[1]) - float(w[1])) < 0.8: cuts.append([maxf(float(g[2]), float(w[2])), minf(float(g[3]), float(w[3])), float(g[4])])
		cuts.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
		var pt := func(along: float, y: float) -> Vector3: return Vector3(along, y, float(w[1])) if String(w[0]) == "z" else Vector3(float(w[1]), y, along)
		var s0 := float(w[2])
		for c: Array in cuts:
			if float(c[0]) > s0: quad.call(pt.call(s0, y0), pt.call(float(c[0]), y0), pt.call(float(c[0]), y1), pt.call(s0, y1))
			if float(c[2]) < y1: quad.call(pt.call(float(c[0]), float(c[2])), pt.call(float(c[1]), float(c[2])), pt.call(float(c[1]), y1), pt.call(float(c[0]), y1))      # over the door
			s0 = maxf(s0, float(c[1]))
		if float(w[3]) > s0: quad.call(pt.call(s0, y0), pt.call(float(w[3]), y0), pt.call(float(w[3]), y1), pt.call(s0, y1))
	return out

## an axis-aligned box's six faces (collision triangles; the room's collision is double-sided)
func _col_box(lo: Vector3, hi: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	var c := [Vector3(lo.x, lo.y, lo.z), Vector3(hi.x, lo.y, lo.z), Vector3(hi.x, lo.y, hi.z), Vector3(lo.x, lo.y, hi.z),
		Vector3(lo.x, hi.y, lo.z), Vector3(hi.x, hi.y, lo.z), Vector3(hi.x, hi.y, hi.z), Vector3(lo.x, hi.y, hi.z)]
	for q: Array in [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]:
		out.append(c[q[0]]); out.append(c[q[1]]); out.append(c[q[2]])
		out.append(c[q[0]]); out.append(c[q[2]]); out.append(c[q[3]])
	return out

func _room_rel(n: Node3D, r: Node3D) -> Transform3D:      # a node's transform in its room's frame (the room is not in the tree)
	var t := n.transform; var q := n.get_parent()
	while q and q != r and q is Node3D: t = (q as Node3D).transform * t; q = q.get_parent()
	return t

# the room's furniture boxes as the game's collision has them (the same boxes as _bake_room_faces: every prop 0.25 m
# high or more), world frame: [name, mesh box, transform]
var room_node: Node3D
func _furn_boxes() -> Array:
	var out: Array = []
	var props := room_node.get_node_or_null(^"Props")
	if props == null: return out
	for n: Node in props.find_children("*", "GeometryInstance3D", true, false):
		if n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh and (n as MultiMeshInstance3D).multimesh.mesh:
			var mm := (n as MultiMeshInstance3D).multimesh
			if mm.mesh.get_aabb().size.y < 0.25: continue
			for i in mm.instance_count: out.append([String(n.name).trim_prefix("prop_"), mm.mesh.get_aabb(), (n as Node3D).global_transform * mm.get_instance_transform(i)])
		elif n is MeshInstance3D and (n as MeshInstance3D).mesh and (n as MeshInstance3D).mesh.get_aabb().size.y >= 0.25:
			out.append([String(n.name), (n as MeshInstance3D).mesh.get_aabb(), (n as Node3D).global_transform])
	return out

# which furniture boxes hold the point p (at 0.4 m over the drawn floor: the height of a table's or a chair's body)
func _inside(p: Vector3) -> String:
	var q := Vector3(p.x, floor_w + 0.4, p.z)
	var hit: Array = []
	for b: Array in _furn_boxes():
		var lp: Vector3 = (b[2] as Transform3D).affine_inverse() * q
		if (b[1] as AABB).grow(0.001).has_point(lp): hit.append(b[0])
	return "nothing" if hit.is_empty() else ", ".join(hit)
