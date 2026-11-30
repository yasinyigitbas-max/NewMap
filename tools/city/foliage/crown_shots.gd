extends SceneTree
## SOLID CROWNS: before / after pictures of each tree in the game's look (tools/city/look/look.gd: its sky, sun,
## haze, colour grade, shadows) with the runtime plant shaders and texture arrays exactly as the bake makes them
## (rt_foliage_inst_cut for the cards, rt_foliage_inst_crown for the crown's opaque part; the same include as the
## merged batches). One tree at a time on a plain ground, the same cameras for "before" (the kit's own model) and
## "after" (its crown model, tools/city/foliage/make_crowns.py).
##   xvfb-run -a godot --path . --resolution 1640x720 --rendering-method mobile --rendering-driver vulkan \
##     -s res://tools/city/foliage/crown_shots.gd -- --out=res://map_dc/coronado/city_kit/review/tree_crowns/raw
##   --trees=tree_coral_a,...   --times=day,golden,night   --views=near,under,mid,far,row   --sets=before,after
##   sets: before, after, after_solidshadow (the crown model with only its opaque part casting the sun's shadow)
##   --wind=0 (default: no sway, so the two sets are the same frame; --wind=1 the game's wind)
##   --cloudcut   on a cloud session (software Vulkan): the cards' alpha test as a discard (it draws them black otherwise)
## Views: near = 8 m from the trunk at eye height; under = 2.5 m from it, looking up into the crown; mid = 35 m;
## far = 120 m (the mid tier, as in the game beyond 60 m); row = all the trees side by side from 45 m.
const FOL := "res://assets/coronado_kit/foliage/"
const TEX := "res://map_dc/coronado/city_kit/runtime_tex/"
const SH := "res://map_dc/coronado/city_kit/shaders/rt/"
const LOOK := preload("res://tools/city/look/look.gd")
const TREES := ["tree_coral_a", "tree_coral_b", "tree_eucalyptus_a", "tree_eucalyptus_b", "tree_ficus_a", "tree_ficus_b",
	"tree_jacaranda_a", "tree_jacaranda_b", "tree_magnolia_a", "tree_magnolia_b", "tree_torrey_pine_a", "tree_torrey_pine_b"]

var layers: Array = []
var mats := {}
var look: Node
var cam: Camera3D
var root3d: Node3D
var lamp: OmniLight3D
var cloud_cut := false

func _init() -> void: _run.call_deferred()

func _mat(kind: String, tier: String) -> ShaderMaterial:
	var k := kind + tier
	if mats.has(k): return mats[k]
	var m := ShaderMaterial.new(); m.shader = load(SH + "rt_foliage_inst_%s.gdshader" % kind)
	if kind == "cut" and cloud_cut:      # (--cloudcut, the cloud's software Vulkan: see rt_foliage.gdshaderinc CK_CUT_DISCARD)
		var sh := Shader.new(); sh.code = m.shader.code.replace("#define RT_CUT", "#define RT_CUT\n#define CK_CUT_DISCARD").replace("#include \"rt_foliage", "#include \"" + SH + "rt_foliage")
		m.shader = sh
	m.set_shader_parameter(&"albedo_arr", load(TEX + "arr_fol_albedo.png")); m.set_shader_parameter(&"normal_arr", load(TEX + "arr_fol_normal.png"))
	m.set_shader_parameter(&"roughness", 0.85); m.set_shader_parameter(&"scissor", 0.5)
	m.set_shader_parameter(&"range_begin", 0.0 if tier == "near" else 60.0); m.set_shader_parameter(&"range_end", 60.0 if tier == "near" else 220.0)
	if kind == "crown": m.render_priority = 1
	mats[k] = m
	return m

## one model's surfaces as [mesh of one surface, its material's page, cut?]
func _parts(path: String) -> Array:
	var r := []
	var inst: Node = (load(path) as PackedScene).instantiate()
	var mi: MeshInstance3D = inst.find_children("*", "MeshInstance3D", true, false)[0]
	for s in mi.mesh.get_surface_count():
		var bm: BaseMaterial3D = mi.mesh.surface_get_material(s)
		var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(s))
		var page := layers.find(bm.albedo_texture.resource_path)
		if page < 0: push_error("crown_shots: %s's texture %s is not a plant page" % [path, bm.albedo_texture.resource_path])
		r.append([am, page, bm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR, bm.normal_texture != null])
	inst.free()
	return r

## the tree (both tiers) at `at`: as the bake would draw it (one instance each, INSTANCE_CUSTOM = page, wind, normal map)
func _tree(base: String, set_name: String, at: Vector3, yaw: float) -> Node3D:
	var n := Node3D.new()
	for tier in ["near", "mid"]:
		var path := (FOL + "crowns/%s_crown_%s.glb" % [base, tier]) if set_name.begins_with("after") else (FOL + "%s_normal_%s.glb" % [base, tier])
		for p: Array in _parts(path):
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = p[0]; mm.instance_count = 1
			mm.set_instance_transform(0, Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), at))
			mm.set_instance_custom_data(0, Color(float(p[1]), 1.0, 1.0 if p[3] else 0.0, 1.0))
			var mmi := MultiMeshInstance3D.new(); mmi.multimesh = mm
			mmi.material_override = _mat("cut" if p[2] else ("crown" if set_name.begins_with("after") else "solid"), tier)
			if set_name == "after_solidshadow" and p[2]: mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # (bake --crownshadow=solid)
			mmi.custom_aabb = AABB(at - Vector3(15, 1, 15), Vector3(30, 30, 30))
			n.add_child(mmi)
	return n

