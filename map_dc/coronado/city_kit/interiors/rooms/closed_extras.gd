extends RefCounted
## The closed shops' extras (29 Nov 2026, Yasin: "I want these cheap extras too when the time comes to roll out to the
## city"; "go for all other than the bake and build"). A shop that closes at the roll-out keeps its building, shopfront
## and sign; on each of its ground-floor windows this puts one quad with a fake room in depth (fake_rooms/fake_room.gdshader:
## the view ray traced into a photographed room, nothing behind the glass drawn), and some get a poster on the glass
## (FOR LEASE, FOR RENT, OPENING SOON - the room behind them empty) or SORRY WE'RE CLOSED on the door.
## The plan (which room, which sign): interiors/closed_extras.json (tools/city/rooms/closed_plan.py).
##   var x := ClosedExtras.dress(plan_entry, contract)   # -> Node3D in the building model's frame (front = +Z)
## The bake (later, not wired in yet) adds it under the building, as the hand-made rooms are.
## Cost: one quad per window (one material per set for the whole city, the window's own numbers as instance uniforms),
## one more per sign; drawn to 70 m.
const FAKE := "res://map_dc/coronado/city_kit/interiors/fake_rooms/"
const SIGNS := "res://map_dc/coronado/city_kit/interiors/fake_rooms/sign_"
const FACES := ["back", "left", "right", "floor", "ceil"]
const NEAR := 70.0
const WIN := ["O_storefront", "O_apt_slider", "O_win_", "O_civic_win"]      # (what counts as a shop window: storefronts, sliders, windows)
static var _mats := {}
static var _plates := {}

static func material(set_name: String) -> ShaderMaterial:
	if _mats.has(set_name): return _mats[set_name]
	var m := ShaderMaterial.new(); m.shader = load(FAKE + "fake_room.gdshader")
	for f: String in FACES: m.set_shader_parameter("tex_" + f, load(FAKE + "%s_%s.jpg" % [set_name, f]))
	if set_name == "empty": m.set_shader_parameter("lit", 0.85)
	_mats[set_name] = m
	return m

static func _plate_mat(png: String) -> StandardMaterial3D:
	if _plates.has(png): return _plates[png]
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = load(SIGNS + png); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold = 0.5
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_plates[png] = m
	return m

## the facade's outward normal and the point on it (model frame) for an opening's along / height / plane
static func _frame(fac: String, along: float, y: float, plane: float) -> Array:
	match fac:
		"front": return [Vector3(along, y, plane), Basis()]
		"back": return [Vector3(-along, y, plane), Basis(Vector3.UP, PI)]
		"right": return [Vector3(plane, y, -along), Basis(Vector3.UP, PI * 0.5)]
		_: return [Vector3(plane, y, along), Basis(Vector3.UP, -PI * 0.5)]

static func _quad(name: String, w: float, h: float, at: Vector3, b: Basis, mat: Material) -> MeshInstance3D:
	var q := QuadMesh.new(); q.size = Vector2(w, h)
	var mi := MeshInstance3D.new(); mi.name = name; mi.mesh = q; mi.material_override = mat
	mi.transform = Transform3D(b, at)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = NEAR
	return mi

