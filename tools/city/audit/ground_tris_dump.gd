extends SceneTree
## Ground dump (30 Nov, package D of reports/PLAYTEST_R11.md): every piece of the layout, placed as the bake places it,
## writes its DRAWN ground (MeshInstance3D "ground" of the piece, and the kit parks' "near" ground) and its ground
## COLLISION (every ConcavePolygonShape3D of the piece's bodies that is not a building's) as world-space triangles.
## It only reads; it changes nothing. tools/city/audit/ground_holes.py reads the files.
## Run (repo root, real renderer not needed: no MultiMesh is read):
##   godot --headless --path . -s res://tools/city/audit/ground_tris_dump.gd -- --out=<dir> [--only=piece,piece]
## Files: <out>/draw.f32 (n x 9 floats), draw_meta.i32 (n x 2: piece row, material), col.f32, col_meta.i32,
##        pieces.json (row -> piece, pos, yaw), mats.json (material -> albedo texture or "" when it has none).
const LAYOUT := "res://map_dc/coronado/city_kit/city_grid_layout.json"
const PIECES := "res://map_dc/coronado/city_kit/pieces/"

var mats := {}        # material resource path / instance -> id
var mat_list: Array = []

func _init() -> void: _run.call_deferred()

func _mat_id(m: Material) -> int:
	if m == null: return _mat_key("<null>", "")
	var tex := ""
	if m is BaseMaterial3D and (m as BaseMaterial3D).albedo_texture: tex = (m as BaseMaterial3D).albedo_texture.resource_path
	elif m is ShaderMaterial:
		for pn: String in ["albedo_tex", "albedo", "texture_albedo"]:
			var t: Variant = (m as ShaderMaterial).get_shader_parameter(pn)
			if t is Texture2D: tex = (t as Texture2D).resource_path; break
	var key := m.resource_path if m.resource_path != "" else "%s#%d" % [m.get_class(), m.get_instance_id()]
	return _mat_key(key, tex)

func _mat_key(key: String, tex: String) -> int:
	if mats.has(key): return mats[key]
	mats[key] = mat_list.size(); mat_list.append({"key": key, "tex": tex})
	return mats[key]

