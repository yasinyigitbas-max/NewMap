extends SceneTree
## Where a baked cell's memory goes (30 Nov, Yasin: "look into where is all that memory usage going... It's way too much
## for a mobile game"). Loads cells and sums, by the node's top-level group under the cell: vertex + index bytes of every
## mesh (as the GPU holds them: the surface's own buffers, LOD index buffers included), how many meshes are shared,
## and the collision faces (Jolt keeps those in the native heap).
##   godot --headless --path . -s res://tools/city/bake/cell_mem.gd -- cell_2_1 cell_0_-3 ...
## (no names: the five biggest cells)

var seen := {}

func _mesh_bytes(m: Mesh) -> Array:
	# [vertex+attribute bytes, index bytes incl. LODs, triangles]
	var vb := 0; var ib := 0; var tris := 0
	for s in m.get_surface_count():
		var rs := RenderingServer
		var sd: Dictionary = rs.mesh_get_surface(m.get_rid(), s)
		vb += (sd.get("vertex_data", PackedByteArray()) as PackedByteArray).size()
		vb += (sd.get("attribute_data", PackedByteArray()) as PackedByteArray).size()
		vb += (sd.get("skin_data", PackedByteArray()) as PackedByteArray).size()
		var idx := (sd.get("index_data", PackedByteArray()) as PackedByteArray).size()
		ib += idx
		tris += int(sd.get("index_count", 0)) / 3 if int(sd.get("index_count", 0)) > 0 else int(sd.get("vertex_count", 0)) / 3
		for l: Dictionary in sd.get("lods", []): ib += (l.get("index_data", PackedByteArray()) as PackedByteArray).size()
	return [vb, ib, tris]

func _walk(n: Node, group: String, acc: Dictionary) -> void:
	var g := group
	var m: Mesh = null; var count := 1
	if n is MeshInstance3D: m = (n as MeshInstance3D).mesh
	elif n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh:
		var mm := (n as MultiMeshInstance3D).multimesh
		m = mm.mesh; count = mm.instance_count
		var a: Dictionary = acc.get(g, {}); a["mm_rows_b"] = int(a.get("mm_rows_b", 0)) + mm.buffer.size() * 4; acc[g] = a
	elif n is CollisionShape3D and (n as CollisionShape3D).shape is ConcavePolygonShape3D:
		var a2: Dictionary = acc.get(g, {}); a2["col_faces"] = int(a2.get("col_faces", 0)) + ((n as CollisionShape3D).shape as ConcavePolygonShape3D).get_faces().size() / 3; acc[g] = a2
	if m:
		var a3: Dictionary = acc.get(g, {})
		var key := m.get_rid().get_id()
		a3["meshes"] = int(a3.get("meshes", 0)) + 1
		if seen.has(key): a3["shared"] = int(a3.get("shared", 0)) + 1
		else:
			seen[key] = true
			var b := _mesh_bytes(m)
			a3["vb"] = int(a3.get("vb", 0)) + b[0]; a3["ib"] = int(a3.get("ib", 0)) + b[1]; a3["tris"] = int(a3.get("tris", 0)) + b[2]
		acc[g] = a3
	for c in n.get_children(): _walk(c, g, acc)

func _initialize() -> void:
	var names: Array = []
	var dir := "res://map_dc/coronado/city_kit/runtime/cells/"
	for a: String in OS.get_cmdline_user_args():      # --dir=res://OUT/bake_x/cells/ : another bake's cells
		if a.begins_with("--dir="): dir = a.trim_prefix("--dir=")
		else: names.append(a)
	if names.is_empty():
		var fs: Array = []
		for f in DirAccess.get_files_at(dir): if f.ends_with(".scn"): fs.append([FileAccess.get_file_as_bytes(dir + f).size(), f.get_basename()])
		fs.sort_custom(func(a, b): return a[0] > b[0])
		for k in 5: names.append(fs[k][1])
	var tot := {}
	for nm: String in names:
		var ps: PackedScene = load(dir + nm + ".scn")
		var root := ps.instantiate()
		var acc := {}
		for c in root.get_children():
			var top := String(c.name).rstrip("0123456789_")
			if top == "Props":      # the props by kind of mesh: drawn near, shadow-only near, mid, far, instanced
				for c2 in c.get_children():
					var nm2 := String(c2.name)
					var kind := "Props:near" if nm2.ends_with("_near") and not "_sh_" in nm2 else ("Props:shadow" if "_sh_" in nm2 else ("Props:mid" if nm2.ends_with("_mid") else ("Props:far" if nm2.ends_with("_far") else "Props:" + nm2.rstrip("0123456789_").left(14))))
					_walk(c2, kind, acc)
			else: _walk(c, top, acc)
		var line := "CELLMEM %s:" % nm
		var keys := acc.keys(); keys.sort_custom(func(a, b): return int(acc[a].get("vb", 0)) + int(acc[a].get("ib", 0)) > int(acc[b].get("vb", 0)) + int(acc[b].get("ib", 0)))
		for k: String in keys:
			var a: Dictionary = acc[k]
			line += " | %s vb %.1f ib %.1f MB tris %dk meshes %d (shared %d) mm %.1f MB col %dk" % [k, a.get("vb", 0) / 1048576.0, a.get("ib", 0) / 1048576.0, int(a.get("tris", 0)) / 1000, int(a.get("meshes", 0)), int(a.get("shared", 0)), a.get("mm_rows_b", 0) / 1048576.0, int(a.get("col_faces", 0)) / 1000]
			var t: Dictionary = tot.get(k, {})
			for f in ["vb", "ib", "mm_rows_b", "col_faces", "tris"]: t[f] = int(t.get(f, 0)) + int(a.get(f, 0))
			tot[k] = t
		print(line)
		root.free()
	var all_vb := 0; var all_ib := 0; var all_mm := 0; var all_col := 0
	for k: String in tot: all_vb += int(tot[k].vb); all_ib += int(tot[k].ib); all_mm += int(tot[k].mm_rows_b); all_col += int(tot[k].col_faces)
	print("CELLMEM total of %d cells: vertex %.1f MB, index %.1f MB, multimesh rows %.1f MB, collision faces %dk (~%.1f MB as Jolt triangles)" % [names.size(), all_vb / 1048576.0, all_ib / 1048576.0, all_mm / 1048576.0, all_col / 1000, all_col * 36.0 / 1048576.0])
	quit()
