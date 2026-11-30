extends SceneTree
## Piece n_un_core: THE UNIVERSITY READS AS ONE (30 Nov, package D of reports/PLAYTEST_R11.md; Yasin on build R11, shot 28:
## "this is supposed to be the university, but there is neither university nor anybody in it", and shots 26 / 27: "there
## are still humongous empty spaces with nothing in it"). Yasin, 30 Nov: "fix all of them" (his word for the pieces these
## problems need). Layout row (-600, 6.0, -600), yaw 0, like the four campus quarters: local x = u + 600, z = v + 600.
##
## WHAT WAS WRONG (looked at from above, OUT top view of 30 Nov, and from the quarters' own scripts):
##  - the campus is a 381 m square of lawn: both quads are 108-132 x 115 m of open grass with a building on one or two
##    sides only, so from the quads you see grass and, far away, a few low buildings;
##  - nothing anywhere says "university": no gate sign, no building name; the union and the dining commons are the kit's
##    rec-centre model whose board says RECREATION CENTER, the museum's says CROWNADO MUSEUM.
## WHAT THIS PIECE ADDS (an overlay like the life overlays and the tree layers: the four locked quarters are not rebuilt;
## the few quad props and trees standing where a new hall goes were taken out of them one by one with
## tools/city/pilot/remove_props.gd, each listed in reports/PLAYTEST_D.md):
##  1. FOUR ACADEMIC HALLS that close the two quads on their open south sides, backs to the east-west mall, fronts and
##     doors facing the quad, each with a walk from its door to the quad's cross path (every student comes from there):
##     the main quad (NE): SCIENCE HALL (the kit's university model) and ENGINEERING (school wing); the west quad (NW):
##     the LAW SCHOOL (university model) and the BUSINESS SCHOOL (school wing). Each on a level pad at the highest lawn
##     under it with a plinth face round it (none hangs over the lawn, none sinks).
##  2. SIGNS: a "CROWNADO UNIVERSITY" monument at each of the four gates where the malls meet the streets, facing the
##     street (the city's own names say Crownado: Crownado Police, Crownado City Hall); a name monument at the walk to
##     every campus building (what a visitor looks for); name boards over the painted RECREATION CENTER boards of the
##     union and the dining commons and over CROWNADO MUSEUM on the art museum.
##  3. Per new hall what its door needs: a bench each side of the walk facing the quad (students between classes), a bin
##     by the door against the wall, a bike rack along the front wall (they ride in from the dorms).
## Every item below is one line with its place and its reason. Nothing is chosen by a rule or a loop over places.
## Run (real renderer: MultiMesh data, the signs' text is drawn by the renderer), repo root:
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/pilot/pieces/n_un_core.gd
## Built once; a draft until Yasin has seen it. Never re-run after that.
const K := preload("res://tools/city/pilot/kit_lib.gd")
const NAME := "n_un_core"
const QUARTERS := ["n_un_ne", "n_un_nw", "n_un_se", "n_un_sw"]
const FONT := "res://ui/fonts/Overpass.ttf"

var gtris: Dictionary = {}       # 4 m bucket -> PackedVector3Array of ground triangles (piece-local)
var props := K.Props.new()
var g := K.Ground.new()
var pr: Node3D
var bl: Node3D
var blds: Array = []             # [x0, z0, x1, z1] outlines of every building (quarters' and ours)
var items: Array = []            # [Vector2, r, base] quarters' props and ours
var signs: Array = []            # [centre, yaw, w, h, text, style] plates to draw
var refused: Array = []
var why := {}
var qb := {}                     # the quarters' buildings: label -> [position, yaw] (piece-local)

func _init() -> void: _run.call_deferred()

