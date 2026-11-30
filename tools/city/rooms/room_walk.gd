extends SceneTree
## ROOM WALKER (30 Nov 2026, package C of reports/PLAYTEST_R11.md; Yasin, build R11: "i could never leave this place,
## neither door worked and i was trapped"). tests/city/test_rooms.gd sent a RAY through one door and passed while the
## player was trapped. This walks the PLAYER: the game's own body (C++ CityPlayer on its traversal body, 0.25 m x 1.8 m
## capsule, its own steps, vaults and slopes) on the game's own collision, for every hand-made place
## (interiors/assignment_chains.json: the places the game opens).
##
## The collision is the bake's, built by the bake's own code (tools/city/bake/bake_runtime.gd loaded as a library, no
## copy): the pieces round the building (their ground, props, other buildings), the building's kit shell and gap hulls
## (_bld_col) cut at the room's doors (_room_building -> _room_cut_col), and the room's collision (_room_meta: its outline
## box open at the entrances, its floors, partitions, walk boxes, a block per piece of furniture). That is the state in
## the game once the room is awake and its collision is in (CityRooms add_col).
##
## For each place and each of its entrances:
##   in      he is set down 2.5 m outside the door on the ground and walks in through it to 1.5 m inside
##   reach   from there he walks to every counter / ticket office / desk (the customer's side: where a customer stands,
##           0.75 m out from its face, within 0.5 m) and to the middle of every floor area of the room; a path is planned on
##           a 0.2 m grid of spots where his capsule fits (ground under it, no step over 0.35 m), and then he WALKS it:
##           "no path" = there is no free way for a 0.25 m body; "blocked" = there is one, and his body still stopped
##   out     from the room he walks out through the same door to 2.5 m outside
##   in running / out running   the same door at a run (the phone's stick at full tilt)
## A leg passes when he gets within 0.4 m of where he was going without climbing onto anything (more than 0.6 m over
## where he set off and where he was going: the body vaults furniture it is pushed into). "stuck" = he came no nearer
## for 3 s. The way is planned with 0.1 m to spare round the furniture where there is such a way, else the narrowest.
## What it does NOT see: the door leaves (they have no collision in the game: they swing open for him within 3 m, drawn
## only); the people (the crowd is not loaded); the moment the room's collision arrives (in the game it goes in 400
## triangles a frame within 40 m: this walks the finished state); trees the bake leaves out (their trunks stay here).
## Run (the real renderer: the rooms' furniture is MultiMesh, its data lives in the renderer):
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan --resolution 320x180 --fixed-fps 60 \
##     -s res://tools/city/rooms/room_walk.gd -- [--only=vt_b_ne,home_n1] [--json=PATH]
## Output: "WALK <ok|FAIL> <place> <entrance>: <leg> ..." per leg, a table, "WALK RESULT PASS|FAIL (n failed legs)".
## Needs: the native module built for this platform (native/build.sh), res://traversal/ (tools/traversal/sync_to_game.sh).
const BAKE := "res://tools/city/bake/bake_runtime.gd"
const ROOMS := "res://map_dc/coronado/city_kit/interiors/rooms/"
const CHAINS := "res://map_dc/coronado/city_kit/interiors/assignment_chains.json"
const LAYOUT := "res://map_dc/coronado/city_kit/city_grid_layout.json"
const PIECES := "res://map_dc/coronado/city_kit/pieces/"
const NEAR_PIECES := 40.0      # pieces whose extent comes within this of the building are loaded (their ground and props)
const BOUNDS := "user://room_walk/piece_bounds.json"      # each layout row's extent in the world (made once: most pieces stand at the origin in world coordinates)
const CELL := 0.2
const BODY_R := 0.27           # the body's 0.25 m and a little (the narrowest way there is)
const KEEP_R := 0.45           # the way a person picks: 0.2 m clear of the furniture (used when there is such a way; the traversal body vaults furniture close ahead of it)
const STEP := 0.35
const COAST := 0.9      # the body's walk carries him about this far once the stick is let go (measured, bk_m_ne trace)
## the service points a customer must reach, and the side he stands at: +1 = the prop's +Z side, -1 its -Z side
## (the kit's facing, checked by rendering every prop from four sides, 18 Nov: coronado-city-interiors skill)
const SERVICE := {"prop_shop_counter": 1, "prop_bar_counter": 1, "prop_pastry_case": 1, "prop_ticket_booth": 1,
	"prop_reception_desk": 1, "prop_security_grille_counter": 1, "prop_dispensary_counter_partition": 1,
	"prop_bulletproof_teller_window": 1, "prop_ticket_machine": 1, "prop_glass_display_case": 1,
	"prop_checkout_counter": -1, "prop_laundry_counter": -1}

