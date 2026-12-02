## Old and new indoor props side by side, drawn as the rooms draw them: the kit's prop shader
## (map_dc/coronado/city_kit/shaders/prop_wear_fix.gdshader) at the rooms' wear 0.2 (room_lib PROP_WEAR), page I
## textures, an indoor light (a ceiling light and the room's fill), no shadows (the cloud renderer breaks them).
##   xvfb-run -a godot --path <project> --rendering-method mobile --rendering-driver vulkan --resolution 360x300 \
##     -s res://tools/story/preview/indoor_props_sheet.gd -- --out=<png> --props=a,b,c [--old_only | --new_only] [--views=35:18,210:22]
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const OLD := "res://assets/coronado_kit/props/indoor/"
const NEW := "res://assets/coronado_kit/props/indoor_v2/"
var S

func _initialize() -> void:
	_run.call_deferred()

static func find_glb(root: String, base: String) -> String:
	for d in DirAccess.get_directories_at(root):
		var f := root + d + "/prop_" + base + "_clean_near.glb"
		if FileAccess.file_exists(f):
			return f
	return ""

func room_mat(src: Material) -> Material:
	var b := src as BaseMaterial3D
	if b == null:
		return src
	var m := ShaderMaterial.new(); m.shader = load("res://map_dc/coronado/city_kit/shaders/prop_wear_fix.gdshader")
	m.set_shader_parameter(&"albedo_tex", b.albedo_texture)
	m.set_shader_parameter(&"normal_tex", b.normal_texture)
	m.set_shader_parameter(&"orm_tex", b.roughness_texture if b.roughness_texture else b.ao_texture)
	m.set_shader_parameter(&"grime_tex", load("res://assets/coronado_kit/atlases/props_grime.png"))
	m.set_shader_parameter(&"wear", 0.2)
	return m

func place(f: String, pos: Vector3) -> Array:
	var inst := (load(f) as PackedScene).instantiate() as Node3D
	S.root.add_child(inst); inst.position = pos
	var tris := 0
	var box := AABB(); var first := true
	for mi: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = room_mat(mi.mesh.surface_get_material(0))
		for s in mi.mesh.get_surface_count():
			tris += (mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
		var bb := mi.global_transform * mi.get_aabb()
		box = bb if first else box.merge(bb); first = false
	return [inst, tris, box]

func _run() -> void:
	S = L.new(self, Color(0.30, 0.29, 0.28))
	S.sun.light_energy = 0.55
	S.sun.rotation_degrees = Vector3(-60, 30, 0)
	S.env.ambient_light_color = Color(0.85, 0.82, 0.78); S.env.ambient_light_energy = 0.55
	var lamp := OmniLight3D.new(); lamp.omni_range = 9.0; lamp.light_energy = 1.6; lamp.light_color = Color(1.0, 0.95, 0.86)
	S.root.add_child(lamp)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30, 30); fl.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.55, 0.52, 0.48); fl.material_override = fm; S.root.add_child(fl)
	S.cam.fov = 34
	var out := L.arg("out", "res://indoor_props.png")
	var old_only := "--old_only" in OS.get_cmdline_user_args()
	var new_only := "--new_only" in OS.get_cmdline_user_args()
	var views := []
	for v: String in L.arg("views", "35:18,210:22").split(",", false):
		views.append([float(v.get_slice(":", 0)), float(v.get_slice(":", 1))])
	for base: String in L.arg("props", "").split(",", false):
		var row := []
		for which: Array in ([[OLD, "old"]] if old_only else ([[NEW, "new"]] if new_only else [[OLD, "old"], [NEW, "new"]])):
			var f := find_glb(which[0], base)
			if f == "":
				continue
			var r := place(f, Vector3.ZERO)
			var b: AABB = r[2]
			var c := b.get_center()
			var rad := maxf(b.size.length() * 0.5, 0.25)
			lamp.position = c + Vector3(0.8, 2.2, 1.4)
			for v: Array in views:
				S.orbit(c, rad / tan(deg_to_rad(17.0)) * 1.05, v[0], v[1])
				await S.shoot("%s  %s  %d tris" % [base, which[1], r[1]])
			(r[0] as Node).queue_free()
			await process_frame
	S.save_sheet(out, views.size() if (old_only or new_only) else views.size() * 2)
	quit()
