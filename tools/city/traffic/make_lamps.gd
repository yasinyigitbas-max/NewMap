extends SceneTree
## Where each car model's own lamps are (PLAYTEST_R11 #29, Yasin 30 Nov: "cars stop lights arent on the models stop
## light, they trail behind at least half a meter as floating red dots"). The traffic drew every car's glows at the same
## made-up places of its box (x 0.70 half width, y 0.47 height, z 1.01 half length). This reads each model's near mesh
## (vehicles/models/lod/<id>_q.res, the mesh CityTraffic draws) and the texture its near material shows (the model's own
## albedo, or the trim sheet, or the old atlas: as CityTraffic::_ready picks it), and finds the lamps by their colour:
##   tail lamps: red texels (r > 0.1, r > 2.5 g, r > 2.5 b: bright and dark red lenses) on faces that look backwards (normal z < -0.35), behind the
##               rear axle, between 0.25 and 1.6 m up;
##   head lamps: bright white or warm texels (min channel > 0.62) on faces that look forwards (normal z > 0.35), ahead
##               of the front axle, between 0.25 and 1.3 m up.
## A band of that colour 10 cm high that reaches from the car's middle out to its side is a stripe, not a lamp, and is
## left out. The lamp is the area-weighted middle of those faces on each side (x > 0 left, x < 0 right); the two sides are made
## mirror images (their mean |x|, y, z). A find that is weak (not a mirrored pair, under 0.015 m2, more than 0.45 m in
## from the car's end) is not used: the lamp
## goes on the model's own end face. Writes res://tools/city/traffic/car_lamps.json, the report, and the C++ table
## native/src/veh_lamps.h (CityTraffic's lamp glows).
##   godot --headless --path . -s res://tools/city/traffic/make_lamps.gd
const IDS := ["stern_e", "volt_s", "stern_g", "volt_x", "sakura_t", "sakura", "van", "fiamma_r", "fiamma_gt", "taxi", "bus_city", "bus_mini",
		"police_e", "police_x", "ambulance", "utility", "tow", "flatbed", "van_custom"]   # (car_models.h, in its order)
var images := {}

func _image(path: String) -> Image:
	if images.has(path): return images[path]
	var im: Image = null
	if ResourceLoader.exists(path):
		var tx: Texture2D = load(path)
		if tx != null: im = tx.get_image()
	if im == null and FileAccess.file_exists(path): im = Image.load_from_file(path)
	if im != null and im.is_compressed(): im.decompress()
	images[path] = im
	return im

func _texture_of(id: String) -> Array:   # [image, how]: the near material's texture, as CityTraffic::_ready picks it
	var t := "volt_x" if id == "stern_g" else id
	var base := "res://vehicles/models/lod/" + id
	var cx := "res://vehicles/models/cartex/"
	var qb: Mesh = load(base + "_q_body.res") if ResourceLoader.exists(base + "_q_body.res") else null
	if qb != null and qb.has_meta("vtex") and ResourceLoader.exists(cx + t + "_veh_albedo.png"): return [_image(cx + t + "_veh_albedo.png"), "own albedo"]
	if qb != null and qb.has_meta("cartex") and ResourceLoader.exists(cx + t + "_car_normal.png") and ResourceLoader.exists(cx + t + "_far_albedo.png"): return [_image(cx + "trim_albedo.png"), "trim sheet"]
	return [_image("res://vehicles/models/Textures/car_atlas_1024.png"), "atlas"]