var bake: Object
var bounds := {}      # layout row index (string) -> [x0, z0, x1, z1]
var only := PackedStringArray()
var json_out := ""
var map_dir := ""      # --map=DIR: a picture of each room's walking grid (white free, red blocked, black no ground)
var blocked := {}
var grid_only := false
var trace := false      # --trace: where he is every half second, and the waypoints
var wide := {}      # the grid's spots with a person's margin round them (KEEP_R)      # --gridonly: the grid and its picture, no walking (a debug aid)
var shard := Vector2i(0, 1)      # --shard=i/n: every n-th place from the i-th (n walkers side by side)
var layout: Array = []
var results: Array = []       # [place, entrance, leg, ok, message]
var fails := 0
var world: Node3D
var pl: CharacterBody3D
var body: CharacterBody3D

func _initialize() -> void: _run.call_deferred()

func _run() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--only="): only = a.trim_prefix("--only=").split(",", false)
		if a.begins_with("--json="): json_out = a.trim_prefix("--json=")
		if a.begins_with("--map="): map_dir = a.trim_prefix("--map=")
		if a == "--gridonly": grid_only = true
		if a == "--trace": trace = true
		if a.begins_with("--shard="): shard = Vector2i(int(a.trim_prefix("--shard=").get_slice("/", 0)), int(a.trim_prefix("--shard=").get_slice("/", 1)))
	if not ClassDB.class_exists(&"CityPlayer"):
		print("WALK RESULT FAIL (the native module is not loaded: native/build.sh for this platform)"); quit(2); return
	# (nothing needs drawing: the renderer is there for the furniture's MultiMesh data only; drawing every loaded piece on
	# the software GPU made a frame cost 10x the walk's physics)
	root.disable_3d = true
	Engine.set_meta(&"bake_as_library", true)
	bake = (load(BAKE) as GDScript).new()
	bake.set(&"out", "user://room_walk/")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://room_walk/rooms"))
	bake.call(&"_rooms_load")
	layout = (JSON.parse_string(FileAccess.get_file_as_string(LAYOUT)) as Dictionary).instances
	await _bounds()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(CHAINS))
	var rows: Array = (d as Dictionary).get("rooms", []) if d is Dictionary else d
	var t0 := Time.get_ticks_msec()
	for ri in rows.size():
		var r: Dictionary = rows[ri]
		var id := String(r.id)
		if not only.is_empty() and not only.has(id): continue
		if ri % shard.y != shard.x: continue
		await _place(r)
	var by := {}
	for x: Array in results:
		if not by.has(x[0]): by[x[0]] = [0, 0]
		by[x[0]][0 if x[3] else 1] += 1
	print("WALK TABLE place: legs ok / failed")
	for k: String in by: print("WALK TABLE %-12s %3d ok %3d failed" % [k, by[k][0], by[k][1]])
	if json_out != "":
		var f := FileAccess.open(json_out, FileAccess.WRITE); f.store_string(JSON.stringify(results, " ")); f.close()
	print("WALK RESULT %s (%d failed legs of %d, %d places, %d s)" % ["PASS" if fails == 0 else "FAIL", fails, results.size(), by.size(), (Time.get_ticks_msec() - t0) / 1000])
	quit(0 if fails == 0 else 1)

