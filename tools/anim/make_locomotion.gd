extends SceneTree
## THE MOVEMENT REMADE, phase 0 (Yasin, 2 Dec 2026: "lets start from scratch"; the plan: one matching set of moves made
## in Cascadeur, the key poses written to the study's numbers, Cascadeur's AutoPhysics and inbetweening on top).
## This writes the walk on his own skeleton (res://traversal/character/player_v4.scn) as a glTF Cascadeur imports.
##
## How the body moves (every number from reports/Hybrid character traversal study.md through traversal_lab/study/
## bars.json unless marked "NOT in the study"):
##   - one clock, the stride phase: 0 = left heel down, 0.5 = right heel down; it runs at 1 / stride time.
##   - a foot on the ground never moves: it is put down at a spot and held there, rolling heel -> flat -> ball (so a
##     planted foot cannot slide); a foot in the air travels from where it left to where it will land.
##   - the pelvis goes forward at the speed, rises and falls, sways over the foot it stands on, turns, drops and tilts
##     by the study's ranges; the legs reach from the hips to the feet (two-bone IK, knees ahead).
##   - the trunk turns against the pelvis, the head looks ahead, each arm swings forward with the opposite leg.
##   godot --headless --path . -s res://tools/anim/make_locomotion.gd -- [--take=walk] [--secs=4]
## Writes OUT/anim/<take>.glb and prints the study's walk numbers measured on what it wrote.
const SRC := "res://traversal/character/player_v4.scn"
const FPS := 30.0
const AHEAD := Vector3(0, 0, 1)    # he faces +Z (his toes are ahead of his ankles)

# The walk (the study: speed 1.27-1.46 m/s, 115-120 steps a minute, stride 1.5-1.7 m). A stride of 31 frames (30 fps)
# makes the loop whole: 1.0333 s = 116.1 steps a minute; at a 1.50 m stride that is 1.452 m/s.
const WALK := {
	"stride_t": 31.0 / 30.0, "stride": 1.50,
	"stance": 0.60,            # each foot's share on the ground (study 60 / 62 %)
	"bob": 0.045,              # rise and fall at the hips, total (study 2.7-4.8 cm)
	"sway": 0.050,             # side to side at the hips, total (study 3.9-7.0 cm)
	"turn": 12.0, "drop": 8.5, "tilt": 3.0,   # pelvis ranges, total, degrees (study 12, 8.5, 3)
	"width": 0.09,             # ankles apart sideways (study 0.08-0.10 m)
	"heel_up": 10.0,           # foot pitched toes-up at heel strike, deg (NOT in the study: shapes ankle_up 10)
	"toe_off": 60.0,           # foot pitched toes-down at toe-off, deg (study: big toe bent 35+ at push-off)
	"flat_at": 0.13, "heel_rise": 0.40,       # share of the stance: foot flat / heel lifts (NOT in the study)
	"hip_peak": 25.0, "knee_peak": 60.0,       # swing peaks (study: hip 25 forward, knee 60)
	"swing_up": 8.0,           # the foot in the air: toes up against the shin, deg (NOT in the study: toe clearance)
	"lift_off": 0.05,          # the ankle rises this much over its push-off height early in the swing, m (NOT in the study)
	"low": 0.025,              # hips this much under standing height on average, m (NOT in the study)
	"back": 0.10,              # the ankle this far behind the pelvis at mid-stance, m (NOT in the study)
	"lean": 3.0,               # trunk forward, deg (NOT in the study)
	"arm": 15.0, "elbow": 15.0,               # arm swing each way and elbow bend, deg (NOT in the study)
	"stand_w": 0.10,           # standing: ankles this far each side of the middle, m (NOT in the study)
	"stand_low": 0.012,        # standing: hips this much under the rest pose, m (NOT in the study)
	"stand_hips_z": 0.02,      # standing: hips this far ahead of the ankles, m (NOT in the study)
	"stand_elbow": 12.0,       # standing: elbows bent, deg (NOT in the study)
}

