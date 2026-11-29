extends SceneTree
## The car-life takes (28 Nov 2026: in-car, phone and hijack moves), baked onto the character's skeleton.
## A copy of tools/build_clips.gd pointed at its own folder, so that no existing clip is baked again (the rule for new
## takes): SRC = assets_src/car_clips (not in git: raw Mixamo and Kimodo files), the summary to clips_car.json.
## Run:  godot --headless --path traversal_lab -s res://tools/build_clips_car.gd
## Where each take comes from and its licence: traversal_lab/study/../CAR_CLIP_CREDITS.md (reports/CAR CLIP CREDITS.md).
##
## One thing this copy adds, LAYERED: a seated take made of two. Kimodo has no seat (its "sitting" takes crouch on
## nothing), so for those only the upper body (spine, neck, head, shoulders, arms, hands) is the new take's, and the
## hips and legs are held where his own Entering_Car take ends: seated in a car (the study: "Bone filters on blend
## nodes give upper and lower body layering"; here the layering is done once, at the bake). The hips are turned to
## face straight ahead (+Z) and set over the origin, so that every seated take in a car shares one pose below the waist.

const ClipData := preload("res://traversal/character/clip_data.gd")
const CHARACTER := "res://traversal/character/player_v4.scn"
const SRC := "res://assets_src/car_clips"
const BASE_DIR := "res://traversal/character/clips"     # (the seated base take is read from here)
var OUT := "res://traversal/character/clips"            # (-- --out=<folder>: candidates baked elsewhere, to be looked at first)
var SUMMARY := "res://traversal/character/clips/clips_car.json"
var ONLY := ""                                          # (-- --only=<prefix>: bake only these)
const CUTS := {}
const AUTO_CUT := []
# The part of each take that is used (seconds, from and to); chosen by looking at each take on his body
const TRIMS := {}
const LOOPS := ["CL_Run_Look_Back"]
# name -> [the take whose last frame gives the hips and legs]
const LAYERED := {"CL_Seat": "Entering_Car", "CL_Seat_Idle": "Entering_Car", "CL_Seat_Hotwire": "Entering_Car",
		"CL_Seat_Brace": "Entering_Car", "CL_Seat_Crash": "Entering_Car", "CL_Seat_Hands_Up": "Entering_Car",
		"CL_Seat_Cower": "Entering_Car", "CL_Seat_Disbelief": "Entering_Car", "CL_Seat_Look_Back": "Entering_Car"}