func _log(place: String, ent: String, leg: String, ok: bool, msg: String) -> void:
	results.append([place, ent, leg, ok, msg])
	if not ok: fails += 1
	print("WALK %s %s %s: %s %s" % ["ok  " if ok else "FAIL", place, ent, leg, msg])

## ------------------------------------------------------------------------------------------------- one place
func _place(r: Dictionary) -> void:
	var id := String(r.id); var piece := String(r.piece); var label := String(r.get("label", ""))
	var nm := ""
	for cand: String in [String(r.get("built", "")), id, "g_" + id]:
		if cand != "" and ResourceLoader.exists(ROOMS + cand + ".scn"): nm = cand; break
	if nm == "": _log(id, "-", "room", false, "no room scene"); return
	world = Node3D.new(); world.name = "W_" + id; root.add_child(world)
	# the target piece first (where the building stands), then its neighbours
	var bld: Node3D = null; var pinst: Node3D = null
	for row: Dictionary in layout:
		if String(row.piece) != piece: continue
		pinst = _add_piece(row)
		bld = _find_bld(pinst, label)
		if bld: break
		pinst.queue_free(); pinst = null
	if bld == null: _log(id, "-", "room", false, "building %s|%s not found in the layout" % [piece, label]); world.queue_free(); await process_frame; return
	var bpos := bld.global_position
	var nload := 0
	for ri in layout.size():
		var row: Dictionary = layout[ri]
		if String(row.piece) == piece or not bounds.has(str(ri)): continue
		var bb: Array = bounds[str(ri)]
		var dx := maxf(0.0, maxf(float(bb[0]) - bpos.x, bpos.x - float(bb[2]))); var dz := maxf(0.0, maxf(float(bb[1]) - bpos.z, bpos.z - float(bb[3])))
		if Vector2(dx, dz).length() > NEAR_PIECES: continue
		_add_piece(row); nload += 1
	print("WALK %s: building %s|%s at %s, %d neighbouring pieces loaded" % [id, piece, label, _v(bpos), nload])
	# the building's collision as the bake makes it: kit shell + gap hulls, cut at the room's doors
	for ch in bld.get_children():
		if ch is StaticBody3D: bld.remove_child(ch); ch.free()
	var rec := {"name": id, "kit": String(bld.get_meta(&"kit")), "piece": piece, "label": label, "xf": bld.global_transform, "tiers": [], "col": []}
	bake.call(&"_bld_col", bld, rec)
	bake.call(&"_room_building", rec, piece)
	for ci in rec.col.size():
		var e: Array = rec.col[ci]
		var sb := StaticBody3D.new(); sb.collision_layer = int(e[2]); sb.collision_mask = int(e[3])
		sb.name = "building_%s_%d" % ["shell" if e[0] is ConcavePolygonShape3D else "gaphull", ci]
		var cs := CollisionShape3D.new(); cs.shape = e[0]; cs.transform = e[1]; sb.add_child(cs); bld.add_child(sb)
	# the room's collision (the bake's file) and the room itself (its props: the walker's targets)
	var room_col := "user://room_walk/rooms/%s_col.res" % nm
	var cd: Resource = ResourceLoader.load(room_col, "", ResourceLoader.CACHE_MODE_IGNORE)
	if cd == null: _log(id, "-", "room", false, "the bake wrote no collision for %s" % nm); world.queue_free(); await process_frame; return
	var rb := StaticBody3D.new(); rb.collision_layer = 1; rb.collision_mask = 0
	var rcs := CollisionShape3D.new(); var csh := ConcavePolygonShape3D.new(); csh.backface_collision = true; csh.set_faces(cd.get(&"data")); rcs.shape = csh
	rb.add_child(rcs); rb.name = "room_col"; bld.add_child(rb)
	var rn: Node3D = (load(ROOMS + nm + ".scn") as PackedScene).instantiate()
	for _i in 4: await physics_frame
	var bx := bld.global_transform
	var ents: Array = rn.get_meta(&"entrances", [])
	var ops: Array = rn.get_meta(&"openings", [])
	var floors: Array = rn.get_meta(&"floors", [])
	if ents.is_empty(): _log(id, "-", "room", false, "the room records no entrance"); rn.free(); world.queue_free(); await process_frame; return
	# the targets: service props (customer side) and the floors' middles, building frame
	var targets: Array = []      # [name, building-frame point, radius it may be reached within]
	var pn := rn.get_node_or_null(^"Props")
	if pn:
		for mmi in pn.get_children():
			if not (mmi is MultiMeshInstance3D) or (mmi as MultiMeshInstance3D).multimesh == null: continue
			var base := String(mmi.name)
			if not SERVICE.has(base): continue
			var mm := (mmi as MultiMeshInstance3D).multimesh
			var ab := mm.mesh.get_aabb()
			for i in mm.instance_count:
				var xf: Transform3D = (mmi as Node3D).transform * mm.get_instance_transform(i)
				var side := float(SERVICE[base])
				# (where a customer stands: 0.75 m out from the face, within 0.5 m of it)
				var face := Vector3(ab.get_center().x, 0.0, (ab.end.z if side > 0 else ab.position.z) + side * 0.75)
				targets.append(["%s#%d" % [base.trim_prefix("prop_"), i], xf * face, 0.5])
	for k in floors.size():
		var f: Array = floors[k]
		targets.append(["floor#%d" % k, Vector3((float(f[0]) + float(f[2])) * 0.5, 0.0, (float(f[1]) + float(f[3])) * 0.5), 1.6])
	# the walkable spots inside the room's floors (and 3 m out past every entrance), world positions
	blocked = {}
	var grid := _grid(bx, floors, ents, ops)
	if map_dir != "": _map(id, grid)
	if grid_only:
		for a2: String in OS.get_cmdline_user_args():
			if not a2.begins_with("--window="): continue      # --window=x0,z0,x1,z1: the grid there, building frame (# free, . blocked, - nothing)
			var wv := a2.trim_prefix("--window=").split(",")
			for j in range(roundi(float(wv[1]) / CELL), roundi(float(wv[3]) / CELL) + 1):
				var row := "%6.2f " % (j * CELL)
				for i in range(roundi(float(wv[0]) / CELL), roundi(float(wv[2]) / CELL) + 1):
					var kk := Vector2i(i, j)
					row += ("#" if wide.has(kk) else "+") if grid.has(kk) else ("." if blocked.has(kk) else "-")
				print("WALK window ", row)
		for k: Vector2i in blocked:      # (what stops him in front of each entrance)
			for e2: Array in ents:
				var ax := String(e2[0]); var at2 := float(e2[1]); var pl2 := float(e2[4]) if e2.size() > 4 else at2
				var al := k.x * CELL if ax == "z" else k.y * CELL; var ac := k.y * CELL if ax == "z" else k.x * CELL
				if al > float(e2[2]) - 0.1 and al < float(e2[3]) + 0.1 and (ac - at2) * signf(pl2 - at2) > -0.5 and (ac - at2) * signf(pl2 - at2) < 2.5:
					print("WALK doorway cell %s (%.2f, %.2f): %s" % [k, k.x * CELL, k.y * CELL, blocked[k]])
		var nb := 0
		for k: Vector2i in blocked:
			if String(blocked[k]) != "-" or nb > 12: continue
			nb += 1
			var w := bx * Vector3(k.x * CELL, 0.0, k.y * CELL)
			print("WALK nogrd cell %s building-frame (%.2f, %.2f)" % [k, k.x * CELL, k.y * CELL])
		rn.free(); world.queue_free(); world = null; await process_frame; return
	# the player
	pl = ClassDB.instantiate(&"CityPlayer"); world.add_child(pl)
	for _i in 6: await physics_frame
	pl.call(&"set_traversal", true)
	body = pl.call(&"get_traversal_body")
	for ei in ents.size():
		var e: Array = ents[ei]
		var en := "door%d(%s %.2f)" % [ei, String(e[0]), (float(e[2]) + float(e[3])) * 0.5]
		var axis := String(e[0]); var at := float(e[1]); var plane := float(e[4]) if e.size() > 4 else at
		var out := signf(plane - at); var mid := (float(e[2]) + float(e[3])) * 0.5
		var sill := 0.0
		for o: Array in ops:
			if o.size() >= 7 and String(o[6]) == "door" and String(o[0]) == axis and absf(float(o[1]) - at) < 0.05 and absf((float(o[2]) + float(o[3])) * 0.5 - mid) < 0.3: sill = float(o[4])
		var P := func(along: float, across: float, y: float) -> Vector3: return bx * (Vector3(along, y, across) if axis == "z" else Vector3(across, y, along))
		var outside: Vector3 = _ground(P.call(mid, plane + out * 2.5, sill + 1.5))
		var door_out: Vector3 = P.call(mid, plane + out * 0.6, sill)
		var inside: Vector3 = P.call(mid, at - out * 1.5, sill)
		if outside.y < -1.0e8: _log(id, en, "in", false, "no ground 2.5 m outside the door"); continue
		pl.call(&"stand_at", outside + Vector3(0, 0.05, 0), 0.0)
		for _i in 20: await physics_frame
		var res: Array = await _walk([door_out, inside], 0.4)
		_log(id, en, "in", res[0], res[1])
		if not res[0]: continue
		if ei == 0:      # the room's insides once, from the first entrance
			for tg: Array in targets:
				var goal: Vector3 = bx * (tg[1] as Vector3)
				var path := _path(grid, body.global_position, goal, float(tg[2]))
				if path.is_empty(): _log(id, en, "reach " + String(tg[0]), false, "no path: no free way for a 0.25 m body from the door to within %.1f m of %s" % [float(tg[2]), _b(bx, goal)]); continue
				var rr: Array = await _walk(path, 0.4)
				_log(id, en, "reach " + String(tg[0]), rr[0], rr[1])
				if not rr[0]:      # set down at the door's inside again: one failed leg must not spoil the next ones
					pl.call(&"stand_at", inside + Vector3(0, 0.05, 0), 0.0)
					for _i in 10: await physics_frame
			var home := _path(grid, body.global_position, inside, 0.3)
			if not home.is_empty(): await _walk(home, 0.4)
		var home2 := _path(grid, body.global_position, inside, 0.3)
		if not home2.is_empty(): await _walk(home2, 0.4)
		var ro: Array = await _walk([inside, door_out, outside], 0.4)
		_log(id, en, "out", ro[0], ro[1])
		if not ro[0]: continue
		# (running, as the phone's stick does at full tilt: in and out again)
		var rin: Array = await _walk([door_out, inside], 0.5, true)
		_log(id, en, "in running", rin[0], rin[1])
		if not rin[0]: continue
		var rout: Array = await _walk([inside, door_out, outside], 0.5, true)
		_log(id, en, "out running", rout[0], rout[1])
	rn.free()
	world.queue_free(); world = null
	for _i in 3: await process_frame

