extends "res://tools/city/bake/bake_runtime.gd"
## PACKAGE G (30 Nov 2026, reports/PLAYTEST_R11.md #23, Yasin: "none of these stairs are climbable, neither are
## ladders, we need them"). The check of reports/PLAYTEST_G.md:
##   godot --headless --fixed-fps 60 --path . -s res://tests/game/test_stairs_ladders.gd [-- --before] [-- --only=K]
## It is the runtime bake itself (this script extends it, so the collision is the bake's own code, not a copy): for a
## sample of the kit buildings the city places with an outdoor stair, the building is set up as a piece has it
## (KitLib.building: its models and its col shell) and given what the bake adds to its collision (B15's parts, and with
## package G the stairs' own shapes). The game's player on the traversal body (CityPlayer, set_traversal) is set at the
## foot of the stair and told to walk up it (set_move, as the keys do), then set at the top and told to walk down.
## Pass, for every stair, both ways:
##   - he gets to the top tread (up) and to the ground at the foot (down);
##   - over the flight he stands on the steps: the ground his probe finds (body.ground_y) is less than one riser of the
##     stair (from its model) off a tread within his radius - not a ramp or a railing over them, which is 0.6 m and
##     more. (Not tighter: his probe is a sphere of his radius and stands on the nosings and the stringers between the
##     treads; and the body itself rides a smooth line over the steps, as the stair move has it.)
##   - the body's own stair mode was on (the existing stair move: body.stairs +1 going up, -1 going down) and no
##     traversal move (vault, climb, step up) was begun to get there.
## --before: the bake's collision as it was before package G (B15's hulls only) - the case Yasin played. It must FAIL.
## Ladders: see the second half (added with the ladder move).
const KitLibT := preload("res://tools/city/pilot/kit_lib.gd")
const ClimbColT := preload("res://tools/city/bake/climb_col.gd")
# the sample: every kit building with an outdoor stair that the city places (counted in the pieces, reports/PLAYTEST_G.md)
const SAMPLE := ["apartments/apt_garden_cream", "apartments/apt_court_white", "apartments/apt_dingbat_teal", "extras/motel_inn_court"]
var fails := 0
var before := false
var only := -1
var only_l := -1
var no_stairs := false
var no_ladders := false
var shots := ""          # (--shots=DIR, in a window: xvfb-run ... --rendering-driver vulkan) a frame every SHOT_EVERY ticks
const SHOT_EVERY := 40
var shot_tag := ""
var shot_kit := ""

func _shot(t: int) -> void:
	if shots == "" or t % SHOT_EVERY != 0: return
	DirAccess.make_dir_recursive_absolute(shots)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_%04d.png" % [shots, shot_tag, t])
var results: Array = []

func _say(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("STAIRS  %s: %s" % ["ok" if ok else "FAIL", what])

func _run() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--before": before = true
		elif a.begins_with("--only="): only = int(a.substr(7))
		elif a.begins_with("--onlyl="): only_l = int(a.substr(8))
		elif a == "--nostairs": no_stairs = true
		elif a.begins_with("--shots="): shots = a.substr(8)
		elif a == "--noladders": no_ladders = true
	print("STAIRS  collision: %s" % ("BEFORE package G (B15 hulls only)" if before else "the bake now (stairs' own shapes)"))
	var floor_b := StaticBody3D.new(); var fc := CollisionShape3D.new(); var fs := BoxShape3D.new(); fs.size = Vector3(200, 1, 200); fc.shape = fs
	floor_b.add_child(fc); floor_b.position = Vector3(0, -0.5, 0); root.add_child(floor_b)
	if shots != "":      # (the frames: a sun, a sky's light and a grey floor to see the ground by)
		var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); sun.shadow_enabled = true; root.add_child(sun)
		var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR
		env.environment.background_color = Color(0.62, 0.74, 0.86); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.environment.ambient_light_color = Color(0.7, 0.72, 0.75); env.environment.ambient_light_energy = 0.8; root.add_child(env)
		var fm := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); fm.mesh = pm
		var mat := StandardMaterial3D.new(); mat.albedo_color = Color(0.45, 0.45, 0.43); fm.material_override = mat; root.add_child(fm)
	if not no_stairs:
		for i in SAMPLE.size():
			if only >= 0 and i != only: continue
			await _one(SAMPLE[i])
	if not no_ladders:
		for i in LADDERS.size():
			if only_l >= 0 and i != only_l: continue
			await _ladder(LADDERS[i])
	print("RESULT %s (%d)" % ["PASS" if fails == 0 else "FAIL", fails])
	quit(0 if fails == 0 else 1)

