extends SceneTree
## Play test R11, package B (reports/PLAYTEST_R11.md, reports/PLAYTEST_B.md), the parts the console crowd test cannot see
## because they live in the game's classes (CityCrowd's cast, CitySky, CityShops). Headless:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_playtest_b.gd
## With the street life on (crowd meta local_peds, as the game), 200 people at density 3, noon:
##  1. COPIES (Yasin: "carbon copy npcs everywhere ... that tourist and guy in different color variants"): a camera walks a
##     busy pavement for 60 s; every half second, of the people within 50 m in front of it (60 degrees either side), two with
##     the same body within 25 m of each other are a copy. Also: of the groups near, none of two of the same body.
##  2. A LOW JET (Yasin: "crowds dont react to jet sounds"): CitySky's low pass over the camera; of the people within
##     100 m of it, the share who stop and look, flinch, film or turn to look at it.
##  3. A SHOP'S CLERK (Yasin: "shop keepers dont interact with shoppers at all", "tourist behind the counter"): a cafe as if
##     awake for 90 s: the clerk greets who comes in, has a word with each at his counter before the pay. (Where customers
##     stand against the counter is measured, not checked: the room's data has no counter box.)
var crowd: Node3D
var sky: Node
var shops: Node
var cam: Camera3D
var t := 0.0
var t0 := 0.0
var step := 0
var fails := 0
var path_at := Vector3.ZERO
var dirx := 1.0
var samples := 0
var copy_samples := 0
var copy_pairs := {}
var group_copies := {}
var in_view_most := 0
var jet_ids := {}
var jet_did := {}
var sample_t := 0.0
var xf := Transform3D.IDENTITY
var behind_seen := 0
var shop_samples := 0
const ROOM := "bi_hs_b1_amber_cafe_0"

func _initialize() -> void:
	if not ClassDB.class_exists(&"CityCrowd") or not ClassDB.class_exists(&"CitySky") or not ClassDB.class_exists(&"CityShops"):
		print("PLAYB ERROR the native module is not built"); print("RESULT FAIL"); quit(1); return
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set_meta(&"local_peds", true)
	crowd.set(&"max_people", 200); crowd.set(&"hour", 12.5); crowd.set(&"density", 3.0)
	root.add_child(crowd)
	cam = Camera3D.new(); cam.fov = 74.0; cam.position = Vector3(127, 40, 8); root.add_child(cam); cam.current = true
	sky = ClassDB.instantiate(&"CitySky")
	sky.call(&"set_crowd", crowd)
	sky.set(&"jet_every", Vector2(100000, 100000))
	root.add_child(sky)

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("PLAYB  %s: %s" % ["ok" if ok else "FAIL", what])

func _fwd() -> Vector3: return -cam.global_transform.basis.z

