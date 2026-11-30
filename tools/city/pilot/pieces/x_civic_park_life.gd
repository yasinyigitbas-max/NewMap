extends SceneTree
## Piece x_civic_park_life: the civic band's empty spaces filled (30 Nov, package D of reports/PLAYTEST_R11.md, problem 25:
## Yasin on build R11, shot 26: "there are still humongous empty spaces with nothing in it", shot 27: "another huge empty
## space with only one bench in"; Yasin, 30 Nov: "fix all of them"). Where (found from the shots' landmarks - the
## civic heart's tennis courts of shot 09 next door, the church tower - and a top view of 30 Nov):
##  - shot 27 is the DOG RUN of the civic park (n_w_c2, locked): 34 x 30 m of gravel in a chain-link cage, one bench;
##  - shot 26 looks from the park's lawns at the SHARED LOT behind the fire station, the post office and St. Andrew's
##    (n_w_c1, locked): 122 x 30 m of asphalt with no stall, no car, no line, and the park's east lawn (37 x 30 m) with
##    a sprinkler head on it and nothing else.
## An overlay (the life overlays' way: the two locked pieces are not rebuilt or changed). World coordinates; layout row
## [0, 0, 0]. Every item is one line with its place and its reason; nothing is placed by a rule or a loop over places
## except the stall lines and stalls of ONE lot, laid out as the lots of the kit are (strip_lib stalls: 2.7 m wide,
## 5.5 m deep, two rows on an aisle).
## Run (real renderer), repo root:
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/pilot/pieces/x_civic_park_life.gd
## Built once; a draft until Yasin has seen it.
const K := preload("res://tools/city/pilot/kit_lib.gd")
const NAME := "x_civic_park_life"
const C1 := Vector3(-391.0, 0.0, -791.0)      # n_w_c1's layout row (yaw 0): world = local + C1
const C2 := Vector3(-391.0, 0.0, -700.0)      # n_w_c2's

var gtris: Dictionary = {}
var props := K.Props.new()
var dec := K.Decals.new()
var items: Array = []
var stalls: Array = []
var refused: Array = []
var why := {}

func _init() -> void: _run.call_deferred()

func _read(piece: String, at: Vector3) -> void:
	var inst: Node3D = (load("res://map_dc/coronado/city_kit/pieces/%s.scn" % piece) as PackedScene).instantiate()
	inst.position = at; root.add_child(inst)
	for mi: Node in inst.find_children("ground", "MeshInstance3D", true, false):
		var f: PackedVector3Array = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).mesh.get_faces()
		for t in f.size() / 3:
			var a := f[t * 3]; var b := f[t * 3 + 1]; var c := f[t * 3 + 2]
			if absf((b - a).cross(c - a).normalized().y) < 0.5: continue
			var lo := Vector2i(floori(minf(a.x, minf(b.x, c.x)) / 4.0), floori(minf(a.z, minf(b.z, c.z)) / 4.0))
			var hi := Vector2i(floori(maxf(a.x, maxf(b.x, c.x)) / 4.0), floori(maxf(a.z, maxf(b.z, c.z)) / 4.0))
			for i in range(lo.x, hi.x + 1):
				for j in range(lo.y, hi.y + 1):
					var k := Vector2i(i, j)
					var arr: PackedVector3Array = gtris.get(k, PackedVector3Array())      # (a copy: stored back)
					arr.append(a); arr.append(b); arr.append(c); gtris[k] = arr
	for n3: Node in inst.find_children("*", "MultiMeshInstance3D", true, false):
		var mmi := n3 as MultiMeshInstance3D
		if not String(mmi.name).ends_with("_near") or mmi.multimesh == null: continue
		var base := String(mmi.name).trim_suffix("_near")
		for i in mmi.multimesh.instance_count:
			var o := mmi.global_transform * mmi.multimesh.get_instance_transform(i).origin
			items.append([Vector2(o.x, o.z), 0.5 if base.begins_with("fence") else 0.6, base])
	root.remove_child(inst); inst.free()

func gy(x: float, z: float) -> float:
	var k := Vector2i(floori(x / 4.0), floori(z / 4.0))
	var best := NAN
	var f: PackedVector3Array = gtris.get(k, PackedVector3Array())
	for t in f.size() / 3:
		var a := f[t * 3]; var b := f[t * 3 + 1]; var c := f[t * 3 + 2]
		var den := (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z)
		if absf(den) < 1e-9: continue
		var l1 := ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / den
		var l2 := ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / den
		var l3 := 1.0 - l1 - l2
		if l1 < -1e-4 or l2 < -1e-4 or l3 < -1e-4: continue
		var y := l1 * a.y + l2 * b.y + l3 * c.y
		if is_nan(best) or y > best: best = y
	return 6.15 if is_nan(best) else best

