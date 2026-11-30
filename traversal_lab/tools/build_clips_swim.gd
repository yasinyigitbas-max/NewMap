extends SceneTree
## The swim takes (30 Nov 2026; Yasin: "swimming animations again based on the study"), baked onto the character's
## skeleton. A copy of tools/build_clips_car.gd pointed at its own folder, so that no existing clip is baked again:
## SRC = assets_src/swim (not in git: Meshy animation-library clips on Meshy's rig of the same v4 body, made with
## tools/traversal/meshy_anim.py; ids in assets/people/meshy/player_v4/anim_tasks.json). Source of the clip names:
## reports/Swimming and footprints study.md, A8. The summary goes to clips_swim.json.
## Run:  godot --headless --path traversal_lab -s res://tools/build_clips_swim.gd   (then tools/build_library.gd)

const ClipData := preload("res://traversal/character/clip_data.gd")
const CHARACTER := "res://traversal/character/player_v4.scn"
const SRC := "res://assets_src/swim"
const OUT := "res://traversal/character/clips"
const SUMMARY := "res://traversal/character/clips/clips_swim.json"
const NAMES := {"player_v4_Swim_Idle": "SW_Tread", "player_v4_Swim_Forward": "SW_Breast", "player_v4_Swimming_To_Edge": "SW_To_Edge"}
const CUTS := {}
const AUTO_CUT := []
const TRIMS := {}
const LOOPS := ["SW_Tread", "SW_Breast"]
# (Meshy names its clip "Swim_Forward"; on the body it is a head-up breaststroke with a frog kick: SW_Breast)


