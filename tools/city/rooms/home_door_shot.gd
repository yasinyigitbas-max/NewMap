extends SceneTree
## Before / after picture of the player's home's front door (PLAYTEST_R11 problem 27, "its door is half"): the house's
## near model cut by the bake's own code for its room (_room_openings, _room_cut_mesh) the old way (only the openings
## whose region the bake opens) and now (with every opening recorded at the same place), the room behind it.
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan --resolution 960x540 -s res://tools/city/rooms/home_door_shot.gd
const KitLib := preload("res://tools/city/pilot/kit_lib.gd")
const OUT := "res://map_dc/coronado/city_kit/review/playtest_r11/fixed_C/"
func _init() -> void: _run.call_deferred()
func _run() -> void:
	Engine.set_meta(&"bake_as_library", true)
	var bake: Object = (load("res://tools/city/bake/bake_runtime.gd") as GDScript).new()
	bake.set(&"out", "user://room_walk/"); bake.call(&"_rooms_load")
	var model := "houses/tudor_brick"
	var room: Node3D = (load("res://map_dc/coronado/city_kit/interiors/rooms/home_n1.scn") as PackedScene).instantiate()
	var cuts: Array = room.get_meta(&"cut", [])
	var ops_new: Array = bake.call(&"_room_openings", model, cuts)
	var regs: Dictionary = bake.get(&"room_regs")
	var ROOM_OPEN: Array = ["O_shopdoor", "O_civic_door", "O_storefront", "O_win_", "O_glass_plain", "O_civic_win", "O_small_"]
	var ops_old := ops_new.filter(func(o: Dictionary) -> bool: return ROOM_OPEN.any(func(pp: String) -> bool: return String(o.region).begins_with(pp)) and (cuts.is_empty() or cuts.any(func(c: Array) -> bool: return String(c[0]) == String(o.facade) and absf(float(c[1]) - float(o.along)) < 0.05)))
	print("HOME openings cut: old %d, now %d" % [ops_old.size(), ops_new.size()])
	var near: Node = (load(KitLib._tier_file(KitLib._bdir(model), "near")) as PackedScene).instantiate()
	var mi := KitLib._first_mesh(near)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.72, 0.82)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.85, 0.85, 0.9); env.ambient_light_energy = 0.6
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, 20, 0); root.add_child(sun)
	root.add_child(room)
	for gi: GeometryInstance3D in room.find_children("*", "GeometryInstance3D", true, false): gi.visibility_range_end = 0.0
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true; cam.fov = 60.0
	cam.position = Vector3(1.6, 1.7, 9.0); cam.look_at(Vector3(-0.2, 1.4, 4.0))
	var house := MeshInstance3D.new(); house.transform = mi.transform; root.add_child(house)
	for tag: String in ["before", "after"]:
		house.mesh = bake.call(&"_room_cut_mesh", mi.mesh, mi.transform, ops_old if tag == "before" else ops_new)
		for i in house.mesh.get_surface_count(): house.set_surface_override_material(i, mi.mesh.surface_get_material(i))
		for _i in 8: await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + "27_home_door_%s.png" % tag))
		print("FIXSHOT 27_home_door_%s" % tag)
	for lf: Node in room.find_children("DoorLeaf_*", "", true, false): lf.set(&"force_open", 0.7)      # (and swung open, as it opens for him)
	for _i in 8: await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + "27_home_door_after_open.png"))
	print("FIXSHOT 27_home_door_after_open")
	quit()