## each layout row's extent (its meshes and colliders), made once and kept in user://
func _bounds() -> void:
	var sha := FileAccess.get_sha256(LAYOUT)
	if FileAccess.file_exists(BOUNDS):
		var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(BOUNDS))
		if v is Dictionary and String((v as Dictionary).get("sha", "")) == sha: bounds = (v as Dictionary).rows; return
	print("WALK making the pieces' extents once (%d rows)" % layout.size())
	for ri in layout.size():
		var row: Dictionary = layout[ri]
		if not ResourceLoader.exists(PIECES + String(row.piece) + ".scn"): continue
		var inst: Node3D = (load(PIECES + String(row.piece) + ".scn") as PackedScene).instantiate()
		var p: Array = row.get("pos", [0, 0, 0])
		var pxf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(row.get("yaw", 0)))), Vector3(float(p[0]), float(p[1]), float(p[2])))
		var lo := Vector2(1e9, 1e9); var hi := -lo
		var st: Array = [[inst, pxf]]      # (not put in the tree: the transforms by hand, meshes only - fast)
		while not st.is_empty():
			var it: Array = st.pop_back(); var n: Node = it[0]; var xf: Transform3D = it[1]
			if n is MeshInstance3D and (n as MeshInstance3D).mesh:
				var ab := xf * (n as MeshInstance3D).mesh.get_aabb()
				lo = lo.min(Vector2(ab.position.x, ab.position.z)); hi = hi.max(Vector2(ab.end.x, ab.end.z))
			for c in n.get_children():
				st.append([c, xf * (c as Node3D).transform if c is Node3D else xf])
		if lo.x < 1e8: bounds[str(ri)] = [lo.x, lo.y, hi.x, hi.y]
		inst.free()
	var f := FileAccess.open(BOUNDS, FileAccess.WRITE); f.store_string(JSON.stringify({"sha": sha, "rows": bounds})); f.close()

