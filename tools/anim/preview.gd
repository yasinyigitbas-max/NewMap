extends SceneTree
## A film of a take made by tools/anim (or brought back from Cascadeur), for Yasin to judge: his character on a gridded
## floor (50 cm squares, 10 cm lines: they show whether a planted foot stays put), seen from his left side, the whole
## body in view, the camera riding along with his hips from the first frame. Needs a window (the renderer); Godot's
## Movie Maker writes the video at exactly 30 frames a second:
##   godot --path . --rendering-method mobile --resolution 960x540 --fixed-fps 30 --write-movie OUT/anim/walk.avi
##         -s res://tools/anim/preview.gd -- --take=walk [--sheet=31,62]
## With --sheet=A,B it also writes OUT/anim/<take>_sheet.png: frames A..B in 8 steps on one picture (4 x 2).
var take := "walk"
var close := false      # --close: the feet, at floor level
var sheet_a := -1
var sheet_b := -1
var ap: AnimationPlayer
var anim: Animation
var hips_track := -1
var cam: Camera3D
var frame := 0
var shots: Array[Image] = []

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--take="): take = a.substr(7)
		if a == "--close": close = true
		if a.begins_with("--sheet="):
			var ab := a.substr(8).split(",")
			sheet_a = int(ab[0]); sheet_b = int(ab[1])
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file(ProjectSettings.globalize_path("res://OUT/anim/%s.glb" % take), state)
	if err != OK:
		print("PREVIEW cannot read OUT/anim/%s.glb: %s" % [take, error_string(err)]); quit(1); return
	var scene: Node3D = doc.generate_scene(state)
	get_root().add_child(scene)
	ap = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var nm: StringName = ap.get_animation_list()[0]
	anim = ap.get_animation(nm)
	for t in anim.get_track_count():
		if anim.track_get_type(t) == Animation.TYPE_POSITION_3D and (String(anim.track_get_path(t)).ends_with("mixamorig_Hips") or String(anim.track_get_path(t)).ends_with(":pelvis")):
			hips_track = t
	ap.play(nm)
	ap.pause()
	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(80, 80)
	floor_mi.mesh = pm
	floor_mi.position = Vector3(0, 0, 30)
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode unshaded;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 g = w.xz;
	vec2 f1 = abs(fract(g * 2.0 + 0.5) - 0.5) / fwidth(g * 2.0);
	vec2 f2 = abs(fract(g * 10.0 + 0.5) - 0.5) / fwidth(g * 10.0);
	float l1 = 1.0 - clamp(min(f1.x, f1.y), 0.0, 1.0);
	float l2 = 1.0 - clamp(min(f2.x, f2.y), 0.0, 1.0);
	ALBEDO = vec3(0.66) - l1 * 0.38 - l2 * 0.10;
}"""
	var mat := ShaderMaterial.new(); mat.shader = sh
	floor_mi.material_override = mat
	get_root().add_child(floor_mi)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 60, 0)
	get_root().add_child(sun)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.78, 0.8, 0.84)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.7, 0.7, 0.72)
	env.environment = e
	get_root().add_child(env)
	cam = Camera3D.new()
	cam.fov = 40.0
	get_root().add_child(cam)
	cam.current = true
	_pose(0)

func _process(_delta: float) -> bool:
	# the picture on screen now is the pose set on the previous frame
	if sheet_a >= 0 and frame - 1 >= sheet_a and frame - 1 <= sheet_b and (frame - 1 - sheet_a) % maxi((sheet_b - sheet_a) / 7, 1) == 0 and shots.size() < 8:
		shots.append(get_root().get_texture().get_image())
	if frame / 30.0 > anim.length:
		if shots.size() > 0: _sheet()
		print("PREVIEW %d frames of %s" % [frame, take])
		return true
	_pose(frame)
	frame += 1
	return false

func _pose(f: int) -> void:
	var t := f / 30.0
	ap.seek(t, true)
	var hp := anim.position_track_interpolate(hips_track, t) if hips_track >= 0 else Vector3.ZERO
	cam.global_position = Vector3(hp.x + 1.7, 0.32, hp.z) if close else Vector3(hp.x + 4.2, 0.9, hp.z)
	cam.look_at(Vector3(hp.x, 0.2, hp.z) if close else Vector3(hp.x, 0.85, hp.z), Vector3.UP)

func _sheet() -> void:
	var w := shots[0].get_width() / 2
	var h := shots[0].get_height() / 2
	var big := Image.create(w * 4, h * 2, false, shots[0].get_format())
	for i in shots.size():
		var s := shots[i].duplicate() as Image
		s.resize(w, h)
		big.blit_rect(s, Rect2i(0, 0, w, h), Vector2i((i % 4) * w, (i / 4) * h))
	big.save_png(ProjectSettings.globalize_path("res://OUT/anim/%s%s_sheet.png" % [take, "_feet" if close else ""]))