# The run, for ONE pose in the middle of a run (Yasin, 2 Dec: "first try a shorter run, then add the pose"; the AI ran
# 12 m from two standing poses by backing up, crouching, then dashing at 8 m/s). The study's run: 2.5-4.5 m/s, stride
# 2.96 m at the body's 4.5 m/s run, each foot down 31 % of the stride (a flight phase), rise and fall 8-9.5 cm, knee
# 94-119 in swing (119 at 4.5 m/s), hip 44-61 forward (60.5) and 11.8 back, ankle 26.8 up and 23.2 down, feet 0.08 m
# apart. A 20-frame stride: 0.667 s, 180 steps a minute, 4.44 m/s at 2.96 m.
const RUN := {
	"stride_t": 20.0 / 30.0, "stride": 2.96,
	"stance": 0.31,
	"bob": 0.085, "sway": 0.020,
	"turn": 16.0, "drop": 10.0, "tilt": 5.0,     # (NOT in the study: running pelvis ranges)
	"width": 0.08,
	"heel_up": 5.0, "toe_off": 60.0,             # a flatter landing than a walk's heel strike (NOT in the study)
	"flat_at": 0.08, "heel_rise": 0.35,          # (NOT in the study)
	"hip_peak": 60.0, "knee_peak": 119.0,
	"swing_up": 12.0, "lift_off": 0.08,          # (NOT in the study)
	"low": 0.06, "back": 0.10,                   # (NOT in the study)
	"lean": 8.0,                                 # trunk forward (NOT in the study)
	"arm": 30.0, "elbow": 85.0,                  # (NOT in the study)
	"stand_w": 0.10, "stand_low": 0.012, "stand_hips_z": 0.02, "stand_elbow": 12.0,
}

# The swing of normal gait, from toe-off (60 % of the stride) to heel strike (100 %), every 5 %: hip forward and knee
# bend in degrees (the shape of published normal-gait curves; their peaks are scaled to the study's: hip 25, knee 60).
const SWING_HIP := [-2.0, 3.0, 12.0, 18.0, 23.0, 26.0, 27.0, 26.0, 25.0]
const SWING_KNEE := [40.0, 52.0, 60.0, 58.0, 48.0, 33.0, 18.0, 8.0, 4.0]

func _curve(c: Array, s: float) -> float:
	var x := clampf(s, 0.0, 1.0) * (c.size() - 1)
	var i := mini(int(x), c.size() - 2)
	var f := x - i
	var p0: float = c[maxi(i - 1, 0)]
	var p1: float = c[i]
	var p2: float = c[i + 1]
	var p3: float = c[mini(i + 2, c.size() - 1)]
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * f + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f * f + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f * f * f)

