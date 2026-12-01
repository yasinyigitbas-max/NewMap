extends SceneTree
## Phase 0, step 3 test: does an animation made in Godot on his skeleton reach Cascadeur's rig? A 2 s clip (30 fps):
## both knees bend 40 degrees by 1 s and straighten by 2 s; written with his skeleton as OUT/anim/test_knees.glb.
##   godot --headless --path . -s res://tools/anim/export_test_anim.gd
const SRC := "res://traversal/character/player_v4.scn"
const OUT := "res://OUT/anim/test_knees.glb"

func _initialize() -> void:
	var root: Node3D = (load(SRC) as PackedScene).instantiate()
	get_root().add_child(root)
	var skel: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	for ap: Node in root.find_children("*", "AnimationPlayer", true, false):
		ap.get_parent().remove_child(ap); ap.free()
	var anim := Animation.new()
	anim.length = 2.0
	var path := String(root.get_path_to(skel))
	for side in ["Left", "Right"]:
		var b := skel.find_bone("mixamorig_%sLeg" % side)
		var t := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(t, "%s:%s" % [path, skel.get_bone_name(b)])
		var rest := skel.get_bone_rest(b).basis.get_rotation_quaternion()
		for f in 61:
			var s := sin(PI * f / 60.0)   # 0 -> 1 at 1 s -> 0
			anim.rotation_track_insert_key(t, f / 30.0, rest * Quaternion(Vector3.RIGHT, deg_to_rad(40.0) * s))
	var lib := AnimationLibrary.new()
	lib.add_animation(&"test_knees", anim)
	var ap := AnimationPlayer.new()
	ap.name = "AnimationPlayer"
	root.add_child(ap); ap.owner = root
	ap.add_animation_library(&"", lib)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, ProjectSettings.globalize_path(OUT))
	print("TESTANIM %s: %s (%d animations in the file)" % [OUT, error_string(err), state.get_animations().size()])
	quit(0 if err == OK else 1)
