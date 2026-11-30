## Helpers for the story-art preview sheets: a lit stage, a camera, a caption, capture one cell, glue cells into a
## sheet. Run sheets with a real renderer (lavapipe in the cloud: xvfb-run -a godot --rendering-driver vulkan).
## No shadows in the cloud (lavapipe breaks them), so the sheets have none.
extends RefCounted

var tree: SceneTree
var root: Node3D
var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var label: Label
var cells: Array[Image] = []

func _init(t: SceneTree, bg := Color(0.62, 0.72, 0.80)) -> void:
	tree = t
	root = Node3D.new()
	tree.root.add_child(root)
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = bg
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.66, 0.72)
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	root.add_child(we)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.light_energy = 1.25
	root.add_child(sun)
	cam = Camera3D.new()
	cam.fov = 32
	cam.near = 0.01
	cam.far = 4000
	root.add_child(cam)
	cam.current = true
	var cl := CanvasLayer.new()
	tree.root.add_child(cl)
	label = Label.new()
	label.position = Vector2(6, 4)
	label.add_theme_font_size_override("font_size", 14)
	label.add_theme_color_override("font_color", Color(0.05, 0.05, 0.08))
	label.add_theme_color_override("font_outline_color", Color(1, 1, 1, 0.8))
	label.add_theme_constant_override("outline_size", 4)
	cl.add_child(label)

func look(from: Vector3, at: Vector3) -> void:
	cam.global_position = from
	cam.look_at(at, Vector3.UP if absf((at - from).normalized().y) < 0.99 else Vector3.FORWARD)

func orbit(at: Vector3, dist: float, yaw_deg: float, pitch_deg: float) -> void:
	var y := deg_to_rad(yaw_deg); var p := deg_to_rad(pitch_deg)
	look(at + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * dist, at)

func shoot(caption: String) -> void:
	label.text = caption
	await tree.process_frame
	await RenderingServer.frame_post_draw
	await tree.process_frame
	await RenderingServer.frame_post_draw
	var img := tree.root.get_texture().get_image()
	img.convert(Image.FORMAT_RGB8)
	cells.append(img)

func save_sheet(path: String, cols: int) -> void:
	if cells.is_empty():
		return
	var w := cells[0].get_width(); var h := cells[0].get_height()
	var rows := int(ceil(float(cells.size()) / cols))
	var sheet := Image.create(w * cols, h * rows, false, Image.FORMAT_RGB8)
	sheet.fill(Color(0.2, 0.2, 0.2))
	for i in cells.size():
		sheet.blit_rect(cells[i], Rect2i(0, 0, w, h), Vector2i((i % cols) * w, (i / cols) * h))
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	sheet.save_png(path)
	print("SHEET ", path, " ", sheet.get_width(), "x", sheet.get_height(), " cells=", cells.size())
	cells.clear()

static func arg(name: String, def := "") -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--" + name + "="):
			return a.substr(name.length() + 3)
	return def
