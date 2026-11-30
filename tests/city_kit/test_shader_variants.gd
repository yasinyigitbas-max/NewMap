extends SceneTree
## Every rt shader's define variants, made by the streamer's own CityStream.shader_variant() (native/src/city_stream.cpp),
## compiled on the real renderer (30 Nov: rt_bldg's variants failed on every GPU with "Tokenizer: Unknown character
## #35: '#'", because the variant maker also prefixed rt_bldg's absolute include of rt_city_light). A compile error is
## an engine ERROR line in the log; this test counts the uniforms each variant exposes (0 = it did not compile).
##   xvfb-run -a godot --path . --render-thread safe --rendering-method mobile --rendering-driver vulkan -s res://tests/city_kit/test_shader_variants.gd
## Prints "VARIANTS PASS" or "VARIANTS FAIL n".
const RT := "res://map_dc/coronado/city_kit/shaders/rt/"
const CASES := [["rt_bldg.gdshader", ["CK_CHEAP"]], ["rt_bldg.gdshader", ["CK_TIERS"]], ["rt_prop_inst.gdshader", ["CK_CHEAP"]],
	["rt_prop_merged.gdshader", ["CK_TIERS"]], ["rt_foliage_inst_cut.gdshader", ["CK_CHEAP"]], ["rt_foliage_merged_cut.gdshader", ["CK_OPAQUE"]],
	["rt_far_solid.gdshader", ["CK_TIERS"]], ["rt_far_cut.gdshader", ["CK_TIERS"]]]

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var st: Node3D = ClassDB.instantiate(&"CityStream")
	var cam := Camera3D.new(); root.add_child(cam); cam.position = Vector3(0, 0, 3)
	var fails := 0; var made: Array = []
	for c: Array in CASES:
		var plain: Shader = load(RT + String(c[0]))
		var v: Shader = st.shader_variant(plain, PackedStringArray(c[1]))
		var m := ShaderMaterial.new(); m.shader = v
		var mi := MeshInstance3D.new(); mi.mesh = QuadMesh.new(); mi.material_override = m; root.add_child(mi)
		made.append([c, plain, v])
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw
	for e: Array in made:
		var n_plain := (e[1] as Shader).get_shader_uniform_list().size(); var n_var := (e[2] as Shader).get_shader_uniform_list().size()
		var ok := n_var > 0 and absi(n_var - n_plain) <= 2
		if not ok: fails += 1
		print("VARIANT %s %s uniforms plain=%d variant=%d %s" % [e[0][0], str(e[0][1]), n_plain, n_var, "ok" if ok else "FAIL"])
	st.free()
	print("VARIANTS PASS" if fails == 0 else "VARIANTS FAIL %d" % fails)
	quit(1 if fails > 0 else 0)
