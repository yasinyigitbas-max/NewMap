extends SceneTree
## What the new people's bodies cost a frame (29 Nov, reports/NPC BODY COST.md), headless:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/bench_trav_cost.gd -- [--near=18] [--secs=40] [--hash] [--far=N]
## The same street scene as test_trav_people.gd (the real streets over a flat floor, the player among the people), with
## up to --near new bodies round him, seen from his own follow camera (CityPlayer's), as in the game. After a 10 s settle it sums
## the native per-system timers (perf_marks.h: trav_body, trav_mods, tb_stairs, ...) over --secs seconds and prints
## them a frame, and per body a frame (bodies = new bodies shown, the player's own body is not one: he is a CityPlayer).
## --hash: one line a second with a hash of every shown body's place and every bone's finished pose, for proving that a
## change left the movement as it was (two runs of the same tree print the same lines; the crowd's clock is the physics
## step's here, crowd meta "trav_fixed_clock").
## --far=N: N of the people are kept 15 to 22 m from the camera (the camera is lifted back), to see the far tier.
var crowd: Node3D
var player: Node3D
var cam: Camera3D
var stream: Object
var t := 0.0
var step := 0
var spot := Vector3.ZERO
var near_n := 18
var secs := 40.0
var do_hash := false
var back := -1.0      # (--back=N: this camera, N m behind him, is made the current one; else his own follow camera is, as in the game)
var sums := {}
var frames := 0
var body_frames := 0
var hash_lines := 0
var t_hash := 0.0
var walk_dir := Vector3(1, 0, 0)
var usec0 := 0
var fitted_frames := 0
var copy_frames := 0
var dist_sum := 0.0
var fp_of := {}
var pose_h := 0
var hooked := {}
var crowd_full_pose := false      # (--full-pose: every body's pose every tick, as before 29 Nov: crowd meta trav_full_pose)
var exp_nomods := false      # (--exp-nomods: an experiment only, the skeleton modifiers stopped, the AnimationTree running)
var exp_nopose := false      # (--exp-nopose: an experiment only, what the pose costs: every body's AnimationTree and skeleton modifiers stopped)
var stopped := {}
var exp_noped := false      # (--exp-noped: an experiment only, the old figures' animation players under the new bodies stopped)
var do_acts := false      # (--acts: every 2 s the nearest walker without an act within 15 m waves for 4 s: the pose copy at work)
var acts_t := 0.0
var acts_n := 0
var old_full := false      # (--old-full: the old figures' animation players never paused: crowd meta trav_old_full)
var do_feet := false      # (--feet: the lower foot's height over his ground at each finished pose, by distance band)
var feet_st := {}
var feet_hooked := {}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--near="): near_n = int(a.substr(7))
		elif a.begins_with("--secs="): secs = float(a.substr(7))
		elif a == "--hash": do_hash = true
		elif a == "--exp-nopose": exp_nopose = true
		elif a == "--exp-nomods": exp_nomods = true
		elif a == "--full-pose": crowd_full_pose = true
		elif a == "--feet": do_feet = true
		elif a == "--exp-noped": exp_noped = true
		elif a == "--acts": do_acts = true
		elif a == "--old-full": old_full = true
		elif a.begins_with("--back="): back = float(a.substr(7))
	if not ClassDB.class_exists(&"CityCrowd") or not ClassDB.class_exists(&"TravBody"):
		print("BENCH ERROR the native module is not built with the traversal classes"); quit(1); return
	stream = ClassDB.instantiate(&"CityStream")      # (only for perf_take: never in the tree)
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 400); crowd.set(&"hour", 12.5); crowd.set(&"near_max", near_n)
	crowd.set_meta(&"trav_fixed_clock", true)
	if crowd_full_pose: crowd.set_meta(&"trav_full_pose", true)
	if old_full: crowd.set_meta(&"trav_old_full", true)
	root.add_child(crowd)
	cam = Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true

func _bodies() -> Array:
	var l := []
	for c in crowd.get_children():
		if String(c.name).begins_with("TravNpc") and (c as Node3D).visible: l.append(c)
	return l

