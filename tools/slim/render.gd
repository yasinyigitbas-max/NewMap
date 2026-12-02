extends SceneTree
## Slim pilot pictures: xvfb-run godot --path . --rendering-method mobile --resolution 960x720 -s res://tools/slim/render.gd -- <dir>
## <dir> holds slim.py's meshes (<asset>_<k>.bin/.json) and textures.py's maps (<asset>_<k>_<role>.png). Renders every
## asset at full, half and quarter from two views (whole; close), in the phone renderer, as <dir>/shot_<asset>_<k>_<view>.png.
## Full: the maps as the game has them (colour, normal, ORM). Half and quarter: no ORM (kit: roughness from the colour's
## alpha, no metallic; the car: the shader's use_orm = false).

const ASSETS := ["shelter", "house", "tower", "car"]
const STEPS := ["full", "half", "quarter", "style"]
var dir := ""
var jobs: Array = []
var cam: Camera3D
var holder: Node3D
var frame := 0
var sun: DirectionalLight3D
var env: WorldEnvironment
var cur := -1

func _initialize() -> void:
	dir = OS.get_cmdline_user_args()[0]
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 35, 0); sun.shadow_enabled = true; sun.light_energy = 1.1; root.add_child(sun)
	env = WorldEnvironment.new(); env.environment = Environment.new()
	var sky := Sky.new(); sky.sky_material = ProceduralSkyMaterial.new()
	env.environment.background_mode = Environment.BG_SKY; env.environment.sky = sky
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.environment.ambient_light_energy = 0.8
	env.environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	root.add_child(env)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.42, 0.41, 0.39); fl.material_override = fm; root.add_child(fl)
	cam = Camera3D.new(); cam.fov = 40; cam.far = 1000; root.add_child(cam)
	for a in ASSETS:
		for k in STEPS:
			for v in ["whole", "close"]:
				jobs.append([a, k, v])

func _tex(path: String) -> ImageTexture:
	var im := Image.load_from_file(path)
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