func _map(id: String, g: Dictionary) -> void:
	var lo := Vector2i(1 << 20, 1 << 20); var hi := -lo
	for k: Vector2i in g: lo = Vector2i(mini(lo.x, k.x), mini(lo.y, k.y)); hi = Vector2i(maxi(hi.x, k.x), maxi(hi.y, k.y))
	for k: Vector2i in blocked: lo = Vector2i(mini(lo.x, k.x), mini(lo.y, k.y)); hi = Vector2i(maxi(hi.x, k.x), maxi(hi.y, k.y))
	var im := Image.create(hi.x - lo.x + 1, hi.y - lo.y + 1, false, Image.FORMAT_RGB8); im.fill(Color(0.2, 0.2, 0.25))
	for k: Vector2i in g: im.set_pixel(k.x - lo.x, k.y - lo.y, Color.WHITE)
	for k: Vector2i in blocked: im.set_pixel(k.x - lo.x, k.y - lo.y, Color.BLACK if String(blocked[k]) == "-" else Color(0.9, 0.2, 0.2))
	im.resize(im.get_width() * 4, im.get_height() * 4, Image.INTERPOLATE_NEAREST)
	DirAccess.make_dir_recursive_absolute(map_dir)
	im.save_png(map_dir.path_join(id + "_grid.png"))
	var why := {}
	for k: Vector2i in blocked: why[blocked[k]] = int(why.get(blocked[k], 0)) + 1
	print("WALK %s grid: %d free, %d blocked by %s" % [id, g.size(), blocked.size(), str(why)])

