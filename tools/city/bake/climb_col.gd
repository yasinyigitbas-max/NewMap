extends RefCounted
## PACKAGE G (30 Nov 2026, reports/PLAYTEST_R11.md #23, Yasin: "none of these stairs are climbable, neither are
## ladders, we need them"). The collision of the kit's OUTDOOR STAIRS and the places of its LADDERS, for the runtime
## bake (bake_runtime.gd calls `hulls` once per building, where B15 adds what the kit's col shell leaves out).
##
## Why the stairs could not be climbed: a kit building's outside stair is part of its near model, not of its col shell.
## B15 (bake_runtime.gd, _gap_hulls) gives every part the shell leaves out ONE convex hull. A flight of stairs with its
## railings becomes one solid wedge whose top is the railing (about 1 m above the steps) and whose foot is the bottom
## post: a wall about a metre high where the first step should be, and nothing above 3.5 m (GAP_LOW). The player's body
## (native/traversal/src/trav_body.cpp) climbs stairs by its ground probe and its stair mode, which need the steps
## themselves: flat treads with risers between them.
## What this does: each flight of stairs in the near model is found from its treads (flat faces facing up, outside the
## col shell, in an even run); the triangles of the stair (treads, risers, stringers, landing, railings) become ONE
## triangle shape of their own, double-sided; the B15 hulls that stood in for it are left out. Nothing else changes.
##
## Ladders: found from their rungs (thin bars, one above the other at an even spacing). Each ladder is given to the bake
## as a record (bottom and top of its rungs, the side it is climbed from, its width) which the bake turns into a
## marker in the "tl_ladder" group for the traversal's ladder move; its rungs are not made solid here.
##
## The numbers that FIND a stair or a ladder in a model (how flat a tread is, the spacing of rungs) are mine: they sort
## the kit's own geometry, they are not movement. They were checked against the kit (survey in reports/PLAYTEST_G.md):
## every stair in the kit has 0.183 m risers and 0.27 to 0.28 m treads, as the study's "Stair tread | 0.28 m minimum".

const UP_N := 0.95          # a tread faces up within about 18 degrees (mine: sorting)
const TREAD_MIN_AREA := 0.01
const RISER_LO := 0.10      # the study: "Stair riser | 0.10 to 0.18 m (US accessible), 0.15 to 0.22 m (UK homes), up to 0.24 m (US workplace)"
const RISER_HI := 0.24
const RUN_LO := 0.20        # a tread's run (mine: sorting; the kit's are 0.27 to 0.28 m; roof steps of 0.47 m are left out)
const RUN_HI := 0.40
const MIN_STEPS := 4        # a run of at least 4 treads is a flight (mine: sorting)
const SET_GAP := 3.0        # flights whose treads come within 3 m are one stair (two flights and their landing; mine)
const GROW := 0.25          # the stair's region reaches this far past its treads (stringers, railings; mine)
const RAIL_UP := 1.3        # and this high above its top tread (railings; mine)
const RUNG_THIN := 0.08     # a rung: a bar at most 8 cm thick, 0.25 to 0.9 m wide (mine: sorting)
const RUNG_W_LO := 0.25
const RUNG_W_HI := 0.9
const RUNG_GAP_LO := 0.2    # rungs 0.2 to 0.45 m apart (mine: sorting; the kit's ladders are 0.29 to 0.33 m)
const RUNG_GAP_HI := 0.45
const MIN_RUNGS := 5

static var _cache := {}     # kit folder -> {"stairs": [...], "ladders": [...], "regions": [...]}

