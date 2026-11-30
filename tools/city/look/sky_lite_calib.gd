extends SceneTree
## SKY LITE calibration (30 Nov 2026, reports/SKY REFLECTION.md): balls of every roughness and metalness under the
## look's real sky, drawn the engine's way (its radiance map: "A") and the lite way (rt_sky_lite.gdshaderinc: "B"),
## and the engine's way with no sky reflection at all ("C", what is at stake). Linear light (an HDR view), no sun and
## no fog (only the ambient and the sky reflection differ), no grade. Prints per ball the lite way's error and the
## reflection's share, both in % of the engine's light, and saves the pictures to --out=DIR.
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/look/sky_lite_calib.gd -- --out=DIR [--presets=day,golden,night,overcast] [--weather=rain]
const Look := preload("res://tools/city/look/look.gd")
const ROUGH := [0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9]
const ROWS := [["grey", Color(0.5, 0.5, 0.5), 0.0], ["dark", Color(0.12, 0.12, 0.12), 0.0], ["metal", Color(0.75, 0.75, 0.75), 1.0]]
const SIZE := Vector2i(1120, 520)

var look: Node
var vp: SubViewport
var cam: Camera3D
var balls: Array = []     # [MeshInstance3D, plain material, lite material, row, col]
var out := "user://sky_lite_calib"

func _init() -> void:
	_run.call_deferred()

func _arg(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + k + "="): return a.split("=", true, 1)[1]
	return d

func _run() -> void:
	out = _arg("out", out); DirAccess.make_dir_recursive_absolute(out)
	look = Look.new(); look.sea = false; look.glow = false; look.weather = _arg("weather", "")
	root.add_child(look)
	vp = SubViewport.new(); vp.size = SIZE; vp.use_hdr_2d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	cam = Camera3D.new(); cam.fov = 40.0; vp.add_child(cam); cam.position = Vector3(0, 2.6, 13); cam.look_at(Vector3(0, 1.6, 0))
	var sh: Shader = load("res://tools/city/look/sky_lite_calib.gdshader")
	var lite := Shader.new(); lite.code = sh.code.replace("shader_type spatial;", "shader_type spatial;\n#define CK_SKY_LITE")
	var sm := SphereMesh.new(); sm.radius = 0.85; sm.height = 1.7; sm.radial_segments = 64; sm.rings = 32
	for r in ROWS.size():
		for c in ROUGH.size():
			var mi := MeshInstance3D.new(); mi.mesh = sm; mi.position = Vector3((c - 3) * 2.0, 3.6 - r * 1.9, 0)
			var mats: Array = []
			for s: Shader in [sh, lite]:
				var m := ShaderMaterial.new(); m.shader = s
				m.set_shader_parameter(&"alb", ROWS[r][1]); m.set_shader_parameter(&"rough", ROUGH[c]); m.set_shader_parameter(&"metal", ROWS[r][2])
				mats.append(m)
			mi.material_override = mats[0]; root.add_child(mi); balls.append([mi, mats[0], mats[1], r, c])
	if _arg("scene", "balls") == "wall":      # a street: a long wall on the left and the ground, seen at grazing angles (walls along a street)
		for b: Array in balls: (b[0] as Node3D).visible = false
		cam.position = Vector3(0, 1.6, 10); cam.look_at(Vector3(0, 1.6, -30))
		for spec: Array in [[Vector3(-4, 6, -20), Vector3(0, 0, deg_to_rad(-90)), Vector2(12, 60), Color(0.55, 0.5, 0.45)], [Vector3(0, 0, -20), Vector3.ZERO, Vector2(30, 60), Color(0.1, 0.1, 0.1)]]:
			var pm := PlaneMesh.new(); pm.size = spec[2]
			var mi2 := MeshInstance3D.new(); mi2.mesh = pm; mi2.position = spec[0]; mi2.rotation = spec[1]
			var mats2: Array = []
			var bm := _arg("mat", "")      # --mat=res://.../lib/mat_bldg_*.tres: a baked city material on the wall (its own way and its CK_SKY_LITE variant)
			if bm != "" and spec[3] != Color(0.1, 0.1, 0.1):
				var src: ShaderMaterial = load(bm)
				var lsh := Shader.new(); lsh.code = src.shader.code.replace("#include \"rt_", "#include \"res://map_dc/coronado/city_kit/shaders/rt/rt_").replace("shader_type spatial;", "shader_type spatial;\n#define CK_SKY_LITE")
				var ml := src.duplicate() as ShaderMaterial; ml.shader = lsh
				mats2 = [src, ml]
				pm.size = Vector2(12, 60) / 4.0; mi2.scale = Vector3(4, 1, 4)
			else:
				for s2: Shader in [sh, lite]:
					var m2 := ShaderMaterial.new(); m2.shader = s2; m2.set_shader_parameter(&"alb", spec[3]); m2.set_shader_parameter(&"rough", float(_arg("rough", "0.6"))); mats2.append(m2)
			mi2.material_override = mats2[0]; root.add_child(mi2); balls.append([mi2, mats2[0], mats2[1], -1, -1])
	for p: String in _arg("presets", "day,golden,night,overcast").split(","):
		await _one(p)
	print("CALIB done ", out)
	quit()