# ------------------------------------------------------------------ the quarters' ground, buildings and props (read only)
func _read_quarters() -> void:
	for q: String in QUARTERS:
		var inst: Node3D = (load("res://map_dc/coronado/city_kit/pieces/%s.scn" % q) as PackedScene).instantiate()
		root.add_child(inst)
		for mi: Node in inst.find_children("ground", "MeshInstance3D", true, false):
			var f: PackedVector3Array = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).mesh.get_faces()
			for t in f.size() / 3:
				var a := f[t * 3]; var b := f[t * 3 + 1]; var c := f[t * 3 + 2]
				var n := (b - a).cross(c - a)
				if absf(n.normalized().y) < 0.5: continue
				var lo := Vector2i(floori(minf(a.x, minf(b.x, c.x)) / 4.0), floori(minf(a.z, minf(b.z, c.z)) / 4.0))
				var hi := Vector2i(floori(maxf(a.x, maxf(b.x, c.x)) / 4.0), floori(maxf(a.z, maxf(b.z, c.z)) / 4.0))
				for i in range(lo.x, hi.x + 1):
					for j in range(lo.y, hi.y + 1):
						var k := Vector2i(i, j)
						var arr: PackedVector3Array = gtris.get(k, PackedVector3Array())      # (a packed array in a Dictionary is a copy: store it back)
						arr.append(a); arr.append(b); arr.append(c); gtris[k] = arr
		for n2: Node in inst.find_children("*", "Node3D", true, false):
			if n2.has_meta(&"kit"):
				qb[String(n2.name)] = [(n2 as Node3D).global_position, (n2 as Node3D).global_rotation_degrees.y, String(n2.get_meta(&"kit"))]
				var bb := AABB(); var first := true
				for m: Node in n2.find_children("*", "MeshInstance3D", true, false):
					var w := (m as MeshInstance3D).global_transform * (m as MeshInstance3D).get_aabb()
					bb = w if first else bb.merge(w); first = false
				if not first: blds.append([bb.position.x, bb.position.z, bb.end.x, bb.end.z])
		for n3: Node in inst.find_children("*", "MultiMeshInstance3D", true, false):
			var mmi := n3 as MultiMeshInstance3D
			if not String(mmi.name).ends_with("_near") or mmi.multimesh == null: continue
			var base := String(mmi.name).trim_suffix("_near")
			for cnd: String in ["_worn", "_normal", "_clean", "_dirty", "_rusty", "_iron", "_glass", "_net"]: base = base.trim_suffix(cnd)
			for i in mmi.multimesh.instance_count:
				var o := mmi.global_transform * mmi.multimesh.get_instance_transform(i).origin
				items.append([Vector2(o.x, o.z), _radius(base), base])
		root.remove_child(inst); inst.free()
	print("%s ground buckets %d, buildings %d, items %d; gy samples %s" % [NAME, gtris.size(), blds.size(), items.size(), str([gy(34.0, -24.0), gy(34.3, -24.7), gy(60.0, -100.0), gy(100.0, -160.0), gy(-90.0, -60.0), gy(150, 150)])])
	# the campus trees (their trunks)
	var t: Node3D = (load("res://map_dc/coronado/city_kit/pieces/t_un_campus.scn") as PackedScene).instantiate()
	root.add_child(t)
	for n4: Node in t.find_children("*", "MultiMeshInstance3D", true, false):
		var mm2 := n4 as MultiMeshInstance3D
		if not String(mm2.name).ends_with("_near") or mm2.multimesh == null: continue
		for i in mm2.multimesh.instance_count:
			var o2 := mm2.global_transform * mm2.multimesh.get_instance_transform(i).origin
			items.append([Vector2(o2.x, o2.z), 1.2, "tree"])
	root.remove_child(t); t.free()