func _mesh(prefix: String) -> ArrayMesh:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(prefix + ".json"))
	var nv := int(j["verts"]); var ni := int(j["indices"])
	var b := StreamPeerBuffer.new(); b.data_array = FileAccess.get_file_as_bytes(prefix + ".bin")
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var U2 := PackedVector2Array()
	var C := PackedColorArray(); var I := PackedInt32Array()
	P.resize(nv); N.resize(nv); U.resize(nv); U2.resize(nv); C.resize(nv); I.resize(ni)
	for i in nv:
		P[i] = Vector3(b.get_float(), b.get_float(), b.get_float())
		N[i] = Vector3(b.get_float(), b.get_float(), b.get_float())
		U[i] = Vector2(b.get_float(), b.get_float())
		U2[i] = Vector2(b.get_float(), b.get_float())
		if prefix.get_file().begins_with("car") and U2[i].x > 1.5: U2[i].x = 0.0   # (the one-piece car's wheel flag would paint them with vertex colour: white)
		C[i] = Color(b.get_float(), b.get_float(), b.get_float(), b.get_float())
	for i in ni: I[i] = b.get_32()
	var arr := []; arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = P; arr[Mesh.ARRAY_NORMAL] = N; arr[Mesh.ARRAY_TEX_UV] = U; arr[Mesh.ARRAY_TEX_UV2] = U2
	arr[Mesh.ARRAY_COLOR] = C; arr[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var st := SurfaceTool.new(); st.create_from(m, 0); st.generate_tangents()
	return st.commit()

func _material(a: String, k: String) -> Material:
	var t := dir + "/%s_%s_" % [a, k]
	if k == "style":
		# (the stylised test: the quarter's shape, one painted colour map, no normal map, no ORM; soft matte light)
		if a == "car":
			var mc := ShaderMaterial.new(); mc.shader = load("res://vehicles/car_paint.gdshader")
			mc.set_shader_parameter("map_mode", 1); mc.set_shader_parameter("use_maps", true); mc.set_shader_parameter("use_orm", false)
			mc.set_shader_parameter("paint", Color(0.62, 0.08, 0.06)); mc.set_shader_parameter("normal_strength", 0.0)
			mc.set_shader_parameter("albedo_map", _tex(t + "color.png"))
			mc.set_shader_parameter("env_pano", _tex(ProjectSettings.globalize_path("res://vehicles/tex/car_env.jpg")))
			return mc
		var st := StandardMaterial3D.new()
		st.albedo_texture = _tex(t + "color.png"); st.vertex_color_use_as_albedo = true
		st.roughness = 1.0; st.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; st.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
		return st
	if a == "car":
		var m := ShaderMaterial.new(); m.shader = load("res://vehicles/car_paint.gdshader")
		m.set_shader_parameter("map_mode", 1); m.set_shader_parameter("use_maps", true)
		m.set_shader_parameter("paint", Color(0.55, 0.06, 0.05))
		m.set_shader_parameter("albedo_map", _tex(t + "color.png")); m.set_shader_parameter("normal_map", _tex(t + "normal.png"))
		m.set_shader_parameter("env_pano", _tex(ProjectSettings.globalize_path("res://vehicles/tex/car_env.jpg")))
		if k == "full": m.set_shader_parameter("orm_map", _tex(t + "orm.png"))
		else: m.set_shader_parameter("use_orm", false)
		return m
	var s := StandardMaterial3D.new()
	var col := _tex(t + "color.png")
	s.albedo_texture = col; s.vertex_color_use_as_albedo = true
	if FileAccess.file_exists(t + "normal.png"):   # (a building's quarter, its mid tier, has none)
		s.normal_enabled = true; s.normal_texture = _tex(t + "normal.png")
	if k == "full":
		var orm := _tex(t + "orm.png")
		s.ao_enabled = true; s.ao_texture = orm; s.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		s.roughness = 1.0; s.roughness_texture = orm; s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		s.metallic = 1.0; s.metallic_texture = orm; s.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	else:
		s.roughness = 1.0; s.roughness_texture = col; s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_ALPHA
		s.metallic = 0.0
	return s

func _setup(job: Array) -> void:
	if holder: holder.queue_free()
	holder = Node3D.new(); root.add_child(holder)
	var style: bool = job[1] == "style"
	var e := env.environment
	e.adjustment_enabled = style; e.adjustment_saturation = 1.18; e.adjustment_contrast = 1.06; e.adjustment_brightness = 1.03
	sun.light_color = Color(1.0, 0.93, 0.82) if style else Color(1, 1, 1)
	e.ambient_light_energy = 1.05 if style else 0.8
	var mi := MeshInstance3D.new(); mi.mesh = _mesh(dir + "/%s_%s" % [job[0], "quarter" if style else job[1]])
	mi.material_override = _material(job[0], job[1]); holder.add_child(mi)
	# (every step of an asset is framed by its full mesh's box, so the three pictures line up)
	var ab: AABB = _mesh(dir + "/%s_full" % job[0]).get_aabb()
	var c := ab.get_center(); var r := ab.size.length() * 0.5
	var d := Vector3(0.62, 0.32, 1.0).normalized()
	if job[2] == "whole":
		cam.position = c + d * (r / sin(deg_to_rad(cam.fov * 0.5)) * 1.05)
		cam.look_at(c)
	else:
		var tgt := Vector3(c.x + ab.size.x * 0.12, ab.position.y + min(ab.size.y * 0.35, 3.0), ab.end.z)
		var dist: float = clamp(r * 0.55, 2.2, 9.0)
		cam.position = tgt + Vector3(0.35, 0.12, 1.0).normalized() * dist
		cam.look_at(tgt)

func _process(_d: float) -> bool:
	if cur < 0 or frame >= 4:
		if cur >= 0:
			var j: Array = jobs[cur]
			root.get_texture().get_image().save_png(dir + "/shot_%s_%s_%s.png" % j)
			print("SHOT ", j)
		cur += 1; frame = 0
		if cur >= jobs.size():
			quit(); return true
		_setup(jobs[cur])
	frame += 1
	return false
