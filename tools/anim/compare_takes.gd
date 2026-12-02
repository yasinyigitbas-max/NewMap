extends SceneTree
## Two takes of the same move side by side, in numbers (phase 0: what Cascadeur did to the walk):
##   godot --headless --path . -s res://tools/anim/compare_takes.gd -- --a=walk_casc_noap --b=walk_casc_ap
## Reads OUT/anim/<a>.glb and <b>.glb, poses both at every frame (30 a second) and prints, per joint, how far apart they
## are (largest and average, cm), and for each take its planted feet's drift: the furthest the ball of a foot moves over
## the floor while it is down (the study's bar: under 2 cm), and the lowest a foot gets (under 0 = into the floor).
## A foot counts as down while its ball is on the floor (within 1.2 cm of the lowest it gets) and moving under 0.3 m/s
## (a foot leaving the floor after push-off, already rising and travelling, is not planted).
const JOINTS := ["mixamorig_Hips", "mixamorig_Head", "mixamorig_LeftFoot", "mixamorig_RightFoot", "mixamorig_LeftToeBase",
		"mixamorig_RightToeBase", "mixamorig_LeftHand", "mixamorig_RightHand", "mixamorig_LeftLeg", "mixamorig_RightLeg"]

func _initialize() -> void:
	var a_name := ""
	var b_name := ""
	for s in OS.get_cmdline_user_args():
		if s.begins_with("--a="): a_name = s.substr(4)
		if s.begins_with("--b="): b_name = s.substr(4)
	var A := _load(a_name)
	var B := _load(b_name) if b_name != "" else {}
	if A.is_empty(): quit(1); return
	var n: int = A.frames
	if not B.is_empty(): n = mini(n, B.frames)
	var pa := {}
	var pb := {}
	for j in JOINTS:
		pa[j] = []; pb[j] = []
	for f in n:
		_sample(A, f, pa)
		if not B.is_empty(): _sample(B, f, pb)
	print("COMPARE %s: %d frames" % [a_name, A.frames] + ("" if B.is_empty() else ", %s: %d frames" % [b_name, B.frames]))
	if not B.is_empty():
		for j in JOINTS:
			var most := 0.0
			var sum := 0.0
			for f in n:
				var d: float = (pa[j][f] as Vector3).distance_to(pb[j][f])
				most = maxf(most, d); sum += d
			print("COMPARE %-24s apart: largest %.1f cm, average %.1f cm" % [j.trim_prefix("mixamorig_"), most * 100.0, sum / n * 100.0])
	_feet(a_name, pa, n)
	if not B.is_empty(): _feet(b_name, pb, n)
	_joints(a_name, A, n)
	if not B.is_empty(): _joints(b_name, B, n)
	_smooth(a_name, pa, n)
	if not B.is_empty(): _smooth(b_name, pb, n)
	_gait(a_name, pa, n)
	if not B.is_empty(): _gait(b_name, pb, n)
	quit(0)

# THE GAIT (the run's bars too): the hips' top speed (over a third of a second), the steps (a foot coming down), the
# steps a minute while moving, the share of frames with both feet off the floor (a run has a flight phase, a walk
# none) and the hips' rise and fall while at speed (study: walk 2.7-4.8 cm, run 8-9.5).
func _gait(name: String, p: Dictionary, n: int) -> void:
	var hips: Array = p["mixamorig_Hips"]
	var top := 0.0
	for f in range(10, n):
		top = maxf(top, Vector2((hips[f] as Vector3).x - (hips[f - 10] as Vector3).x, (hips[f] as Vector3).z - (hips[f - 10] as Vector3).z).length() * 3.0)
	var lows := {}
	var downs := {}
	var lands: Array = []
	for side in ["Left", "Right"]:
		var ball: Array = p["mixamorig_%sToeBase" % side]
		var ank: Array = p["mixamorig_%sFoot" % side]
		var low := INF
		for v: Vector3 in ball: low = minf(low, v.y)
		var low_a := INF
		for v: Vector3 in ank: low_a = minf(low_a, v.y)
		var d: Array = []
		for f in n:
			# on the floor: the ball or the heel end of the foot (the ankle) near its lowest
			d.append((ball[f] as Vector3).y < low + 0.03 or (ank[f] as Vector3).y < low_a + 0.03)
		downs[side] = d
		var last := -100
		for f in range(1, n):
			# (the same foot touching again within a quarter second is one landing: heel then ball, not a new step)
			if d[f] and not d[f - 1]:
				if f - last >= 8: lands.append(f)
				last = f
	lands.sort()
	if OS.get_cmdline_user_args().has("--lands"): print("COMPARE %s feet come down at frames %s" % [name, str(lands)])
	var moving := 0
	var flight := 0
	for f in n:
		var v := 0.0 if f == 0 else Vector2((hips[f] as Vector3).x - (hips[f - 1] as Vector3).x, (hips[f] as Vector3).z - (hips[f - 1] as Vector3).z).length() * 30.0
		if v > 0.5 * top:
			moving += 1
			if not downs["Left"][f] and not downs["Right"][f]: flight += 1
	var cad := 0.0
	if lands.size() >= 3:
		var mid: Array = lands.slice(1, lands.size() - 1)
		if mid.size() >= 2: cad = 60.0 * 30.0 * (mid.size() - 1) / float((mid[mid.size() - 1] as int) - (mid[0] as int))
	var ymin := INF
	var ymax := -INF
	for f in n:
		var v := 0.0 if f == 0 else Vector2((hips[f] as Vector3).x - (hips[f - 1] as Vector3).x, (hips[f] as Vector3).z - (hips[f - 1] as Vector3).z).length() * 30.0
		if v > 0.8 * top:
			ymin = minf(ymin, (hips[f] as Vector3).y); ymax = maxf(ymax, (hips[f] as Vector3).y)
	print("COMPARE %s gait: top speed %.2f m/s (walk 1.27-1.46, run 2.5-4.5), %d steps, %.0f steps a minute between them, both feet off the floor %d of %d moving frames (walk none, run yes), hips rise and fall at speed %.1f cm (walk 2.7-4.8, run 8-9.5)" % [
			name, top, lands.size(), cad, flight, moving, (ymax - ymin) * 100.0])