## the quarters' ground height at (x, z) (the highest walking surface there)
func gy(x: float, z: float) -> float:
	var k := Vector2i(floori(x / 4.0), floori(z / 4.0))
	var best := NAN
	if not gtris.has(k): return 0.1
	var f: PackedVector3Array = gtris[k]
	for t in f.size() / 3:
		var a := f[t * 3]; var b := f[t * 3 + 1]; var c := f[t * 3 + 2]
		var den := (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
		if absf(den) < 1e-9: continue
		var l1 := ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / den
		var l2 := ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / den
		var l3 := 1.0 - l1 - l2
		if l1 < -1e-4 or l2 < -1e-4 or l3 < -1e-4: continue
		var y := l1 * a.y + l2 * b.y + l3 * c.y
		if is_nan(best) or y > best: best = y
	return 0.1 if is_nan(best) else best

static func _radius(base: String) -> float:
	if base.begins_with("tree_") or base.begins_with("palm_"): return 0.6
	var e := K.manifest(base)
	return clampf(Vector2(float(e.get("footprint_w", 0.6)), float(e.get("footprint_d", 0.6))).length() * 0.5, 0.15, 6.0)

# ------------------------------------------------------------------ placing (decides nothing: every call names its place)
func put(base: String, cond: String, x: float, z: float, yaw: float, reason: String) -> void:
	var q := Vector2(x, z)
	var r := _radius(base) * 0.8
	for b: Array in blds:
		if x > float(b[0]) - 0.05 and x < float(b[2]) + 0.05 and z > float(b[1]) - 0.05 and z < float(b[3]) + 0.05:
			refused.append("%s at (%.1f, %.1f): inside a building" % [base, x, z]); return
	for it: Array in items:
		if (it[0] as Vector2).distance_to(q) < r + float(it[1]):
			refused.append("%s at (%.1f, %.1f): on top of %s at %s" % [base, x, z, it[2], it[0]]); return
	props.add(base, cond, Vector3(x, gy(x, z), z), yaw)
	items.append([q, r, base])
	why[reason] = int(why.get(reason, 0)) + 1

## a building of the kit, its front's middle at (fx, fz), facing "n" / "s" / "e" / "w", on a level pad at the highest lawn
## under it, with a plinth face down to the lawn all round (so no edge hangs over the lawn)
func hall(folder: String, fx: float, fz: float, face: String, label: String, reason: String) -> Dictionary:
	var st := K.building_stats(folder)
	var bb: Array = st.near.bbox
	var yaw: float = {"s": 0.0, "n": 180.0, "e": 90.0, "w": -90.0}[face]
	var b := Basis(Vector3.UP, deg_to_rad(yaw))
	var c2 := Vector3(fx, 0, fz) - b * Vector3(0, 0, float(bb[1][2]))       # the front wall (bbox +z) on the front line
	var xs: Array[float] = []; var zs: Array[float] = []
	for lx: float in [float(bb[0][0]), float(bb[1][0])]:
		for lz: float in [float(bb[0][2]), float(bb[1][2])]:
			var p := c2 + b * Vector3(lx, 0, lz); xs.append(p.x); zs.append(p.z)
	var rect := [xs.min(), zs.min(), xs.max(), zs.max()]
	var top := -INF; var low := INF
	var x := float(rect[0]) - 0.6
	while x <= float(rect[2]) + 0.6:
		var z := float(rect[1]) - 0.6
		while z <= float(rect[3]) + 0.6:
			top = maxf(top, gy(x, z)); low = minf(low, gy(x, z)); z += 1.0
		x += 1.0
	var y := top + 0.02
	# props of the quarters inside the outline (must have been taken out before)
	for it: Array in items:
		var p2: Vector2 = it[0]
		if p2.x > float(rect[0]) - 0.3 and p2.x < float(rect[2]) + 0.3 and p2.y > float(rect[1]) - 0.3 and p2.y < float(rect[3]) + 0.3:
			refused.append("%s: %s at %s stands inside its outline" % [label, it[2], p2])
	var node := K.building(bl, folder, Vector3(c2.x, y, c2.z), yaw, label)
	# the pad: 0.6 m round the outline at the pad height, its edge face down to 0.25 m under the lawn
	var pr := [float(rect[0]) - 0.6, float(rect[1]) - 0.6, float(rect[2]) + 0.6, float(rect[3]) + 0.6]
	g.rect("concrete", pr[0], pr[1], pr[2], pr[3], func(_x: float, _z: float) -> float: return y, 4.0)
	var ring := PackedVector2Array([Vector2(pr[0], pr[1]), Vector2(pr[2], pr[1]), Vector2(pr[2], pr[3]), Vector2(pr[0], pr[3]), Vector2(pr[0], pr[1])])
	g.wall_line("concrete", ring, func(px: float, pz: float) -> float: return gy(px, pz) - 0.25, func(_x: float, _z: float) -> float: return y, -1.0)
	blds.append([pr[0], pr[1], pr[2], pr[3]])
	why[reason] = int(why.get(reason, 0)) + 1
	print("%s HALL %s %s front (%.1f, %.1f) pad y %.3f (lawn under it %.3f .. %.3f) outline %s" % [NAME, label, folder, fx, fz, y, low, top, str(rect)])
	return {"node": node, "rect": rect, "y": y, "b": b, "c": c2, "face": face}

## a walk of concrete 2.4 m wide, 2 cm over the lawn, from a to b along x or z (an axis-aligned strip)
func walk(x0: float, z0: float, x1: float, z1: float, reason: String) -> void:
	g.rect("concrete", minf(x0, x1), minf(z0, z1), maxf(x0, x1), maxf(z0, z1), func(px: float, pz: float) -> float: return gy(px, pz) + 0.02, 2.0)
	var ring := PackedVector2Array([Vector2(minf(x0, x1), minf(z0, z1)), Vector2(maxf(x0, x1), minf(z0, z1)), Vector2(maxf(x0, x1), maxf(z0, z1)), Vector2(minf(x0, x1), maxf(z0, z1)), Vector2(minf(x0, x1), minf(z0, z1))])
	g.wall_line("concrete", ring, func(px: float, pz: float) -> float: return gy(px, pz) - 0.05, func(px: float, pz: float) -> float: return gy(px, pz) + 0.02, -1.0)
	why[reason] = int(why.get(reason, 0)) + 1

## a sign: a low stucco monument (w x h x 0.4 m) on the lawn with a name plate on both faces; facing yaw (0 = its front
## looks toward +z); style "gate" (dark green, gold letters) or "name" (navy, white)
func monument(x: float, z: float, yaw: float, w: float, h: float, text: String, style: String, reason: String) -> void:
	var q := Vector2(x, z)
	for b: Array in blds:
		if x > float(b[0]) - 0.5 and x < float(b[2]) + 0.5 and z > float(b[1]) - 0.5 and z < float(b[3]) + 0.5:
			refused.append("sign %s at (%.1f, %.1f): inside a building" % [text, x, z]); return
	for it: Array in items:
		if (it[0] as Vector2).distance_to(q) < w * 0.5 + float(it[1]) + 0.3:
			refused.append("sign %s at (%.1f, %.1f): on top of %s at %s" % [text, x, z, it[2], it[0]]); return
	var y := INF
	var bs := Basis(Vector3.UP, deg_to_rad(yaw))
	for dx: float in [-w * 0.5, 0.0, w * 0.5]:
		for dz: float in [-0.2, 0.2]:
			var p := Vector3(x, 0, z) + bs * Vector3(dx, 0, dz); y = minf(y, gy(p.x, p.z))
	signs.append([Vector3(x, y - 0.15, z), yaw, w, h + 0.15, text, style])
	items.append([q, w * 0.5, "sign " + text])
	why[reason] = int(why.get(reason, 0)) + 1

## a name board 3 cm in front of a building's painted sign board (room_contracts.json "signs" entry), same size
func board(bnode_pos: Vector3, byaw: float, e: Dictionary, text: String, reason: String) -> void:
	var f := String(e.facade)
	var n := Vector3(0, 0, 1) if f == "front" else (Vector3(0, 0, -1) if f == "back" else (Vector3(1, 0, 0) if f == "right" else Vector3(-1, 0, 0)))
	var fr := f == "front" or f == "back"
	var pl := float(e.plane); var al := float(e.along)
	var c := Vector3(al if fr else pl, (float(e.y0) + float(e.y1)) * 0.5, pl if fr else al) + n * 0.03
	var b := Basis(Vector3.UP, deg_to_rad(byaw))
	signs.append([bnode_pos + b * c, byaw + rad_to_deg(atan2(n.x, n.z)), float(e.w) + 0.04, float(e.y1) - float(e.y0) + 0.04, text, "board"])
	why[reason] = int(why.get(reason, 0)) + 1

# ------------------------------------------------------------------ the signs' meshes (one mesh: stone + one text atlas)
func _build_signs() -> void:
	var styles := {"gate": [Color(0.08, 0.22, 0.16), Color(0.93, 0.82, 0.5)], "name": [Color(0.07, 0.12, 0.26), Color(0.96, 0.96, 0.92)], "board": [Color(0.07, 0.12, 0.26), Color(0.96, 0.96, 0.92)]}
	var vps: Array = []
	for s: Array in signs:
		var w := float(s[2]); var h := float(s[3]) if String(s[5]) == "board" else float(s[3]) * 0.62
		var cw := clampi(int(w * 110.0) / 4 * 4, 128, 512); var ch := maxi(32, int(float(cw) * h / w) / 4 * 4)
		var st: Array = styles[String(s[5])]
		var vp := SubViewport.new(); vp.size = Vector2i(cw, ch); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var pnl := Panel.new(); pnl.size = Vector2(cw, ch)
		var sb := StyleBoxFlat.new(); sb.bg_color = st[0]; sb.border_color = st[1]; sb.set_border_width_all(maxi(2, ch / 16))
		pnl.add_theme_stylebox_override("panel", sb); vp.add_child(pnl)
		var ff := FontFile.new(); ff.load_dynamic_font(ProjectSettings.globalize_path(FONT))
		var fv := FontVariation.new(); fv.base_font = ff; fv.variation_embolden = 0.6
		var lines := String(s[4]).split("\n")
		var fs := int(ch * (0.55 if lines.size() == 1 else 0.36))
		for ln: String in lines:
			while fs > 8 and ff.get_string_size(ln, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x * 1.08 > cw * 0.86: fs -= 1
		var lb := Label.new(); lb.text = String(s[4]); lb.size = Vector2(cw, ch)
		lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lb.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var ls := LabelSettings.new(); ls.font = fv; ls.font_size = fs; ls.font_color = st[1]; ls.line_spacing = -fs * 0.1
		lb.label_settings = ls; vp.add_child(lb)
		root.add_child(vp); vps.append(vp)
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw
	var imgs: Array = []
	for vp2: SubViewport in vps:
		var im := vp2.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); imgs.append(im); vp2.queue_free()
	var aw := 0; var ah := 0
	for im: Image in imgs: aw = maxi(aw, im.get_width()); ah += im.get_height()
	ah = (ah + 3) / 4 * 4
	var atlas := Image.create(aw, ah, false, Image.FORMAT_RGB8)
	var body := StaticBody3D.new(); body.name = "SignCol"
	var yy := 0
	for i in signs.size():
		var im: Image = imgs[i]
		atlas.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(0, yy)); yy += im.get_height()
	atlas.generate_mipmaps()
	# (an ImageTexture of the ETC2-compressed picture: a PortableCompressedTexture2D saved outside the editor keeps no
	# data, coronado-phone-runtime skill; the phone uses ETC2 as it is, a PC converts it on load)
	atlas.compress(Image.COMPRESS_ETC2, Image.COMPRESS_SOURCE_SRGB)
	var tex := ImageTexture.create_from_image(atlas)
	var tm := StandardMaterial3D.new(); tm.albedo_texture = tex; tm.roughness = 0.6
	tm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var stone := K.ground_mat("wall")
	# one node per sign (Godot measures a visibility range to the middle of a mesh's box: one mesh for the whole campus
	# hid every sign from more than 120 m from the campus's middle)
	yy = 0
	for i in signs.size():
		var s: Array = signs[i]; var im: Image = imgs[i]
		var u0 := 0.5 / aw; var u1 := (float(im.get_width()) - 0.5) / aw; var v0 := (yy + 0.5) / float(ah); var v1 := (yy + im.get_height() - 0.5) / float(ah)
		yy += im.get_height()
		var c: Vector3 = s[0]; var b := Basis(Vector3.UP, deg_to_rad(float(s[1])))
		var w := float(s[2]); var h := float(s[3])
		var tst := SurfaceTool.new(); tst.begin(Mesh.PRIMITIVE_TRIANGLES)
		var node := Node3D.new(); node.name = "sign_%d" % i; node.position = c; pr.add_child(node)
		if String(s[5]) == "board":      # one plate on the facade
			_plate(tst, Vector3.ZERO, b, w, h, 0.0, u0, u1, v0, v1)
		else:
			var sst := SurfaceTool.new(); sst.begin(Mesh.PRIMITIVE_TRIANGLES)
			# the stone: a box w x h x 0.4 standing on c, a cap 6 cm wider
			_box(sst, Vector3(0, h * 0.5, 0), b, Vector3(w * 0.5, h * 0.5, 0.2))
			_box(sst, Vector3(0, h + 0.04, 0), b, Vector3(w * 0.5 + 0.06, 0.04, 0.26))
			var ph := h * 0.62; var pc := Vector3(0, h * 0.55, 0)
			_plate(tst, pc + b * Vector3(0, 0, 0.205), b, w - 0.2, ph, 0.0, u0, u1, v0, v1)
			_plate(tst, pc - b * Vector3(0, 0, 0.205), b * Basis(Vector3.UP, PI), w - 0.2, ph, 0.0, u0, u1, v0, v1)
			var mi2 := MeshInstance3D.new(); mi2.name = "stone"; mi2.mesh = sst.commit(); mi2.material_override = stone
			mi2.visibility_range_end = 220.0; mi2.visibility_range_end_margin = 5.0; node.add_child(mi2)
			var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(w, h + 0.08, 0.4); cs.shape = bx
			cs.transform = Transform3D(b, c + Vector3(0, (h + 0.08) * 0.5, 0)); body.add_child(cs)
		var mi := MeshInstance3D.new(); mi.name = "plate"; mi.mesh = tst.commit(); mi.material_override = tm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 120.0; mi.visibility_range_end_margin = 5.0
		node.add_child(mi)
	if body.get_child_count() > 0: pr.add_child(body)

