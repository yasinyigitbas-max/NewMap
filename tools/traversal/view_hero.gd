extends SceneTree
## player_v4 (left) and another body (right, with the NPC hip fit, body_fit.gd) on the same takes of the library, side
## by side at three moments of each take: to see whether the other body plays his clips as well as he does.
## Copy to traversal_lab/tests/zz_view_hero.gd and run:
##   xvfb-run -a godot --path traversal_lab --rendering-driver vulkan -s res://tests/zz_view_hero.gd -- --out=<dir> --body=player_f1 --clips=A,B [--yaw=deg] [--at=0.2,0.5,0.8]
## (delete the zz copy afterwards: the audit fingerprints traversal_lab/)
const BodyFit := preload("res://traversal/npc/body_fit.gd")
const ArmOpen := preload("res://traversal/character/arm_open.gd")   # the lab's arm opening, 9 degrees on him (character.gd)
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	var out := "."; var clips := PackedStringArray(); var body := "player_f1"; var yaw := 35.0
	var at := PackedFloat64Array([0.15, 0.5, 0.85]); var open_her := 9.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="): out = arg.trim_prefix("--out=")
		if arg.begins_with("--clips="): clips = arg.trim_prefix("--clips=").split(",")
		if arg.begins_with("--body="): body = arg.trim_prefix("--body=")
		if arg.begins_with("--open="): open_her = float(arg.trim_prefix("--open="))
		if arg.begins_with("--yaw="): yaw = float(arg.trim_prefix("--yaw="))
		if arg.begins_with("--at="):
			at = PackedFloat64Array()
			for s in arg.trim_prefix("--at=").split(","): at.append(float(s))
	var world := Node3D.new(); root.add_child(world)
	var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.6, 0.68); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE; env.environment.ambient_light_energy = 0.7; world.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-45, 25, 0); sun.shadow_enabled = true; world.add_child(sun)
	var floor_m := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); floor_m.mesh = pm; world.add_child(floor_m)
	var lib: AnimationLibrary = load("res://traversal/character/library.res")
	var figs: Array = []
	var n := at.size()
	for i in n:
		for who in 2:
			var path := "res://traversal/character/player_v4_rooted.scn" if who == 0 else "res://traversal/npc/%s.scn" % body
			var m: Node3D = (load(path) as PackedScene).instantiate()
			world.add_child(m); m.position = Vector3((i - (n - 1) * 0.5) * 2.15 + (who - 0.5) * 1.0, 0, 0)
			var ap := AnimationPlayer.new(); m.add_child(ap); ap.add_animation_library("", lib)
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			if who == 1:
				var sk: Skeleton3D = m.get_node("Skeleton3D")
				var fit: SkeletonModifier3D = BodyFit.new(); sk.add_child(fit); fit.call(&"bind", sk)
			var arms: SkeletonModifier3D = ArmOpen.new(); arms.set(&"open_deg", 9.0 if who == 0 else open_her)
			(m.get_node("Skeleton3D") as Skeleton3D).add_child(arms)
			if who == 1 and "--clear" in OS.get_cmdline_user_args() and ClassDB.class_exists(&"TravBodyClear"):
				var bc: SkeletonModifier3D = ClassDB.instantiate(&"TravBodyClear"); (m.get_node("Skeleton3D") as Skeleton3D).add_child(bc); bc.call(&"bind", m.get_node("Skeleton3D"))
			figs.append([m, ap])
	var cam := Camera3D.new(); world.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 2.25
	cam.position = Vector3(0, 1.35, 8.0); cam.look_at(Vector3(0, 0.92, 0)); cam.make_current()
	root.size = Vector2i(900 * n, 900)
	for c in clips:
		if not lib.has_animation(c):
			print("no take ", c); continue
		var a := lib.get_animation(c)
		for k in figs.size():
			var ap: AnimationPlayer = figs[k][1]
			ap.play(c); ap.seek(a.length * at[k / 2], true); ap.advance(0.0)
			var m: Node3D = figs[k][0]
			m.rotation.y = deg_to_rad(yaw)
			# the take's own travel is taken out, so that each figure stays on its spot
			var sk: Skeleton3D = m.get_node("Skeleton3D")
			m.position = Vector3(((k / 2) - (n - 1) * 0.5) * 2.15 + ((k % 2) - 0.5) * 1.0, 0, 0)
			var hp := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("mixamorig_Hips")).origin
			m.position -= Vector3(hp.x - m.position.x, 0, hp.z - m.position.z)
		for f in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, c])
		print("shot ", c)
	quit()
