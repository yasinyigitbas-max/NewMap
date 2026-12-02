extends SceneTree
## A take made longer with a standing pose at its new end (Yasin, 2 Dec 2026, working the long take by hand in
## Cascadeur: "add as many frames as the walk itself and add a stopped pose key frame at the very end"). Every frame of
## the take is kept as a key; its last frame's pose (he has stopped) is keyed again "add" frames later, moved "ahead"
## metres along the way he goes. Nothing between: Cascadeur's AI fills it.
##   godot --headless --path . -s res://tools/anim/extend_take.gd -- --take=start_finish_ai2_ap --add=110 --ahead=8
##         --name=walk_plus_stop
## Writes OUT/anim/<name>.glb on the take's own skeleton and mesh.

func _initialize() -> void:
	var take := ""
	var nm := ""
	var add := 110
	var ahead := 8.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--take="): take = a.substr(7)
		if a.begins_with("--name="): nm = a.substr(7)
		if a.begins_with("--add="): add = int(a.substr(6))
		if a.begins_with("--ahead="): ahead = float(a.substr(8))
	if nm == "": nm = take + "_ext"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % take), state) != OK:
		print("EXTEND cannot read OUT/anim/%s.glb" % take); quit(1); return
	var root: Node3D = doc.generate_scene(state)
	get_root().add_child(root)
	var src_ap: AnimationPlayer = root.find_children("*", "AnimationPlayer", true, false)[0]
	var src := src_ap.get_animation(src_ap.get_animation_list()[0])
	var skel: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	var rot_src := {}
	var hips_src := -1
	for t in src.get_track_count():
		var p := String(src.track_get_path(t))
		var bone := p.get_slice(":", p.get_slice_count(":") - 1)
		if src.track_get_type(t) == Animation.TYPE_ROTATION_3D: rot_src[bone] = t
		elif src.track_get_type(t) == Animation.TYPE_POSITION_3D and bone == "mixamorig_Hips": hips_src = t
	var last := int(round(src.length * 30.0))
	for ap: Node in root.find_children("*", "AnimationPlayer", true, false):
		ap.get_parent().remove_child(ap); ap.free()
	var anim := Animation.new()
	var path := String(root.get_path_to(skel))
	var rot := {}
	for i in skel.get_bone_count():
		var t := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(t, "%s:%s" % [path, skel.get_bone_name(i)])
		rot[skel.get_bone_name(i)] = t
	var hp := anim.add_track(Animation.TYPE_POSITION_3D)
	anim.track_set_path(hp, "%s:mixamorig_Hips" % path)
	# every frame of the take as it is, then its last pose again "add" frames on, "ahead" metres further
	var frames := []
	for f in last + 1:
		frames.append([f, f, Vector3.ZERO])
	frames.append([last + add, last, Vector3(0.0, 0.0, ahead)])
	for k: Array in frames:
		var f: int = k[0]
		var sf: int = k[1]
		for bone: String in rot:
			var q: Quaternion
			if rot_src.has(bone): q = src.rotation_track_interpolate(rot_src[bone], sf / 30.0)
			else: q = skel.get_bone_rest(skel.find_bone(bone)).basis.get_rotation_quaternion()
			anim.rotation_track_insert_key(rot[bone], f / 30.0, q)
		anim.position_track_insert_key(hp, f / 30.0, src.position_track_interpolate(hips_src, sf / 30.0) + k[2])
	anim.length = (last + add) / 30.0
	var lib := AnimationLibrary.new()
	lib.add_animation(StringName(nm), anim)
	var ap := AnimationPlayer.new()
	ap.name = "AnimationPlayer"
	root.add_child(ap); ap.owner = root
	ap.add_animation_library(&"", lib)
	var out_doc := GLTFDocument.new()
	var out_state := GLTFState.new()
	var err := out_doc.append_from_scene(root, out_state)
	if err == OK:
		err = out_doc.write_to_filesystem(out_state, ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % nm))
	var h_last := src.position_track_interpolate(hips_src, last / 30.0)
	print("EXTEND %s: frames 0-%d of %s, then its last pose at frame %d, %.2f m further (hips %.2f -> %.2f m): %s" % [
			nm, last, take, last + add, ahead, h_last.z, h_last.z + ahead, error_string(err)])
	quit(0 if err == OK else 1)
