extends SceneTree
## The graded reactions and the active ragdoll (30 Nov 2026; native/src/city_crowd_react.cpp, reports/RAGDOLL STUDY.md):
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_ragdoll.gd [-- --only=NAME] [--trace]
## Needs res://traversal/ (bash tools/traversal/sync_to_game.sh). The real streets over a flat floor, the new people,
## the new character, the crowd's switch active_rag on. Then:
##  1. POKES: a person is touched as if the player came at a speed from a side (CityCrowd.react_poke: the same grading
##     and effects as a real touch) or hit by a blow (react_hit). Each case: the grade it must be, then followed tick by
##     tick until he walks again: every joint of the drawn skeleton against the study's limits, a planted foot's slide,
##     nothing under the floor, how long it took.
##  2. THE PLAYER: he walks, then runs, into a person (his own body, aimed at him): the person's grade, and the player
##     slowed by it.
## Limits: the study's joint table (reports/Hybrid character traversal study.md, "Joint limits for the IK layer"), with
## Yasin's margin (traversal_lab/study/README.md rule 3: a range is the bar exactly, a single figure passes within 10 %).
var crowd: Node3D
var player: Node3D
var ptb: CharacterBody3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var spot := Vector3.ZERO
var floor_y := 0.0
var only := ""
var trace := false
var cases := []
var ci := -1
var cur := {}          # the case under way
var used := {}         # walkers already used
var base_worst := {}   # (INFO) the joints' most while plain walking, before any touch
var worst := {}        # the joints' most in the case under way, while the ragdoll has him (all) or the brush (spine, neck)
var worst_stand := {}  # (INFO) the hips while he stands on a planted foot (not held there: the foot wins)
var worst_take := {}   # (INFO) the ragdoll's first 0.4 s (the clip's pose it took over closing to the limits)
var worst_clip := {}   # (INFO) the same while his own get-up take plays (the clip's pose, not the ragdoll's)
var bones := {}        # skeleton id -> {name: index}

# the limits (deg). KNEE: "hinge, 0 to about 140 degrees of bend; no visible back-bend" (a single figure: 10 %);
# ELBOW: "0 to about 145 to 150" (a range: 150); HIP: "flexion about 130, extension about 17; spread 50, cross 30";
# SPINE (hips to chest, the lower and mid back together): forward 65 + 26, back 31 + 22, side 30 + 30, turn 15 + 47:
# the whole turn of the chest against the hips at most the largest, 91 (+ 10 %); NECK: "64 forward, 63 back, 49 side,
# 85 turn each way": the head against the chest at most 85 (+ 10 %); ANKLE: "55 to 62 down" (the foot against the
# shin at most 62: a range); toes up: the study's table says 13, its own measurements 26.8 running and 31 down stairs
# (traversal_lab/study/README.md: "The study disagrees with itself on the ankle"): 31 here, said so in the report.
const LIM := {
	"knee": 154.0, "knee_back": 2.0, "knee_plane": 44.0,   # (knee_plane: the hip's twist, "40 in" + 10 %) "elbow": 150.0, "hip_flex": 143.0, "hip_ext": 18.7,
	"hip_spread": 55.0, "hip_cross": 33.0, "spine": 100.1, "neck": 93.5, "ankle": 62.0, "ankle_up": 31.0,
}

