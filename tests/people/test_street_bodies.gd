extends SceneTree
## Package A of the R11 play test (reports/PLAYTEST_R11.md #3 and #7, reports/PLAYTEST_A.md): the street. Needs a
## renderer (a MultiMesh's and a skeleton's pose are only real with one) and res://traversal/:
##   xvfb-run -a godot --rendering-driver vulkan --fixed-fps 60 --resolution 1280x720 --path . \
##     -s res://tests/people/test_street_bodies.gd [-- --shots=DIR --sitters=4 --secs=24]
## The real streets over a flat floor, the crowd at noon with the game's own switches (local_peds, active_rag, perf 255),
## a kit park bench (its convex collider, as the city's) at every bench place within 150 m of the start. Then:
##  - BENCH (#3: "woman sunk in the bench, kept sinking further ... looping between sitting on the ground and sitting on
##    furniture"): up to --sitters people sitting on a bench, the player standing beside each (as in Yasin's picture) for
##    --secs s. Every tick: his hip joints against the bench's real seat (its drawn mesh on layer 2): sunk (under its
##    top), in the air (over 0.25 m above it), on the ground (within 0.25 m of the floor while his walker sits). FAIL:
##    any sunk or in-the-air moment over 0.3 s, any moment on the ground, a change between bench and ground.
##  - PHONE (#7: "npcs on phone, texting or speaking have another phone floating around them as they move"): every drawn
##    frame, every phone mesh drawn: an old figure's (CityPed's phone of a call / a text, or of filming) while its figure
##    is not drawn is a second phone; a new body's own phone farther than 0.15 m from both hands' fingers is floating.
##  - GROUND (#12, the beggar "sunk to the floor"): people down on the ground (a beggar, a ground sit): the lowest part
##    of him on the floor (hip joints 0.04-0.20 m over it).
var crowd: Node3D
var player: CharacterBody3D
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var spot := Vector3.ZERO
var shot_dir := ""
var n_sitters := 4
var secs := 24.0
var benches: Array = []        # [centre, yaw]
var sitters: Array = []        # walker ids to watch
var si := 0
var watch := {}                # state of the one watched
var phone_frames := 0
var phone_old := 0             # frames with an old figure's phone drawn while its figure is not
var phone_float := 0           # frames with a new body's phone off its hands
var phone_worst := 0.0
var phone_raising := 0
var phone_seen := 0            # new bodies' phones drawn (frames x phones)
var phone_old_where := ""
var ground_lines := 0
var phoned := {}
var trace := false

func _initialize() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--shots="): shot_dir = a.trim_prefix("--shots=")
		if a.begins_with("--sitters="): n_sitters = int(a.trim_prefix("--sitters="))
		if a.begins_with("--secs="): secs = float(a.trim_prefix("--secs="))
		if a == "--trace": trace = true
	if not ClassDB.class_exists(&"CityCrowd") or not ClassDB.class_exists(&"TravBody"):
		print("STREET ERROR the native module (with the traversal classes) is not built"); print("RESULT FAIL"); quit(1); return
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 300); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 12)
	crowd.set_meta(&"local_peds", true); crowd.set_meta(&"active_rag", true); crowd.set_meta(&"perf", 255)      # (the game's own: tools/city/rig/rig.gd)
	root.add_child(crowd)
	cam = Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.7, 0.8)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); sun.light_energy = 0.9; root.add_child(sun)
	RenderingServer.frame_pre_draw.connect(_pre_draw)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("STREET  %s: %s" % ["ok" if ok else "FAIL", what])

func _ray(from: Vector3, to: Vector3, mask := 1) -> Dictionary:
	return root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, mask))

func _bone(sk: Skeleton3D, n: String) -> Vector3:
	var b := sk.find_bone("mixamorig_" + n)
	if b < 0: b = sk.find_bone("mixamorig:" + n)
	return sk.global_transform * sk.get_bone_global_pose(b).origin if b >= 0 else Vector3(0, -1e9, 0)