var skel: Skeleton3D
var cur_lp := 0.0     # (the foot phase being posed, for the warnings)
var short_most := 0.0  # (the most a leg came up short in the last pose)
var rig_root: Node3D
var rest_g := {}        # bone name -> global rest Transform3D (skeleton space, metres)
var rest_l := {}        # bone name -> local rest Transform3D
var parent := {}        # bone name -> parent name ("" for the hips)
var order: PackedStringArray = []
var heel_off := {}      # side -> heel point minus ankle at rest (ground contact behind the ankle)
var ball_off := {}      # side -> ball (toe base) minus ankle at rest

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var take := "walk"
	var secs := 4.0
	for a in args:
		if a.begins_with("--take="): take = a.split("=")[1]
		if a.begins_with("--secs="): secs = float(a.split("=")[1])
	rig_root = (load(SRC) as PackedScene).instantiate()
	get_root().add_child(rig_root)
	skel = rig_root.find_children("*", "Skeleton3D", true, false)[0]
	for ap: Node in rig_root.find_children("*", "AnimationPlayer", true, false):
		ap.get_parent().remove_child(ap); ap.free()
	for i in skel.get_bone_count():
		var n := skel.get_bone_name(i)
		order.append(n)
		rest_g[n] = skel.get_bone_global_rest(i)
		rest_l[n] = skel.get_bone_rest(i)
		parent[n] = skel.get_bone_name(skel.get_bone_parent(i)) if skel.get_bone_parent(i) >= 0 else ""
	for side in ["Left", "Right"]:
		var s := 1.0 if side == "Left" else -1.0
		var ankle: Vector3 = _g("%sFoot" % side).origin
		# the heel: under the ankle, 2.8 cm behind it, on the ground (Cascadeur's rig puts its heel point there)
		heel_off[side] = Vector3(ankle.x - 0.003 * s, 0.012, ankle.z - 0.028) - ankle
		ball_off[side] = _g("%sToeBase" % side).origin - ankle
	var p: Dictionary = (RUN if take.begins_with("start_mid_finish") else WALK).duplicate()
	for a in args:        # --set=name=value: try a number without editing the file
		if a.begins_with("--set="):
			var kv := a.substr(6).split("=")
			p[kv[0]] = float(kv[1])
	var frames := int(round(secs * FPS))
	var anim := Animation.new()
	anim.length = (frames - 1) / FPS
	var tracks := {}
	var path := String(rig_root.get_path_to(skel))
	for n in order:
		var t := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(t, "%s:%s" % [path, n])
		tracks[n] = t
	var hips_pos := anim.add_track(Animation.TYPE_POSITION_3D)
	anim.track_set_path(hips_pos, "%s:mixamorig_Hips" % path)
	var meas := Measure.new()
	meas.toe_rest = rad_to_deg(-asin(clampf((_g("LeftToeBase").origin - _g("LeftFoot").origin).normalized().cross((_g("LeftToe_End").origin - _g("LeftToeBase").origin).normalized()).dot(Vector3.RIGHT), -1.0, 1.0)))
	meas.ankle_rest = rad_to_deg((_g("LeftFoot").origin - _g("LeftLeg").origin).normalized().angle_to((_g("LeftToeBase").origin - _g("LeftFoot").origin).normalized()))
	if take.begins_with("start_mid_finish"):
		# STANDING, ONE RUNNING POSE HALFWAY, STANDING (Yasin, 2 Dec: "then add the pose"): frame 0 the standing pose;
		# frame at/2 a running stride (the left foot coming down, the right leg folded behind) with the hips halfway;
		# frame "at" the standing pose "dist" ahead. The AI fills both halves (Run), then AutoPhysics.
		var dist := float(p.get("dist", 12.0))
		var at := int(p.get("at", 110.0))
		var mid := at / 2
		p["shift"] = dist * 0.5 - _g("Hips").origin.z
		p["extra_low"] = 0.0
		var run_pose := _pose_walk(p, 0.0, meas)
		for tries in 4:
			if short_most < 0.001: break
			p["extra_low"] = float(p.extra_low) + short_most * 1.2
			run_pose = _pose_walk(p, 0.0, meas)
		frames = at + 1
		anim.length = at / FPS
		_key(anim, tracks, hips_pos, 0.0, _pose_stand(p, 0.0))
		_key(anim, tracks, hips_pos, mid / FPS, run_pose)
		_key(anim, tracks, hips_pos, at / FPS, _pose_stand(p, dist))
		print("LOCO standing at 0, a running stride at frame %d (hips %.1f m ahead, %.1f cm lower for the landing foot to reach, %.1f cm short after), standing %.1f m ahead at %d" % [
				mid, dist * 0.5, float(p.extra_low) * 100.0, short_most * 100.0, dist, at])
	elif take.begins_with("start_finish"):
		# START AND FINISH ONLY (Yasin, 2 Dec: "just make start and finish pose"): the shared standing pose at frame 0,
		# and the same pose "dist" metres ahead at frame "at". Everything between is Cascadeur's AI inbetweening (it
		# fills up to 120 frames between two keys), then AutoPhysics.
		var dist := float(p.get("dist", 4.0))
		var at := int(p.get("at", 110.0))
		frames = at + 1
		anim.length = at / FPS
		_key(anim, tracks, hips_pos, 0.0, _pose_stand(p, 0.0))
		_key(anim, tracks, hips_pos, at / FPS, _pose_stand(p, dist))
		print("LOCO start pose at frame 0, finish pose %.1f m ahead at frame %d (%.2f s): nothing between" % [dist, at, at / FPS])
	elif take.begins_with("keys"):
		# KEY POSES ONLY (Yasin, 2 Dec: "werent we gonna make a standing pose only and let its ai fill in between for
		# consistency?"): the shared standing pose, held, then the walk's contact poses (a heel coming down), one
		# every half stride; nothing in between. Cascadeur's AI inbetweening fills the frames, AutoPhysics the weight.
		# The first step leaves from standing: the back foot is where it stood (same place, same width), up on its ball.
		var T: float = p.stride_t
		var v: float = float(p.stride) / T
		# the walk shifted ahead so that its first back foot (the right, k = -1) is where the standing feet are (z 0)
		var shift := -(_plant(p, "Right", -1.0, -1.0, v, T, 0.5)).z
		p["shift"] = shift
		p["from_stand"] = true
		var keys := {0: _pose_stand(p), 15: _pose_stand(p)}
		var steps := int(p.get("steps", 6.0))
		for i in steps:
			var f := 31 + int(floor(i * 15.5 + 0.5))
			# (a heel coming down must reach the floor: the hips come down as far as that needs, the lowest moment of a
			# walk; most of the time nothing)
			p["extra_low"] = 0.0
			var pose := _pose_walk(p, i * 0.5 * T, meas)
			for tries in 4:
				if short_most < 0.001: break
				p["extra_low"] = float(p.extra_low) + short_most * 1.2
				pose = _pose_walk(p, i * 0.5 * T, meas)
			print("LOCO contact pose at frame %d: hips %.1f cm lower for the heel to reach, %.1f cm short after" % [f, float(p.extra_low) * 100.0, short_most * 100.0])
			keys[f] = pose
		frames = (keys.keys().max() as int) + 1
		anim.length = (frames - 1) / FPS
		for f: int in keys:
			_key(anim, tracks, hips_pos, f / FPS, keys[f])
		print("LOCO key poses at frames %s (standing, then a heel down every half stride; the first back foot where it stood)" % str(keys.keys()))
	else:
		for f in frames:
			var t := f / FPS
			_key(anim, tracks, hips_pos, t, _pose_walk(p, t, meas))
		meas.report(p)
	var lib := AnimationLibrary.new()
	lib.add_animation(StringName(take), anim)
	var ap := AnimationPlayer.new()
	ap.name = "AnimationPlayer"
	rig_root.add_child(ap); ap.owner = rig_root
	ap.add_animation_library(&"", lib)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://OUT/anim"))
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(rig_root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % take))
	print("LOCO wrote OUT/anim/%s.glb: %s, %d frames at %d fps" % [take, error_string(err), frames, int(FPS)])
	quit(0 if err == OK else 1)