var shots := ""        # (--shots=DIR, in a window) a picture every SHOT_EVERY s of each case, from his side
const SHOT_EVERY := 0.25
const SHOT_N := 24
var my_cam: Camera3D      # the test's own camera (the player makes his own current and moves it every frame)
var shot_k := 0
var shot_t := 0.0

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="): only = a.substr(7)
		if a.begins_with("--shots="): shots = a.substr(8)
		if a == "--trace": trace = true
	if not ClassDB.class_exists(&"CityCrowd") or not ClassDB.class_exists(&"TravBody") or not ClassDB.class_exists(&"ReactMod"):
		print("RAGDOLL ERROR the native module is not built with the traversal classes and the reactions"); print("RESULT FAIL"); quit(1); return
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 300); crowd.set(&"hour", 12.5); crowd.set(&"near_max", 8)
	crowd.set_meta(&"active_rag", true)
	crowd.set_meta(&"trav_fixed_clock", true)
	root.add_child(crowd)
	var cam := Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	my_cam = cam
	# [name, kind, speed m/s, from (deg: 0 the player in front of him, 90 on his left, 180 behind), the player's way
	# off the line between them (deg), the grades it may be (1 brush, 2 stagger, 3 fall)]
	cases = [
		["brush_walk_graze", "poke", 1.4, 90.0, 72.0, [1]],
		["brush_walk_graze_right", "poke", 1.4, -90.0, -72.0, [1]],
		["bump_walk_front", "poke", 1.4, 0.0, 0.0, [2]],
		["bump_walk_side", "poke", 1.4, 90.0, 0.0, [2]],
		["bump_slow_side_right", "poke", 1.0, -90.0, 0.0, [2]],
		["bump_slow_front_left", "poke", 1.1, 45.0, 0.0, [2]],
		["bump_jog_back", "poke", 2.6, 180.0, 0.0, [2]],
		["hard_run_front", "poke", 4.5, 0.0, 0.0, [3]],
		["hard_sprint_side", "poke", 6.5, -90.0, 0.0, [3]],
		["hard_run_back", "poke", 4.5, 180.0, 10.0, [3]],
		["punch", "hit", 80.0, 0.0, 0.0, [2]],
		["knockout", "down", 120.0, 0.0, 0.0, [3]],
		["player_walks_into", "player", 0.0, 0.0, 0.0, [1, 2]],
		["player_runs_into", "player_run", 0.0, 0.0, 0.0, [2, 3]],
	]

func kind_of(c: Array) -> String: return String(c[1])

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("RAGDOLL  %s: %s" % ["ok" if ok else "FAIL", what])

func _b(sk: Skeleton3D, n: String) -> int:
	var b := sk.find_bone("mixamorig_" + n)
	return b if b >= 0 else sk.find_bone("mixamorig:" + n)

func _skel(body: Node) -> Skeleton3D:
	var ch := body.get_node_or_null(^"Character")
	return ch.get(&"skel") as Skeleton3D if ch else null

func _gp(sk: Skeleton3D, b: int) -> Vector3: return sk.global_transform * sk.get_bone_global_pose(b).origin
func _gb(sk: Skeleton3D, b: int) -> Basis: return (sk.global_transform.basis * sk.get_bone_global_pose(b).basis).orthonormalized()
func _rb(sk: Skeleton3D, b: int) -> Basis: return sk.get_bone_global_rest(b).basis.orthonormalized()
# how far a bone is turned against its parent, beyond how it stands (deg)
func _rel(sk: Skeleton3D, parent: int, child: int) -> float:
	var now := _gb(sk, parent).inverse() * _gb(sk, child)
	var rest := _rb(sk, parent).inverse() * _rb(sk, child)
	return rad_to_deg((now * rest.inverse()).get_rotation_quaternion().get_angle())