func _b(bx: Transform3D, p: Vector3) -> String:
	var l := bx.affine_inverse() * p
	return "(%.2f, %.2f, %.2f in the building's frame)" % [l.x, l.y, l.z]

func _add_piece(row: Dictionary) -> Node3D:
	var inst: Node3D = (load(PIECES + String(row.piece) + ".scn") as PackedScene).instantiate()
	var p: Array = row.get("pos", [0, 0, 0]); inst.position = Vector3(float(p[0]), float(p[1]), float(p[2])); inst.rotation_degrees.y = float(row.get("yaw", 0))
	world.add_child(inst)
	return inst

func _find_bld(n: Node, label: String) -> Node3D:
	if n is Node3D and n.has_meta(&"kit") and String(n.name) == label: return n
	for c in n.get_children():
		var f := _find_bld(c, label)
		if f: return f
	return null

## the ground under a point (the first thing a ray down from it meets within 4 m)
func _ground(p: Vector3) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(p, p + Vector3(0, -4.0, 0)); q.collision_mask = 0xFFFFFFFF & ~2
	var h := world.get_world_3d().direct_space_state.intersect_ray(q)
	return h.position if not h.is_empty() else Vector3(0, -1.0e9, 0)

## walk him to each point in turn; [ok, message]
func _walk(pts: Array, tol: float, run := false) -> Array:
	var y0 := body.global_position.y; var top := y0
	for wi in pts.size():
		var goal: Vector3 = pts[wi]
		var last := wi == pts.size() - 1
		var best := 1.0e9; var since := 0.0; var t := 0.0
		while true:
			var here := body.global_position
			var dv := Vector2(goal.x - here.x, goal.z - here.z)
			var dist := dv.length()
			if not last and dist < 0.3: break
			if last and dist < (tol if run else 0.3):
				# (the last: he is steered onto the spot until he stands - a player brakes by pulling the stick toward
				# where he wants to stand; let go a coast's length early and the walk carried him off the way, into the
				# furniture, which the automatic vault then climbs)
				if run or (body.get(&"hvel") as Vector3).length() < 0.3: break
				if dist < 0.12:
					pl.call(&"set_move", Vector2.ZERO, false); await physics_frame; continue
			if dist < best - 0.05: best = dist; since = 0.0
			since += 1.0 / 60.0; t += 1.0 / 60.0
			if since > 3.0 or t > 60.0:
				pl.call(&"set_move", Vector2.ZERO, false)
				return [false, "stuck at %s, %.2f m short of %s (%s)" % [_v(here), dist, _v(goal), "came no nearer for 3 s" if since > 3.0 else "60 s"]]
			top = maxf(top, body.global_position.y)
			if trace and int(t * 60.0) % 30 == 0: print("WALK trace at %s -> waypoint %d/%d %s (%.2f m)" % [_v(body.global_position), wi + 1, pts.size(), _v(goal), dist])
			var cy := atan2(-dv.x, -dv.y)
			pl.call(&"set_view", cy, cy, 0.25)
			pl.call(&"set_move", Vector2(0, 1), run)
			await physics_frame
	pl.call(&"set_move", Vector2.ZERO, false)
	# (he comes to a stop as a person does: the body's walk carries on for a step or two. The next leg starts once he
	# stands, or the coasting body walks into whatever is ahead - a booth bench - and climbs it)
	for _i in 120:
		await physics_frame
		top = maxf(top, body.global_position.y)
		if (body.get(&"hvel") as Vector3).length() < 0.05: break
	var endd := Vector2(body.global_position.x - (pts.back() as Vector3).x, body.global_position.z - (pts.back() as Vector3).z).length()
	# (where he comes to a stop: walking within 0.6 m of the spot; running, the run carries him on: within 2.5 m)
	if endd > tol + (2.5 if run else 0.6): return [false, "stopped %.2f m from %s (coasted past or short)" % [endd, _v(pts.back())]]
	var climbed := top - maxf(y0, (pts.back() as Vector3).y) > 0.6
	if climbed: return [false, "got there only by climbing %.2f m onto the furniture (a customer walks)" % (top - y0)]
	return [true, "at %s" % _v(body.global_position)]

