extends SceneTree
## A TRANSITION between two approved clips, for Cascadeur's AI to fill (Yasin, 2 Dec: "Walk to run run to walk, take
## the starting poses from the clips we just made so they blend seamlessly"). Two frames are copied from the first clip
## (so the AI knows where he is and how fast he is going) and two from the second, moved ahead along the way he goes so
## that the gap between them covers "dist" metres; nothing between.
##   godot --headless --path . -s res://tools/anim/make_transition.gd -- --name=walk_to_run
##         --from=start_finish_ai2_ap:61 --to=run8_ai_ap:64 --gap=24 --dist=2.08
## Writes OUT/anim/<name>.glb: keys at frames 0 and 1 (from), gap+2 and gap+3 (to). The skeleton and mesh are the first
## clip's own (the clips come back from Cascadeur on his skeleton), its animation replaced.
var tk := {}

func _initialize() -> void:
	var nm := "transition"
	var from := ""
	var to := ""
	var gap := 24
	var dist := 2.0
	var n := 2            # frames copied from each clip
	var nb := -1          # frames copied from the second clip, if not n (Yasin, 2 Dec: the walk to 61, the run to its stop)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--nb="): nb = int(a.substr(5))
		if a.begins_with("--name="): nm = a.substr(7)
		if a.begins_with("--from="): from = a.substr(7)
		if a.begins_with("--to="): to = a.substr(5)
		if a.begins_with("--gap="): gap = int(a.substr(6))
		if a.begins_with("--dist="): dist = float(a.substr(7))
		if a.begins_with("--n="): n = int(a.substr(4))
	var A := _load(from.get_slice(":", 0))
	var B := _load(to.get_slice(":", 0))
	if A.is_empty() or B.is_empty(): quit(1); return
	var fa := int(from.get_slice(":", 1))
	var fb := int(to.get_slice(":", 1))
	var skel: Skeleton3D = A.skel
	var root: Node3D = A.root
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
	var a1 := _hips(A, fa + 1)
	var shift := Vector3(0.0, 0.0, a1.z + dist - _hips(B, fb).z)
	# n frames from each clip (Yasin, 2 Dec: "More clip frames": with 2 the AI stalled after the walk): the first clip's
	# frames ending at fa+1, the second's starting at fb
	var keys := []
	if nb < 0: nb = n
	for i in n:
		keys.append([i, A, fa + 2 - n + i, Vector3.ZERO])
	for i in nb:
		keys.append([n + gap + i, B, fb + i, shift])
	for k: Array in keys:
		var f: int = k[0]
		var src: Dictionary = k[1]
		var sf: int = k[2]
		var off: Vector3 = k[3]
		for bone: String in rot:
			anim.rotation_track_insert_key(rot[bone], f / 30.0, _rot(src, bone, sf))
		anim.position_track_insert_key(hp, f / 30.0, _hips(src, sf) + off)
	anim.length = (n + nb + gap - 1) / 30.0
	var lib := AnimationLibrary.new()
	lib.add_animation(StringName(nm), anim)
	var ap := AnimationPlayer.new()
	ap.name = "AnimationPlayer"
	root.add_child(ap); ap.owner = root
	ap.add_animation_library(&"", lib)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % nm))
	print("TRANSITION %s: frames %d-%d of %s, then %d frames for the AI, then frames %d-%d of %s moved %.2f m ahead (the gap covers %.2f m), keys at %s: %s" % [
			nm, fa + 2 - n, fa + 1, from.get_slice(":", 0), gap, fb, fb + nb - 1, to.get_slice(":", 0), shift.z, dist, str(keys.map(func(k): return k[0])), error_string(err)])
	quit(0 if err == OK else 1)

func _load(take: String) -> Dictionary:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % take), state) != OK:
		print("TRANSITION cannot read OUT/anim/%s.glb" % take); return {}
	var root: Node3D = doc.generate_scene(state)
	get_root().add_child(root)
	var ap: AnimationPlayer = root.find_children("*", "AnimationPlayer", true, false)[0]
	var anim := ap.get_animation(ap.get_animation_list()[0])
	var rot := {}
	var pos := {}
	for t in anim.get_track_count():
		var p := String(anim.track_get_path(t))
		var bone := p.get_slice(":", p.get_slice_count(":") - 1)
		if anim.track_get_type(t) == Animation.TYPE_ROTATION_3D: rot[bone] = t
		elif anim.track_get_type(t) == Animation.TYPE_POSITION_3D: pos[bone] = t
	return {"root": root, "skel": root.find_children("*", "Skeleton3D", true, false)[0], "anim": anim, "rot": rot, "pos": pos}

func _rot(T: Dictionary, bone: String, f: int) -> Quaternion:
	if T.rot.has(bone): return (T.anim as Animation).rotation_track_interpolate(T.rot[bone], f / 30.0)
	var skel: Skeleton3D = T.skel
	return skel.get_bone_rest(skel.find_bone(bone)).basis.get_rotation_quaternion()

func _hips(T: Dictionary, f: int) -> Vector3:
	return (T.anim as Animation).position_track_interpolate(T.pos["mixamorig_Hips"], f / 30.0)
