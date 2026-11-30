extends SceneTree
## Exports, for player_v4 and another body, the skinned mesh data and every bone's finished pose (after the fit and
## the arm opening, as the lab has them) at 12 moments of every take of the library: for tools/traversal/arm_body_check.py,
## which measures how deep forearms and hands go into the trunk and thighs. The study's pass bar (Part 2, the setup
## check): "each clip plays with no arm or leg passing through the body".
## Copy to traversal_lab/tests/zz_arm_body.gd; run headless:
##   godot --headless --path traversal_lab -s res://tests/zz_arm_body.gd -- --out=<dir> --body=player_f1 [--open=14]
const BodyFit := preload("res://traversal/npc/body_fit.gd")
const ArmOpen := preload("res://traversal/character/arm_open.gd")
const N := 12
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	var out := "."; var body := "player_f1"; var open_her := 14.0; var clear := "--clear" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="): out = arg.trim_prefix("--out=")
		if arg.begins_with("--body="): body = arg.trim_prefix("--body=")
		if arg.begins_with("--open="): open_her = float(arg.trim_prefix("--open="))
	var lib: AnimationLibrary = load("res://traversal/character/library.res")
	var names := lib.get_animation_list()
	var figs := []
	for who in 2:
		var path := "res://traversal/character/player_v4_rooted.scn" if who == 0 else "res://traversal/npc/%s.scn" % body
		var m: Node3D = (load(path) as PackedScene).instantiate()
		root.add_child(m)
		var sk: Skeleton3D = m.get_node("Skeleton3D")
		var ap := AnimationPlayer.new(); m.add_child(ap); ap.add_animation_library("", lib)
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		if who == 1:
			var fit: SkeletonModifier3D = BodyFit.new(); sk.add_child(fit); fit.call(&"bind", sk)
		var arms: SkeletonModifier3D = ArmOpen.new(); arms.set(&"open_deg", 9.0 if who == 0 else open_her); sk.add_child(arms)
		if who == 1 and clear and ClassDB.class_exists(&"TravBodyClear"):
			var bc: SkeletonModifier3D = ClassDB.instantiate(&"TravBodyClear"); sk.add_child(bc); bc.call(&"bind", sk)
		var done: Array = [[]]
		# (the finished pose is read when the skeleton has run its modifiers: Godot drops their result after that)
		sk.skeleton_updated.connect(func() -> void:
			var a: Array = []
			for i in sk.get_bone_count(): a.append(sk.get_bone_global_pose(i))
			done[0] = a)
		figs.append([m, sk, ap, done])
		# the mesh
		var mi: MeshInstance3D = null
		for c in sk.get_children():
			if c is MeshInstance3D: mi = c
		var f := FileAccess.open("%s/mesh_%d.bin" % [out, who], FileAccess.WRITE)
		var arr := mi.mesh.surface_get_arrays(0)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var nr: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var bo: PackedInt32Array = arr[Mesh.ARRAY_BONES]
		var we: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
		f.store_32(v.size()); f.store_32(bo.size() / v.size()); f.store_32(mi.skin.get_bind_count()); f.store_32(sk.get_bone_count())
		for p in v: f.store_float(p.x); f.store_float(p.y); f.store_float(p.z)
		for p in nr: f.store_float(p.x); f.store_float(p.y); f.store_float(p.z)
		for b in bo: f.store_32(b)
		for w in we: f.store_float(w)
		for k in mi.skin.get_bind_count():
			var bb := mi.skin.get_bind_bone(k)
			if bb < 0: bb = sk.find_bone(mi.skin.get_bind_name(k))
			f.store_32(bb)
			var t := mi.skin.get_bind_pose(k)
			for c in 4:
				var col: Vector3 = t.basis[c] if c < 3 else t.origin
				f.store_float(col.x); f.store_float(col.y); f.store_float(col.z)
		var names_f := FileAccess.open("%s/bones_%d.txt" % [out, who], FileAccess.WRITE)
		for i in sk.get_bone_count(): names_f.store_line(sk.get_bone_name(i))
	var pf := [FileAccess.open("%s/poses_0.bin" % out, FileAccess.WRITE), FileAccess.open("%s/poses_1.bin" % out, FileAccess.WRITE)]
	var cl := FileAccess.open("%s/clips.txt" % out, FileAccess.WRITE)
	for c in names:
		if c == "RESET": continue
		cl.store_line(c)
		var a := lib.get_animation(c)
		for k in N:
			for fg in figs:
				(fg[2] as AnimationPlayer).play(c); (fg[2] as AnimationPlayer).seek(a.length * (k + 0.5) / N, true); (fg[2] as AnimationPlayer).advance(0.0)
			for fg in figs:
				fg[3][0] = []
			while (figs[0][3][0] as Array).is_empty() or (figs[1][3][0] as Array).is_empty():
				await process_frame   # (the skeleton runs its modifiers and says so at its next update)
			for who in 2:
				var sk: Skeleton3D = figs[who][1]
				var fin: Array = figs[who][3][0]
				for i in sk.get_bone_count():
					var t: Transform3D = fin[i]
					for col in 4:
						var x: Vector3 = t.basis[col] if col < 3 else t.origin
						pf[who].store_float(x.x); pf[who].store_float(x.y); pf[who].store_float(x.z)
	print("exported ", names.size() - 1, " clips")
	quit()