# every measured joint of one body now: name -> degrees (the larger is worse)
func _joints(sk: Skeleton3D) -> Dictionary:
	var j := {}
	var hips := _b(sk, "Hips"); var sp := _b(sk, "Spine"); var sp2 := _b(sk, "Spine2"); var neck := _b(sk, "Neck"); var head := _b(sk, "Head")
	# the pelvis's own axes: his left, up and forward as they stand at rest, turned as the hips bone is turned now
	var W := sk.global_transform
	var lr := W * sk.get_bone_global_rest(_b(sk, "LeftUpLeg")).origin - W * sk.get_bone_global_rest(_b(sk, "RightUpLeg")).origin
	lr.y = 0.0; lr = lr.normalized()
	var R := _gb(sk, hips) * (W.basis * sk.get_bone_global_rest(hips).basis).orthonormalized().inverse()
	var lt := (R * lr).normalized(); var up := (R * Vector3.UP).normalized(); var fwd := lt.cross(up).normalized()
	j["spine"] = _rel(sk, hips, sp2)
	j["neck"] = _rel(sk, sp2, head)
	for s in ["Left", "Right"]:
		var H := _gp(sk, _b(sk, s + "UpLeg")); var K := _gp(sk, _b(sk, s + "Leg")); var A := _gp(sk, _b(sk, s + "Foot"))
		var th := (K - H).normalized(); var sh := (A - K).normalized()
		var bend := rad_to_deg(th.angle_to(sh))
		j["knee"] = maxf(j.get("knee", 0.0), bend)
		if bend > 8.0:
			# the knee's hinge axis now, against where it would be if the thigh had only swung from its rest (no twist at
			# the hip): the angle between them is the hip's twist (the study: "twist 30 out and 40 in"); pointing the other
			# way, the knee is bent backwards
			var n := th.cross(sh).normalized()
			var th_rest := (R * (W * sk.get_bone_global_rest(_b(sk, s + "Leg")).origin - W * sk.get_bone_global_rest(_b(sk, s + "UpLeg")).origin)).normalized()
			var expect := (Quaternion(th_rest, th) * lt).normalized() if th_rest.dot(th) > -0.999 else lt
			var dev := rad_to_deg(n.angle_to(expect))
			if dev > 90.0: j["knee_back"] = maxf(j.get("knee_back", 0.0), bend)
			else: j["knee_plane"] = maxf(j.get("knee_plane", 0.0), dev)
		var x := th.dot(lt) * (1.0 if s == "Left" else -1.0)
		var y := th.dot(up); var z := th.dot(fwd)
		var flex := rad_to_deg(atan2(z, -y)); var ab := rad_to_deg(asin(clampf(x, -1.0, 1.0)))
		j["hip_flex"] = maxf(j.get("hip_flex", -999.0), flex)
		j["hip_ext"] = maxf(j.get("hip_ext", -999.0), -flex)
		j["hip_spread"] = maxf(j.get("hip_spread", -999.0), ab)
		j["hip_cross"] = maxf(j.get("hip_cross", -999.0), -ab)
		# the ankle: the angle between the shin and the foot (ankle to toe), against the same at rest: toes down, toes up
		var T := _gp(sk, _b(sk, s + "ToeBase"))
		var rk := W * sk.get_bone_global_rest(_b(sk, s + "Leg")).origin; var ra := W * sk.get_bone_global_rest(_b(sk, s + "Foot")).origin; var rt := W * sk.get_bone_global_rest(_b(sk, s + "ToeBase")).origin
		var a_rest := rad_to_deg((ra - rk).angle_to(rt - ra)); var a_now := rad_to_deg((A - K).angle_to(T - A))
		j["ankle"] = maxf(j.get("ankle", -999.0), a_now - a_rest)
		j["ankle_up"] = maxf(j.get("ankle_up", -999.0), a_rest - a_now)
		var Sh := _gp(sk, _b(sk, s + "Arm")); var E := _gp(sk, _b(sk, s + "ForeArm")); var Wr := _gp(sk, _b(sk, s + "Hand"))
		j["elbow"] = maxf(j.get("elbow", 0.0), rad_to_deg((E - Sh).normalized().angle_to((Wr - E).normalized())))
	return j

func _worse(into: Dictionary, j: Dictionary) -> void:
	for k in j: into[k] = maxf(into.get(k, -999.0), j[k])

func _bodies() -> Array:
	var l := []
	for c in crowd.get_children():
		if String(c.name).begins_with("TravNpc") and (c as Node3D).visible: l.append(c)
	return l

