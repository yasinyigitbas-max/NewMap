extends SceneTree
const CX := preload("res://map_dc/coronado/city_kit/interiors/rooms/closed_extras.gd")
func _init() -> void: _run.call_deferred()
func _run() -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.5, 0.6, 0.7)
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var q := QuadMesh.new(); q.size = Vector2(2.4, 1.6)
	var mi := MeshInstance3D.new(); mi.mesh = q; mi.material_override = CX.material("cafe"); root.add_child(mi)
	mi.set_instance_shader_parameter("floor_y", -1.2); mi.set_instance_shader_parameter("room_w", 6.0)
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true; cam.fov = 50
	var k := 0
	for p: Vector3 in [Vector3(0, 0.2, 3.0), Vector3(-2.6, 0.2, 2.0), Vector3(2.6, 0.2, 2.0)]:
		cam.position = p; cam.look_at(Vector3.ZERO)
		for _i in 6: await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("/root/tools/fr/fr_%d.png" % k); k += 1
	quit()
