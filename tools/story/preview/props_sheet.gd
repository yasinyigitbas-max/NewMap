## The story props sheet: every prop in manifest_story_props.json framed on its own, and the sky wall on the sea
## (with a gull on the ladder, as in OPEN_WORLD 10).
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/props/"
var S

func _initialize() -> void:
	_run.call_deferred()

func _aabb(n: Node) -> AABB:
	var box := AABB(); var first := true
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		var b := mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b); first = false
	return box

func _run() -> void:
	S = L.new(self, Color(0.70, 0.72, 0.74))
	var out := L.arg("out", DIR + "preview")
	var man: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "manifest_story_props.json"))
	S.cam.fov = 30
	var part := L.arg("part", "props")
	for k: String in (man.keys() if part == "props" else []):
		if k == "sky_wall":
			continue
		var n := (load(DIR + man[k]["file"]) as PackedScene).instantiate() as Node3D
		S.root.add_child(n)
		await process_frame
		var b := _aabb(n)
		var r := b.size.length() * 0.5
		var yaw := 35.0 if not k.begins_with("feather") else 20.0
		S.orbit(b.get_center(), maxf(r / tan(deg_to_rad(15.0)) * 1.05, 0.12), yaw, 28.0)
		await S.shoot("%s  %d tris" % [k, int(man[k]["tris"])])
		n.queue_free()
		await process_frame
	if part == "props":
		S.save_sheet(out + "/story_props.png", 7)
		quit()
		return
	# the sky wall on the sea
	var g := Gradient.new(); g.set_color(0, Color(0.50, 0.62, 0.74)); g.set_color(1, Color(0.26, 0.40, 0.60))
	var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_from = Vector2(0, 0.5); gt.fill_to = Vector2(0, 0.0); gt.width = 128; gt.height = 64
	RenderingServer.global_shader_parameter_set("ck_sky_map", gt)
	var sea := MeshInstance3D.new(); var sp := PlaneMesh.new(); sp.size = Vector2(400, 400); sea.mesh = sp; sea.position = Vector3(0, 0, -150)
	var sm := ShaderMaterial.new(); sm.shader = load("res://tools/city/look/sea.gdshader")
	sm.set_shader_parameter("ripple_tex", load("res://tools/city/look/sky_noise.png")); sm.render_priority = -127
	sea.material_override = sm; S.root.add_child(sea)
	var w := (load(DIR + "sky_wall.glb") as PackedScene).instantiate() as Node3D
	S.root.add_child(w)
	var gull := (load("res://assets/story/birds/bird_gull.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(gull); gull.position = Vector3(0.0, 2.4 - 0.0, -0.30); gull.rotation_degrees = Vector3(0, 180, 0)
	var ap := gull.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.play("watch_hold"); ap.seek(0.3, true); ap.pause()
	S.cam.fov = 50
	for v: Array in [[Vector3(4, 1.2, -38), Vector3(0, 5, 0), "the sky wall from 38 m: paint, a seam, a ladder, a door"],
			[Vector3(2.5, 1.1, -7), Vector3(0.8, 3.0, 0), "closer: the CREW door, the wheel, a gull on the ladder"],
			[Vector3(1.4, 3.6, -3.2), Vector3(1.25, 4.6, 0), "the sign: Zib's writing, CREW"]]:
		S.look(v[0], v[1])
		await S.shoot(v[2])
	S.save_sheet(out + "/sky_wall.png", 1)
	quit()
