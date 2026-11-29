extends SceneTree
## The car-life takes brought inside the study's joint limits (28 Nov 2026). tests/test_car_clips.gd found nine of the
## new takes past them (Kimodo takes and two of his Mixamo takes: elbows bent past 145 degrees, the mid-back past 26,
## the pulled-out take with an elbow folded backward). The rule: "If a line fails, fix the movement. Never the line."
## So, frame by frame, a joint found past its bar has its own rotation eased toward its rest (straight) by the least
## share that brings it back to 98 % of the bar (the 98 % is mine: a margin so that the check, which reads the
## library's interpolated frames, does not land on the edge). Measured with the audit's own functions
## (tests/audit.gd), against the bars as bars.json gives them. Nothing else in a take is changed.
## Run after tools/build_clips_car.gd, before tools/build_library.gd:
##   godot --headless --path traversal_lab -s res://tools/limit_clips_car.gd
## Writes the clips in place and prints what it moved.

const DIR := "res://traversal/character/clips/"
const CLIPS := ["CL_Seat_Hotwire", "CL_Seat_Hands_Up", "CL_Seat_Cower", "CL_Seat_Disbelief", "CL_Pulled_Out",
		"CL_Elbow_Window", "CL_Dive_Out", "CL_Hands_Up_Back", "CL_Getting_Up", "CL_Exit_Hands_Up"]
const KEEP := 0.98
# which bone carries each measure (the far bone of the pair the audit measures)
const CARRIER := {"knee": "Leg", "elbow": "ForeArm", "hip": "UpLeg", "ankle": "Foot"}


func _initialize() -> void:
	var A: Object = load("res://tests/audit.gd").new()
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://study/bars.json"))
	var bars := {}
	for b: Dictionary in (j if j is Array else j["bars"]):
		if String(b["id"]).begins_with("limit.") and b["kind"] == "max":
			bars[b["id"]] = float(b["value"])
	var model: Node3D = (load("res://traversal/character/player_v4.scn") as PackedScene).instantiate()
	root.add_child(model)
	var sk: Skeleton3D = null
	for c in model.get_children():
		if c is Skeleton3D:
			sk = c
	var names := PackedStringArray(["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head"])
	for side in ["Left", "Right"]:
		for p in ["UpLeg", "Leg", "Foot", "ToeBase", "Toe_End", "Shoulder", "Arm", "ForeArm", "Hand"]:
			names.append(side + p)
	var bone := {}
	for n in names:
		var i := sk.find_bone("mixamorig_" + n)
		if i >= 0:
			bone[n] = i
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
	for c: String in CLIPS:
		var cd: Resource = load(DIR + c + ".res")
		var cb: PackedStringArray = cd.get(&"bones")
		var nb := cb.size()
		var frames: int = cd.get(&"frames")
		var rot: PackedFloat32Array = cd.get(&"rot")
		var idx := {}          # skeleton bone -> index in the clip
		for b in nb:
			idx[sk.find_bone(cb[b])] = b
		var moved := {}
		for f in frames:
			# every check, then each joint past its bar eased toward rest; a few rounds, as one joint moves another's frame
			for round in 6:
				var over := _measure(A, sk, cd, rot, f, nb, bone, inv, bars)
				if over.is_empty():
					break
				for o: Array in over:
					var bn: String = o[0]
					var b: int = idx[bone[bn]]
					var at := (f * nb + b) * 4
					var q := Quaternion(rot[at], rot[at + 1], rot[at + 2], rot[at + 3])
					var r0 := sk.get_bone_rest(bone[bn]).basis.get_rotation_quaternion()
					# the least share toward rest that brings this measure back (bisection on the share)
					var lo := 0.0
					var hi := 1.0
					for k in 10:
						var mid := (lo + hi) * 0.5
						var t := q.slerp(r0, mid)
						rot[at] = t.x; rot[at + 1] = t.y; rot[at + 2] = t.z; rot[at + 3] = t.w
						var still := _measure(A, sk, cd, rot, f, nb, bone, inv, bars, String(o[1]))
						if still.is_empty():
							hi = mid
						else:
							lo = mid
					var t := q.slerp(r0, hi)
					rot[at] = t.x; rot[at + 1] = t.y; rot[at + 2] = t.z; rot[at + 3] = t.w
					moved[o[1]] = maxf(float(moved.get(o[1], 0.0)), hi)
		cd.set(&"rot", rot)
		ResourceSaver.save(cd, DIR + c + ".res", ResourceSaver.FLAG_COMPRESS)
		var said := []
		for k: String in moved:
			said.append("%s (eased up to %.0f %% toward rest)" % [k, float(moved[k]) * 100.0])
		print("%-20s %s" % [c, ", ".join(said) if not said.is_empty() else "inside every limit already"])
	A.free()
	quit()