func _v(p: Vector3) -> String: return "(%.2f, %.2f, %.2f)" % [p.x, p.y, p.z]

## ------------------------------------------------------------------------------------------------- the grid
## spots on a 0.2 m grid over the room's floors and 3 m out past its doors: the ground under it (a ray down) and room
## for the body's capsule standing there (0.35 m up to 1.75 m: steps under 0.35 m are walked); {key: world point}
func _grid(bx: Transform3D, floors: Array, ents: Array, ops: Array) -> Dictionary:
	var g := {}
	var rects: Array = floors.duplicate()
	for e: Array in ents:
		var axis := String(e[0]); var at := float(e[1]); var plane := float(e[4]) if e.size() > 4 else at
		var out := signf(plane - at)
		var a0 := float(e[2]) - 1.0; var a1 := float(e[3]) + 1.0; var c0 := minf(at - out * 1.0, plane + out * 3.0); var c1 := maxf(at - out * 1.0, plane + out * 3.0)
		rects.append([a0, c0, a1, c1] if axis == "z" else [c0, a0, c1, a1])
	var sh := CapsuleShape3D.new(); sh.radius = BODY_R; sh.height = 1.4
	var q := PhysicsShapeQueryParameters3D.new(); q.shape = sh; q.collision_mask = 0xFFFFFFFF & ~2
	var sh2 := CapsuleShape3D.new(); sh2.radius = KEEP_R; sh2.height = 1.4
	var q2 := PhysicsShapeQueryParameters3D.new(); q2.shape = sh2; q2.collision_mask = 0xFFFFFFFF & ~2
	wide = {}
	var ss := world.get_world_3d().direct_space_state
	var ytop := 0.0      # the room's floor: its doors' sill (a window's sill is higher)
	for o: Array in ops: if o.size() >= 7 and String(o[6]) == "door": ytop = maxf(ytop, float(o[4]))
	for f: Array in rects:      # (one grid for all: spot (i, j) stands at (i, j) * CELL, building frame)
		for i in range(ceili(float(f[0]) / CELL), floori(float(f[2]) / CELL) + 1):
			for j in range(ceili(float(f[1]) / CELL), floori(float(f[3]) / CELL) + 1):
				var k := Vector2i(i, j)
				if g.has(k) or blocked.has(k): continue
				var x := i * CELL; var z := j * CELL
				var top := bx * Vector3(x, ytop + 1.2, z)
				var gp := _ground(top)
				if gp.y > -1.0e8:
					q.transform = Transform3D(Basis(), gp + Vector3(0, STEP + 0.02 + 0.7, 0))
					var hits := ss.intersect_shape(q, 1)
					if hits.is_empty():
						g[k] = gp
						q2.transform = q.transform
						if ss.intersect_shape(q2, 1).is_empty(): wide[k] = true
					else: blocked[k] = String((hits[0].collider as Node).name) + "/" + str(hits[0].shape)
				else: blocked[k] = "-"
	return g