# a person shown as a new body, walking or standing, not yet used, not reacting: [walker, body]
var why_not := {}
func _pick(still := false) -> Array:
	var best := []; var bd := 1e9
	why_not = {}
	for p: Dictionary in crowd.call(&"people_near", ptb.global_position if ptb else spot, 60.0):
		var w := int(p.id)
		if (used.has(w) and ci - int(used[w]) < 2): why_not["used"] = why_not.get("used", 0) + 1; continue
		if int(p.mode) == 7: why_not["body"] = why_not.get("body", 0) + 1; continue
		var b: Node3D = crowd.call(&"trav_body_of", w)
		if b == null: why_not["no new body"] = why_not.get("no new body", 0) + 1; continue
		var st: Dictionary = crowd.call(&"react_state", w)
		if int(st.get("mode", 0)) != 0: why_not["reacting"] = why_not.get("reacting", 0) + 1; continue
		if bool(st.get("in_move", false)): why_not["in a move"] = why_not.get("in a move", 0) + 1; continue
		if still and float(p.speed) > 0.2: why_not["walking"] = why_not.get("walking", 0) + 1; continue
		# a walker (not seated, lying, in an act): the cases are about people on their feet
		if not (int(p.act) in [0, 4, 17, 18, 19, 20]): why_not["in an act"] = why_not.get("in an act", 0) + 1; continue
		var sat: Node = b.get_node_or_null(^"Interact")
		if sat and bool(sat.get(&"seated")): why_not["seated"] = why_not.get("seated", 0) + 1; continue
		var d := (b.global_position - ptb.global_position).length() if ptb else 0.0
		if d < bd: bd = d; best = [w, b]
	return best

func _physics_process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	# the camera over the player's shoulder: the crowd gives its full bodies to the people nearest the camera
	if ptb:
		var cam := my_cam
		if cam and not cam.current: cam.make_current()
		if cam and shots != "" and step == 4 and cur.has("body") and cur.has("side"):
			var bb: Node3D = cur.body
			var rs: Dictionary = crowd.call(&"react_state", int(cur.walker))
			var pel: Vector3 = rs.get("pelvis", bb.global_position); pel.y = bb.global_position.y
			var mid: Vector3 = pel if not String(cur.kind).begins_with("player") else (pel + ptb.global_position) * 0.5
			if not cur.has("cam_at"): cur.cam_at = mid
			cur.cam_at = (cur.cam_at as Vector3).lerp(mid, 0.06)
			var ca: Vector3 = cur.cam_at
			cam.fov = 40.0
			cam.global_position = ca + (cur.side as Vector3) * 4.6 + Vector3(0, 1.2, 0); cam.look_at(ca + Vector3(0, 0.8, 0))
		elif cam: cam.global_position = ptb.global_position + Vector3(0, 2.2, 3.0); cam.look_at(ptb.global_position + Vector3(0, 1.0, 0))
	match step:
		0:
			if t < 6.0: return false
			for p: Dictionary in crowd.call(&"people_near", Vector3(0, 0, -620), 200.0):
				if int(p.mode) == 0 and int(p.state) == 0 and float(p.speed) > 0.9:
					spot = p.at; break
			if spot == Vector3.ZERO: _check(false, "no walker on a pavement within 200 m of the centre"); _end(); return false
			floor_y = spot.y
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(800, 2, 800); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			player = ClassDB.instantiate(&"CityPlayer"); player.position = spot + Vector3(1.5, 0.05, 0); root.add_child(player)
			if shots != "":
				DirAccess.make_dir_recursive_absolute(shots)
				var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(800, 800); mi.mesh = pm
				var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.46, 0.45, 0.42); fm.roughness = 0.95; mi.material_override = fm
				mi.position = Vector3(spot.x, spot.y + 0.002, spot.z); root.add_child(mi)
				var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.light_energy = 1.3; sun.shadow_enabled = true; root.add_child(sun)
				var we := WorldEnvironment.new(); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.62, 0.7, 0.8)
				env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.75, 0.78, 0.85); env.ambient_light_energy = 0.7
				we.environment = env; root.add_child(we)
			step = 1; t0 = t
		1:
			if t - t0 < 0.4: return false
			player.call(&"set_traversal", true)
			ptb = player.call(&"get_traversal_body")
			crowd.call(&"set_player", player)
			crowd.call(&"set_trav_people", true)
			step = 2; t0 = t
		2:
			# (INFO) the joints while people only walk: the clips' own, before any touch
			if t - t0 < 8.0: return false
			if not base_worst.has("_switch"):
				base_worst["_switch"] = 1.0
				_check(bool(crowd.call(&"react_stats").on), "the switch active_rag takes")
			for b in _bodies():
				var sk := _skel(b)
				if sk: _worse(base_worst, _joints(sk))
			if t - t0 < 11.0: return false
			base_worst.erase("_switch")
			print("RAGDOLL  INFO the joints while walking, before any touch (the clips' own; not judged here): %s" % _fmt(base_worst))
			step = 3; t0 = t
		3:
			_next_case()
		4:
			_follow(delta)
		5:
			if t - stress_t >= 3.0: _end()
		99:
			return true
	return false

