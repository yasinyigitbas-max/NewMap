extends SceneTree
## Are the people's places where the things are? (29 Nov, Yasin: "Most npcs either float or sink into objects")
## Loads every piece of the layout at its place (colliders only: the ground, the props' PropCol, the buildings), then
## for every place of places.bin casts rays at it:
##   a seat (a bench, a picnic table, a cafe or yard seat): is there a seat-high surface (0.25-1.0 m over the place's
##     feet) under the seat point? If not, how far off is the nearest one (searched to 1.5 m)? A seat on the ground
##     (none within 1.5 m) is where people sit in the air or stand.
##   a place one stands or lies at: how far is the ground above (sunk) or below (floating) the place's feet?
##   godot --headless --path . -s res://tools/city/traffic/check_places.gd [-- --fix]
## --fix (run it after make_places.gd): a place one stands or lies at is set onto the ground found (down: 1.5 m; up: a
## door 1 m, any other 0.3 m; else it is moved to the nearest clear ground at its height, 1.5 m at most), and
## a seat with a seat found within 0.5 m is moved onto it; places.bin is written again, nothing else in it changes.
## Headless is right here: colliders keep their transforms (the props' MultiMesh pictures do not, which is why
## make_places.gd needs a renderer). Writes map_dc/coronado/city_kit/traffic/places_check.txt.
const LAYOUT := "res://map_dc/coronado/city_kit/city_grid_layout.json"
const PIECES := "res://map_dc/coronado/city_kit/pieces/"
const PLACES := "res://map_dc/coronado/city_kit/traffic/places.bin"
const OUT := "res://map_dc/coronado/city_kit/traffic/places_check.txt"
const KN := ["home door", "shop door", "beach", "park", "gate", "bus stop", "bench seat", "cafe seat", "beggar", "night corner", "swim"]
var frames := 0
var places: Array = []
var raw: PackedByteArray
var rec := 48
var fix := false
var fixed_y := 0
var fixed_xz := 0
var moved := 0

func _strip(n: Node) -> void:   # (only colliders are kept: the pictures are not needed and cost memory)
	for c in n.get_children():
		if c is VisualInstance3D and not (c is CollisionObject3D): c.free()
		else: _strip(c)

func _initialize() -> void:
	var lay: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	var holder := Node3D.new(); root.add_child(holder)
	var cache := {}
	for inst in lay.instances:
		var path: String = PIECES + String(inst.piece) + ".scn"
		if not cache.has(path):
			cache[path] = load(path) if ResourceLoader.exists(path) else null
		if cache[path] == null: continue
		var n: Node3D = (cache[path] as PackedScene).instantiate()
		_strip(n)
		n.position = Vector3(inst.pos[0], inst.pos[1], inst.pos[2])
		n.rotation = Vector3(0, deg_to_rad(float(inst.get("yaw", 0.0))), 0)
		holder.add_child(n)
	fix = "--fix" in OS.get_cmdline_user_args()
	raw = FileAccess.get_file_as_bytes(PLACES)
	var f := FileAccess.open(PLACES, FileAccess.READ)
	var magic := f.get_32(); var np := f.get_32(); f.get_32()
	rec = 49 if magic == 0x32434C50 else 48
	for k in np:
		var p := {"kind": f.get_8(), "sub": f.get_8(), "zone": f.get_8(), "pose": f.get_8()}
		p.x = f.get_float(); p.y = f.get_float(); p.z = f.get_float(); p.yaw = f.get_float()
		f.get_32(); f.get_float(); f.get_float(); f.get_float(); f.get_32(); f.get_32(); f.get_float()
		p.there = f.get_8() if magic == 0x32434C50 else 0
		p.idx = k
		places.append(p)
	print("CHECKPLACES %d pieces placed, %d places (%s)" % [holder.get_child_count(), places.size(), "PLC2" if magic == 0x32434C50 else "PLC1"])

func _ray(ss: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3) -> float:
	var r := ss.intersect_ray(PhysicsRayQueryParameters3D.create(a, b))
	return -999.0 if r.is_empty() else (r.position as Vector3).y