# SMOOTHNESS (Yasin, 2 Dec: "both clips are jaggy"): a jag is a sudden change in how a joint is speeding up or slowing
# down. Per joint: the largest jolt (change of acceleration from one frame to the next, m/s^3, at 30 frames a second),
# and how many frames jolt more than 3 times the joint's own typical (median) jolt.
func _smooth(name: String, p: Dictionary, n: int) -> void:
	var line := ""
	for j in ["mixamorig_Hips", "mixamorig_Head", "mixamorig_LeftHand", "mixamorig_LeftFoot", "mixamorig_LeftLeg"]:
		var pts: Array = p[j]
		var jolts: Array = []
		for f in range(3, n):
			var a1: Vector3 = (pts[f] as Vector3) - 2.0 * (pts[f - 1] as Vector3) + (pts[f - 2] as Vector3)
			var a0: Vector3 = (pts[f - 1] as Vector3) - 2.0 * (pts[f - 2] as Vector3) + (pts[f - 3] as Vector3)
			jolts.append((a1 - a0).length() * 27000.0)    # (per frame^3 -> per second^3 at 30 fps)
		var most: float = jolts.max()
		var at := jolts.find(most) + 3
		var s := jolts.duplicate(); s.sort()
		var med: float = s[s.size() / 2]
		var spikes := 0
		for x: float in jolts: if x > 3.0 * maxf(med, 1.0): spikes += 1
		line += " | %s largest %.0f (f%d), %d spikes" % [j.trim_prefix("mixamorig_"), most, at, spikes]
	print("COMPARE %s jolts (m/s^3):%s" % [name, line])

# Knee bend and the hip's swing forward / back (the thigh against straight down, in the side view), over the take.
func _joints(name: String, T: Dictionary, n: int) -> void:
	for side in ["Left", "Right"]:
		var up := []; var kn := []; var an := []
		for f in n:
			var d := {"mixamorig_%sUpLeg" % side: [], "mixamorig_%sLeg" % side: [], "mixamorig_%sFoot" % side: []}
			_sample_names(T, f, d)
			up.append(d["mixamorig_%sUpLeg" % side][0]); kn.append(d["mixamorig_%sLeg" % side][0]); an.append(d["mixamorig_%sFoot" % side][0])
		var kmin := INF; var kmax := -INF; var hf := -INF; var hb := INF
		for f in n:
			var th: Vector3 = ((kn[f] as Vector3) - (up[f] as Vector3)).normalized()
			var sh: Vector3 = ((an[f] as Vector3) - (kn[f] as Vector3)).normalized()
			var k := rad_to_deg(th.angle_to(sh))
			kmin = minf(kmin, k); kmax = maxf(kmax, k)
			var h := rad_to_deg(atan2(th.z, -th.y))
			hf = maxf(hf, h); hb = minf(hb, h)
		print("COMPARE %s %s leg: knee %.0f..%.0f deg (study: 60 in swing), thigh %.0f forward, %.0f back (study: hip 25, 10)" % [name, side, kmin, kmax, hf, -hb])

func _sample_names(T: Dictionary, f: int, into: Dictionary) -> void:
	var anim: Animation = T.anim
	var skel: Skeleton3D = T.skel
	var t := f / 30.0
	var glob := {}
	for i in skel.get_bone_count():
		var nm := skel.get_bone_name(i)
		var rest := skel.get_bone_rest(i)
		var b := rest.basis
		var o := rest.origin
		if T.rot.has(nm): b = Basis(anim.rotation_track_interpolate(T.rot[nm], t)).scaled(rest.basis.get_scale())
		if T.pos.has(nm): o = anim.position_track_interpolate(T.pos[nm], t)
		var pa := skel.get_bone_parent(i)
		glob[i] = Transform3D(b, o) if pa < 0 else (glob[pa] as Transform3D) * Transform3D(b, o)
	for j in into:
		(into[j] as Array).append(skel.global_transform * (glob[_bone(skel, j)] as Transform3D).origin)

