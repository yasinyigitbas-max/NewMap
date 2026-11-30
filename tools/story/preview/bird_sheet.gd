## The birds' preview pictures: the three skins, the clips as a frame sheet, and the flock (VAT MultiMesh).
##   xvfb-run -a godot --path <project> --rendering-method mobile --rendering-driver vulkan --resolution 320x320 \
##     -s res://tools/story/preview/bird_sheet.gd -- --out=res://assets/story/birds/preview
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const SKIN_SCALE := [1.6, 1.0, 1.35]
const SKIN_NAME := ["gull", "pigeon", "crow"]
var S

func _initialize() -> void:
	_run.call_deferred()

func bird(skin: int) -> Node3D:
	var n := (load("res://assets/story/birds/bird_near.glb") as PackedScene).instantiate() as Node3D
	var mi := n.find_child("bird", true, false) as MeshInstance3D
	mi.set_instance_shader_parameter("skin", float(skin))
	n.scale = Vector3.ONE * SKIN_SCALE[skin]
	return n

func pose(n: Node3D, clip: String, t: float) -> Vector3:
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.play(clip)
	ap.seek(t, true)
	ap.pause()
	var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
	sk.force_update_all_bone_transforms()
	return sk.global_transform * sk.get_bone_global_pose(sk.find_bone("body")).origin

func bone_pos(n: Node3D, bone: String) -> Vector3:
	var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
	return sk.global_transform * sk.get_bone_global_pose(sk.find_bone(bone)).origin

func _run() -> void:
	S = L.new(self)
	var out := L.arg("out", "res://assets/story/birds/preview")
	# ---- the three skins, perched, from the side, 3/4 front and above ----
	var perch := StaticBody3D.new()
	var rail := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(3, 0.04, 0.05); rail.mesh = bm
	rail.position = Vector3(0, -0.02, 0); S.root.add_child(rail)
	for k in 3:
		var b := bird(k); S.root.add_child(b)
		for v: Array in [[90.0, 8.0, "side"], [35.0, 15.0, "3/4 front"], [200.0, 25.0, "3/4 back"]]:
			var c := pose(b, "perch_idle", 0.0)
			S.orbit(c + Vector3(0, 0.04, 0) * SKIN_SCALE[k], 0.95 * SKIN_SCALE[k], v[0], v[1])
			await S.shoot("%s x%.2f, %s" % [SKIN_NAME[k], SKIN_SCALE[k], v[2]])
		b.queue_free(); await process_frame
	S.save_sheet(out + "/bird_skins.png", 3)
	# ---- clips ----
	var shots := [
		["perch_idle", 0.0, 1], ["perch_idle", 1.40, 1], ["look_left", 0.0, 1], ["look_up", 0.0, 1],
		["peck", 0.33, 1], ["hop", 0.27, 1], ["takeoff", 0.17, 0], ["takeoff", 0.40, 0],
		["flap", 0.0, 0], ["flap", 0.17, 0], ["glide", 0.5, 0], ["land", 0.27, 0],
		["land", 0.55, 2], ["watch_turn", 0.40, 2], ["watch_turn", 0.80, 2], ["watch_hold", 0.3, 2],
	]
	rail.visible = true
	var cur := -1
	var b2: Node3D = null
	for s: Array in shots:
		if s[2] != cur:
			if b2: b2.queue_free(); await process_frame
			cur = s[2]; b2 = bird(cur); S.root.add_child(b2)
		var c := pose(b2, s[0], s[1])
		var yaw := 70.0 if not String(s[0]).begins_with("watch") else 20.0
		var dist := 1.05 if s[0] in ["flap", "glide", "takeoff", "land"] else 0.85
		S.orbit(c + Vector3(0, 0.02, 0), dist * SKIN_SCALE[cur], yaw, 12.0)
		await S.shoot("%s  %.2fs  (%s)" % [s[0], s[1], SKIN_NAME[cur]])
	S.save_sheet(out + "/bird_clips.png", 4)
	if b2: b2.queue_free()
	rail.queue_free()
	# ---- the story clip in close-up (pigeon, the head and the eye) ----
	var b3 := bird(1); S.root.add_child(b3)
	for s: Array in [["perch_idle", 0.0], ["perch_idle", 1.40], ["watch_turn", 0.5], ["watch_turn", 0.75], ["watch_turn", 1.10], ["watch_hold", 0.5]]:
		pose(b3, s[0], s[1])
		S.orbit(bone_pos(b3, "head") + Vector3(0, 0.02, 0.0), 0.32, 70.0, 8.0)
		await S.shoot("%s %.2fs" % [s[0], s[1]])
	S.save_sheet(out + "/bird_watch_turn.png", 3)
	b3.queue_free()
	# ---- the flock: bird_flock_demo.tscn, 30 birds in one draw ----
	var demo := (load("res://assets/story/birds/bird_flock_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(demo)
	S.env.background_color = Color(0.68, 0.78, 0.86)
	for t: Array in [[Vector3(0, 6, 34), Vector3(0, 13, 0), "the 18-gull ring (one draw) from 34 m"], [Vector3(-9, 6.0, 9), Vector3(8, 6.1, 0), "12 pigeons on a wire (same draw)"]]:
		S.look(t[0], t[1])
		await S.shoot(t[2])
	S.look(Vector3(5, 6.6, 3.2), Vector3(8, 6.1, 0))
	await S.shoot("far mesh up close (89 tris, VAT)")
	S.save_sheet(out + "/bird_flock.png", 3)
	quit()