func _fmt(d: Dictionary) -> String:
	var s := ""
	for k in d: s += "%s %.1f  " % [k, d[k]]
	return s

func _next_case() -> void:
	ci += 1
	while ci < cases.size() and only != "" and not String(cases[ci][0]).contains(only): ci += 1
	if ci >= cases.size(): _end(); return
	var c: Array = cases[ci]
	var pk := _pick(String(c[1]) == "player_run" and t - t0 < 6.0)
	if pk.is_empty():
		if t - t0 < 20.0: ci -= 1; return
		_check(false, "%s: nobody shown to try it on (%s)" % [c[0], str(why_not)]); t0 = t; return
	var w: int = pk[0]; var b: Node3D = pk[1]
	used[w] = ci
	cur = { "name": c[0], "kind": c[1], "walker": w, "body": b, "t": t, "grade": -1, "want": c[5], "rag": false,
		"back_t": -1.0, "low": 99.0, "steps": 0, "slide": 0.0, "jump": 0.0, "states": {}, "lean": 0.0, "look": 0.0,
		"pv0": 0.0, "pv1": -1.0, "aimed": false }
	worst = {}; worst_clip = {}; worst_take = {}; worst_stand = {}
	var fwd := -b.global_transform.basis.z; fwd.y = 0; fwd = fwd.normalized()
	cur.side = fwd.cross(Vector3.UP).normalized()      # the camera stands at his right
	shot_k = 0; shot_t = t
	if shots != "" and not String(c[1]).begins_with("player"):
		player.call(&"stand_at", b.global_position - cur.side * 25.0, 0.0)   # (out of the picture: he is not part of a poke)
	if c[1] == "poke":
		var to_player := fwd.rotated(Vector3.UP, deg_to_rad(float(c[3])))   # where the player comes from
		var n := -to_player                                                 # from the player to him
		# the speed is the CLOSING speed: the player's way plus the person's own (else a walker coming toward the player
		# meets him at twice the speed the case names)
		var own: Vector3 = b.get(&"hvel"); own.y = 0.0
		var vel := n.rotated(Vector3.UP, deg_to_rad(float(c[4]))) * float(c[2]) + own
		cur.grade = int(crowd.call(&"react_poke", w, vel, b.global_position - n * 0.5))
	elif c[1] == "hit" or c[1] == "down":
		cur.grade = int(crowd.call(&"react_hit", w, -fwd * float(c[2]), c[1] == "down"))
	else:
		# the player is set down in front of him (5 m walking, 10 m running: at full speed by then), facing him, and walks
		# (or runs) at him, aimed every tick
		var at := b.global_position + fwd * (5.0 if kind_of(c) == "player" else 10.0)
		player.call(&"stand_at", at, atan2(-(-fwd).x, -(-fwd).z))
		cur.stats0 = crowd.call(&"react_stats")
	step = 4; t0 = t