## A* on the grid from the spot nearest `from` to any spot within `reach` of `goal`; world points along it
func _path(g: Dictionary, from: Vector3, goal: Vector3, reach: float) -> Array:
	var gw := {}
	for k: Vector2i in wide: gw[k] = g[k]
	var p := _path1(gw, from, goal, reach)
	return p if not p.is_empty() else _path1(g, from, goal, reach)

func _path1(g: Dictionary, from: Vector3, goal: Vector3, reach: float) -> Array:
	var gl := Vector2(goal.x, goal.z)
	var start := Vector2i(); var sd := 1.0e9
	for k: Vector2i in g:
		var p: Vector3 = g[k]
		var d := Vector2(p.x - from.x, p.z - from.z).length()
		if d < sd: sd = d; start = k
	if sd > 0.6: return []
	# breadth first (8 neighbours, no corner cutting): the nearest spot within reach of the goal, by steps
	var came := {start: start}; var q: Array = [start]; var qi := 0
	var end := Vector2i(-99999, -99999)
	while qi < q.size():
		var cur: Vector2i = q[qi]; qi += 1
		var cp: Vector3 = g[cur]
		if Vector2(cp.x, cp.z).distance_to(gl) <= reach: end = cur; break
		for dd: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var nk := cur + dd
			if came.has(nk) or not g.has(nk): continue
			if absf((g[nk] as Vector3).y - cp.y) > STEP: continue
			if dd.x != 0 and dd.y != 0 and (not g.has(cur + Vector2i(dd.x, 0)) or not g.has(cur + Vector2i(0, dd.y))): continue
			came[nk] = cur; q.append(nk)
	if end.x == -99999: return []
	var keys: Array = [end]
	while keys.back() != start: keys.append(came[keys.back()])
	keys.reverse()
	# every spot (0.2 m apart: the body follows the planned way, it does not cut the corners round furniture)
	var out: Array = []
	for i in keys.size(): out.append(g[keys[i]])
	return out
