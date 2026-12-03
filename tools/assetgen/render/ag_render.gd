extends SceneTree
## assetgen pictures, in the phone renderer, from the tool's own tiny project (no game project needed):
##   godot --path tools/assetgen/render --rendering-method mobile --resolution 1200x540 -s res://ag_render.gd -- <out_dir> [views=a,b,..] [signs=<sign layout json>] <tag>=<glb> ...
## (Linux with no screen: put xvfb-run in front. Windows: as it is.)
## Loads each glb at run time and gives it the material its own json names:
##   a new-kit model (material name nk_*): kit_one.gdshader, ONE colour read, on the image the glb points at;
##   an old quarter model (material *_q): kit_q.gdshader, three reads, on its colour / normal / emissive images;
##   anything else: the present kit's near material (assets/coronado_kit/textures).
## Views (views=, default front,back,close):
##   front, back, close   the old three: framed by the model's own box
##   street               from across a 14 m street at eye height (1.6 m), 60 degrees upright: what the player sees
##   quarter              three-quarter view from the pavement across the street
##   night                the street view at night: the windows' and signs' glow (the alpha of the colour sheet)
##   open                 near the first door that opens, its leaf swung open
##   marks                the street view with the model's marks drawn as dots (see README: the marks)
## signs=<layout json>: sign boards from the sign sheet are hung on the model's sign places FOR THE PICTURE ONLY (the
## tool never places anything on the map).

var out := ""
var jobs: Array = []
var cam: Camera3D
var holder: Node3D
var sun: DirectionalLight3D
var env: Environment
var frame := -1
var cur := -1
var frame_box: AABB
var views := ["front", "back", "close"]
var here := ""       # tools/assetgen/
var repo := ""       # the repository
var sign_layout := {}
var sign_dir := ""
const MARK_COLOURS := {"door": Color(1, 0.15, 0.1), "sign": Color(1, 0.85, 0.1), "lamp": Color(1, 1, 1), "people": Color(0.2, 0.9, 0.3), "edge": Color(0.2, 0.6, 1)}

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[0]
	here = ProjectSettings.globalize_path("res://").path_join("..").simplify_path() + "/"
	repo = here.path_join("../..").simplify_path() + "/"
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 32, 0); sun.shadow_enabled = true; sun.light_energy = 1.15; root.add_child(sun)
	var we := WorldEnvironment.new(); env = Environment.new(); we.environment = env
	var sky := Sky.new(); sky.sky_material = ProceduralSkyMaterial.new()
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.66, 0.72, 0.84); env.ambient_light_energy = 0.8   # (a fixed colour: the sky's own light lags some frames behind a day / night switch)
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	root.add_child(we)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.36, 0.42, 0.27); fl.material_override = fm; fl.name = "ground"; root.add_child(fl)
	cam = Camera3D.new(); cam.fov = 38; cam.far = 1000; root.add_child(cam)
	var tags: Array = []
	for i in range(1, args.size()):
		var kv: PackedStringArray = args[i].split("=", true, 1)
		if kv[0] == "views": views = Array(kv[1].split(","))
		elif kv[0] == "signs":
			sign_layout = JSON.parse_string(FileAccess.get_file_as_string(kv[1])); sign_dir = kv[1].get_base_dir()
		else: tags.append(kv)
	for kv in tags:
		for v in views: jobs.append([kv[0], kv[1], v])
	if views.has("street") or views.has("night") or views.has("nightq") or views.has("quarter") or views.has("marks"):   # (a street to stand in: grey paving)
		fm.albedo_color = Color(0.33, 0.33, 0.34)

var texs := {}
func _tex(path: String) -> ImageTexture:
	if texs.has(path): return texs[path]
	var im := Image.load_from_file(path); im.generate_mipmaps()
	texs[path] = ImageTexture.create_from_image(im)
	return texs[path]

func _shader(file: String) -> Shader:
	var sh := Shader.new(); sh.code = FileAccess.get_file_as_string(here + file); return sh

var mats := {}
func _kit_material(atlas: String) -> StandardMaterial3D:
	# (today's near material: the atlas colour x vertex colour (tint x AO), normal, ORM)
	if mats.has(atlas): return mats[atlas]
	var mat := StandardMaterial3D.new(); mats[atlas] = mat
	var t := repo + "assets/coronado_kit/textures/" + atlas + "_"
	mat.albedo_texture = _tex(t + "color.png"); mat.vertex_color_use_as_albedo = true
	mat.normal_enabled = true; mat.normal_texture = _tex(t + "normal.png")
	var orm := _tex(t + "orm.png")
	mat.ao_enabled = true; mat.ao_texture = orm; mat.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	mat.roughness = 1.0; mat.roughness_texture = orm; mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	mat.metallic = 1.0; mat.metallic_texture = orm; mat.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	return mat