func _plate(st: SurfaceTool, c: Vector3, b: Basis, w: float, h: float, _d: float, u0: float, u1: float, v0: float, v1: float) -> void:
	var rt := b * Vector3(1, 0, 0); var up := Vector3.UP; var n := b * Vector3(0, 0, 1)
	var tl := c - rt * w * 0.5 + up * h * 0.5; var tr := c + rt * w * 0.5 + up * h * 0.5
	var br := c + rt * w * 0.5 - up * h * 0.5; var blp := c - rt * w * 0.5 - up * h * 0.5
	for p: Array in [[tl, Vector2(u0, v0)], [tr, Vector2(u1, v0)], [br, Vector2(u1, v1)], [tl, Vector2(u0, v0)], [br, Vector2(u1, v1)], [blp, Vector2(u0, v1)]]:
		st.set_normal(n); st.set_uv(p[1]); st.add_vertex(p[0])

func _box(st: SurfaceTool, c: Vector3, b: Basis, he: Vector3) -> void:
	for ax in 3:
		for sg: float in [-1.0, 1.0]:
			var n := Vector3.ZERO; n[ax] = sg
			var u := Vector3.ZERO; u[(ax + 1) % 3] = 1.0
			var v := n.cross(u)
			var fc := c + b * (n * he)
			var uu := b * (u * he[(ax + 1) % 3]); var vv := b * (v * absf(he[(ax + 2) % 3]))
			var p0 := fc - uu - vv; var p1 := fc + uu - vv; var p2 := fc + uu + vv; var p3 := fc - uu + vv
			var nn := b * n
			for p: Vector3 in [p0, p2, p1, p0, p3, p2]:
				st.set_uv(Vector2((p.x + p.z) * 0.5, p.y * 0.5)); st.set_normal(nn); st.add_vertex(p)