## the collision the bake gives this kit building, besides its col shell
func _extra(kit: String) -> Array:
	if before or not has_method(&"_bld_gap"): return _gap_hulls(kit)
	return call(&"_bld_gap", kit)

## the treads of the stair (building frame), lowest first: [centre, lo, hi]
func _treads(kit: String) -> Array:
	var KitLib = KitLibT
	var dir: String = KitLib._bdir(kit)
	var nt := ClimbColT._tris(KitLib._tier_file(dir, "near")); var ct := ClimbColT._tris(KitLib._tier_file(dir, "col"))
	var out: Array = []
	var lv := {}
	for i in range(0, nt.size(), 3):
		var a := nt[i]; var b := nt[i + 1]; var c := nt[i + 2]
		var cr := (b - a).cross(c - a)
		if cr.length() * 0.5 < 0.01 or cr.normalized().y < 0.95: continue
		var ce := (a + b + c) / 3.0
		if ce.y < 0.08 or ClimbColT._inside(ce + Vector3(0, 0.01, 0), ct): continue
		var k := roundi(ce.y / 0.02)
		if not lv.has(k): lv[k] = [ce, a.min(b).min(c), a.max(b).max(c)]
		lv[k][1] = (lv[k][1] as Vector3).min(a.min(b).min(c)); lv[k][2] = (lv[k][2] as Vector3).max(a.max(b).max(c))
	var all: Array = []
	for k in lv: all.append(lv[k])
	all.sort_custom(func(p, q): return (p[0] as Vector3).y < (q[0] as Vector3).y)
	# only the levels that are treads of a flight: each one riser up and one tread on from the one before (the same
	# rule as climb_col.gd's find_stairs), runs of at least MIN_STEPS
	var used := {}
	for s in all.size():
		if used.has(s): continue
		var ch := [s]; var cur := s
		while true:
			var nx := -1
			for j in range(cur + 1, all.size()):
				var d: Vector3 = (all[j][0] as Vector3) - (all[cur][0] as Vector3)
				var run := Vector2(d.x, d.z).length()
				if d.y >= ClimbColT.RISER_LO and d.y <= ClimbColT.RISER_HI and run >= ClimbColT.RUN_LO and run <= ClimbColT.RUN_HI: nx = j; break
			if nx < 0: break
			ch.append(nx); cur = nx
		if ch.size() < ClimbColT.MIN_STEPS: continue
		for q in ch: used[q] = true; out.append(all[q])
	out.sort_custom(func(p, q): return (p[0] as Vector3).y < (q[0] as Vector3).y)
	return out

