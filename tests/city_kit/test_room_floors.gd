extends SceneTree
## Room floors under the feet (30 Nov, package D of reports/PLAYTEST_R11.md, problem 5: Yasin, "characters feet sunk in
## the floor, ground collider too low", shots 06 / 07 in the police front desk). For every hand-made room the bake puts
## in the game (interiors/assignment_chains.json, the bake's default "hand-made only"), on a 0.5 m grid over each of the
## room's floor rectangles (meta "floors"): the DRAWN floor (the highest flat triangle of the room's shell at that point:
## the floor) against the COLLISION floor the bake wrote (runtime/rooms/<room>_col.res: the highest
## flat collision triangle at or under the drawn floor + 5 cm, what the feet stand on). Furniture boxes are skipped (only the shell and the room box's floor).
## Measures only. Run after a bake (any --area: the bake writes every room's collision):
##   godot --headless --path . -s res://tests/city_kit/test_room_floors.gd -- [--runtime=res://OUT/bake_x/]
## Prints one line per room and RESULT PASS when no point's collision is more than 2 cm under or over the drawn floor.
## Cannot see: upper floors (walk_boxes, the home's attic), stairs, the built-in (generated) rooms (their floors were
## fixed on 28 Nov with meta floor_y), the floor outside the floor rectangles (door thresholds).
const ROOMS := "res://map_dc/coronado/city_kit/interiors/rooms/"
const ASG := "res://map_dc/coronado/city_kit/interiors/assignment_chains.json"
const TOL := 0.02

func _init() -> void: _run.call_deferred()

## the LOWEST flat triangle's height at (x, z) between -0.5 and ymax, or NAN: in a room the floor is the lowest flat
## surface (counters, desks, steps and furniture tops stand on it); in the collision the floor quad lies under every
## furniture box (a box's own bottom sits on the floor at the earliest)
static func top_at(faces: PackedVector3Array, x: float, z: float, ymax: float) -> float:
	var best := NAN
	for t in faces.size() / 3:
		var a := faces[t * 3]; var b := faces[t * 3 + 1]; var c := faces[t * 3 + 2]
		var den := (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
		if absf(den) < 1e-9: continue
		var l1 := ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / den
		var l2 := ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / den
		var l3 := 1.0 - l1 - l2
		if l1 < -1e-5 or l2 < -1e-5 or l3 < -1e-5: continue
		var n := (b - a).cross(c - a).normalized()
		if absf(n.y) < 0.98: continue
		var y := l1 * a.y + l2 * b.y + l3 * c.y
		if y > ymax or y < -0.5: continue
		if is_nan(best) or y < best: best = y
	return best

## the HIGHEST flat triangle's height at (x, z) at or under ymax (and over -0.5), or NAN
static func under_at(faces: PackedVector3Array, x: float, z: float, ymax: float) -> float:
	var best := NAN
	for t in faces.size() / 3:
		var a := faces[t * 3]; var b := faces[t * 3 + 1]; var c := faces[t * 3 + 2]
		var den := (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
		if absf(den) < 1e-9: continue
		var l1 := ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / den
		var l2 := ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / den
		var l3 := 1.0 - l1 - l2
		if l1 < -1e-5 or l2 < -1e-5 or l3 < -1e-5: continue
		var n := (b - a).cross(c - a).normalized()
		if absf(n.y) < 0.98: continue
		var y := l1 * a.y + l2 * b.y + l3 * c.y
		if y > ymax or y < -0.5: continue
		if is_nan(best) or y > best: best = y
	return best

func _run() -> void:
	var rt := "res://map_dc/coronado/city_kit/runtime/"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--runtime="): rt = a.trim_prefix("--runtime=")
	var asg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ASG))
	var names := {}
	for e: Dictionary in asg.rooms:
		var nm := String(e.get("built", e.get("id", "")))
		if nm != "" and ResourceLoader.exists(ROOMS + nm + ".scn"): names[nm] = true
	var fails := 0; var rooms := 0; var pts_all := 0; var bad_all := 0; var worst_all := 0.0
	var keys := names.keys(); keys.sort()
	for nm: String in keys:
		var colp: String = rt + "rooms/" + nm + "_col.res"
		if not ResourceLoader.exists(colp): print("ROOM %s: no baked collision at %s (not baked)" % [nm, colp]); continue
		var cd: Resource = load(colp)
		var cf: PackedVector3Array = cd.get("data")
		var rn: Node3D = (load(ROOMS + nm + ".scn") as PackedScene).instantiate()
		var sh := rn.get_node_or_null(^"shell") as MeshInstance3D
		if sh == null: rn.free(); continue
		var sf := sh.mesh.get_faces()
		var sxf := sh.transform
		var q := sh.get_parent()
		while q and q != rn and q is Node3D: sxf = (q as Node3D).transform * sxf; q = q.get_parent()
		sf = sxf * sf
		var pts := 0; var bad := 0; var worst := 0.0; var drawn_y := 0.0
		for f: Array in rn.get_meta(&"floors", []):
			var x := float(f[0]) + 0.25
			while x < float(f[2]):
				var z := float(f[1]) + 0.25
				while z < float(f[3]):
					var dy := top_at(sf, x, z, 1.5)
					if not is_nan(dy): dy = under_at(sf, x, z, dy + 0.05)      # the floor that is SEEN: a mat or tiles laid 2 cm over it
					if not is_nan(dy):
						var cy := under_at(cf, x, z, dy + 0.05)      # what the feet stand on: the highest collision face at or under the drawn floor
						pts += 1; drawn_y = dy
						var d := dy - cy if not is_nan(cy) else 9.0
						if absf(d) > TOL: bad += 1
						if absf(d) > absf(worst): worst = d
					z += 0.5
				x += 0.5
		rooms += 1; pts_all += pts; bad_all += bad
		if absf(worst) > absf(worst_all): worst_all = worst
		if bad > 0: fails += 1
		print("ROOM %-12s floor drawn at %.3f m, %4d points, %4d with the collision more than 2 cm off, worst %+.3f m (+ = feet in the floor)%s" % [nm, drawn_y, pts, bad, worst, "" if bad == 0 else "  FAIL"])
		rn.free()
	print("ROOMS %d checked, %d points, %d off by more than 2 cm, worst %+.3f m, %d rooms failing" % [rooms, pts_all, bad_all, worst_all, fails])
	print("RESULT %s" % ("PASS" if fails == 0 and rooms > 0 else "FAIL"))
	quit()