func _g(short: String) -> Transform3D:
	return rest_g["mixamorig_" + short]

# A pose as keys: every bone's rotation against its parent, and the hips' place.
func _key(anim: Animation, tracks: Dictionary, hips_pos: int, t: float, pose: Dictionary) -> void:
	for n in order:
		var g: Transform3D = pose[n]
		var pn: String = parent[n]
		var local_b: Basis = g.basis if pn == "" else (pose[pn] as Transform3D).basis.inverse() * g.basis
		anim.rotation_track_insert_key(tracks[n], t, local_b.get_rotation_quaternion())
	anim.position_track_insert_key(hips_pos, t, (pose["mixamorig_Hips"] as Transform3D).origin)

# THE SHARED STANDING POSE: feet flat and a little apart, under the hips; knees soft; trunk upright; arms hanging with
# the elbows a little bent; head ahead. (Every number NOT in the study: the study's standing is about sway, not shape.)
func _pose_stand(p: Dictionary, ahead := 0.0) -> Dictionary:
	var hips0: Transform3D = _g("Hips")
	var pose := {}
	pose["mixamorig_Hips"] = Transform3D(hips0.basis, Vector3(0.0, hips0.origin.y - float(p.stand_low), float(p.stand_hips_z) + ahead))
	for side in ["Left", "Right"]:
		var sgn := 1.0 if side == "Left" else -1.0
		var ankle0: Vector3 = _g("%sFoot" % side).origin
		_leg(pose, side, Vector3(sgn * float(p.stand_w), ankle0.y, ahead), 0.0, 0.0)
	for s in ["Spine", "Spine1", "Spine2", "Neck", "Head"]:
		_set_fk_rot(pose, "mixamorig_" + s, _g(s).basis)
	_fk(pose, "mixamorig_HeadTop_End")
	for side in ["Left", "Right"]:
		_arm(pose, side, 1.0 if side == "Left" else -1.0, 0.0, deg_to_rad(float(p.stand_elbow)))
	return pose