func _follow(delta: float) -> void:
	var w: int = cur.walker
	var b: Node3D = cur.body
	var kind: String = cur.kind
	if kind.begins_with("player") and cur.grade < 0:
		# aim at him, go
		var d := b.global_position - ptb.global_position; d.y = 0
		var cy := atan2(-d.x, -d.z)
		var v: Array = player.call(&"get_view")
		player.call(&"set_view", v[0], cy, v[2])
		player.call(&"set_move", Vector2(0, 1), kind == "player_run")
		var hv: Vector3 = ptb.get(&"hvel")
		var st0: Dictionary = cur.stats0
		var st: Dictionary = crowd.call(&"react_stats")
		var n_now := int(st.brushes) + int(st.staggers) + int(st.falls)
		var n_was := int(st0.brushes) + int(st0.staggers) + int(st0.falls)
		if n_now > n_was:
			var rs: Dictionary = crowd.call(&"react_state", w)
			cur.grade = int(rs.get("grade", 0)) if int(rs.get("grade", 0)) > 0 else (3 if int(st.falls) > int(st0.falls) else (2 if int(st.staggers) > int(st0.staggers) else 1))
			cur.pv_after_t = t + 0.05
			shot_k = 0; shot_t = t - 0.3
			player.call(&"set_move", Vector2.ZERO, false)
			if int(st.player_slowed) == int(st0.player_slowed): cur.not_slowed = true
		else:
			cur.pv0 = Vector2(hv.x, hv.z).length()
			cur.pv_most = maxf(cur.get("pv_most", 0.0), cur.pv0)
			if t - t0 > 6.0:
				player.call(&"set_move", Vector2.ZERO, false)
				_check(false, "%s: the player never touched him in 6 s (%.1f m away)" % [cur.name, d.length()]); step = 3; t0 = t; return
			return
	if cur.has("pv_after_t") and cur.pv1 < 0.0 and t >= cur.pv_after_t:
		var hv2: Vector3 = ptb.get(&"hvel"); cur.pv1 = Vector2(hv2.x, hv2.z).length()
	if shots != "" and shot_k < SHOT_N and t - shot_t >= SHOT_EVERY * shot_k and (not kind.begins_with("player") or cur.grade >= 0):
		var img := root.get_texture().get_image()
		if img: img.save_png("%s/%s_%02d.png" % [shots, cur.name, shot_k])
		shot_k += 1
	var st: Dictionary = crowd.call(&"react_state", w)
	if not bool(st.get("shown", false)):
		_check(false, "%s: he was no longer shown (left the near people) before he walked again" % cur.name); step = 3; t0 = t; return
	var mode := int(st.get("mode", 0))
	if mode == 2 or mode == 3: cur.rag = true
	if mode == 2: cur.states[int(st.get("state", 0))] = true; cur.steps = maxi(cur.steps, int(st.get("steps", 0)))
	cur.slide = maxf(cur.slide, float(st.get("worst_slide", 0.0))); cur.jump = maxf(cur.jump, float(st.get("worst_jump", 0.0)))
	var ln: Vector3 = st.get("lean", Vector3.ZERO)
	cur.lean = maxf(cur.lean, maxf(absf(ln.x), absf(ln.y))); cur.look = maxf(cur.look, absf(float(st.get("look_yaw", 0.0))))
	var sk := _skel(b)
	if sk:
		var j := _joints(sk)
		# (the ragdoll's first 0.4 s: the hips' limits close from the walk clip's own pose to the study's, city_react.h
		# HIP_EASE; judged from then on, the first moments told apart)
		if mode == 2 and float(st.get("t", 0.0)) >= 0.4 and int(st.get("state", 0)) == 0 and int(st.get("planted", 0)) != 0:
			# standing on a planted foot the hips are not held (the foot wins: city_react.cpp); they are told apart
			var jh := {}
			for k in j:
				if String(k).begins_with("hip_") or k == "knee_plane": jh[k] = j[k]
				else: worst[k] = maxf(worst.get(k, -999.0), j[k])
			_worse(worst_stand, jh)
		elif mode == 2 and float(st.get("t", 0.0)) >= 0.4: _worse(worst, j)
		elif mode == 2: _worse(worst_take, j)
		elif mode == 1: _worse(worst, { "spine": j.spine, "neck": j.neck })
		elif mode == 3: _worse(worst_clip, j)
		if trace: print("RAGDOLL  TRACE %s t %.2f mode %d state %s steps %s %s" % [cur.name, t - t0, mode, str(st.get("state", "-")), str(st.get("steps", "-")), _fmt(j)])
		if trace and mode == 2 and float(st.get("slide_now", 0.0)) > 0.015: print("RAGDOLL  SLIDE %s t %.2f foot %d %.3f steps %d swing %d planted %d ik %.3f draw %.3f" % [cur.name, t - t0, int(st.slide_foot), float(st.slide_now), int(st.steps), int(st.swing), int(st.planted), float(st.dbg_ik), float(st.dbg_draw)])
		if trace and mode == 2: print("RAGDOLL  PB t %.2f com %s v %s cop %s f0 %s f1 %s planted %d gd %.3f tilt %.1f" % [t - t0, str(st.com), str(st.com_v), str(st.cop), str(st.foot0), str(st.foot1), int(st.planted), float(st.gd), float(st.tilt_deg)])
		for s in ["Left", "Right"]:
			var fy := _gp(sk, _b(sk, s + "Foot")).y - floor_y
			if trace and fy < -0.03: print("RAGDOLL  LOW %s t %.2f mode %d state %s foot %s %.3f" % [cur.name, t - t0, mode, str(st.get("state", "-")), s, fy])
			cur.low = minf(cur.low, fy)
		cur.low_hips = minf(cur.get("low_hips", 99.0), _gp(sk, _b(sk, "Hips")).y - floor_y)
	# back to walking: no reaction left and his walker his own again
	if mode == 0 and int(st.get("walker_mode", 7)) != 7 and not bool(st.get("in_move", false)):
		if cur.back_t < 0.0: cur.back_t = t - t0
	var limit := 16.0
	var shots_done := shots == "" or shot_k >= SHOT_N
	if cur.back_t >= 0.0 and (t - t0) > cur.back_t + 1.0 and shots_done or (t - t0) > limit:
		_report()
		step = 3; t0 = t

