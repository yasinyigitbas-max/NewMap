extends SceneTree
## mesh_pack.gd -- <in_prefix> <out.res> [<doors.json>]: a mesh_dump-format mesh -> ArrayMesh .res (positions, normals,
## tangents, UV, UV2, indices: the old cars' layout), with the metas it was dumped with. With doors.json (the body):
## (--tangents: Godot makes the tangents.) adds the meta "doors" = {l: {hinge, max_angle_deg}, r: ...} and "cabin" = {lo, hi} for CityCar.

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[0] + ".json"))
	var raw := FileAccess.get_file_as_bytes(a[0] + ".bin")
	var nv := int(j["verts"])
	var ni := int(j["indices"])
	var buf := StreamPeerBuffer.new()
	buf.data_array = raw
	var P := PackedVector3Array(); var N := PackedVector3Array(); var T := PackedFloat32Array()
	var U := PackedVector2Array(); var U2 := PackedVector2Array(); var I := PackedInt32Array()
	P.resize(nv); N.resize(nv); T.resize(nv * 4); U.resize(nv); U2.resize(nv); I.resize(ni)
	for i in nv:
		P[i] = Vector3(buf.get_float(), buf.get_float(), buf.get_float())
		N[i] = Vector3(buf.get_float(), buf.get_float(), buf.get_float())
		for k in 4: T[i * 4 + k] = buf.get_float()
		U[i] = Vector2(buf.get_float(), buf.get_float())
		U2[i] = Vector2(buf.get_float(), buf.get_float())
	for i in ni: I[i] = buf.get_32()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = P; arr[Mesh.ARRAY_NORMAL] = N; arr[Mesh.ARRAY_TANGENT] = T
	arr[Mesh.ARRAY_TEX_UV] = U; arr[Mesh.ARRAY_TEX_UV2] = U2; arr[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new()
	# --glass_from=<k>: indices from k on are the windows: a second surface (CityCar draws it with car_glass.gdshader)
	var gf := -1
	for x in a:
		if x.begins_with("--glass_from="): gf = int(x.substr(13))
	var ranges := [[0, ni]] if gf <= 0 or gf >= ni else [[0, gf], [gf, ni]]
	for rg in ranges:
		var sa := arr.duplicate()
		sa[Mesh.ARRAY_INDEX] = I.slice(rg[0], rg[1])
		if "--tangents" in a:
			# (Godot's own MikkTSpace on Godot's UVs: what its normal mapping expects; for meshes made outside Godot)
			var st := SurfaceTool.new()
			st.create_from_arrays(sa)
			st.generate_tangents()
			sa = st.commit_to_arrays()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sa)
	if ranges.size() == 2: m.set_meta("glass_surface", 1)
	var metas: Dictionary = j.get("metas", {})
	for k in metas: m.set_meta(k, str_to_var(metas[k]))
	for extra in a.slice(2):
		if extra.begins_with("--meta="):    # --meta=<json file>: more metas (wheels of a new car, vtex ...)
			var mj: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(extra.substr(7)))
			for k in mj:
				var v = mj[k]
				if k == "wheels":   # [{center: [x,y,z], radius}] -> Vector3 centres, as the old cars' meshes have them
					var wl := []
					for w in v: wl.append({"center": Vector3(w["center"][0], w["center"][1], w["center"][2]), "radius": float(w["radius"])})
					v = wl
				m.set_meta(k, v)
	if a.size() > 2 and a[2].ends_with(".json") and not a[2].begins_with("--"):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[2]))
		var doors := {}
		for sd in d["doors"]:
			var h: Array = d["doors"][sd]["hinge"]
			doors[sd] = {"hinge": Vector3(h[0], h[1], h[2]), "max_angle_deg": float(d["doors"][sd]["max_angle_deg"])}
		m.set_meta("doors", doors)
		if d.get("parts") != null and (d["parts"] as Dictionary).size() > 0:   # (28 Nov) the crash parts: pivot, axis, bounds
			var parts := {}
			for nm in d["parts"]:
				var q: Dictionary = d["parts"][nm]
				var pv: Array = q["pivot"]; var ax: Array = q["axis"]; var lo: Array = q["lo"]; var hi: Array = q["hi"]
				parts[nm] = {"pivot": Vector3(pv[0], pv[1], pv[2]), "axis": Vector3(ax[0], ax[1], ax[2]), "lo": Vector3(lo[0], lo[1], lo[2]), "hi": Vector3(hi[0], hi[1], hi[2])}
			m.set_meta("parts", parts)
		if d.get("cabin") != null:
			var c: Dictionary = d["cabin"]
			m.set_meta("cabin", {"lo": Vector3(c["lo"][0], c["lo"][1], c["lo"][2]), "hi": Vector3(c["hi"][0], c["hi"][1], c["hi"][2])})
	var err := ResourceSaver.save(m, a[1], ResourceSaver.FLAG_COMPRESS)
	print("PACKED ", a[1], " verts=", nv, " tris=", ni / 3, " err=", err, " metas=", m.get_meta_list())
	quit()
