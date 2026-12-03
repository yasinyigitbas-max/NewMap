extends SceneTree
## assetgen pictures, in the phone renderer:
## xvfb-run godot --path . --rendering-method mobile --resolution 960x720 -s res://tools/assetgen/ag_render.gd -- <out_dir> <tag>=<glb> ...
## Loads each glb at run time with its own material (the kit atlas, vertex colours x AO), as the game's import would, and
## shoots it from the front three-quarter, the back three-quarter and close at the entrance: <out_dir>/<tag>_<view>.png.
## Every model is framed by its own box. With "night" as the first tag: a fourth view, "night" (the sun down, the sky
## dark, the quarter material's night_glow on; the sign page glows in its own colours: glow_tint white).

var out := ""
var jobs: Array = []
var cam: Camera3D
var holder: Node3D
var frame := -1
var cur := -1
var frame_box: AABB
var VIEWS := ["front", "back", "close"]
var sun: DirectionalLight3D
var envr: Environment

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[0]
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 32, 0); sun.shadow_enabled = true; sun.light_energy = 1.15; root.add_child(sun)
	var env := WorldEnvironment.new(); env.environment = Environment.new()
	var sky := Sky.new(); sky.sky_material = ProceduralSkyMaterial.new()
	env.environment.background_mode = Environment.BG_SKY; env.environment.sky = sky
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.environment.ambient_light_energy = 0.8
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	root.add_child(env); envr = env.environment
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.36, 0.42, 0.27); fl.material_override = fm; root.add_child(fl)
	cam = Camera3D.new(); cam.fov = 38; cam.far = 1000; root.add_child(cam)
	var first := 1
	if args.size() > 1 and args[1] == "night": VIEWS.append("night"); first = 2
	elif args.size() > 1 and args[1] == "car": VIEWS = ["front", "back", "side", "steer", "night"]; first = 2   # (a car: its side square on; the front wheels steered)
	for i in range(first, args.size()):
		var kv: PackedStringArray = args[i].split("=", true, 1)
		for v in VIEWS: jobs.append([kv[0], kv[1], v])

var mats := {}

func _tex(path: String) -> ImageTexture:
	var im := Image.load_from_file(ProjectSettings.globalize_path(path)); im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

func _kit_material(atlas: String) -> StandardMaterial3D:
	# (today's near material: the atlas colour x vertex colour (tint x AO), normal, ORM)
	if mats.has(atlas): return mats[atlas]
	var mat := StandardMaterial3D.new(); mats[atlas] = mat
	var t := "res://assets/coronado_kit/textures/" + atlas + "_"
	mat.albedo_texture = _tex(t + "color.png"); mat.vertex_color_use_as_albedo = true
	mat.normal_enabled = true; mat.normal_texture = _tex(t + "normal.png")
	var orm := _tex(t + "orm.png")
	mat.ao_enabled = true; mat.ao_texture = orm; mat.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	mat.roughness = 1.0; mat.roughness_texture = orm; mat.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	mat.metallic = 1.0; mat.metallic_texture = orm; mat.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	return mat

func _load(path: String) -> Node3D:
	# (the glb's geometry; its images are not read - the kit material is set on it instead)
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	st.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
	var bytes := FileAccess.get_file_as_bytes(path)
	var b := bytes.slice(0)
	var jl := b.decode_u32(12); var js := b.slice(20, 20 + jl).get_string_from_utf8()
	var j: Dictionary = JSON.parse_string(js)
	var mname: String = j["materials"][0].get("name", "") if j.has("materials") else ""
	var img0: String = str(j["images"][0].get("uri", "")) if j.has("images") else ""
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
	if img0.contains("cars_q"): mat_ = _car_material(mname, path)
	elif mname.ends_with("_q"): mat_ = _q_material(mname)
	else: mat_ = _kit_material("city" if img0.get_file().begins_with("city") else "bld")
	for c in sc.find_children("*", "MeshInstance3D", true, false):
		(c as MeshInstance3D).material_override = mat_
	return sc

