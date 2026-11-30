## Writes the bird scenes from the imported glbs (no game code: they are only art the game can instance):
##  (bird_gull / bird_pigeon / bird_crow.tscn are written by write_inherited.py: run_birds.sh)
##  - bird_flock_demo.tscn: 30 far birds in ONE MultiMesh draw (18 gulls wheeling, 12 pigeons on a wire) + a wire.
##   xvfb-run -a godot --path <project> --rendering-driver vulkan -s res://tools/story/build/bird_scenes.gd (a real renderer:
##   MultiMesh data saves EMPTY under --headless)
extends SceneTree

const DIR := "res://assets/story/birds/"

func _init() -> void:
	# ---- the flock demo ----
	var far := (load(DIR + "bird_far.glb") as PackedScene).instantiate()
	var fmi := far.find_child("bird_far", true, false) as MeshInstance3D
	var mesh := fmi.mesh.duplicate() as ArrayMesh
	mesh.surface_set_material(0, load(DIR + "bird_flock_mat.tres"))
	far.free()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = 30
	var rng := RandomNumberGenerator.new(); rng.seed = 30
	for i in 18:      # gulls: circle (0, 13, 0), flap and glide in turn, ~0.3 rad/s
		var t := Transform3D(Basis().scaled(Vector3.ONE * rng.randf_range(1.5, 1.7)), Vector3(0, 12.0 + rng.randf_range(-2.5, 2.5), 0))
		mm.set_instance_transform(i, t)
		mm.set_instance_custom_data(i, Color(4.0, rng.randf_range(0, 60), 0.0, rng.randf_range(0.26, 0.34)))
	for i in 12:      # pigeons on a wire at y = 6, x = 2..14, facing either way
		var yaw := PI if rng.randf() < 0.5 else 0.0
		yaw += rng.randf_range(-0.25, 0.25)
		var t := Transform3D(Basis(Vector3.UP, yaw), Vector3(2.0 + i * 1.0 + rng.randf_range(-0.3, 0.3), 6.0, 0))
		mm.set_instance_transform(18 + i, t)
		mm.set_instance_custom_data(18 + i, Color(2.0 if rng.randf() < 0.8 else 3.0, rng.randf_range(0, 20), 1.0, 0.0))
	mm.custom_aabb = AABB(Vector3(-24, -2, -24), Vector3(48, 30, 48))
	var root := Node3D.new(); root.name = "bird_flock_demo"
	var mmi := MultiMeshInstance3D.new(); mmi.name = "flock"; mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mmi); mmi.owner = root
	var wire := MeshInstance3D.new(); wire.name = "demo_wire"
	var cyl := CylinderMesh.new(); cyl.top_radius = 0.008; cyl.bottom_radius = 0.008; cyl.height = 16; cyl.radial_segments = 4; cyl.rings = 1
	wire.mesh = cyl; wire.rotation_degrees = Vector3(0, 0, 90); wire.position = Vector3(8, 5.995, 0)
	root.add_child(wire); wire.owner = root
	var ps := PackedScene.new(); ps.pack(root)
	ResourceSaver.save(ps, DIR + "bird_flock_demo.tscn")
	root.free()
	print("BIRD_SCENES done")
	quit()