func _physics_process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	match step:
		0:
			if t < 1.0: return false
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(127, 0, 8), 60.0)
			_check(bool(pv.get("ok", false)), "a busy pavement to walk (%s)" % str(pv.get("at", "-")))
			if not bool(pv.get("ok", false)): step = 9; return false
			path_at = pv.at
			cam.position = path_at + Vector3(0, 1.65, 0)
			step = 1; t0 = t
		1:      # COPIES: walk to and fro along x, look the way he walks
			if fmod(t - t0, 40.0) > 20.0: dirx = -1.0
			else: dirx = 1.0
			var nxt := path_at + Vector3(1.4 * delta * dirx, 0, 0)
			var pv: Dictionary = crowd.call(&"pavement_near", nxt, 6.0)
			if bool(pv.get("ok", false)): nxt.y = float(pv.at.y)
			path_at = nxt
			cam.position = path_at + Vector3(0, 1.65, 0)
			cam.rotation = Vector3(-0.05, -PI * 0.5 if dirx > 0.0 else PI * 0.5, 0)
			if t - t0 < 5.0: return false
			sample_t += delta
			if sample_t >= 0.5:
				sample_t = 0.0
				samples += 1
				var f := _fwd(); f.y = 0.0; f = f.normalized()
				var seen: Array = []
				for p: Dictionary in crowd.call(&"people_near", cam.global_position, 50.0):
					var d: Vector3 = (p.at as Vector3) - cam.global_position; d.y = 0.0
					if d.length() < 1.0 or d.normalized().dot(f) < 0.5: continue
					var c := String(crowd.call(&"get_cast_of", int(p.id)))
					if c.is_empty(): continue
					seen.append([int(p.id), c, p.at, int(p.party)])
				in_view_most = maxi(in_view_most, seen.size())
				var copies := 0
				for a in range(seen.size()):
					for b in range(a + 1, seen.size()):
						if seen[a][1] != seen[b][1]: continue
						if seen[a][3] != 0 and seen[a][3] == seen[b][3]: group_copies["%d-%d" % [seen[a][0], seen[b][0]]] = seen[a][1]
						if (seen[a][2] as Vector3).distance_to(seen[b][2]) < 25.0:
							copies += 1
							copy_pairs["%d-%d" % [seen[a][0], seen[b][0]]] = seen[a][1]
				if copies > 0: copy_samples += 1
			if t - t0 < 65.0: return false
			print("PLAYB  copies: %d looks, most %d people in view; %d looks with a copy in view within 25 m; %d different pairs (%s); %d pairs in one group (%s)" % [samples, in_view_most, copy_samples, copy_pairs.size(), str(copy_pairs.values().slice(0, 8)), group_copies.size(), str(group_copies.values().slice(0, 4))])
			# (the street's roles have 14 bodies a sex on a busy street and 40 people can be in view: some copies in view are
			# unavoidable until there are more bodies; what the cast can do is give each the body least used near him, and
			# never the same body twice in one group: that is checked, the copies in view are measured and reported)
			_check(group_copies.size() == 0, "no group of two or more of the same body (%d); copies in view within 25 m measured: %d pairs in %d of %d looks" % [group_copies.size(), copy_pairs.size(), copy_samples, samples])
			# 2. the jet: who is within 100 m now
			for p: Dictionary in crowd.call(&"people_near", cam.global_position, 100.0): jet_ids[int(p.id)] = true
			sky.call(&"pass_jet", true)
			step = 2; t0 = t
		2:
			for p: Dictionary in crowd.call(&"people_near", cam.global_position, 120.0):
				var id := int(p.id)
				if not jet_ids.has(id): continue
				var a := int(p.act)
				if a == 18 or a == 7 or a == 6 or a == 19 or float(p.get("glance", 0.0)) > 0.0: jet_did[id] = true
			var s: Dictionary = sky.call(&"get_state")
			if bool(s.passing) or t - t0 < 3.0: return false
			print("PLAYB  the jet: passes %d (low %d), nearest %.0f m; the crowd's stared %d" % [int(s.passes), int(s.low_passes), float(s.nearest_m), int((crowd.call(&"stats") as Dictionary).get("stared", -1))])
			_check(jet_ids.size() > 20 and jet_did.size() * 10 >= jet_ids.size() * 7, "a low jet: %d of %d people within 100 m looked at it (stopped and stared, flinched, filmed, or turned to it)" % [jet_did.size(), jet_ids.size()])
			# 3. the shop
			var pv: Dictionary = crowd.call(&"pavement_near", Vector3(0, 0, -620), 300.0)
			var spot: Vector3 = pv.at
			var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
			sh.size = Vector3(200, 2, 200); cs.shape = sh; fl.add_child(cs); fl.position = Vector3(spot.x, spot.y - 1.0, spot.z); root.add_child(fl)
			var back: Vector3 = -(pv.get("edge", Vector3(1, 0, 0)) as Vector3)
			xf = Transform3D(Basis(Vector3.UP, atan2(-back.x, -back.z)), spot + back * 7.0)
			shops = ClassDB.instantiate(&"CityShops"); root.add_child(shops)
			shops.call(&"set_world", crowd, null)
			_check(bool(shops.call(&"open_room", ROOM, xf)), "the cafe %s opens" % ROOM)
			cam.global_position = xf.origin + Vector3(0, 9, 0); cam.look_at(xf.origin, Vector3(0, 0, -1))
			step = 3; t0 = t
		3:
			sample_t += delta
			if sample_t >= 0.25:
				sample_t = 0.0
				var a: Array = shops.call(&"shops_info")
				if a.size() > 0:
					var inf: Dictionary = a[0]
					var st_at: Vector3 = inf.staff; var q_at: Vector3 = inf.queue
					var ax := q_at - st_at; ax.y = 0.0
					var mid := (st_at + q_at) * 0.5
					if ax.length() > 0.001:
						ax = ax.normalized()
						for c: Dictionary in inf.customers:
							var w := int(c.walker)
							if not bool(crowd.call(&"walker_alive", w)): continue
							var p: Vector3 = crowd.call(&"walker_at", w)
							var r := p - mid
							var along := r.x * ax.x + r.z * ax.z
							var across := absf(r.x * ax.z - r.z * ax.x)
							shop_samples += 1
							if along < -0.3 and across < 1.6: behind_seen += 1
			if t - t0 < 90.0: return false
			var st: Dictionary = shops.call(&"stats")
			print("PLAYB  the cafe, 90 s: %d customers in, %d sales, %d greetings, %d words over the counter; %d browse spots left out on the clerk's side; customers seen on the clerk's side %d of %d looks" % [int(st.customers_in), int(st.sales), int(st.get("greets", 0)), int(st.get("talks", 0)), int(st.get("browse_behind_dropped", 0)), behind_seen, shop_samples])
			_check(int(st.customers_in) > 0 and int(st.get("greets", 0)) > 0, "the clerk greets who comes in (%d of %d)" % [int(st.get("greets", 0)), int(st.customers_in)])
			_check(int(st.sales) > 0 and int(st.get("talks", 0)) >= int(st.sales), "the clerk has a word with each customer at his counter before the pay (%d words, %d sales)" % [int(st.get("talks", 0)), int(st.sales)])
			# (not a check: room_people.json has the till's and the queue's spots but not the counter's box, and a line through
			# their middle is not where a counter ends: in this cafe the way in from the door crosses it. Measured only.)
			print("PLAYB  (measured, not checked) customers past the line through the counter's middle: %d of %d looks" % [behind_seen, shop_samples])
			print("PLAYB  the crowd: %s" % String(crowd.call(&"report")).get_slice("\n", 0))
			step = 9
		9:
			print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
			quit(0 if fails == 0 else 1)
			step = 10
	return false