# ---------------------------------------------------------------- the kit's models
static func _first_mesh(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh: return n
	for c in n.get_children():
		var m := _first_mesh(c)
		if m: return m
	return null

static func _mesh_tris(mi: MeshInstance3D, xf: Transform3D) -> PackedVector3Array:
	var out := PackedVector3Array()
	for si in mi.mesh.get_surface_count():
		var a := mi.mesh.surface_get_arrays(si)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		if idx.is_empty(): idx = PackedInt32Array(range(v.size()))
		for i in idx: out.append(xf * v[i])
	return out

## the near model's triangles in the building's frame, as B15 reads them (its first mesh, in its own place)
static func _tris(file: String) -> PackedVector3Array:
	if file == "": return PackedVector3Array()
	var n: Node = (load(file) as PackedScene).instantiate()
	var m := _first_mesh(n)
	var t := _mesh_tris(m, m.transform) if m else PackedVector3Array()
	n.free()
	return t

## a point is inside the col shell when a ray straight up crosses it an odd number of times
static func _inside(p: Vector3, ct: PackedVector3Array) -> bool:
	var hits := 0
	for i in range(0, ct.size(), 3):
		if Geometry3D.ray_intersects_triangle(p, Vector3.UP, ct[i], ct[i + 1], ct[i + 2]) != null: hits += 1
	return hits % 2 == 1

# ---------------------------------------------------------------- stairs
## each stair as {"lo": Vector3, "hi": Vector3} (its region, building frame), from the treads of the near model
static func find_stairs(nt: PackedVector3Array, ct: PackedVector3Array) -> Array:
	var levels := {}     # height key -> [area sum, weighted centre sum, lo, hi]
	for i in range(0, nt.size(), 3):
		var a := nt[i]; var b := nt[i + 1]; var c := nt[i + 2]
		var cr := (b - a).cross(c - a); var ar := cr.length() * 0.5
		if ar < TREAD_MIN_AREA or cr.normalized().y < UP_N: continue
		var ce := (a + b + c) / 3.0
		if not ct.is_empty() and _inside(ce + Vector3(0, 0.01, 0), ct): continue
		var k := roundi(ce.y / 0.02)
		if not levels.has(k): levels[k] = [0.0, Vector3(), ce, ce]
		var L: Array = levels[k]
		L[0] = float(L[0]) + ar; L[1] = (L[1] as Vector3) + ce * ar
		for q in [a, b, c]: L[2] = (L[2] as Vector3).min(q); L[3] = (L[3] as Vector3).max(q)
	var lv: Array = []
	for k in levels:
		var L: Array = levels[k]
		lv.append({"c": (L[1] as Vector3) / float(L[0]), "lo": L[2], "hi": L[3]})
	lv.sort_custom(func(p, q): return (p.c as Vector3).y < (q.c as Vector3).y)
	# flights: from each level, the next level up one riser and one tread on
	var flights: Array = []
	var used := {}
	for s in lv.size():
		if used.has(s): continue
		var ch := [s]; var cur := s
		while true:
			var nx := -1
			for j in range(cur + 1, lv.size()):
				var d: Vector3 = (lv[j].c as Vector3) - (lv[cur].c as Vector3)
				var run := Vector2(d.x, d.z).length()
				if d.y >= RISER_LO and d.y <= RISER_HI and run >= RUN_LO and run <= RUN_HI: nx = j; break
			if nx < 0: break
			ch.append(nx); cur = nx
		if ch.size() < MIN_STEPS: continue
		var lo: Vector3 = lv[ch[0]].lo; var hi: Vector3 = lv[ch[0]].hi
		for q in ch: used[q] = true; lo = lo.min(lv[q].lo); hi = hi.max(lv[q].hi)
		flights.append({"lo": lo, "hi": hi, "steps": ch.size()})
	# flights close to each other are one stair (the landing between them is in its region)
	var sets: Array = []
	for f in flights:
		var into := -1
		for si in sets.size():
			var s: Dictionary = sets[si]
			var gx := maxf(0.0, maxf((s.lo as Vector3).x - (f.hi as Vector3).x, (f.lo as Vector3).x - (s.hi as Vector3).x))
			var gz := maxf(0.0, maxf((s.lo as Vector3).z - (f.hi as Vector3).z, (f.lo as Vector3).z - (s.hi as Vector3).z))
			if Vector2(gx, gz).length() <= SET_GAP: into = si; break
		if into < 0: sets.append({"lo": f.lo, "hi": f.hi, "steps": f.steps})
		else:
			var s: Dictionary = sets[into]
			s.lo = (s.lo as Vector3).min(f.lo); s.hi = (s.hi as Vector3).max(f.hi); s.steps = int(s.steps) + int(f.steps)
	var out: Array = []
	for s in sets:
		out.append({"lo": (s.lo as Vector3) - Vector3(GROW, 0.3, GROW), "hi": (s.hi as Vector3) + Vector3(GROW, RAIL_UP, GROW), "steps": s.steps})
	return out

static func _in_box(p: Vector3, r: Dictionary) -> bool:
	var lo: Vector3 = r.lo; var hi: Vector3 = r.hi
	return p.x >= lo.x and p.y >= lo.y and p.z >= lo.z and p.x <= hi.x and p.y <= hi.y and p.z <= hi.z

## a stair's triangle shape (building frame) of every near triangle whose middle is in its region
static func stair_shape(nt: PackedVector3Array, r: Dictionary) -> Array:
	var f := PackedVector3Array()
	var c: Vector3 = ((r.lo as Vector3) + (r.hi as Vector3)) * 0.5
	for i in range(0, nt.size(), 3):
		if _in_box((nt[i] + nt[i + 1] + nt[i + 2]) / 3.0, r): f.append(nt[i] - c); f.append(nt[i + 1] - c); f.append(nt[i + 2] - c)
	if f.size() < 9: return []
	var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(f)
	return [s, Transform3D(Basis(), c)]

# ---------------------------------------------------------------- ladders
## each ladder as {"bottom": Vector3 (the lowest rung's middle), "top": Vector3 (the highest), "out": Vector3 (level,
## the side it is climbed from: away from the wall or the tank it stands on), "width": float}, building frame
static func find_ladders(nt: PackedVector3Array) -> Array:
	# connected parts of the model (by shared corners), each part's box
	var key_of := {}; var par: Array = []      # (an Array, not a packed one: the lambda below changes it in place)
	var vid := PackedInt32Array(); vid.resize(nt.size())
	for i in nt.size():
		var k := Vector3i((nt[i] * 200.0).round())
		if not key_of.has(k): key_of[k] = par.size(); par.append(par.size())
		vid[i] = key_of[k]
	var find := func(x: int) -> int:
		while par[x] != x: par[x] = par[par[x]]; x = par[x]
		return x
	for i in range(0, nt.size(), 3):
		var ra: int = find.call(vid[i]); var rb: int = find.call(vid[i + 1]); var rc: int = find.call(vid[i + 2])
		par[rb] = ra; par[find.call(rc)] = ra
	var box := {}
	for i in nt.size():
		var r: int = find.call(vid[i])
		if not box.has(r): box[r] = [nt[i], nt[i]]
		box[r][0] = (box[r][0] as Vector3).min(nt[i]); box[r][1] = (box[r][1] as Vector3).max(nt[i])
	var rungs: Array = []     # [middle, width, along x?]
	for r in box:
		var lo: Vector3 = box[r][0]; var hi: Vector3 = box[r][1]; var sz := hi - lo
		if sz.y < RUNG_THIN and minf(sz.x, sz.z) < RUNG_THIN and maxf(sz.x, sz.z) > RUNG_W_LO and maxf(sz.x, sz.z) < RUNG_W_HI:
			rungs.append([(lo + hi) * 0.5, maxf(sz.x, sz.z), sz.x > sz.z])
	var out: Array = []
	var taken := {}
	for i in rungs.size():
		if taken.has(i): continue
		var col: Array = []
		for j in rungs.size():
			var d: Vector3 = (rungs[j][0] as Vector3) - (rungs[i][0] as Vector3)
			if Vector2(d.x, d.z).length() < 0.05 and rungs[j][2] == rungs[i][2]: col.append(j)
		if col.size() < MIN_RUNGS: continue
		col.sort_custom(func(p, q): return (rungs[p][0] as Vector3).y < (rungs[q][0] as Vector3).y)
		var gaps: Array = []
		for q in range(1, col.size()): gaps.append((rungs[col[q]][0] as Vector3).y - (rungs[col[q - 1]][0] as Vector3).y)
		gaps.sort()
		var med: float = gaps[gaps.size() / 2]
		if med < RUNG_GAP_LO or med > RUNG_GAP_HI: continue
		for q in col: taken[q] = true
		var b: Vector3 = rungs[col[0]][0]; var t: Vector3 = rungs[col[-1]][0]
		# the side it is climbed from: the one of the two level normals of the rung line that has nothing of the model
		# close in front of it (the wall or the tank is behind the ladder)
		var n := Vector3(0, 0, 1) if rungs[i][2] else Vector3(1, 0, 0)
		var mid := (b + t) * 0.5
		if _blocked(nt, mid, n) > _blocked(nt, mid, -n): n = -n
		out.append({"bottom": b, "top": t, "out": n, "width": rungs[i][1], "rungs": col.size(), "gap": med})
	return out

## how near (0 to 1) the model is in front of p along d (1: touching, 0: nothing within 1 m)
static func _blocked(nt: PackedVector3Array, p: Vector3, d: Vector3) -> float:
	var best := 0.0
	for i in range(0, nt.size(), 3):
		var h = Geometry3D.ray_intersects_triangle(p + d * 0.06, d, nt[i], nt[i + 1], nt[i + 2])
		if h != null:
			var dist := ((h as Vector3) - p).length()
			if dist < 1.0: best = maxf(best, 1.0 - dist)
	return best

# ---------------------------------------------------------------- what the bake calls
## the kit's stairs and ladders, measured once per kit folder
static func kit(folder: String) -> Dictionary:
	if _cache.has(folder): return _cache[folder]
	var KitLib = load("res://tools/city/pilot/kit_lib.gd")
	var dir: String = KitLib._bdir(folder)
	var nt := _tris(KitLib._tier_file(dir, "near"))
	var ct := _tris(KitLib._tier_file(dir, "col"))
	var res := {"stairs": [], "ladders": []}
	if not nt.is_empty():
		for r in find_stairs(nt, ct):
			var sh := stair_shape(nt, r)
			if not sh.is_empty(): (res.stairs as Array).append({"region": r, "shape": sh})
		res.ladders = find_ladders(nt)
	_cache[folder] = res
	return res

## B15's hulls for this kit with the stairs' own shapes in place of the hulls that stood in for them
static func hulls(folder: String, gap: Array) -> Array:
	var k := kit(folder)
	if (k.stairs as Array).is_empty(): return gap
	var out: Array = []
	for g: Array in gap:
		var c: Vector3 = (g[1] as Transform3D).origin
		var under := false
		for s: Dictionary in k.stairs:
			if _in_box(c, s.region): under = true; break
		if not under: out.append(g)
	for s: Dictionary in k.stairs: out.append(s.shape)
	return out

# ---------------------------------------------------------------- ladder markers in the cells
## The props that carry a ladder (the kit survey of reports/PLAYTEST_G.md; a garden arbor's lattice, a shop's shelves
## and racks look like rungs and are not ladders, so props are taken by name, buildings by what their model has)
const LADDER_PROPS := ["prop_tank_vertical", "prop_slide", "prop_dock_crane", "prop_quay_straight", "prop_pier_thead"]
static var _prop_cache := {}

static func _mesh_tris_raw(m: Mesh) -> PackedVector3Array:
	var out := PackedVector3Array()
	for si in m.get_surface_count():
		var a := m.surface_get_arrays(si)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		if idx.is_empty(): idx = PackedInt32Array(range(v.size()))
		for i in idx: out.append(v[i])
	return out

## a ladder's marker in the world: its place is the lowest rung's middle, its +Z the side it is climbed from; metas
## height (lowest to highest rung), gap (between rungs), width
static func marker(xf: Transform3D, L: Dictionary) -> Array:
	var b: Vector3 = xf * (L.bottom as Vector3); var t: Vector3 = xf * (L.top as Vector3)
	var o: Vector3 = xf.basis * (L.out as Vector3); o.y = 0; o = o.normalized()
	var s := xf.basis.get_scale()
	return [Transform3D(Basis.looking_at(-o, Vector3.UP), b), t.y - b.y, float(L.gap) * s.y, float(L.width) * maxf(s.x, s.z)]

## (bake, _building) a kit building's ladders into its cell
static func add_building(bake: Object, b: Node3D, folder: String) -> void:
	var L: Array = kit(folder).ladders
	if L.is_empty(): return
	var c: Vector2i = bake.call(&"_cell_of", b.global_position)
	if not bake.call(&"_cell_wanted", c): return
	var cell: Dictionary = bake.call(&"_cell", c)
	if not cell.has("ladders"): cell["ladders"] = []
	for l: Dictionary in L: (cell.ladders as Array).append(marker(b.global_transform, l))

## (bake, _props, near tier) the ladders of every placed prop that carries one
static func add_props(bake: Object, mmi: MultiMeshInstance3D, nm: String) -> void:
	var hit := false
	for p: String in LADDER_PROPS:
		if nm.begins_with(p): hit = true; break
	if not hit or mmi.multimesh == null or mmi.multimesh.mesh == null: return
	var m: Mesh = mmi.multimesh.mesh
	if not _prop_cache.has(nm): _prop_cache[nm] = find_ladders(_mesh_tris_raw(m))
	var L: Array = _prop_cache[nm]
	if L.is_empty(): return
	for i in mmi.multimesh.instance_count:
		var xf := mmi.global_transform * mmi.multimesh.get_instance_transform(i)
		var c: Vector2i = bake.call(&"_cell_of", xf.origin)
		if not bake.call(&"_cell_wanted", c): continue
		var cell: Dictionary = bake.call(&"_cell", c)
		if not cell.has("ladders"): cell["ladders"] = []
		for l: Dictionary in L: (cell.ladders as Array).append(marker(xf, l))

## (bake, writing a cell) one Node3D per ladder, in the group "tl_ladder" (kept in the saved scene), for the traversal's
## ladder move (native/traversal/src/trav_ladder.cpp)
static func write(root: Node3D, cell: Dictionary) -> void:
	var L: Array = cell.get("ladders", [])
	for i in L.size():
		var n := Node3D.new(); n.name = "ladder_%d" % i
		n.transform = (L[i][0] as Transform3D).translated(-root.position) if root.position != Vector3.ZERO else L[i][0]
		n.set_meta(&"height", float(L[i][1])); n.set_meta(&"gap", float(L[i][2])); n.set_meta(&"width", float(L[i][3]))
		n.add_to_group(&"tl_ladder", true)
		root.add_child(n)
