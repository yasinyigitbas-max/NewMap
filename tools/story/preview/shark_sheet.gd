## The shark's preview pictures, on the game's own sea shader (tools/city/look/sea.gdshader, opaque at y = 0; the
## sky map is a plain gradient here, not the look's). Needs ck_sky_map / ck_wet in [shader_globals].
##   xvfb-run -a godot --path <project> --rendering-method mobile --rendering-driver vulkan --resolution 360x270 \
##     -s res://tools/story/preview/shark_sheet.gd -- --out=res://assets/story/shark/preview
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/shark/"
var S

func _initialize() -> void:
	_run.call_deferred()

func sea() -> MeshInstance3D:
	var g := Gradient.new()
	g.set_color(0, Color(0.50, 0.62, 0.74)); g.set_color(1, Color(0.26, 0.40, 0.60))
	var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_from = Vector2(0, 0.5); gt.fill_to = Vector2(0, 0.0)
	gt.width = 128; gt.height = 64
	RenderingServer.global_shader_parameter_set("ck_sky_map", gt)
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(800, 800); mi.mesh = pm
	var m := ShaderMaterial.new(); m.shader = load("res://tools/city/look/sea.gdshader")
	m.set_shader_parameter("ripple_tex", load("res://tools/city/look/sky_noise.png"))
	m.set_shader_parameter("light", Vector3(0.95, 0.95, 0.95))
	m.set_shader_parameter("sun_dir", Vector3(0.4, 0.6, -0.7).normalized())
	m.render_priority = -127
	mi.material_override = m
	return mi

func clip_at(n: Node, player: String, clip: String, t: float) -> void:
	var ap := n.find_child(player, true, false) as AnimationPlayer
	ap.play(clip); ap.seek(maxf(t, 0.001), true); ap.pause()     # a seek to 0 right after play() does not update

func _run() -> void:
	S = L.new(self, Color(0.78, 0.85, 0.91))
	var out := L.arg("out", DIR + "preview")
	var water := sea(); S.root.add_child(water)
	S.env.fog_enabled = false
	# ---- the fin circling, the dive, far away ----
	var demo := (load(DIR + "shark_fin_circle_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(demo)
	var sh := demo.get_node("orbit/shark") as Node3D
	clip_at(demo, "circle", "circle", 2.0)
	for t: float in [0.0, 0.8]:
		clip_at(sh, "AnimationPlayer", "fin_circle", t)
		await process_frame
		var p := sh.global_position
		S.look(Vector3(p.x - 9, 1.7, p.z + 6), p + Vector3(0, 0.3, 0))
		await S.shoot("fin_circle %.1fs, 11 m, eye 1.7 m over the water" % t)
	clip_at(sh, "AnimationPlayer", "fin_circle", 0.4)
	await process_frame
	var p2 := sh.global_position
	S.look(p2 + Vector3(-2.5, 1.2, 3.0), p2 + Vector3(0, 0.2, 0))
	await S.shoot("fin_circle close: the wake")
	for t: float in [0.4, 0.8]:
		clip_at(sh, "AnimationPlayer", "fin_dive", t)
		await process_frame
		S.look(p2 + Vector3(-5, 1.5, 4.0), p2 + Vector3(0, 0.0, 0.5))
		await S.shoot("fin_dive %.1fs (goes under)" % t)
	demo.queue_free()
	var far := (load(DIR + "shark_fin_far.glb") as PackedScene).instantiate() as Node3D
	S.root.add_child(far); far.position = Vector3(0, 0, -60)
	S.look(Vector3(-8, 2.0, 0), Vector3(0, 0.2, -60))
	await S.shoot("far fin (18 tris) at 60 m")
	far.queue_free()
	S.save_sheet(out + "/shark_fin.png", 3)
	# ---- the lunge (a stand-in capsule for the swimmer) ----
	var ld := (load(DIR + "shark_lunge_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(ld)
	var swimmer := MeshInstance3D.new(); var cap := CapsuleMesh.new(); cap.radius = 0.22; cap.height = 1.7; swimmer.mesh = cap
	swimmer.rotation_degrees = Vector3(70, 0, 0); swimmer.position = Vector3(0, 0.05, 0)
	var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.85, 0.55, 0.40); swimmer.material_override = sm
	S.root.add_child(swimmer)
	var shk := ld.get_node("shark") as Node3D
	var sk := shk.find_child("Skeleton3D", true, false) as Skeleton3D
	for t: float in [0.6, 0.95, 1.1, 1.2, 1.35, 1.55, 1.8, 2.1, 2.5]:
		clip_at(ld, "lunge", "lunge", t)
		clip_at(shk, "AnimationPlayer", "lunge", t)
		for nm: String in ["splash_in", "splash_out"]:
			var st: float = t - (0.95 if nm == "splash_in" else 1.75)
			var spn := ld.get_node(nm)
			if st >= 0.0:
				clip_at(spn, "AnimationPlayer", "burst", st)
			else:
				clip_at(spn, "AnimationPlayer", "RESET", 0.0)
		sk.force_update_all_bone_transforms()
		var bite := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("bite"))
		swimmer.visible = true
		if t >= 1.2:
			swimmer.global_transform = bite * Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, -0.2))
		else:
			swimmer.global_transform = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(70)), Vector3(0, 0.05, 0))
		S.look(Vector3(-6.5, 1.6, 5.5), Vector3(0, 0.6, 0))
		await S.shoot("lunge %.2fs%s" % [t, "  (jaws shut: parent to bone 'bite')" if absf(t - 1.2) < 0.01 else ""])
	S.save_sheet(out + "/shark_lunge.png", 3)
	ld.queue_free(); swimmer.queue_free()
	# ---- the whole shark (no sea) ----
	water.visible = false
	var whole := (load(DIR + "shark.glb") as PackedScene).instantiate() as Node3D
	S.root.add_child(whole)
	for v: Array in [["bite", 0.0, 90.0, 5.0, "side"], ["bite", 0.0, 35.0, 30.0, "3/4 above"], ["bite", 0.5, 20.0, -8.0, "bite: jaws open"]]:
		clip_at(whole, "AnimationPlayer", v[0], v[1])
		S.orbit(Vector3(0, 0.0, 0.2 if v[0] == "bite" and v[1] > 0 else 0.0), 6.2 if v[1] == 0.0 else 3.4, v[2], v[3])
		if v[1] > 0:
			S.orbit(Vector3(0, -0.1, 1.3), 2.3, v[2], v[3])
		await S.shoot("shark 3.8 m, %s" % v[4])
	S.save_sheet(out + "/shark_whole.png", 3)
	quit()
