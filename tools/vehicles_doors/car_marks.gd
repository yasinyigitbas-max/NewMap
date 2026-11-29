extends SceneTree
## The car marks for getting in, sitting, driving and the hijacks, per car id, derived from each model's own mesh
## (28 Nov 2026, the car-life job: "Each car model needs its seat, hand-on-wheel and door marks. Derive them from the
## models, per car id, and store them as data").
## Run:  godot --headless --path . -s res://tools/vehicles_doors/car_marks.gd
## Writes res://vehicles/car_marks.json. Car frame (as CityCar): +z forward, +x the car's LEFT (the driver's side),
## y up from the model's origin (the ground the wheels stand on is at the wheels' lowest point).
##
## How each mark is found (every figure below is MINE, not the study's; the study: "How people get into and out of
## cars could not be sourced at all"):
## - door: the hinge and the door's length and height from the cut door meshes (`<car>_q_door_l/_r.res`, made in the
##   hinge's frame by tools/vehicles_doors); the handle 0.80 of the door's length behind the hinge, at its middle
##   height; the window's middle 0.50 of the length behind the hinge, a quarter of the door's height over its middle.
## - seat: rays straight down over the driver's half of the cabin box; the seat's top is the highest hit in the band
##   behind the wheel and ahead of the cabin's back. The hips mark is 0.10 m over that top (a seated body's hip joints
##   sit over the cushion), 0.12 m ahead of the seat's back edge.
## - wheel: rays forward over a window 0.22 to 0.62 m over the hips and 0.22 m either side of them; the wheel is the
##   nearest group of hits; its centre is the middle of that group, its rim the group's half width. If no group is
##   found the wheel is put 0.50 m ahead and 0.28 m over the hips and the mark says "estimated".
## - passenger: the driver's marks mirrored (x -> -x).
## - stand: where a person stands to reach the handle: 0.45 m out from the door's outer face, at the handle's z.
## - half_len, half_w: the body mesh's extent from the origin (for walking round it).
## - roof: the underside of the roof lining over the driver's seat (a ray up from 0.40 m over the cushion).

const OUT := "res://vehicles/car_marks.json"
const IDS := ["stern_e", "volt_s", "stern_g", "volt_x", "sakura_t", "sakura", "van", "fiamma_r", "fiamma_gt", "taxi",
		"bus_city", "bus_mini", "police_e", "police_x", "ambulance", "utility", "tow", "flatbed", "van_custom"]
var _todo: Array = []
var _out := {}
var _frame := 0


func _initialize() -> void:
	for i in IDS.size():
		var id: String = IDS[i]
		var p := "res://vehicles/models/lod/%s_q_body_cut.res" % id
		if not ResourceLoader.exists(p):
			_out[id] = {"model": i, "marks": "none (no cut body: no real doors)"}
			continue
		var m: Mesh = load(p)
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var sh := m.create_trimesh_shape()
		sh.backface_collision = true
		cs.shape = sh
		sb.add_child(cs)
		sb.position = Vector3(i * 20.0, 0.0, 0.0)      # (each car on its own spot)
		root.add_child(sb)
		_todo.append([id, i, m, sb])


func _physics_process(_d: float) -> bool:
	_frame += 1
	if _frame < 3:
		return false
	var ss := root.get_world_3d().direct_space_state
	for t: Array in _todo:
		_out[t[0]] = _marks(ss, t[0], t[1], t[2], t[3])
	var f := FileAccess.open(OUT, FileAccess.WRITE)
	f.store_string(JSON.stringify(_out, "  ", true))
	f.close()
	for id in IDS:
		var r: Dictionary = _out[id]
		if r.has("seat_hips"):
			print("%-10s seat %s  wheel %s r %.2f (%s)  handle %s" % [id, str(r["seat_hips"]), str(r["wheel"]), r["wheel_r"], r["wheel_how"], str(r["handle"])])
		else:
			print("%-10s %s" % [id, r["marks"]])
	print("CAR MARKS WRITTEN ", OUT)
	return true