func _q_material(color_png: String) -> ShaderMaterial:
	# (assetgen's old models: kit_q.gdshader, three reads, on the quarter set the glb points at)
	if mats.has(color_png): return mats[color_png]
	var m := ShaderMaterial.new(); m.shader = _shader("kit_q.gdshader")
	var t := color_png.trim_suffix("color.png")
	m.set_shader_parameter("color_map", _tex(color_png)); m.set_shader_parameter("normal_map", _tex(t + "normal.png"))
	m.set_shader_parameter("emissive_map", _tex(t + "emissive.png"))
	mats[color_png] = m
	return m

func _one_material(color_png: String, glow_from_colour: float, wrap := false) -> ShaderMaterial:
	# (the new kit: kit_one.gdshader, ONE colour read; alpha = the night light)
	var key := color_png + ("#wrap" if wrap else "")
	if mats.has(key): return mats[key]
	var m := ShaderMaterial.new(); m.shader = _shader("kit_one_wrap.gdshader" if wrap else "kit_one.gdshader")
	m.set_shader_parameter("color_map", _tex(color_png)); m.set_shader_parameter("glow_from_colour", glow_from_colour)
	var lp := color_png.replace("_color.png", "_layout.json")   # (the rooms behind the windows: where their pictures lie on the sheet)
	if not wrap and FileAccess.file_exists(lp):
		var lj: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(lp))
		if lj.has("rooms"):
			var s: float = lj["size"][0]; var sy: float = lj["size"][1]; var rr: Dictionary = lj["rooms"]; m.set_shader_parameter("room_far", rr["far"])
			for pair in [["room", "upper"], ["shop", "shops"]]:
				var k: Dictionary = rr[pair[1]]; var nm: String = pair[0]
				m.set_shader_parameter(nm + "_grid", Vector4(k["origin"][0] / s, k["origin"][1] / sy, k["pitch"][0] / s, k["pitch"][1] / sy))
				m.set_shader_parameter(nm + "_tile", Vector2(k["tile"][0] / s, k["tile"][1] / sy)); m.set_shader_parameter(nm + "_cols", float(k["cols"]))
				m.set_shader_parameter(nm + "_m", Vector3(k["half_m"][0], k["half_m"][1], k["depth_m"]))
	mats[key] = m
	return m

func _load(path: String) -> Node3D:
	# (the glb's geometry and nodes; its images are not read by the importer - the material is made here)
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	st.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
	var b := FileAccess.get_file_as_bytes(path)
	var jl := b.decode_u32(12); var js := b.slice(20, 20 + jl).get_string_from_utf8()
	var j: Dictionary = JSON.parse_string(js)
	var mname: String = j["materials"][0].get("name", "") if j.has("materials") else ""
	var img0: String = str(j["images"][0].get("uri", "")) if j.has("images") else ""
	var img_abs := path.get_base_dir().path_join(img0).simplify_path()
	j.erase("images"); j.erase("textures"); j.erase("samplers")
	for m in j.get("materials", []):
		m.erase("pbrMetallicRoughness"); m.erase("normalTexture"); m.erase("occlusionTexture"); m.erase("emissiveTexture")
	var nj := JSON.stringify(j).to_utf8_buffer()
	while nj.size() % 4 != 0: nj.append(32)
	var rest := b.slice(20 + jl)
	var o := PackedByteArray(); o.resize(20)
	o.encode_u32(0, 0x46546C67); o.encode_u32(4, 2); o.encode_u32(8, 20 + nj.size() + rest.size()); o.encode_u32(12, nj.size()); o.encode_u32(16, 0x4E4F534A)
	o.append_array(nj); o.append_array(rest)
	var err := doc.append_from_buffer(o, "", st)
	if err != OK:
		push_error("cannot read " + path); return Node3D.new()
	var sc := doc.generate_scene(st)
	var mat_: Material
	if mname.begins_with("nk_"): mat_ = _one_material(img_abs, 0.0, mname.ends_with("_wrap"))
	elif mname.ends_with("_q"): mat_ = _q_material(img_abs)
	else: mat_ = _kit_material("city" if img0.get_file().begins_with("city") else "bld")
	for c in sc.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		if mi.name.begins_with("shadow") or mi.name.begins_with("col"): mi.visible = false   # (the shadow boxes and the collision are not drawn)
		else: mi.material_override = mat_
	sc.set_meta("marks", _marks_of(j))
	sc.set_meta("info", j["nodes"][0].get("extras", {}) if j.has("nodes") else {})
	return sc

func _marks_of(j: Dictionary) -> Array:
	var a: Array = []
	for n in j.get("nodes", []):
		if str(n.get("name", "")).begins_with("mark_") and n.has("extras"):
			var e: Dictionary = n["extras"].duplicate(); var t: Array = n.get("translation", [0, 0, 0])
			e["pos"] = Vector3(t[0], t[1], t[2]); a.append(e)
	return a