# ---------------------------------------------------------------------------------------------------- the walk
func _pose_walk(p: Dictionary, t: float, meas: Measure) -> Dictionary:
	short_most = 0.0
	var T: float = p.stride_t
	var v: float = p.stride / T
	var ph := t / T                       # stride phase: whole numbers = left heel down
	var w := TAU * ph
	var hips0: Transform3D = _g("Hips")
	# --- the pelvis
	var z := v * t
	var bob := 0.5 * float(p.bob) * cos(2.0 * TAU * (ph - 0.3))       # high at each mid-stance (0.3, 0.8)
	var sway := 0.5 * float(p.sway) * sin(TAU * (ph - 0.05))       # toward the left foot while it carries
	var yaw := -deg_to_rad(0.5 * float(p.turn)) * cos(w)                # left side forward at left heel strike
	var drop := deg_to_rad(0.5 * float(p.drop)) * sin(TAU * (ph + 0.1))  # right side down while the left loads
	var tilt := deg_to_rad(0.5 * float(p.tilt)) * cos(2.0 * w)
	var pel_b := Basis(Vector3.UP, yaw) * Basis(AHEAD, drop) * Basis(Vector3.RIGHT, tilt)
	var pel_o := Vector3(sway, hips0.origin.y - float(p.low) - float(p.get("extra_low", 0.0)) + bob, hips0.origin.z + z + float(p.get("shift", 0.0)))
	var pose := {}
	pose["mixamorig_Hips"] = Transform3D(pel_b * hips0.basis, pel_o)
	# --- the legs
	for side in ["Left", "Right"]:
		var sgn := 1.0 if side == "Left" else -1.0
		var off := 0.0 if side == "Left" else 0.5
		var lp := fposmod(ph - off, 1.0)          # this foot's own phase: 0 heel down, stance, then swing
		var k := floorf(ph - off)                  # which of its steps
		_fk(pose, "mixamorig_%sUpLeg" % side)
		var hip_j: Vector3 = (pose["mixamorig_%sUpLeg" % side] as Transform3D).origin
		var foot := _foot(p, side, sgn, lp, k, v, T, off, hip_j, pel_b)
		var ankle: Vector3 = foot.ankle
		var pitch: float = foot.pitch
		var toe_bend: float = foot.toe
		cur_lp = lp
		_leg(pose, side, ankle, pitch, toe_bend)
		meas.foot(side, lp, lp < float(p.stance), foot.contact)
	# --- trunk, head, arms
	var lean := deg_to_rad(float(p.lean))
	var counter := -1.5 * yaw      # the chest turns against the pelvis (NOT in the study)
	var spines := ["Spine", "Spine1", "Spine2"]
	var acc_yaw := 0.0
	for i in spines.size():
		acc_yaw += counter / 3.0
		var b0: Transform3D = _g(spines[i])
		var r := Basis(Vector3.UP, yaw + acc_yaw) * Basis(AHEAD, drop * (1.0 - (i + 1) / 3.0)) * Basis(Vector3.RIGHT, lean * (i + 1) / 3.0)
		_set_fk_rot(pose, "mixamorig_" + spines[i], r * b0.basis)
	_set_fk_rot(pose, "mixamorig_Neck", Basis(Vector3.RIGHT, -lean * 0.5) * _g("Neck").basis)
	_set_fk_rot(pose, "mixamorig_Head", Basis(Vector3.RIGHT, -lean * 0.5) * _g("Head").basis)
	_fk(pose, "mixamorig_HeadTop_End")
	for side in ["Left", "Right"]:
		var sgn := 1.0 if side == "Left" else -1.0
		var swing := deg_to_rad(float(p.arm)) * cos(w + (0.0 if side == "Right" else PI) - 0.05 * TAU)   # opposite the leg, a little late
		_arm(pose, side, sgn, swing, deg_to_rad(float(p.elbow)) + maxf(swing, 0.0) * 0.6)
	meas.frame(pose, self)
	return pose

func f_time(t: float) -> float:
	return t

# Where a foot is and how it is pitched at its own phase lp (0 heel down .. stance .. swing .. 1).
func _foot(p: Dictionary, side: String, sgn: float, lp: float, k: float, v: float, T: float, off: float, hip_j: Vector3, pel_b: Basis) -> Dictionary:
	var st: float = p.stance
	var heel_up := deg_to_rad(float(p.heel_up))
	var toe_off := deg_to_rad(float(p.toe_off))
	var out := {}
	if lp < st:
		var u := lp / st
		var plant := _plant(p, side, sgn, k, v, T, off)
		out = _stance(p, side, plant, u, heel_up, toe_off)
		out.contact = true
	else:
		var s := (lp - st) / (1.0 - st)
		var a := _stance(p, side, _plant(p, side, sgn, k, v, T, off), 1.0, heel_up, toe_off)
		var b := _stance(p, side, _plant(p, side, sgn, k + 1.0, v, T, off), 0.0, heel_up, toe_off)
		# The leg swings as legs do: hip and knee angles over the swing (the shape of normal gait, scaled to the
		# study's peaks: hip 25 forward, knee 60, 40 at toe-off), out from the pelvis; its ends blend into where the
		# foot left the ground and where it will come down.
		var hip_a := deg_to_rad(float(p.hip_peak) / 27.0 * _curve(SWING_HIP, s))
		var knee_a := deg_to_rad(float(p.knee_peak) / 60.0 * _curve(SWING_KNEE, s))
		var lat := pel_b.x.normalized()
		var down := -pel_b.y.normalized()
		var thigh := Basis(lat, -hip_a) * down
		var shank := Basis(lat, knee_a) * thigh
		var L1: float = (rest_g["mixamorig_%sUpLeg" % side] as Transform3D).origin.distance_to((rest_g["mixamorig_%sLeg" % side] as Transform3D).origin)
		var L2: float = (rest_g["mixamorig_%sLeg" % side] as Transform3D).origin.distance_to((rest_g["mixamorig_%sFoot" % side] as Transform3D).origin)
		var fk := hip_j + thigh * L1 + shank * L2
		fk.x = (a.ankle as Vector3).x
		var ankle: Vector3 = (a.ankle as Vector3).lerp(fk, smoothstep(0.0, 0.2, s))
		# after push-off the foot lifts before it travels: the ankle never drops under its push-off height early in the
		# swing (it did, and the ball of the foot skimmed forward along the floor)
		if s < 0.5:
			ankle.y = maxf(ankle.y, (a.ankle as Vector3).y + float(p.lift_off) * smoothstep(0.0, 0.3, s) * (1.0 - smoothstep(0.3, 0.5, s)))
		# (the landing spot is where the foot will be when the body gets there: until then it rides with the body)
		var b_moving: Vector3 = (b.ankle as Vector3) - AHEAD * v * (1.0 - lp) * T
		ankle = ankle.lerp(b_moving, smoothstep(0.75, 1.0, s))
		out.ankle = ankle
		# The foot in the air: from its push-off angle the ankle comes back to neutral against the shin early in the
		# swing (the toes clear the floor), stays so, and takes the heel-strike angle at the end.
		var shin_tilt := atan2(shank.dot(AHEAD), -shank.y)       # (+ = the ankle ahead of the knee: a neutral foot toes-up)
		var pt := lerpf(a.pitch, shin_tilt + deg_to_rad(float(p.swing_up)), smoothstep(0.0, 0.35, s))
		out.pitch = lerpf(pt, b.pitch, smoothstep(0.75, 1.0, s))
		out.toe = lerpf(a.toe, 0.0, smoothstep(0.1, 0.5, s))
		out.contact = false
	return out