func _process(_d: float) -> bool:
	frames += 1
	if frames < 3: return false   # (the colliders are in the physics space after a step)
	var ss := root.get_world_3d().direct_space_state
	var seat := {"on a seat": 0, "seat 0.1-0.5 m off": 0, "seat 0.5-1.5 m off": 0, "no seat within 1.5 m": 0}
	var stand := {"ground within 0.1 m": 0, "sunk 0.1-0.3 m": 0, "sunk over 0.3 m": 0, "floating 0.1-0.3 m": 0, "floating over 0.3 m": 0, "no ground": 0}
	var bad: Array = []
	var facing := {"faces its front": 0, "faces its BACK": 0, "cannot tell": 0}
	var by_kind := {}
	for p in places:
		var at := Vector3(p.x, p.y, p.z)
		var kname: String = KN[p.kind] if p.kind < KN.size() else str(p.kind)
		if p.kind == 10: continue   # (in the sea)
		if p.pose == 1 and p.kind != 8:   # a seat (a beggar sits on the ground)
			var h: float = _ray(ss, at + Vector3(0, 1.1, 0), at - Vector3(0, 0.3, 0)) - float(p.y)
			var cls := ""
			if h >= 0.25 and h <= 1.0: cls = "on a seat"   # (0.7-1.0: a bench's convex hull, sloping up to its backrest)
			else:
				var best := 99.0
				for ri in range(1, 16):
					var r := ri * 0.1
					for a in 16:
						var q := at + Vector3(sin(a * TAU / 16.0) * r, 0, cos(a * TAU / 16.0) * r)
						var hh: float = _ray(ss, q + Vector3(0, 1.1, 0), q - Vector3(0, 0.3, 0)) - float(p.y)
						if hh >= 0.25 and hh <= 1.0: best = r; break
					if best < 99.0: break
				cls = "seat 0.1-0.5 m off" if best <= 0.5 else ("seat 0.5-1.5 m off" if best < 99.0 else "no seat within 1.5 m")
				if fix and best <= 0.5: _move_onto_seat(ss, p, at, best)
				bad.append("%s %s at (%.1f, %.1f, %.1f): %s (under the seat point: %s)" % [kname, "far" if p.there else "", p.x, p.y, p.z, cls, ("%.2f m" % h) if h > -500 else "nothing"])
			seat[cls] += 1
			by_kind[kname + ": " + cls] = int(by_kind.get(kname + ": " + cls, 0)) + 1
			if cls == "on a seat" and p.kind == 6 and p.sub != 2:   # which way the bench faces: its hull rises toward the backrest (not a patio seat: its table is in front)
				var fw := Vector3(sin(p.yaw), 0, cos(p.yaw))
				var hf: float = _ray(ss, at + fw * 0.3 + Vector3(0, 1.4, 0), at + fw * 0.3 - Vector3(0, 0.3, 0)) - float(p.y)
				var hb: float = _ray(ss, at - fw * 0.3 + Vector3(0, 1.4, 0), at - fw * 0.3 - Vector3(0, 0.3, 0)) - float(p.y)
				var fc := "faces its front" if hb > hf + 0.1 else ("faces its BACK" if hf > hb + 0.1 else "cannot tell")
				facing[fc] += 1
				if fc == "faces its BACK": bad.append("bench seat at (%.1f, %.1f, %.1f): faces its back (in front %.2f m, behind %.2f m)" % [p.x, p.y, p.z, hf, hb])
		else:
			var g := _ray(ss, at + Vector3(0, 1.6, 0), at - Vector3(0, 2.5, 0))
			var cls := "no ground"
			if g > -500:
				var dy: float = g - p.y
				if absf(dy) <= 0.1: cls = "ground within 0.1 m"
				elif dy > 0.3: cls = "sunk over 0.3 m"
				elif dy > 0.1: cls = "sunk 0.1-0.3 m"
				elif dy < -0.3: cls = "floating over 0.3 m"
				else: cls = "floating 0.1-0.3 m"
			stand[cls] += 1
			# (a door may stand on its stoop, up to 1 m; anywhere else a rise over 0.3 m is more likely a prop's top than the
			# ground: such a place is left as it is, and listed)
			if fix and g > -500 and cls != "ground within 0.1 m" and ((g < p.y and p.y - g <= 1.5) or (g >= p.y and g - p.y <= (1.0 if p.kind <= 1 else 0.3))):   # (down onto the ground: always; up: a door onto its stoop, else 0.3 m)
				raw.encode_float(12 + p.idx * rec + 8, g); fixed_y += 1
			elif fix and cls != "ground within 0.1 m":   # (on a prop's top or by a stair: the nearest clear ground at its height, 1.5 m at most)
				_move_onto_ground(ss, p, at)
			by_kind[kname + ": " + cls] = int(by_kind.get(kname + ": " + cls, 0)) + 1
			if cls != "ground within 0.1 m": bad.append("%s at (%.1f, %.1f, %.1f): %s%s" % [kname, p.x, p.y, p.z, cls, (" (%.2f m)" % (g - p.y)) if g > -500 else ""])
	# (29 Nov) the pavements walkers walk on: their line points (streets.bin) against the ground
	var walk := {"ground within 0.1 m": 0, "sunk 0.1-0.3 m": 0, "sunk over 0.3 m": 0, "floating 0.1-0.3 m": 0, "floating over 0.3 m": 0, "no ground": 0}
	var wbad: Array = []
	if ClassDB.class_exists(&"PeoplePlaces"):
		var pp: Object = ClassDB.instantiate(&"PeoplePlaces")
		var pts: PackedVector3Array = pp.call(&"walk_points", "res://map_dc/coronado/city_kit/traffic/streets.bin", 2.0)
		for q in pts:
			var g := _ray(ss, q + Vector3(0, 1.6, 0), q - Vector3(0, 2.5, 0))
			var cls := "no ground"
			if g > -500:
				var dy: float = g - q.y
				if absf(dy) <= 0.1: cls = "ground within 0.1 m"
				elif dy > 0.3: cls = "sunk over 0.3 m"
				elif dy > 0.1: cls = "sunk 0.1-0.3 m"
				elif dy < -0.3: cls = "floating over 0.3 m"
				else: cls = "floating 0.1-0.3 m"
			walk[cls] += 1
			if cls != "ground within 0.1 m": wbad.append("pavement point at (%.1f, %.2f, %.1f): %s%s" % [q.x, q.y, q.z, cls, (" (%.2f m)" % (g - q.y)) if g > -500 else ""])
	var rep: PackedStringArray = []
	rep.append("CHECKPLACES pavement points (every 2 m): " + str(walk))
	rep.append("CHECKPLACES seats: " + str(seat))
	rep.append("CHECKPLACES bench seats on a seat, which way the sitter faces: " + str(facing))
	rep.append("CHECKPLACES standing and lying: " + str(stand))
	var ks := by_kind.keys(); ks.sort()
	for k in ks: rep.append("CHECKPLACES   %s: %d" % [k, by_kind[k]])
	for l in rep: print(l)
	rep.append("")
	rep.append_array(PackedStringArray(bad))
	rep.append_array(PackedStringArray(wbad))
	var o := FileAccess.open(OUT, FileAccess.WRITE); o.store_string("\n".join(rep) + "\n"); o.close()
	print("CHECKPLACES %d places listed in %s" % [bad.size(), OUT])
	if fix:
		var w := FileAccess.open(PLACES, FileAccess.WRITE); w.store_buffer(raw); w.close()
		print("CHECKPLACES --fix: %d places set onto the ground, %d seats moved onto their seat, %d places moved off a prop or a stair; %s written" % [fixed_y, fixed_xz, moved, PLACES])
	return true

