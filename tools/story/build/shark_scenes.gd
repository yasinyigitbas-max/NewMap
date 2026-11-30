## Writes the shark scenes (art only, no game code):
##  - shark.tscn: the rigged shark (+ its wake), the glb's AnimationPlayer playing fin_circle by default;
##  - shark_fin_circle_demo.tscn: the fin circling (radius 6 m, 14 s a lap) - a pivot turned by an AnimationPlayer;
##  - splash.tscn: the splash with its own clip "burst" (grows, fades);
##  - shark_lunge_demo.tscn: one AnimationPlayer "lunge" that starts the shark's lunge and the two splashes on cue.
## Put any of them ON the water (y = sea level). Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/shark/"

func _own(n: Node, owner: Node) -> void:
	for c in n.get_children():
		c.owner = owner

func _shark(root: Node, clip: String) -> Node3D:
	var s := (load(DIR + "shark.glb") as PackedScene).instantiate() as Node3D
	s.name = "shark"
	root.add_child(s); s.owner = root
	root.set_editable_instance(s, true)
	var ap := s.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.autoplay = clip
	(s.find_child("shark_wake", true, false) as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return s

func _save(root: Node, path: String) -> void:
	var ps := PackedScene.new(); ps.pack(root)
	ResourceSaver.save(ps, path)
	root.free()

func _init() -> void:
	# shark.tscn
	var r := Node3D.new(); r.name = "shark_root"
	_shark(r, "fin_circle")
	_save(r, DIR + "shark.tscn")
	# fin circle demo
	r = Node3D.new(); r.name = "shark_fin_circle_demo"
	var pivot := Node3D.new(); pivot.name = "orbit"; r.add_child(pivot); pivot.owner = r
	var s := _shark(pivot, "fin_circle"); s.owner = r; r.set_editable_instance(s, true)
	s.position = Vector3(6, 0, 0)
	var ap := AnimationPlayer.new(); ap.name = "circle"; r.add_child(ap); ap.owner = r
	var lib := AnimationLibrary.new()
	var a := Animation.new(); a.length = 14.0; a.loop_mode = Animation.LOOP_LINEAR
	var t := a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath("orbit:rotation:y"))
	a.track_insert_key(t, 0.0, 0.0); a.track_insert_key(t, 14.0, -TAU)
	lib.add_animation("circle", a); ap.add_animation_library("", lib); ap.autoplay = "circle"
	_save(r, DIR + "shark_fin_circle_demo.tscn")
	# splash.tscn
	r = Node3D.new(); r.name = "splash"
	var sp := (load(DIR + "splash.glb") as PackedScene).instantiate() as Node3D
	sp.name = "splash_mesh"; r.add_child(sp); sp.owner = r; r.set_editable_instance(sp, true)
	var mi := sp.find_child("splash", true, false) as GeometryInstance3D
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sp.scale = Vector3(0.01, 0.01, 0.01)
	ap = AnimationPlayer.new(); ap.name = "AnimationPlayer"; r.add_child(ap); ap.owner = r
	lib = AnimationLibrary.new()
	a = Animation.new(); a.length = 1.4
	t = a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath("splash_mesh:scale"))
	for k: Array in [[0.0, Vector3(0.3, 0.2, 0.3)], [0.25, Vector3(1.2, 1.6, 1.2)], [0.7, Vector3(1.6, 1.9, 1.6)], [1.4, Vector3(1.9, 0.6, 1.9)]]:
		a.track_insert_key(t, k[0], k[1])
	t = a.add_track(Animation.TYPE_VALUE); a.track_set_path(t, NodePath("splash_mesh/splash:instance_shader_parameters/fade"))
	for k: Array in [[0.0, 1.0], [0.5, 0.9], [1.4, 0.0]]:
		a.track_insert_key(t, k[0], k[1])
	lib.add_animation("burst", a)
	var rest := Animation.new(); rest.length = 0.1
	t = rest.add_track(Animation.TYPE_VALUE); rest.track_set_path(t, NodePath("splash_mesh:scale")); rest.track_insert_key(t, 0.0, Vector3(0.01, 0.01, 0.01))
	lib.add_animation("RESET", rest)
	ap.add_animation_library("", lib)
	_save(r, DIR + "splash.tscn")
	# lunge demo: the shark under the swimmer's spot (the origin), two splashes
	r = Node3D.new(); r.name = "shark_lunge_demo"
	s = _shark(r, "")
	for nm: String in ["splash_in", "splash_out"]:
		var spl := (load(DIR + "splash.tscn") as PackedScene).instantiate() as Node3D
		spl.name = nm; r.add_child(spl); spl.owner = r
	(r.get_node("splash_out") as Node3D).position = Vector3(0.6, 0, 0.6)
	ap = AnimationPlayer.new(); ap.name = "lunge"; r.add_child(ap); ap.owner = r
	lib = AnimationLibrary.new()
	a = Animation.new(); a.length = 2.6
	t = a.add_track(Animation.TYPE_ANIMATION); a.track_set_path(t, NodePath("shark/AnimationPlayer"))
	a.animation_track_insert_key(t, 0.0, "lunge")
	t = a.add_track(Animation.TYPE_ANIMATION); a.track_set_path(t, NodePath("splash_in/AnimationPlayer"))
	a.animation_track_insert_key(t, 0.95, "burst")
	t = a.add_track(Animation.TYPE_ANIMATION); a.track_set_path(t, NodePath("splash_out/AnimationPlayer"))
	a.animation_track_insert_key(t, 1.75, "burst")
	lib.add_animation("lunge", a); ap.add_animation_library("", lib); ap.autoplay = "lunge"
	_save(r, DIR + "shark_lunge_demo.tscn")
	print("SHARK_SCENES done")
	quit()