# Where the k-th step of this foot is put down: its ankle (foot flat) under the pelvis at mid-stance.
func _plant(p: Dictionary, side: String, sgn: float, k: float, v: float, T: float, off: float) -> Vector3:
	var t_mid := (k + off + 0.5 * float(p.stance)) * T
	var ankle0: Vector3 = _g("%sFoot" % side).origin
	var x := sgn * 0.5 * float(p.width)
	if p.get("from_stand", false) and k + off < 0.0:
		x = sgn * float(p.stand_w)          # (a foot put down before the walk began: where he stood)
	return Vector3(x, ankle0.y, _g("Hips").origin.z + v * t_mid - float(p.back) + float(p.get("shift", 0.0)))

# The foot on the ground at u (0 heel strike .. 1 toe off): heel pivot, flat, then up on the ball.
func _stance(p: Dictionary, side: String, plant: Vector3, u: float, heel_up: float, toe_off: float) -> Dictionary:
	var ho: Vector3 = heel_off[side]
	var bo: Vector3 = ball_off[side]
	var out := {}
	var fa: float = p.flat_at
	var hr: float = p.heel_rise
	if u < fa:
		var pitch := heel_up * (1.0 - smoothstep(0.0, 1.0, u / fa))
		var heel := plant + ho
		out.ankle = heel + Basis(Vector3.RIGHT, -pitch) * (-ho)
		out.pitch = pitch
		out.toe = 0.0
	elif u < hr:
		out.ankle = plant
		out.pitch = 0.0
		out.toe = 0.0
	else:
		var pitch := -toe_off * smoothstep(0.0, 1.0, (u - hr) / (1.0 - hr))
		var ball := plant + bo
		out.ankle = ball + Basis(Vector3.RIGHT, -pitch) * (-bo)
		out.pitch = pitch
		out.toe = pitch             # the toes stay flat on the ground while the heel lifts: bent up against the foot by as much as it is pitched down (Yasin, 2 Dec: "toes bend the wrong way": this was -pitch, which bent them down into the floor)
	return out