## the shop's windows: ground floor, on the entrance's facade, inside the shop's bay (a row's other shops are not its own)
static func windows(e: Dictionary, c: Dictionary) -> Array:
	var out := []
	var bay: Array = e.get("bay", [-1e9, 1e9]) if e.get("bay") != null else [-1e9, 1e9]
	for o: Dictionary in c.openings:
		if int(o.floor) != 0 or String(o.facade) != "front": continue
		var reg := String(o.region); var ok := false
		for k: String in WIN: if reg.begins_with(k): ok = true
		if not ok: continue
		var s0 := float(o.along) - float(o.w) * 0.5; var s1 := float(o.along) + float(o.w) * 0.5
		if s0 < float(bay[0]) - 0.15 or s1 > float(bay[1]) + 0.15: continue
		# (a bay the whole length of a long building - a motel's ground floor: the shop is the part by its door)
		if float(bay[1]) - float(bay[0]) > 16.0 and e.get("door_along") != null and absf(float(o.along) - float(e.door_along)) > 7.0: continue
		var y0 := float(o.y0); var y1 := float(o.y1)
		if reg == "O_storefront": y0 += 0.55; y1 -= 0.25      # (the glass over the tiled bulkhead, under the head: room_lib)
		else: s0 += 0.06; s1 -= 0.06; y0 += 0.06; y1 -= 0.06    # (inside the painted frame)
		out.append({"along": (s0 + s1) * 0.5, "w": s1 - s0, "y0": y0, "y1": y1, "plane": float(o.plane), "facade": "front"})
	return out

static func dress(e: Dictionary, c: Dictionary) -> Node3D:
	var root := Node3D.new(); root.name = "ClosedExtras"
	var set_name := String(e.get("set", "shop"))
	var mat := material(set_name)
	var fl := float((c.floors as Array)[0].y) if c.has("floors") and not (c.floors as Array).is_empty() else 0.0
	var wins := windows(e, c)
	var big := -1; var bw := 0.0
	for k in wins.size():
		var wd: Dictionary = wins[k]
		var w := float(wd.w); var h := float(wd.y1) - float(wd.y0); var my := (float(wd.y0) + float(wd.y1)) * 0.5
		var fr: Array = _frame("front", float(wd.along), my, float(wd.plane) + 0.012)
		var q := _quad("fake_%d" % k, w, h, fr[0], fr[1], mat)
		var rw := maxf(6.0, w + 1.0)
		q.set_instance_shader_parameter("floor_y", fl - my)
		q.set_instance_shader_parameter("room_w", rw)
		q.set_instance_shader_parameter("shift_x", float(e.get("shift", 0.0)) * (rw - w) + float(wd.along) * 0.35)
		q.set_instance_shader_parameter("dim", float(e.get("dim", 1.0)) * (0.6 if String(e.get("sign", "")) == "closed" else 1.0))
		root.add_child(q)
		if w > bw: bw = w; big = k
	# ---- the sign: a poster on the biggest window's glass, low on its left side (taped from inside), or the door sign
	var sign := String(e.get("sign", ""))
	if sign in ["for_lease", "for_rent", "opening_soon"] and big >= 0:
		var wd: Dictionary = wins[big]
		var img_wh := Vector2(700, 500) if sign == "for_rent" else Vector2(600, 800)
		var ph := minf(0.9, (float(wd.y1) - float(wd.y0)) * 0.8); var pw := ph * img_wh.x / img_wh.y
		if pw > float(wd.w) * 0.8: pw = float(wd.w) * 0.8; ph = pw * img_wh.y / img_wh.x
		var px := float(wd.along) - float(wd.w) * 0.5 + pw * 0.5 + minf(0.15, (float(wd.w) - pw) * 0.5)
		var py := float(wd.y0) + ph * 0.5 + minf(0.2, (float(wd.y1) - float(wd.y0) - ph) * 0.5)
		var fr: Array = _frame("front", px, py, float(wd.plane) + 0.02)
		root.add_child(_quad("poster", pw, ph, fr[0], fr[1], _plate_mat(sign + ".png")))
	elif sign == "closed":
		for o: Dictionary in c.openings:
			if int(o.floor) != 0 or String(o.facade) != "front" or not String(o.region).ends_with("door"): continue
			if e.get("door_along") != null and absf(float(o.along) - float(e.door_along)) > 0.3: continue
			var fr: Array = _frame("front", float(o.along), float(o.y0) + 1.55, float(o.plane) + 0.03)
			root.add_child(_quad("closed_sign", 0.5, 0.3, fr[0], fr[1], _plate_mat("closed.png")))
			break
	return root