func _mesh_of(path: String) -> Mesh:
	var n: Node = (load(path) as PackedScene).instantiate()
	var l := n.find_children("*", "MeshInstance3D", true, false)
	var m: Mesh = (l[0] as MeshInstance3D).mesh if l.size() > 0 else null
	n.free()
	return m

## a park bench as the city has it: the drawn mesh, its convex collider (layer 1) and, for the test only, its real shape (layer 2)
func _bench(c: Vector3, yaw: float, near: Mesh, col: Mesh) -> void:
	var x := Transform3D(Basis(Vector3.UP, yaw), c)
	var mi := MeshInstance3D.new(); mi.mesh = near; mi.transform = x; root.add_child(mi)
	var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = col.create_convex_shape(true, false); sb.add_child(cs); sb.transform = x; root.add_child(sb)
	var ex := StaticBody3D.new(); ex.collision_layer = 2; ex.collision_mask = 0; var ec := CollisionShape3D.new(); var tm: ConcavePolygonShape3D = near.create_trimesh_shape(); tm.backface_collision = true
	ec.shape = tm; ex.add_child(ec); ex.transform = x; root.add_child(ex)

func _body_of(walker: int) -> Node3D:
	var wa: Vector3 = crowd.call(&"walker_at", walker)
	var best: Node3D = null; var bd := 1.2
	for c in crowd.get_children():
		var nm := String(c.name)
		if not (nm.begins_with("TravNpc") or nm.begins_with("TravStaff")) or not (c as Node3D).visible or c.is_queued_for_deletion(): continue
		var d := Vector2((c as Node3D).global_position.x - wa.x, (c as Node3D).global_position.z - wa.z).length()
		if d < bd: bd = d; best = c
	return best

func _act_of(walker: int) -> int:
	for p: Dictionary in crowd.call(&"people_near", crowd.call(&"walker_at", walker), 0.5):
		if int(p.id) == walker: return int(p.act)
	return -1