func _skel(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var s := _skel(c)
		if s: return s
	return null

# the finished pose of a skeleton, read when it is finished (its modifiers' work is undone after this signal)
func _on_skel(sk: Skeleton3D, who: String) -> void:
	var buf := PackedFloat32Array()
	var g := sk.global_transform
	for v in [g.origin, g.basis.x, g.basis.y, g.basis.z]: buf.append_array([v.x, v.y, v.z])
	for i in sk.get_bone_count():
		var p := sk.get_bone_global_pose(i)
		for v in [p.origin, p.basis.x, p.basis.y, p.basis.z]: buf.append_array([v.x, v.y, v.z])
	pose_h = hash([pose_h, who, Engine.get_physics_frames(), buf.to_byte_array()])

func _on_feet(sk: Skeleton3D, b: Node3D) -> void:
	if step != 2: return
	var l := sk.find_bone("mixamorig_LeftToeBase"); var r := sk.find_bone("mixamorig_RightToeBase")
	if l < 0 or r < 0: return
	var y := minf(sk.to_global(sk.get_bone_global_pose(l).origin).y, sk.to_global(sk.get_bone_global_pose(r).origin).y) - b.global_position.y
	var d := b.global_position.distance_to(root.get_viewport().get_camera_3d().global_position)
	var band := "0-10" if d < 10.0 else ("10-12" if d < 12.0 else ("12-22" if d < 22.0 else "22+"))
	var st: Array = feet_st.get(band, [0, 0.0, 0.0, 99.0, -99.0])
	st[0] += 1; st[1] += y; st[2] += y * y; st[3] = minf(st[3], y); st[4] = maxf(st[4], y)
	feet_st[band] = st

func _hash_now() -> int:
	for b: Node3D in _bodies():
		if hooked.has(b): continue
		var sk := _skel(b)
		if sk: sk.skeleton_updated.connect(_on_skel.bind(sk, String(b.name))); hooked[b] = true
	var h := pose_h
	var l := _bodies()
	l.sort_custom(func(a, b): return String(a.name) < String(b.name))
	for b: Node3D in l:
		var g := b.global_transform
		h = hash([h, String(b.name), g])
	return h

func _physics_process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	match step:
		0:
			if t < 6.0: return false
			for p: Dictionary in crowd.call(&"people_near", Vector3(0, 0, -620), 200.0):
				if int(p.mode) == 0 and int(p.state) == 0 and float(p.speed) > 0.9:
					spot = p.at; break
			if spot == Vector3.ZERO: print("BENCH ERROR no walker on a pavement within 200 m of the centre"); quit(1); return false
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(800, 2, 800); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			player = ClassDB.instantiate(&"CityPlayer"); player.position = spot + Vector3(1.5, 0.05, 0); root.add_child(player)
			crowd.call(&"set_player", player)
			crowd.call(&"set_trav_people", true)
			step = 1
		1:
			_cam_follow()
			if t < 16.0: return false
			stream.call(&"perf_take")      # (what came before the count)
			usec0 = Time.get_ticks_usec()
			print("BENCH_START")
			step = 2
		2:
			if do_acts:
				acts_t += delta
				if acts_t >= 2.0:
					acts_t = 0.0
					var best := -1; var bd := 15.0
					for p: Dictionary in crowd.call(&"people_near", player.global_position, 15.0):
						var dd: float = (p.at as Vector3).distance_to(player.global_position)
						if int(p.act) == 0 and int(p.mode) == 0 and dd < bd: best = int(p.id); bd = dd
					if best >= 0 and bool(crowd.call(&"set_act", best, 9, 4.0)): acts_n += 1
			_cam_follow()
			if exp_nopose or exp_nomods:
				for b: Node3D in _bodies():
					if stopped.has(b): continue
					stopped[b] = true
					if exp_nopose:
						for n in b.find_children("*", "AnimationMixer", true, false): (n as AnimationMixer).callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
					for n in b.find_children("*", "Skeleton3D", true, false): (n as Skeleton3D).modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
			if exp_noped and frames == 0:
				for n in crowd.find_children("*", "AnimationPlayer", true, false):
					if not String(n.get_path()).contains("TravNpc"): (n as AnimationMixer).callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			if exp_nomods:
				for b: Node3D in _bodies():
					if not hooked.has(b): hooked[b] = b.find_children("*", "SkeletonModifier3D", true, false)
					for m: SkeletonModifier3D in hooked[b]: m.active = false
			var d: Dictionary = stream.call(&"perf_take")
			for k in d: sums[k] = sums.get(k, 0.0) + float(d[k])
			frames += 1
			for b: Node3D in _bodies():
				body_frames += 1
				if b.process_mode == Node.PROCESS_MODE_DISABLED: copy_frames += 1      # (the pose copy: trav_mirror)
				dist_sum += b.global_position.distance_to(root.get_viewport().get_camera_3d().global_position)
				if not fp_of.has(b): fp_of[b] = b.find_child("FootPlace", true, false)
				var fp: Node = fp_of[b]
				if fp and fp.active: fitted_frames += 1
			if do_feet:
				for b: Node3D in _bodies():
					if feet_hooked.has(b): continue
					var sk := _skel(b)
					if sk: sk.skeleton_updated.connect(_on_feet.bind(sk, b)); feet_hooked[b] = true
			if do_hash:
				_hash_now()
				t_hash += delta
				if t_hash >= 1.0:
					t_hash = 0.0; hash_lines += 1
					print("BENCH_HASH %d %d bodies=%d" % [hash_lines, _hash_now(), _bodies().size()])
			if t < 16.0 + secs: return false
			if OS.get_cmdline_user_args().has("--dbg"):
				for b: Node3D in _bodies():
					var fp: Node = fp_of.get(b)
					print("DBG %s d=%.1f fp=%s active=%s" % [b.name, b.global_position.distance_to(root.get_viewport().get_camera_3d().global_position), fp, fp.active if fp else null])
			_report(); step = 99; quit(0)
	return false

# with --back: this camera N m behind him and over him, looking at him
func _cam_follow() -> void:
	if player == null or back < 0.0: return
	if not cam.current: cam.make_current()
	var p := player.global_position
	cam.global_position = p + Vector3(-back, 1.8 + back * 0.2, 0)
	cam.look_at(p + Vector3(0, 1.2, 0))

func _report() -> void:
	var wall := (Time.get_ticks_usec() - usec0) / 1000.0
	var per_frame_bodies := float(body_frames) / maxf(frames, 1)
	print("BENCH frames=%d bodies_avg=%.2f near_max=%d wall_ms_per_frame=%.3f" % [frames, per_frame_bodies, near_n, wall / maxf(frames, 1)])
	if do_acts: print("BENCH acts given: %d" % acts_n)
	print("BENCH bodies with the feet and hands fitted (FootPlace active): %.2f a frame; mean distance from the camera %.1f m; in the pose copy (an act of the old figure's) %.2f a frame" % [float(fitted_frames) / maxf(frames, 1), dist_sum / maxf(body_frames, 1), float(copy_frames) / maxf(frames, 1)])
	for band in ["0-10", "10-12", "12-22", "22+"]:
		if feet_st.has(band):
			var st: Array = feet_st[band]
			var m: float = st[1] / st[0]
			print("BENCH_FEET %-6s poses=%d lower toe over the body's ground: mean %.4f sd %.4f min %.4f max %.4f m" % [band, st[0], m, sqrt(maxf(st[2] / st[0] - m * m, 0.0)), st[3], st[4]])
	var keys := sums.keys(); keys.sort_custom(func(a, b): return sums[a] > sums[b])
	for k in keys:
		var f: float = sums[k] / maxf(frames, 1)
		print("BENCH_MARK %-14s %8.4f ms/frame %8.4f ms/body" % [k, f, f / maxf(per_frame_bodies, 0.001)])