# the seat point at radius r with a seat under it, nearest to where it was (the direction searched again, finer)
func _move_onto_seat(ss: PhysicsDirectSpaceState3D, p: Dictionary, at: Vector3, r: float) -> void:
	for a in 32:
		var q := at + Vector3(sin(a * TAU / 32.0) * r, 0, cos(a * TAU / 32.0) * r)
		var hh: float = _ray(ss, q + Vector3(0, 1.1, 0), q - Vector3(0, 0.3, 0)) - float(p.y)
		if hh >= 0.25 and hh <= 1.0:
			raw.encode_float(12 + p.idx * rec + 4, q.x); raw.encode_float(12 + p.idx * rec + 12, q.z); fixed_xz += 1
			return

func _move_onto_ground(ss: PhysicsDirectSpaceState3D, p: Dictionary, at: Vector3) -> void:
	for ri in range(2, 16):
		var r := ri * 0.1
		for a in 24:
			var q := at + Vector3(sin(a * TAU / 24.0) * r, 0, cos(a * TAU / 24.0) * r)
			var g := _ray(ss, q + Vector3(0, 1.6, 0), q - Vector3(0, 2.5, 0))
			if g > -500 and absf(g - p.y) <= 0.1:
				raw.encode_float(12 + p.idx * rec + 4, q.x); raw.encode_float(12 + p.idx * rec + 8, g); raw.encode_float(12 + p.idx * rec + 12, q.z); moved += 1
				return