## the phones drawn this frame: #7. Looked at just before the frame is drawn (RenderingServer.frame_pre_draw): after the
## physics step (which hides an old figure's phone under a new body) AND the crowd's drawn-frame update (which shows it)
func _pre_draw() -> void:
	if step < 2 or crowd == null: return
	phone_frames += 1
	for ped in crowd.find_children("*", "CityPed", true, false):
		var drawn := false
		for m in ped.find_children("*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			if mi.mesh is BoxMesh and mi.is_visible_in_tree():
				var sz: Vector3 = (mi.mesh as BoxMesh).size
				if sz.x < 0.02 and sz.y < 0.1 and sz.z > 0.1:      # (a phone: 0.9 x 7 x 14.5 cm)
					# its figure drawn? (its skinned body mesh)
					drawn = false
					for b in ped.find_children("*", "MeshInstance3D", true, false):
						if (b as MeshInstance3D).skin != null and (b as MeshInstance3D).is_visible_in_tree(): drawn = true
					if not drawn:
						phone_old += 1; phone_old_where = str(mi.global_position)
						if trace and Engine.get_process_frames() % 6 == 0: print("PHONETRACE old figure's phone drawn, its figure not: %s at %s" % [ped.name, phone_old_where])
	for c in crowd.get_children():
		var nm := String(c.name)
		if not (nm.begins_with("TravNpc") or nm.begins_with("TravStaff")) or not (c as Node3D).visible: continue
		var ch: Node = c.get_node_or_null("Character")
		var sk: Skeleton3D = ch.get("skel") if ch else null
		if sk == null: continue
		for pn in ["Phone", "PhoneAtEar"]:
			var ph := sk.get_node_or_null(pn) as Node3D
			if ph == null or not ph.is_visible_in_tree(): continue
			phone_seen += 1
			# (from the hand's fingers: the middle finger's root; a phone held in the fingers is a hand's length from the wrist)
			var d := minf(ph.global_position.distance_to(_bone(sk, "LeftHandMiddle1")), ph.global_position.distance_to(_bone(sk, "RightHandMiddle1")))
			if float(ch.get(&"_phone_w")) < 0.95: phone_raising += 1; continue      # (being raised or put away: the hand on its way; the traversal character's own, the player's too)
			phone_worst = maxf(phone_worst, d)
			if d > 0.15: phone_float += 1
			if trace and Engine.get_process_frames() % 6 == 0:
				var hm: Node = sk.get_node_or_null("HandPlace")
				print("PHONETRACE f%d %s %s act? phone=%s w=%.2f kind=%.2f hand %.3f handplace %s every %s" % [Engine.get_process_frames(), c.name, pn, str(c.get(&"phone")), float(ch.get(&"_phone_w")), float(ch.get(&"_phone_kind")), d, str(hm.active) if hm else "-", str(ch.get(&"pose_every"))])

func _physics_process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	match step:
		0:
			if t < 6.0: return false
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(0, 0, -620), 300.0)
			if not bool(pv.get("ok", false)): _check(false, "no pavement"); step = 9; return false
			spot = pv.at
			var fl := StaticBody3D.new(); fl.collision_layer = 3; var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(800, 2, 800); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			# the benches: a bench's seats are 0.42 m either side of its middle (people_places.cpp): pairs of bench places
			var near := _mesh_of("res://assets/coronado_kit/props/park/prop_park_bench_worn_near.glb")
			var col := _mesh_of("res://assets/coronado_kit/props/park/prop_park_bench_col.glb")
			var bp: Array = []
			for k in 6000:
				var d: Dictionary = crowd.call(&"place_info", k)
				if d.is_empty(): break
				if int(d.kind) == 6 and int(d.sub) != 2 and Vector2((d.at as Vector3).x - spot.x, (d.at as Vector3).z - spot.z).length() < 150.0: bp.append(d)
			var used := {}
			for i in bp.size():
				if used.has(i): continue
				var a: Dictionary = bp[i]
				var c: Vector3 = a.at
				for j in range(i + 1, bp.size()):
					var b: Dictionary = bp[j]
					if not used.has(j) and (b.at as Vector3).distance_to(a.at) < 0.9 and absf(wrapf(float(b.yaw) - float(a.yaw), -PI, PI)) < 0.1: c = ((a.at as Vector3) + (b.at as Vector3)) * 0.5; used[j] = true; break
				var f := Vector3(sin(float(a.yaw)), 0, cos(float(a.yaw)))
				var at := c - f * 0.08
				var g := _ray(at + Vector3(0, 3, 0), at - Vector3(0, 3, 0))
				if not g.is_empty(): at.y = (g.position as Vector3).y
				_bench(at, float(a.yaw), near, col); benches.append([at, float(a.yaw)])
			_check(benches.size() > 0, "benches set at the bench places within 150 m: %d (from %d seats)" % [benches.size(), bp.size()])
			player = ClassDB.instantiate(&"CityPlayer"); root.add_child(player)
			player.global_position = spot + Vector3(0, 0.1, 0)
			crowd.call(&"set_player", player)
			crowd.call(&"set_trav_people", true)
			step = 1; t0 = t
		1:      # people sit down on them
			if t - t0 < 30.0: return false
			for p: Dictionary in crowd.call(&"people_near", spot, 150.0):
				if int(p.act) == 1 and int(p.mode) == 2 and sitters.size() < n_sitters:
					for b: Array in benches:
						if Vector2((p.at as Vector3).x - (b[0] as Vector3).x, (p.at as Vector3).z - (b[0] as Vector3).z).length() < 0.7: sitters.append(int(p.id)); break
			print("STREET  people sitting on the benches: %d watched" % sitters.size())
			step = 2; si = 0; t0 = t; watch = {}
		2:      # each sitter in turn, the player beside him
			if si >= sitters.size(): step = 3; t0 = t; watch = {}; si = 0; return false
			var w: int = sitters[si]
			var wa: Vector3 = crowd.call(&"walker_at", w)
			if watch.is_empty():
				var yw := 0.0
				for p: Dictionary in crowd.call(&"people_near", wa, 0.5): if int(p.id) == w: yw = float(p.yaw)
				var f := Vector3(sin(yw), 0, cos(yw))
				var sd := f.cross(Vector3.UP).normalized()
				player.global_position = wa + f * 0.9 + sd * 0.9 + Vector3(0, 0.1, 0)      # (as in shot 03: beside her, in front)
				player.velocity = Vector3.ZERO
				watch = {"t": 0.0, "sunk": 0.0, "air": 0.0, "ground": 0, "on_seat": 0, "changes": 0, "last": "", "worst": 1e9, "best": -1e9, "sat": 0, "f": f, "sd": sd, "shots": 0}
			var st: Dictionary = watch
			st.t = float(st.t) + delta
			cam.global_position = wa + (st.f as Vector3) * 2.6 + (st.sd as Vector3) * 1.6 + Vector3(0, 1.5, 0); cam.look_at(wa + Vector3(0, 0.6, 0), Vector3.UP); cam.current = true
			var b := _body_of(w)
			var act := _act_of(w)
			if b != null and act == 1 and float(st.t) > 2.0:
				var ch: Node = b.get_node_or_null("Character")
				var sk: Skeleton3D = ch.get("skel") if ch else null
				if sk:
					var j := (_bone(sk, "LeftUpLeg") + _bone(sk, "RightUpLeg")) * 0.5
					var gh := _ray(Vector3(j.x, j.y + 2.0, j.z), Vector3(j.x, j.y - 2.0, j.z), 2)
					# the bench's seat under the hip joints: the highest surface of its real shape under 1 m over the floor
					var sh := _ray(Vector3(j.x, wa.y + 0.7, j.z), Vector3(j.x, wa.y - 0.3, j.z), 2)
					var sy: float = (sh.position as Vector3).y if not sh.is_empty() else wa.y
					var on_ground := j.y - wa.y < 0.25
					var state := "ground" if on_ground else ("seat" if sy - wa.y > 0.25 else "air")
					var gap := j.y - sy
					st.sat = int(st.sat) + 1
					if state == "seat":
						st.worst = minf(float(st.worst), gap); st.best = maxf(float(st.best), gap)
						if gap < -0.02: st.sunk = float(st.sunk) + delta
						if gap > 0.25: st.air = float(st.air) + delta
						st.on_seat = int(st.on_seat) + 1
					elif state == "ground": st.ground = int(st.ground) + 1
					else: st.air = float(st.air) + delta
					if String(st.last) != "" and String(st.last) != state: st.changes = int(st.changes) + 1
					st.last = state
			if shot_dir != "" and int(st.shots) < 3 and float(st.t) > [4.0, 12.0, secs - 1.0][int(st.shots)]:
				DirAccess.make_dir_recursive_absolute(shot_dir)
				root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join("bench_w%d_%d.png" % [w, int(st.shots)]))
				st.shots = int(st.shots) + 1
			if float(st.t) < secs: return false
			var tag := "bench sitter %d (%s)" % [w, String(b.name) if b else "no body"]
			if int(st.sat) == 0: print("STREET  %s: never seen sitting with a body (got up: act %d)" % [tag, act])
			else:
				_check(float(st.sunk) < 0.3, "%s: SUNK in the seat %.1f s (hip joints %.3f..%.3f m over the seat's top)" % [tag, float(st.sunk), float(st.worst), float(st.best)])
				_check(float(st.air) < 0.3, "%s: IN THE AIR %.1f s" % [tag, float(st.air)])
				_check(int(st.ground) == 0, "%s: ON THE GROUND %d ticks while his walker sits" % [tag, int(st.ground)])
				_check(int(st.changes) == 0, "%s: CHANGES between bench and ground or air: %d" % [tag, int(st.changes)])
			watch = {}; si += 1
		3:      # people on the phone (a call, a text), walking or standing: the player near each for 8 s (#7)
			if watch.is_empty():
				if si >= 6: step = 5; t0 = t; return false
				var pick := -1
				var acts := {}
				for p: Dictionary in crowd.call(&"people_near", spot, 3000.0):
					acts[int(p.act)] = int(acts.get(int(p.act), 0)) + 1
					if (int(p.act) == 4 or int(p.act) == 19) and not phoned.has(int(p.id)) and pick < 0: pick = int(p.id)
				if si == 0: print("STREET  what the crowd does (act: people): %s" % str(acts))
				if pick < 0: step = 5; t0 = t; return false
				phoned[pick] = true
				watch = {"w": pick, "t": 0.0}
				si += 1
			watch.t = float(watch.t) + delta
			var wa: Vector3 = crowd.call(&"walker_at", int(watch.w))
			if float(watch.t) < 0.1: player.global_position = wa + Vector3(2.0, 0.1, 2.0)
			# (the first 4 s from 3 m, then from 14 m: past 10-12 m the crowd stops fitting a body's hands, CityCrowd::trav_lod)
			var far_cam := float(watch.t) > 4.0
			cam.global_position = wa + Vector3(1.0, 0.6, 1.0) * (10.0 if far_cam else 2.2) + Vector3(0, 1.0, 0); cam.look_at(wa + Vector3(0, 1.2, 0), Vector3.UP); cam.current = true
			cam.fov = 12.0 if far_cam else 75.0
			if shot_dir != "" and float(watch.t) > 3.0 and float(watch.t) - delta <= 3.0:
				DirAccess.make_dir_recursive_absolute(shot_dir)
				root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join("phone_w%d.png" % int(watch.w)))
			if shot_dir != "" and float(watch.t) > 7.0 and float(watch.t) - delta <= 7.0:
				root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join("phone_w%d_far.png" % int(watch.w)))
			if float(watch.t) > 8.0: watch = {}; cam.fov = 75.0
		5:      # the people down on the ground near the start (a beggar, a ground sit): #12
			if t - t0 < 1.0: return false
			for p: Dictionary in crowd.call(&"people_near", spot, 150.0):
				if not (int(p.act) == 8 or int(p.act) == 23) or int(p.mode) != 2: continue
				player.global_position = (p.at as Vector3) + Vector3(1.5, 0.1, 1.5)
				watch = {"w": int(p.id), "t": t}
				break
			step = 6 if not watch.is_empty() else 8
		6:
			if t - float(watch.t) < 4.0: return false
			var w: int = watch.w
			var wa: Vector3 = crowd.call(&"walker_at", w)
			var b := _body_of(w)
			if b:
				var sk: Skeleton3D = (b.get_node("Character") as Node).get("skel")
				var j := (_bone(sk, "LeftUpLeg") + _bone(sk, "RightUpLeg")) * 0.5
				var g := _ray(Vector3(j.x, j.y + 0.3, j.z), Vector3(j.x, j.y - 1.5, j.z), 2)
				var gy: float = (g.position as Vector3).y if not g.is_empty() else spot.y
				_check(j.y - gy >= 0.04 and j.y - gy <= 0.20, "GROUND: walker %d (act %d) down on the ground: hip joints %.3f m over it" % [w, _act_of(w), j.y - gy])
				if shot_dir != "":
					cam.global_position = (b.global_position) + Vector3(1.6, 1.1, 1.6); cam.look_at(b.global_position + Vector3(0, 0.3, 0), Vector3.UP); cam.current = true
					step = 7; t0 = t; return false
			step = 8
		7:
			if t - t0 < 0.3: return false
			root.get_viewport().get_texture().get_image().save_png(shot_dir.path_join("ground_w%d.png" % int(watch.w)))
			step = 8
		8:
			print("STREET  phones: %d drawn frames, new bodies' phones drawn %d times (%d of them being raised or put away, not judged), farthest from a hand when up %.3f m" % [phone_frames, phone_seen, phone_raising, phone_worst])
			_check(phone_old == 0, "PHONE: frames with an old figure's phone drawn while its figure is not (a second phone): %d %s" % [phone_old, phone_old_where])
			_check(phone_float == 0, "PHONE: a new body's phone, up, farther than 0.15 m from both hands' fingers: %d times" % phone_float)
			step = 9
		9:
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(1 if fails else 0)
			return true
	return false
