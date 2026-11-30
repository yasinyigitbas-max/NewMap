## The ship's preview pictures: the hull's tiers, hover with the beam, rising out of the bay (on the game's sea
## shader with a plain gradient sky map), and the interior.
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/ship/"
var S

func _initialize() -> void:
	_run.call_deferred()

func at(n: Node, player: String, clip: String, t: float) -> void:
	var ap := n.find_child(player, true, false) as AnimationPlayer
	ap.play(clip); ap.seek(maxf(t, 0.001), true); ap.pause()

func _run() -> void:
	S = L.new(self, Color(0.62, 0.74, 0.86))
	var out := L.arg("out", DIR + "preview")
	# ---- hull tiers ----
	var x := -18.0
	for t: String in ["near", "mid", "far"]:
		var h := (load(DIR + "ship_hull_%s.glb" % t) as PackedScene).instantiate() as Node3D
		S.root.add_child(h); h.position = Vector3(x, 0, 0); x += 18.0
	S.orbit(Vector3(-18, 1.0, 0), 22.0, 30.0, 25.0)
	await S.shoot("hull near (1,668 tris), 3/4 above")
	S.orbit(Vector3(-18, 0.0, 0), 20.0, 10.0, -28.0)
	await S.shoot("hull near from below: the emitter")
	S.orbit(Vector3(0, 1.0, 0), 50.0, 0.0, 6.0)
	await S.shoot("near / mid (468) / far (144) side by side")
	for c in S.root.get_children():
		if c is Node3D and c.name.begins_with("ship_hull"):
			c.queue_free()
	await process_frame
	# ---- hover + beam over a ground plane ----
	var gr := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); gr.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.30, 0.33, 0.30); gr.material_override = gm; S.root.add_child(gr)
	var d := (load(DIR + "ship_exterior_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(d)
	var cap := MeshInstance3D.new(); var cm := CapsuleMesh.new(); cm.radius = 0.25; cm.height = 1.8; cap.mesh = cm; cap.position = Vector3(0, 0.9, 0)
	S.root.add_child(cap)
	at(d, "anim", "hover", 1.0)
	S.look(Vector3(-16, 3.0, 22), Vector3(0, 8, 0))
	await S.shoot("hover (10 m up)")
	at(d, "anim", "beam_on", 1.0)
	S.env.background_color = Color(0.10, 0.12, 0.20); S.sun.light_energy = 0.15; S.env.ambient_light_energy = 0.25
	S.look(Vector3(-16, 3.0, 22), Vector3(0, 6, 0))
	await S.shoot("beam_on (night): a person under it")
	at(d, "anim", "tired", 3.2)
	S.env.background_color = Color(0.62, 0.74, 0.86); S.sun.light_energy = 1.25; S.env.ambient_light_energy = 0.9
	S.look(Vector3(-16, 3.0, 22), Vector3(0, 8, 0))
	await S.shoot("tired 3.2s (chapter 4: dips and tilts)")
	gr.queue_free(); cap.queue_free()
	# ---- rise out of the bay ----
	var sea := MeshInstance3D.new(); var sp := PlaneMesh.new(); sp.size = Vector2(800, 800); sea.mesh = sp
	var g := Gradient.new(); g.set_color(0, Color(0.50, 0.62, 0.74)); g.set_color(1, Color(0.26, 0.40, 0.60))
	var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_from = Vector2(0, 0.5); gt.fill_to = Vector2(0, 0.0); gt.width = 128; gt.height = 64
	RenderingServer.global_shader_parameter_set("ck_sky_map", gt)
	var smat := ShaderMaterial.new(); smat.shader = load("res://tools/city/look/sea.gdshader")
	smat.set_shader_parameter("ripple_tex", load("res://tools/city/look/sky_noise.png")); smat.render_priority = -127
	smat.set_shader_parameter("light", Vector3(0.95, 0.95, 0.95))
	sea.material_override = smat; S.root.add_child(sea)
	for t: float in [1.6, 3.0, 4.4]:
		at(d, "anim", "rise", t)
		S.look(Vector3(-20, 2.5, 26), Vector3(0, 2.0, 0))
		await S.shoot("rise %.1fs: water runs off the hull" % t)
	sea.queue_free(); d.queue_free()
	S.save_sheet(out + "/ship_exterior.png", 3)
	# ---- interior ----
	S.env.background_color = Color(0.02, 0.02, 0.03); S.sun.visible = false; S.env.ambient_light_energy = 0.35
	var room := (load(DIR + "ship_interior.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(room)
	var person := MeshInstance3D.new(); var pc := CapsuleMesh.new(); pc.radius = 0.22; pc.height = 1.75; person.mesh = pc
	person.position = Vector3(-0.6, 0.875, 1.4); S.root.add_child(person)
	S.cam.fov = 70
	for v: Array in [[Vector3(0, 1.65, -3.5), Vector3(0, 0.9, 2.5), "from the door: glass floor, console, seats (Orla / guest / Zib)"],
			[Vector3(2.2, 1.6, 2.0), Vector3(-0.4, 0.6, -2.0), "the seats, from the console"],
			[Vector3(0.3, 1.65, 1.6), Vector3(0, 0, 0.1), "looking down through the glass floor"],
			[Vector3(-1.5, 1.7, 0.6), Vector3(0.6, 0.9, 2.9), "the console and a porthole"]]:
		S.look(v[0], v[1])
		await S.shoot(v[2])
	S.save_sheet(out + "/ship_interior.png", 2)
	quit()