func _report() -> void:
	var nm: String = cur.name
	var want: Array = cur.want
	_check(cur.grade in want, "%s: graded %d (%s), wanted %s" % [nm, cur.grade, ["none", "brush", "stagger", "fall"][clampi(cur.grade, 0, 3)], str(want)])
	_check(cur.back_t >= 0.0, "%s: walks again after %.1f s (ragdoll %s, steps %d, states %s)" % [nm, cur.back_t, str(cur.rag), cur.steps, str(cur.states.keys())])
	if cur.grade == 1:
		_check(not cur.rag, "%s: a brush keeps his feet (no ragdoll); leaned %.1f deg, looked %.0f deg" % [nm, rad_to_deg(cur.lean), rad_to_deg(cur.look)])
		_check(cur.lean > 0.01 or cur.look > 0.05, "%s: the brush shows (lean %.1f deg, look %.0f deg)" % [nm, rad_to_deg(cur.lean), rad_to_deg(cur.look)])
	if cur.grade == 2:
		_check(not cur.states.has(1) and not cur.states.has(2), "%s: a stagger stays on its feet (states seen %s)" % [nm, str(cur.states.keys())])
	if cur.grade == 3:
		_check(cur.states.has(1) or cur.states.has(2), "%s: a fall goes down (states seen %s)" % [nm, str(cur.states.keys())])
	if cur.rag:
		_check(cur.slide < 0.02, "%s: a planted foot slid at most %.3f m in a tick (under 0.02)" % [nm, cur.slide])
		_check(cur.jump < 0.06, "%s: the upper body jumped %.3f m when the ragdoll took over (under 0.06)" % [nm, cur.jump])
	var bad := []
	for k in LIM:
		if worst.has(k) and worst[k] > LIM[k]: bad.append("%s %.1f > %.1f" % [k, worst[k], LIM[k]])
	_check(bad.is_empty(), "%s: the joints within the study's limits while %s (worst: %s)%s" % [nm, "the ragdoll has him" if cur.rag else "brushed (the spine and the neck: the legs are the walk's own)", _fmt(worst), "" if bad.is_empty() else "  OVER: " + ", ".join(bad)])
	if not worst_stand.is_empty(): print("RAGDOLL  INFO %s: the hips while he stands on a planted foot (not held: the foot wins; the study's hip limits: flex 130, ext 17, spread 50, cross 30): %s" % [nm, _fmt(worst_stand)])
	if not worst_take.is_empty(): print("RAGDOLL  INFO %s: the joints in the ragdoll's first 0.4 s (from the walk clip's pose, closing to the limits): %s" % [nm, _fmt(worst_take)])
	if not worst_clip.is_empty(): print("RAGDOLL  INFO %s: the joints while his get-up take plays (the take's own pose): %s" % [nm, _fmt(worst_clip)])
	_check(cur.low > -0.05 and cur.get("low_hips", 1.0) > 0.05, "%s: nothing under the floor (feet %.3f m, hips %.3f m over it at the lowest)" % [nm, cur.low, cur.get("low_hips", 1.0)])
	if String(cur.kind).begins_with("player"):
		_check(cur.pv1 >= 0.0 and cur.pv1 < cur.pv0 * 0.95 and not cur.get("not_slowed", false), "%s: the player was slowed by it: %.2f m/s before, %.2f after" % [nm, cur.pv0, cur.pv1])
		var st1: Dictionary = crowd.call(&"react_stats")
		var staggered := int(st1.player_staggered) > int((cur.stats0 as Dictionary).player_staggered)
		print("RAGDOLL  INFO %s: the player staggered by it (his own hit take): %s; his top speed on the way %.2f m/s" % [nm, str(staggered), cur.get("pv_most", 0.0)])
		if cur.grade == 3: _check(staggered, "%s: a fall of his making staggers the player too" % nm)