func _box(n: Node) -> AABB:
	var b := AABB(); var first := true
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		if not mi.visible: continue
		var bb: AABB = mi.global_transform * mi.get_aabb()
		if first: b = bb; first = false
		else: b = b.merge(bb)
	return b

func _v3(a) -> Vector3:
	return Vector3(a[0], a[1], a[2])

func _dot(p: Vector3, col: Color, r: float) -> void:
	var mi := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = r; sm.height = r * 2; sm.radial_segments = 12; sm.rings = 6; mi.mesh = sm
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = col; m.no_depth_test = true; m.render_priority = 5
	mi.material_override = m; mi.position = p; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; holder.add_child(mi)

func _line(a: Vector3, b: Vector3, col: Color) -> void:
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.05, 0.05, a.distance_to(b)); mi.mesh = bm
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = col; m.no_depth_test = true; m.render_priority = 4
	mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; holder.add_child(mi)
	mi.position = (a + b) * 0.5
	if a.distance_to(b) > 0.001: mi.look_at_from_position((a + b) * 0.5, b, Vector3.UP if absf((b - a).normalized().y) < 0.99 else Vector3.RIGHT)

func _draw_marks(marks: Array) -> void:
	for e in marks:
		var k := str(e.get("kind", "")); var col: Color = MARK_COLOURS.get(k, Color(1, 0, 1))
		if k == "edge": _line(e["pos"], _v3(e["to"]), col); _dot(e["pos"], col, 0.12); _dot(_v3(e["to"]), col, 0.12)
		else: _dot(e["pos"], col, 0.19 if k != "lamp" else 0.14)

func _hang_signs(marks: Array) -> void:
	# (for the picture only: a board from the sign sheet on each sign place whose text the sheet holds)
	if sign_layout.is_empty(): return
	var R: Dictionary = sign_layout["regions"]
	var mat := _one_material(sign_dir.path_join(str(sign_layout["image"])), 1.0)
	for e in marks:
		if str(e.get("kind", "")) != "sign": continue
		var key := str(e.get("sign", ""))
		if not R.has(key): continue
		var r: Dictionary = R[key]; var uv: Array = r["uv"]
		var n := _v3(e["normal"]); var rt := Vector3.UP.cross(n).normalized(); var w: float = e["w"]; var h: float = e["h"]
		var asp: float = float(r["w_m"]) / float(r["h_m"])   # (the board keeps its own shape inside the place)
		if w / h > asp: w = h * asp
		else: h = w / asp
		var c: Vector3 = e["pos"] + n * 0.02
		var scol := Color(0.34, 0.32, 0.31, 0.0) if bool(e.get("dead", false)) else Color(1, 1, 1, 1)   # (a burnt sign: sooted, no light)
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var P := [c - rt * w / 2 - Vector3.UP * h / 2, c + rt * w / 2 - Vector3.UP * h / 2, c + rt * w / 2 + Vector3.UP * h / 2, c - rt * w / 2 + Vector3.UP * h / 2]
		var U := [Vector2(uv[0], uv[3]), Vector2(uv[2], uv[3]), Vector2(uv[2], uv[1]), Vector2(uv[0], uv[1])]
		for i in [0, 2, 1, 0, 3, 2]:   # (Godot's front faces wind clockwise)
			st.set_normal(n); st.set_color(scol); st.set_uv(U[i]); st.add_vertex(P[i])
		if bool(e.get("two_sided", false)):   # (a hanging sign: the same board read from behind)
			var UB := [U[1], U[0], U[3], U[2]]
			for i in [0, 1, 2, 0, 2, 3]:
				st.set_normal(-n); st.set_color(scol); st.set_uv(UB[i]); st.add_vertex(P[i] - n * 0.04)
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mat; holder.add_child(mi)

func _neighbours(info: Dictionary) -> void:
	# (for the picture only: plain grey blocks where the model was made to touch its neighbours, as tall as the spec says)
	if not info.has("party"): return
	var w: float = info["w"]; var d: float = info["d"]; var p: Dictionary = info["party"]
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.52, 0.52, 0.53)
	for side in p.keys():
		var h: float = p[side]; var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); mi.mesh = bm; mi.material_override = gm; mi.name = "neighbour"
		match side:
			"left": bm.size = Vector3(12, h, d); mi.position = Vector3(-6.0, h / 2, -d / 2)
			"right": bm.size = Vector3(12, h, d); mi.position = Vector3(w + 6.0, h / 2, -d / 2)
			"back": bm.size = Vector3(w, h, 12); mi.position = Vector3(w / 2, h / 2, -d - 6.0)
		holder.add_child(mi)