# Hip -> knee -> ankle by two-bone IK, the knee ahead; the foot pitched; the toes flat or following.
func _leg(pose: Dictionary, side: String, ankle: Vector3, pitch: float, toe_bend: float) -> void:
	var up_n := "mixamorig_%sUpLeg" % side
	var leg_n := "mixamorig_%sLeg" % side
	var foot_n := "mixamorig_%sFoot" % side
	var toe_n := "mixamorig_%sToeBase" % side
	_fk(pose, up_n)
	var H: Vector3 = (pose[up_n] as Transform3D).origin
	var H0: Vector3 = rest_g[up_n].origin
	var K0: Vector3 = rest_g[leg_n].origin
	var A0: Vector3 = rest_g[foot_n].origin
	var L1 := H0.distance_to(K0)
	var L2 := K0.distance_to(A0)
	var d := H.distance_to(ankle)
	var dc := minf(d, (L1 + L2) * 0.9995)
	var u := (ankle - H) / d
	var fwd := AHEAD     # +Z: ahead
	var wv := (fwd - u * fwd.dot(u)).normalized()
	var a := (L1 * L1 - L2 * L2 + dc * dc) / (2.0 * dc)
	var h := sqrt(maxf(L1 * L1 - a * a, 0.0))
	var K := H + u * a + wv * h
	var A := H + u * dc
	_aim(pose, up_n, H0, K0, H, K, fwd)
	_aim(pose, leg_n, K0, A0, K, A, fwd)
	# foot: its rest orientation pitched about the side axis
	var fb := Basis(Vector3.RIGHT, -pitch) * (rest_g[foot_n] as Transform3D).basis
	pose[foot_n] = Transform3D(fb, A)
	var tb := Basis(Vector3.RIGHT, -pitch + toe_bend) * (rest_g[toe_n] as Transform3D).basis
	var toe_pos: Vector3 = A + Basis(Vector3.RIGHT, -pitch) * ((rest_g[toe_n] as Transform3D).origin - A0)
	pose[toe_n] = Transform3D(tb, toe_pos)
	_fk(pose, "mixamorig_%sToe_End" % side)
	var miss := A.distance_to(ankle)
	short_most = maxf(short_most, miss)
	if miss > 0.005:
		push_warning("LOCO %s leg short by %.1f cm at its phase %.2f" % [side, miss * 100.0, cur_lp])

# Turn bone n so the line from its rest head h0 to rest tail t0 runs from h to t, keeping "ref" ahead.
func _aim(pose: Dictionary, n: String, h0: Vector3, t0: Vector3, h: Vector3, t: Vector3, ref: Vector3) -> void:
	var r := _frame((t - h).normalized(), ref) * _frame((t0 - h0).normalized(), ref).inverse()
	pose[n] = Transform3D(r * (rest_g[n] as Transform3D).basis, h)

func _frame(d: Vector3, ref: Vector3) -> Basis:
	var zz := (ref - d * ref.dot(d)).normalized()
	var xx := d.cross(zz)
	return Basis(xx, d, zz)

func _arm(pose: Dictionary, side: String, sgn: float, swing: float, elbow: float) -> void:
	var sh := "mixamorig_%sShoulder" % side
	var arm := "mixamorig_%sArm" % side
	var fore := "mixamorig_%sForeArm" % side
	var hand := "mixamorig_%sHand" % side
	_fk(pose, sh)
	_fk(pose, arm)
	var S: Vector3 = (pose[arm] as Transform3D).origin
	var S0: Vector3 = rest_g[arm].origin
	var E0: Vector3 = rest_g[fore].origin
	var W0: Vector3 = rest_g[hand].origin
	var abd := deg_to_rad(9.0)        # out from the chest (traversal_lab README: 9 deg, set by eye; NOT in the study)
	var hang := Basis(Vector3.RIGHT, -swing) * Vector3(sgn * sin(abd), -cos(abd), 0.0)
	var E := S + hang * S0.distance_to(E0)
	var side_axis := hang.cross(AHEAD).normalized()
	var fdir := (Basis(side_axis, -elbow) * hang).normalized()
	if fdir.z < hang.z: fdir = (Basis(side_axis, elbow) * hang).normalized()   # the forearm bends forward
	var W := E + fdir * E0.distance_to(W0)
	var fwd := AHEAD
	_aim(pose, arm, S0, E0, S, E, fwd)
	_aim(pose, fore, E0, W0, E, W, fwd)
	_fk(pose, hand)
	for n in order:
		if n.begins_with("mixamorig_%sHand" % side) and n != hand:
			_fk(pose, n)

# FK: a bone where its parent's pose puts it (its rest local transform).
func _fk(pose: Dictionary, n: String) -> void:
	var pn: String = parent[n]
	if not pose.has(pn): _fk(pose, pn)
	pose[n] = (pose[pn] as Transform3D) * (rest_l[n] as Transform3D)

func _set_fk_rot(pose: Dictionary, n: String, b: Basis) -> void:
	_fk(pose, n)
	pose[n] = Transform3D(b, (pose[n] as Transform3D).origin)