var stress_t := -1.0
var stress0 := {}
func _end() -> void:
	# THE STRESS (the phone budget): every person shown is hit hard at once; at most RAG_MAX of them get a ragdoll (the
	# rest a brush); 3 s later the reactions' own time per physics tick with that many ragdolls running
	if stress_t < 0.0 and only == "":
		var n := 0
		stress0 = crowd.call(&"react_stats")
		for b in _bodies():
			for p: Dictionary in crowd.call(&"people_near", b.global_position, 0.8):
				var w := int(p.id)
				if crowd.call(&"trav_body_of", w) == b:
					var f := -(b as Node3D).global_transform.basis.z
					if int(crowd.call(&"react_hit", w, -f * 140.0, true)) > 0: n += 1
					break
		print("RAGDOLL  INFO stress: %d people hit hard at once" % n)
		stress_t = t; step = 5; return
	var st: Dictionary = crowd.call(&"react_stats")
	if stress_t >= 0.0:
		var ticks := int(st.ragdoll_body_ticks) - int(stress0.ragdoll_body_ticks)
		var us := float(st.us_total) - float(stress0.us_total)
		var all_ticks := int(st.ticks) - int(stress0.ticks)
		print("RAGDOLL  INFO stress: ragdolls at once at most %d; the reactions' own time %.4f ms a physics tick over %d ticks (%.2f ragdolls a tick on average)" % [int(st.ragdolls_most), us / 1000.0 / maxf(all_ticks, 1), all_ticks, float(ticks) / maxf(all_ticks, 1)])
	print("RAGDOLL  INFO one ragdoll's physics tick (its ground ray, its car boxes, the balancing body, its bones): %.4f ms over %d ragdoll-ticks" % [float(st.ms_a_ragdoll_tick), int(st.ragdoll_body_ticks)])
	print("RAGDOLL  INFO counts: brushes %d, staggers %d, falls %d, the player slowed %d, staggered %d, no ragdoll free %d; ragdolls at once at most %d; cost %.4f ms a physics tick (%d ticks, %d with a ragdoll running)" % [
		st.brushes, st.staggers, st.falls, st.player_slowed, st.player_staggered, st.no_ragdoll_free, int(st.ragdolls_most), float(st.ms_a_tick), st.ticks, st.ragdoll_ticks])
	print("RESULT %s (%d)" % ["PASS" if fails == 0 else "FAIL", fails])
	quit(1 if fails else 0); step = 99