func _one(kit: String) -> void:
	var KitLib = KitLibT
	var st: Array = ClimbColT.kit(kit).stairs
	var tr := _treads(kit)
	if st.is_empty():
		_say(false, "%s: no stair found in its model" % kit); return
	var reg: Dictionary = st[0].region
	# the stair's treads (in its region), lowest first; the way up is from the first to the last
	var steps: Array = []
	for t in tr:
		if ClimbColT._in_box(t[0], reg): steps.append(t)
	var p0: Vector3 = steps[0][0]; var p1: Vector3 = steps[-1][0]
	var up := Vector3(p1.x - p0.x, 0, p1.z - p0.z).normalized()
	# the building turned so that the way up is +Z (ahead of him as the camera starts), and the stair's foot at the origin
	var yaw := atan2(up.x, up.z)      # turn by -yaw: the way up becomes +Z
	var rot := Basis(Vector3.UP, -yaw)
	var bld_pos := -(rot * Vector3(p0.x, 0, p0.z))
	var holder := Node3D.new(); root.add_child(holder)
	var b: Node3D = KitLib.building(holder, kit, Vector3.ZERO, 0.0, "b")
	b.transform = Transform3D(rot, bld_pos)
	var col: StaticBody3D = b.get_node_or_null("col")
	if col == null:
		col = StaticBody3D.new(); col.name = "col"; b.add_child(col)
	var n_extra := 0
	for g: Array in _extra(kit):
		var cs := CollisionShape3D.new(); cs.shape = g[0]; cs.transform = g[1]; col.add_child(cs); n_extra += 1
	for i in 3: await physics_frame
	var xf := b.global_transform
	var top_y: float = (steps[-1][0] as Vector3).y
	var rs: Array = []
	for q in range(1, steps.size()): rs.append((steps[q][0] as Vector3).y - (steps[q - 1][0] as Vector3).y)
	rs.sort()
	var riser: float = rs[rs.size() / 2]      # the stair's own riser, from its model (the kit's: 0.183 m)
	var w_steps: Array = []      # the treads in the world: [y, lo z, hi z, x lo, x hi]
	for s in steps:
		var lo: Vector3 = xf * (s[1] as Vector3); var hi: Vector3 = xf * (s[2] as Vector3)
		w_steps.append([(s[0] as Vector3).y, minf(lo.z, hi.z), maxf(lo.z, hi.z), minf(lo.x, hi.x), maxf(lo.x, hi.x)])
	var cx: float = (xf * p0).x
	var foot := Vector3(cx, 0.0, -1.6)
	var top_far: float = (xf * p1).z
	print("STAIRS  %s: %d treads %.2f to %.2f m, the way up %.1f m long; %d shapes added by the bake" % [kit, steps.size(), (steps[0][0] as Vector3).y, top_y, top_far, n_extra])
	# --- up
	shot_kit = kit.get_file()
	var r_up := await _stairwalk(foot, 0.0, w_steps, top_y, true, top_far)
	_say(r_up.reached, "%s, up: he got to the top tread (highest he stood %.2f m of %.2f)" % [kit, r_up.highest, top_y])
	_say(r_up.worst < riser, "%s, up: on the flight he stood on the steps (his ground worst %.3f m off a tread within his radius, under one riser %.3f; at z, ground, tread %s)" % [kit, r_up.worst, riser, str(r_up.worst_at)])
	_say(r_up.stair_mode and r_up.moves == 0, "%s, up: the body's stair mode took him (stair mode %s; other moves begun %d)" % [kit, "on" if r_up.stair_mode else "never on", r_up.moves])
	# --- down: from the top tread, facing down the stair
	var r_dn := await _stairwalk(Vector3(cx, top_y, top_far), PI, w_steps, top_y, false, 0.0)
	_say(r_dn.reached, "%s, down: he got to the ground at the foot (lowest %.2f m, z %.2f)" % [kit, r_dn.lowest, r_dn.z])
	_say(r_dn.worst < riser, "%s, down: on the flight he stood on the steps (his ground worst %.3f m off a tread within his radius, under one riser %.3f; at z, ground, tread %s)" % [kit, r_dn.worst, riser, str(r_dn.worst_at)])
	_say(r_dn.stair_mode and r_dn.moves == 0, "%s, down: the body's stair mode took him (stair mode %s; other moves begun %d)" % [kit, "on" if r_dn.stair_mode else "never on", r_dn.moves])
	results.append({"kit": kit, "up": r_up, "down": r_dn})
	holder.queue_free()
	for i in 3: await physics_frame

## the tread under the body at (x, z) in the world, or NAN: of the treads within his radius, the one nearest to the
## ground his probe found (his probe is a sphere of his radius, so it stands on the nosing ahead or behind)
func _tread_y(w_steps: Array, x: float, z: float, y: float) -> float:
	var best := NAN
	var r := 0.25      # (the body's RADIUS: its ground probe is a sphere that wide, so it stands on the nosing ahead)
	for s in w_steps:
		if z >= float(s[1]) - r and z <= float(s[2]) + r and x >= float(s[3]) - r and x <= float(s[4]) + r:
			if is_nan(best) or absf(float(s[0]) - y) < absf(best - y): best = float(s[0])
	return best

