extends Node3D
## Probe 685, stage 0 step 1 of reports/FOUNDATION PLAN.md: PROVE THE WAY TO MEASURE. Not a game, nothing of the game.
##
## The question: can a fast phone (the Redmi) tell us what one drawing of a light scene costs with its clocks held up?
## A light scene alone cannot be timed there: the phone lowers its graphics clock whenever it still makes its frames
## (docs/DRAW_CENSUS.md). So the picture is drawn several times in each frame (copies), which keeps the graphics chip
## busy, and the time of ONE copy is read from the engine's own per-viewport timer. Helper threads keep the big cores
## busy so the processor clock stays up too, and a fixed piece of work is timed each frame to see whether it does.
##
## One launch = the segments of PLAN, 4 s each, about 35 s in all. Every segment prints one line "PROBE seg ...".
## The same launch is made three times by run.sh; the method is proven if the three agree.
##
## What it CANNOT see: whether a Mali chip under this load behaves like an Adreno 610 (the 10 to 14 times ratio is from
## public scores of other programs); heat over minutes; anything about the game's own systems.

const TRIS_TARGET := 100000     # the plan's picture (section 2.3) is 104,000; boxes come in twelves
const DRAWS := 110
const LINES := 540              # drawn height of the 3D picture
const SETTLE_S := 1.0
const SEG_S := 3.0
## each segment: copies of the picture drawn each frame, helper threads running.
## First four: does the fixed work take the same time whatever the helpers (1 copy)? Last four: does the time of one
## copy stop falling once the chip is kept busy (14, 18, 24 copies), and is 14 the same when asked again?
const PLAN := [[1, 0], [1, 1], [1, 2], [1, 3], [14, 1], [18, 1], [24, 1], [14, 1]]
const WORK_N := 20000

var _rs := RenderingServer
var _cam: Camera3D
var _buf := Vector2i(1200, 540)
var _subs: Array[SubViewport] = []
var _threads: Array[Thread] = []
var _spin_run := false
var _spin_n := 0
var _collect := false
var _last_us := 0
var _frame_ms: PackedFloat32Array = []
var _gpu_main: PackedFloat32Array = []
var _gpu_copy: PackedFloat32Array = []     # mean of the extra copies in one frame
var _gpu_sum: PackedFloat32Array = []
var _cpu_draw: PackedFloat32Array = []     # the draw thread's time for all copies in one frame
var _work_ms: PackedFloat32Array = []
var _draws := 0
var _prims := 0
var _clock_lo: Dictionary = {}
var _clock_hi: Dictionary = {}


func _say(s: String) -> void:
	print("PROBE " + s)


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var win := get_window().size
	var h := mini(win.x, win.y)
	var w := maxi(win.x, win.y)
	var s := clampf(float(LINES) / float(h), 0.1, 1.0)
	get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	get_viewport().scaling_3d_scale = s
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	_buf = Vector2i(int(round(w * s)), int(round(h * s)))
	_rs.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var tris := _build_world()
	_say("start engine=%s debug=%s model=%s screen=%dx%d drawn=%dx%d vsync_mode=%d tris_built=%d draws_built=%d" % [
		Engine.get_version_info().string, str(OS.is_debug_build()), OS.get_model_name(), w, h, _buf.x, _buf.y,
		DisplayServer.window_get_vsync_mode(), tris, DRAWS + 1])
	_run()


func _run() -> void:
	await get_tree().create_timer(2.0).timeout
	var n := 0
	for seg in PLAN:
		n += 1
		_set_copies(int(seg[0]))
		_set_spin(int(seg[1]))
		await get_tree().create_timer(SETTLE_S).timeout
		_begin()
		await get_tree().create_timer(SEG_S).timeout
		_end(n, int(seg[0]), int(seg[1]))
	_set_spin(0)
	_say("done")
	await get_tree().create_timer(0.5).timeout
	get_tree().quit()