func _initialize() -> void:
	var out := {}
	var rep := PackedStringArray()
	rep.append("car_lamps.json, made by tools/city/traffic/make_lamps.gd (PLAYTEST_R11 #29). Metres in the model's frame (x left, y up, z forward).")
	for m in IDS.size():
		var id: String = IDS[m]
		var mesh: Mesh = load("res://vehicles/models/lod/" + id + "_q.res")
		if mesh == null: rep.append("%s: NO MESH" % id); continue
		var ti := _texture_of(id)
		var img: Image = ti[0]
		if img == null: rep.append("%s: NO TEXTURE" % id); continue
		var ab := mesh.get_aabb()
		var w := img.get_width(); var h := img.get_height()
		# the wheels (body mesh meta) give the axles; else the box's thirds
		var zf := ab.position.z + ab.size.z * 0.70; var zr := ab.position.z + ab.size.z * 0.30
		var bm: Mesh = load("res://vehicles/models/lod/" + id + "_q_body.res") if ResourceLoader.exists("res://vehicles/models/lod/" + id + "_q_body.res") else null
		if bm != null and bm.has_meta("wheels"):
			var zs := []
			for wd in bm.get_meta("wheels"): zs.append(float((wd as Dictionary).get("center", Vector3()).z))
			if zs.size() == 4: zs.sort(); zr = (zs[0] + zs[1]) * 0.5; zf = (zs[2] + zs[3]) * 0.5
		var acc := { "tail": [Vector3.ZERO, 0.0, Vector3.ZERO, 0.0], "head": [Vector3.ZERO, 0.0, Vector3.ZERO, 0.0] }
		var faces := []   # [kind, middle, area] of every face of lamp colour
		for sidx in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(sidx)
			var vv: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV] if arr[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
			var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if uv.size() != vv.size(): continue
			var n_tri := ix.size() / 3 if ix.size() > 0 else vv.size() / 3
			for k in n_tri:
				var a := ix[k * 3] if ix.size() > 0 else k * 3
				var b := ix[k * 3 + 1] if ix.size() > 0 else k * 3 + 1
				var c := ix[k * 3 + 2] if ix.size() > 0 else k * 3 + 2
				var pa := vv[a]; var pb := vv[b]; var pc := vv[c]
				var cr := (pb - pa).cross(pc - pa)
				var area := cr.length() * 0.5
				if area < 1.0e-7: continue
				# (Godot's front faces wind clockwise: the outward normal is the cross product turned round)
				var nrm := -cr.normalized()
				var ctr := (pa + pb + pc) / 3.0
				var u := (uv[a] + uv[b] + uv[c]) / 3.0
				var px := clampi(int(fposmod(u.x, 1.0) * w), 0, w - 1); var py := clampi(int(fposmod(u.y, 1.0) * h), 0, h - 1)
				var col := img.get_pixel(px, py)
				var red := col.r > 0.1 and col.r > 2.5 * col.g and col.r > 2.5 * col.b   # (bright red lenses, and the dark red of several models)
				var white := minf(col.r, minf(col.g, col.b)) > 0.62
				var kind := ""
				if red and absf(nrm.z) > 0.35 and nrm.z < 0.0 and ctr.z < zr and ctr.y > 0.25 and ctr.y < 1.6: kind = "tail"
				elif white and nrm.z > 0.35 and ctr.z > zf and ctr.y > 0.25 and ctr.y < 1.3: kind = "head"
				if kind == "": continue
				faces.append([kind, ctr, area])
		# a band of lamp colour 10 cm high that reaches from the car's middle (|x| < 0.3 m) out to its side (|x| > 0.6 m) is a
		# stripe or a bar across the car, not a lamp (the ambulance's red stripe pulled its glows half a metre up)
		var reach := {}   # kind + y band -> [nearest |x|, furthest |x|]
		for fc in faces:
			var key: String = fc[0] + str(int(floor((fc[1] as Vector3).y / 0.1)))
			var ax := absf((fc[1] as Vector3).x)
			var rr: Array = reach.get(key, [9.0, 0.0])
			reach[key] = [minf(rr[0], ax), maxf(rr[1], ax)]
		var stripes := 0
		for fc in faces:
			var key: String = fc[0] + str(int(floor((fc[1] as Vector3).y / 0.1)))
			if float(reach[key][0]) < 0.3 and float(reach[key][1]) > 0.6: stripes += 1; continue
			var ctr: Vector3 = fc[1]; var area: float = fc[2]
			var e: Array = acc[fc[0]]
			if ctr.x >= 0.0: e[0] += ctr * area; e[1] += area
			else: e[2] += ctr * area; e[3] += area
		var rec := { "model": m, "texture": ti[1], "aabb_min": [ab.position.x, ab.position.y, ab.position.z], "aabb_max": [ab.end.x, ab.end.y, ab.end.z] }
		var line := "%-10s %-10s box z %.2f..%.2f y %.2f..%.2f x %.2f..%.2f" % [id, ti[1], ab.position.z, ab.end.z, ab.position.y, ab.end.y, ab.position.x, ab.end.x]
		for kind in ["tail", "head"]:
			var e: Array = acc[kind]
			var weak: bool = float(e[1]) <= 0.0 or float(e[3]) <= 0.0
			if not weak:   # (a lamp is a pair: both sides found, mirror images within 15 cm, 0.015 m2 at least)
				var l0: Vector3 = e[0] / e[1]; var r0: Vector3 = e[2] / e[3]
				weak = absf(l0.x + r0.x) > 0.15 or absf(l0.y - r0.y) > 0.15 or absf(l0.z - r0.z) > 0.15 or e[1] + e[3] < 0.015 or minf(l0.x, -r0.x) < 0.15
				# (and on the car's end: within 0.45 m of its rear (the tow truck's boom reaches 0.35 m past its lamps) / front; white texels a metre in are a windscreen or a door)
				var zend := ab.position.z if kind == "tail" else ab.end.z
				weak = weak or absf((l0.z + r0.z) * 0.5 - zend) > 0.45
			if weak:
				# (no lamp colour on that model's faces, as on the small bus's trim sheet: on its own rear / front face, at the
				# old share of its height and width, NOT at its box's end)
				var fb := Vector3(ab.end.x * 0.70, ab.position.y + ab.size.y * 0.40, (ab.position.z + 0.02) if kind == "tail" else (ab.end.z - 0.02))
				rec[kind] = [fb.x, fb.y, fb.z]; rec[kind + "_how"] = "not found by colour: on its own end face"
				line += " | %s NOT FOUND (%.4f / %.4f m2): its end face x %.2f y %.2f z %.2f" % [kind, e[1], e[3], fb.x, fb.y, fb.z]; continue
			var l: Vector3 = e[0] / e[1]; var r: Vector3 = e[2] / e[3]
			var p := Vector3((l.x - r.x) * 0.5, (l.y + r.y) * 0.5, (l.z + r.z) * 0.5)
			rec[kind] = [p.x, p.y, p.z]
			rec[kind + "_area"] = e[1] + e[3]
			line += " | %s x %.2f y %.2f z %.2f (sides %.2f / %.2f, %.3f m2)" % [kind, p.x, p.y, p.z, l.x, r.x, e[1] + e[3]]
		out[id] = rec
		rep.append(line)
	var f := FileAccess.open("res://tools/city/traffic/car_lamps.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "  ", true)); f.close()
	# the C++ table (native/src/veh_lamps.h): no data file at run time (the phone app packs only the files it lists)
	var hdr := PackedStringArray()
	hdr.append("// GENERATED by tools/city/traffic/make_lamps.gd (PLAYTEST_R11 #29): each car model's own tail (stop) lamps, found")
	hdr.append("// on its near mesh by the colour of its texture (tools/city/traffic/car_lamps_report.txt). Do not edit: run the tool.")
	hdr.append("// Metres in the model's frame: x to the left (the lamp on the right side is -x), y up, z forward. In car_models.h order.")
	hdr.append("// (Only the tail lamps: Yasin pointed at the stop lights. The head lamps stay where they were; their finds, in the")
	hdr.append("// report, are less sure: white texels are chrome and grilles too.)")
	hdr.append("#pragma once")
	hdr.append("namespace vl {")
	hdr.append("struct Lamps { float tail[3]; };")
	hdr.append("constexpr int N = %d;" % IDS.size())
	hdr.append("static const Lamps LAMPS[N] = {")
	for m in IDS.size():
		var r: Dictionary = out.get(IDS[m], {})
		var tl: Array = r.get("tail", [0.7, 0.6, -2.0]); var hd: Array = r.get("head", [0.6, 0.6, 2.0])
		hdr.append("\t{ { %.3ff, %.3ff, %.3ff } },   // %s%s" % [tl[0], tl[1], tl[2], IDS[m], " (not found by colour: its own rear face)" if r.has("tail_how") else ""])
	hdr.append("};")
	hdr.append("} // namespace vl")
	var hf := FileAccess.open("res://native/src/veh_lamps.h", FileAccess.WRITE)
	hf.store_string("\n".join(hdr) + "\n"); hf.close()
	var g := FileAccess.open("res://tools/city/traffic/car_lamps_report.txt", FileAccess.WRITE)
	g.store_string("\n".join(rep) + "\n"); g.close()
	for l in rep: print("LAMPS ", l)
	quit(0)
