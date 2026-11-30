extends SceneTree
## Before / after pictures of package C's room fixes (30 Nov 2026, reports/PLAYTEST_C.md): each view is a saved room
## (interiors/rooms/<room>.scn) alone, with its own lights, from a fixed camera in the room's (= its building's) frame,
## so the same command before and after a rebuild gives two pictures from exactly the same place.
## The building around the room is not drawn (the inside views do not need it; the storefront views show the glass alone).
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan --resolution 960x540 \
##     -s res://tools/city/rooms/room_fix_shots.gd -- --out=DIR --tag=before [--only=name,name]
const ROOMS := "res://map_dc/coronado/city_kit/interiors/rooms/"
## [name, room, camera, look at, inside (true) or out on the street]
const VIEWS := [
	["15_cinema_posters", "vt_b_ne", Vector3(1.5, 2.0, 8.3), Vector3(-7.6, 1.9, 7.6), true],
	["21_bank_wall_window", "wc_hs_b2", Vector3(-1.0, 2.2, -3.4), Vector3(-6.55, 2.2, -4.9), true],
	["22_bank_lockers_door", "wc_hs_b2", Vector3(5.6, 1.7, -5.25), Vector3(-4.5, 1.0, -6.62), true],
	["18_bank_tellers_staff_side", "wc_hs_b2", Vector3(-0.3, 1.7, -4.6), Vector3(0.2, 1.1, -0.8), true],
	["21_starducks_partition_window", "sd_b_nw", Vector3(-3.0, 1.7, -2.0), Vector3(-8.55, 1.7, -5.0), true],
	["22_burgerkong_line_backdoor", "bk_m_ne", Vector3(1.5, 1.7, -3.0), Vector3(-1.8, 1.0, -5.62), true],
	["08_starducks_storefront_left", "sd_b_nw", Vector3(-6.5, 1.6, 12.5), Vector3(-2.0, 1.65, 7.88), false],
	["08_starducks_storefront_right", "sd_b_nw", Vector3(2.5, 1.6, 12.5), Vector3(-2.0, 1.65, 7.88), false],
]

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var out := "res://map_dc/coronado/city_kit/review/playtest_r11/fixed_C/"; var tag := "now"; var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--tag="): tag = a.trim_prefix("--tag=")
		if a.begins_with("--only="): only = a.trim_prefix("--only=").split(",", false)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-45, 30, 0); sun.light_energy = 0.6; root.add_child(sun)
	var cam := Camera3D.new(); cam.fov = 70.0; root.add_child(cam); cam.current = true
	for v: Array in VIEWS:
		if not only.is_empty() and not only.has(String(v[0])): continue
		var r: Node3D = (load(ROOMS + String(v[1]) + ".scn") as PackedScene).instantiate(); root.add_child(r)
		for gi: GeometryInstance3D in r.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
		for l: Light3D in r.find_children("*", "Light3D", true, false): l.distance_fade_enabled = false
		var inside := bool(v[4])
		env.background_color = Color(0.08, 0.08, 0.09) if inside else Color(0.62, 0.72, 0.82)
		env.ambient_light_color = Color(1, 0.97, 0.92) if inside else Color(0.8, 0.85, 0.9)
		sun.visible = not inside
		cam.position = v[2]; cam.look_at(v[3])
		for _i in 8: await RenderingServer.frame_post_draw
		var p := out.path_join("%s_%s.png" % [String(v[0]), tag])
		root.get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(p))
		print("FIXSHOT ", p)
		r.queue_free()
		await process_frame
	quit()
