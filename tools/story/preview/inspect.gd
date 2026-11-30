## Prints what an imported model costs: nodes, surfaces, triangles, materials, bones, clips (name, length, loop).
##   godot --headless --path <project> -s res://tools/story/preview/inspect.gd -- res://path/a.glb [res://b.tscn ...]
extends SceneTree

func _init() -> void:
	for p: String in OS.get_cmdline_user_args():
		var ps := load(p) as PackedScene
		if ps == null:
			print("INSPECT cannot load ", p); continue
		var n := ps.instantiate()
		print("INSPECT ", p)
		_walk(n, 0)
		n.free()
	quit()

func _walk(n: Node, d: int) -> void:
	var line := "  ".repeat(d) + n.name + " (" + n.get_class() + ")"
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		var m := (n as MeshInstance3D).mesh
		var tris := 0
		for s in m.get_surface_count():
			var arr := m.surface_get_arrays(s)
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var vtx: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			tris += (idx.size() if idx.size() > 0 else vtx.size()) / 3
			var mat := m.surface_get_material(s)
			line += " surf%d verts=%d mat=%s" % [s, vtx.size(), mat.resource_path if mat else "none"]
		line += " tris=%d skin=%s" % [tris, str((n as MeshInstance3D).skin != null)]
	if n is Skeleton3D:
		line += " bones=%d" % (n as Skeleton3D).get_bone_count()
	if n is AnimationPlayer:
		var ap := n as AnimationPlayer
		for a in ap.get_animation_list():
			var an := ap.get_animation(a)
			line += "\n" + "  ".repeat(d + 1) + "clip %s %.2fs loop=%d tracks=%d" % [a, an.length, an.loop_mode, an.get_track_count()]
	print(line)
	for c in n.get_children():
		_walk(c, d + 1)
