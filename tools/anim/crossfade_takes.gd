extends SceneTree
## Walk into run by a CROSSFADE of the two approved clips (Yasin, 2 Dec 2026: "lets try both and compare the results":
## a crossfade against Cascadeur's AI filling a gap). The first clip plays as it is up to frame "a0"; then one stride of
## it (a0 to a1, left foot flat under him at both ends) and one stride of the second clip (b0 to b1, the same foot at
## both ends) play together over "n" frames, the mix sliding from the first to the second (smoothstep), both in step;
## then the second clip plays as it is from b1 on. Joint turns are mixed (slerp); the hips' height and sideways place
## are mixed, their forward travel is the mix of the two clips' travel frame by frame (so he never jumps).
##   godot --headless --path . -s res://tools/anim/crossfade_takes.gd -- --name=walk_run_xfade
##         --a=start_finish_ai2_ap:44:74 --b=run8_ai_ap:45:65 --n=25
## Writes OUT/anim/<name>.glb (every frame a key) on the first clip's skeleton and mesh.

func _initialize() -> void:
	var nm := "crossfade"
	var a_arg := ""
	var b_arg := ""
	var n := 25
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--name="): nm = a.substr(7)
		if a.begins_with("--a="): a_arg = a.substr(4)
		if a.begins_with("--b="): b_arg = a.substr(4)
		if a.begins_with("--n="): n = int(a.substr(4))
	var A := _load(a_arg.get_slice(":", 0))
	var B := _load(b_arg.get_slice(":", 0))
	if A.is_empty() or B.is_empty(): quit(1); return
	var a0 := float(a_arg.get_slice(":", 1)); var a1 := float(a_arg.get_slice(":", 2))
	var b0 := float(b_arg.get_slice(":", 1)); var b1 := float(b_arg.get_slice(":", 2))
	var b_last := int(round((B.anim as Animation).length * 30.0))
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
	var f := 0
	# 1. the first clip as it is
	for sf in int(a0) + 1:
		_put(anim, rot, hp, f, A, float(sf), A, float(sf), 0.0, _hips(A, sf))
		f += 1
	# 2. the mix: output frame t of n plays the first clip at a0 + (a1-a0)*t/n and the second at b0 + (b1-b0)*t/n
	var z := _hips(A, a0).z
	var prev_a := a0
	var prev_b := b0
	# Both strides are played by a shared stride fraction p (0 to 1); p moves on each frame at a rate that eases from the
	# first clip's own (one frame of it per frame) to the second's, so neither speeds up or slows down at the seams
	# (the first version moved p evenly: the walk played 20% fast at the start, the run 25% slow at the end, and the
	# speed jumped by that much at both seams). The rate is scaled so p reaches 1 exactly at frame n.
	var ra := 1.0 / (a1 - a0)
	var rb := 1.0 / (b1 - b0)
	var ps := [0.0]
	var c := 1.0
	for it in 40:
		ps = [0.0]
		var p := 0.0
		for t in n:
			var e := p * p * (3.0 - 2.0 * p)
			p += c * lerpf(ra, rb, e)
			ps.append(p)
		c *= 1.0 / p
	for t in range(1, n + 1):
		var s: float = minf(ps[t], 1.0)
		var w := s * s * (3.0 - 2.0 * s)
		var ta := a0 + (a1 - a0) * s
		var tb := b0 + (b1 - b0) * s
		z += lerpf(_hips(A, ta).z - _hips(A, prev_a).z, _hips(B, tb).z - _hips(B, prev_b).z, w)
		prev_a = ta; prev_b = tb
		var ha := _hips(A, ta); var hb := _hips(B, tb)
		_put(anim, rot, hp, f, A, ta, B, tb, w, Vector3(lerpf(ha.x, hb.x, w), lerpf(ha.y, hb.y, w), z))
		f += 1
	# 3. the second clip as it is from b1, moved on to where the mix left him
	var shift := z - _hips(B, b1).z
	for sf in range(int(b1) + 1, b_last + 1):
		var h := _hips(B, sf)
		_put(anim, rot, hp, f, B, float(sf), B, float(sf), 0.0, Vector3(h.x, h.y, h.z + shift))
		f += 1
	anim.length = (f - 1) / 30.0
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
	print("CROSSFADE %s: %s frames 0-%d as they are, then %d frames mixing its %d-%d into %s %d-%d, then %s %d-%d moved %.2f m on; %d frames, ends at %.2f m: %s" % [
			nm, a_arg.get_slice(":", 0), int(a0), n, int(a0), int(a1), b_arg.get_slice(":", 0), int(b0), int(b1),
			b_arg.get_slice(":", 0), int(b1) + 1, b_last, shift, f, _hips(B, b_last).z + shift, error_string(err)])
	quit(0 if err == OK else 1)

func _put(anim: Animation, rot: Dictionary, hp: int, f: int, X: Dictionary, tx: float, Y: Dictionary, ty: float, w: float, hips: Vector3) -> void:
	for bone: String in rot:
		anim.rotation_track_insert_key(rot[bone], f / 30.0, _rot(X, bone, tx).slerp(_rot(Y, bone, ty), w))
	anim.position_track_insert_key(hp, f / 30.0, hips)

func _load(take: String) -> Dictionary:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % take), state) != OK:
		print("CROSSFADE cannot read OUT/anim/%s.glb" % take); return {}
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

func _rot(T: Dictionary, bone: String, f: float) -> Quaternion:
	if T.rot.has(bone): return (T.anim as Animation).rotation_track_interpolate(T.rot[bone], f / 30.0)
	var skel: Skeleton3D = T.skel
	return skel.get_bone_rest(skel.find_bone(bone)).basis.get_rotation_quaternion()

func _hips(T: Dictionary, f: float) -> Vector3:
	return (T.anim as Animation).position_track_interpolate(T.pos["mixamorig_Hips"], f / 30.0)