func _run() -> void:
	var outd := ""; var only := {}; var bld_only := false; var blds: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): outd = a.trim_prefix("--out=")
		if a == "--bld": bld_only = true
		if a.begins_with("--only="):
			for p in a.trim_prefix("--only=").split(","): only[p] = true
	DirAccess.make_dir_recursive_absolute(outd)
	var fd := FileAccess.open(outd + "/draw.f32", FileAccess.WRITE); var fdm := FileAccess.open(outd + "/draw_meta.i32", FileAccess.WRITE)
	var fc := FileAccess.open(outd + "/col.f32", FileAccess.WRITE); var fcm := FileAccess.open(outd + "/col_meta.i32", FileAccess.WRITE)
	var rows: Array = (JSON.parse_string(FileAccess.get_file_as_string(LAYOUT)) as Dictionary).instances
	var plist: Array = []
	var holder := Node3D.new(); root.add_child(holder)
	var nd := 0; var nc := 0
	for ri in rows.size():
		var r: Dictionary = rows[ri]
		var piece := String(r.piece)
		plist.append({"piece": piece, "pos": r.get("pos", [0, 0, 0]), "yaw": float(r.get("yaw", 0))})
		if not only.is_empty() and not only.has(piece): continue
		if not ResourceLoader.exists(PIECES + piece + ".scn"): continue
		var inst: Node3D = (load(PIECES + piece + ".scn") as PackedScene).instantiate()
		var p: Array = r.get("pos", [0, 0, 0]); inst.position = Vector3(float(p[0]), float(p[1]), float(p[2])); inst.rotation_degrees.y = float(r.get("yaw", 0))
		holder.add_child(inst)
		if bld_only:      # (--bld: only the buildings' outlines, world x/z boxes of their near meshes)
			for bn: Node in inst.find_children("*", "Node3D", true, false):
				if not bn.has_meta(&"kit"): continue
				var bb := AABB(); var first := true
				for gm: Node in (bn as Node).find_children("*", "MeshInstance3D", true, false):
					var gmi := gm as MeshInstance3D
					if gmi.mesh == null or not gmi.is_visible_in_tree(): continue
					var w := gmi.global_transform * gmi.get_aabb()
					bb = w if first else bb.merge(w); first = false
				if not first: blds.append([ri, bb.position.x, bb.position.z, bb.end.x, bb.end.z, bb.position.y])
			holder.remove_child(inst); inst.free(); continue
		# drawn ground: the piece's "ground" meshes and the kit parks' near ground (kit_lib / civ_lib.park)
		for mi: Node in inst.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			if m.mesh == null: continue
			var nm := String(m.name)
			var is_park := nm == "near" and m.get_parent() != null and String(m.get_parent().name).begins_with("park_")
			if nm != "ground" and not is_park: continue
			if _under_building(m): continue
			var xf := m.global_transform
			for si in m.mesh.get_surface_count():
				var mat := m.get_surface_override_material(si) if m.get_surface_override_material(si) else m.mesh.surface_get_material(si)
				if m.material_override: mat = m.material_override
				var one := ArrayMesh.new(); one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, m.mesh.surface_get_arrays(si))
				var f: PackedVector3Array = xf * one.get_faces()
				nd += _put(fd, fdm, f, ri, _mat_id(mat))
		# ground collision: concave shapes of the piece's bodies (not a building's, not props')
		for b: Node in inst.find_children("*", "StaticBody3D", true, false):
			if _under_building(b) or String(b.name) == "PropCol": continue
			for cs: Node in b.get_children():
				if not (cs is CollisionShape3D) or not ((cs as CollisionShape3D).shape is ConcavePolygonShape3D): continue
				var f2 := (cs as CollisionShape3D).global_transform * ((cs as CollisionShape3D).shape as ConcavePolygonShape3D).get_faces()
				nc += _put(fc, fcm, f2, ri, 1 if String(b.get_parent().name).begins_with("park_") else 0)
		holder.remove_child(inst); inst.free()
		if ri % 50 == 0: print("DUMP %d / %d rows, %d drawn, %d collision triangles" % [ri, rows.size(), nd, nc])
	fd.close(); fdm.close(); fc.close(); fcm.close()
	var fj := FileAccess.open(outd + "/pieces.json", FileAccess.WRITE); fj.store_string(JSON.stringify(plist)); fj.close()
	if bld_only: var fb := FileAccess.open(outd + "/bld.json", FileAccess.WRITE); fb.store_string(JSON.stringify(blds)); fb.close()
	var fm := FileAccess.open(outd + "/mats.json", FileAccess.WRITE); fm.store_string(JSON.stringify(mat_list)); fm.close()
	print("DUMP_DONE rows=%d drawn=%d collision=%d materials=%d" % [rows.size(), nd, nc, mat_list.size()])
	quit()

## triangles to the file (float32 x, y, z), and their row and material to the meta file (int32 row, int32 material per
## triangle, interleaved; the pair is repeated by doubling copies, not a loop per triangle)
func _put(fv: FileAccess, fm: FileAccess, f: PackedVector3Array, row: int, mat: int) -> int:
	if f.is_empty(): return 0
	fv.store_buffer(f.to_byte_array())
	var one := PackedInt32Array([row, mat]).to_byte_array()
	var n := f.size() / 3
	var meta := PackedByteArray(); meta.resize(n * 8)
	for k in 8: meta[k] = one[k]
	var have := 8
	while have < n * 8:      # doubling copy: log2(n) native calls, no loop per triangle
		var take := mini(have, n * 8 - have)
		var part := meta.slice(0, take)
		meta = meta.slice(0, have) + part + meta.slice(have + take)
		have += take
	fm.store_buffer(meta)
	return n

func _f32(f: PackedVector3Array) -> PackedByteArray:
	var b := PackedFloat32Array(); b.resize(f.size() * 3)
	for i in f.size(): b[i * 3] = f[i].x; b[i * 3 + 1] = f[i].y; b[i * 3 + 2] = f[i].z
	return b.to_byte_array()

func _under_building(n: Node) -> bool:
	var q := n.get_parent()
	while q != null:
		if q.has_meta(&"kit"): return true
		q = q.get_parent()
	return false
