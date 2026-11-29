extends SceneTree
## mesh_dump_all.gd -- <in.res> <out_prefix>: every surface of an ArrayMesh, one after the other, in mesh_dump.gd's format
## (<out>.json + <out>.bin), the json also telling where each surface's indices start ("surface_starts"). For recut_doors.py
## (29 Nov): the installed CityCar meshes have their windows as surface 1.

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var m := load(a[0]) as ArrayMesh
	var buf := StreamPeerBuffer.new()
	var ibuf := StreamPeerBuffer.new()
	var nv := 0
	var ni := 0
	var starts := []
	for s in m.get_surface_count():
		var arr := m.surface_get_arrays(s)
		var P: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var T: PackedFloat32Array = arr[Mesh.ARRAY_TANGENT]
		var U: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
		var U2: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV2]
		var I: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
		for i in P.size():
			buf.put_float(P[i].x); buf.put_float(P[i].y); buf.put_float(P[i].z)
			buf.put_float(N[i].x); buf.put_float(N[i].y); buf.put_float(N[i].z)
			for k in 4: buf.put_float(T[i * 4 + k] if T.size() == P.size() * 4 else 0.0)
			buf.put_float(U[i].x); buf.put_float(U[i].y)
			buf.put_float(U2[i].x if U2.size() == P.size() else 0.0); buf.put_float(U2[i].y if U2.size() == P.size() else 0.0)
		starts.append(ni)
		for i in I: ibuf.put_32(i + nv)
		nv += P.size()
		ni += I.size()
	var f := FileAccess.open(a[1] + ".bin", FileAccess.WRITE); f.store_buffer(buf.data_array); f.store_buffer(ibuf.data_array); f.close()
	var metas := {}
	for k in m.get_meta_list(): metas[k] = var_to_str(m.get_meta(k))
	var j := {"verts": nv, "indices": ni, "format": m.surface_get_format(0), "metas": metas, "surface_starts": starts}
	f = FileAccess.open(a[1] + ".json", FileAccess.WRITE); f.store_string(JSON.stringify(j, " ")); f.close()
	print("DUMPED ", a[0], " verts=", nv, " idx=", ni, " surfaces=", starts)
	quit()