func _load(name: String) -> Dictionary:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % name), state) != OK:
		print("COMPARE cannot read OUT/anim/%s.glb" % name); return {}
	var scene: Node3D = doc.generate_scene(state)
	get_root().add_child(scene)
	var ap: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
	var nm: StringName = ap.get_animation_list()[0]
	var anim := ap.get_animation(nm)
	# (the poses are read from the animation's own tracks, bone by bone down the skeleton: an AnimationPlayer seeking
	# with no window and no frames running left the skeleton where it was, and every take read as standing still)
	var rot := {}
	var pos := {}
	for t in anim.get_track_count():
		var path := String(anim.track_get_path(t))
		var bone := path.get_slice(":", path.get_slice_count(":") - 1)
		if skel.find_bone(bone) < 0: continue
		if anim.track_get_type(t) == Animation.TYPE_ROTATION_3D: rot[bone] = t
		elif anim.track_get_type(t) == Animation.TYPE_POSITION_3D: pos[bone] = t
	return {"anim": anim, "skel": skel, "rot": rot, "pos": pos, "frames": int(round(anim.length * 30.0)) + 1}

func _sample(T: Dictionary, f: int, into: Dictionary) -> void:
	var anim: Animation = T.anim
	var skel: Skeleton3D = T.skel
	var t := f / 30.0
	var glob := {}
	for i in skel.get_bone_count():
		var n := skel.get_bone_name(i)
		var rest := skel.get_bone_rest(i)
		var b := rest.basis
		var o := rest.origin
		if T.rot.has(n): b = Basis(anim.rotation_track_interpolate(T.rot[n], t)).scaled(rest.basis.get_scale())
		if T.pos.has(n): o = anim.position_track_interpolate(T.pos[n], t)
		var local := Transform3D(b, o)
		var p := skel.get_bone_parent(i)
		glob[i] = local if p < 0 else (glob[p] as Transform3D) * local
	for j in JOINTS:
		(into[j] as Array).append(skel.global_transform * (glob[_bone(skel, j)] as Transform3D).origin)

func _feet(name: String, p: Dictionary, n: int) -> void:
	for side in ["Left", "Right"]:
		var ball: Array = p["mixamorig_%sToeBase" % side]
		var low := INF
		for v: Vector3 in ball: low = minf(low, v.y)
		var drift := 0.0
		var start := Vector3.INF
		var downs := 0
		var from := 0
		var this := 0.0
		for f in n + 1:
			var v: Vector3 = ball[mini(f, n - 1)]
			# down: the ball on the floor (within 1.2 cm of its lowest) and not travelling (under 0.3 m/s): a foot
			# skimming the floor just before it lands, or leaving it after push-off, is in the air, not planted
			var speed := 0.0 if f == 0 or f >= n else Vector2(v.x - (ball[f - 1] as Vector3).x, v.z - (ball[f - 1] as Vector3).z).length() * 30.0
			if f < n and v.y < low + 0.012 and speed < 0.3:
				if start == Vector3.INF:
					start = v; downs += 1; from = f; this = 0.0
				this = maxf(this, Vector2(v.x - start.x, v.z - start.z).length())
				drift = maxf(drift, this)
			else:
				if start != Vector3.INF and this > 0.02:
					print("COMPARE %s %s foot down frames %d-%d drifts %.1f cm" % [name, side, from, f - 1, this * 100.0])
				start = Vector3.INF
		print("COMPARE %s %s foot: down %d times, its ball drifts at most %.1f cm while down (study: under 2), lowest %.1f cm" % [name, side, downs, drift * 100.0, low * 100.0])

# The same joint on another skeleton (2 Dec: Cascadeur's own character, Cascy, against ours): our Mixamo names are
# the keys; a skeleton without them is read through this map.
const CASCY := {"mixamorig_Hips": "pelvis", "mixamorig_Head": "head", "mixamorig_LeftFoot": "foot_l", "mixamorig_RightFoot": "foot_r",
		"mixamorig_LeftToeBase": "toe_l", "mixamorig_RightToeBase": "toe_r", "mixamorig_LeftHand": "hand_l", "mixamorig_RightHand": "hand_r",
		"mixamorig_LeftLeg": "calf_l", "mixamorig_RightLeg": "calf_r", "mixamorig_LeftUpLeg": "thigh_l", "mixamorig_RightUpLeg": "thigh_r"}

func _bone(skel: Skeleton3D, j: String) -> int:
	var i := skel.find_bone(j)
	return i if i >= 0 else skel.find_bone(CASCY.get(j, j))