# Every bone from the base, not only below the waist: the plain seated hold (his own Entering_Car's last pose, his hands
# where that take puts them), and the look back (that pose, then turned as LOOK says)
const WHOLE := ["CL_Seat", "CL_Seat_Look_Back"]
# The look back over his right shoulder while reversing: no take was found or made (two Kimodo takes, seeds 1 and 2,
# turned the whole body round on its feet), so the seated pose is turned bone by bone. The study's limits: "the neck
# turns 85 degrees each way, the mid-back 47, the lower back only 15"; its look-at rule: "Share a look across spine,
# neck and head with most of the turn in the neck and almost none in the lower back". The split is mine: lower back
# 8, mid-back 20 + 20, neck 40, head 30 (each under its limit), all to his right (- about up), reached over 0.8 s.
const LOOK := {"mixamorig_Spine": 8.0, "mixamorig_Spine1": 20.0, "mixamorig_Spine2": 20.0, "mixamorig_Neck": 40.0, "mixamorig_Head": 30.0}
const LOOK_IN := 0.8
# Arms from another baked take at one moment, over every frame of this one: getting out of the car by himself with
# his hands up (his own Exiting_Car, the arms of the seated hands-up take at 1.5 s, when they are highest)
const ARMS_FROM := {"CL_Exit_Hands_Up": ["CL_Seat_Hands_Up", 1.5]}
const BASE_SEAT := "Entering_Car"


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


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			OUT = a.substr(6)
			SUMMARY = OUT + "/clips_car.json"
			DirAccess.make_dir_recursive_absolute(OUT)
		elif a.begins_with("--only="):
			ONLY = a.substr(7)
	var ch: Node = (load(CHARACTER) as PackedScene).instantiate()
	var tgt := _skeleton(ch)
	var names := PackedStringArray()
	for i in tgt.get_bone_count():
		names.append(tgt.get_bone_name(i))
	var summary := {}
	for file in DirAccess.get_files_at(SRC):
		if not file.ends_with(".fbx") or not file.begins_with(ONLY):
			continue
		var scene: Node = (load(SRC + "/" + file) as PackedScene).instantiate()
		var src := _skeleton(scene)
		var anim := _player(scene).get_animation(_player(scene).get_animation_list()[0])
		var cd := _bake(file.get_basename(), src, tgt, names, anim)
		if LAYERED.has(file.get_basename()) and WHOLE.has(file.get_basename()):
			_whole(cd, load("%s/%s.res" % [BASE_DIR, LAYERED[file.get_basename()]]), LOOK if file.get_basename() == "CL_Seat_Look_Back" else {})
		elif LAYERED.has(file.get_basename()):
			_layer(cd, load("%s/%s.res" % [BASE_DIR, LAYERED[file.get_basename()]]))
		ResourceSaver.save(cd, "%s/%s.res" % [OUT, file.get_basename()], ResourceSaver.FLAG_COMPRESS)
		summary[file.get_basename()] = {"length": cd.length, "loop": cd.loop, "speed": cd.speed, "travel": [cd.travel.x, cd.travel.z], "phase_offset": cd.phase_offset, "turn_deg": rad_to_deg((cd.get(&"yaw") as PackedFloat32Array)[cd.frames - 1])}
		print("%-24s %5.2f s  travel %5.2f m  speed %4.2f m/s  loop %s  left foot forward at %.2f s  turns %.1f deg" % [file.get_basename(), cd.length, cd.travel.length(), cd.speed, str(cd.loop), cd.phase_offset, rad_to_deg((cd.get(&"yaw") as PackedFloat32Array)[cd.frames - 1])])
		scene.free()
	for n: String in ARMS_FROM:
		if ONLY != "" and not n.begins_with(ONLY):
			continue
		var cd: Resource = load("%s/%s.res" % [OUT, n])
		var src: Resource = load("%s/%s.res" % [OUT, ARMS_FROM[n][0]])
		_arms(cd, src, float(ARMS_FROM[n][1]))
		ResourceSaver.save(cd, "%s/%s.res" % [OUT, n], ResourceSaver.FLAG_COMPRESS)
	var f := FileAccess.open(SUMMARY, FileAccess.WRITE)
	f.store_string(JSON.stringify(summary, "  "))
	quit(0)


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
		s_rest.append(src.get_bone_global_rest(i).basis.orthonormalized())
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


# Below the waist from the last frame of `base` (a seated take), above it from `cd`, as said at the top.
func _layer(cd: Resource, base: Resource) -> void:
	var names: PackedStringArray = cd.get(&"bones")
	var nb := names.size()
	var frames: int = cd.get(&"frames")
	var rot: PackedFloat32Array = cd.get(&"rot")
	var brot: PackedFloat32Array = base.get(&"rot")
	var bf: int = base.get(&"frames") - 1
	var hi := names.find("mixamorig_Hips")
	var bo := (bf * nb + hi) * 4
	var hq := Quaternion(brot[bo], brot[bo + 1], brot[bo + 2], brot[bo + 3])
	var hf := Basis(hq) * Vector3(0.0, 0.0, 1.0)
	var face := Quaternion(Vector3.UP, -atan2(hf.x, hf.z)) * hq
	var bh: PackedVector3Array = base.get(&"hips")
	var hy := bh[bf].y
	for f in frames:
		for b in nb:
			var n := names[b]
			var low := n == "mixamorig_Hips" or n.contains("UpLeg") or n.ends_with("Leg") or n.contains("Foot") or n.contains("Toe")
			if not low:
				continue
			var o := (f * nb + b) * 4
			var q := face if b == hi else Quaternion(brot[(bf * nb + b) * 4], brot[(bf * nb + b) * 4 + 1], brot[(bf * nb + b) * 4 + 2], brot[(bf * nb + b) * 4 + 3])
			rot[o] = q.x
			rot[o + 1] = q.y
			rot[o + 2] = q.z
			rot[o + 3] = q.w
	cd.set(&"rot", rot)
	var hips := PackedVector3Array()
	var yaw := PackedFloat32Array()
	for f in frames:
		hips.append(Vector3(0.0, hy, 0.0))
		yaw.append(0.0)
	cd.set(&"hips", hips)
	cd.set(&"yaw", yaw)
	cd.set(&"travel", Vector3.ZERO)
	cd.set(&"speed", 0.0)
	print("    %s: hips and legs from the last frame of %s (seated, hips %.3f m)" % [cd.get(&"source"), base.get(&"source"), hy])


