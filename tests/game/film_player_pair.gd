extends SceneTree
## The player's movement before and after the 2 Dec cost cuts, side by side (Yasin: "can you show me the side by side in
## parallel"). Two players in one scene, each on his own copy of the bench course (tests/game/bench_player_cost.gd: a
## raised pavement, six stairs up and six down, a 10 degree ramp, a wall), the same input at the same time:
##   left:  BEFORE - stepped every tick, his animation and its add-ons every tick (step_every 1, pose_steps off, probe 1)
##   right: NOW    - the game's defaults since a619bc9b0 (every 2nd tick on level ground, coasting between; animation on
##          those steps; calm probes every 2nd step)
## Each half has its own camera on its player from the first frame: beside him, a little ahead, at chest height.
## Made with Godot's movie writer at 60 frames a second (one physics tick a frame):
##   godot --path . --write-movie OUT/film/side_by_side.avi -s res://tests/game/film_player_pair.gd
## Phases as the bench: settle 4 s | stand 4 s | walk 26 s | turn 3 s | run 8 s | stop 4 s.
const PHASES := ["settle", "stand", "walk", "turn", "run", "stop"]
const SECS := [4.0, 4.0, 26.0, 3.0, 8.0, 4.0]
const GAP := 30.0          # the second course, this far along x
var players: Array = []    # [CityPlayer, CityPlayer]
var bodies: Array = []
var cams: Array = []
var labels: Array = []
var t := 0.0
var ph := 0
var ph_t0 := 0.0
var started := false

func _initialize() -> void:
	if not ClassDB.class_exists(&"TravBody"):
		print("FILM ERROR the native module is not built with the movement classes"); quit(1); return
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 35, 0); sun.shadow_enabled = true; root.add_child(sun)
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.62, 0.72, 0.82)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.55, 0.55, 0.6); e.ambient_light_energy = 0.8
	env.environment = e; root.add_child(env)
	_box(Vector3(200, 1, 200), Vector3(GAP * 0.5, -0.5, 20), Color(0.42, 0.45, 0.40))
	for k in 2:
		_course(k * GAP)
	# two halves of the screen, each a view of the same world with its own camera. (Sized by anchors: at _initialize the
	# window has no size yet; a first try placed both halves at 0 x 0 and the film showed the player's own camera.)
	root.disable_3d = true      # (the window itself draws nothing 3D: only the two halves)
	for k in 2:
		var box := SubViewportContainer.new(); box.stretch = true
		box.anchor_left = 0.5 * k; box.anchor_right = 0.5 * (k + 1); box.anchor_top = 0.0; box.anchor_bottom = 1.0
		box.offset_left = 0; box.offset_right = 0; box.offset_top = 0; box.offset_bottom = 0
		var vp := SubViewport.new(); vp.world_3d = root.world_3d
		box.add_child(vp); root.add_child(box)
		var cam := Camera3D.new(); cam.fov = 55.0; vp.add_child(cam); cam.current = true
		cams.append(cam)
		var lb := Label.new()
		lb.anchor_left = 0.5 * k; lb.anchor_right = 0.5 * (k + 1); lb.offset_left = 14; lb.offset_top = 10
		lb.add_theme_font_size_override(&"font_size", 26); lb.add_theme_color_override(&"font_color", Color.WHITE)
		lb.add_theme_color_override(&"font_outline_color", Color.BLACK); lb.add_theme_constant_override(&"outline_size", 6)
		root.add_child(lb); labels.append(lb)

