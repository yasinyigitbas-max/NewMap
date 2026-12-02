extends SceneTree
## A clip the game plays, out to Cascadeur to be smoothed there (Yasin, 2 Dec 2026: "can we run our existing clips on
## cascadeur and make them smoother?", then "Game's walk/run clips"). Read only: nothing in the game changes. The clip
## comes from the game's own library on this branch (res://traversal/character/library.res, played on
## player_v4_rooted.scn, whose extra Root bone carries the walking travel) and is written on player_v4.scn (the skeleton
## Cascadeur and the approved clips use: the hips first, no Root) with the travel put back into the hips: the rooted
## skeleton is posed at each frame and the hips' whole place and turn read from it. A loop is played --cycles times,
## each cycle carried on from where the last one ended, so the film shows him walking and the loop's seam is measured.
##   godot --headless --path . -s res://tools/anim/export_game_clip.gd -- --clip=KM_Walk --cycles=3
## Writes OUT/anim/game_<clip>.glb, every frame (30 a second) a key.
const LIB := "res://traversal/character/library.res"
const ROOTED := "res://traversal/character/player_v4_rooted.scn"
const PLAIN := "res://traversal/character/player_v4.scn"

func _initialize() -> void:
	var clip := "KM_Walk"
	var cycles := 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--clip="): clip = a.substr(7)
		if a.begins_with("--cycles="): cycles = maxi(1, int(a.substr(9)))
	var lib: AnimationLibrary = load(LIB)
	if not lib.has_animation(clip):
		print("GAMECLIP no clip %s in %s" % [clip, LIB]); quit(1); return
	var src := lib.get_animation(clip)
	var rooted: Node3D = (load(ROOTED) as PackedScene).instantiate()
	get_root().add_child(rooted)
	var rsk: Skeleton3D = rooted.find_children("*", "Skeleton3D", true, false)[0]
	var root: Node3D = (load(PLAIN) as PackedScene).instantiate()
	get_root().add_child(root)
	var skel: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	for ap: Node in root.find_children("*", "AnimationPlayer", true, false):
		ap.get_parent().remove_child(ap); ap.free()
	var rh := rsk.find_bone("mixamorig_Hips")
	var ph := skel.find_bone("mixamorig_Hips")
	print("GAMECLIP hips rest: rooted %s (parent %s), plain %s (parent %d)" % [rsk.get_bone_global_rest(rh).origin,
			rsk.get_bone_name(rsk.get_bone_parent(rh)) if rsk.get_bone_parent(rh) >= 0 else "none",
			skel.get_bone_global_rest(ph).origin, skel.get_bone_parent(ph)])
	# the clip's tracks by bone
	var tracks := []
	for t in src.get_track_count():
		var p := String(src.track_get_path(t))
		var bi := rsk.find_bone(p.get_slice(":", p.get_slice_count(":") - 1))
		if bi >= 0 and src.track_get_type(t) in [Animation.TYPE_ROTATION_3D, Animation.TYPE_POSITION_3D]:
			tracks.append([t, bi, src.track_get_type(t)])
	var n := int(round(src.length * 30.0))
	var anim := Animation.new()
	var path := String(root.get_path_to(skel))
	var rot := {}
	for i in skel.get_bone_count():
		var t := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(t, "%s:%s" % [path, skel.get_bone_name(i)])
		rot[i] = t
	var hp := anim.add_track(Animation.TYPE_POSITION_3D)
	anim.track_set_path(hp, "%s:mixamorig_Hips" % path)
	# where one cycle ends, as a carry for the next (the Root's place and turn at the clip's end)
	_pose(rsk, src, tracks, src.length)
	var hips_end := _global(rsk, rh)
	_pose(rsk, src, tracks, 0.0)
	var carry_step := hips_end * _global(rsk, rh).affine_inverse()
	var carry := Transform3D.IDENTITY
	var total := n * cycles
	for f in total + 1:
		var c := mini(f / n, cycles - 1)
		var lf := f - c * n
		carry = Transform3D.IDENTITY
		for k in c:
			carry = carry_step * carry
		_pose(rsk, src, tracks, lf / 30.0)
		for i in skel.get_bone_count():
			var ri := rsk.find_bone(skel.get_bone_name(i))
			if i == ph:
				continue
			anim.rotation_track_insert_key(rot[i], f / 30.0, rsk.get_bone_pose_rotation(ri) if ri >= 0 else skel.get_bone_rest(i).basis.get_rotation_quaternion())
		var g := carry * _global(rsk, rh)
		anim.rotation_track_insert_key(rot[ph], f / 30.0, g.basis.get_rotation_quaternion())
		anim.position_track_insert_key(hp, f / 30.0, g.origin)
	anim.length = total / 30.0
	var nm := "game_%s" % clip
	var lib2 := AnimationLibrary.new()
	lib2.add_animation(StringName(nm), anim)
	var ap := AnimationPlayer.new()
	ap.name = "AnimationPlayer"
	root.add_child(ap); ap.owner = root
	ap.add_animation_library(&"", lib2)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % nm))
	var h0: Vector3 = anim.position_track_interpolate(hp, 0.0)
	var h1: Vector3 = anim.position_track_interpolate(hp, anim.length)
	print("GAMECLIP %s: %.3f s a cycle (%d frames), %d cycles, %d frames, %d tracks read; hips from %s to %s (%.2f m/s) -> OUT/anim/%s.glb: %s" % [
			clip, src.length, n, cycles, total + 1, tracks.size(), h0, h1, (h1 - h0).length() / maxf(anim.length, 0.001), nm, error_string(err)])
	quit(0 if err == OK else 1)

# the rooted skeleton in the clip's pose at time t
func _pose(sk: Skeleton3D, a: Animation, tracks: Array, t: float) -> void:
	sk.reset_bone_poses()
	for tr: Array in tracks:
		if tr[2] == Animation.TYPE_ROTATION_3D:
			sk.set_bone_pose_rotation(tr[1], a.rotation_track_interpolate(tr[0], t))
		else:
			sk.set_bone_pose_position(tr[1], a.position_track_interpolate(tr[0], t))

# a bone's place in the skeleton from the poses as set (the skeleton's own global poses wait for the next frame)
func _global(sk: Skeleton3D, b: int) -> Transform3D:
	var t := sk.get_bone_pose(b)
	var p := sk.get_bone_parent(b)
	while p >= 0:
		t = sk.get_bone_pose(p) * t
		p = sk.get_bone_parent(p)
	return t
