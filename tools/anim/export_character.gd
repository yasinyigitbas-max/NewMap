extends SceneTree
## The player's character out to Cascadeur (Yasin, 2 Dec 2026: the movement remade as one matching set of moves made in
## Cascadeur, phase 0). Writes the game's own copy of him (res://traversal/character/player_v4.scn: Mixamo's rig on
## the Meshy body) as a glTF binary that Cascadeur imports (csc.glb.process_import), in his rest pose, no animation.
##   godot --headless --path . -s res://tools/anim/export_character.gd   -> OUT/anim/player_v4.glb
## Prints his skeleton (bone count, the feet, his height) so the file can be checked against what the game runs.
const SRC := "res://traversal/character/player_v4.scn"
const OUT := "res://OUT/anim/player_v4.glb"

func _initialize() -> void:
	var root: Node = (load(SRC) as PackedScene).instantiate()
	get_root().add_child(root)
	var skel: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	for ap: Node in root.find_children("*", "AnimationPlayer", true, false):
		ap.get_parent().remove_child(ap)
		ap.free()
	var lo := INF
	var hi := -INF
	for i in skel.get_bone_count():
		var p := skel.get_bone_global_rest(i).origin   # (skeleton space: the scene is not in the tree yet here)
		lo = minf(lo, p.y); hi = maxf(hi, p.y)
	print("EXPORT skeleton %s: %d bones, first %s, feet %d %d, joints from %.3f to %.3f m high" % [skel.name, skel.get_bone_count(),
			skel.get_bone_name(0), skel.find_bone("mixamorig_LeftFoot"), skel.find_bone("mixamorig_RightFoot"), lo, hi])
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://OUT/anim"))
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, ProjectSettings.globalize_path(OUT))
	print("EXPORT %s -> %s: %s" % [SRC, OUT, error_string(err)])
	quit(0 if err == OK else 1)