# the measures of one frame that are past KEEP of their bar: [the bone that carries it, the bar's id]; with `only`, that
# bar alone
func _measure(A: Object, sk: Skeleton3D, cd: Resource, rot: PackedFloat32Array, f: int, nb: int, bone: Dictionary, inv: Basis, bars: Dictionary, only := "") -> Array:
	# forward kinematics from the clip's own local rotations and the skeleton's rest offsets (a skeleton posed by hand
	# outside a running frame does not recompute its global poses)
	var cb: PackedStringArray = cd.get(&"bones")
	var glob := {}
	for i in sk.get_bone_count():
		var b := cb.find(sk.get_bone_name(i))
		var q := sk.get_bone_rest(i).basis.get_rotation_quaternion()
		if b >= 0:
			var o := (f * nb + b) * 4
			q = Quaternion(rot[o], rot[o + 1], rot[o + 2], rot[o + 3])
		var local := Transform3D(Basis(q), sk.get_bone_rest(i).origin)
		var par := sk.get_bone_parent(i)
		glob[i] = (glob[par] as Transform3D) * local if par >= 0 else local
	var rest: Dictionary = A.get(&"rest")
	var p := {}
	var d := {}
	for n: String in bone:
		var g: Transform3D = glob[bone[n]]
		p[n] = inv * g.origin
		d[n] = inv * g.basis.orthonormalized() * (rest[n] as Basis).inverse()
	var r := {"p": p, "d": d, "inv": Basis.IDENTITY}
	var out := []
	var check := func(id: String, v: float, carrier: String) -> void:
		if bars.has(id) and (only == "" or only == id + "|" + carrier) and v > float(bars[id]) * KEEP:
			out.append([carrier, id + "|" + carrier])
	for side in ["Left", "Right"]:
		var k := float(A.call(&"knee", r, side))
		check.call("limit.knee_bend", k, side + "Leg")
		check.call("limit.knee_back", -k, side + "Leg")
		var e := float(A.call(&"elbow", r, side))
		check.call("limit.elbow_bend", e, side + "ForeArm")
		check.call("limit.elbow_back", -e, side + "ForeArm")
		var h: Vector2 = A.call(&"hip", r, side)
		check.call("limit.hip_flex", h.x, side + "UpLeg")
		check.call("limit.hip_ext", -h.x, side + "UpLeg")
		check.call("limit.hip_spread", h.y, side + "UpLeg")
		check.call("limit.hip_cross", -h.y, side + "UpLeg")
		check.call("limit.ankle_down", -float(A.call(&"ankle", r, side)), side + "Foot")
	for part: Array in [["neck", "Spine2", "Head", "Neck"], ["mid", "Spine", "Spine2", "Spine1"], ["low", "Hips", "Spine", "Spine"]]:
		var b: Vector3 = A.call(&"bend", r, part[1], part[2])
		check.call("limit.%s_fwd" % part[0], b.x, part[3])
		check.call("limit.%s_back" % part[0], -b.x, part[3])
		check.call("limit.%s_side" % part[0], b.y, part[3])
		check.call("limit.%s_turn" % part[0], absf(b.z), part[3])
		if part[0] != "low":
			# the second bone of a two-bone part (Spine2 / Head) takes its share too
			check.call("limit.%s_fwd" % part[0], b.x, part[2])
			check.call("limit.%s_side" % part[0], b.y, part[2])
	return out