func _stairwalk(from: Vector3, face: float, w_steps: Array, top_y: float, going_up: bool, top_far: float) -> Dictionary:
	var pl: CharacterBody3D = ClassDB.instantiate(&"CityPlayer"); pl.position = from + Vector3(0, 0.05, 0); root.add_child(pl)
	for i in 5: await physics_frame
	pl.call(&"set_traversal", true)
	var body: CharacterBody3D = pl.call(&"get_traversal_body")
	pl.call(&"stand_at", from, face)
	for i in 40: await physics_frame
	var trav: Node = body.get_node("Traverse")
	var plays0 := int(trav.get(&"plays"))
	pl.call(&"set_move", Vector2(0, 1) if going_up else Vector2(0, -1), false)
	var r := {"reached": false, "highest": -9.0, "lowest": 9.0, "worst": 0.0, "stair_mode": false, "moves": 0, "z": 0.0, "trace": [], "worst_at": []}
	var on_top := 0
	shot_tag = "%s_stairs_%s%s" % [shot_kit, "up" if going_up else "down", "_before" if before else ""]
	for t in 900:
		await physics_frame
		_shot(t)
		var p := body.global_position
		r.highest = maxf(r.highest, p.y); r.lowest = minf(r.lowest, p.y); r.z = p.z
		# what his ground probe stands on (the body's own ground_y; the body itself rides a smooth line over the
		# nosings, as the stair move has it): on the flight it must be a tread, not a ramp or a railing over them
		var gy := float(body.get(&"ground_y"))
		var ty := _tread_y(w_steps, p.x, p.z, gy)
		var over := p.z > float(w_steps[0][1]) + 0.25 and p.z < float(w_steps[-1][2]) - 0.25      # (over the flight, not at its foot or on the floor at its top)
		if over and not is_nan(ty) and int(body.get(&"state")) == 0:
			if absf(gy - ty) > r.worst: r.worst = absf(gy - ty); r.worst_at = [snappedf(p.z, 0.01), snappedf(gy, 0.01), snappedf(ty, 0.01)]
		if int(body.get(&"stairs")) == (1 if going_up else -1): r.stair_mode = true
		if t % 6 == 0: (r.trace as Array).append([snappedf(p.z, 0.01), snappedf(p.y, 0.01)])
		if going_up:
			if p.y >= top_y - 0.05 and p.z >= top_far - 0.1 and int(body.get(&"state")) == 0: on_top += 1
			if on_top > 10: r.reached = true; break
		else:
			if p.y < 0.05 and p.z < -0.6 and int(body.get(&"state")) == 0: r.reached = true; break
		if p.y < -1.0: break
	r.moves = int(trav.get(&"plays")) - plays0
	pl.call(&"set_move", Vector2(0, 0), false)
	pl.call(&"set_traversal", false)
	pl.queue_free()
	for i in 3: await physics_frame
	return r

# ---------------------------------------------------------------- ladders
## every ladder the city places (counted in the pieces, reports/PLAYTEST_G.md): the fire escape's on the brick row
## (a building), the vertical tank's and the park slide's (props). [what, building folder or prop near model, its col]
const LADDERS := [
	["fire escape (ck_brk3_row2_fe)", "ck/ck_brk3_row2_fe", ""],
	["vertical tank", "res://assets/coronado_kit/props/city/prop_tank_vertical_clean_near.glb", "res://assets/coronado_kit/props/city/prop_tank_vertical_col.glb"],
	["park slide", "res://assets/coronado_kit/props/park/prop_slide_clean_near.glb", "res://assets/coronado_kit/props/park/prop_slide_col.glb"],
]

