extends SceneTree
## A kit building model alone, four 3/4 views (scratch look for room planning).
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://tools/city/rooms/look_model.gd -- --glb=res://... --out=PREFIX
func _init() -> void: _run.call_deferred()
func _run() -> void:
	var glb := ""; var out := "user://look"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--glb="): glb = a.trim_prefix("--glb=")
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.6, 0.72, 0.85)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.6
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-45, 30, 0); root.add_child(sun)
	var inst: Node3D = (load(glb) as PackedScene).instantiate(); root.add_child(inst)
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true; cam.fov = 50
	var i := 0
	for v: Vector3 in [Vector3(14, 6, 26), Vector3(26, 6, 12), Vector3(-26, 6, 12), Vector3(6, 4, -26)]:
		cam.position = v; cam.look_at(Vector3(0, 4, 0))
		for k in 6: await process_frame
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s_%d.png" % [out, i]); i += 1
	quit()