func _ray(ss: PhysicsDirectSpaceState3D, o: Vector3, a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(o + a, o + b)
	q.hit_back_faces = true
	q.hit_from_inside = true
	return ss.intersect_ray(q)


func _v(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]


func _marks(ss: PhysicsDirectSpaceState3D, id: String, idx: int, m: Mesh, sb: StaticBody3D) -> Dictionary:
	var o := sb.position
	var doors: Dictionary = m.get_meta("doors")
	var cab: Dictionary = m.get_meta("cabin")
	var lo: Vector3 = cab["lo"]
	var hi: Vector3 = cab["hi"]
	var wheels: Array = m.get_meta("wheels")
	var ground := 1e9
	for w: Dictionary in wheels:
		ground = minf(ground, (w["center"] as Vector3).y - float(w["radius"]))
	var dl: Mesh = load("res://vehicles/models/lod/%s_q_door_l.res" % id)
	var da := dl.get_aabb()
	var hinge: Vector3 = (doors["l"] as Dictionary)["hinge"]
	var dlen := da.size.z
	var dh := da.size.y
	# the seat: the height profile of the driver's column (rays down at x = seat_x +- 0.08, the middle of the three),
	# from the hinge backward: the footwell is its lowest stretch; the seat back is the first rise of more than 0.20 m
	# behind the footwell; the cushion is the mean height over the 0.20 m just ahead of the back
	var seat_x := clampf(hinge.x * 0.40, 0.25, 0.45)
	var prof: Array = []      # [z, h]
	var z := hinge.z
	while z > lo.z - 0.10:
		var hs: Array[float] = []
		for dx in [-0.08, 0.0, 0.08]:
			var h := _ray(ss, o, Vector3(seat_x + dx, hi.y - 0.25, z), Vector3(seat_x + dx, lo.y - 0.6, z))
			if not h.is_empty():
				hs.append(h["position"].y - o.y)
		hs.sort()
		prof.append([z, hs[hs.size() / 2] if not hs.is_empty() else ground])
		z -= 0.025
	# the cushion: going back from the hinge, the first flat stretch (heights within 0.05 m of its first) at least
	# 0.25 m long, 0.30 to 0.90 m over the ground, with a rise to 0.20 m over it within the 0.30 m behind it (the back)
	var well := 1e9
	for i in prof.size():
		if float(prof[i][0]) > hinge.z - 0.9:
			well = minf(well, float(prof[i][1]))
	var back_i := -1
	var cush := ground + 0.45
	var back_z := hinge.z - 0.85
	var i0 := 0
	while i0 < prof.size() and back_i < 0:
		var h0 := float(prof[i0][1])
		var i1 := i0
		while i1 + 1 < prof.size() and absf(float(prof[i1 + 1][1]) - h0) < 0.05:
			i1 += 1
		var span := float(prof[i0][0]) - float(prof[i1][0])
		if span >= 0.25 and h0 > ground + 0.30 and h0 < ground + 0.90:
			var mean := 0.0
			for k in range(i0, i1 + 1):
				mean += float(prof[k][1])
			mean /= (i1 - i0 + 1)
			for k in range(i1 + 1, prof.size()):
				if float(prof[i1][0]) - float(prof[k][0]) > 0.30:
					break
				if float(prof[k][1]) > mean + 0.20:
					back_i = k
					back_z = float(prof[k][0])
					cush = mean
					break
		i0 = i1 + 1
	var hips := Vector3(seat_x, cush + 0.10, back_z + 0.13)
	# the wheel: rays forward from a window ahead of the hips
	var pts: Array[Vector3] = []
	var yy := hips.y + 0.22
	while yy < hips.y + 0.62:
		var xx := seat_x - 0.22
		while xx < seat_x + 0.22:
			var h := _ray(ss, o, Vector3(xx, yy, hips.z + 0.15), Vector3(xx, yy, hips.z + 0.95))
			if not h.is_empty():
				pts.append(h["position"] - o)
			xx += 0.03
		yy += 0.03
	var wheel := hips + Vector3(0, 0.28, 0.50)
	var wr := 0.19
	var how := "estimated"
	if pts.size() > 6:
		var nz := 1e9
		for p in pts:
			nz = minf(nz, p.z)
		var grp: Array[Vector3] = []
		for p in pts:
			if p.z < nz + 0.08:
				grp.append(p)
		if grp.size() >= 6:
			var c := Vector3()
			var xa := 1e9
			var xb := -1e9
			for p in grp:
				c += p
				xa = minf(xa, p.x)
				xb = maxf(xb, p.x)
			c /= grp.size()
			var half := (xb - xa) * 0.5
			if half > 0.10 and half < 0.26 and c.z - hips.z > 0.30 and c.z - hips.z < 0.70:
				wheel = c
				wr = half
				how = "found (%d hits)" % grp.size()
	# the roof over his head: the lining's underside, a ray straight up from 0.40 m over the cushion at the seat (29 Nov:
	# the cabin box's top, used before, was the door tool's nominal box, under the real lining by up to 0.2 m)
	var roof_y := hi.y
	var rh := _ray(ss, o, Vector3(seat_x, cush + 0.40, hips.z), Vector3(seat_x, cush + 2.5, hips.z))
	if not rh.is_empty():
		roof_y = rh["position"].y - o.y
	var handle := Vector3(hinge.x + 0.02, hinge.y, hinge.z - 0.80 * dlen)
	var window := Vector3(hinge.x, hinge.y + 0.25 * dh, hinge.z - 0.50 * dlen)
	var stand := Vector3(hinge.x + 0.45, ground, handle.z)
	var box := m.get_aabb()
	return {"model": idx, "ground": snappedf(ground, 0.001),
			"half_len": snappedf(maxf(-box.position.z, box.end.z), 0.001), "half_w": snappedf(maxf(-box.position.x, box.end.x), 0.001),
			"door_l": {"hinge": _v(hinge), "len": snappedf(dlen, 0.001), "height": snappedf(dh, 0.001), "max_deg": (doors["l"] as Dictionary)["max_angle_deg"]},
			"door_r": {"hinge": _v((doors["r"] as Dictionary)["hinge"]), "len": snappedf(dlen, 0.001), "height": snappedf(dh, 0.001), "max_deg": (doors["r"] as Dictionary)["max_angle_deg"]},
			"seat_hips": _v(hips), "seat_top": snappedf(cush, 0.001), "seat_back_z": snappedf(back_z, 0.001), "floor": snappedf(well, 0.001), "seat_found": back_i > 0, "seat_hips_p": _v(Vector3(-hips.x, hips.y, hips.z)),
			"wheel": _v(wheel), "wheel_r": snappedf(wr, 0.001), "wheel_how": how,
			"wheel_l": _v(wheel + Vector3(wr * 0.87, wr * 0.5, 0)), "wheel_r_hand": _v(wheel + Vector3(-wr * 0.87, wr * 0.5, 0)),
			"handle": _v(handle), "window": _v(window), "stand": _v(stand),
			"handle_p": _v(Vector3(-handle.x, handle.y, handle.z)), "window_p": _v(Vector3(-window.x, window.y, window.z)),
			"stand_p": _v(Vector3(-stand.x, stand.y, stand.z)),
			"roof": snappedf(roof_y, 0.001), "roof_how": "found" if not rh.is_empty() else "cabin box"}.merged(_door_glass(id, m))


## The side window's glass in each cut door, in the door mesh's own frame (29 Nov: a broken window is drawn as a hole,
## car_paint.gdshader GLASS_OUT): the box round the door's triangles whose texel (at their middle's UV, in the mask the
## car's material reads: the rebuilt car's own albedo, else the trim sheet, else the old atlas) is glass, alpha 0.42 to
## 0.62 (the shader's glass mask is full there). Only the topmost glass counts (triangles whose middle is within 0.55 m
## of the highest one's: the side window; a stray glass texel low on the panel would otherwise open a hole in it).
func _door_glass(id: String, body: Mesh) -> Dictionary:
	var tex := "res://vehicles/models/Textures/car_atlas_1024.png"
	var cid := "volt_x" if id == "stern_g" else id
	if body.has_meta("vtex") and FileAccess.file_exists("res://vehicles/models/cartex/%s_veh_albedo.png" % cid):
		tex = "res://vehicles/models/cartex/%s_veh_albedo.png" % cid
	elif body.has_meta("cartex"):
		tex = "res://vehicles/models/cartex/trim_albedo.png"
	var img := Image.load_from_file(ProjectSettings.globalize_path(tex))
	var out := {}
	if img == null:
		return out
	if img.is_compressed():
		img.decompress()
	var w := img.get_width()
	var h := img.get_height()
	for k in ["l", "r"]:
		var dp := "res://vehicles/models/lod/%s_q_door_%s.res" % [id, k]
		if not ResourceLoader.exists(dp):
			continue
		var dm: Mesh = load(dp)
		var lo := Vector3(1e9, 1e9, 1e9)
		var hi := -lo
		var n := 0
		var found: Array = []      # [middle y, v0, v1, v2]
		for si in dm.get_surface_count():
			var a := dm.surface_get_arrays(si)
			var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if uv.is_empty():
				continue
			var tri := ix.size() / 3 if not ix.is_empty() else vs.size() / 3
			for t in tri:
				var i0 := ix[t * 3] if not ix.is_empty() else t * 3
				var i1 := ix[t * 3 + 1] if not ix.is_empty() else t * 3 + 1
				var i2 := ix[t * 3 + 2] if not ix.is_empty() else t * 3 + 2
				var u := (uv[i0] + uv[i1] + uv[i2]) / 3.0
				var px := Vector2i(posmod(int(floor(u.x * w)), w), posmod(int(floor(u.y * h)), h))
				var al := img.get_pixelv(px).a
				if al < 0.42 or al > 0.62:
					continue
				found.append([(vs[i0].y + vs[i1].y + vs[i2].y) / 3.0, vs[i0], vs[i1], vs[i2]])
		var top := -1e9
		for f in found:
			top = maxf(top, f[0])
		for f in found:
			if f[0] < top - 0.55:
				continue
			for vi in 3:
				lo = lo.min(f[vi + 1])
				hi = hi.max(f[vi + 1])
			n += 1
		if n > 0:
			out["glass_" + k] = {"lo": _v(lo), "hi": _v(hi), "tris": n}
	return out
