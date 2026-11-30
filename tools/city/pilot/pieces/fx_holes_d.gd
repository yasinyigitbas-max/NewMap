extends SceneTree
## Piece fx_holes_d: the holes fx_holes left (30 Nov, package D of reports/PLAYTEST_R11.md, problem 24: Yasin on build R11,
## shots 24 / 25: "there are patches with no material like those connections between kerbs and zebra crossings";
## Yasin, 30 Nov: "fix all of them"). fx_holes (28 Nov) filled the island's holes on a 0.5 m grid; measured on a 0.25 m
## grid (tools/city/audit/ground_holes.py) 267 patches, 139.8 m2, were still open: thin wedges where a kerb return
## meets the next piece's ground at a crossing (both corners of the junctions on 4th and on A Ave, for one), seams
## between streets and blocks, three gaps on the south-east shore streets. Through them the land (or nothing) showed.
## The plan (tools/city/audit/holes_fill_plan.py -> review/playtest_r11/fixed_D/p24_holes_fill_plan.json) is measured, not chosen: each
## patch measured again on a 5 cm grid round it (the 0.25 m points miss a wedge's thin tail), every open point,
## 1 cm under the ground round it, in the commonest material round it (never paint, kerbs, walls, tactile strips).
## Here: each run of 5 cm points a flat strip, 4 cm wider at each end and side so it reaches under its neighbours (they are
## 1 cm higher and are the ones seen there), one part per 200 m cell of the runtime bake (the bake files a mesh in the
## cell of its box's middle: one island-wide mesh would be drawn and solid only near the island's middle).
## Layout row [0, 0, 0] (world coordinates). Run (repo root): godot --headless --path . -s res://tools/city/pilot/pieces/fx_holes_d.gd
const K := preload("res://tools/city/pilot/kit_lib.gd")
const PLAN := "res://map_dc/coronado/city_kit/review/playtest_r11/fixed_D/p24_holes_fill_plan.json"
const CELL := 200.0
const OVER := 0.04

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
	var st := float(plan.step)
	var parts := {}      # Vector2i -> {material path -> PackedVector3Array (triangles)}
	var n := 0
	for r: Array in plan.runs:
		var z := float(r[0]); var xf := float(r[1]); var xt := float(r[2]); var y := float(r[3]); var m := String(r[4])
		var xa := xf - st * 0.5 - OVER; var xb := xt - st * 0.5 + OVER
		var za := z - st * 0.5 - OVER; var zb := z + st * 0.5 + OVER
		var c := Vector2i(floori((xa + xb) * 0.5 / CELL), floori((za + zb) * 0.5 / CELL))
		if not parts.has(c): parts[c] = {}
		var arr: PackedVector3Array = (parts[c] as Dictionary).get(m, PackedVector3Array())      # (a copy: stored back)
		# Godot: front faces wind clockwise seen from the front (kit_lib Ground.tri)
		var a := Vector3(xa, y, za); var b := Vector3(xb, y, za); var cc := Vector3(xb, y, zb); var d := Vector3(xa, y, zb)
		arr.append_array([a, b, cc, a, cc, d])      # ((b - a) x (c - a) points down: the face is seen from above)
		(parts[c] as Dictionary)[m] = arr
		n += 1
	var root := Node3D.new(); root.name = "fx_holes_d"
	var tris := 0
	for c: Vector2i in parts:
		var part := Node3D.new(); part.name = "c_%d_%d" % [c.x, c.y]; root.add_child(part)
		var am := ArrayMesh.new(); var all := PackedVector3Array()
		for m: String in parts[c]:
			var v: PackedVector3Array = parts[c][m]
			var gname := m.get_file().get_basename().trim_prefix("g_")
			var tile := float(K.GROUND[gname][1]) if K.GROUND.has(gname) else 3.0
			var nrm := PackedVector3Array(); nrm.resize(v.size()); nrm.fill(Vector3.UP)
			var uv := PackedVector2Array()
			for p: Vector3 in v: uv.append(Vector2(p.x, p.z) / tile)
			var arrs := []; arrs.resize(Mesh.ARRAY_MAX); arrs[Mesh.ARRAY_VERTEX] = v; arrs[Mesh.ARRAY_NORMAL] = nrm; arrs[Mesh.ARRAY_TEX_UV] = uv
			var stl := SurfaceTool.new(); stl.create_from_arrays(arrs); stl.index(); stl.generate_tangents()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, stl.commit_to_arrays())
			am.surface_set_material(am.get_surface_count() - 1, load(m))
			am.surface_set_name(am.get_surface_count() - 1, gname)
			all.append_array(v); tris += v.size() / 3
		var mi := MeshInstance3D.new(); mi.name = "ground"; mi.mesh = am; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.add_child(mi)
		var body := StaticBody3D.new(); body.name = "ground_col"
		var cs := CollisionShape3D.new(); var sh := ConcavePolygonShape3D.new(); sh.set_faces(all); cs.shape = sh
		body.add_child(cs); part.add_child(body)
	print("fx_holes_d: %d runs, %d triangles in %d parts" % [n, tris, parts.size()])
	K.save_piece(root, "fx_holes_d")
	quit()
