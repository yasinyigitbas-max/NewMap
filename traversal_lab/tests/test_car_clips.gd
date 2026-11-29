extends SceneTree
## The car-life takes (28 Nov 2026) checked on his body: every frame of every new animation in the library, measured
## with the audit's own functions (tests/audit.gd: knee, elbow, hip, ankle, bend) and held to the study's joint-limit
## bars as bars.json gives them (the `limit.*` lines; `limit.ankle_up` is not judged there, so not here). Nothing new
## is judged and no number is made up here: a take that fails a bar is listed, with the frame.
## Also: every bone's rotation is a number (no NaN), and no take jumps (no bone turns more than 90 degrees from one
## frame to the next: a sign of a broken track, not a study figure; it is printed as INFO, not judged).
## Run:  godot --headless --path traversal_lab -s res://tests/test_car_clips.gd
## Ends with RESULT PASS / FAIL.

const CLIPS := ["CL_Seat", "CL_Seat_Idle", "CL_Seat_Look_Back", "CL_Seat_Hotwire", "CL_Seat_Brace", "CL_Seat_Crash",
		"CL_Seat_Hands_Up", "CL_Seat_Cower", "CL_Seat_Disbelief", "CL_Exit_Hands_Up", "CL_Exit_Hands_Up_M",
		"Entering_Car_M", "Exiting_Car_M", "CL_Pull_Out", "CL_Pulled_Out", "CL_Elbow_Window", "CL_Dive_Out",
		"CL_Hands_Up_Back", "CL_Getting_Up", "CL_Run_Look_Back"]
const SKEL := "Skeleton3D"


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var A: Object = load("res://tests/audit.gd").new()      # (its measuring functions only; it is not run)
	var bars := {}
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://study/bars.json"))
	for b: Dictionary in (j if j is Array else j["bars"]):
		if String(b["id"]).begins_with("limit.") and b["kind"] == "max":
			bars[b["id"]] = float(b["value"])
	var model: Node3D = (load("res://traversal/character/player_v4_rooted.scn") as PackedScene).instantiate()
	root.add_child(model)
	var sk: Skeleton3D = model.get_node(SKEL)
	var lib: AnimationLibrary = load("res://traversal/character/library.res")
	var ap := AnimationPlayer.new()
	model.add_child(ap)
	ap.add_animation_library("", lib)
	var names := PackedStringArray(["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head"])
	for side in ["Left", "Right"]:
		for p in ["UpLeg", "Leg", "Foot", "ToeBase", "Toe_End", "Shoulder", "Arm", "ForeArm", "Hand"]:
			names.append(side + p)
	var bone := {}
	for n in names:
		var i := sk.find_bone("mixamorig_" + n)
		if i >= 0:
			bone[n] = i
	# his own axes as the audit has them: x to his right, y up, z behind him (the model faces +Z)
	var inv := Basis(Vector3.UP, PI)
	var rest := {}
	for n: String in bone:
		rest[n] = inv * sk.get_bone_global_rest(bone[n]).basis.orthonormalized()
	A.set(&"bone", bone)
	A.set(&"rest", rest)
	var foot: Vector3 = sk.get_bone_global_rest(bone["LeftFoot"]).origin
	var toe: Vector3 = sk.get_bone_global_rest(bone["LeftToeBase"]).origin
	var kn: Vector3 = sk.get_bone_global_rest(bone["LeftLeg"]).origin
	A.set(&"ankle_zero", rad_to_deg((foot - kn).angle_to(toe - foot)))
	var fails := 0
	for c: String in CLIPS:
		if not lib.has_animation(c):
			print("FAIL %-20s not in the library" % c)
			fails += 1
			continue
		var an := lib.get_animation(c)
		ap.play(c)
		var worst := {}
		var nan := false
		var jump := 0.0
		var prev := {}
		var frames := int(an.length * 30.0) + 1
		for f in frames:
			var t := minf(f / 30.0, an.length)
			ap.seek(t, true)
			var p := {}
			var d := {}
			for n: String in bone:
				var g := sk.get_bone_global_pose(bone[n])
				p[n] = inv * g.origin
				d[n] = inv * g.basis.orthonormalized() * (rest[n] as Basis).inverse()
				var q := g.basis.get_rotation_quaternion()
				if is_nan(q.x) or is_nan(q.w):
					nan = true
				if prev.has(n):
					jump = maxf(jump, rad_to_deg((prev[n] as Quaternion).angle_to(q)))
				prev[n] = q
			# (the audit's _dir works on world points through r["inv"]; here the points are already in his axes)
			var r := {"p": p, "d": d, "inv": Basis.IDENTITY}
			var m := {}
			for side in ["Left", "Right"]:
				m["limit.knee_back"] = maxf(m.get("limit.knee_back", -INF), -float(A.call(&"knee", r, side)))
				m["limit.knee_bend"] = maxf(m.get("limit.knee_bend", -INF), float(A.call(&"knee", r, side)))
				m["limit.elbow_back"] = maxf(m.get("limit.elbow_back", -INF), -float(A.call(&"elbow", r, side)))
				m["limit.elbow_bend"] = maxf(m.get("limit.elbow_bend", -INF), float(A.call(&"elbow", r, side)))
				var h: Vector2 = A.call(&"hip", r, side)
				m["limit.hip_flex"] = maxf(m.get("limit.hip_flex", -INF), h.x)
				m["limit.hip_ext"] = maxf(m.get("limit.hip_ext", -INF), -h.x)
				m["limit.hip_spread"] = maxf(m.get("limit.hip_spread", -INF), h.y)
				m["limit.hip_cross"] = maxf(m.get("limit.hip_cross", -INF), -h.y)
				m["limit.ankle_down"] = maxf(m.get("limit.ankle_down", -INF), -float(A.call(&"ankle", r, side)))
				var chest_down := (d["Spine2"] as Basis) * Vector3.DOWN
				var arm: Vector3 = ((p[side + "ForeArm"] as Vector3) - (p[side + "Arm"] as Vector3)).normalized()
				m["limit.shoulder"] = maxf(m.get("limit.shoulder", -INF), rad_to_deg(arm.angle_to(chest_down)))
			for part: Array in [["neck", "Spine2", "Head"], ["mid", "Spine", "Spine2"], ["low", "Hips", "Spine"]]:
				var b: Vector3 = A.call(&"bend", r, part[1], part[2])
				m["limit.%s_fwd" % part[0]] = b.x
				m["limit.%s_back" % part[0]] = -b.x
				m["limit.%s_side" % part[0]] = b.y
				m["limit.%s_turn" % part[0]] = absf(b.z)
			for id: String in m:
				if not worst.has(id) or float(m[id]) > float(worst[id][0]):
					worst[id] = [m[id], t]
		var over := []
		for id: String in bars:
			if worst.has(id) and float(worst[id][0]) > float(bars[id]):
				over.append("%s %.1f (bar %.1f, at %.2f s)" % [id.trim_prefix("limit."), float(worst[id][0]), float(bars[id]), float(worst[id][1])])
		if nan:
			over.append("a rotation that is not a number")
		if over.is_empty():
			print("PASS %-20s %4.2f s  every study joint limit held on every frame" % [c, an.length])
		else:
			fails += 1
			print("FAIL %-20s %4.2f s  %s" % [c, an.length, ", ".join(over)])
		print("INFO %-20s most a bone turns in one frame: %.1f deg" % [c, jump])
	A.free()
	print("RESULT ", "PASS" if fails == 0 else "FAIL (%d takes)" % fails)
	quit(0 if fails == 0 else 1)