# ---------------------------------------------------------------- the scene: a street canyon of boxes
func _build_world() -> int:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.55, 0.7, 0.9)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.6, 0.65, 0.7)
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, 35.0, 0.0)
	sun.shadow_enabled = false
	add_child(sun)
	_cam = Camera3D.new()
	_cam.fov = 60.0
	_cam.far = 400.0
	_cam.position = Vector3(0.0, 1.6, 0.0)      # eye height, looking down the street (-Z)
	add_child(_cam)
	_cam.current = true

	# one colour texture with mipmaps: blocks of different greys, so the read is a real one
	var img := Image.create(512, 512, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 685
	for by in 32:
		for bx in 32:
			var g := rng.randf_range(0.45, 0.95)
			img.fill_rect(Rect2i(bx * 16, by * 16, 16, 16), Color(g, g * rng.randf_range(0.9, 1.0), g * rng.randf_range(0.8, 1.0)))
	img.generate_mipmaps()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://probe.gdshader")
	mat.set_shader_parameter("tex", ImageTexture.create_from_image(img))

	# one "front": a 12 x 10 m wall slab with 75 relief boxes on it = 76 boxes = 912 triangles
	var boxes := maxi(1, int(round(float(TRIS_TARGET) / float(DRAWS) / 12.0)))
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var UV := PackedVector2Array()
	var C := PackedColorArray()
	var I := PackedInt32Array()
	_add_box(Vector3(0.0, 5.0, -0.25), Vector3(12.0, 10.0, 0.5), Color(0.9, 0.9, 0.9), V, N, UV, C, I)
	var cols := 15
	var k := 0
	while k < boxes - 1:
		var cx := -5.6 + float(k % cols) * 0.8
		var cy := 1.0 + float(k / cols) * 1.9
		var shade := 0.6 + 0.4 * float((k * 7) % 5) / 4.0
		_add_box(Vector3(cx, cy, 0.125), Vector3(0.6, 1.5, 0.25), Color(shade, shade, shade), V, N, UV, C, I)
		k += 1
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV] = UV
	arr[Mesh.ARRAY_COLOR] = C
	arr[Mesh.ARRAY_INDEX] = I
	var huge := AABB(Vector3(-2000.0, -2000.0, -2000.0), Vector3(4000.0, 4000.0, 4000.0))
	for i in DRAWS:
		# a mesh of its own for every draw: the engine joins instances of ONE mesh into one draw, which would hide the count
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		m.surface_set_material(0, mat)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.custom_aabb = huge      # never culled: the budget counts what is sent to be drawn
		var slot := i / 2
		var left := (i % 2) == 0
		mi.position = Vector3(-7.0 if left else 7.0, float(slot / 11) * 10.0, -12.0 - float(slot % 11) * 12.0)
		mi.rotation.y = deg_to_rad(90.0 if left else -90.0)      # the front faces the street (14 m wide)
		add_child(mi)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400.0, 400.0)
	pm.material = mat
	ground.mesh = pm
	add_child(ground)
	return DRAWS * boxes * 12 + 2


func _add_box(c: Vector3, s: Vector3, col: Color, V: PackedVector3Array, N: PackedVector3Array, UV: PackedVector2Array,
		C: PackedColorArray, I: PackedInt32Array) -> void:
	# six faces; for each: its normal n and two edges u, v with u x v = n. Godot's front faces wind clockwise.
	var X := Vector3.RIGHT
	var Y := Vector3.UP
	var Z := Vector3.BACK
	var faces := [[X, Y, Z], [-X, Z, Y], [Y, Z, X], [-Y, X, Z], [Z, X, Y], [-Z, Y, X]]
	var h := s * 0.5
	for f in faces:
		var n: Vector3 = f[0]
		var u: Vector3 = f[1]
		var v: Vector3 = f[2]
		var hn := absf(n.dot(h))
		var hu := absf(u.dot(h))
		var hv := absf(v.dot(h))
		var b := V.size()
		var o := c + n * hn
		V.append(o - u * hu - v * hv)
		V.append(o + u * hu - v * hv)
		V.append(o + u * hu + v * hv)
		V.append(o - u * hu + v * hv)
		for j in 4:
			N.append(n)
			C.append(col)
		UV.append(Vector2(0.0, 0.0))
		UV.append(Vector2(hu * 0.5, 0.0))
		UV.append(Vector2(hu * 0.5, hv * 0.5))
		UV.append(Vector2(0.0, hv * 0.5))
		I.append_array(PackedInt32Array([b, b + 2, b + 1, b, b + 3, b + 2]))


# ---------------------------------------------------------------- the load
func _set_copies(n: int) -> void:
	while _subs.size() < n - 1:
		var sv := SubViewport.new()
		sv.size = _buf
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		sv.msaa_3d = Viewport.MSAA_DISABLED
		add_child(sv)                       # no world of its own: it draws this scene
		var cam := Camera3D.new()
		cam.fov = _cam.fov
		cam.far = _cam.far
		sv.add_child(cam)
		cam.global_transform = _cam.global_transform
		cam.current = true
		_rs.viewport_set_measure_render_time(sv.get_viewport_rid(), true)
		_subs.append(sv)
	while _subs.size() > maxi(0, n - 1):
		var last: SubViewport = _subs.pop_back()
		last.queue_free()