# ------------------------------------------------------------------ the piece
func _run() -> void:
	pr = Node3D.new(); pr.name = NAME
	bl = Node3D.new(); bl.name = "Buildings"; pr.add_child(bl)
	_read_quarters()
	# ================================================ 1. the four halls (fronts on the quads, backs to the east-west mall)
	# the main quad (NE quarter, lawn x 8..116, z -123..-8, the cross path at x 61..63 / z -66..-64)
	var sci := hall("public/pub_university", 34.5, -36.4, "n", "uni_science_hall", "main quad: SCIENCE HALL closes the quad's open south side, door on the quad")
	var eng := hall("civic/civ_school_wing", 89.5, -29.5, "n", "uni_engineering", "main quad: ENGINEERING beside it, door on the quad")
	# the west quad (NW quarter, lawn x -140..-8, z -123..-8, cross path x -63..-61 / z -66..-64)
	var law := hall("public/pub_university", -34.5, -36.4, "n", "uni_law_school", "west quad: the LAW SCHOOL on the quad's south side, door on the quad")
	var bus := hall("civic/civ_school_wing", -101.5, -29.5, "n", "uni_business", "west quad: the BUSINESS SCHOOL beside it, door on the quad")
	# walks from each door north to the quad's east-west path (z -64): where every student comes from
	walk(33.3, -63.9, 35.7, -36.4 - 0.6, "main quad: the walk from the cross path to Science Hall's door")
	walk(88.3, -63.9, 90.7, -29.5 - 0.6, "main quad: the walk from the cross path to Engineering's door")
	walk(-35.7, -63.9, -33.3, -36.4 - 0.6, "west quad: the walk from the cross path to the Law School's door")
	walk(-102.7, -63.9, -100.3, -29.5 - 0.6, "west quad: the walk from the cross path to the Business School's door")
	# ================================================ 3. what each new door needs
	for h: Array in [[34.5, -36.4, "science"], [89.5, -29.5, "engineering"], [-34.5, -36.4, "law"], [-101.5, -29.5, "business"]]:
		var fx := float(h[0]); var fz := float(h[1])
		put("prop_park_bench", "worn", fx - 3.4, fz - 8.0, 180.0, "%s: a bench beside the walk facing the quad (between classes)" % h[2])
		put("prop_park_bench", "worn", fx + 3.4, fz - 8.0, 180.0, "%s: a bench beside the walk facing the quad (between classes)" % h[2])
		put("prop_trash_receptacle", "worn", fx + 3.0, fz - 1.4, 0.0, "%s: a bin by the door, against the wall" % h[2])
		put("prop_bike_rack", "worn", fx - 7.5, fz - 1.6, 0.0, "%s: bikes along the front wall (students ride in from the dorms)" % h[2])
	# ================================================ 2. signs
	# the gates: CROWNADO UNIVERSITY where each mall meets its street, facing the street
	monument(-10.5, -185.0, 180.0, 4.2, 1.3, "CROWNADO\nUNIVERSITY", "gate", "north gate (6th St): the campus's name where the students come in from the gritty edge")
	monument(186.0, 10.5, 90.0, 4.2, 1.3, "CROWNADO\nUNIVERSITY", "gate", "east gate (the stadium's street): the name for the game-day crowd")
	monument(-186.0, 10.5, -90.0, 4.2, 1.3, "CROWNADO\nUNIVERSITY", "gate", "west gate: the name for the visitors' lot side")
	monument(-10.5, 185.0, 0.0, 4.2, 1.3, "CROWNADO\nUNIVERSITY", "gate", "south gate: the name by the dorm stop")
	# a name at the walk to every building (a visitor looks for the building's name, not its shape)
	monument(84.0, -154.0, 180.0, 2.6, 1.0, "FOUNDERS HALL", "name", "Founders Hall: its name on the plaza in front of it (the bus station side)")
	monument(38.5, -60.0, 180.0, 2.4, 0.9, "SCIENCE HALL", "name", "Science Hall: its name where its walk leaves the quad path")
	monument(93.5, -60.0, 180.0, 2.4, 0.9, "ENGINEERING", "name", "Engineering: its name where its walk leaves the quad path")
	monument(-30.5, -60.0, 180.0, 2.4, 0.9, "LAW SCHOOL", "name", "Law School: its name where its walk leaves the quad path")
	monument(-97.0, -60.0, 180.0, 2.6, 0.9, "BUSINESS SCHOOL", "name", "Business School: its name where its walk leaves the quad path")
	monument(18.0, -120.5, 0.0, 2.6, 0.9, "LECTURE HALLS", "name", "the lecture wing: its name on the quad by its door")
	monument(114.0, -55.0, -90.0, 2.8, 0.9, "UNIVERSITY LIBRARY", "name", "the library: its name on the quad lawn before its walk, facing the quad")
	monument(143.0, -12.5, 0.0, 2.6, 0.9, "LIFE SCIENCES", "name", "the science wing: its name at the end of its walk, by the library forecourt and the east mall")
	monument(-78.0, -120.5, 0.0, 2.6, 0.9, "HUMANITIES", "name", "the humanities wing: its name on the quad by its door")
	monument(-149.5, -9.5, 0.0, 2.6, 0.9, "SCHOOL OF ARTS", "name", "the arts wing: its name where its walk meets the west mall")
	monument(-45.0, -176.5, 180.0, 2.6, 0.9, "STUDENT UNION", "name", "the union: its name on its plaza at the north gate")
	monument(-175.0, -178.0, 180.0, 3.0, 0.9, "UNIVERSITY\nART MUSEUM", "name", "the art museum: its name on its forecourt (public, visitors look for it)")
	monument(-110.5, -176.5, 180.0, 2.8, 0.9, "UNIVERSITY CHAPEL", "name", "the chapel: its name on its walk along the drive")
	monument(116.0, 10.0, 180.0, 2.6, 0.9, "KINESIOLOGY", "name", "the kinesiology wing: its name at its walk")
	monument(-68.0, 10.0, 180.0, 2.8, 0.9, "DINING COMMONS", "name", "the dining commons: its name beside its terrace by the mall")
	# boards over the painted names that say the wrong thing on campus (the kit models are shared with the city)
	var cons := {}
	for cf: String in ["room_contracts.json", "room_contracts_un.json"]:
		cons.merge((JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/interiors/" + cf)) as Dictionary).models, false)
	for bb2: Array in [["uni_union", "RECREATION CENTER", "STUDENT UNION"], ["uni_dining", "RECREATION CENTER", "DINING COMMONS"], ["uni_museum", "CROWNADO MUSEUM", "UNIVERSITY ART MUSEUM"]]:
		if not qb.has(bb2[0]): refused.append("board: no building " + String(bb2[0])); continue
		var rec: Array = qb[bb2[0]]
		for e: Dictionary in (cons.get(String(rec[2]), {}) as Dictionary).get("signs", []):
			if String(e.get("text", "")) == String(bb2[1]): board(rec[0], float(rec[1]), e, String(bb2[2]), "%s: a board over the painted %s, so it says what it is on campus" % [bb2[0], bb2[1]])
	print("%s WHY %s" % [NAME, why])
	for s in refused: print("%s REFUSED %s" % [NAME, s])
	await _build_signs()
	var mi := MeshInstance3D.new(); mi.name = "ground"; mi.mesh = g.build()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pr.add_child(mi)
	var body := StaticBody3D.new(); body.name = "ground_col"
	var cs := CollisionShape3D.new(); cs.shape = mi.mesh.create_trimesh_shape(); body.add_child(cs); pr.add_child(body)
	props.build(pr, K)
	print("%s: ground tris %d, props %d, buildings %d, signs %d" % [NAME, g.tri_count(), props.count(), bl.get_child_count(), signs.size()])
	if OS.get_environment("CORE_DRY") == "1": print("%s DRY: not saved" % NAME); quit(); return
	K.save_piece(pr, NAME)
	quit()