# Every bone from the last frame of `base`, the hips turned to face ahead (as _layer); `look`: bones turned to his right
# by these degrees, reached over LOOK_IN seconds and held.
func _whole(cd: Resource, base: Resource, look: Dictionary) -> void:
	var names: PackedStringArray = cd.get(&"bones")
	var nb := names.size()
	var frames: int = cd.get(&"frames")
	var brot: PackedFloat32Array = base.get(&"rot")
	var bf: int = base.get(&"frames") - 1
	var rot := PackedFloat32Array()
	rot.resize(frames * nb * 4)
	var hi := names.find("mixamorig_Hips")
	var bo := (bf * nb + hi) * 4
	var hq := Quaternion(brot[bo], brot[bo + 1], brot[bo + 2], brot[bo + 3])
	var hf := Basis(hq) * Vector3(0.0, 0.0, 1.0)
	var face := Quaternion(Vector3.UP, -atan2(hf.x, hf.z)) * hq
	# each looking bone is turned about the model's up, expressed in the bone's own frame: its global turn is needed
	var parents := PackedInt32Array()
	var sk: Skeleton3D = null
	var ch: Node = (load(CHARACTER) as PackedScene).instantiate()
	for c in ch.get_children():
		if c is Skeleton3D:
			sk = c
	for b in nb:
		var p := sk.get_bone_parent(sk.find_bone(names[b]))
		parents.append(names.find(sk.get_bone_name(p)) if p >= 0 else -1)
	for f in frames:
		var u := clampf(f / 30.0 / LOOK_IN, 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		var glob: Array[Quaternion] = []
		glob.resize(nb)
		for b in nb:
			var q := face if b == hi else Quaternion(brot[(bf * nb + b) * 4], brot[(bf * nb + b) * 4 + 1], brot[(bf * nb + b) * 4 + 2], brot[(bf * nb + b) * 4 + 3])
			var pg := glob[parents[b]] if parents[b] >= 0 else Quaternion.IDENTITY
			if look.has(names[b]):
				# a turn about the model's up of this bone: in local terms, pg^-1 * R * pg * q
				var r := Quaternion(Vector3.UP, -deg_to_rad(float(look[names[b]])) * u)
				q = (pg.inverse() * r * pg * q).normalized()
			glob[b] = pg * q
			var o := (f * nb + b) * 4
			rot[o] = q.x
			rot[o + 1] = q.y
			rot[o + 2] = q.z
			rot[o + 3] = q.w
	ch.free()
	cd.set(&"rot", rot)
	var bh: PackedVector3Array = base.get(&"hips")
	var hips := PackedVector3Array()
	var yaw := PackedFloat32Array()
	for f in frames:
		hips.append(Vector3(0.0, bh[bf].y, 0.0))
		yaw.append(0.0)
	cd.set(&"hips", hips)
	cd.set(&"yaw", yaw)
	cd.set(&"travel", Vector3.ZERO)
	cd.set(&"speed", 0.0)
	print("    %s: every bone from the last frame of %s%s" % [cd.get(&"source"), base.get(&"source"), (" turned to look back" if not look.is_empty() else "")])


# The shoulders, arms, hands and fingers of `src` at time `t` over every frame of `cd`.
func _arms(cd: Resource, src: Resource, t: float) -> void:
	var names: PackedStringArray = cd.get(&"bones")
	var nb := names.size()
	var frames: int = cd.get(&"frames")
	var rot: PackedFloat32Array = cd.get(&"rot")
	for b in nb:
		var n := names[b]
		if not (n.contains("Shoulder") or n.contains("Arm") or n.contains("Hand")):
			continue
		var q: Quaternion = src.call(&"rotation_at", b, t)
		for f in frames:
			var o := (f * nb + b) * 4
			rot[o] = q.x
			rot[o + 1] = q.y
			rot[o + 2] = q.z
			rot[o + 3] = q.w
	cd.set(&"rot", rot)
	print("    %s: arms from %s at %.2f s" % [cd.get(&"source"), src.get(&"source"), t])