# ---------------------------------------------------------------------------------------------------- measuring
class Measure:
	var knee := {"Left": [], "Right": []}
	var hip := {"Left": [], "Right": []}
	var ankle := {"Left": [], "Right": []}
	var hips_y: Array = []
	var hips_x: Array = []
	var contacts := {"Left": [], "Right": []}
	var phase := {"Left": [], "Right": []}
	var ankle_rest := 0.0
	var toe := {"Left": [], "Right": []}
	var toe_rest := 0.0
	var low_y := INF
	var low_at := ""
	func foot(side: String, lp: float, stance: bool, contact: bool) -> void:
		contacts[side].append(contact)
		phase[side].append(lp)
	# the largest / smallest value of list a over the frames whose own foot phase is in [lo, hi)
	func peak(side: String, a: Array, lo: float, hi: float, most: bool) -> float:
		var best := -INF if most else INF
		for i in a.size():
			var lp: float = phase[side][i]
			if lp >= lo and lp < hi:
				best = maxf(best, a[i]) if most else minf(best, a[i])
		return best
	func frame(pose: Dictionary, g: Object) -> void:
		var hp: Transform3D = pose["mixamorig_Hips"]
		hips_y.append(hp.origin.y); hips_x.append(hp.origin.x)
		for side in ["Left", "Right"]:
			var H: Vector3 = (pose["mixamorig_%sUpLeg" % side] as Transform3D).origin
			var K: Vector3 = (pose["mixamorig_%sLeg" % side] as Transform3D).origin
			var A: Vector3 = (pose["mixamorig_%sFoot" % side] as Transform3D).origin
			var B: Vector3 = (pose["mixamorig_%sToeBase" % side] as Transform3D).origin
			var th := (K - H).normalized()
			var sh := (A - K).normalized()
			knee[side].append(rad_to_deg(th.angle_to(sh)))
			# hip flexion: thigh against the pelvis's down axis, in the side view (+ = forward)
			var down := -(hp.basis.y.normalized())
			var fwd := hp.basis.z.normalized()
			hip[side].append(rad_to_deg(atan2(th.dot(fwd), th.dot(down))))
			# ankle: shin to foot, against the standing angle (+ = toes up)
			var ft := (B - A).normalized()
			ankle[side].append(rad_to_deg(sh.angle_to(ft)))
			# toes: bent up (+) or down (-) against the foot, in the side view (the toe bone's own line, base to end)
			var E: Vector3 = (pose["mixamorig_%sToe_End" % side] as Transform3D).origin
			var td := (E - B).normalized()
			toe[side].append(rad_to_deg(-asin(clampf(ft.cross(td).dot(Vector3.RIGHT), -1.0, 1.0))))
			# the lowest the foot gets: the ball and the toe tip (under 0 = into the floor)
			if minf(B.y, E.y) < low_y:
				low_y = minf(B.y, E.y)
				low_at = "%s %s at its phase %.2f" % [side, "ball" if B.y < E.y else "toe tip", phase[side][phase[side].size() - 1]]
	func report(p: Dictionary) -> void:
		var n: int = hips_y.size()
		var a0: float = ankle["Left"][0]
		print("LOCO walk: %.3f m/s, %.1f steps a minute, stride %.2f m" % [float(p.stride) / float(p.stride_t), 120.0 / float(p.stride_t), float(p.stride)])
		print("LOCO hips rise and fall %.1f cm (study 2.7-4.8), sway %.1f cm (3.9-7.0)" % [(hips_y.max() - hips_y.min()) * 100.0, (hips_x.max() - hips_x.min()) * 100.0])
		var st: float = p.stance
		for side in ["Left", "Right"]:
			print("LOCO %s toes against the foot: most bent up %.0f deg (study: 35 or more at push-off), most bent down %.0f (must not bend down)" % [side,
					(toe[side].max() as float) - toe_rest, toe_rest - (toe[side].min() as float)])
		print("LOCO lowest point of a foot %.1f cm above the floor (under 0 = into it; at rest 1.2): the %s" % [low_y * 100.0, low_at])
		for side in ["Left", "Right"]:
			var on := 0
			for c in contacts[side]: if c: on += 1
			print("LOCO %s knee: %.0f as weight lands (study 20), %.0f mid-stance (less), %.0f at toe-off (40), %.0f in swing (60) | hip %.0f forward (25), %.0f back (10) | toes-down %.0f (study 20), toes-up %.0f (10) | on the ground %.0f %% (60)" % [side,
					peak(side, knee[side], 0.0, 0.2, true), peak(side, knee[side], 0.2, 0.4, false), peak(side, knee[side], st - 0.02, st + 0.02, true),
					peak(side, knee[side], st, 1.0, true), hip[side].max(), -hip[side].min(),
					ankle_rest - (ankle[side].min() as float), (ankle[side].max() as float) - ankle_rest, 100.0 * on / n])