static func _radius(base: String) -> float:
	var e := K.manifest(base)
	return clampf(Vector2(float(e.get("footprint_w", 0.6)), float(e.get("footprint_d", 0.6))).length() * 0.5, 0.15, 6.0)

## one prop at a piece's LOCAL place (o = that piece's row), with its reason; refused on top of anything
func put(o: Vector3, base: String, x: float, z: float, yaw: float, reason: String, check := true) -> void:
	var q := Vector2(o.x + x, o.z + z)
	var r := _radius(base) * 0.8
	if check:
		for it: Array in items:
			if (it[0] as Vector2).distance_to(q) < r + float(it[1]):
				refused.append("%s at (%.1f, %.1f) local: on top of %s at %s" % [base, x, z, it[2], it[0]]); return
	props.add(base, "worn", Vector3(q.x, gy(q.x, q.y), q.y), yaw)
	items.append([q, r, base])
	why[reason] = int(why.get(reason, 0)) + 1

func _run() -> void:
	_read("n_w_c1", C1); _read("n_w_c2", C2)
	var pr := Node3D.new(); pr.name = NAME
	var yfn := func(x: float, z: float) -> float: return gy(x, z)
	# ================================================ the dog run (n_w_c2 local: gravel x 54..88, z 8..38, gate on the
	# west side at z 21.2..24.8, the one bench at (72, 30) facing south into the run)
	put(C2, "prop_park_bench", 58.0, 33.5, 90.0, "dog run: a bench by the gate, owners waiting with the lead in hand")
	put(C2, "prop_park_bench", 84.0, 12.5, -90.0, "dog run: a bench in the far corner facing the run")
	put(C2, "prop_shade_sail", 72.0, 30.0, 0.0, "dog run: shade over the bench (the run has no tree)", false)
	put(C2, "prop_drinking_fountain", 56.0, 26.5, 90.0, "dog run: water just inside the gate, for the owners and the dogs")
	put(C2, "prop_trash_receptacle", 52.6, 26.0, 0.0, "dog run: a bin outside the gate for the bags")
	put(C2, "prop_picnic_table", 78.0, 17.0, 90.0, "dog run: a table for the regulars who stay an hour")
	put(C2, "prop_hose_reel_cart", 87.0, 36.5, -90.0, "dog run: the hose that washes the gravel, in the corner")
	dec.add(14, Vector2(C2.x + 63.0, C2.z + 23.0), 90.0, 5.0, 1.4, yfn, Color(1, 1, 1, 0.5))        # the gravel worn from the gate in
	dec.add(14, Vector2(C2.x + 72.0, C2.z + 26.5), 0.0, 2.2, 1.4, yfn, Color(1, 1, 1, 0.45))        # worn in front of the bench
	why["dog run: the gravel worn where everyone walks"] = 2
	# ================================================ the park's east lawn (n_w_c2 local x 50..90, z 45..73: empty)
	put(C2, "prop_picnic_table", 60.0, 52.0, 0.0, "east lawn: a table near the path (lunch from the civic offices)")
	put(C2, "prop_shade_sail", 60.0, 52.0, 0.0, "east lawn: its shade sail", false)
	put(C2, "prop_picnic_table", 76.0, 52.0, 0.0, "east lawn: a second table, a family's birthday spot")
	put(C2, "prop_shade_sail", 76.0, 52.0, 0.0, "east lawn: its shade sail", false)
	put(C2, "prop_park_bench", 50.5, 64.0, 90.0, "east lawn: a bench facing the playground across the path")
	put(C2, "prop_park_bench", 84.0, 66.0, -90.0, "east lawn: a bench on the quiet side facing the lawn")
	put(C2, "prop_trash_receptacle", 50.0, 56.0, 0.0, "east lawn: a bin on the path by the tables")
	put(C2, "prop_bbq_gas_cart", 68.0, 46.5, 0.0, "east lawn: the park's grill between the tables and the path")
	# ================================================ the shared lot (n_w_c1 local asphalt x 60..182, z 50..80; its
	# entrance from the east street's apron at z 44..51.5; lights at (100, 65) and (150, 65))
	# two rows of 90-degree stalls on a 19 m aisle: north row z 50..55.5 from x 62 to 167 (clear of the entrance),
	# south row z 74.5..80 from x 62 to 179; stall lines as paint decals; the stalls recorded for the game's parked cars
	for row: Array in [[50.0, 55.5, 62.0, 167.0, 180.0], [74.5, 80.0, 62.0, 179.0, 0.0]]:
		var z0 := float(row[0]); var z1 := float(row[1]); var x := float(row[2]); var xe := float(row[3])
		var n := 0
		while x + 2.7 <= xe + 0.01:
			dec.add(13, Vector2(C1.x + x, C1.z + (z0 + z1) * 0.5), 0.0, 0.06, (z1 - z0) * 0.5, yfn, Color(1, 1, 1, 0.85))
			var sx := C1.x + x + 1.35; var sz := C1.z + (z0 + z1) * 0.5
			stalls.append([sx, sz, float(row[4]), gy(sx, sz), 0.0])
			# the wheel stop at the stall's head
			var hz := C1.z + (z0 + 0.6 if float(row[4]) == 180.0 else z1 - 0.6)
			props.add("prop_wheel_stop_concrete", "worn", Vector3(sx, gy(sx, hz), hz), 0.0, false)
			x += 2.7; n += 1
		dec.add(13, Vector2(C1.x + x, C1.z + (z0 + z1) * 0.5), 0.0, 0.06, (z1 - z0) * 0.5, yfn, Color(1, 1, 1, 0.85))
		why["shared lot: a row of %d stalls, lines and wheel stops (the lot had none)" % n] = n
	# oil where cars stand all day (the lot's own users: the post office and fire station staff, church on Sundays)
	for o: Vector2 in [Vector2(70.1, 52.8), Vector2(91.7, 52.8), Vector2(126.8, 52.8), Vector2(145.7, 52.8), Vector2(75.5, 77.2), Vector2(110.6, 77.2), Vector2(151.1, 77.2), Vector2(172.7, 77.2)]:
		dec.add(6, Vector2(C1.x + o.x, C1.z + o.y), 0.0, 0.7, 0.9, yfn, Color(1, 1, 1, 0.6))
	why["shared lot: oil under the stalls used every day"] = 8
	put(C1, "prop_sign_no_parking", 181.0, 53.0, -90.0, "shared lot: keep the entrance clear")
	put(C1, "prop_trash_receptacle", 61.0, 58.0, 0.0, "shared lot: a bin at the west end, by the walk to the fire station")
	# ================================================ the fire station's training yard (n_w_c1 local concrete x 0..60,
	# z 30..91: six cones, a barricade, one container)
	put(C1, "prop_container_20ft_red", 6.0, 72.5, 0.0, "training yard: a second store beside the first (breathing sets, salvage covers)")
	put(C1, "prop_hose_reel_cart", 40.0, 62.0, 90.0, "training yard: a hose cart out for the morning drill")
	put(C1, "prop_barricade_type3", 30.0, 82.0, 0.0, "training yard: the second barricade of the drill lane")
	put(C1, "prop_tire_rack", 14.0, 88.0, 0.0, "training yard: spare tyres for the engines against the back fence")
	put(C1, "prop_folding_table_chairs", 50.0, 44.0, 0.0, "training yard: the instructors' table in the station's shade")
	dec.add(13, Vector2(C1.x + 17.5, C1.z + 65.0), 90.0, 9.0, 0.06, yfn, Color(1, 1, 1, 0.7))     # the drill lane's painted edge
	dec.add(13, Vector2(C1.x + 17.5, C1.z + 75.0), 90.0, 9.0, 0.06, yfn, Color(1, 1, 1, 0.7))
	dec.add(8, Vector2(C1.x + 18.0, C1.z + 70.0), 90.0, 6.0, 1.2, yfn, Color(1, 1, 1, 0.5))        # tyre marks down the lane
	why["training yard: the drill lane painted and worn"] = 3
	print("%s WHY %s" % [NAME, why])
	for s in refused: print("%s REFUSED %s" % [NAME, s])
	pr.set_meta(&"stalls", stalls)
	var wm := dec.build()
	if wm: pr.add_child(wm)
	props.build(pr, K)
	print("%s: props %d, stalls %d" % [NAME, props.count(), stalls.size()])
	if OS.get_environment("CORE_DRY") == "1": print("%s DRY: not saved" % NAME); quit(); return
	K.save_piece(pr, NAME)
	quit()