var qmats := {}
func _q_material(mname: String) -> ShaderMaterial:
	# (assetgen's models: kit_q.gdshader on the quarter texture set named by the glb's material: bld_q or city_q)
	if qmats.has(mname): return qmats[mname]
	var m := ShaderMaterial.new(); m.shader = load("res://tools/assetgen/kit_q.gdshader")
	var t := "res://assets/coronado_kit/textures_q/" + mname + "_"
	m.set_shader_parameter("color_map", _tex(t + "color.png")); m.set_shader_parameter("normal_map", _tex(t + "normal.png"))
	m.set_shader_parameter("emissive_map", _tex(t + "emissive.png"))
	if mname == "sign_q": m.set_shader_parameter("glow_tint", Color(1, 1, 1))
	qmats[mname] = m
	return m

func _car_material(mname: String, glb: String) -> ShaderMaterial:
	# (assetgen's cars: car_q.gdshader on the car's own page; the hubs from its report, for the wheels' spin)
	if qmats.has(glb): return qmats[glb]
	var m := ShaderMaterial.new(); m.shader = load("res://tools/assetgen/car_q.gdshader")
	var t := "res://assets/cars_q/" + mname + "_"
	m.set_shader_parameter("color_map", _tex(t + "color.png")); m.set_shader_parameter("normal_map", _tex(t + "normal.png"))
	m.set_shader_parameter("emissive_map", _tex(t + "emissive.png"))
	var rep = JSON.parse_string(FileAccess.get_file_as_string(glb.get_base_dir() + "/report.json"))
	if rep and rep.has("hubs"):
		for k in rep["hubs"]: var h: Array = rep["hubs"][k]; m.set_shader_parameter("hub" + k, Vector3(h[0], h[1], h[2]))
	qmats[glb] = m
	return m

func _box(n: Node) -> AABB:
	var b := AABB(); var first := true
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D; var bb: AABB = mi.global_transform * mi.get_aabb()
		if first: b = bb; first = false
		else: b = b.merge(bb)
	return b

func _setup(job: Array) -> void:
	if holder: holder.queue_free()
	holder = Node3D.new(); root.add_child(holder)
	holder.add_child(_load(job[1]))
	frame_box = _box(holder)
	var ab := frame_box
	var c := ab.get_center(); var r := ab.size.length() * 0.5
	var night: bool = job[2] == "night"
	sun.light_energy = 0.06 if night else 1.15
	envr.ambient_light_energy = 0.08 if night else 0.8
	envr.background_energy_multiplier = 0.05 if night else 1.0
	for k in qmats:
		var qm := qmats[k] as ShaderMaterial
		qm.set_shader_parameter("night_glow", 2.5 if night else 0.0)
		if qm.shader.resource_path.ends_with("car_q.gdshader"):
			qm.set_shader_parameter("night_glow", 1.5 if night else 0.0)
			qm.set_shader_parameter("steer", 0.45 if job[2] == "steer" else 0.0); qm.set_shader_parameter("wheel_spin", 0.7 if job[2] == "steer" else 0.0)
	match job[2]:
		"front", "night":
			cam.position = c + Vector3(0.55, 0.3, 1.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 1.0); cam.look_at(c)
		"back":
			cam.position = c + Vector3(-0.6, 0.32, -1.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 1.0); cam.look_at(c)
		"side":
			cam.position = c + Vector3(1.0, 0.12, 0.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 0.82); cam.look_at(c)
		"steer":
			cam.position = c + Vector3(0.9, 0.5, 1.0).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * 0.85); cam.look_at(c)
		"close":
			# (the entrance: the glTF frame's +z is the house's front)
			var tgt := Vector3(c.x + ab.size.x * 0.1, 1.9, ab.end.z - 0.8)
			cam.position = tgt + Vector3(0.45, 0.05, 1.0).normalized() * 6.5; cam.look_at(tgt)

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