func _mats(lite_on: bool) -> void:
	for b: Array in balls: (b[0] as MeshInstance3D).material_override = b[2] if lite_on else b[1]

func _grab() -> Image:
	for i in 24: await process_frame
	await RenderingServer.frame_post_draw
	return vp.get_texture().get_image()

func _one(p: String) -> void:
	if p == "day": look.preset = ""; look.set_night(0.0)
	else: look.set_preset(p)
	var env: Environment = look.env
	env.fog_enabled = false; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0; env.adjustment_enabled = false
	look.sun.visible = false
	env.reflected_light_source = Environment.REFLECTION_SOURCE_BG
	_mats(false); var a: Image = await _grab()
	_mats(true); var b: Image = await _grab()
	_mats(false); env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; var c: Image = await _grab()
	env.reflected_light_source = Environment.REFLECTION_SOURCE_BG
	var dm: PackedVector3Array = look.lite_domes
	print("CALIB %s%s domes hi=%s lo=%s dn=%s" % [p, "_" + look.weather if look.weather != "" else "", str(dm[0]), str(dm[1]), str(dm[2])])
	var lines := []
	if _arg("scene", "balls") == "wall":
		for reg: Array in [["wall", Rect2i(0, 120, 330, 330)], ["ground", Rect2i(380, 330, 360, 180)]]:
			var sa := 0.0; var sb := 0.0; var sc := 0.0
			var rr: Rect2i = reg[1]
			for y in range(rr.position.y, rr.end.y):
				for x in range(rr.position.x, rr.end.x):
					sa += _lum(a.get_pixel(x, y)); sb += _lum(b.get_pixel(x, y)); sc += _lum(c.get_pixel(x, y))
			lines.append("CALIB %s %s rough=%s lite-engine %+.1f %% | reflection share %.0f %%" % [p, reg[0], _arg("rough", "0.6"), 100.0 * (sb - sa) / sa, 100.0 * (sa - sc) / sa])
	for r in (ROWS.size() if _arg("scene", "balls") == "balls" else 0):
		var errs := []; var refl := []
		for col in ROUGH.size():
			var b0: Array = balls[r * ROUGH.size() + col]
			var ctr := cam.unproject_position((b0[0] as Node3D).global_position)
			var rp := cam.unproject_position((b0[0] as Node3D).global_position + Vector3(0.85, 0, 0)).x - ctr.x
			var sa := 0.0; var sb := 0.0; var sc := 0.0; var sd := 0.0; var n := 0
			for y in range(int(ctr.y - rp * 0.8), int(ctr.y + rp * 0.8)):
				for x in range(int(ctr.x - rp * 0.8), int(ctr.x + rp * 0.8)):
					if Vector2(x, y).distance_to(ctr) > rp * 0.8: continue
					var la := _lum(a.get_pixel(x, y)); var lb := _lum(b.get_pixel(x, y))
					sa += la; sb += lb; sc += _lum(c.get_pixel(x, y)); sd += absf(lb - la); n += 1
			errs.append("%+5.1f/%4.1f" % [100.0 * (sb - sa) / maxf(sa, 1e-6), 100.0 * sd / maxf(sa, 1e-6)])
			refl.append("%4.0f" % (100.0 * (sa - sc) / maxf(sa, 1e-6)))
		lines.append("CALIB %s %-5s lite-engine mean/abs %%: %s | reflection share %%: %s" % [p, ROWS[r][0], " ".join(errs), " ".join(refl)])
	for l in lines: print(l)
	var tag: String = p + ("_" + look.weather if look.weather != "" else "")
	for pair: Array in [["engine", a], ["lite", b], ["noreflect", c]]:
		var im: Image = (pair[1] as Image).duplicate(); im.convert(Image.FORMAT_RGBF)
		im.linear_to_srgb(); im.convert(Image.FORMAT_RGB8); im.save_png(out.path_join("calib_%s_%s.png" % [tag, pair[0]]))

func _lum(c: Color) -> float:
	return c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722