func _set_spin(n: int) -> void:
	if n == _spin_n:
		return
	_spin_run = false
	for t in _threads:
		t.wait_to_finish()
	_threads.clear()
	_spin_n = n
	_spin_run = n > 0
	for i in n:
		var t := Thread.new()
		t.start(_spin_loop)
		_threads.append(t)


func _spin_loop() -> void:
	var x := 0
	while _spin_run:
		x += 1


func _work() -> float:
	var t := Time.get_ticks_usec()
	var s := 0.0
	for i in WORK_N:
		s += sqrt(float(i)) * 0.5
	return float(Time.get_ticks_usec() - t) / 1000.0


# ---------------------------------------------------------------- measuring
func _begin() -> void:
	_frame_ms.clear()
	_gpu_main.clear()
	_gpu_copy.clear()
	_gpu_sum.clear()
	_cpu_draw.clear()
	_work_ms.clear()
	_clock_lo.clear()
	_clock_hi.clear()
	_last_us = Time.get_ticks_usec()
	_collect = true


func _process(_dt: float) -> void:
	if not _collect:
		return
	var now := Time.get_ticks_usec()
	_frame_ms.append(float(now - _last_us) / 1000.0)
	_last_us = now
	var rid := get_viewport().get_viewport_rid()
	var gm := _rs.viewport_get_measured_render_time_gpu(rid)
	var cd := _rs.viewport_get_measured_render_time_cpu(rid)
	var gs := 0.0
	for sv in _subs:
		var r := sv.get_viewport_rid()
		gs += _rs.viewport_get_measured_render_time_gpu(r)
		cd += _rs.viewport_get_measured_render_time_cpu(r)
	_gpu_main.append(gm)
	if _subs.size() > 0:
		_gpu_copy.append(gs / float(_subs.size()))
	_gpu_sum.append(gm + gs)
	_cpu_draw.append(cd)
	_work_ms.append(_work())
	_draws = _rs.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	_prims = _rs.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	if _frame_ms.size() % 20 == 0:
		_read_clocks()


func _read_clocks() -> void:
	# the processor clock of each group of cores, if the phone lets an app read it (run.sh also reads it from the PC)
	for p in 8:
		var f := FileAccess.open("/sys/devices/system/cpu/cpufreq/policy%d/scaling_cur_freq" % p, FileAccess.READ)
		if f == null:
			continue
		var khz := int(f.get_as_text().strip_edges())
		_clock_lo[p] = mini(int(_clock_lo.get(p, khz)), khz)
		_clock_hi[p] = maxi(int(_clock_hi.get(p, khz)), khz)


func _med(a: PackedFloat32Array) -> float:
	if a.is_empty():
		return -1.0
	var b := a.duplicate()
	b.sort()
	return b[b.size() / 2]


func _p95(a: PackedFloat32Array) -> float:
	if a.is_empty():
		return -1.0
	var b := a.duplicate()
	b.sort()
	return b[mini(b.size() - 1, int(float(b.size()) * 0.95))]


func _end(n: int, copies: int, spin: int) -> void:
	_collect = false
	var clocks := ""
	for p in _clock_lo.keys():
		clocks += " cpu%d=%d..%d" % [p, int(_clock_lo[p]) / 1000, int(_clock_hi[p]) / 1000]
	if clocks == "":
		clocks = " cpu=unreadable_from_app"
	var frames := _frame_ms.size()
	_say("seg %d copies=%d spin=%d frames=%d fps=%.1f frame_ms med=%.2f p95=%.2f | gpu_ms one_copy=%.3f main=%.3f all=%.2f all_p95=%.2f | draw_cpu_ms all=%.2f | work_ms med=%.3f p95=%.3f | draws=%d tris=%d | MHz%s" % [
		n, copies, spin, frames, float(frames) / SEG_S, _med(_frame_ms), _p95(_frame_ms),
		_med(_gpu_copy) if copies > 1 else _med(_gpu_main), _med(_gpu_main), _med(_gpu_sum), _p95(_gpu_sum),
		_med(_cpu_draw), _med(_work_ms), _p95(_work_ms), _draws, _prims, clocks])