func _ground() -> void:
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(800, 800); g.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.42, 0.40, 0.33); gm.roughness = 0.95
	g.material_override = gm; root3d.add_child(g)
	# a kerb line and a pavement strip, so the ground reads as a street (and shows the shadow's shape)
	var s := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(800, 0.02, 3.0); s.mesh = bm; s.position = Vector3(0, 0.01, 6.0)
	var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.62, 0.61, 0.58); s.material_override = sm; root3d.add_child(s)

func _shot(path: String, hold: int) -> void:
	for i in hold: await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_viewport().get_texture().get_image()
	img.save_jpg(path, 0.92)

func _set_time(t: String) -> void:
	look.set_preset(t)
	lamp.visible = t == "night"

func _cam(from: Vector3, to: Vector3) -> void:
	cam.global_position = from; cam.look_at(to, Vector3.UP)

func _run() -> void:
	var out := "user://crown_shots"; var trees: Array = TREES.duplicate(); var times := ["day", "golden", "night"]; var views := ["near", "under", "mid", "far", "row"]; var sets := ["before", "after"]; var wind := 0.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--trees="): trees = Array(a.trim_prefix("--trees=").split(",", false))
		if a.begins_with("--times="): times = Array(a.trim_prefix("--times=").split(",", false))
		if a.begins_with("--views="): views = Array(a.trim_prefix("--views=").split(",", false))
		if a.begins_with("--sets="): sets = Array(a.trim_prefix("--sets=").split(",", false))
		if a.begins_with("--wind="): wind = float(a.trim_prefix("--wind="))
		if a == "--cloudcut": cloud_cut = true
	var dir := ProjectSettings.globalize_path(out) if out.begins_with("res://") or out.begins_with("user://") else out
	DirAccess.make_dir_recursive_absolute(dir)
	layers = (JSON.parse_string(FileAccess.get_file_as_string(TEX + "arrays.json")) as Dictionary)["fol_albedo"]
	RenderingServer.global_shader_parameter_set(&"ck_wind_strength", wind)
	root3d = Node3D.new(); root.add_child(root3d)
	look = LOOK.new(); look.sea = false; look.city_light = 0.0; look.glow = false; root.add_child(look)
	cam = Camera3D.new(); cam.fov = 70.0; cam.far = 3000.0; root3d.add_child(cam); cam.current = true
	lamp = OmniLight3D.new(); lamp.light_color = Color(1.0, 0.82, 0.58); lamp.light_energy = 2.2; lamp.omni_range = 16.0; lamp.position = Vector3(3.5, 6.5, 4.5); lamp.shadow_enabled = false; root3d.add_child(lamp)
	_ground()
	for t in times:
		_set_time(t)
		for s in sets:
			for b: String in trees:
				if not ("near" in views or "under" in views or "mid" in views or "far" in views): break
				var tr := _tree(b, s, Vector3.ZERO, 0.0); root3d.add_child(tr)
				var ab := AABB()
				for c in tr.get_children(): ab = ab.merge((c as MultiMeshInstance3D).multimesh.mesh.get_aabb()) if ab.size != Vector3.ZERO else (c as MultiMeshInstance3D).multimesh.mesh.get_aabb()
				var h := ab.end.y
				var mid_y := h * 0.55
				for v in views:
					var f := "%s/%s_%s_%s_%s.jpg" % [dir, b, v, t, s]
					if v == "near": _cam(Vector3(2.0, 1.6, 8.0 + ab.size.x * 0.2), Vector3(0, mid_y, 0))
					elif v == "under": _cam(Vector3(1.5, 1.6, 2.0), Vector3(-0.6, h * 0.75, -0.8))
					elif v == "mid": _cam(Vector3(6.0, 1.6, 35.0), Vector3(0, mid_y, 0))
					elif v == "far": _cam(Vector3(15.0, 1.6, 120.0), Vector3(0, mid_y, 0))
					else: continue
					await _shot(f, 12)
				tr.queue_free(); await process_frame
			if "row" in views:      # every tree, 15 m apart, from 45 m (near tier for the closest, mid beyond 60 m)
				var rows := Node3D.new(); root3d.add_child(rows)
				for i in trees.size(): rows.add_child(_tree(trees[i], s, Vector3((i - (trees.size() - 1) * 0.5) * 15.0, 0, 0), float(i * 47 % 360)))
				_cam(Vector3(0, 1.6, 45.0), Vector3(0, 6.0, 0))
				await _shot("%s/row_%s_%s.jpg" % [dir, t, s], 16)
				rows.queue_free(); await process_frame
	print("CROWN_SHOTS done: ", dir)
	quit()
