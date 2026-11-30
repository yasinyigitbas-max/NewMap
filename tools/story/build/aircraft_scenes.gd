## Demo scenes for the aircraft (art only, no game code):
##  - zeppelins_demo.tscn: three zeppelins (two Starducks, one Burger Kong) drifting round the island at 150-220 m,
##    one AnimationPlayer turning three pivots (no script);
##  - jet_flyby_demo.tscn: the Navy jet on a low pass (120 m up, ~180 m/s, a bank and a climb), 8 s, looping;
##    the afterburner at part throttle on the pass and full in the climb;
##  - airliner_demo.tscn: the airliner passing over at 440-520 m, ~70 m/s, a slow descent (40 s loop).
## Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/aircraft/"

func _save(root: Node, path: String) -> void:
	var ps := PackedScene.new(); ps.pack(root); ResourceSaver.save(ps, path); root.free()

func _init() -> void:
	var r := Node3D.new(); r.name = "zeppelins_demo"
	var ap := AnimationPlayer.new(); ap.name = "drift"
	var a := Animation.new(); a.length = 600.0; a.loop_mode = Animation.LOOP_LINEAR
	for z: Array in [["starducks_1", "zeppelin_starducks", 900.0, 160.0, 0.0, 1.0], ["burgerkong_1", "zeppelin_burgerkong", 1300.0, 210.0, 2.2, -1.0],
			["starducks_2", "zeppelin_starducks", 1700.0, 185.0, 4.1, 1.0]]:
		var pivot := Node3D.new(); pivot.name = z[0]; r.add_child(pivot); pivot.owner = r
		var zp := (load(DIR + z[1] + "_near.glb") as PackedScene).instantiate() as Node3D
		zp.name = "zeppelin"; pivot.add_child(zp); zp.owner = r
		zp.position = Vector3(z[2], z[3], 0); zp.rotation.y = 0.0 if z[5] > 0 else PI
		var t := a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath(String(z[0]) + ":rotation:y"))
		a.track_insert_key(t, 0.0, z[4]); a.track_insert_key(t, 600.0, z[4] - TAU * z[5] * 0.5)
	var lib := AnimationLibrary.new(); lib.add_animation("drift", a)
	r.add_child(ap); ap.owner = r; ap.add_animation_library("", lib); ap.autoplay = "drift"
	_save(r, DIR + "zeppelins_demo.tscn")
	r = Node3D.new(); r.name = "jet_flyby_demo"
	var jet := (load(DIR + "jet_navy_near.glb") as PackedScene).instantiate() as Node3D
	jet.name = "jet"; r.add_child(jet); jet.owner = r
	var ab := (load(DIR + "jet_afterburner.glb") as PackedScene).instantiate() as Node3D
	ab.name = "afterburner"; jet.add_child(ab); ab.owner = r
	ap = AnimationPlayer.new(); ap.name = "flyby"
	a = Animation.new(); a.length = 8.0; a.loop_mode = Animation.LOOP_LINEAR
	var tp := a.add_track(Animation.TYPE_VALUE); a.track_set_path(tp, NodePath("jet:position"))
	var tr := a.add_track(Animation.TYPE_VALUE); a.track_set_path(tr, NodePath("jet:rotation"))
	for k: Array in [[0.0, Vector3(0, 120, -720), Vector3(0, 0, 0)], [3.0, Vector3(0, 115, -180), Vector3(0, 0, 0)],
			[4.5, Vector3(40, 125, 90), Vector3(-0.08, 0.15, -0.6)], [6.5, Vector3(160, 210, 380), Vector3(-0.35, 0.45, -0.9)],
			[8.0, Vector3(260, 300, 560), Vector3(-0.4, 0.5, -0.9)]]:
		a.track_insert_key(tp, k[0], k[1]); a.track_insert_key(tr, k[0], k[2])
	var tb := a.add_track(Animation.TYPE_VALUE)          # the burner: part throttle on the pass, full in the climb
	a.track_set_path(tb, NodePath("jet/afterburner/jet_afterburner:instance_shader_parameters/thrust"))
	for k: Array in [[0.0, 0.35], [3.8, 0.35], [4.6, 1.0], [8.0, 1.0]]:
		a.track_insert_key(tb, k[0], k[1])
	lib = AnimationLibrary.new(); lib.add_animation("flyby", a)
	r.add_child(ap); ap.owner = r; ap.add_animation_library("", lib); ap.autoplay = "flyby"
	_save(r, DIR + "jet_flyby_demo.tscn")
	r = Node3D.new(); r.name = "airliner_demo"
	var al := (load(DIR + "airliner_near.glb") as PackedScene).instantiate() as Node3D
	al.name = "airliner"; r.add_child(al); al.owner = r
	ap = AnimationPlayer.new(); ap.name = "pass"
	a = Animation.new(); a.length = 40.0; a.loop_mode = Animation.LOOP_LINEAR
	tp = a.add_track(Animation.TYPE_VALUE); a.track_set_path(tp, NodePath("airliner:position"))
	a.track_insert_key(tp, 0.0, Vector3(-300, 520, -1400)); a.track_insert_key(tp, 40.0, Vector3(300, 440, 1400))
	tr = a.add_track(Animation.TYPE_VALUE); a.track_set_path(tr, NodePath("airliner:rotation"))
	a.track_insert_key(tr, 0.0, Vector3(0.03, atan2(600.0, 2800.0), 0)); a.track_insert_key(tr, 40.0, Vector3(0.03, atan2(600.0, 2800.0), 0))
	lib = AnimationLibrary.new(); lib.add_animation("pass", a)
	r.add_child(ap); ap.owner = r; ap.add_animation_library("", lib); ap.autoplay = "pass"
	_save(r, DIR + "airliner_demo.tscn")
	print("AIRCRAFT_SCENES done")
	quit()