func _say_l(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("LADDER  %s: %s" % ["ok" if ok else "FAIL", what])

## Pass, for every ladder: walking into it at its foot he gets on (the ladder move begins); holding forward he climbs
## and gets off at the top onto what is behind it (standing there, on the ground state, higher than the top rung less
## a rung); walking back over the edge he gets on from the top; holding back he climbs down and stands at the foot.
## --before: the bake as it was (no ladder markers) - he cannot get up.
func _ladder(c: Array) -> void:
	var KitLib = KitLibT
	var holder := Node3D.new(); root.add_child(holder)
	var geo: Node3D
	var L: Dictionary
	if String(c[1]).begins_with("res://"):
		var n: Node = (load(String(c[1])) as PackedScene).instantiate()
		geo = Node3D.new(); holder.add_child(geo); geo.add_child(n)
		var m: MeshInstance3D = ClimbColT._first_mesh(n)
		var Ls: Array = ClimbColT.find_ladders(ClimbColT._mesh_tris_raw(m.mesh))
		L = Ls[0] if not Ls.is_empty() else {}
		var cn: Node = (load(String(c[2])) as PackedScene).instantiate()
		var cm: MeshInstance3D = ClimbColT._first_mesh(cn)
		var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = cm.mesh.create_trimesh_shape(); cs.transform = cm.transform
		sb.add_child(cs); geo.add_child(sb); cn.free()
	else:
		geo = KitLib.building(holder, String(c[1]), Vector3.ZERO, 0.0, "b")
		var Ls: Array = ClimbColT.kit(String(c[1])).ladders
		L = Ls[0] if not Ls.is_empty() else {}
		var col: StaticBody3D = geo.get_node_or_null("col")
		if col:
			for g: Array in _extra(String(c[1])):
				var gs := CollisionShape3D.new(); gs.shape = g[0]; gs.transform = g[1]; col.add_child(gs)
	if L.is_empty():
		_say_l(false, "%s: no ladder found in its model" % c[0]); holder.queue_free(); return
	# turned so that the side it is climbed from faces -Z (he walks +Z into it), its foot at the origin
	var out: Vector3 = L.out
	var a := PI - atan2(out.x, out.z)
	var rot := Basis(Vector3.UP, a)
	var b0: Vector3 = rot * (L.bottom as Vector3)
	geo.transform = Transform3D(rot, -Vector3(b0.x, 0, b0.z))
	if not before:
		var mk := ClimbColT.marker(geo.global_transform, L)
		var n3 := Node3D.new(); n3.transform = mk[0]; n3.set_meta(&"height", mk[1]); n3.set_meta(&"gap", mk[2]); n3.set_meta(&"width", mk[3])
		holder.add_child(n3); n3.add_to_group(&"tl_ladder")
	for i in 3: await physics_frame
	var top_rung: float = (geo.global_transform * (L.top as Vector3)).y
	print("LADDER  %s: %d rungs %.2f to %.2f m, %.2f m apart" % [c[0], int(L.rungs), (geo.global_transform * (L.bottom as Vector3)).y, top_rung, float(L.gap)])
	var pl: CharacterBody3D = ClassDB.instantiate(&"CityPlayer"); pl.position = Vector3(0, 0.05, -2.0); root.add_child(pl)
	for i in 5: await physics_frame
	pl.call(&"set_traversal", true)
	var body: CharacterBody3D = pl.call(&"get_traversal_body")
	pl.call(&"stand_at", Vector3(0, 0, -2.0), 0.0)
	for i in 30: await physics_frame
	var lad: Node = body.get_node_or_null("Ladder")
	if lad == null:
		_say_l(false, "%s: the player's body has no ladder move (this build)" % c[0])
	# up
	pl.call(&"set_move", Vector2(0, 1), false)
	var r := {"on": false, "top_y": -9.0, "stood_top": false, "highest": -9.0, "phases": {}}
	var stood := 0
	shot_tag = "%s_ladder_up%s" % [String(c[0]).get_slice(" (", 0).replace(" ", "_"), "_before" if before else ""]
	for t in 60 * 70:
		await physics_frame
		_shot(t)
		var p := body.global_position
		r.highest = maxf(r.highest, p.y)
		if lad: r.phases[int(lad.get(&"phase"))] = true
		if lad and int(lad.get(&"phase")) == 1: r.on = true
		if p.y > top_rung - float(L.gap) and int(body.get(&"state")) == 0 and not bool(body.call(&"in_move")):
			stood += 1
			if stood > 20: r.stood_top = true; r.top_y = p.y; break
		else: stood = 0
	_say_l(r.on, "%s, up: walking into it at its foot he got on (ladder phases seen %s)" % [c[0], str(r.phases.keys())])
	_say_l(r.stood_top, "%s, up: he climbed it and got off at the top, standing there (at %.2f m; the top rung %.2f, highest %.2f)" % [c[0], r.top_y, top_rung, r.highest])
	# down: walk back over the edge
	pl.call(&"set_move", Vector2(0, -1), false)
	var d := {"on_top": false, "down": false, "lowest": 99.0, "plays": int(lad.get(&"plays")) if lad else 0}
	stood = 0
	shot_tag = "%s_ladder_down" % String(c[0]).get_slice(" (", 0).replace(" ", "_")
	if r.stood_top:
		for t in 60 * 70:
			await physics_frame
			_shot(t)
			var p := body.global_position
			d.lowest = minf(d.lowest, p.y)
			if lad and int(lad.get(&"phase")) == 4: d.on_top = true
			if p.y < 0.05 and int(body.get(&"state")) == 0 and not bool(body.call(&"in_move")):
				stood += 1
				if stood > 20: d.down = true; break
			else: stood = 0
	_say_l(d.on_top, "%s, down: walking back over the edge he got on from the top" % c[0])
	_say_l(d.down, "%s, down: holding back he climbed down and stands at the foot (lowest %.2f m; ladder moves begun %d)" % [c[0], d.lowest, (int(lad.get(&"plays")) if lad else 0)])
	pl.call(&"set_move", Vector2(0, 0), false)
	pl.call(&"set_traversal", false)
	pl.queue_free(); holder.queue_free()
	for i in 3: await physics_frame
