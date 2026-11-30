extends SceneTree
## A clerk in a chain uniform, front, side and back (the Meshy body at rest, the uniform picture from make_uniform.py).
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/brands/look_uniform.gd -- --npc=npc_09 --chain=starducks --out=FILE
func _init() -> void: _run.call_deferred()
func _run() -> void:
	var npc := "npc_09"; var chain := "starducks"; var out := "user://uniform.png"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--npc="): npc = a.trim_prefix("--npc=")
		if a.begins_with("--chain="): chain = a.trim_prefix("--chain=")
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.7, 0.72, 0.74)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-30, 25, 0); root.add_child(sun)
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	doc.append_from_file(ProjectSettings.globalize_path("res://assets/people/meshy/%s/rigged_meshy_mixamo.glb" % npc), st)
	var scene := doc.generate_scene(st); root.add_child(scene)
	var tex := ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://assets/people/uniforms/%s/%s_basecolor.jpg" % [chain, npc])))
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var m := StandardMaterial3D.new(); m.albedo_texture = tex; m.roughness = 0.8
		mi.material_override = m
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true; cam.fov = 32
	var shots: Array = []
	for v: Vector3 in [Vector3(0, 1.0, 3.6), Vector3(0, 1.15, 1.2), Vector3(3.6, 1.0, 0.6), Vector3(0, 1.0, -3.6)]:
		cam.position = v; cam.look_at(Vector3(0, 0.95 if v.z < 2 or v.x > 1 else 0.85, 0) if v.length() > 2 else Vector3(0, 1.05, 0))
		for k in 6: await process_frame
		await RenderingServer.frame_post_draw
		shots.append(root.get_viewport().get_texture().get_image())
	var w: int = (shots[0] as Image).get_width(); var h: int = (shots[0] as Image).get_height()
	var sheet := Image.create(w * 4, h, false, Image.FORMAT_RGBA8)
	for i in 4: sheet.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i(w * i, 0))
	sheet.save_png(out); quit()