func _set_night(on: bool) -> void:
	sun.light_energy = 0.03 if on else 1.15
	sun.light_color = Color(0.6, 0.7, 1.0) if on else Color(1, 1, 1)
	env.ambient_light_energy = 0.12 if on else 0.8
	env.background_energy_multiplier = 0.02 if on else 1.0
	for m in mats.values():
		if m is ShaderMaterial: m.set_shader_parameter("night_glow", 2.2 if on else 0.0); m.set_shader_parameter("night", 1.0 if on else 0.0)

func _setup(job: Array) -> void:
	if holder: holder.queue_free()
	holder = Node3D.new(); root.add_child(holder)
	var sc := _load(job[1]); holder.add_child(sc)
	var marks: Array = sc.get_meta("marks")
	frame_box = _box(holder)
	var ab := frame_box
	var c := ab.get_center(); var r := ab.size.length() * 0.5
	var v: String = job[2]
	_set_night(v in ["night", "nightq"])
	if v in ["street", "night", "nightq", "open", "marks", "quarter", "walk", "walk2"]: _hang_signs(marks); _neighbours(sc.get_meta("info"))
	if v in ["night", "nightq"]:   # (a lamp of the street at each lamp mark)
		for e in marks:
			if str(e.get("kind", "")) == "lamp" and not e.get("dead", false):   # (a burnt lamp is dead)
				var l := OmniLight3D.new(); l.position = e["pos"] + _v3(e.get("normal", [0, 0, 1])) * 0.3; l.omni_range = 7.0; l.light_energy = 1.6; l.light_color = Color(1.0, 0.78, 0.5); holder.add_child(l)
	cam.fov = 38
	match v:
		"front":
			cam.position = c + Vector3(0.55, 0.3, 1.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 1.0); cam.look_at(c)
		"back":
			cam.position = c + Vector3(-0.6, 0.32, -1.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 1.0); cam.look_at(c)
		"close":
			# (the entrance: the glTF frame's +z is the house's front)
			var tgt := Vector3(c.x + ab.size.x * 0.1, 1.9, ab.end.z - 0.8)
			cam.position = tgt + Vector3(0.45, 0.05, 1.0).normalized() * 6.5; cam.look_at(tgt)
		"street", "night", "marks":
			# (the far pavement of a 14 m street, eye height 1.6 m, the game's 60 degrees upright, looking a little up)
			cam.fov = 60
			cam.position = Vector3(c.x, 1.6, 14.0); cam.look_at(Vector3(c.x, 1.6 + 14.0 * tan(deg_to_rad(14.0)), 0.0))
			if v == "marks": _draw_marks(marks)
		"walk", "walk2":
			# (on the pavement, 2.6 m from the front, looking along it: the rooms behind the glass move between the two)
			cam.fov = 60
			var wi: Dictionary = sc.get_meta("info"); var w2: float = wi.get("w", ab.size.x); var sgn := 1.0 if v == "walk" else -1.0
			cam.position = Vector3(w2 * (0.5 - 0.38 * sgn), 1.6, 2.6); cam.look_at(Vector3(w2 * (0.5 + 0.12 * sgn), 2.3, 0.0))
		"quarter", "nightq":
			# (from the far pavement, off to one side; a corner is seen from beyond its corner)
			cam.fov = 60
			var info: Dictionary = sc.get_meta("info"); var ww: float = info.get("w", ab.size.x)
			if (info.get("street_sides", []) as Array).has("right"): cam.position = Vector3(ww + 11.0, 1.6, 12.0); cam.look_at(Vector3(ww - 2.0, 4.0, -2.0))
			else: cam.position = Vector3(ww + 4.0, 1.6, 13.0); cam.look_at(Vector3(ww * 0.45, 4.2, 0.0))
		"open":
			cam.fov = 60
			var dpos := Vector3(c.x, 0, 0); var found := false
			for e in marks:
				if str(e.get("kind", "")) == "door" and bool(e.get("opens", false)) and not found: dpos = e["pos"]; found = true
			for n in sc.find_children("door_*", "Node3D", true, false):
				(n as Node3D).rotate_y(deg_to_rad(100.0))   # (the leaf swings in about its hinge: the node's origin)
			cam.position = Vector3(dpos.x + 1.6, 1.6, dpos.z + 5.0); cam.look_at(Vector3(dpos.x, 1.5, dpos.z))

func _process(_d: float) -> bool:
	if cur < 0 or frame >= 5:
		if cur >= 0:
			var j: Array = jobs[cur]
			root.get_texture().get_image().save_png(out + "/%s_%s.png" % [j[0], j[2]])
			print("SHOT ", j[0], " ", j[2])
		cur += 1; frame = 0
		if cur >= jobs.size():
			quit(); return true
		_setup(jobs[cur])
	frame += 1
	return false