func _initialize() -> void:
	var ch: Node = (load(CHARACTER) as PackedScene).instantiate()
	var tgt := _skeleton(ch)
	var names := PackedStringArray()
	for i in tgt.get_bone_count():
		names.append(tgt.get_bone_name(i))
	var summary := {}
	for file: String in NAMES:
		var scene: Node = (load(SRC + "/" + file + ".glb") as PackedScene).instantiate()
		var src := _skeleton(scene)
		_line_up(src, tgt)
		var ap := _player(scene)
		var anim := ap.get_animation(ap.get_animation_list()[0])
		var n: String = NAMES[file]
		var cd := _bake(n, src, tgt, names, anim)
		ResourceSaver.save(cd, "%s/%s.res" % [OUT, n], ResourceSaver.FLAG_COMPRESS)
		summary[n] = {"source": file, "length": cd.length, "loop": cd.loop, "travel": [cd.travel.x, cd.travel.z]}
		print("%-12s %5.2f s  travel %5.2f m  loop %s  (from %s)" % [n, cd.length, cd.travel.length(), str(cd.loop), file])
		scene.free()
	var f := FileAccess.open(SUMMARY, FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	quit(0)


# Meshy's rest pose is not a T-pose (its arms rest lower; the skeleton is its own rig of the same v4 mesh), and _bake
# applies "how far each bone has turned from its own rest" to the player's T-pose. So first each of Meshy's bones that
# points at one child is given, as its rest, its own rest turned (the shortest way) to point where the player's same
# bone points at rest (as tools/build_npc.gd lays a body's limbs along the player's). Its twist is left as it is.
var _rest_fix := {}
func _line_up(src: Skeleton3D, tgt: Skeleton3D) -> void:
	_rest_fix.clear()
	for i in src.get_bone_count():
		var kids := src.get_bone_children(i)
		var tb := tgt.find_bone(src.get_bone_name(i))
		if kids.size() != 1 or tb < 0:
			continue
		var tk := tgt.find_bone(src.get_bone_name(kids[0]))
		if tk < 0:
			continue
		var now := (src.get_bone_global_rest(kids[0]).origin - src.get_bone_global_rest(i).origin).normalized()
		var want := (tgt.get_bone_global_rest(tk).origin - tgt.get_bone_global_rest(tb).origin).normalized()
		var axis := now.cross(want)
		if axis.length() > 0.0001:
			_rest_fix[i] = Basis(axis.normalized(), now.angle_to(want))


func _skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for c in n.get_children():
		var s := _skeleton(c)
		if s:
			return s
	return null


func _player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var s := _player(c)
		if s:
			return s
	return null


func _bake(name: String, src: Skeleton3D, tgt: Skeleton3D, names: PackedStringArray, anim: Animation) -> Resource:
	var cd: Resource = ClipData.new()
	var fps := 30.0
	var frames := int(round(anim.length * fps)) + 1
	var nb := names.size()
	cd.set(&"fps", fps)
	cd.set(&"frames", frames)
	cd.set(&"bones", names)
	cd.set(&"source", name)
	var rot := PackedFloat32Array()
	rot.resize(frames * nb * 4)
	var hips := PackedVector3Array()
	hips.resize(frames)
	# which source bone drives each target bone, the two rests, and the leg length ratio
	var map := PackedInt32Array()
	for b in nb:
		map.append(src.find_bone(names[b]))
	var s_rest: Array[Basis] = []
	for i in src.get_bone_count():
		s_rest.append(((_rest_fix[i] as Basis) if _rest_fix.has(i) else Basis.IDENTITY) * src.get_bone_global_rest(i).basis.orthonormalized())
	var t_rest: Array[Basis] = []
	for b in nb:
		t_rest.append(tgt.get_bone_global_rest(b).basis.orthonormalized())
	# His T-pose is not a true T-pose in the legs: the thighs splay out (hip joints 0.21 m apart, ankles 0.36 m) and
	# the feet turn out. Every clip is a set of turns FROM a T-pose with the legs straight down and the feet pointing
	# ahead, so on him every clip came out bow-legged, feet apart and toes out (Yasin, 26 Nov: "legs are too spread
	# apart", then "knees are bent outwards", "feet pointing outwards too much"). Here each leg bone's T-pose is
	# first turned so that it points where a true T-pose has it: thigh and shin straight down, foot and toe in the
	# plane that runs fore and aft.
	for side: String in ["Left", "Right"]:
		for part: String in ["UpLeg", "Leg", "Foot", "ToeBase"]:
			var b := tgt.find_bone("mixamorig_%s%s" % [side, part])
			var child := -1
			for k in tgt.get_bone_children(b):
				child = k
			if b < 0 or child < 0:
				continue
			var now := (tgt.get_bone_global_rest(child).origin - tgt.get_bone_global_rest(b).origin).normalized()
			var want := Vector3(0.0, now.y, now.z).normalized()
			if part in ["UpLeg", "Leg"]:
				# straight down, under the hip joint, as a true T-pose has it. (Until 26 Nov the legs were also angled
				# IN, to bring the ankles to "0.08 to 0.10 m apart". That figure was a misreading: the study's notes
				# give it for ELDERLY walkers and list young adults' step width as not found. It put his feet on top
				# of each other when he stood (Yasin: "AT IDLE HIS BOTH FEET LAND ON EACH OTHER"). Taken out: the
				# clips now place the feet themselves.)
				want = Vector3(0.0, -1.0, 0.0)
			var axis := now.cross(want)
			if axis.length() > 0.0001:
				t_rest[b] = Basis(axis.normalized(), now.angle_to(want)) * t_rest[b]
	var s_hips := src.find_bone("mixamorig_Hips")
	var t_hips := tgt.find_bone("mixamorig_Hips")
	var leg := func(s: Skeleton3D) -> float:
		var a := s.get_bone_global_rest(s.find_bone("mixamorig_LeftUpLeg")).origin
		var k := s.get_bone_global_rest(s.find_bone("mixamorig_LeftLeg")).origin
		var f := s.get_bone_global_rest(s.find_bone("mixamorig_LeftFoot")).origin
		return a.distance_to(k) + k.distance_to(f)
	var scale: float = leg.call(tgt) / leg.call(src)
	var s_hips_rest := src.get_bone_global_rest(s_hips).origin
	var t_hips_rest := tgt.get_bone_global_rest(t_hips).origin
	# the source tracks
	var tracks: Array = []
	for t in anim.get_track_count():
		var path := str(anim.track_get_path(t))
		var bone := src.find_bone(path.get_slice(":", 1))
		if bone >= 0:
			tracks.append([t, anim.track_get_type(t), bone])
	var t_global: Array[Basis] = []
	t_global.resize(nb)
	var lf := tgt.find_bone("mixamorig_LeftFoot")
	var foot_fwd := PackedFloat32Array()
	var yaw := PackedFloat32Array()
	for f in frames:
		var time := minf(f / fps, anim.length)
		src.reset_bone_poses()
		for tr: Array in tracks:
			if tr[1] == Animation.TYPE_ROTATION_3D:
				src.set_bone_pose_rotation(tr[2], anim.rotation_track_interpolate(tr[0], time))
			elif tr[1] == Animation.TYPE_POSITION_3D:
				src.set_bone_pose_position(tr[2], anim.position_track_interpolate(tr[0], time))
		# the source skeleton's pose in model space, worked out here (a skeleton outside a running scene does not
		# refresh its own)
		var sg: Array[Transform3D] = []
		sg.resize(src.get_bone_count())
		for i in src.get_bone_count():
			var sp := src.get_bone_parent(i)
			var local := src.get_bone_pose(i)
			sg[i] = (sg[sp] * local) if sp >= 0 else local
		for b in nb:
			var parent := tgt.get_bone_parent(b)
			var pg := t_global[parent] if parent >= 0 else Basis.IDENTITY
			var g := t_rest[b]
			if map[b] >= 0:
				var turned := sg[map[b]].basis.orthonormalized() * s_rest[map[b]].inverse()
				g = turned * t_rest[b]
			elif parent >= 0:
				g = pg * tgt.get_bone_rest(b).basis.orthonormalized()
			t_global[b] = g
			var q := (pg.inverse() * g).get_rotation_quaternion()
			var o := (f * nb + b) * 4
			rot[o] = q.x
			rot[o + 1] = q.y
			rot[o + 2] = q.z
			rot[o + 3] = q.w
		var hp := sg[s_hips].origin
		hips[f] = t_hips_rest + (hp - s_hips_rest) * scale
		# how far the hips have turned since the first frame, counted on through half turns
		var hf := (sg[s_hips].basis.orthonormalized() * s_rest[s_hips].inverse()) * Vector3(0.0, 0.0, 1.0)
		var ang := atan2(hf.x, hf.z)
		if f == 0:
			yaw.append(ang)
		else:
			yaw.append(yaw[f - 1] + wrapf(ang - yaw[f - 1], -PI, PI))
		# how far forward of the hips the left foot is (for lining loops up): from the source skeleton
		var sf := sg[src.find_bone("mixamorig_LeftFoot")].origin
		foot_fwd.append(sf.z - hp.z)
		if name.begins_with("KM") and OS.get_cmdline_user_args().has("--table") and f % 2 == 0:
			var rf := sg[src.find_bone("mixamorig_RightFoot")].origin
			print("    %s %.2f hips z %.2f y %.2f | L fwd %.2f y %.2f | R fwd %.2f y %.2f" % [name.substr(3), time, hp.z, hp.y, sf.z - hp.z, sf.y, rf.z - hp.z, rf.y])
	if name.begins_with("KM"):
		# for cutting a loop out of a generated clip: when each foot is furthest forward, and where the hips are then
		var line := ""
		for f in range(1, frames - 1):
			if foot_fwd[f] > foot_fwd[f - 1] and foot_fwd[f] >= foot_fwd[f + 1] and foot_fwd[f] > 0.05:
				line += "  L %.2f s (hips z %.2f y %.2f)" % [f / fps, hips[f].z, hips[f].y]
		print("    left foot furthest forward at:" + line)
	var cut: Array = CUTS.get(name, [])
	if name in AUTO_CUT:
		# one stride from the middle of the clip: between two moments the left foot is furthest forward
		var peaks: Array[int] = []
		for f in range(2, frames - 2):
			if foot_fwd[f] > foot_fwd[f - 1] and foot_fwd[f] >= foot_fwd[f + 1] and foot_fwd[f] > foot_fwd[f - 2] and foot_fwd[f] > 0.0:
				if peaks.is_empty() or f - peaks[peaks.size() - 1] > 8:
					peaks.append(f)
		var best := -1
		for i in peaks.size() - 1:
			if best < 0 or absf((peaks[i] + peaks[i + 1]) * 0.5 - frames * 0.5) < absf((peaks[best] + peaks[best + 1]) * 0.5 - frames * 0.5):
				best = i
		if best >= 0:
			cut = [peaks[best] / fps, peaks[best + 1] / fps]
			print("    %s: stride cut at %.2f to %.2f s" % [name, cut[0], cut[1]])
	var trim: Array = TRIMS.get(name, [])
	if not trim.is_empty():
		var f0 := int(round(float(trim[0]) * fps))
		var f1 := mini(int(round(float(trim[1]) * fps)), frames - 1)
		rot = rot.slice(f0 * nb * 4, (f1 + 1) * nb * 4)
		hips = hips.slice(f0, f1 + 1)
		yaw = yaw.slice(f0, f1 + 1)
		foot_fwd = foot_fwd.slice(f0, f1 + 1)
		frames = f1 - f0 + 1
		cd.set(&"frames", frames)
	if not cut.is_empty():
		var f0 := int(round(float(cut[0]) * fps))
		var f1 := int(round(float(cut[1]) * fps))
		rot = rot.slice(f0 * nb * 4, (f1 + 1) * nb * 4)
		hips = hips.slice(f0, f1 + 1)
		yaw = yaw.slice(f0, f1 + 1)
		foot_fwd = foot_fwd.slice(f0, f1 + 1)
		frames = f1 - f0 + 1
		cd.set(&"frames", frames)
		# ease the last frames into the first pose, so the loop closes
		var ease := 6
		for b in nb:
			var e := ((frames - 1) * nb + b) * 4
			var gap := Quaternion(rot[e], rot[e + 1], rot[e + 2], rot[e + 3]).inverse() * Quaternion(rot[b * 4], rot[b * 4 + 1], rot[b * 4 + 2], rot[b * 4 + 3])
			for k in range(1, ease + 1):
				var f := frames - 1 - ease + k
				var o := (f * nb + b) * 4
				var q := (Quaternion(rot[o], rot[o + 1], rot[o + 2], rot[o + 3]) * Quaternion.IDENTITY.slerp(gap, float(k) / ease)).normalized()
				rot[o] = q.x
				rot[o + 1] = q.y
				rot[o + 2] = q.z
				rot[o + 3] = q.w
	cd.set(&"rot", rot)
	cd.set(&"hips", hips)
	var y0 := yaw[0]
	for f in frames:
		yaw[f] -= y0
	cd.set(&"yaw", yaw)
	var tv := Vector3(hips[frames - 1].x - hips[0].x, 0.0, hips[frames - 1].z - hips[0].z)
	var is_loop := name in LOOPS or not cut.is_empty()
	cd.set(&"loop", is_loop)
	cd.set(&"travel", tv)
	cd.set(&"speed", tv.length() / maxf(float(frames - 1) / fps, 0.001))
	if is_loop:
		var best := 0
		for f in frames:
			if foot_fwd[f] > foot_fwd[best]:
				best = f
		cd.set(&"phase_offset", 0.0 if not cut.is_empty() else best / fps)
	return cd


