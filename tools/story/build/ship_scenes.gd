## The ship's scenes (art only, no game code):
##  - ship_exterior_demo.tscn: the hull (near tier), the beam and the water curtain under node "ship", and an
##    AnimationPlayer "anim": hover (loop), rise (out of the bay), beam_on, beam_off, tired (loop, chapter 4);
##  - ship_interior.tscn: the room with three lights (no shadows).
## The demos animate their own nodes and the instance uniforms (beam power, water fade); nothing inside a glb is
## packed. Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/ship/"

func _inst(glb: String, nm: String, parent: Node, owner: Node) -> Node3D:
	var n := (load(DIR + glb) as PackedScene).instantiate() as Node3D
	n.name = nm; parent.add_child(n); n.owner = owner
	return n

func _track(a: Animation, path: String, keys: Array, interp := Animation.INTERPOLATION_CUBIC) -> void:
	var t := a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath(path))
	a.track_set_interpolation_type(t, interp)
	for k: Array in keys:
		a.track_insert_key(t, k[0], k[1])
	if keys.size() > 0 and keys[0][1] is bool:
		a.value_track_set_update_mode(t, Animation.UPDATE_DISCRETE)

func _init() -> void:
	var r := Node3D.new(); r.name = "ship_exterior_demo"
	var ship := Node3D.new(); ship.name = "ship"; r.add_child(ship); ship.owner = r
	ship.position = Vector3(0, 10, 0)
	_inst("ship_hull_near.glb", "hull", ship, r)
	var beam := _inst("ship_beam.glb", "beam", ship, r)
	beam.position = Vector3(0, -0.8, 0); beam.scale = Vector3(1, 9.2, 1); beam.visible = false
	_inst("ship_water.glb", "water", ship, r)
	var ap := AnimationPlayer.new(); ap.name = "anim"; r.add_child(ap); ap.owner = r
	var lib := AnimationLibrary.new()
	const BP := "ship/beam/ship_beam:instance_shader_parameters/power"
	const WF := "ship/water/ship_water:instance_shader_parameters/fade"
	var a := Animation.new(); a.length = 4.0; a.loop_mode = Animation.LOOP_LINEAR
	_track(a, "ship:position", [[0.0, Vector3(0, 10, 0)], [1.0, Vector3(0, 10.25, 0.05)], [2.0, Vector3(0, 10.35, 0)], [3.0, Vector3(0, 10.1, -0.05)], [4.0, Vector3(0, 10, 0)]])
	_track(a, "ship:rotation", [[0.0, Vector3(0, 0, 0)], [1.3, Vector3(0.02, 0.05, -0.015)], [2.7, Vector3(-0.015, 0.10, 0.02)], [4.0, Vector3(0, 0.0, 0)]])
	_track(a, WF, [[0.0, 0.0]])
	_track(a, "ship/beam:visible", [[0.0, false]])
	lib.add_animation("hover", a)
	a = Animation.new(); a.length = 6.0
	_track(a, "ship:position", [[0.0, Vector3(0, -4.6, 0)], [1.5, Vector3(0, -1.2, 0)], [3.0, Vector3(0, 2.5, 0)], [4.5, Vector3(0, 6.5, 0)], [6.0, Vector3(0, 10, 0)]])
	_track(a, "ship:rotation", [[0.0, Vector3(0.05, 0, -0.03)], [3.0, Vector3(-0.02, 0.15, 0.02)], [6.0, Vector3(0, 0.25, 0)]])
	_track(a, WF, [[0.0, 1.0], [2.8, 1.0], [5.5, 0.0]])
	_track(a, "ship/beam:visible", [[0.0, false]])
	lib.add_animation("rise", a)
	a = Animation.new(); a.length = 1.2
	_track(a, "ship/beam:visible", [[0.0, true]])
	_track(a, "ship/beam:scale", [[0.0, Vector3(0.3, 0.2, 0.3)], [0.5, Vector3(1.0, 9.2, 1.0)], [1.2, Vector3(1.0, 9.2, 1.0)]])
	_track(a, BP, [[0.0, 0.0], [0.35, 1.3], [1.2, 1.0]])
	lib.add_animation("beam_on", a)
	a = Animation.new(); a.length = 0.8
	_track(a, BP, [[0.0, 1.0], [0.7, 0.0]])
	_track(a, "ship/beam:visible", [[0.0, true], [0.8, false]])
	lib.add_animation("beam_off", a)
	a = Animation.new(); a.length = 6.0; a.loop_mode = Animation.LOOP_LINEAR
	_track(a, "ship:position", [[0.0, Vector3(0, 10, 0)], [1.0, Vector3(0, 9.1, 0.2)], [1.6, Vector3(0, 9.7, 0.1)], [3.2, Vector3(0, 8.7, -0.2)], [4.0, Vector3(0, 9.6, 0)], [6.0, Vector3(0, 10, 0)]])
	_track(a, "ship:rotation", [[0.0, Vector3(0, 0, 0)], [1.0, Vector3(0.10, 0.02, -0.06)], [2.2, Vector3(-0.04, 0.05, 0.09)], [3.2, Vector3(0.08, 0.08, 0.05)], [4.6, Vector3(-0.05, 0.1, -0.04)], [6.0, Vector3(0, 0, 0)]])
	_track(a, WF, [[0.0, 0.0]])
	_track(a, "ship/beam:visible", [[0.0, false]])
	lib.add_animation("tired", a)
	ap.add_animation_library("", lib); ap.autoplay = "hover"
	var ps := PackedScene.new(); ps.pack(r); ResourceSaver.save(ps, DIR + "ship_exterior_demo.tscn"); r.free()
	# interior
	r = Node3D.new(); r.name = "ship_interior"
	_inst("ship_interior.glb", "room", r, r)
	for l: Array in [["ceiling_light", Vector3(0, 3.2, 0), 7.0, 1.5, Color(0.92, 1.0, 0.96)], ["console_glow", Vector3(0, 1.4, 2.5), 3.2, 0.9, Color(0.5, 1.0, 0.8)],
			["glass_glow", Vector3(0, 0.25, 0), 2.6, 0.45, Color(0.6, 0.8, 1.0)]]:
		var o := OmniLight3D.new(); o.name = l[0]; o.position = l[1]; o.omni_range = l[2]; o.light_energy = l[3]; o.light_color = l[4]
		o.shadow_enabled = false
		r.add_child(o); o.owner = r
	ps = PackedScene.new(); ps.pack(r); ResourceSaver.save(ps, DIR + "ship_interior.tscn"); r.free()
	print("SHIP_SCENES done")
	quit()