func _course(x0: float) -> void:
	var pave := Color(0.66, 0.64, 0.6)
	_box(Vector3(6, 0.15, 3.0), Vector3(x0, 0.075, 6.5), pave)
	for i in 6:
		_box(Vector3(6, 0.18 * (i + 1), 0.28), Vector3(x0, 0.09 * (i + 1), 10.0 + 0.28 * i + 0.14), pave)
	_box(Vector3(6, 1.08, 2.0), Vector3(x0, 0.54, 10.0 + 0.28 * 6 + 1.0), pave)
	for i in 6:
		_box(Vector3(6, 0.18 * (6 - i), 0.28), Vector3(x0, 0.09 * (6 - i), 13.68 + 0.28 * i + 0.14), pave)
	var a := deg_to_rad(10.0)
	var hh := 4.0 * sin(a)
	_ramp(Vector3(x0, hh * 0.5, 19.5 + 2.0 * cos(a)), a, pave)
	_box(Vector3(6, hh, 2.0), Vector3(x0, hh * 0.5, 19.5 + 4.0 * cos(a) + 1.0), pave)
	_ramp(Vector3(x0, hh * 0.5, 19.5 + 4.0 * cos(a) + 2.0 + 2.0 * cos(a)), -a, pave)
	_box(Vector3(0.2, 2.5, 34.0), Vector3(x0 - 1.0, 1.25, 17.0), Color(0.7, 0.55, 0.45))

func _mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; return m

func _box(size: Vector3, at: Vector3, c: Color) -> void:
	var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; cs.shape = s
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = size; bm.material = _mat(c); mi.mesh = bm
	b.add_child(cs); b.add_child(mi); b.position = at; root.add_child(b)

func _ramp(at: Vector3, ang: float, c: Color) -> void:
	var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(6, 0.4, 4.0); cs.shape = s
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = s.size; bm.material = _mat(c); mi.mesh = bm
	b.add_child(cs); b.add_child(mi); b.position = at - Vector3(0, 0.2 * cos(ang), 0); b.rotation = Vector3(-ang, 0, 0); root.add_child(b)

func _start() -> void:
	for k in 2:
		var p: CharacterBody3D = ClassDB.instantiate(&"CityPlayer")
		p.position = Vector3(k * GAP, 0.05, 0)
		root.add_child(p)
		p.call(&"set_traversal", true)
		var b: Node3D = p.call(&"get_traversal_body")
		if b == null:
			print("FILM ERROR no movement body under the player"); quit(1); return
		if k == 0:      # BEFORE: every tick
			b.set(&"step_every", 1); b.set(&"pose_steps", false); b.set(&"probe_every", 1)
		players.append(p); bodies.append(b)
	for c in root.find_children("*", "Camera3D", true, false):      # (the players' own cameras: not ours)
		if not cams.has(c): c.current = false
	for k in 2: cams[k].current = true
	started = true
	print("FILM settings: before step_every %s pose_steps %s probe_every %s | now step_every %s pose_steps %s probe_every %s" % [
		bodies[0].get(&"step_every"), bodies[0].get(&"pose_steps"), bodies[0].get(&"probe_every"),
		bodies[1].get(&"step_every"), bodies[1].get(&"pose_steps"), bodies[1].get(&"probe_every")])

func _place_cams() -> void:
	if ph >= PHASES.size(): return
	for k in 2:
		var at: Vector3 = bodies[k].global_position if started else Vector3(k * GAP, 0, 0)
		cams[k].global_position = at + Vector3(2.6, 1.25, 1.2)
		cams[k].look_at(at + Vector3(0, 0.85, 0.3), Vector3.UP)
		labels[k].text = ("BEFORE  (every tick)" if k == 0 else "NOW  (every 2nd tick)") + "   " + PHASES[ph] + "   %.1f s" % t

func _process(_d: float) -> bool:
	_place_cams()
	return false

func _physics_process(delta: float) -> bool:
	if not started:
		_start()
		_place_cams()
		return false
	t += delta
	if t - ph_t0 >= SECS[ph]:
		ph += 1; ph_t0 = t
		if ph >= PHASES.size():
			for k in 2: print("FILM %s ended at %s" % ["before" if k == 0 else "now", bodies[k].global_position - Vector3(k * GAP, 0, 0)])
			quit(0); return true
	for p in players:
		match PHASES[ph]:
			"settle", "stand", "stop": p.call(&"set_move", Vector2.ZERO, false)
			"walk": p.call(&"set_move", Vector2(0, 1), false)
			"turn": p.call(&"set_move", Vector2(1, 0), false)
			"run": p.call(&"set_move", Vector2(0, -1), true)
	return false
