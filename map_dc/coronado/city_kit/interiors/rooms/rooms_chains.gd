extends SceneTree
## The parody chains' rooms (29 Nov 2026, Yasin: "make the shops that we do keep parody places like Starducks for a
## cafe ... complete with their signs and stuff"; "be thorough, work like an interior designer"; the keep list:
## interiors/KEEP_LIST.md). One design per chain, made by hand, prop by prop, each with its reason; every branch of a
## chain is that design fitted to its building. The brand's pictures (logo, boards, menus, mural ...) come from
## tools/city/rooms/brands/brand_art.py -> interiors/brands/<chain>/.
## Opaque windows (Yasin 29 Nov: "replace them all with their opaque window variants ... outside world won't be rendered
## in the shops anyway"): only the entrance is cut; the facade keeps its painted windows and, inside, each window is a
## dressed frame with a lit frosted pane. Zero loading: the room wakes with its building (CityRooms), the door swings
## open as you walk up and you are inside - nothing waits, nothing fades in.
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s res://map_dc/coronado/city_kit/interiors/rooms/rooms_chains.gd [-- --only=sd_b_nw]
const R := preload("res://map_dc/coronado/city_kit/interiors/rooms/room_lib.gd")
const RC := "res://map_dc/coronado/city_kit/interiors/room_contracts.json"
const ASG := "res://map_dc/coronado/city_kit/interiors/assignment_chains.json"
const BR := "res://map_dc/coronado/city_kit/interiors/brands/"
var rc := {}
var asg := {}
var only: PackedStringArray = []

func _init() -> void: _run.call_deferred()

func _run() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = a.trim_prefix("--only=").split(",")
	rc = JSON.parse_string(FileAccess.get_file_as_string(RC)).models
	asg = JSON.parse_string(FileAccess.get_file_as_string(ASG))
	if only.is_empty() or only.has("sd_b_nw"): await _starducks_corner()
	if only.is_empty() or only.has("ss_g4sw"): await _six_seven()
	if only.is_empty() or only.has("es_cc_b2"): await _english_school()
	if only.is_empty() or only.has("bk_m_ne"): await _burger_kong()
	if only.is_empty() or only.has("bb_j4se"): await _big_bang()
	if only.is_empty() or only.has("pd_v_se"): await _police()
	if only.is_empty() or only.has("er_hp"): await _emergency()
	if only.is_empty() or only.has("kfp_ad5ne"): await _kfp()
	if only.is_empty() or only.has("ph_ad5nw"): await _pizza_hurt()
	if only.is_empty() or only.has("wg_hp_west"): await _wallgreeds()
	if only.is_empty() or only.has("wc_hs_b2"): await _wells_cargo()
	if only.is_empty() or only.has("il_ad5ne"): await _iffy_lube()
	if only.is_empty() or only.has("m5_ad3se"): await _motel5()
	if only.is_empty() or only.has("gc_apt_b1"): await _grate_clips()
	if only.is_empty() or only.has("tj_cc_b6"): await _trader_joses()
	if only.is_empty() or only.has("og_cc_b2"): await _old_gravy()
	if only.is_empty() or only.has("pf_un_se"): await _planet_fitless()
	if only.is_empty() or only.has("lb_v_ne"): await _library()
	if only.is_empty() or only.has("ec_apt_b2"): await _english_club()
	if only.is_empty() or only.has("ds_ad5ne"): await _driving_school()
	if only.is_empty() or only.has("pw_j5sw"): await _pawn()
	if only.is_empty() or only.has("tt_j5ne"): await _tattoo()
	if only.is_empty() or only.has("pb_hs_b4"): await _pub()
	if only.is_empty() or only.has("ac_cc_b2"): await _divebar()
	if only.is_empty() or only.has("ci_wf_b1"): await _hotel()
	if only.is_empty() or only.has("sh_m_ne"): await _shoal()
	if only.is_empty() or only.has("dd_b1_7th"): await _drunkin()
	if only.is_empty() or only.has("th_b1_be"): await _tacohell()
	# the branches (29 Nov, Yasin: "go for them"): the chain's design in another building of the same model
	if only.is_empty() or only.has("sd_cc_b5w"): await _starducks_corner("sd_cc_b5w")
	if only.is_empty() or only.has("sd_g4nw"): await _starducks_corner("sd_g4nw")
	if only.is_empty() or only.has("ss_cc_b1n"): await _six_seven("ss_cc_b1n")
	if only.is_empty() or only.has("ss_ind_nw"): await _six_seven("ss_ind_nw")
	if only.is_empty() or only.has("wg_fw_crest"): await _wallgreeds("wg_fw_crest")
	if only.is_empty() or only.has("wc_c_sw"): await _wells_cargo("wc_c_sw")
	if only.is_empty() or only.has("gc_cc_b3m"): await _grate_clips("gc_cc_b3m")
	if only.is_empty() or only.has("ph_wf_b2w"): await _pizza_hurt("ph_wf_b2w")
	if only.is_empty() or only.has("bb_ind_se"): await _big_bang("bb_ind_se")
	if only.is_empty() or only.has("kfp_ind_ne"): await _kfp_corner()
	if only.is_empty() or only.has("bk_hs_b2"): await _bk_flats()
	if only.is_empty() or only.has("ss_hs_b6"): await _six_seven_flats()
	if only.is_empty() or only.has("og_hs_b3"): await _old_gravy_condo()
	if only.is_empty() or only.has("bk_m_nw"): await _bk_strip()
	if only.is_empty() or only.has("hb_hs_b4"): await _hotel_bel()
	if only.is_empty() or only.has("m5_room"): await _motel_room()
	if only.is_empty() or only.has("hm_hp_main"): await _hospital_main()
	if only.is_empty() or only.has("vt_b_ne"): await _theatre()
	if only.is_empty() or only.has("rc_hs_b2"): await _church()
	if only.is_empty() or only.has("fl_ferry"): await _ferry()
	if only.is_empty() or only.has("mm_ferry"): await _maritime()
	if only.is_empty() or only.has("ch_v_ne"): await _city_hall()
	if only.is_empty() or only.has("ct_cc_b1"): await _courthouse()
	if only.is_empty() or only.has("fh_un_ne"): await _founders()
	if only.is_empty() or only.has("am_un_nw"): await _art_museum()
	if only.is_empty() or only.has("home_n1"): await _home()
	quit()

func _entry(id: String) -> Dictionary:
	for e: Dictionary in asg.rooms:
		if String(e.built) == id: return e
	push_error("rooms_chains: no entry " + id); return {}

func _start(id: String, F: float) -> Array:
	var e := _entry(id)
	var r := R.new(id, F)
	var p: Array = e.pos
	r.world_xf = Transform3D(Basis(Vector3.UP, deg_to_rad(float(e.yaw))), Vector3(float(p[0]), float(p[1]), float(p[2])))
	r.opaque = true
	return [r, e]

func _daylight(r: R, x: float, y: float, z: float, e := 0.7, rng := 6.0) -> void:
	var d := OmniLight3D.new(); d.position = Vector3(x, y, z); d.light_color = Color(0.88, 0.93, 1.0); d.light_energy = e; d.omni_range = rng
	d.omni_attenuation = 1.4
	r.lights.add_child(d)

## a pendant fixture with no light of its own (the row shares one lamp's light: fewer lights, same look)
func _shade(r: R, x: float, z: float, H: float, drop: float) -> void:
	var y := H - drop
	r.box("pendant_cord", Vector3(x, (H + y) * 0.5, z), Vector3(0.012, drop, 0.012))
	r.box("pendant_shade", Vector3(x, y, z), Vector3(0.34, 0.2, 0.34))
	r.box("bulb", Vector3(x, y - 0.11, z), Vector3(0.13, 0.04, 0.13))

func _wear(r: R, F: float, spots: Array) -> void:
	var fy := func(_x: float, _z: float) -> float: return F
	for s: Array in spots:
		var w := float(s[2]); var d := float(s[3]); var c := Vector2(float(s[0]), float(s[1]))
		var nx := maxi(1, ceili(w / 1.4)); var nz := maxi(1, ceili(d / 1.4))
		for ix in nx:
			for iz in nz:
				var p := c + Vector2((ix + 0.5) * w / nx - w * 0.5, (iz + 0.5) * d / nz - d * 0.5)
				var j := float((ix * 7 + iz * 13) % 5) * 0.06
				r.dec.add(14, p + Vector2(j, -j), 90.0 * float((ix + iz) % 2), w / nx * 1.15, d / nz * 1.15, fy, Color(1, 1, 1, 0.28 + j * 0.5), 0.004)

## ======================================================================================== STARDUCKS (flagship)
## High Street, b_nw: urb_brick_corner, the corner cafe at the main junction ("first coffee on the way to work, people
## watch the crossing"). Inside 17.1 x 14.9 m, ceiling 2.95 m (flats above). Front: a 9 m storefront (x -6.5..2.5) and
## the door at the corner (x 5.9..7.7); right side: an 8 m storefront (z -1..7); left wall: three small windows (z -5.2,
## 0, 5.2); back: the flats' stair door (x 0) and a roll-up (x -5).
## The customer's walk: in at the corner door; the first 1.5 m clear; straight ahead and to the left the counter -
## the pastry case first (you decide there), ORDER HERE at the till, PICK UP HERE at its far end, milk and sugar at
## the condiment station after it. Seats for every kind of visitor: the window bar onto the crossing (alone, a laptop),
## two-tops in the middle (a pair), the long communal table under the pendants (a group, strangers), booths along the
## left wall under the windows (a family, a meeting), the lounge corner in the side window (stay an hour).
## Back of house behind a partition: the back bar against it (espresso machines, the milk fridge, the back counter)
## under the three menu boards; the staff door to the back room (stock, the manager's desk, the roll-up for deliveries);
## two customer restrooms on the right.
func _starducks_corner(id := "sd_b_nw") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var model := "urban/urb_brick_corner"
	var c: Dictionary = rc[model]
	var X0 := -8.55; var X1 := 8.55; var ZB := -7.6; var ZF := 7.3; var F := 0.02; var H := 2.95
	# (30 Nov, R11 "wall built on a window ... game wide"): at z -4.9 its left end stood in the left wall's window (z -5.8 ..
	# -4.6): at -4.48, clear of it (behind the counter the staff still have 1.1 m)
	var PZ := -4.48      # the partition between the cafe and the back of house
	# ---- materials: warm oak floor, cream plaster, the brand's green on the partition, the building's own brick on
	# the left wall (the corner building is brick: show it inside), tiles in the back
	r.mat("floor", "WoodFloor051", 2.0, Color(0.95, 0.88, 0.78))
	r.mat("bfloor", "Tiles143", 1.0, Color(0.9, 0.9, 0.88))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.97, 0.93, 0.86))
	r.mat("brick", "Bricks066", 2.5, Color(1.0, 0.68, 0.56))
	r.mat("wall_green", "PaintedPlaster017", 2.0, Color(0.22, 0.45, 0.33))
	r.mat("ceil", "Plaster001", 2.0, Color(0.96, 0.95, 0.93))
	r.mat("wains", "Wood058", 1.0, Color(0.5, 0.36, 0.24))
	r.mat("wall_low", "Wood058", 1.0, Color(0.5, 0.36, 0.24))
	r.mat("oak", "Wood058", 1.0, Color(0.74, 0.58, 0.4))
	r.mat("door", "Wood058", 1.0, Color(0.45, 0.33, 0.22))
	r.plain("skirt", Color(0.16, 0.14, 0.12), 0.5)
	r.plain("pendant_shade", Color(0.07, 0.24, 0.16), 0.35)
	r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5)
	r.plain("bulb", Color(1.0, 0.85, 0.6), 0.3, 6.0)
	r.plain("light_panel", Color(1.0, 0.97, 0.9), 0.3, 3.0)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.mat("bulkhead", "Wood058", 1.0, Color(0.42, 0.3, 0.2))      # the storefronts' bulkhead inside: dark oak, not tile
	# ---- shell: cafe floor in oak, back of house in tile; the four outer walls with the building's openings (the door
	# real, every window dressed shut); ceiling over all
	r.flat("floor", X0, PZ, X1, ZF, F); r.flat("bfloor", X0, ZB, X1, PZ, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	# the left wall's cafe part shows brick (a 2 cm skin over the plaster), wainscot under it along the booths
	r.box("brick", Vector3(X0 + 0.012, (F + H) * 0.5, (PZ + ZF) * 0.5), Vector3(0.02, H - F, ZF - PZ))
	r.box("wains", Vector3(X0 + 0.03, F + 0.5, (PZ + ZF) * 0.5), Vector3(0.025, 1.0, ZF - PZ))
	# the partition (green on the cafe side), a staff doorway behind the counter (x -2.5..-1.7) with a header,
	# the restroom block on the right (a wall at x 4.4 and between the two rooms at x 6.25)
	r.box("wall_green", Vector3((X0 - 2.5) * 0.5, (F + H) * 0.5, PZ), Vector3(-2.5 - X0, H - F, 0.12))
	r.box("wall_green", Vector3((-1.7 + X1) * 0.5, (F + H) * 0.5, PZ), Vector3(X1 + 1.7, H - F, 0.12))
	r.box("wall_green", Vector3(-2.1, (2.15 + H) * 0.5, PZ), Vector3(0.8, H - 2.15, 0.12))
	r.box("wall", Vector3(4.4, (F + H) * 0.5, (ZB + PZ) * 0.5), Vector3(0.12, H - F, PZ - ZB - 0.12))
	r.box("wall", Vector3(6.25, (F + H) * 0.5, (ZB + PZ) * 0.5), Vector3(0.12, H - F, PZ - ZB - 0.12))
	# the restroom doors (closed: rooms of their own are not modelled), frames, their plates
	for dx: float in [5.35, 7.15]:
		r.box("door", Vector3(dx, F + 1.05, PZ + 0.075), Vector3(0.86, 2.06, 0.04))
		r.box("wains", Vector3(dx, F + 2.13, PZ + 0.07), Vector3(1.0, 0.08, 0.05))
		r.box("wains", Vector3(dx - 0.47, F + 1.05, PZ + 0.07), Vector3(0.06, 2.1, 0.05))
		r.box("wains", Vector3(dx + 0.47, F + 1.05, PZ + 0.07), Vector3(0.06, 2.1, 0.05))
		r.plate(BR + "starducks/door_restroom.png", Vector3(dx, F + 1.6, PZ + 0.1), Vector3(0, 0, 1), 0.36, 0.24)
	r.plate(BR + "starducks/restrooms.png", Vector3(3.75, F + 2.2, PZ + 0.07), Vector3(0, 0, 1), 1.0, 0.25)
	# staff door: a plate over it on the cafe side
	r.plate(BR + "starducks/door_staff.png", Vector3(-2.1, F + 2.42, PZ + 0.07), Vector3(0, 0, 1), 0.48, 0.32)
	# skirting along the cafe's walls (gaps at the doors)
	r.box("skirt", Vector3((X0 + X1) * 0.5, F + 0.05, PZ + 0.07), Vector3(X1 - X0, 0.1, 0.02))
	# ---- the counter run (customer side +Z, faces the door): pastry case, the till's counter, the pick-up counter
	var CZ := -2.2
	r.prop("pastry_case", 2.25, CZ, 0.0)                    # first thing on the way from the door: you decide here
	r.prop("bar_counter", 0.4, CZ + 0.07, 0.0)              # ORDER HERE (oak and cream, the foot rail on the customer's side)
	r.prop("cash_register", 0.15, CZ, 180.0, 1.11)          # drawer to the staff (kit: staff side +Z)
	r.prop("bar_counter", -1.8, CZ + 0.07, 0.0)             # PICK UP HERE: drinks come out at this end
	# the counters' customer side clad in the brand's oak slats (the kit counter's own front is blue): one badge at the
	# till, plain slats at the pick-up and on the return
	r.plate(BR + "starducks/counter_front.png", Vector3(0.4, F + 0.5, CZ + 0.07 + 0.415), Vector3(0, 0, 1), 2.16, 0.93)
	r.plate(BR + "starducks/counter_plain.png", Vector3(-1.8, F + 0.5, CZ + 0.07 + 0.415), Vector3(0, 0, 1), 2.16, 0.93)
	r.plate(BR + "starducks/counter_plain.png", Vector3(3.37 + 0.415, F + 0.5, -2.95), Vector3(1, 0, 0), 2.16, 0.93)
	# the counter's return on the right closes the staff side off from the restroom corridor; a low wall to the partition
	r.prop("bar_counter", 3.37, -2.95, 90.0)
	r.box("wall_low", Vector3(3.37, F + 0.52, -4.44), Vector3(0.5, 1.04, 0.76))
	# the staff gate on the left (open), a low wall from it to the partition: staff walk out to clear the tables
	r.box("wall_low", Vector3(-2.6, F + 0.52, -4.07), Vector3(0.12, 1.04, 1.54))
	r.box("oak", Vector3(-2.6, F + 1.06, -4.07), Vector3(0.2, 0.04, 1.58))
	# the hanging signs over the counter, both faces (seen from the door and from the staff side)
	for hs: Array in [["order_here", 0.4], ["pickup_here", -1.8]]:
		var hx := float(hs[1])
		r.plate(BR + "starducks/%s.png" % hs[0], Vector3(hx, H - 0.42, CZ + 0.75), Vector3(0, 0, 1), 1.0, 0.25, false, true)
		r.box("rod", Vector3(hx - 0.4, H - 0.15, CZ + 0.75), Vector3(0.012, 0.3, 0.012))
		r.box("rod", Vector3(hx + 0.4, H - 0.15, CZ + 0.75), Vector3(0.012, 0.3, 0.012))
	# ---- the back bar against the partition, under the menu boards: the back counter, two espresso machines (their
	# group heads to the barista, kit +Z), the milk fridge at the end
	r.prop("sideboard", -0.85, PZ + 0.32, 0.0)
	r.prop("espresso_machine", 0.35, PZ + 0.54, 0.0)
	r.prop("espresso_machine", 1.2, PZ + 0.54, 0.0)
	r.prop("drinks_fridge", 2.6, PZ + 0.45, 0.0)
	r.prop("kettle", -1.25, PZ + 0.3, 15.0, 0.85)            # on the back counter: hot water for tea
	r.prop("dish_rack", -0.45, PZ + 0.3, 0.0, 0.85)          # cups drying
	for mb: Array in [["menu_coffee", -1.0], ["menu_drinks", 0.3], ["menu_food", 1.6]]:
		r.plate(BR + "starducks/%s.png" % mb[0], Vector3(float(mb[1]), F + 2.1, PZ + 0.07), Vector3(0, 0, 1), 1.2, 0.8)
	# ---- after the pick-up: milk, sugar, lids at the condiment station; the bin beside it
	r.prop("condiment_station", -3.75, CZ - 0.05, 0.0)       # oak, the milk jugs and the lids on top
	# ---- grab & go on the right wall, along the restroom corridor: cold drinks, bags of coffee to take home, snacks
	r.prop("drinks_fridge", X1 - 0.4, -4.05, -90.0)      # (30 Nov: 0.1 m forward, between the partition at its new z and the coffee shelf)
	r.prop("coffee_grinder_retail_shelf", X1 - 0.22, -3.0, -90.0)
	r.prop("bread_basket_rack", X1 - 0.27, -1.72, -90.0)      # pastries and bread to take away
	# ---- the window bar onto the crossing: an oak ledge along the front storefront, stools facing out
	r.box("oak", Vector3(-2.0, F + 1.04, ZF - 0.2), Vector3(8.6, 0.05, 0.4))
	for bx: float in [-5.9, -3.9, -1.9, 0.1, 1.9]: r.box("rod", Vector3(bx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [-5.85, -5.05, -4.25, -3.45, -1.55, -0.75, 0.05, 0.85, 1.65]: r.prop("bar_stool", sx, ZF - 0.72, 0.0)
	# ---- the communal table: two dining tables end to end, eight chairs, three pendants over it
	for tx: float in [-5.35, -3.85]: r.prop("dining_table", tx, 2.6, 0.0)
	for cx: float in [-5.75, -4.95, -4.15, -3.35]:
		r.prop("dining_chair", cx, 1.9, 0.0); r.prop("dining_chair", cx, 3.3, 180.0)
	# ---- booths under the left windows (and one by the partition): benches face across their table
	for bz: float in [-2.75, 0.0, 5.2]:
		r.prop("restaurant_table", X0 + 0.66, bz, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz + 0.74, 180.0)
	# the brand wall between the two window booths: the mural on the brick
	r.plate(BR + "starducks/mural.png", Vector3(X0 + 0.03, F + 1.72, 2.6), Vector3(1, 0, 0), 2.9, 1.16)
	# ---- two-tops in the middle (pairs), each with two chairs facing across
	for t2: Vector2 in [Vector2(0.4, 2.2), Vector2(2.4, 2.2), Vector2(0.4, 4.6), Vector2(2.4, 4.6), Vector2(-1.6, 4.6)]:
		r.prop("cafe_table", t2.x, t2.y)
		r.prop("cafe_chair", t2.x - 0.55, t2.y, 90.0); r.prop("cafe_chair", t2.x + 0.55, t2.y, -90.0)
	# ---- the lounge corner in the side window: a sofa with its back to the glass, a coffee table, two armchairs
	# facing it, a rug, a reading lamp, a side table with a lamp-plant
	r.prop("rug_living_mcm", 6.95, 2.2, 90.0)
	r.prop("sofa_3seat", X1 - 0.5, 2.2, -90.0)
	r.prop("coffee_table", 6.95, 2.2, 90.0)
	r.prop("lounge_chair", 5.8, 1.42, 90.0); r.prop("lounge_chair", 5.8, 2.98, 90.0)
	r.prop("floor_lamp", X1 - 0.35, 0.75)
	r.prop("side_table", X1 - 0.35, 3.75)
	r.prop("books_stack", 6.95, 2.4, 20.0, 0.4)
	# ---- the wall by the door (front, x 2.5..5.9): the chalkboard of the day, the wi-fi plate, a plant
	r.plate(BR + "starducks/chalk.png", Vector3(4.3, F + 1.4, ZF - 0.03), Vector3(0, 0, -1), 0.58, 0.85)
	r.plate(BR + "starducks/door_wifi.png", Vector3(3.3, F + 1.55, ZF - 0.03), Vector3(0, 0, -1), 0.45, 0.3)
	r.prop("potted_plant", 3.1, ZF - 0.35)
	# ---- art on the green partition over the condiment station and the back booth, a clock where staff see it
	r.prop("gallery_frame", -7.4, PZ + 0.1, 0.0, 1.35)
	r.prop("gallery_frame", -6.2, PZ + 0.1, 0.0, 1.35)
	r.prop("frame_print_large", -4.0, PZ + 0.1, 0.0, 1.55)
	r.prop("clock_wall_sunburst", -3.1, PZ + 0.08, 0.0, 2.25)
	# ---- plants and bins where people pass
	r.prop("potted_plant", X0 + 0.35, ZF - 0.35)          # the front-left corner, end of the window bar
	r.prop("potted_plant", -2.95, -1.45)                  # by the staff gate, softens the counter's end
	r.prop("plant_potted_leafy", 4.1, -0.9)               # at the head of the queue, by the counter's return
	r.prop("indoor_bin", 4.05, PZ + 0.25)                 # at the corridor to the restrooms, against the partition
	r.prop("indoor_bin", X0 + 0.25, 1.35)                 # against the brick between the window booth and the mural
	# ---- back of house: stock on the left (cabinets, boxes by the roll-up), the manager's corner on the right
	r.prop("storage_cabinet", X0 + 0.5, ZB + 0.28, 0.0)
	r.prop("storage_cabinet", X0 + 1.45, ZB + 0.28, 0.0)
	r.prop("wall_shelf", X0 + 0.2, -6.3, 90.0)
	r.prop("box_stack", -3.25, ZB + 0.45, 10.0)
	r.prop("box_open", -2.4, -6.6, -25.0)
	r.prop("office_desk", 2.7, ZB + 0.4, 0.0)
	r.prop("office_chair", 2.7, ZB + 1.0, 180.0)
	r.prop("filing_cabinet", 3.75, ZB + 0.34, 0.0)
	r.prop("water_cooler", 1.35, ZB + 0.25, 0.0)
	r.prop("noticeboard_wall", 4.33, -6.2, -90.0, 1.0)
	# ---- light: two lamps over the counter, one over the communal table (three shades), one per booth pair, one over
	# the window bar, the lounge's lamp, the back room's panel; daylight from the two storefronts
	r.pendant(0.4, CZ - 0.15, H, 0.5, Color(1.0, 0.82, 0.6), 1.4, 5.0)
	r.pendant(2.25, CZ - 0.15, H, 0.5, Color(1.0, 0.82, 0.6), 1.2, 4.5)
	_shade(r, -1.8, CZ - 0.15, H, 0.5)
	r.pendant(-4.6, 2.6, H, 0.55, Color(1.0, 0.8, 0.56), 1.6, 5.5)
	_shade(r, -5.6, 2.6, H, 0.55); _shade(r, -3.6, 2.6, H, 0.55)
	r.pendant(X0 + 0.66, 0.0, H, 0.6, Color(1.0, 0.8, 0.56), 1.2, 4.5)
	_shade(r, X0 + 0.66, 5.2, H, 0.6); _shade(r, X0 + 0.66, -2.75, H, 0.6)
	r.pendant(-2.0, ZF - 0.6, H, 0.45, Color(1.0, 0.84, 0.62), 1.2, 6.0)
	r.pendant(1.4, 3.4, H, 0.0, Color(1.0, 0.9, 0.75), 1.0, 6.0, true)      # a flush panel over the two-tops
	var lamp := OmniLight3D.new(); lamp.position = Vector3(X1 - 0.35, F + 1.45, 0.75); lamp.light_color = Color(1.0, 0.78, 0.5)
	lamp.light_energy = 0.9; lamp.omni_range = 3.5; r.lights.add_child(lamp)
	r.pendant(-2.5, -6.3, H, 0.0, Color(0.95, 0.97, 1.0), 1.0, 5.5, true)
	_daylight(r, -2.0, F + 1.6, ZF - 0.8, 0.6, 6.5)
	_daylight(r, X1 - 0.8, F + 1.6, 3.0, 0.5, 5.5)
	# ---- worn floor: door to the counter, the queue, behind the counter, to the restrooms, to the pick-up
	_wear(r, F, [[4.6, 0.6, 3.4, 1.4], [1.2, -1.3, 3.0, 0.9], [0.7, -3.3, 4.6, 1.2], [6.2, -3.6, 2.2, 1.2], [-1.6, -1.4, 1.6, 0.8]])
	# ---- outside (Yasin 29 Nov: "the outside sign is way too small for the size of the shop"; "the store front is all
	# black from outside"): a box sign the length of each storefront over its awning, the badge at both ends; the
	# round blade sign at the corner over the door, bigger; on each storefront a picture of this room seen through it
	# from the pavement (tools/city/rooms/storefront_pics.gd), the window decal over it
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.06, 0.24, 0.16))
	r.box("sign_box", Vector3(-0.5, 3.6, 8.06), Vector3(12.3, 0.6, 0.12))
	r.plate(BR + "starducks/band_front.png", Vector3(-0.5, 3.6, 8.125), Vector3(0, 0, 1), 12.2, 0.56, true)
	r.box("sign_box", Vector3(9.06, 3.6, 3.0), Vector3(0.12, 0.6, 8.1))
	r.plate(BR + "starducks/band_side.png", Vector3(9.125, 3.6, 3.0), Vector3(1, 0, 0), 8.0, 0.56, true)
	r.blade(BR + "starducks/blade.png", "front", 8.0, 8.25, 4.0, 1.1, 0.85)
	# the storefronts: [name, axis, glass plane, room wall, s0, s1, y0, y1, panes] (the glass between bulkhead and head)
	var fronts := [["front", "z", 7.88, ZF, -6.5, 2.5, 0.55, 2.75, 6], ["side", "x", 8.88, X1, -1.0, 7.0, 0.55, 2.75, 5]]
	for sf: Array in fronts:
		var pic := "res://map_dc/coronado/city_kit/interiors/rooms/pics/sd_b_nw_%s.png" % sf[0]
		var mid := (float(sf[4]) + float(sf[5])) * 0.5; var my := (float(sf[6]) + float(sf[7])) * 0.5
		var w := float(sf[5]) - float(sf[4]); var h := float(sf[7]) - float(sf[6])
		var n := Vector3(0, 0, 1) if sf[1] == "z" else Vector3(1, 0, 0)
		var at := float(sf[2])
		var cpic := Vector3(mid, my, at + 0.012) if sf[1] == "z" else Vector3(at + 0.012, my, mid)
		# (30 Nov, R11 shot 11: "isnt shown parallax, just painted over the window static") the room in depth (room_lib
		# storefront_view); the flat picture only until its faces are made
		var view := r.storefront_view(id, String(sf[0]), String(sf[1]), at, float(sf[3]), float(sf[4]), float(sf[5]), float(sf[6]), float(sf[7]))
		if not view and FileAccess.file_exists(pic): r.plate(pic, cpic, n, w, h)
		if view: _mullions(r, sf)
		var cdec := Vector3(mid, 1.6, at + 0.03) if sf[1] == "z" else Vector3(at + 0.03, 1.6, mid)
		r.plate(BR + "starducks/window.png", cdec, n, 2.3, 1.35, false, false, view)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "cafe", "name": "Starducks", "chain": "starducks",
		"staff_look": [{"body": "npc_09", "skin": "res://assets/people/uniforms/starducks/npc_09_basecolor.jpg"},
			{"body": "npc_10", "skin": "res://assets/people/uniforms/starducks/npc_10_basecolor.jpg"}]})
	r.save(id)
	root.free()

## the storefronts of a room: the picture of the room through each one (storefront_pics.gd, made after a first build) and
## a decal over it. fronts: [name, axis, glass plane, room wall, s0, s1, y0, y1, panes]
func _storefronts(r: R, room: String, fronts: Array, decal: String, dw: float, dh: float, dy := 1.6) -> void:
	for sf: Array in fronts:
		var pic := "res://map_dc/coronado/city_kit/interiors/rooms/pics/%s_%s.png" % [room, sf[0]]
		var mid := (float(sf[4]) + float(sf[5])) * 0.5; var my := (float(sf[6]) + float(sf[7])) * 0.5
		var w := float(sf[5]) - float(sf[4]); var h := float(sf[7]) - float(sf[6])
		var n := Vector3(0, 0, 1) if sf[1] == "z" else Vector3(1, 0, 0)
		var at := float(sf[2])
		# (30 Nov, R11 shot 11: "isnt shown parallax, just painted over the window static") the room in depth (room_lib
		# storefront_view); the flat picture only until its faces are made
		var view := r.storefront_view(room, String(sf[0]), String(sf[1]), at, float(sf[3]), float(sf[4]), float(sf[5]), float(sf[6]), float(sf[7]))
		if not view and FileAccess.file_exists(pic): r.plate(pic, Vector3(mid, my, at + 0.012) if sf[1] == "z" else Vector3(at + 0.012, my, mid), n, w, h)
		if view: _mullions(r, sf)
		if decal != "": r.plate(decal, Vector3(mid, dy, at + 0.03) if sf[1] == "z" else Vector3(at + 0.03, dy, mid), n, minf(dw, w - 0.1), minf(dh, (w - 0.1) * dh / dw), false, false, view)

## the storefront's mullions over its room view (the flat picture had them painted in): a dark bar between its panes
## and round its edge, on the glass, in front of the view (BrandGlass)
func _mullions(r: R, sf: Array) -> void:
	var panes := int(sf[8]) if sf.size() > 8 else 1
	var s0 := float(sf[4]); var s1 := float(sf[5]); var y0 := float(sf[6]); var y1 := float(sf[7]); var at := float(sf[2])
	var n := Vector3(0, 0, 1) if sf[1] == "z" else Vector3(1, 0, 0)
	var mp := "res://map_dc/coronado/city_kit/interiors/rooms/pics/mullion.png"
	for k in range(0, panes + 1):
		var a := s0 + (s1 - s0) * k / maxi(panes, 1) + (0.035 if k == 0 else (-0.035 if k == panes else 0.0))
		r.plate(mp, Vector3(a, (y0 + y1) * 0.5, at + 0.025) if sf[1] == "z" else Vector3(at + 0.025, (y0 + y1) * 0.5, a), n, 0.07, y1 - y0, false, false, true)
	for yy: float in [y0 + 0.035, y1 - 0.035]:
		r.plate(mp, Vector3((s0 + s1) * 0.5, yy, at + 0.025) if sf[1] == "z" else Vector3(at + 0.025, yy, (s0 + s1) * 0.5), n, s1 - s0, 0.07, false, false, true)

## ========================================================================================== 6 SEVEN (the first branch)
## Gritty Edge, g_v3_g4sw: ck_svc_trade_1d, a single-storey trade block (the old G Ave Mini Mart). Inside 11 x 10.95 m,
## a 3.4 m ceiling. Front: the door at x -3 with a small storefront either side (x -4.9, -1.1); back: a roll-up (x 3).
## A 24-hour store, read from the door: the clerk behind the counter on the right, facing you (he sees who comes in);
## the hot coffee and hot dog bar beside him; three runs of aisles straight ahead under their signs, the cold drinks
## the whole length of the back wall (you walk past everything to reach them), shelves down both side walls, ice cream
## and donuts on the right, ice by the door; the ATM and the lottery at the front, baskets by the door; the stock room
## behind a partition at the back right, its door by the roll-up.
func _six_seven(id := "ss_g4sw") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/ck_svc_trade_1d"]
	var X0 := -5.5; var X1 := 5.5; var ZB := -5.6; var ZF := 5.35; var F := 0.02; var H := 3.4
	var PZ := -3.6      # the stock room's partition (x 0 .. X1)
	r.mat("floor", "Tiles141", 1.2, Color(0.93, 0.93, 0.9))
	r.mat("sfloor", "Concrete034", 2.0, Color(0.8, 0.8, 0.78))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.97, 0.97, 0.95))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.16, 0.22, 0.45))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(1, 1, 1))
	r.mat("wall_low", "Wood058", 1.0, Color(0.3, 0.3, 0.32))
	r.mat("door", "Wood058", 1.0, Color(0.4, 0.4, 0.42))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.25, 0.25, 0.27))
	r.plain("skirt", Color(0.16, 0.16, 0.18), 0.5)
	r.plain("light_panel", Color(1.0, 1.0, 0.97), 0.3, 1.4)
	r.plain("pendant_shade", Color(0.1, 0.12, 0.2), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.95, 0.85), 0.3, 6.0)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.flat("floor", X0, ZB, X1, ZF, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	# the stock room: a navy partition from x 0 to the right wall, a staff door at its right end (by the roll-up)
	r.box("wall_navy", Vector3((0.0 + 4.1) * 0.5, (F + H) * 0.5, PZ), Vector3(4.1, H - F, 0.12))
	r.box("wall_navy", Vector3(4.1 + 0.45, (2.2 + H) * 0.5, PZ), Vector3(0.9, H - 2.2, 0.12))
	r.box("wall_navy", Vector3((5.0 + X1) * 0.5, (F + H) * 0.5, PZ), Vector3(X1 - 5.0, H - F, 0.12))
	r.box("wall_navy", Vector3(0.0, (F + H) * 0.5, (ZB + PZ) * 0.5), Vector3(0.12, H - F, PZ - ZB))
	r.flat("sfloor", 0.06, ZB, X1, PZ - 0.06, F + 0.002)
	r.plate(BR + "starducks/door_staff.png", Vector3(4.55, F + 2.45, PZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	# ---- the clerk's corner: the counter facing into the store (kit: staff side +Z = toward the front wall), the till on
	# it, behind him a back counter with the cigarettes, the ID notice over it; a low wall closes his corner on the right
	r.prop("checkout_counter", 2.2, 3.6, 0.0)
	r.prop("cash_register", 2.55, 3.65, 0.0, 0.95)
	r.prop("sideboard", 2.2, ZF - 0.27, 180.0)
	r.prop("cigarette_cabinet", 2.2, ZF - 0.19, 180.0, 0.85)
	r.box("wall_low", Vector3(3.36, F + 0.55, 4.67), Vector3(0.1, 1.1, 1.36))
	r.plate(BR + "6seven/notice_id.png", Vector3(2.2, F + 2.45, ZF - 0.02), Vector3(0, 0, -1), 0.8, 0.4)
	r.plate(BR + "6seven/pay_here.png", Vector3(2.2, H - 0.5, 3.15), Vector3(0, 0, 1), 1.2, 0.3, false, true)
	for rx: float in [1.7, 2.7]: r.box("rod", Vector3(rx, H - 0.17, 3.15), Vector3(0.012, 0.34, 0.012))
	# ---- the hot bar right of the clerk, against the front wall: coffee and the roller grill; donuts beside it
	r.prop("coffee_station_roller_grill", 4.65, ZF - 0.36, 180.0)
	r.plate(BR + "6seven/poster_coffee.png", Vector3(4.2, F + 2.45, ZF - 0.02), Vector3(0, 0, -1), 0.5, 0.7)
	r.plate(BR + "6seven/poster_hotdog.png", Vector3(5.0, F + 2.45, ZF - 0.02), Vector3(0, 0, -1), 0.5, 0.7)
	r.plate(BR + "6seven/coffee_bar.png", Vector3(4.65, H - 0.5, 3.75), Vector3(0, 0, 1), 1.3, 0.33, false, true)
	for rx2: float in [4.1, 5.2]: r.box("rod", Vector3(rx2, H - 0.17, 3.75), Vector3(0.012, 0.34, 0.012))
	r.prop("donut_display_rack", X1 - 0.33, 2.25, -90.0)
	# ---- the front: the ATM and the lottery by the till, the baskets by the door, ice under the left window, a bin
	r.prop("lottery_atm_stand", 0.45, ZF - 0.31, 180.0)
	r.prop("shopping_basket_stack", -1.2, ZF - 0.3)
	r.prop("ice_merchandiser", X0 + 0.42, 2.4, 90.0)
	r.plate(BR + "6seven/poster_ice.png", Vector3(X0 + 0.02, F + 2.35, 2.4), Vector3(1, 0, 0), 0.5, 0.7)
	r.prop("indoor_bin", -4.45, ZF - 0.25)
	r.plate(BR + "6seven/notice_shoes.png", Vector3(X0 + 0.02, F + 1.65, 4.3), Vector3(1, 0, 0), 0.7, 0.35)
	r.plate(BR + "6seven/notice_thanks.png", Vector3(-3.0, 3.2, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	# ---- the aisles: three runs of two double-sided gondolas, each under its sign; magazines on the end facing the till
	for ar: Array in [[-3.6, "aisle_snacks"], [-1.6, "aisle_food"], [0.4, "aisle_home"]]:
		var ax := float(ar[0])
		r.prop("gondola_aisle", ax, -1.9, 90.0); r.prop("gondola_aisle", ax, -0.68, 90.0)
		r.plate(BR + "6seven/%s.png" % ar[1], Vector3(ax, H - 0.45, -1.3), Vector3(0, 0, 1), 1.2, 0.3, false, true)
		r.box("rod", Vector3(ax - 0.5, H - 0.15, -1.3), Vector3(0.012, 0.3, 0.012)); r.box("rod", Vector3(ax + 0.5, H - 0.15, -1.3), Vector3(0.012, 0.3, 0.012))
	r.prop("magazine_rack", 0.4, 0.17, 0.0)
	r.prop("bargain_bin", -1.6, 0.4, 0.0)
	# ---- the walls: cold drinks the length of the back wall (to x 0), shelves down the left wall, shelves and the ice
	# cream freezer on the right; DRINKS over the fridges
	for k in 7: r.prop("drinks_fridge", X0 + 0.39 + 0.78 * k, ZB + 0.39, 0.0)
	r.plate(BR + "6seven/aisle_drinks.png", Vector3(-2.75, 2.65, ZB + 0.02), Vector3(0, 0, 1), 2.4, 0.6)
	for lz: float in [-3.0, -1.8, -0.6, 0.6]: r.prop("grocery_shelf", X0 + 0.24, lz, 90.0)
	r.prop("grocery_shelf", X1 - 0.24, -2.9, -90.0); r.prop("grocery_shelf", X1 - 0.24, -1.7, -90.0)
	r.prop("chest_freezer", X1 - 0.38, 0.0, -90.0)
	r.prop("grocery_shelf", 1.0, PZ + 0.3, 0.0); r.prop("grocery_shelf", 2.2, PZ + 0.3, 0.0)
	r.prop("security_mirror", X0 + 0.25, ZB + 0.25, 45.0, 2.45)
	# ---- the stock room: racks, boxes, the mop corner
	# (30 Nov, R11 "prop in front of staff door, game wide"): the pallet racking (2.8 m) stood in front of the delivery
	# roll-up (x 1.4 .. 4.6); the 2 m deep stock room has no other wall it fits: a wall shelf on its left wall instead
	r.prop("wall_shelf", 0.24, -4.6, 90.0)
	r.prop("box_stack", 1.6, -4.2, 15.0); r.prop("box_open", 4.55, -5.25, -20.0)      # (30 Nov: the boxes off the new wall shelf)
	r.prop("wall_shelf", X1 - 0.18, -4.6, -90.0)
	# ---- light: bright panels over the store, one over the counter, the stock room's; daylight at the windows
	for lp: Vector2 in [Vector2(-3.6, -2.6), Vector2(-1.6, -2.6), Vector2(-3.6, 0.6), Vector2(-1.6, 0.6), Vector2(1.6, 0.3), Vector2(2.2, 3.9)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.85, 6.0, true)
	r.pendant(-4.2, 3.0, H, 0.0, Color(1.0, 0.98, 0.94), 0.0, 0.1, true)
	r.pendant(2.6, -4.6, H, 0.0, Color(0.95, 0.97, 1.0), 0.9, 4.5, true)
	_daylight(r, -3.0, F + 1.8, ZF - 0.7, 0.5, 5.0)
	_wear(r, F, [[-3.0, 4.0, 1.6, 2.4], [-0.6, 2.6, 4.4, 1.2], [1.8, 2.95, 1.8, 0.6], [-2.6, -1.3, 0.9, 2.6], [-0.6, -1.3, 0.9, 2.6], [-2.6, -4.2, 4.6, 1.0]])
	# ---- outside: one box sign the whole width of the front over the canopy (the building's 5.2 m board inside it), the
	# storefront pictures and the decals
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.1, 0.16, 0.36))
	r.box("sign_box", Vector3(0.0, 3.8, 6.06), Vector3(11.3, 0.84, 0.12))
	r.plate(BR + "6seven/band_front.png", Vector3(0.0, 3.8, 6.125), Vector3(0, 0, 1), 11.2, 0.8, true)
	var fronts := [["w1", "z", 5.9, ZF, -5.65, -4.15, 1.35, 2.75, 1], ["w2", "z", 5.9, ZF, -1.85, -0.35, 1.35, 2.75, 1]]
	_storefronts(r, id, fronts, BR + "6seven/window.png", 1.3, 0.81, 2.05)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "corner_shop", "name": "6 Seven", "chain": "6seven"})
	r.save(id)
	root.free()

## ================================================================================= CROWNADO ENGLISH SCHOOL (learning)
## City Centre, n_cc_b2_n: the left bay (x -5.7 .. 2.2) of a brick row (ck_brk3_row2); the right bay is the flats' stair.
## Inside 7.7 x 12.97 m, ceiling 2.95. Front: the door (x -1.1), a storefront (x -3.8), a window (x 1.3); left wall:
## windows at z -4 and 4; back: a fire door (x -3) and two small windows.
## A learning place (KEEP_LIST A1): from the door, the lobby - the receptionist at her desk facing you, two chairs for
## visitors, the bench in the window where people wait for class, the class times, "Hello" in eight languages; straight
## through the open doorway, Classroom 1: twenty chairs in four rows facing the whiteboard, the alphabet over it, the
## teacher's desk with the globe, the walls that teach (colours, numbers, days, classroom English), books, a clock.
func _english_school() -> void:
	var s := _start("es_cc_b2", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/ck_brk3_row2"]
	var X0 := -5.55; var X1 := 2.14; var ZB := -6.62; var ZF := 6.35; var F := 0.02; var H := 2.95
	var PZ := 2.3
	r.mat("floor", "WoodFloor034", 2.0, Color(0.95, 0.9, 0.82))
	r.mat("cfloor", "Carpet012", 1.5, Color(0.6, 0.66, 0.78))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.98, 0.96, 0.9))
	r.mat("wall_blue", "PaintedPlaster017", 2.0, Color(0.35, 0.58, 0.82))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(1, 1, 1))
	r.mat("door", "Wood058", 1.0, Color(0.55, 0.42, 0.3))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.45, 0.33, 0.22))
	r.mat("wains", "Wood058", 1.0, Color(0.55, 0.42, 0.3))
	r.plain("skirt", Color(0.16, 0.14, 0.12), 0.5)
	r.plain("light_panel", Color(1.0, 0.99, 0.95), 0.3, 1.4)
	r.plain("pendant_shade", Color(0.12, 0.3, 0.55), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	r.flat("floor", X0, PZ, X1, ZF, F); r.flat("cfloor", X0, ZB, X1, PZ, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H, {"front": true, "back": true, "left": true, "right": false})
	# the partition: blue, an open doorway (x -1.6 .. -0.6) in line with the entrance, a header over it, a frame
	r.box("wall_blue", Vector3((X0 - 1.6) * 0.5, (F + H) * 0.5, PZ), Vector3(-1.6 - X0, H - F, 0.12))
	r.box("wall_blue", Vector3((-0.6 + X1) * 0.5, (F + H) * 0.5, PZ), Vector3(X1 + 0.6, H - F, 0.12))
	r.box("wall_blue", Vector3(-1.1, (2.2 + H) * 0.5, PZ), Vector3(1.0, H - 2.2, 0.12))
	for fx: float in [-1.63, -0.57]: r.box("wains", Vector3(fx, F + 1.1, PZ), Vector3(0.06, 2.2, 0.16))
	r.box("wains", Vector3(-1.1, F + 2.23, PZ), Vector3(1.12, 0.06, 0.16))
	r.plate(BR + "english_school/door_class.png", Vector3(-1.1, F + 2.48, PZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	# ---- the lobby: the receptionist's desk (she sits on its +X side facing the door path), two visitors' chairs,
	# the bench in the window, leaflets, the water cooler, a plant; the class times and "welcome" on the partition,
	# the school's badge on the left wall
	r.prop("office_desk", 1.05, 4.0, 90.0)      # (29 Nov: she stands at it now - CityShops puts her there; the chair went)
	r.prop("side_chair", 0.05, 3.55, 90.0); r.prop("side_chair", 0.05, 4.45, 90.0)
	r.prop("waiting_bench", -3.8, ZF - 0.4, 180.0)
	r.prop("brochure_rack", -2.55, PZ + 0.3, 0.0)
	r.prop("water_cooler", X1 - 0.25, PZ + 0.3, 0.0)
	r.prop("potted_plant", X0 + 0.3, PZ + 0.35)
	r.prop("indoor_bin", -0.2, PZ + 0.3)
	r.plate(BR + "english_school/welcome.png", Vector3(-3.7, F + 1.7, PZ + 0.07), Vector3(0, 0, 1), 1.5, 0.6)
	r.plate(BR + "english_school/timetable.png", Vector3(1.05, F + 1.7, PZ + 0.07), Vector3(0, 0, 1), 0.85, 0.72)
	r.plate(BR + "english_school/logo.png", Vector3(X0 + 0.02, F + 1.7, 5.35), Vector3(1, 0, 0), 0.9, 0.9)
	# ---- Classroom 1: the whiteboard on the back wall (clear of the fire door at x -3.5 .. -2.5), the alphabet over it,
	# the teacher's desk to its right (she sits facing the class), the globe on it, twenty chairs in four rows of five
	# facing the board with an aisle up the middle
	r.prop("whiteboard_wall", -0.95, ZB + 0.07, 0.0, 0.85)
	r.plate(BR + "english_school/alphabet.png", Vector3(-0.95, F + 2.55, ZB + 0.02), Vector3(0, 0, 1), 2.6, 0.24)
	r.prop("office_desk", 1.2, ZB + 1.0, 180.0)
	r.prop("office_chair", 1.2, ZB + 0.45, 0.0)
	r.prop("globe_desktop", 1.7, ZB + 1.1, 0.0, 0.76)
	for rz: float in [-3.75, -2.5, -1.25, 0.0]:
		for cx: float in [-4.75, -3.65, -2.55, -0.85, 0.25]:
			r.prop("tablet_arm_chair", cx, rz, 180.0)
	# the walls that teach: colours and numbers on the left (clear of the window at z -4.6 .. -3.4), classroom English
	# and the days on the right; books and the notice board; a clock over the doorway the class can see
	r.plate(BR + "english_school/colours.png", Vector3(X0 + 0.02, F + 1.65, -1.6), Vector3(1, 0, 0), 1.4, 0.7)
	r.plate(BR + "english_school/numbers.png", Vector3(X0 + 0.02, F + 1.65, 0.6), Vector3(1, 0, 0), 1.4, 0.7)
	r.plate(BR + "english_school/classroom_english.png", Vector3(X1 - 0.02, F + 1.6, -2.4), Vector3(-1, 0, 0), 1.0, 1.1)
	r.plate(BR + "english_school/days.png", Vector3(X1 - 0.02, F + 1.65, -0.3), Vector3(-1, 0, 0), 1.4, 0.7)
	r.prop("bookcase", X1 - 0.18, -4.4, -90.0)
	r.prop("noticeboard_wall", X1 - 0.06, 1.3, -90.0, 1.0)
	r.prop("clock_wall_sunburst", -2.6, PZ - 0.08, 180.0, 2.35)
	r.prop("potted_plant", X0 + 0.3, ZB + 0.35)
	r.prop("indoor_bin", X1 - 0.2, ZB + 0.2)
	r.prop("water_cooler", X0 + 0.25, -5.5, 90.0)
	# ---- light: four panels over the class, two pendants in the lobby; daylight at the storefront
	for lp: Vector2 in [Vector2(-3.4, -3.4), Vector2(-0.4, -3.4), Vector2(-3.4, -0.6), Vector2(-0.4, -0.6)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 5.5, true)
	r.pendant(-3.0, 4.3, H, 0.55, Color(1.0, 0.82, 0.6), 1.1, 5.0)
	r.pendant(0.6, 4.0, H, 0.55, Color(1.0, 0.82, 0.6), 1.0, 4.5)
	_daylight(r, -3.8, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[-1.1, 4.3, 1.2, 3.4], [-1.1, 1.0, 1.0, 2.6], [-1.75, -2.0, 0.6, 4.0], [0.6, 4.0, 1.4, 1.2]])
	# ---- outside: a box sign over the storefront and the door (the building's board inside it); the storefront picture
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.12, 0.4, 0.66))
	r.box("sign_box", Vector3(-2.85, 3.48, 7.06), Vector3(5.4, 0.58, 0.12))
	r.plate(BR + "english_school/band_front.png", Vector3(-2.85, 3.48, 7.125), Vector3(0, 0, 1), 5.3, 0.53, true)
	var fronts := [["front", "z", 6.88, ZF, -5.4, -2.2, 0.55, 2.75, 2]]
	_storefronts(r, "es_cc_b2", fronts, BR + "english_school/logo.png", 0.9, 0.9, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "school", "name": "Crownado English School", "chain": "english_school",
		# (29 Nov) no till: the receptionist stands at her desk facing the way in, the visitor in front of it
		"staff": [1.75, 4.0, -PI * 0.5], "queue": [0.5, 4.0, PI * 0.5]})
	r.save("es_cc_b2")
	root.free()

## a contract copy with the shop doors at these places turned into shut doors (in memory; the file is not changed)
func _shut_doors(model: String, alongs: Array) -> Dictionary:
	var c: Dictionary = (rc[model] as Dictionary).duplicate(true)
	for o: Dictionary in c.openings:
		if String(o.region) == "O_shopdoor" and String(o.facade) == "front" and alongs.any(func(a: float) -> bool: return absf(float(o.along) - a) < 0.1):
			o.region = "O_apt_door"
	return c

## ====================================================================================== BURGER KONG (the first branch)
## Commercial Strip, m_ne: ck/mod_fastfood, the strip's fast-food box (the old McDowell's). Inside 11.36 x 10.97 m,
## a 3.4 m ceiling. Front: two doors (x -4.8 in, x 1.2 in and out) and two storefronts (x -1.6, x 4.4).
## Read from the middle door: the counter straight ahead under the three menu boards, ORDER HERE at the till on the
## left, PICK UP on the right, the kitchen open behind it (the line, the warming table); the drinks machine, the
## condiments and the tray return to the right of the counter, on the way out; booths down both side walls, tables in
## the middle for families (a high chair), a window counter with stools onto the strip; the posters of the day.
func _burger_kong() -> void:
	var s := _start("bk_m_ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var model := "ck/mod_fastfood"
	var c: Dictionary = rc[model]
	var X0 := -5.68; var X1 := 5.68; var ZB := -5.62; var ZF := 5.35; var F := 0.02; var H := 3.4
	var KZ := -2.6      # the kitchen's line: walls either side of the counter opening (x -2.6 .. 2.0), a header over it
	r.mat("floor", "Terrazzo005", 2.0, Color(0.98, 0.92, 0.85))
	r.mat("kfloor", "Tiles143", 1.0, Color(0.85, 0.85, 0.85))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(1.0, 0.95, 0.86))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.72, 0.16, 0.12))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(1, 1, 1))
	r.mat("wains", "Wood058", 1.0, Color(0.42, 0.24, 0.14))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.mat("door", "Wood058", 1.0, Color(0.5, 0.35, 0.22))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.42, 0.24, 0.14))
	r.plain("skirt", Color(0.2, 0.1, 0.06), 0.5)
	r.plain("light_panel", Color(1.0, 0.98, 0.94), 0.3, 1.4)
	r.plain("pendant_shade", Color(0.75, 0.15, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.flat("floor", X0, KZ, X1, ZF, F); r.flat("kfloor", X0, ZB, X1, KZ, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	r.window_inside("z", ZF, 3.0, X1 - 0.05, 0.8, 2.4, "storefront", 1.0)      # (the right storefront runs past the room's corner)
	# the kitchen wall: red on the dining side, the counter's opening with a header carrying the menus; a staff door
	r.box("wall_red", Vector3((X0 - 2.6) * 0.5, (F + H) * 0.5, KZ), Vector3(-2.6 - X0, H - F, 0.12))
	# (30 Nov, the room walker: the staff's way into the kitchen past the counter's right end was 0.69 m, the body could
	# not get through - under the 0.8 m rule: the opening 0.2 m wider on the right, to x 2.2)
	r.box("wall_red", Vector3((2.2 + X1) * 0.5, (F + H) * 0.5, KZ), Vector3(X1 - 2.2, H - F, 0.12))
	r.box("wall_red", Vector3(-0.2, (2.3 + H) * 0.5, KZ), Vector3(4.8, H - 2.3, 0.12))
	r.box("wains", Vector3((X0 + X1) * 0.5, F + 0.5, KZ + 0.075), Vector3(X1 - X0, 1.0, 0.03))
	for mb: Array in [["menu_burgers", -1.75], ["menu_sides", -0.3], ["menu_kids", 1.15]]:
		r.plate(BR + "burgerkong/%s.png" % mb[0], Vector3(float(mb[1]), 2.85, KZ + 0.07), Vector3(0, 0, 1), 1.38, 0.92)
	# ---- the counter in the opening: two tills (ORDER HERE), the pick-up end; clad in the brand's red
	r.prop("shop_counter", -1.5, KZ + 0.42, 0.0); r.prop("shop_counter", 0.4, KZ + 0.42, 0.0)
	r.prop("cash_register", -1.75, KZ + 0.38, 180.0, 0.964); r.prop("cash_register", -0.3, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "burgerkong/counter_front.png", Vector3(-1.5, F + 0.5, KZ + 0.42 + 0.345), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "burgerkong/counter_plain.png", Vector3(0.4, F + 0.5, KZ + 0.42 + 0.345), Vector3(0, 0, 1), 1.82, 0.95)
	# (hung under the menu boards, over head height, so they do not cover the menus from the room)
	r.plate(BR + "burgerkong/order_here.png", Vector3(-1.0, 2.4, KZ + 1.0), Vector3(0, 0, 1), 1.0, 0.25, false, true)
	r.plate(BR + "burgerkong/pick_up.png", Vector3(0.8, 2.4, KZ + 1.0), Vector3(0, 0, 1), 1.0, 0.25, false, true)
	for rx: float in [-1.4, -0.6, 0.4, 1.2]: r.box("rod", Vector3(rx, (H + 2.52) * 0.5, KZ + 1.0), Vector3(0.012, H - 2.52, 0.012))
	# ---- the kitchen: the line along the back wall, the warming table facing the counter, the fridge, shelves
	# (30 Nov, R11 "prop in front of staff door, game wide"): the line stood across the back door (x -2.3 .. -1.3): now either side of it; the wall shelf
	# was in front of the shut side door (z -5.1 .. -4.1): moved up the wall
	r.prop("kitchen_line", -4.4, ZB + 0.45, 0.0); r.prop("kitchen_line", 0.0, ZB + 0.45, 0.0)
	r.prop("steam_table", 0.5, -3.5, 0.0)      # (30 Nov, the room walker: 0.4 m left, so the staff can turn into the kitchen past the counter's end)
	r.prop("drinks_fridge", 2.7, ZB + 0.42, 0.0)
	r.prop("wall_shelf", X1 - 0.18, -3.3, -90.0)
	r.prop("storage_cabinet", X0 + 0.27, -4.0, 90.0)
	# ---- right of the counter, on the way out: drinks, condiments, the tray return with its notice
	r.prop("soda_fountain", 2.75, KZ + 0.4, 0.0)
	r.prop("condiment_station", 3.9, KZ + 0.32, 0.0)
	r.prop("tray_return_condiment_station", 5.05, KZ + 0.38, 0.0)
	r.plate(BR + "burgerkong/notice_tray.png", Vector3(5.05, F + 2.0, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "burgerkong/notice_wifi.png", Vector3(-4.1, F + 1.7, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# ---- booths down both side walls (under the high windows), benches facing across their tables
	for bz: float in [-0.7, 1.9]:
		r.prop("restaurant_table", X0 + 0.66, bz, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz + 0.74, 180.0)
	for bz2: float in [-0.7, 1.9]:
		r.prop("restaurant_table", X1 - 0.66, bz2, 0.0)
		r.prop("booth_bench", X1 - 0.66, bz2 - 0.74, 0.0); r.prop("booth_bench", X1 - 0.66, bz2 + 0.74, 180.0)
	# ---- family tables in the middle-left (the aisle from the middle door to the counter stays clear), a high chair
	for tz: float in [-0.2, 2.2]:
		r.prop("restaurant_table", -2.6, tz, 0.0)
		for cx: float in [-2.95, -2.25]:
			r.prop("cafe_chair", cx, tz - 0.62, 0.0); r.prop("cafe_chair", cx, tz + 0.62, 180.0)
	r.prop("high_chair", -1.6, 2.2, -90.0)
	r.prop("restaurant_table", 3.4, 0.4, 0.0)
	for cx2: float in [3.05, 3.75]:
		r.prop("cafe_chair", cx2, -0.22, 0.0); r.prop("cafe_chair", cx2, 1.02, 180.0)
	# ---- the window counter onto the strip under the left storefront, stools facing out
	r.box("oak", Vector3(-1.6, F + 1.04, ZF - 0.2), Vector3(2.7, 0.05, 0.4))
	for bx: float in [-2.6, -0.6]: r.box("rod", Vector3(bx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [-2.5, -1.6, -0.7]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	# ---- the day's posters on the side walls over the booths' tables (clear of the benches), bins, plants
	r.plate(BR + "burgerkong/poster_kong.png", Vector3(X0 + 0.02, F + 1.75, 0.6), Vector3(1, 0, 0), 0.6, 0.84)
	r.plate(BR + "burgerkong/poster_meal.png", Vector3(X1 - 0.02, F + 1.75, 0.6), Vector3(-1, 0, 0), 0.6, 0.84)
	r.prop("indoor_bin", -3.6, ZF - 0.25)
	r.prop("potted_plant", X0 + 0.3, 3.4)
	r.prop("potted_plant", 2.6, ZF - 0.3)
	# ---- light: red pendants over the tables and booths, panels over the counter and kitchen; daylight in front
	for pp: Vector2 in [Vector2(-2.6, -0.2), Vector2(-2.6, 2.2), Vector2(3.4, 0.4), Vector2(X0 + 0.66, 0.6), Vector2(X1 - 0.66, 0.6)]:
		r.pendant(pp.x, pp.y, H, 0.55, Color(1.0, 0.82, 0.6), 1.0, 4.5)
	r.pendant(-0.5, -1.4, H, 0.0, Color(1.0, 0.98, 0.94), 1.0, 5.5, true)
	r.pendant(-1.5, -4.2, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	r.pendant(2.0, -4.2, H, 0.0, Color(1.0, 0.98, 0.94), 0.7, 4.5, true)
	_daylight(r, 1.2, F + 1.7, ZF - 0.8, 0.5, 5.5)
	_wear(r, F, [[1.2, 2.0, 1.4, 5.0], [-0.6, -1.5, 3.4, 1.0], [-4.8, 3.6, 1.4, 2.0], [3.9, -1.7, 3.0, 0.8], [-1.0, -3.6, 4.0, 1.2]])
	# ---- outside: one box sign the width of the front over both bays (the two blank boards inside it); storefronts
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.55, 0.12, 0.08))
	r.box("sign_box", Vector3(0.0, 3.5, 6.06), Vector3(11.3, 0.84, 0.12))
	r.plate(BR + "burgerkong/band_front.png", Vector3(0.0, 3.5, 6.125), Vector3(0, 0, 1), 11.2, 0.8, true)
	var fronts := [["w1", "z", 5.9, ZF, -3.0, -0.2, 1.35, 2.15, 2], ["w2", "z", 5.9, ZF, 3.0, 5.75, 1.35, 2.15, 2]]
	_storefronts(r, "bk_m_ne", fronts, BR + "burgerkong/window.png", 1.3, 0.76, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "Burger Kong", "chain": "burgerkong"})
	r.save("bk_m_ne")
	root.free()

## ================================================================================================== BIG BANG FIREARMS
## Gritty Edge, g_v2_j4se: ck/ck_svc_pawn_fast, the whole building (row_b, the old Taco Shack): one door (x -1.4;
## the second shop door, x 1.2, is shut), storefronts left (x -4.2, to the ground) and right (x 4.4). Inside 11.36 x
## 10.97 m, a 3.4 m ceiling. Yasin: "We do need a gun shop as there are guns in the game."
## From the door: the glass cases straight ahead with handguns on them, the long guns standing in their rack on the wall
## behind the staff, the till at the left end; the background-check desk and the number machine on the left (you wait
## your turn on the bench in the window); holsters, merch, boots and ammo down the walls; behind the back wall, seen
## through its window, the indoor range: two lanes, the targets at the far end. The rules on the walls in A1 English.
func _big_bang(id := "bb_j4se") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var model := "ck/ck_svc_pawn_fast"
	var c := _shut_doors(model, [1.2])
	var X0 := -5.68; var X1 := 5.68; var ZB := -5.62; var ZF := 5.35; var F := 0.02; var H := 3.4
	var RZ := -2.2      # the range's wall
	r.mat("floor", "Concrete047A", 2.0, Color(0.62, 0.6, 0.58))
	r.mat("rfloor", "Concrete034", 2.0, Color(0.5, 0.5, 0.5))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.55, 0.56, 0.58))
	r.mat("wall_dark", "PaintedPlaster017", 2.0, Color(0.18, 0.19, 0.2))
	r.mat("wall_range", "Concrete034", 2.0, Color(0.6, 0.6, 0.6))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(0.9, 0.9, 0.9))
	r.mat("rack", "Wood058", 1.0, Color(0.3, 0.2, 0.13))
	r.mat("door", "Wood058", 1.0, Color(0.3, 0.3, 0.32))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.2, 0.2, 0.2))
	r.plain("skirt", Color(0.1, 0.1, 0.1), 0.5)
	r.plain("light_panel", Color(1.0, 0.99, 0.95), 0.3, 1.4)
	r.plain("rod", Color(0.08, 0.08, 0.08), 0.4)
	r.plain("baffle", Color(0.25, 0.25, 0.26), 0.8)
	r.plain("pendant_shade", Color(0.1, 0.1, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	r.flat("floor", X0, RZ, X1, ZF, F); r.flat("rfloor", X0, ZB, X1, RZ, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	r.window_inside("z", ZF, X0 + 0.05, -2.6, 0.0, 3.0, "storefront", 1.0)      # (both storefronts run past the corners)
	r.window_inside("z", ZF, 3.0, X1 - 0.05, 0.8, 2.4, "storefront", 1.0)
	# ---- the range's wall: dark, its door by the shooting line (x -4.4 .. -3.5), a long window onto the lanes
	r.box("wall_dark", Vector3((X0 - 4.4) * 0.5, (F + H) * 0.5, RZ), Vector3(-4.4 - X0, H - F, 0.15))
	r.box("wall_dark", Vector3(-3.95, (2.2 + H) * 0.5, RZ), Vector3(0.9, H - 2.2, 0.15))
	r.box("wall_dark", Vector3((-3.5 - 3.0) * 0.5 + 0.0, (F + 1.0) * 0.5, RZ), Vector3(0.5, 1.0 - F, 0.15))
	r.box("wall_dark", Vector3(-3.25, (F + H) * 0.5, RZ), Vector3(0.5, H - F, 0.15))
	r.box("wall_dark", Vector3(-2.05, (F + 1.0) * 0.5, RZ), Vector3(1.9, 1.0 - F, 0.15))
	r.box("wall_dark", Vector3(-2.05, (2.2 + H) * 0.5, RZ), Vector3(1.9, H - 2.2, 0.15))
	r.box("wall_dark", Vector3((-1.1 + X1) * 0.5, (F + H) * 0.5, RZ), Vector3(X1 + 1.1, H - F, 0.15))
	r._ensure_glass()
	r.box("glass_clear", Vector3(-2.05, 1.6, RZ), Vector3(1.9, 1.2, 0.02))
	r.box("rack", Vector3(-2.05, 1.0, RZ), Vector3(1.96, 0.05, 0.2)); r.box("rack", Vector3(-2.05, 2.2, RZ), Vector3(1.96, 0.05, 0.2))
	r.plate(BR + "bigbang/door_range.png", Vector3(-3.95, F + 2.45, RZ + 0.08), Vector3(0, 0, 1), 0.42, 0.28)
	r.plate(BR + "bigbang/notice_loaded.png", Vector3(-4.95, F + 1.65, RZ + 0.08), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "bigbang/notice_range.png", Vector3(-2.05, F + 2.65, RZ + 0.08), Vector3(0, 0, 1), 1.0, 0.5)
	# ---- the counter: four glass cases in a row (customer side +Z), the till's counter at the left end
	for gx: float in [-0.38, 0.86, 2.1, 3.34]: r.prop("glass_display_case", gx, -0.4, 0.0)
	r.prop("shop_counter", -1.95, -0.47, 0.0)
	r.prop("cash_register", -2.2, -0.5, 180.0, 0.964)
	# the customers' side clad black (the kit's cases show bottles behind their glass; its counter is blue): the badge on
	# the till's counter and the middle cases, plain panels on the rest; the handguns lie on top
	r.plate(BR + "bigbang/counter_front.png", Vector3(-1.95, F + 0.5, -0.47 + 0.345), Vector3(0, 0, 1), 1.82, 0.95)
	for cf: Array in [[-0.38, "counter_plain"], [0.86, "counter_front"], [2.1, "counter_front"], [3.34, "counter_plain"]]:
		r.plate(BR + "bigbang/%s.png" % cf[1], Vector3(float(cf[0]), F + 0.5, -0.4 + 0.3), Vector3(0, 0, 1), 1.24, 0.98)
	# handguns laid on the cases, on their sides, muzzles to the right (weapons: grip at the origin, muzzle +Z, Y up)
	var lie := Basis(Vector3(0, 1, 0), deg_to_rad(90.0)) * Basis(Vector3(0, 0, 1), deg_to_rad(90.0))
	var k := 0
	for gx2: float in [-0.38, 0.86, 2.1, 3.34]:
		for off: float in [-0.35, 0.05, 0.4]:
			var kind := "pistol_service" if k % 2 == 0 else "pistol_polymer"
			r.goods(kind, Transform3D(lie, Vector3(gx2 + off - 0.08, 1.115, -0.4 + (0.08 if k % 3 == 0 else -0.06))))
			k += 1
	# ---- the long guns behind the staff: a dark rack panel on the wall, rifles, shotguns and carbines standing in a
	# row, barrels up; a shelf of boxed ammunition over them (oil-can shelf: boxes in rows)
	r.box("rack", Vector3(2.0, 1.5, RZ + 0.1), Vector3(5.2, 1.9, 0.04))
	r.box("rack", Vector3(2.0, 0.62, RZ + 0.2), Vector3(5.2, 0.05, 0.2))
	var stand := Basis(Vector3(0, 1, 0), deg_to_rad(90.0)) * Basis(Vector3(1, 0, 0), deg_to_rad(-90.0))
	var kinds := ["rifle", "shotgun", "rifle", "smg", "shotgun", "rifle"]
	for i in 14:
		var gx3 := -0.35 + i * 0.36
		var kn: String = kinds[i % kinds.size()]
		r.goods(kn, Transform3D(stand, Vector3(gx3, 1.0 if kn == "smg" else 1.25, RZ + 0.16)))
	r.plate(BR + "bigbang/notice_21.png", Vector3(2.0, F + 2.85, RZ + 0.08), Vector3(0, 0, 1), 0.7, 0.35)
	r.plate(BR + "bigbang/logo.png", Vector3(4.9, F + 2.8, RZ + 0.08), Vector3(0, 0, 1), 0.7, 0.7)
	# ---- the waiting side: the background-check desk (staff behind it facing the room), a visitor's chair, the number
	# machine, the bench in the window, the rules
	r.prop("office_desk", -3.9, 1.0, 180.0)
	r.prop("office_chair", -3.9, 0.4, 0.0)
	r.prop("side_chair", -3.9, 1.75, 180.0)
	r.prop("queue_ticket_dispenser", -2.6, 3.4)
	r.prop("waiting_bench", -4.3, ZF - 0.4, 180.0)
	r.plate(BR + "bigbang/notice_check.png", Vector3(X0 + 0.02, F + 1.7, 1.0), Vector3(1, 0, 0), 0.7, 0.35)
	r.plate(BR + "bigbang/notice_rules.png", Vector3(X0 + 0.02, F + 1.7, 3.3), Vector3(1, 0, 0), 0.7, 0.35)
	# ---- the walls: holsters and accessories, the brand's T-shirts on the left; boots, ammo, magazines on the right
	r.prop("pegboard_wall", X0 + 0.14, -1.5, 90.0)
	r.prop("tshirt_wall", X0 + 0.2, 2.25, 90.0)
	r.prop("boot_display_wall", X1 - 0.17, 1.0, -90.0)
	r.prop("grocery_shelf", X1 - 0.25, -0.6, -90.0)      # boxed ammunition
	r.prop("magazine_rack", X1 - 0.21, 2.6, -90.0)
	r.prop("display_table", 0.6, 2.2, 0.0)
	r.prop("bargain_bin", 2.7, 2.6, 0.0)
	r.prop("security_mirror", X1 - 0.25, ZF - 0.3, -135.0, 2.6)
	r.prop("indoor_bin", 0.05, ZF - 0.25)
	# ---- the range: two lanes along the room (shooters at the left, targets at the right end), a bench and dividers at
	# the line, the target tracks overhead, baffles across the ceiling, the rules
	for lz: float in [-3.9, -2.85]:
		r.box("rack", Vector3(-4.1, F + 0.92, lz), Vector3(0.45, 0.05, 0.9))
		r.box("rack", Vector3(-4.1, F + 0.46, lz), Vector3(0.06, 0.9, 0.06))
		r.box("rod", Vector3(0.6, H - 0.02, lz), Vector3(9.6, 0.04, 0.04))
		r.plate(BR + "bigbang/target.png", Vector3(X1 - 0.1, 1.5, lz), Vector3(-1, 0, 0), 0.46, 0.6)
		r.box("rod", Vector3(X1 - 0.1, (H + 1.8) * 0.5, lz), Vector3(0.02, H - 1.8, 0.02))
	for dz: float in [-4.4, -3.37]:
		r.box("baffle", Vector3(-4.1, F + 1.1, dz), Vector3(1.0, 2.2, 0.05))
	for bx2: float in [-1.5, 1.5, 4.0]:
		r.box("baffle", Vector3(bx2, H - 0.3, (ZB + RZ) * 0.5), Vector3(0.1, 0.6, RZ - ZB - 0.2))
	r.plate(BR + "bigbang/notice_eyes.png", Vector3(X0 + 0.02, F + 1.7, -3.37), Vector3(1, 0, 0), 0.6, 0.3)
	# ---- light: panels over the shop and the cases, the range lit down its lanes
	for lp: Vector2 in [Vector2(-3.5, 1.5), Vector2(0.0, 1.5), Vector2(3.5, 1.5), Vector2(1.5, -1.3)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.85, 5.5, true)
	r.pendant(-3.0, -3.4, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 5.0, true)
	r.pendant(3.5, -3.4, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	_daylight(r, -4.0, F + 1.7, ZF - 0.8, 0.45, 5.0)
	_wear(r, F, [[-1.4, 3.0, 1.4, 4.4], [1.4, 0.4, 5.0, 1.0], [-3.9, 2.2, 1.2, 2.0], [-3.95, -1.6, 1.0, 1.2], [-4.4, -3.4, 0.8, 2.0]])
	# ---- outside: one box sign the width of the front, the storefront pictures, the decal on the left window
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.08, 0.08, 0.09))
	r.box("sign_box", Vector3(0.0, 3.45, 6.06), Vector3(11.3, 0.84, 0.12))
	r.plate(BR + "bigbang/band_front.png", Vector3(0.0, 3.45, 6.125), Vector3(0, 0, 1), 11.2, 0.8, true)
	var fronts := [["w1", "z", 5.88, ZF, -5.75, -2.65, 0.55, 2.75, 2], ["w2", "z", 5.9, ZF, 3.0, 5.75, 1.35, 2.15, 2]]
	_storefronts(r, id, fronts, BR + "bigbang/window.png", 1.7, 1.0, 1.65)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "gun_shop", "name": "Big Bang Firearms", "chain": "bigbang"})
	r.save(id)
	root.free()

## ============================================================================================ CROWNADO POLICE (front desk)
## Civic band, v_se: civic/civ_police. Inside 21.4 x 13.07 m, the floor 0.3 m up (the porch), ceiling 3.95. The civic
## door in the middle of the front, two windows either side, three on each side wall, three at the back, a back door.
## (KEEP_LIST B; the 17 Nov cv_police design kept where it worked: the front desk set INTO the partition.)
## From the door: the lobby - the front desk straight ahead, three officers behind grille windows set into the partition
## under FRONT DESK; the number machine, benches along the walls and in the middle; the walls of the lobby: WANTED,
## a missing dog, REPORT A CRIME, LOST & FOUND, EMERGENCY? CALL 911. Behind, through the staff door: the squad room
## (desks, each with a visitor's chair), the briefing table under the case board, files, lockers, the copier, coffee; the
## interview room in the back left corner (a table, two chairs, a mirror).
func _police() -> void:
	var s := _start("pd_v_se", 0.3); var r: R = s[0]; var e: Dictionary = s[1]
	var model := "civic/civ_police"
	var c: Dictionary = rc[model]
	var X0 := -10.7; var X1 := 10.7; var ZB := -6.62; var ZF := 6.45; var F := 0.3; var H := 3.95; var ZP := 0.8
	r.mat("floor", "Tiles074", 1.0, Color(0.9, 0.92, 0.93))
	r.mat("ofloor", "Carpet012", 1.5, Color(0.5, 0.55, 0.62))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.9, 0.91, 0.9))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.16, 0.2, 0.32))
	r.mat("ceil", "OfficeCeiling002", 1.2)
	r.mat("door", "Wood058", 1.0, Color(0.45, 0.33, 0.22))
	r.mat("wains", "Wood058", 1.0, Color(0.4, 0.3, 0.2))
	r.plain("skirt", Color(0.12, 0.12, 0.14), 0.5)
	r.plain("light_panel", Color(1.0, 0.99, 0.96), 0.3, 1.4)
	r.flat("floor", X0, ZP, X1, ZF, F); r.flat("ofloor", X0, ZB, X1, ZP, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	# the partition (navy on the lobby side): the counter opening (-2.3 .. 2.3) with the grille windows set in it under a
	# header, the staff doorway on the right (x 5.6 .. 6.6), its plate
	var C0 := -2.3; var C1 := 2.3; var D0 := 5.6; var D1 := 6.6
	r.box("wall_navy", Vector3((X0 + C0) * 0.5, (F + H) * 0.5, ZP), Vector3(C0 - X0, H - F, 0.15))
	r.box("wall_navy", Vector3((C1 + D0) * 0.5, (F + H) * 0.5, ZP), Vector3(D0 - C1, H - F, 0.15))
	r.box("wall_navy", Vector3((D1 + X1) * 0.5, (F + H) * 0.5, ZP), Vector3(X1 - D1, H - F, 0.15))
	r.box("wall_navy", Vector3(0.0, (F + 2.45 + H) * 0.5, ZP), Vector3(C1 - C0, H - F - 2.45, 0.15))
	r.box("wall_navy", Vector3((D0 + D1) * 0.5, (F + 2.2 + H) * 0.5, ZP), Vector3(D1 - D0, H - F - 2.2, 0.15))
	for gx: float in [-1.5, 0.0, 1.5]: r.prop("security_grille_counter", gx, ZP + 0.05, 0.0)
	for ox: float in [-1.5, 0.0, 1.5]: r.prop("office_chair", ox, ZP - 1.15, 0.0)
	r.plate(BR + "police/front_desk.png", Vector3(0.0, F + 3.05, ZP + 0.085), Vector3(0, 0, 1), 1.8, 0.52)
	r.plate(BR + "police/staff.png", Vector3(6.1, F + 2.5, ZP + 0.085), Vector3(0, 0, 1), 0.6, 0.26)
	r.plate(BR + "police/logo.png", Vector3(3.9, F + 2.55, ZP + 0.085), Vector3(0, 0, 1), 0.9, 0.9)
	r.plate(BR + "police/logo.png", Vector3(-3.9, F + 2.55, ZP + 0.085), Vector3(0, 0, 1), 0.9, 0.9)
	# ---- the lobby: the number machine at the door's side of the desk, benches along both side walls and two rows in
	# the middle facing the desk, the leaflets, the water, plants; the posters on the partition and the walls
	r.prop("queue_ticket_dispenser", -2.9, 2.0)
	r.plate(BR + "police/take_number.png", Vector3(-3.9, F + 1.75, ZP + 0.085), Vector3(0, 0, 1), 0.9, 0.26)
	r.prop("waiting_bench", X0 + 0.28, 2.6, 90.0); r.prop("waiting_bench", X1 - 0.28, 2.6, -90.0)
	for mb: float in [-5.4, 5.4]: r.prop("waiting_bench", mb, 3.6, 180.0)
	for bx: float in [-7.55, 7.55]: r.prop("waiting_bench", bx, ZF - 0.3, 180.0)
	r.prop("brochure_rack", -5.6, ZF - 0.25, 180.0)
	r.prop("water_cooler", X1 - 0.25, 4.9, -90.0)
	r.prop("potted_plant", -1.6, ZF - 0.35); r.prop("potted_plant", 1.6, ZF - 0.35)
	r.prop("indoor_bin", 3.2, ZF - 0.25)
	for wp: Array in [["wanted_1", -9.6], ["wanted_2", -8.85], ["wanted_3", -8.1], ["missing_dog", -7.1]]:
		r.plate(BR + "police/%s.png" % wp[0], Vector3(float(wp[1]), F + 1.65, ZP + 0.085), Vector3(0, 0, 1), 0.5, 0.7)
	r.plate(BR + "police/report.png", Vector3(-5.6, F + 1.75, ZP + 0.085), Vector3(0, 0, 1), 1.2, 0.35)
	r.plate(BR + "police/emergency.png", Vector3(3.8, F + 1.6, ZP + 0.085), Vector3(0, 0, 1), 1.2, 0.35)
	r.plate(BR + "police/lost_found.png", Vector3(8.6, F + 1.75, ZP + 0.085), Vector3(0, 0, 1), 1.2, 0.35)
	# ---- the interview room, back left: two walls (x -5.4, z -3.2), its door, a table, two chairs face to face, the
	# mirror the officers watch through, the plate on the door
	var IX := -5.4; var IZ := -3.2
	r.box("wall", Vector3((X0 + IX) * 0.5 - 0.45, (F + H) * 0.5, IZ), Vector3(IX - X0 - 0.9, H - F, 0.12))
	r.box("wall", Vector3(IX - 0.45, (2.2 + H) * 0.5, IZ), Vector3(0.9, H - 2.2, 0.12))
	r.box("wall", Vector3(IX, (F + H) * 0.5, (ZB + IZ) * 0.5), Vector3(0.12, H - F, IZ - ZB))
	r.plate(BR + "police/interview.png", Vector3(IX - 0.45, F + 2.45, IZ + 0.07), Vector3(0, 0, 1), 0.6, 0.26)
	# (30 Nov, R11 "prop in front of staff door"): the chair by the back wall sat in front of the back door (x -8.5 ..
	# -7.5): the table and its chairs 0.4 m toward the room's door
	r.prop("restaurant_table", -8.0, -4.5, 90.0)
	r.prop("side_chair", -8.0, -3.65, 180.0); r.prop("side_chair", -8.0, -5.35, 0.0)
	r.prop("mirror_rect", IX - 0.07, -4.5, -90.0, 1.0)
	# ---- the squad room: desks with a chair and a visitor's chair (right side two rows, left one row in front of the
	# interview room), the briefing table under the case board, files and lockers on the back wall, copier, coffee
	for dz: float in [-1.4, -4.3]:
		for dx: float in [4.4, 7.6]:
			r.prop("office_desk", dx, dz, 180.0); r.prop("office_chair", dx, dz - 0.6, 0.0)
			r.prop("side_chair", dx + 0.45, dz + 0.68, 180.0)
	for dx2: float in [-8.4, -5.6]:
		r.prop("office_desk", dx2, -1.4, 180.0); r.prop("office_chair", dx2, -2.0, 0.0)
		r.prop("side_chair", dx2 + 0.45, -0.72, 180.0)
	r.prop("restaurant_table", 0.0, -3.6); r.prop("restaurant_table", 0.0, -4.4)
	for bz: float in [-3.6, -4.4]:
		r.prop("side_chair", -0.88, bz, 90.0); r.prop("side_chair", 0.88, bz, -90.0)
	r.plate(BR + "police/caseboard.png", Vector3(0.0, F + 1.85, ZB + 0.02), Vector3(0, 0, 1), 2.4, 1.2)
	for fx: float in [-3.6, -3.1, 3.1, 3.6]: r.prop("filing_cabinet", fx, ZB + 0.36, 0.0)
	for lx: float in [9.2, 10.15]: r.prop("storage_cabinet", lx, ZB + 0.28, 0.0)
	r.prop("copier_large_format_printer", 2.6, -1.0, 180.0)
	r.prop("sideboard", -2.9, -1.0, 180.0)
	r.prop("kettle", -3.2, -1.05, 30.0, 0.85)
	r.prop("indoor_bin", -1.9, -0.9)
	# ---- light: panels over the lobby, the squad room and the interview room
	for lp: Vector2 in [Vector2(-6.0, 3.6), Vector2(0.0, 3.6), Vector2(6.0, 3.6), Vector2(-7.0, -1.4), Vector2(0.0, -2.2), Vector2(6.0, -2.8), Vector2(-8.0, -4.9)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.95), 0.9, 6.0, true)
	_wear(r, F, [[0.0, 4.4, 1.6, 4.0], [0.0, 1.9, 4.6, 1.0], [6.1, 0.0, 1.0, 1.8], [4.0, -2.8, 6.0, 1.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "police", "name": "Crownado Police Front Desk",
		# (29 Nov, Yasin: "go for all": an officer at the desk, the cast's own, in the force's uniform)
		"staff_cast": [{"npc": "npc_07", "female": false}, {"npc": "npc_08", "female": true}]})
	r.save("pd_v_se")
	root.free()

## =================================================================================== ISLAND HOSPITAL EMERGENCY DEPARTMENT
## Hospital zone, n_hp_main: extras/ext_hospital, the ER wing; the room takes its right part (x -5.2 .. 14.5, the left
## end stays the wing's offices), 19.7 x 14.8 m, the floor 0.3 m up, ceiling 3.65. The civic door in the middle of the
## front under the ambulance canopy, windows along the front, the right side and the back.
## From the door: EMERGENCY CHECK-IN straight ahead (two nurses at the desk), the waiting room either side (rows of
## benches, the TV, the number machine, water, snacks, the blood pressure machine) and the walls that teach (WHERE DOES IT
## HURT?, HOW MUCH DOES IT HURT?, WASH YOUR HANDS); behind the partition, through TRIAGE: the nurses' station facing four
## exam bays along the back wall (a bed, a cabinet, a chair, a curtain each), the doctors' room in the back left.
func _emergency() -> void:
	var s := _start("er_hp", 0.3); var r: R = s[0]; var e: Dictionary = s[1]
	var model := "extras/ext_hospital"
	var c: Dictionary = rc[model] if rc.has(model) else _contract_any(model)
	var X0 := -5.2; var X1 := 14.5; var ZB := -7.5; var ZF := 7.3; var F := 0.3; var H := 3.65; var ZP := 0.2
	r.mat("floor", "Tiles143", 1.0, Color(0.92, 0.94, 0.95))
	r.mat("tfloor", "Terrazzo005", 2.0, Color(0.85, 0.9, 0.95))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.95, 0.97, 0.98))
	r.mat("wall_blue", "PaintedPlaster017", 2.0, Color(0.6, 0.74, 0.86))
	r.mat("ceil", "OfficeCeiling002", 1.2)
	r.mat("door", "Wood058", 1.0, Color(0.6, 0.62, 0.64))
	r.mat("curtain", "Fabric061", 1.0, Color(0.55, 0.75, 0.85))
	r.plain("skirt", Color(0.3, 0.35, 0.4), 0.5)
	r.plain("rod", Color(0.7, 0.72, 0.74), 0.3)
	r.plain("light_panel", Color(1.0, 1.0, 0.98), 0.3, 1.5)
	r.flat("tfloor", X0, ZP, X1, ZF, F); r.flat("floor", X0, ZB, X1, ZP, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H, {"front": true, "back": true, "right": true, "left": false})
	# the partition: blue on the waiting side, the triage opening (x 4.6 .. 6.4) with a header and its sign
	var T0 := 4.6; var T1 := 6.4
	r.box("wall_blue", Vector3((X0 + T0) * 0.5, (F + H) * 0.5, ZP), Vector3(T0 - X0, H - F, 0.15))
	# (30 Nov, R11 "wall built on a window"): it ran on to the right wall and ended in its window (z -0.7 .. 0.7); the
	# last metre now steps round the window: a return to z 0.85, then on to the wall
	r.box("wall_blue", Vector3((T1 + 13.6) * 0.5, (F + H) * 0.5, ZP), Vector3(13.6 - T1, H - F, 0.15))
	r.box("wall_blue", Vector3(13.6 - 0.075 + 0.075, (F + H) * 0.5, (ZP + 0.925) * 0.5), Vector3(0.15, H - F, 0.925 - ZP + 0.075))
	r.box("wall_blue", Vector3((13.6 + X1) * 0.5, (F + H) * 0.5, 0.85), Vector3(X1 - 13.6, H - F, 0.15))
	r.box("wall_blue", Vector3((T0 + T1) * 0.5, (F + 2.3 + H) * 0.5, ZP), Vector3(T1 - T0, H - F - 2.3, 0.15))
	r.plate(BR + "hospital/triage.png", Vector3((T0 + T1) * 0.5, F + 2.75, ZP + 0.085), Vector3(0, 0, 1), 1.4, 0.48)
	# ---- check-in: the desk facing the door, two nurses behind it, the sign on the wall over them
	r.prop("reception_desk", 1.6, 2.5, 0.0)
	r.prop("office_chair", 1.0, 0.95, 0.0); r.prop("office_chair", 2.2, 0.95, 0.0)
	r.plate(BR + "hospital/check_in.png", Vector3(1.6, F + 2.6, ZP + 0.085), Vector3(0, 0, 1), 2.4, 0.64)
	r.prop("queue_ticket_dispenser", -0.9, 4.3)
	r.plate(BR + "hospital/take_number.png", Vector3(-1.6, F + 2.3, ZF - 0.02), Vector3(0, 0, -1), 0.9, 0.24)
	# ---- the waiting room, left: three rows of benches facing the TV on the left wall
	for wz: float in [2.0, 3.6, 5.2]:
		r.prop("waiting_bench", -3.3, wz, -90.0); r.prop("waiting_bench", -1.8, wz, -90.0)
	r.prop("tv_console", X0 + 0.25, 3.6, 90.0)
	r.prop("tv_set", X0 + 0.25, 3.6, 90.0, 0.55)
	r.plate(BR + "hospital/waiting.png", Vector3(X0 + 0.02, F + 2.65, 3.6), Vector3(1, 0, 0), 1.9, 0.5)
	r.plate(BR + "hospital/body.png", Vector3(-2.6, F + 1.85, ZP + 0.085), Vector3(0, 0, 1), 0.9, 1.2)
	# ---- the waiting room, right: two rows of benches facing the partition (the pain scale over them), the vending
	# machines, water and the blood pressure machine along the right wall, a plant
	for wx: float in [8.2, 9.8, 11.4]:
		r.prop("waiting_bench", wx, 3.2, 180.0); r.prop("waiting_bench", wx, 4.8, 180.0)
	r.plate(BR + "hospital/pain.png", Vector3(9.8, F + 2.05, ZP + 0.085), Vector3(0, 0, 1), 2.4, 0.9)
	r.prop("vending_soda", X1 - 0.75, 1.7, -90.0); r.prop("vending_snack", X1 - 0.75, 2.8, -90.0)      # (30 Nov: 0.3 m on, clear of the partition's step round the window)
	r.prop("water_cooler", X1 - 0.25, 6.4, -90.0)
	r.prop("blood_pressure_kiosk", 5.6, 2.7, 0.0)
	r.plate(BR + "hospital/wash_hands.png", Vector3(3.4, F + 1.75, ZP + 0.085), Vector3(0, 0, 1), 1.2, 0.32)
	r.plate(BR + "hospital/no_smoking.png", Vector3(1.7, F + 2.3, ZF - 0.02), Vector3(0, 0, -1), 0.7, 0.24)
	r.prop("potted_plant", X1 - 0.3, ZF - 0.35); r.prop("potted_plant", X0 + 0.3, ZF - 0.35)
	r.prop("indoor_bin", 6.6, ZF - 0.25)
	# ---- treatment: the nurses' station facing the bays, four exam bays along the back wall (x 0 .. 12): dividers, a
	# bed against the wall, a cabinet, a chair, a curtain half drawn on a rod across the front, the bay's number
	r.prop("reception_desk", 6.0, -2.6, 180.0)
	r.prop("office_chair", 5.4, -1.05, 180.0); r.prop("office_chair", 6.6, -1.05, 180.0)
	for bi in 4:
		var bx0 := float(bi) * 3.0
		# (30 Nov, R11 "wall built on a window"): the divider at x 3.0 ended in the back window (x 2.9 .. 4.3): at 2.85
		r.box("wall", Vector3(2.85 if bi == 1 else bx0, (F + 2.2) * 0.5, (ZB - 4.4) * 0.5), Vector3(0.1, 2.2 - F, -4.4 - ZB))
		r.prop("exam_bed", bx0 + 1.45, ZB + 0.45, 0.0)
		r.prop("storage_cabinet", bx0 + (2.45 if bi == 0 else 2.6), -5.4, -90.0)      # (bay 1's clear of its moved divider)
		r.prop("side_chair", bx0 + 0.45, -5.6, 90.0)
		r.box("rod", Vector3(bx0 + 1.5, F + 2.18, -4.4), Vector3(3.0, 0.03, 0.03))
		r.box("curtain", Vector3(bx0 + 0.6 + (0.6 if bi % 2 else 0.0), F + 1.2, -4.4), Vector3(1.0, 1.94, 0.03))
		# (30 Nov, R11 "poster on a window"): bays 2 and 4 had their number over the back windows (x 2.9 - 4.3, 10.1 - 11.5)
		var px := 5.15 if bi == 1 else (9.55 if bi == 3 else bx0 + 1.5)
		r.plate(BR + "hospital/exam_%d.png" % (bi + 1), Vector3(px, F + 2.6, ZB + 0.02), Vector3(0, 0, 1), 0.75, 0.3)
	r.box("wall", Vector3(12.0, (F + 2.2) * 0.5, (ZB - 4.4) * 0.5), Vector3(0.1, 2.2 - F, -4.4 - ZB))
	# ---- the doctors' room, back left (x -5.2 .. -1.2): a desk, files, a cabinet, the staff plate
	r.box("wall", Vector3(-1.2, (F + H) * 0.5, (ZB - 3.0) * 0.5 - 0.45), Vector3(0.12, H - F, -3.0 - ZB - 0.9))
	r.box("wall", Vector3(-1.2, (2.2 + H) * 0.5, -3.45), Vector3(0.12, H - 2.2, 0.9))
	r.box("wall", Vector3((X0 - 1.2) * 0.5, (F + H) * 0.5, -3.0), Vector3(4.0, H - F, 0.12))
	r.plate(BR + "hospital/staff.png", Vector3(-1.13, F + 2.4, -3.45), Vector3(1, 0, 0), 0.6, 0.24)
	r.prop("office_desk", -3.2, ZB + 0.5, 0.0); r.prop("office_chair", -3.2, ZB + 1.15, 180.0)
	r.prop("filing_cabinet", -4.85, -5.0, 90.0); r.prop("storage_cabinet", -4.95, -3.9, 90.0)
	r.prop("indoor_bin", -1.6, ZB + 0.3)
	# ---- light: bright panels everywhere (a hospital)
	for lp: Vector2 in [Vector2(-2.5, 3.6), Vector2(2.0, 4.2), Vector2(6.5, 4.2), Vector2(10.5, 4.2), Vector2(1.5, -2.0), Vector2(6.0, -4.0), Vector2(10.5, -2.0), Vector2(-3.0, -5.2)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 1.0, 0.98), 0.85, 6.0, true)
	_wear(r, F, [[0.0, 4.8, 1.6, 4.4], [1.6, 3.2, 3.6, 0.8], [5.5, 0.0, 1.6, 1.8], [6.0, -3.8, 12.0, 0.9]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "clinic", "name": "Island Hospital Emergency",
		"staff_cast": [{"npc": "npc_30", "female": true}]})      # (29 Nov: the cast's nurse, in her scrubs, at check-in)
	r.save("er_hp")
	root.free()

## a model's contract from any contracts file (the zone files carry the models the main file lacks)
func _contract_any(model: String) -> Dictionary:
	for f in DirAccess.get_files_at("res://map_dc/coronado/city_kit/interiors/"):
		if f.begins_with("room_contracts") and f.ends_with(".json"):
			var v: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/interiors/" + f))
			if v is Dictionary and ((v as Dictionary).get("models", {}) as Dictionary).has(model): return (v as Dictionary).models[model]
	push_error("rooms_chains: no contract for " + model); return {}

## the common shell of a chain room: materials by key, the floor (front part / back part), the ceiling, the outer walls
func _shell(r: R, c: Dictionary, X0: float, X1: float, ZB: float, ZF: float, F: float, H: float, split: float, fl: String, bfl: String, wall: Color, outer: Dictionary = {}) -> void:
	r.mat("floor", fl, 2.0, Color(1, 1, 1)); r.mat("bfloor", bfl, 1.0, Color(0.88, 0.88, 0.88))
	r.mat("wall", "PaintedPlaster017", 2.0, wall)
	r.mat("ceil", "OfficeCeiling002", 1.2)
	r.mat("door", "Wood058", 1.0, Color(0.45, 0.33, 0.22))
	r.plain("skirt", Color(0.15, 0.12, 0.1), 0.5)
	r.plain("light_panel", Color(1.0, 0.98, 0.95), 0.3, 1.4)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.flat("floor", X0, split, X1, ZF, F); r.flat("bfloor", X0, ZB, X1, split, F)
	r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H, outer)

## a hanging sign on two rods from the ceiling, both faces
func _hang(r: R, png: String, x: float, z: float, y: float, w: float, h: float, H: float, along_x := true) -> void:
	r.plate(png, Vector3(x, y, z), Vector3(0, 0, 1) if along_x else Vector3(1, 0, 0), w, h, false, true)
	for k: float in [-0.4, 0.4]:
		var o := k * w
		r.box("rod", Vector3(x + (o if along_x else 0.0), (H + y + h * 0.5) * 0.5, z + (0.0 if along_x else o)), Vector3(0.012, H - y - h * 0.5, 0.012))

## ======================================================================================================= KFP (first branch)
## Strand / Adela, m_gr_ad5ne: ck/mod_fastfood (the old Coop & Go Chicken), the same box as Burger Kong, laid out the
## other way round: the counter on the right half (x 0.4 .. 4.2) with the drive-thru window in the kitchen behind it,
## high tables and booths on the left, a family table and a booth by the right storefront, a window counter on the left.
func _kfp() -> void:
	var s := _start("kfp_ad5ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/mod_fastfood"]
	var X0 := -5.68; var X1 := 5.68; var ZB := -5.62; var ZF := 5.35; var F := 0.02; var H := 3.4; var KZ := -2.6
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Tiles101", "Tiles143", Color(0.98, 0.95, 0.9))
	r.mat("floor", "Tiles141", 1.0, Color(0.95, 0.93, 0.9))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.68, 0.1, 0.12))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.25, 0.12, 0.1))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.plain("pendant_shade", Color(0.7, 0.08, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	r.window_inside("z", ZF, 3.0, X1 - 0.05, 0.8, 2.4, "storefront", 1.0)
	r.box("wall_red", Vector3((X0 - 2.6) * 0.5, (F + H) * 0.5, KZ), Vector3(-2.6 - X0, H - F, 0.12))
	r.box("wall_red", Vector3((-1.7 + 0.4) * 0.5, (F + H) * 0.5, KZ), Vector3(2.1, H - F, 0.12))
	r.box("wall_red", Vector3(-2.15, (2.2 + H) * 0.5, KZ), Vector3(0.9, H - 2.2, 0.12))      # the staff doorway's header
	r.box("wall_red", Vector3((4.2 + X1) * 0.5, (F + H) * 0.5, KZ), Vector3(X1 - 4.2, H - F, 0.12))
	r.box("wall_red", Vector3(2.3, (2.3 + H) * 0.5, KZ), Vector3(3.8, H - 2.3, 0.12))
	for mb: Array in [["menu_buckets", 1.05], ["menu_meals", 2.3], ["menu_sides", 3.55]]:
		r.plate(BR + "kfp/%s.png" % mb[0], Vector3(float(mb[1]), 2.85, KZ + 0.07), Vector3(0, 0, 1), 1.22, 0.81)
	# the counter in the opening, clad red; the tills; ORDER HERE, PICK UP
	r.prop("shop_counter", 1.4, KZ + 0.42, 0.0); r.prop("shop_counter", 3.22, KZ + 0.42, 0.0)
	r.prop("cash_register", 1.15, KZ + 0.38, 180.0, 0.964); r.prop("cash_register", 2.97, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "kfp/counter_front.png", Vector3(1.4, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "kfp/counter_plain.png", Vector3(3.22, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "kfp/order_here.png", 1.4, KZ + 1.0, 2.4, 1.0, 0.25, H)
	_hang(r, BR + "kfp/pick_up.png", 3.22, KZ + 1.0, 2.4, 1.0, 0.25, H)
	# the kitchen: the fryers' line, the warming table, the drive-thru window on the right wall (its till to the staff)
	# (30 Nov, R11 "prop in front of staff door, game wide"): the line stood across the back door (x -2.3 .. -1.3): now to its right
	r.prop("kitchen_line", 0.0, ZB + 0.45, 0.0); r.prop("kitchen_line", 2.3, ZB + 0.45, 0.0)
	r.prop("steam_table", 2.3, -3.6, 0.0)
	r.prop("drive_thru_window", X1 - 0.22, -3.35, -90.0)      # (clear of the shut side door, z -5.1 .. -4.1)
	r.plate(BR + "kfp/drive_thru.png", Vector3(X1 - 0.02, 2.6, -3.35), Vector3(-1, 0, 0), 1.0, 0.25)
	r.prop("drinks_fridge", -4.6, ZB + 0.42, 0.0)
	r.prop("storage_cabinet", X0 + 0.27, -4.0, 90.0)
	r.plate(BR + "starducks/door_staff.png", Vector3(-2.15, F + 2.42, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	# left of the counter: drinks, condiments; the tray return by the right door
	r.prop("soda_fountain", -0.5, KZ + 0.4, 0.0)
	r.prop("condiment_station", -3.6, KZ + 0.32, 0.0)
	r.prop("tray_return_condiment_station", 4.95, KZ + 0.38, 0.0)
	r.plate(BR + "kfp/notice_tray.png", Vector3(4.95, F + 2.0, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "kfp/notice_hot.png", Vector3(-4.7, F + 1.8, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# the left half: booths on the wall, high tables with stools
	for bz: float in [-1.2, 1.3]:
		r.prop("restaurant_table", X0 + 0.66, bz, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz + 0.74, 180.0)
	for ht: Vector2 in [Vector2(-2.9, -1.0), Vector2(-2.9, 1.2), Vector2(-1.2, 1.2)]:
		r.prop("cafe_table", ht.x, ht.y)
		r.prop("bar_stool", ht.x - 0.55, ht.y, 90.0); r.prop("bar_stool", ht.x + 0.55, ht.y, -90.0)
	# the window counter under the left storefront
	r.box("oak", Vector3(-1.6, F + 1.04, ZF - 0.2), Vector3(2.7, 0.05, 0.4))
	for bx: float in [-2.6, -0.6]: r.box("rod", Vector3(bx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [-2.5, -1.6, -0.7]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	# the right half: a family table, a booth on the right wall
	r.prop("restaurant_table", 3.6, 2.4, 0.0)
	for cx: float in [3.25, 3.95]:
		r.prop("dining_chair", cx, 1.75, 0.0); r.prop("dining_chair", cx, 3.05, 180.0)
	r.prop("high_chair", 4.6, 2.4, -90.0)
	r.prop("restaurant_table", X1 - 0.66, -0.6, 0.0)
	r.prop("booth_bench", X1 - 0.66, -1.34, 0.0); r.prop("booth_bench", X1 - 0.66, 0.14, 180.0)
	r.prop("indoor_bin", -3.6, ZF - 0.25)
	r.prop("potted_plant", X0 + 0.3, 3.4)
	for pp: Vector2 in [Vector2(-2.9, 0.1), Vector2(X0 + 0.66, 0.05), Vector2(3.6, 2.4), Vector2(X1 - 0.66, -0.6)]:
		r.pendant(pp.x, pp.y, H, 0.55, Color(1.0, 0.82, 0.6), 1.0, 4.5)
	r.pendant(2.3, -1.4, H, 0.0, Color(1.0, 0.98, 0.94), 1.0, 5.5, true)
	r.pendant(-0.5, -4.2, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	_daylight(r, -1.6, F + 1.7, ZF - 0.8, 0.5, 5.5)
	_wear(r, F, [[1.2, 2.0, 1.4, 5.0], [2.3, -1.5, 3.6, 1.0], [-4.8, 3.6, 1.4, 2.0], [-0.6, -3.6, 4.0, 1.2]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.5, 0.06, 0.08))
	r.box("sign_box", Vector3(0.0, 3.5, 6.06), Vector3(11.3, 0.84, 0.12))
	r.plate(BR + "kfp/band_front.png", Vector3(0.0, 3.5, 6.125), Vector3(0, 0, 1), 11.2, 0.8, true)
	var fronts := [["w1", "z", 5.9, ZF, -3.0, -0.2, 1.35, 2.15, 2], ["w2", "z", 5.9, ZF, 3.0, 5.75, 1.35, 2.15, 2]]
	_storefronts(r, "kfp_ad5ne", fronts, BR + "kfp/window.png", 1.3, 0.76, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "KFP", "chain": "kfp"})
	r.save("kfp_ad5ne")
	root.free()

## ========================================================================================================= PIZZA HURT
## Strand / Adela, m_gr_ad5nw: commercial/com_orange_corner, the whole corner (the old Slice of the Strand and its
## neighbour): two doors side by side in the middle, a storefront either side down to the ground, its painted boards
## (VILLAGE THEATRE, CROWN CAFE) covered by the band. Inside 11.2 x 12.87 m, ceiling 3.5.
## From the doors: the counter straight ahead with the pizza oven glowing behind it, the menus over it; booths on both
## side walls, two family tables, two-tops in both windows, the jukebox; the kitchen behind.
func _pizza_hurt(id := "ph_ad5nw") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_orange_corner"]
	var X0 := -5.6; var X1 := 5.6; var ZB := -6.62; var ZF := 6.25; var F := 0.02; var H := 3.5; var KZ := -3.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "WoodFloor034", "Tiles143", Color(0.98, 0.93, 0.84))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.66, 0.12, 0.12))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.3, 0.18, 0.12))
	r.mat("brick", "Bricks066", 2.5, Color(1.0, 0.68, 0.56))
	r.plain("pendant_shade", Color(0.15, 0.4, 0.18), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.85, 0.6), 0.3, 6.0)
	r.box("brick", Vector3(X0 + 0.012, (F + H) * 0.5, (KZ + ZF) * 0.5), Vector3(0.02, H - F, ZF - KZ))
	r.box("brick", Vector3(X1 - 0.012, (F + H) * 0.5, (KZ + ZF) * 0.5), Vector3(0.02, H - F, ZF - KZ))
	r.box("wall_red", Vector3((X0 - 2.0) * 0.5, (F + H) * 0.5, KZ), Vector3(-2.0 - X0, H - F, 0.12))
	r.box("wall_red", Vector3((2.0 + 2.6) * 0.5, (F + H) * 0.5, KZ), Vector3(0.6, H - F, 0.12))
	r.box("wall_red", Vector3((3.5 + X1) * 0.5, (F + H) * 0.5, KZ), Vector3(X1 - 3.5, H - F, 0.12))
	r.box("wall_red", Vector3(3.05, (2.2 + H) * 0.5, KZ), Vector3(0.9, H - 2.2, 0.12))      # the staff doorway (x 2.6 .. 3.5)
	r.plate(BR + "starducks/door_staff.png", Vector3(3.05, F + 2.45, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	r.box("wall_red", Vector3(0.0, (2.35 + H) * 0.5, KZ), Vector3(4.0, H - 2.35, 0.12))
	for mb: Array in [["menu_pizza", -1.33], ["menu_more", 0.0], ["menu_drinks", 1.33]]:
		r.plate(BR + "pizzahurt/%s.png" % mb[0], Vector3(float(mb[1]), 2.93, KZ + 0.07), Vector3(0, 0, 1), 1.3, 0.87)
	# the counter, the oven behind it facing the room, the kitchen
	r.prop("shop_counter", -0.92, KZ + 0.42, 0.0); r.prop("shop_counter", 0.92, KZ + 0.42, 0.0)
	r.prop("cash_register", -1.2, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "pizzahurt/counter_front.png", Vector3(-0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "pizzahurt/counter_plain.png", Vector3(0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "pizzahurt/order_here.png", -0.92, KZ + 1.0, 2.2, 1.0, 0.25, H)      # (under the menus)
	r.prop("pizza_oven", 0.0, -4.9, 0.0)
	# (30 Nov, R11 "prop in front of staff door, game wide"): the line stood in front of the back door (x -4.7 .. -3.7): 1.1 m to its right
	r.prop("kitchen_line", -2.5, ZB + 0.45, 0.0)
	r.prop("steam_table", 3.6, -4.6, 0.0)
	r.prop("drinks_fridge", X1 - 0.4, -3.9, -90.0)
	r.prop("storage_cabinet", X0 + 0.27, -3.9, 90.0)
	r.plate(BR + "pizzahurt/notice_wait.png", Vector3(4.6, F + 1.9, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "pizzahurt/notice_tuesday.png", Vector3(-3.6, F + 1.9, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# booths on both brick walls, two family tables, two-tops in both windows, the jukebox
	for bz: float in [-1.6, 1.0]:
		for side: float in [-1.0, 1.0]:
			var bx := (X0 + 0.66) if side < 0 else (X1 - 0.66)
			r.prop("restaurant_table", bx, bz, 0.0)
			r.prop("booth_bench", bx, bz - 0.74, 0.0); r.prop("booth_bench", bx, bz + 0.74, 180.0)
	for tx: float in [-2.55, 2.55]:
		r.prop("restaurant_table", tx, 2.6, 0.0)
		for cx: float in [tx - 0.35, tx + 0.35]:
			r.prop("dining_chair", cx, 1.95, 0.0); r.prop("dining_chair", cx, 3.25, 180.0)
	for wx: float in [-4.4, -3.0, 3.0, 4.4]:
		r.prop("cafe_table", wx, ZF - 1.1)
		r.prop("cafe_chair", wx, ZF - 1.65, 0.0); r.prop("cafe_chair", wx, ZF - 0.55, 180.0)
	r.prop("jukebox", X1 - 0.33, 3.4, -90.0)
	r.prop("indoor_bin", X0 + 0.25, 2.6)
	for pp: Vector2 in [Vector2(-2.55, 2.6), Vector2(2.55, 2.6), Vector2(X0 + 0.66, -0.3), Vector2(X1 - 0.66, -0.3), Vector2(0.0, -2.1)]:
		r.pendant(pp.x, pp.y, H, 0.6, Color(1.0, 0.8, 0.56), 1.0, 4.5)
	r.pendant(0.0, -5.0, H, 0.0, Color(1.0, 0.95, 0.88), 0.9, 5.0, true)
	var glow := OmniLight3D.new(); glow.position = Vector3(0.0, F + 1.1, -4.0); glow.light_color = Color(1.0, 0.55, 0.25); glow.light_energy = 0.8; glow.omni_range = 3.0
	r.lights.add_child(glow)      # the oven's mouth
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 5.5)
	_wear(r, F, [[0.0, 2.0, 2.4, 5.0], [0.0, -2.0, 3.6, 0.9], [0.0, -4.0, 6.0, 1.0]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.5, 0.06, 0.08))
	r.box("sign_box", Vector3(0.0, 3.41, 7.06), Vector3(11.3, 0.66, 0.12))
	r.plate(BR + "pizzahurt/band_front.png", Vector3(0.0, 3.41, 7.125), Vector3(0, 0, 1), 11.2, 0.62, true)
	r.board_art(c, "right", 2.4, BR + "pizzahurt/board_side.png")
	r.board_art(c, "right", 7.55, BR + "pizzahurt/logo.png"); r.board_art(c, "left", 7.55, BR + "pizzahurt/logo.png")
	var fronts := [["w1", "z", 6.88, ZF, -5.565, -2.335, 0.55, 2.75, 2], ["w2", "z", 6.88, ZF, 2.325, 5.555, 0.55, 2.75, 2]]
	_storefronts(r, id, fronts, BR + "pizzahurt/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "restaurant", "name": "Pizza Hurt", "chain": "pizzahurt"})
	r.save(id)
	root.free()

## ======================================================================================================== WALLGREED'S
## Hospital zone, n_hp_west: ck/ck_svc_trade_1d (the old Island Pharmacy), across from the hospital. The 6 Seven box: door
## x -3, two small storefronts, a 3.4 m ceiling. From the door: the checkout on the right by the front wall; aisles of
## medicine and health under their signs straight ahead; the pharmacy counter at the back right (DROP OFF, PICK UP, the
## pharmacist's shelves behind), its waiting bench and the blood pressure machine; beauty down the left wall, cold
## drinks and snacks on the right; the words you need on a board (I HAVE A headache, cold, cough ...).
func _wallgreeds(id := "wg_hp_west") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	# (30 Nov, R11 "prop in front of staff door, game wide"): the pharmacy (its counters, shelves and red strip) stood
	# across the model's painted delivery roll-up (back, x 1.4 .. 4.6), shown inside as a shut metal door. The roll-up
	# never opens (the facade keeps it painted); inside, the pharmacy's back wall is a plain wall now - no door behind it
	var c: Dictionary = (rc["ck/ck_svc_trade_1d"] as Dictionary).duplicate(true)
	c.openings = (c.openings as Array).filter(func(o: Dictionary) -> bool: return not (String(o.region) == "O_rollup" and String(o.facade) == "back"))
	var X0 := -5.5; var X1 := 5.5; var ZB := -5.6; var ZF := 5.35; var F := 0.02; var H := 3.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, -4.0, "Tiles141", "Tiles143", Color(0.98, 0.98, 0.97))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.78, 0.14, 0.16))
	r.mat("wall_low", "Wood058", 1.0, Color(0.85, 0.85, 0.85))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.8, 0.8, 0.8))
	# the pharmacy: a red back wall strip, the low wall closing its left side, two counters, the shelves behind
	r.box("wall_red", Vector3(3.2, 2.5, ZB + 0.012), Vector3(4.6, 1.6, 0.02))
	r.box("wall_low", Vector3(0.9, F + 0.55, (ZB - 4.5) * 0.5), Vector3(0.12, 1.1, -4.5 - ZB))      # (the pharmacist walks in at its end)
	r.prop("dispensary_counter_partition", 2.4, -3.4, 0.0); r.prop("dispensary_counter_partition", 4.15, -3.4, 0.0)
	for sx: float in [1.5, 2.65, 3.8, 4.92]: r.prop("pharmacy_shelf", sx, ZB + 0.22, 0.0)
	r.prop("office_chair", 2.4, -4.75, 0.0)
	_hang(r, BR + "wallgreeds/pharmacy.png", 3.3, -3.0, 2.85, 1.6, 0.4, H)
	_hang(r, BR + "wallgreeds/drop_off.png", 2.4, -2.9, 2.3, 0.9, 0.22, H)
	_hang(r, BR + "wallgreeds/pick_up.png", 4.15, -2.9, 2.3, 0.9, 0.22, H)
	r.prop("waiting_bench", 0.2, -2.2, 90.0)
	r.prop("blood_pressure_kiosk", X1 - 0.45, -1.6, 90.0)
	r.plate(BR + "wallgreeds/notice_ask.png", Vector3(X1 - 0.02, F + 1.9, -2.6), Vector3(-1, 0, 0), 0.6, 0.3)
	r.plate(BR + "wallgreeds/notice_flu.png", Vector3(X1 - 0.02, F + 1.9, -0.7), Vector3(-1, 0, 0), 0.6, 0.3)
	# the checkout by the front wall (staff side to the wall), the card rack and baskets by the door
	r.prop("checkout_counter", 2.2, 3.6, 0.0)
	r.prop("cash_register", 2.55, 3.65, 0.0, 0.95)
	r.prop("wall_shelf", 2.2, ZF - 0.17, 180.0)
	r.prop("card_spinner", 0.2, 3.9)
	r.prop("shopping_basket_stack", -1.2, ZF - 0.3)
	r.prop("indoor_bin", -4.45, ZF - 0.25)
	# aisles: two runs of back-to-back pharmacy shelves, their signs over them
	for ar: Array in [[-3.2, "aisle_cold", "aisle_pain"], [-0.9, "aisle_vitamins", "aisle_baby"]]:
		var ax := float(ar[0])
		for az: float in [-1.6, -0.47]:
			r.prop("pharmacy_shelf", ax - 0.2, az, -90.0); r.prop("pharmacy_shelf", ax + 0.2, az, 90.0)
		_hang(r, BR + "wallgreeds/%s.png" % ar[1], ax - 0.75, -1.0, 2.85, 1.0, 0.25, H, false)
		_hang(r, BR + "wallgreeds/%s.png" % ar[2], ax + 0.75, -1.0, 2.85, 1.0, 0.25, H, false)
	# the walls: beauty on the left, cold drinks and snacks on the right front, the words board
	for lz: float in [-3.6, -2.47, -1.34, -0.21, 0.92]: r.prop("pharmacy_shelf", X0 + 0.22, lz, 90.0)
	r.plate(BR + "wallgreeds/aisle_beauty.png", Vector3(X0 + 0.02, 2.6, -1.3), Vector3(1, 0, 0), 1.0, 0.25)
	r.prop("drinks_fridge", X1 - 0.4, 0.4, -90.0); r.prop("drinks_fridge", X1 - 0.4, 1.2, -90.0)
	r.prop("grocery_shelf", X1 - 0.24, 2.3, -90.0)
	r.plate(BR + "wallgreeds/aisle_snacks.png", Vector3(X1 - 0.02, 2.65, 1.2), Vector3(-1, 0, 0), 1.2, 0.3)
	r.plate(BR + "wallgreeds/notice_words.png", Vector3(-2.05, 2.2, ZB + 0.02), Vector3(0, 0, 1), 1.5, 0.5)
	r.prop("security_mirror", X0 + 0.25, ZB + 0.25, 45.0, 2.45)
	for lp: Vector2 in [Vector2(-3.2, -1.0), Vector2(-0.9, -1.0), Vector2(3.3, -4.4), Vector2(2.2, 3.4), Vector2(-2.5, 2.6), Vector2(3.4, 0.8)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 1.0, 0.97), 0.85, 5.5, true)
	_daylight(r, -3.0, F + 1.8, ZF - 0.7, 0.5, 5.0)
	_wear(r, F, [[-3.0, 4.0, 1.6, 2.4], [-0.6, 2.6, 4.4, 1.2], [-2.05, -1.0, 0.9, 2.6], [3.2, -2.4, 3.0, 1.0]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.6, 0.1, 0.12))
	r.box("sign_box", Vector3(0.0, 3.8, 6.06), Vector3(11.3, 0.84, 0.12))
	r.plate(BR + "wallgreeds/band_front.png", Vector3(0.0, 3.8, 6.125), Vector3(0, 0, 1), 11.2, 0.8, true)
	var fronts := [["w1", "z", 5.9, ZF, -5.65, -4.15, 1.35, 2.75, 1], ["w2", "z", 5.9, ZF, -1.85, -0.35, 1.35, 2.75, 1]]
	_storefronts(r, id, fronts, BR + "wallgreeds/window.png", 1.3, 0.76, 2.05)
	var root := r.build()
	root.set_meta(&"shut", [["back", 3.0]])      # (the painted roll-up the room does not open: the checkers read it from here)
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "pharmacy", "name": "Wallgreed's", "chain": "wallgreeds"})
	r.save(id)
	root.free()

## ======================================================================================================== WELLS CARGO
## High Street, n_hs_b2_amber: commercial/com_bank (the old Crownado Savings): a banking hall 13.1 x 13 m with a 5 m
## ceiling, the civic door in the middle, tall windows. From the door: the queue between posts straight to the four
## teller windows across the hall, the vault door behind them, TODAY'S RATES; the loan officers' desks on the left, the
## writing table, the waiting bench and the ATM on the right.
func _wells_cargo(id := "wc_hs_b2") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_bank"]
	# (30 Nov, Yasin on R11, shot 22: "wall built on a window ... game wide"): the strong room's red wall at z -4.6 ran into
	# both side walls' windows (z -5.0 .. -3.8): at z -5.1, clear of them
	var X0 := -6.55; var X1 := 6.55; var ZB := -6.62; var ZF := 6.4; var F := 0.02; var H := 5.0; var TZ := -2.6; var VZ := -5.1
	_shell(r, c, X0, X1, ZB, ZF, F, H, VZ, "Marble006", "Tiles143", Color(0.96, 0.93, 0.86))
	r.mat("wains", "Wood058", 1.0, Color(0.38, 0.25, 0.15))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.55, 0.13, 0.12))
	r.mat("wall_low", "Wood058", 1.0, Color(0.38, 0.25, 0.15))
	r.plain("pendant_shade", Color(0.85, 0.7, 0.35), 0.3); r.plain("pendant_cord", Color(0.2, 0.18, 0.12), 0.4); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	# wainscot round the hall; the tellers' line: four windows across, low wood walls from them to the side walls; the
	# back wall of the tellers' space (red) with the vault door in it
	for wz: Array in [["x", X0, 1.0], ["x", X1, -1.0]]:
		r.box("wains", Vector3(float(wz[1]) + float(wz[2]) * 0.015, F + 0.55, (VZ + ZF) * 0.5), Vector3(0.03, 1.1, ZF - VZ))
	for tx: float in [-1.83, -0.61, 0.61, 1.83]: r.prop("bulletproof_teller_window", tx, TZ, 0.0)
	for tx3: float in [-1.83, -0.61, 0.61, 1.83]:      # (the kit's windows have blue fronts: the bank's wood with its badge)
		r.plate(BR + "wellscargo/counter_front.png", Vector3(tx3, F + 0.5, TZ + 0.32), Vector3(0, 0, 1), 1.2, 0.95)
	r.box("wall_low", Vector3((X0 - 3.3) * 0.5, F + 0.55, TZ), Vector3(-3.3 - X0, 1.1, 0.6))      # (the tellers' gate: x -3.3 .. -2.44)
	r.box("wall_low", Vector3((2.44 + X1) * 0.5, F + 0.55, TZ), Vector3(X1 - 2.44, 1.1, 0.6))
	for tx2: float in [-1.83, -0.61, 0.61, 1.83]: r.prop("office_chair", tx2, TZ - 1.4, 0.0)      # (a walkway behind the windows)
	r.box("wall_red", Vector3((X0 + 4.8) * 0.5, (F + H) * 0.5, VZ), Vector3(4.8 - X0, H - F, 0.15))
	r.box("wall_red", Vector3((5.7 + X1) * 0.5, (F + H) * 0.5, VZ), Vector3(X1 - 5.7, H - F, 0.15))
	r.box("wall_red", Vector3(5.25, (2.2 + H) * 0.5, VZ), Vector3(0.9, H - 2.2, 0.15))      # the strong room's door (x 4.8 .. 5.7)
	r.plate(BR + "starducks/door_staff.png", Vector3(5.25, F + 2.45, VZ + 0.085), Vector3(0, 0, 1), 0.42, 0.28)
	r.prop("vault_door", -4.3, VZ + 0.33, 0.0)
	_hang(r, BR + "wellscargo/tellers.png", 0.0, TZ + 0.2, 3.3, 1.6, 0.4, H)
	r.plate(BR + "wellscargo/rates.png", Vector3(3.0, F + 2.9, VZ + 0.085), Vector3(0, 0, 1), 1.8, 1.2)
	r.plate(BR + "wellscargo/notice_words.png", Vector3(-1.6, F + 2.9, VZ + 0.085), Vector3(0, 0, 1), 1.8, 0.6)
	r.plate(BR + "wellscargo/logo.png", Vector3(0.0, F + 3.6, VZ + 0.085), Vector3(0, 0, 1), 1.1, 1.1)
	# the queue: two lines of posts from the hall's middle to the windows, PLEASE WAIT HERE
	for qz: float in [-1.6, -0.6, 0.4, 1.4]:
		r.prop("stanchion", -0.75, qz, 0.0); r.prop("stanchion", 0.75, qz, 0.0)
	_hang(r, BR + "wellscargo/wait_here.png", 0.0, 1.9, 2.6, 1.2, 0.3, H)
	# the loan officers on the left (desk, chair, a customer's chair facing them)
	for dz: float in [-0.6, 2.4]:
		r.prop("office_desk", -4.6, dz, -90.0); r.prop("office_chair", -5.3, dz, 90.0)      # (the officer by the wall faces the hall)
		r.prop("side_chair", -3.85, dz, -90.0)
	r.plate(BR + "wellscargo/notice_account.png", Vector3(X0 + 0.02, F + 2.0, 0.9), Vector3(1, 0, 0), 0.8, 0.4)
	# the right: the writing table with the leaflets, the waiting bench, the ATM in the front wall
	r.prop("display_table", 3.6, 0.4, 0.0)
	r.prop("brochure_rack", 4.9, -1.6, 0.0)
	r.prop("waiting_bench", X1 - 0.28, 2.4, -90.0)
	r.prop("atm_wall", 1.95, ZF - 0.17, 180.0)
	r.plate(BR + "wellscargo/notice_atm.png", Vector3(1.95, F + 2.35, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	r.prop("potted_plant", -1.5, ZF - 0.35); r.prop("potted_plant", X1 - 0.35, ZF - 0.35); r.prop("potted_plant", X0 + 0.35, ZF - 0.35)
	r.prop("indoor_bin", 2.9, 1.6)
	r.prop("clock_wall_sunburst", 0.0, VZ + 0.08, 0.0, 4.2)
	# behind the vault wall: the strong room (cabinets, a safe)
	# (shot 22: "prop in front of staff door, game wide"): two lockers stood in front of the back door (x -4.5 .. -3.5)
	for sx: float in [-5.6, -2.5, 3.1, 4.0]: r.prop("storage_cabinet", sx, ZB + 0.28, 0.0)
	r.prop("wall_safe", 0.0, ZB + 0.08, 0.0, 1.0)
	# light: brass pendants hung low in the tall hall, panels over the tellers and the strong room
	for pp: Vector2 in [Vector2(-3.5, 1.0), Vector2(0.0, 1.0), Vector2(3.5, 1.0), Vector2(-3.5, 3.8), Vector2(3.5, 3.8)]:
		r.pendant(pp.x, pp.y, H, 1.6, Color(1.0, 0.85, 0.62), 1.4, 6.5)
	r.pendant(0.0, -3.6, H, 0.0, Color(1.0, 0.98, 0.95), 1.0, 5.5, true)
	r.pendant(0.0, -5.6, H, 0.0, Color(1.0, 0.98, 0.95), 0.8, 5.0, true)
	_wear(r, F, [[0.0, 3.0, 1.6, 6.0], [0.0, -1.6, 4.6, 1.0], [-3.9, 0.9, 1.0, 4.0], [1.95, 5.6, 1.0, 0.8]])
	# outside: the brand on the bank's board, and a long sign above the tall windows standing clear of the pilasters
	r.board_art(c, "front", 0.0, BR + "wellscargo/band_front.png")
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.45, 0.1, 0.1))
	r.box("sign_box", Vector3(0.0, 4.7, 7.16), Vector3(12.6, 0.66, 0.32))
	r.plate(BR + "wellscargo/band_front.png", Vector3(0.0, 4.7, 7.33), Vector3(0, 0, 1), 12.5, 0.62, true)
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "bank", "name": "Wells Cargo", "chain": "wellscargo"})
	r.save(id)
	root.free()

## a wall along z (constant x) as boxes, with gaps: segs = [[z0, z1, y0, y1], ...] the solid parts
func _wall_x(r: R, key: String, x: float, segs: Array, t := 0.12) -> void:
	for sg: Array in segs:
		r.box(key, Vector3(x, (float(sg[2]) + float(sg[3])) * 0.5, (float(sg[0]) + float(sg[1])) * 0.5), Vector3(t, float(sg[3]) - float(sg[2]), float(sg[1]) - float(sg[0])))
## the same along x (constant z)
func _wall_z(r: R, key: String, z: float, segs: Array, t := 0.12) -> void:
	for sg: Array in segs:
		r.box(key, Vector3((float(sg[0]) + float(sg[1])) * 0.5, (float(sg[2]) + float(sg[3])) * 0.5, z), Vector3(float(sg[1]) - float(sg[0]), float(sg[3]) - float(sg[2]), t))

## ========================================================================================================= IFFY LUBE
## Strand / Adela, m_gr_ad5ne: industrial/ind_repair (the old Ten Minute Lube), next door to KFP. Inside 17.4 x 15.25 m,
## 5.9 m to the roof. Front: the office door (x -6.5) and its window (x -3.8), two roll-ups (x 0.6, 6.0, shut); left
## wall: a window behind the desk; back: a fire door.
## Read from the door: the waiting room under its own low ceiling - the service desk ahead (the keys on the board behind
## it, OUR SERVICES), the sofa and the car words on the left, the TV, chairs along a glass wall where you watch your car
## in the bays; the vending machine and the water by the door. Through the glass the workshop: two cars nose-in under
## BAY 1 and BAY 2, tool chests between them, tyres on the right wall, the bench and the oil at the back, the engine hoist
## and the wheel balancer; the parts room behind the office.
func _iffy_lube() -> void:
	var s := _start("il_ad5ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["industrial/ind_repair"]
	var X0 := -8.7; var X1 := 8.7; var ZB := -7.7; var ZF := 7.55; var F := 0.02; var H := 5.6; var OH := 3.2; var PX := -2.0; var OBZ := -1.0
	r.mat("floor", "Tiles141", 1.0, Color(0.92, 0.92, 0.9))
	r.mat("floor_bay", "Concrete034", 3.0, Color(0.78, 0.78, 0.76))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.92, 0.92, 0.9))
	r.mat("wall_blue", "PaintedPlaster017", 2.0, Color(0.16, 0.26, 0.5))
	r.mat("ceil", "OfficeCeiling002", 1.2)
	r.mat("door", "Wood058", 1.0, Color(0.45, 0.33, 0.22))
	r.plain("roof", Color(0.55, 0.56, 0.58), 0.8)
	r.plain("skirt", Color(0.15, 0.12, 0.1), 0.5)
	r.plain("light_panel", Color(1.0, 0.98, 0.95), 0.3, 1.4)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.plain("paint_yel", Color(0.95, 0.75, 0.1), 0.7)
	r.plain("frame_metal", Color(0.16, 0.15, 0.14), 0.35)
	r.flat("floor", X0, OBZ, PX, ZF, F); r.flat("floor_bay", X0, ZB, PX, OBZ, F); r.flat("floor_bay", PX, ZB, X1, ZF, F)
	r.flat("ceil", X0, ZB, PX, ZF, OH, false); r.flat("roof", PX, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H)
	# the glass wall between the waiting room and the bays: a low wall, glass, the wall over it; two staff doorways
	# (behind the desk, from the parts room); a solid strip for the TV
	_wall_x(r, "wall", PX, [[ZB, -4.6, F, H], [-3.7, -1.0, F, H], [-0.1, 1.0, F, H], [3.4, 5.0, F, H], [6.8, ZF, F, H],
		[-4.6, -3.7, 2.2, H], [-1.0, -0.1, 2.2, H], [1.0, 3.4, F, 1.0], [1.0, 3.4, 2.6, H], [5.0, 6.8, F, 1.0], [5.0, 6.8, 2.6, H]])
	r._ensure_glass()
	for gz: Array in [[1.0, 3.4], [5.0, 6.8]]:
		r.box("glass_clear", Vector3(PX, 1.8, (float(gz[0]) + float(gz[1])) * 0.5), Vector3(0.02, 1.6, float(gz[1]) - float(gz[0])))
		var n := maxi(1, roundi((float(gz[1]) - float(gz[0])) / 1.2))
		for k in n + 1:
			var mz := float(gz[0]) + (float(gz[1]) - float(gz[0])) * k / n
			r.box("frame_metal", Vector3(PX, 1.8, mz), Vector3(0.14, 1.6, 0.05))
		r.box("frame_metal", Vector3(PX, 1.0, (float(gz[0]) + float(gz[1])) * 0.5), Vector3(0.16, 0.05, float(gz[1]) - float(gz[0])))
	# the office's back wall (the parts room's door in it), blue under the dado
	_wall_z(r, "wall", OBZ, [[X0, -3.4, F, OH], [-2.5, PX, F, OH], [-3.4, -2.5, 2.2, OH]])
	for bs: Array in [[X0, -7.3], [-5.7, -5.0], [-2.6, PX]]: r.box("wall_blue", Vector3((float(bs[0]) + float(bs[1])) * 0.5, F + 0.55, ZF - 0.012), Vector3(float(bs[1]) - float(bs[0]), 1.1, 0.02))      # (clear of the door and the window)
	# (30 Nov, R11 "wall built on a window"): the band ran 12 cm up into the left window (z -0.7 .. 0.7, from 1.0 m): split
	# round it, as the front band is round the door and the window
	for bz2: Array in [[OBZ, -0.7], [0.7, ZF]]: r.box("wall_blue", Vector3(X0 + 0.012, F + 0.55, (float(bz2[0]) + float(bz2[1])) * 0.5), Vector3(0.02, 1.1, float(bz2[1]) - float(bz2[0])))
	# ---- the service desk: two counters clad in the brand's blue, the till, the keys and the services behind
	r.prop("shop_counter", -5.6, 0.75, 0.0); r.prop("shop_counter", -3.78, 0.75, 0.0)
	r.prop("cash_register", -5.85, 0.71, 180.0, 0.964)
	r.plate(BR + "iffylube/counter_front.png", Vector3(-5.6, F + 0.5, 1.095), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "iffylube/counter_front.png", Vector3(-3.78, F + 0.5, 1.095), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "iffylube/service.png", -4.69, 1.6, 2.5, 1.2, 0.3, OH)
	r.prop("office_chair", -4.7, 0.0, 0.0)
	r.prop("key_rack_wall", -6.6, OBZ + 0.09, 0.0, 1.35)
	r.plate(BR + "iffylube/services.png", Vector3(-4.3, F + 1.9, OBZ + 0.07), Vector3(0, 0, 1), 1.5, 1.0)
	r.prop("storage_cabinet", -8.0, OBZ + 0.31, 0.0)
	r.plate(BR + "iffylube/notice_staff.png", Vector3(PX - 0.07, F + 2.45, -0.55), Vector3(-1, 0, 0), 0.5, 0.25)
	r.plate(BR + "iffylube/notice_staff.png", Vector3(PX + 0.07, F + 2.45, -0.55), Vector3(1, 0, 0), 0.5, 0.25)
	# ---- the waiting room: the sofa under the car words, the coffee table, the TV on the solid strip, chairs at the
	# glass, the vending machine and the water by the door, a plant in the window
	r.prop("sofa_3seat", X0 + 0.45, 4.2, 90.0)
	r.prop("coffee_table", -7.45, 4.2, 90.0)
	r.plate(BR + "iffylube/car_words.png", Vector3(X0 + 0.02, F + 1.95, 4.2), Vector3(1, 0, 0), 2.0, 1.0)
	r.prop("tv_console", PX - 0.29, 4.2, -90.0)
	r.prop("tv_set", PX - 0.15, 4.2, -90.0, 0.55)
	r.plate(BR + "iffylube/notice_ready.png", Vector3(PX - 0.07, F + 2.0, 4.2), Vector3(-1, 0, 0), 0.6, 0.3)
	for cz: float in [1.6, 2.25, 2.9]: r.prop("side_chair", PX - 0.33, cz, -90.0)      # (their backs to the glass)
	for cz2: float in [5.4, 6.05]: r.prop("side_chair", PX - 0.33, cz2, -90.0)
	r.prop("vending_snack", -8.1, ZF - 0.74, 180.0)
	r.prop("water_cooler", -2.38, ZF - 0.3, 180.0)
	r.plate(BR + "iffylube/notice_coffee.png", Vector3(PX - 0.07, F + 1.75, 7.15), Vector3(-1, 0, 0), 0.6, 0.3)
	r.prop("potted_plant", -4.1, ZF - 0.3)
	r.prop("indoor_bin", -7.7, 1.6)
	# ---- the parts room behind the office: oil on the left wall, tyres and a cabinet on the back wall
	r.prop("oil_can_shelf", X0 + 0.25, -2.6, 90.0); r.prop("oil_can_shelf", X0 + 0.25, -4.0, 90.0)
	r.prop("tire_rack", -6.6, ZB + 0.37, 0.0)
	r.prop("storage_cabinet", -4.6, ZB + 0.26, 0.0)
	r.prop("pegboard_wall", -3.2, ZB + 0.14, 0.0)
	# ---- the bays: two cars nose-in, the bays' lines on the floor, tool chests between them, tyres on the right wall,
	# the balancer, the hoist, the bench and the oil on the back wall
	r.prop("showroom_car", 0.6, 2.3, 90.0); r.prop("showroom_car", 6.0, 1.6, 90.0)
	for lx: float in [-1.3, 2.5, 4.1, 7.9]: r.box("paint_yel", Vector3(lx, F + 0.003, 2.6), Vector3(0.1, 0.006, 9.6))
	for bz: float in [-2.2]: r.box("paint_yel", Vector3(0.6, F + 0.003, bz), Vector3(3.9, 0.006, 0.1)); r.box("paint_yel", Vector3(6.0, F + 0.003, bz), Vector3(3.9, 0.006, 0.1))
	r.prop("tool_chest", 3.3, 4.6, -90.0); r.prop("tool_chest", 3.3, 0.6, 90.0)
	r.prop("tire_rack", X1 - 0.37, -3.3, -90.0); r.prop("tire_rack", X1 - 0.37, -5.5, -90.0)
	r.prop("wheel_balancer", X1 - 0.4, -0.9, -90.0)
	r.prop("engine_hoist", 3.3, -3.6, 0.0)
	r.prop("workbench", 2.6, ZB + 0.46, 0.0)
	r.prop("pegboard_wall", 4.4, ZB + 0.14, 0.0)
	r.prop("oil_can_shelf", 6.2, ZB + 0.25, 0.0)
	r.prop("indoor_bin", 7.7, ZB + 0.25)
	r.box("paint_yel", Vector3((PX + X1) * 0.5, F + 1.2, ZB + 0.012), Vector3(X1 - PX, 0.15, 0.02))
	r.box("paint_yel", Vector3(X1 - 0.012, F + 1.2, (ZB + ZF) * 0.5), Vector3(0.02, 0.15, ZF - ZB))
	_hang(r, BR + "iffylube/bay_1.png", 0.6, 6.4, 3.8, 1.4, 0.39, H)
	_hang(r, BR + "iffylube/bay_2.png", 6.0, 6.4, 3.8, 1.4, 0.39, H)
	r.plate(BR + "iffylube/logo.png", Vector3(3.3, 3.4, ZB + 0.02), Vector3(0, 0, 1), 1.6, 1.6)
	# ---- light: panels in the office's low ceiling, high panels over the bays; daylight at the window
	for op: Vector2 in [Vector2(-6.4, 4.2), Vector2(-3.6, 4.2), Vector2(-4.7, 0.2), Vector2(-5.4, -4.3)]:
		r.pendant(op.x, op.y, OH, 0.0, Color(1.0, 0.98, 0.94), 0.85, 5.0, true)
	for bp: Vector2 in [Vector2(0.6, 4.0), Vector2(0.6, -1.8), Vector2(6.0, 4.0), Vector2(6.0, -1.8), Vector2(3.3, -5.6)]:
		r.pendant(bp.x, bp.y, H, 0.0, Color(1.0, 1.0, 0.97), 1.3, 7.5, true)
	_daylight(r, -3.8, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[-6.5, 4.3, 1.4, 6.4], [-4.7, 1.6, 3.6, 0.8], [0.6, 2.4, 2.8, 9.0], [6.0, 2.4, 2.8, 9.0], [3.3, -4.0, 4.0, 3.0]])
	# ---- outside: the band across the whole front over the roll-ups, the office's own board over its door and window
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.6, 0.12, 0.1))
	r.box("sign_box", Vector3(0.0, 5.25, 8.06), Vector3(16.2, 1.06, 0.12))
	r.plate(BR + "iffylube/band_front.png", Vector3(0.0, 5.25, 8.125), Vector3(0, 0, 1), 16.0, 1.0, true)
	r.board_art(c, "front", -5.0, BR + "iffylube/office.png")
	var fronts := [["w1", "z", 7.9, ZF, -5.0, -2.6, 0.75, 2.5, 2]]
	_storefronts(r, "il_ad5ne", fronts, BR + "iffylube/window.png", 1.5, 0.88, 1.65)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "car_repair", "name": "Iffy Lube", "chain": "iffylube"})
	r.save("il_ad5ne")
	root.free()

## ======================================================================================================== MOTEL 5 1/2
## Strand, m_gr_ad3se: extras/motel_inn_court (the old Harbor View Motel), the office: the single-storey end of the
## motel, inside 5.5 x 9.25 m, a 3 m ceiling. Front: the door (x 13.3) and a storefront (x 15.9); right wall: a window;
## back: the office's back door and a small window.
## From the door: the front desk across the room (the clerk faces you, the keys on the board behind, ROOM RATES), the
## luggage cart at its end; the sofa in the window looking in; breakfast (donuts and water) on the right wall; the
## brochures and the front-desk phrases on the left; the back office behind the desk (a desk, the linen machines).
func _motel5() -> void:
	var s := _start("m5_ad3se", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["extras/motel_inn_court"]
	var X0 := 12.2; var X1 := 17.7; var ZB := -4.7; var ZF := 4.55; var F := 0.02; var H := 3.0; var PZ := -2.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "Carpet012", "Tiles143", Color(0.97, 0.94, 0.86), {"front": true, "back": true, "left": false, "right": true})
	r.mat("floor", "Carpet012", 1.5, Color(0.42, 0.5, 0.72))
	r.mat("wall_blue", "PaintedPlaster017", 2.0, Color(0.2, 0.34, 0.6))
	r.mat("wains", "Wood058", 1.0, Color(0.45, 0.32, 0.2))
	r.plain("pendant_shade", Color(0.85, 0.82, 0.7), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	# the partition behind the desk (blue, the staff doorway at its left end)
	_wall_z(r, "wall_blue", PZ, [[13.2, X1, F, H], [X0, 13.2, 2.2, H]])
	r.plate(BR + "starducks/door_staff.png", Vector3(12.7, F + 2.45, PZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.5, (PZ + ZF) * 0.5), Vector3(0.03, 1.0, ZF - PZ))
	# ---- the front desk: the clerk's chair, the keys, the rates, the badge
	r.prop("reception_desk", 15.0, 0.1, 0.0)
	r.prop("office_chair", 15.0, -1.45, 0.0)
	r.prop("key_rack_wall", 14.1, PZ + 0.09, 0.0, 1.3)
	r.plate(BR + "motel5/rates.png", Vector3(15.45, F + 1.85, PZ + 0.07), Vector3(0, 0, 1), 1.1, 0.73)
	r.plate(BR + "motel5/logo.png", Vector3(16.85, F + 1.85, PZ + 0.07), Vector3(0, 0, 1), 0.7, 0.7)
	_hang(r, BR + "motel5/front_desk.png", 15.0, 1.05, 2.3, 1.2, 0.3, H)
	r.prop("luggage_cart", X1 - 0.35, -1.3, 90.0)      # (kept behind the desk)
	r.plate(BR + "motel5/notice_checkout.png", Vector3(X1 - 0.02, F + 2.0, 0.85), Vector3(-1, 0, 0), 0.6, 0.3)
	r.plate(BR + "motel5/notice_rules.png", Vector3(X0 + 0.02, F + 1.75, -1.3), Vector3(1, 0, 0), 0.6, 0.3)
	# ---- the lobby: the sofa in the window, a table, breakfast on the right wall, brochures and phrases on the left
	r.prop("sofa_3seat", 16.0, ZF - 0.45, 180.0)
	r.prop("coffee_table", 16.0, 3.0, 0.0)
	r.prop("donut_display_rack", X1 - 0.33, 1.8, -90.0)
	r.prop("water_cooler", X1 - 0.22, 2.9, -90.0)
	r.plate(BR + "motel5/notice_breakfast.png", Vector3(X1 - 0.02, F + 2.15, 1.8), Vector3(-1, 0, 0), 0.6, 0.3)
	r.prop("brochure_rack", X0 + 0.22, 2.25, 90.0)
	r.plate(BR + "motel5/phrases.png", Vector3(X0 + 0.02, F + 1.65, 0.1), Vector3(1, 0, 0), 1.2, 0.8)
	r.prop("potted_plant", X1 - 0.3, ZF - 0.3)
	r.prop("indoor_bin", X1 - 0.2, 0.9)
	# ---- the back office: the manager's desk under the small window, the linen machines, a cabinet
	r.prop("office_desk", 14.6, ZB + 0.4, 0.0)
	r.prop("office_chair", 14.6, ZB + 1.1, 180.0)
	r.prop("washer", 12.6, ZB + 0.4, 0.0); r.prop("dryer", 13.35, ZB + 0.4, 0.0)      # (clear of the staff doorway)
	r.prop("storage_cabinet", X1 - 0.26, -3.3, -90.0)
	# ---- light: two warm pendants in the lobby, one over the desk, a panel in the back office
	r.pendant(15.0, 0.3, H, 0.55, Color(1.0, 0.84, 0.62), 1.0, 4.5)
	r.pendant(13.7, 2.8, H, 0.55, Color(1.0, 0.84, 0.62), 0.9, 4.5)
	r.pendant(16.3, 2.8, H, 0.55, Color(1.0, 0.84, 0.62), 0.9, 4.5)
	r.pendant(14.9, -3.4, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 4.5, true)
	_daylight(r, 15.9, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[13.3, 2.4, 1.2, 4.0], [14.6, 0.9, 2.6, 0.8], [12.7, -1.3, 0.8, 1.4]])
	# ---- outside: the brand over the old motel sign, a blade at the door, VACANCY in the window
	r.board_art(c, "front", 15.0, BR + "motel5/band_front.png")
	r.blade(BR + "motel5/logo.png", "front", 5.0, 12.35, 2.65, 0.7, 0.6)
	var fronts := [["w1", "z", 4.88, ZF, 14.3, 17.5, 0.55, 2.75, 2]]
	_storefronts(r, "m5_ad3se", fronts, BR + "motel5/window.png", 2.0, 1.17, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "motel_office", "name": "Motel 5½", "chain": "motel5"})
	r.save("m5_ad3se")
	root.free()

## ======================================================================================================== GRATE CLIPS
## Glorietta hill, n_apt_b1_bw: ck/ck_brk3_row2 under the flats (the old Eighth Street Barbers), the English school's
## box: inside 7.7 x 12.97 m, ceiling 2.95. Front: the door (x -1.1), a storefront (x -3.8), a window (x 1.3).
## From the door: the till on the right (PAY HERE, the prices behind it), the waiting chairs in the window, three
## stations down the left wall (mirror, chair, the barber's light over each), the products and the hairstyles chart on
## the right wall with HOW WOULD YOU LIKE IT?, the wash basins against the back partition; the staff room behind it.
func _grate_clips(id := "gc_apt_b1") -> void:      # (29 Nov: every branch of the chain is this design in a building of the same model)
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/ck_brk3_row2"]
	var X0 := -5.55; var X1 := 2.14; var ZB := -6.62; var ZF := 6.35; var F := 0.02; var H := 2.95; var PZ := -3.2
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "WoodFloor034", "Tiles143", Color(0.97, 0.97, 0.96), {"front": true, "back": true, "left": true, "right": false})
	r.mat("floor", "Tiles141", 1.0, Color(0.9, 0.9, 0.9))
	r.mat("wains", "PaintedPlaster017", 2.0, Color(0.06, 0.32, 0.6))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.82, 0.22, 0.24))
	r.plain("pendant_shade", Color(0.06, 0.32, 0.6), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	# blue below the dado round the shop, a red partition with the staff doorway at its right end
	r.box("wains", Vector3(X0 + 0.012, F + 0.55, (PZ + ZF) * 0.5), Vector3(0.02, 1.1, ZF - PZ))
	r.box("wains", Vector3(X1 - 0.012, F + 0.55, (PZ + ZF) * 0.5), Vector3(0.02, 1.1, ZF - PZ))
	_wall_z(r, "wall_red", PZ, [[X0, 0.9, F, H], [1.8, X1, F, H], [0.9, 1.8, 2.2, H]])
	r.plate(BR + "grateclips/notice_staff.png", Vector3(1.35, F + 2.45, PZ + 0.07), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- the stations: mirror on the wall, the chair facing it, a light over each
	for sz: float in [2.0, 0.2, -1.6]:
		r.prop("mirror_station", X0 + 0.22, sz, 90.0)
		r.prop("barber_chair", -4.3, sz, -90.0)
		r.pendant(-4.0, sz, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 4.0, true)
	# ---- the wash basins against the partition (the client lies back into the bowl)
	r.prop("wash_basin", -2.3, PZ + 0.62, 0.0); r.prop("wash_basin", -1.3, PZ + 0.62, 0.0)
	# ---- the till by the door: the counter faces the shop, the clerk between it and the wall, PAY HERE, the prices
	r.prop("shop_counter", 0.95, 4.2, -90.0)
	r.prop("cash_register", 1.0, 4.6, 90.0, 0.964)
	r.plate(BR + "grateclips/counter_front.png", Vector3(0.6, F + 0.5, 4.2), Vector3(-1, 0, 0), 1.82, 0.95)
	_hang(r, BR + "grateclips/pay_here.png", 0.3, 4.2, 2.25, 1.0, 0.25, H, false)
	r.plate(BR + "grateclips/prices.png", Vector3(X1 - 0.02, F + 1.75, 4.2), Vector3(-1, 0, 0), 1.0, 0.67)
	r.prop("office_chair", 1.75, 4.0, -90.0)
	# ---- the right wall: products, the hairstyles, the phrases
	r.prop("salon_product_shelf", X1 - 0.2, 2.2, -90.0); r.prop("salon_product_shelf", X1 - 0.2, 1.1, -90.0)
	r.plate(BR + "grateclips/styles.png", Vector3(X1 - 0.02, F + 1.6, -0.7), Vector3(-1, 0, 0), 1.6, 0.8)
	r.plate(BR + "grateclips/phrases.png", Vector3(X1 - 0.02, F + 1.6, -2.35), Vector3(-1, 0, 0), 1.1, 0.73)
	# ---- the waiting chairs in the window, a plant, the walk-in notice, the badge on the left wall
	for wx: float in [-4.6, -4.0, -3.4, -2.8]: r.prop("side_chair", wx, ZF - 0.4, 180.0)
	r.prop("potted_plant", X0 + 0.3, ZF - 0.3)
	r.prop("indoor_bin", 0.45, ZF - 0.25)
	r.plate(BR + "grateclips/notice_walkin.png", Vector3(0.2, F + 1.9, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	r.plate(BR + "grateclips/logo.png", Vector3(X0 + 0.02, F + 1.9, 5.4), Vector3(1, 0, 0), 0.8, 0.8)
	# ---- the staff room: the towels' washer and dryer, a shelf, a table for the break, a cabinet
	r.prop("washer", -1.3, ZB + 0.4, 0.0); r.prop("dryer", -0.5, ZB + 0.4, 0.0)
	r.prop("wall_shelf", -4.2, PZ - 0.23, 180.0)
	r.prop("cafe_table", -4.3, -5.4)
	r.prop("cafe_chair", -4.85, -5.4, 90.0); r.prop("cafe_chair", -3.75, -5.4, -90.0)
	r.prop("storage_cabinet", X1 - 0.26, -5.3, -90.0)
	# ---- light: the stations' panels (above), a pendant over the waiting chairs and the till, panels at the basins and
	# in the staff room; daylight at the storefront
	r.pendant(-3.7, 5.2, H, 0.5, Color(1.0, 0.85, 0.62), 1.0, 4.5)
	r.pendant(0.9, 4.2, H, 0.5, Color(1.0, 0.85, 0.62), 0.9, 4.0)
	r.pendant(-1.6, -1.8, H, 0.0, Color(1.0, 0.98, 0.95), 0.8, 4.5, true)
	r.pendant(-1.6, -5.0, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 4.5, true)
	_daylight(r, -3.8, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[-1.1, 4.5, 1.2, 3.6], [-4.3, 0.2, 1.2, 4.6], [-1.8, -2.4, 1.6, 0.8]])
	# ---- outside: a long box sign over the shop's front, the barber's pole and the badge on a bracket by the door
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.04, 0.3, 0.58))
	r.box("sign_box", Vector3(-1.75, 3.48, 7.06), Vector3(7.6, 0.64, 0.12))
	r.plate(BR + "grateclips/band_front.png", Vector3(-1.75, 3.48, 7.125), Vector3(0, 0, 1), 7.5, 0.63, true)
	r.goods("barber_pole", Transform3D(Basis(), Vector3(0.2, 1.55, 7.1)))
	r.blade(BR + "grateclips/logo.png", "front", 7.0, 0.2, 2.75, 0.55, 0.6)
	var fronts := [["front", "z", 6.88, ZF, -5.4, -2.2, 0.55, 2.75, 2]]
	_storefronts(r, id, fronts, BR + "grateclips/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "barber", "name": "Grate Clips", "chain": "grateclips"})
	r.save(id)
	root.free()

## ===================================================================================================== TRADER JOSE'S
## City centre, n_cc_b6: apartments/apt_stucco3_peach (the old Eighth St Grocer), the whole ground floor under the flats:
## inside 18.4 x 11.25 m, 2.9 m high (the floor 0.3 up). Front: the door in the middle, two sliders each side (the
## flats' painted windows outside: the room's pictures on them); back: the crew door and four windows; a window each side.
## From the door: the carts and baskets, flowers on the left, the fruit and veg island with its prices, the wine barrels;
## the two checkouts on the right (PAPER OR PLASTIC?); three aisles ahead (pantry, snacks, the bread racks); the dairy
## fridges along the back right, the frozen chests along the back left; the sample table and SHOPPING WORDS on the left.
func _trader_joses() -> void:
	var s := _start("tj_cc_b6", 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["apartments/apt_stucco3_peach"]
	var X0 := -9.2; var X1 := 9.2; var ZB := -5.7; var ZF := 5.55; var F := 0.32; var H := 3.2
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "WoodFloor034", Color(0.96, 0.93, 0.86))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.85, 0.75, 0.62))
	r.mat("wains", "Wood058", 1.0, Color(0.62, 0.45, 0.28))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.75, 0.12, 0.16))
	r.plain("pendant_shade", Color(0.62, 0.45, 0.28), 0.5); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	# a planked dado round the shop, red over the fridges
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.5, (ZB + ZF) * 0.5), Vector3(0.03, 1.0, ZF - ZB))
	r.box("wall_red", Vector3(4.6, F + 2.55, ZB + 0.012), Vector3(9.2, 0.6, 0.02))
	# ---- by the door: carts, baskets, flowers
	r.prop("shopping_cart", -1.55, 4.95, 0.0); r.prop("shopping_cart", 8.3, 2.2, 90.0)      # (one by the door, one left by the checkouts)
	r.prop("shopping_basket_stack", -2.6, ZF - 0.3)
	r.prop("flower_bucket_stand", -4.2, ZF - 0.4, 180.0); r.prop("flower_bucket_stand", -5.4, ZF - 0.4, 180.0)
	_hang(r, BR + "traderjoses/aisle_flowers.png", -4.8, 4.2, 2.55, 1.0, 0.25, H)
	# ---- fruit and veg: an island of stands back to back, the prices on the left wall, wine barrels in the corner
	for px: float in [-6.8, -5.4, -4.0]:
		r.prop("produce_stand", px, 2.76, 0.0); r.prop("produce_stand", px, 1.94, 180.0)
	_hang(r, BR + "traderjoses/aisle_fruit.png", -5.4, 2.35, 2.6, 1.2, 0.3, H)
	r.plate(BR + "traderjoses/prices.png", Vector3(X0 + 0.02, F + 1.85, 0.6), Vector3(1, 0, 0), 1.2, 0.8)
	r.prop("wine_barrel_display", -8.45, 4.75); r.prop("wine_barrel_display", -7.35, 4.95)
	r.plate(BR + "traderjoses/aisle_wine.png", Vector3(X0 + 0.02, F + 2.2, 4.6), Vector3(1, 0, 0), 1.0, 0.25)
	# ---- the checkouts (the cashier's side to the front wall), PAPER OR PLASTIC?
	for cx: float in [2.6, 5.4]:
		r.prop("checkout_counter", cx, 3.9, 0.0)
		r.prop("cash_register", cx + 0.35, 3.95, 0.0, 0.95)
	_hang(r, BR + "traderjoses/checkout.png", 4.0, 3.0, 2.55, 1.2, 0.3, H)
	r.plate(BR + "traderjoses/notice_bags.png", Vector3(X1 - 0.02, F + 1.8, 4.6), Vector3(-1, 0, 0), 0.6, 0.3)
	# ---- three aisles: pantry, snacks (gondolas back to back), the bread racks
	for ar: Array in [[-1.0, "gondola_aisle", "aisle_pantry"], [2.2, "gondola_aisle", "aisle_snacks"], [5.4, "bread_basket_rack", "aisle_bakery"]]:
		var ax := float(ar[0]); var dp := 0.27 if String(ar[1]) == "gondola_aisle" else 0.25
		for az: float in [-2.8, -1.58, -0.36]:
			r.prop(String(ar[1]), ax - dp, az, -90.0); r.prop(String(ar[1]), ax + dp, az, 90.0)
		_hang(r, BR + "traderjoses/%s.png" % ar[2], ax, -1.58, 2.6, 1.0, 0.25, H, false)
	# ---- the back wall: dairy fridges between the windows (right), frozen chests under them (left), the crew door
	for fx: float in [1.2, 2.0, 4.4, 5.2, 6.0, 8.6]: r.prop("drinks_fridge", fx, ZB + 0.4, 0.0)
	r.plate(BR + "traderjoses/aisle_dairy.png", Vector3(5.2, F + 2.55, ZB + 0.03), Vector3(0, 0, 1), 1.4, 0.35)
	for zx: float in [-1.6, -3.3, -5.0, -6.7, -8.35]: r.prop("chest_freezer", zx, ZB + 0.4, 0.0)
	_hang(r, BR + "traderjoses/aisle_frozen.png", -5.0, -4.4, 2.6, 1.0, 0.25, H)
	r.plate(BR + "traderjoses/notice_staff.png", Vector3(0.0, F + 2.45, ZB + 0.02), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- the sample table, SHOPPING WORDS, a bin
	r.prop("display_table", -5.4, -1.4, 0.0)
	r.plate(BR + "traderjoses/notice_sample.png", Vector3(-5.4, F + 1.25, -1.0), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "traderjoses/words.png", Vector3(X0 + 0.02, F + 1.75, -2.0), Vector3(1, 0, 0), 1.6, 0.8)
	r.prop("indoor_bin", 7.6, 4.9)
	r.prop("potted_plant", X1 - 0.3, -0.6)
	# ---- light: warm pendants over the fruit and the checkouts, panels over the aisles
	r.pendant(-5.4, 2.35, H, 0.5, Color(1.0, 0.85, 0.62), 1.0, 5.0)
	r.pendant(4.0, 3.2, H, 0.5, Color(1.0, 0.85, 0.62), 0.9, 5.0)
	for lp: Vector2 in [Vector2(0.6, -1.6), Vector2(3.8, -1.6), Vector2(-5.4, -3.2), Vector2(5.2, -4.4)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 5.5, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[0.0, 3.5, 1.4, 4.0], [0.6, -1.5, 1.6, 4.0], [3.8, -1.5, 1.6, 4.0], [-2.5, 0.8, 4.0, 1.2], [4.0, 3.2, 4.0, 0.8]])
	# ---- outside: a long sign each side of the door under the balconies; the room's pictures on the four sliders
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.55, 0.08, 0.1))
	for sx: float in [-5.1, 5.1]:
		r.box("sign_box", Vector3(sx, 2.79, 6.06), Vector3(8.0, 0.5, 0.12))
		r.plate(BR + "traderjoses/band_front.png", Vector3(sx, 2.79, 6.125), Vector3(0, 0, 1), 7.9, 0.47, true)
	var fronts := [["s1", "z", 5.9, ZF, -4.25, -2.45, 1.15, 2.45, 1], ["s2", "z", 5.9, ZF, 2.45, 4.25, 1.15, 2.45, 1],
		["s3", "z", 5.9, ZF, -8.35, -6.55, 1.15, 2.45, 1], ["s4", "z", 5.9, ZF, 6.55, 8.35, 1.15, 2.45, 1]]
	_storefronts(r, "tj_cc_b6", fronts, BR + "traderjoses/window.png", 1.0, 0.59, 1.8)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "grocery", "name": "Trader José's", "chain": "traderjoses"})
	r.save("tj_cc_b6")
	root.free()

## ========================================================================================================= OLD GRAVY
## City centre, n_cc_b2_7th: urban/urb_dept_store (the old Harbor & Main), the ground floor: 35.4 x 23.25 m, 3 m high.
## Front: four storefronts and the door at the right end (x 15.4); right: a long storefront; ribbon windows down both
## sides; back: a roll-up and a door. The sales floor is the front 16.5 m, the stock room behind a partition.
## From the door: SALE bins straight ahead, the tills on your left (CHECKOUT); KIDS beyond them, MEN in the middle,
## WOMEN on the left, mannequins in every window looking out; the shoe wall and benches at the back right, T-shirt walls
## along the back, the fitting rooms at the back left with the clothes words, the shop phrases and the sizes.
func _old_gravy() -> void:
	var s := _start("og_cc_b2", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["urban/urb_dept_store"]
	var X0 := -17.7; var X1 := 17.7; var ZB := -11.7; var ZF := 11.55; var F := 0.02; var H := 3.0; var PZ := -5.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "WoodFloor034", "Concrete034", Color(0.97, 0.97, 0.96))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.92, 0.86, 0.78))
	r.mat("bfloor", "Concrete034", 3.0, Color(0.75, 0.75, 0.73))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.05, 0.17, 0.36))
	# the stock room's partition (navy), the staff doorway at x 3.0 .. 3.9
	_wall_z(r, "wall_navy", PZ, [[X0, 3.0, F, H], [3.9, X1, F, H], [3.0, 3.9, 2.2, H]])
	r.plate(BR + "oldgravy/notice_staff.png", Vector3(3.45, F + 2.45, PZ + 0.07), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- the windows: mannequins looking out (their backs to the shop), plinths between
	for mx: float in [-15.5, -13.3, -11.2, -6.5, -4.5, -2.5, 2.5, 4.5, 6.5, 10.3, 12.1]:
		r.prop("mannequin", mx, ZF - 0.55, 0.0)
	for px: float in [-14.4, -5.5, 5.5, 11.2]: r.prop("display_plinth", px, ZF - 0.5)
	for mz: float in [5.0, 7.0, 9.0]: r.prop("mannequin", X1 - 0.55, mz, 90.0)
	# ---- the tills: three counters facing the shop, the clerks between them and the SALE bins
	for tx: float in [9.5, 11.32, 13.14]:
		r.prop("shop_counter", tx, 4.0, 180.0)
		r.plate(BR + "oldgravy/counter_front.png", Vector3(tx, F + 0.5, 3.655), Vector3(0, 0, -1), 1.82, 0.95)
	r.prop("cash_register", 9.75, 4.04, 0.0, 0.964); r.prop("cash_register", 12.89, 4.04, 0.0, 0.964)
	_hang(r, BR + "oldgravy/checkout.png", 11.32, 3.2, 2.45, 1.4, 0.35, H)
	for bx: Vector2 in [Vector2(10.5, 8.2), Vector2(12.5, 8.2), Vector2(10.5, 6.6), Vector2(12.5, 6.6)]: r.prop("bargain_bin", bx.x, bx.y)
	_hang(r, BR + "oldgravy/dept_sale.png", 11.5, 7.4, 2.45, 1.2, 0.3, H)
	# ---- WOMEN (left): rails in rows, folded tables; the fitting rooms against the partition
	for wx: float in [-15.0, -11.5, -8.5]:
		for wz: float in [7.5, 4.5, 1.5]: r.prop("clothes_rack", wx, wz, 0.0)
	r.prop("folded_stack_table", -13.3, -1.6); r.prop("folded_stack_table", -9.8, -1.6)
	r.prop("clothes_rack", -11.5, -3.2, 0.0); r.prop("clothes_rack", -8.5, -3.2, 0.0)
	_hang(r, BR + "oldgravy/dept_women.png", -11.5, 3.0, 2.45, 1.2, 0.3, H)
	for fx: float in [-15.8, -14.66, -13.52]: r.prop("fitting_room", fx, PZ + 0.74, 0.0)
	_hang(r, BR + "oldgravy/fitting.png", -14.66, -3.2, 2.45, 1.4, 0.35, H)
	r.plate(BR + "oldgravy/notice_fitting.png", Vector3(-12.6, F + 1.6, PZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.prop("mirror_rect", X0 + 0.04, 5.25, 90.0, 0.7)
	r.plate(BR + "oldgravy/words.png", Vector3(-10.6, F + 1.6, PZ + 0.07), Vector3(0, 0, 1), 1.6, 0.8)
	r.plate(BR + "oldgravy/phrases.png", Vector3(-8.4, F + 1.6, PZ + 0.07), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(BR + "oldgravy/sizes.png", Vector3(-6.6, F + 1.6, PZ + 0.07), Vector3(0, 0, 1), 1.2, 0.8)
	# ---- MEN (middle): rails, the T-shirt walls along the partition, a folded table
	for mx2: float in [-4.2, -0.8, 2.5]:
		for mz2: float in [7.5, 4.5, 1.5]: r.prop("clothes_rack", mx2, mz2, 0.0)
	for tw: float in [-4.6, -3.0, -1.4, 0.2, 1.8]: r.prop("tshirt_wall", tw, PZ + 0.24, 0.0)
	r.prop("folded_stack_table", -2.5, -1.8)
	_hang(r, BR + "oldgravy/dept_men.png", -2.5, 3.0, 2.45, 1.2, 0.3, H)
	r.plate(BR + "oldgravy/poster_jeans.png", Vector3(X0 + 0.02, F + 1.6, 0.0), Vector3(1, 0, 0), 0.6, 0.84)
	# ---- KIDS (right of middle): rails, a folded table
	for kz: float in [1.5, -1.5]: r.prop("clothes_rack", 6.6, kz, 0.0)
	r.prop("folded_stack_table", 6.6, 7.0)
	r.prop("display_table", 6.6, 4.5); r.prop("clothes_rack", 6.6, -3.2, 0.0)
	_hang(r, BR + "oldgravy/dept_kids.png", 6.6, 0.0, 2.45, 1.2, 0.3, H)
	# ---- SHOES (back right): the shoe wall on the partition, benches, boots on the right wall
	for sw: float in [10.0, 11.3, 12.6, 13.9, 15.2]: r.prop("shoe_wall", sw, PZ + 0.24, 0.0)
	r.prop("shoe_bench", 11.5, -2.8, 0.0); r.prop("shoe_bench", 14.0, -2.8, 0.0)
	r.prop("foot_measure_stool", 12.7, -2.0); r.prop("foot_measure_stool", 15.2, -2.0)
	r.prop("boot_display_wall", X1 - 0.17, 1.0, -90.0); r.prop("boot_display_wall", X1 - 0.17, 2.5, -90.0)
	_hang(r, BR + "oldgravy/dept_shoes.png", 12.6, -1.6, 2.45, 1.2, 0.3, H)
	r.plate(BR + "oldgravy/poster_sale.png", Vector3(8.2, F + 1.5, PZ + 0.07), Vector3(0, 0, 1), 0.6, 0.84)
	r.prop("potted_plant", 14.0, ZF - 0.4); r.prop("indoor_bin", 16.9, 4.4)
	r.prop("potted_plant", X0 + 0.35, -4.5); r.prop("potted_plant", -7.4, ZF - 0.4); r.prop("potted_plant", 8.3, ZF - 0.4)
	r.prop("shopping_basket_stack", 17.2, 10.9); r.prop("indoor_bin", -6.3, -4.6)
	# ---- the stock room: rails of new stock, cabinets, the manager's desk by the back door
	for gx: float in [-14.0, -11.0, -8.0, -2.0, 0.0, 3.0, 6.0]:
		r.prop("garment_rail", gx, -8.0, 0.0); r.prop("garment_rail", gx, -9.6, 0.0)
	for cx2: float in [-16.0, 9.0, 10.0, 11.0]: r.prop("storage_cabinet", cx2, ZB + 0.26, 0.0)
	r.prop("office_desk", 9.0, -7.0, 180.0); r.prop("office_chair", 9.0, -7.75, 0.0)
	# ---- light
	for lp: Vector2 in [Vector2(-13.0, 6.0), Vector2(-13.0, 0.0), Vector2(-4.5, 6.0), Vector2(-4.5, 0.0), Vector2(4.5, 3.0), Vector2(11.5, 6.0), Vector2(12.5, -2.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.95), 1.0, 7.0, true)
	r.pendant(-6.0, -8.5, H, 0.0, Color(1.0, 0.98, 0.95), 0.8, 7.0, true)
	r.pendant(6.0, -8.5, H, 0.0, Color(1.0, 0.98, 0.95), 0.8, 7.0, true)
	_daylight(r, -4.5, F + 1.7, ZF - 1.0, 0.5, 6.0)
	_daylight(r, 13.0, F + 1.7, ZF - 1.0, 0.5, 6.0)
	_wear(r, F, [[15.4, 8.5, 1.6, 6.0], [11.0, 5.0, 6.0, 1.2], [3.0, 3.0, 2.0, 12.0], [-10.0, 3.0, 2.0, 12.0], [-6.0, -3.5, 22.0, 1.2]])
	# ---- outside: a sign over each run of windows above the awning
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.0, 0.14, 0.32))
	for sb: Vector2 in [Vector2(-13.35, 7.3), Vector2(-4.5, 7.3), Vector2(4.5, 7.3), Vector2(12.95, 7.3)]:
		r.box("sign_box", Vector3(sb.x, 3.66, 12.06), Vector3(sb.y, 0.5, 0.12))
		r.plate(BR + "oldgravy/band_front.png", Vector3(sb.x, 3.66, 12.125), Vector3(0, 0, 1), sb.y - 0.1, 0.46, true)
	var fronts := [["f1", "z", 11.88, ZF, -17.1, -9.6, 0.55, 2.75, 4], ["f2", "z", 11.88, ZF, -8.4, -0.6, 0.55, 2.75, 4],
		["f3", "z", 11.88, ZF, 0.6, 8.4, 0.55, 2.75, 4], ["f4", "z", 11.88, ZF, 9.6, 12.8, 0.55, 2.75, 2], ["side", "x", 17.88, X1, 3.5, 10.5, 0.55, 2.75, 4]]
	_storefronts(r, "og_cc_b2", fronts, BR + "oldgravy/window.png", 1.7, 1.0, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "clothes", "name": "Old Gravy", "chain": "oldgravy"})
	r.save("og_cc_b2")
	root.free()

## ===================================================================================================== PLANET FITLESS
## University, n_un_se: civic/civ_rec_center (the campus Rec Center), the ground floor: 23.4 x 13.25 m, 3.4 m high (the
## floor 0.3 up). Front: the civic door in the middle, two windows each side; windows down both sides and on the back;
## the back door into the locker room.
## From the door: the front desk on the right (MEMBERSHIP, free pizza on Mondays); CARDIO on the left - a row of
## treadmills facing the front windows, rowers behind them; WEIGHTS on the right - dumbbells under the side windows,
## benches; STRETCH at the back on mats under GYM WORDS (lift! push! pull! ...); the locker rooms behind the back left
## partition; the drinks machine and water at the back.
func _planet_fitless() -> void:
	var s := _start("pf_un_se", 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["civic/civ_rec_center"]
	var X0 := -11.7; var X1 := 11.7; var ZB := -6.7; var ZF := 6.55; var F := 0.32; var H := 3.7; var LX := -7.0; var LZ := -2.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Carpet012", "Tiles143", Color(0.96, 0.95, 0.97))
	r.mat("floor", "Carpet012", 1.5, Color(0.3, 0.3, 0.34))
	r.mat("lfloor", "Tiles143", 1.0, Color(0.85, 0.85, 0.88))
	r.mat("wall_purple", "PaintedPlaster017", 2.0, Color(0.36, 0.18, 0.57))
	r.plain("stripe", Color(1.0, 0.82, 0.0), 0.6)
	r.plain("mat_rubber", Color(0.25, 0.12, 0.4), 0.9)
	r.plain("mirror", Color(0.75, 0.8, 0.85), 0.05)
	# the back wall purple, a yellow stripe round the gym
	# (30 Nov, R11 "wall built on a window ... game wide"): it covered the back wall's three windows: split round them
	for ps2: Array in [[LX, -3.58], [-2.18, 2.18], [3.58, 7.94], [9.34, X1]]:
		r.box("wall_purple", Vector3((float(ps2[0]) + float(ps2[1])) * 0.5, (F + H) * 0.5, ZB + 0.012), Vector3(float(ps2[1]) - float(ps2[0]), H - F, 0.02))
	for sw: Array in [["z", ZF - 0.012, X0, -0.95], ["z", ZF - 0.012, 0.95, X1], ["x", X1 - 0.012, ZB, ZF], ["x", X0 + 0.012, LZ, ZF]]:      # (clear of the door)
		if sw[0] == "z": r.box("stripe", Vector3((float(sw[2]) + float(sw[3])) * 0.5, F + 0.95, float(sw[1])), Vector3(float(sw[3]) - float(sw[2]), 0.12, 0.02))
		else: r.box("stripe", Vector3(float(sw[1]), F + 0.95, (float(sw[2]) + float(sw[3])) * 0.5), Vector3(0.02, 0.12, float(sw[3]) - float(sw[2])))
	# ---- the locker rooms (back left): purple partitions, the doorway, benches, lockers, a mirror
	r.flat("lfloor", X0, ZB, LX, LZ, F + 0.002)
	_wall_z(r, "wall_purple", LZ, [[X0, LX, F, H]])
	_wall_x(r, "wall_purple", LX, [[ZB, -3.3, F, H], [-2.4, LZ, F, H], [-3.3, -2.4, 2.2, H]])
	_hang(r, BR + "planetfitless/lockers.png", LX + 0.75, -2.85, 2.6, 1.2, 0.3, H, false)
	r.prop("storage_cabinet", X0 + 0.26, -6.2, 90.0); r.prop("storage_cabinet", -10.6, ZB + 0.26, 0.0); r.prop("storage_cabinet", -7.75, ZB + 0.26, 0.0)      # (clear of the window and the back door)
	# (30 Nov, R11 "prop in front of staff door"): the last locker stood in the doorway's way (x -7.9 ..): the row 0.2 m along
	r.prop("storage_cabinet", -10.2, LZ - 0.32, 180.0); r.prop("storage_cabinet", -9.3, LZ - 0.32, 180.0); r.prop("storage_cabinet", -8.4, LZ - 0.32, 180.0)
	r.prop("indoor_bin", -11.35, -2.4)
	r.prop("waiting_bench", -9.3, -4.2, 0.0)
	r.prop("mirror_rect", LX - 0.1, -5.6, -90.0, 0.8)
	# ---- the front desk (right of the door): the counter faces the door path, the clerk behind it
	r.prop("shop_counter", 3.0, 3.7, -90.0); r.prop("shop_counter", 3.0, 5.52, -90.0)
	r.plate(BR + "planetfitless/counter_front.png", Vector3(2.655, F + 0.5, 3.7), Vector3(-1, 0, 0), 1.82, 0.95)
	r.plate(BR + "planetfitless/counter_front.png", Vector3(2.655, F + 0.5, 5.52), Vector3(-1, 0, 0), 1.82, 0.95)
	r.prop("cash_register", 3.05, 4.2, 90.0, 0.964)
	r.prop("office_chair", 3.9, 4.4, -90.0)
	_hang(r, BR + "planetfitless/front_desk.png", 2.6, 4.6, 2.7, 1.2, 0.3, H, false)
	r.plate(BR + "planetfitless/prices.png", Vector3(6.2, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(BR + "planetfitless/notice_pizza.png", Vector3(2.6, F + 2.0, 2.73), Vector3(0, 0, -1), 0.6, 0.3)
	r.plate(BR + "planetfitless/logo.png", Vector3(X1 - 0.02, F + 2.4, 5.6), Vector3(-1, 0, 0), 0.8, 0.8)
	r.prop("potted_plant", -1.5, ZF - 0.3); r.prop("potted_plant", 1.5, ZF - 0.3); r.prop("potted_plant", X1 - 0.3, ZF - 0.3)
	# ---- CARDIO: treadmills facing the front windows, rowers behind them
	for tx: float in [-10.6, -9.4, -8.2, -7.0, -5.8, -4.6, -3.4]: r.prop("treadmill", tx, 4.8, 90.0)
	for rx: float in [-10.4, -9.4, -8.4, -7.4, -6.4, -5.4, -4.4]: r.prop("rowing_machine", rx, 1.4, -90.0)
	_hang(r, BR + "planetfitless/zone_cardio.png", -7.6, 3.1, 2.7, 1.2, 0.3, H)
	r.plate(BR + "planetfitless/notice_wipe.png", Vector3(X0 + 0.02, F + 1.9, 2.2), Vector3(1, 0, 0), 0.6, 0.3)
	# ---- WEIGHTS: dumbbells under the right windows, benches, mirrors on the back wall, the rules
	r.prop("dumbbell_rack", X1 - 0.33, 2.2, -90.0); r.prop("dumbbell_rack", X1 - 0.33, -2.2, -90.0)
	for bz: float in [-2.4, 0.0, 2.4]: r.prop("weight_bench", 8.6, bz, 90.0)
	r.prop("weight_bench", 6.4, -1.2, 90.0); r.prop("weight_bench", 6.4, 1.2, 90.0)
	r.prop("waiting_bench", X0 + 0.28, -1.0, 90.0)
	_hang(r, BR + "planetfitless/zone_weights.png", 8.6, 0.0, 2.7, 1.2, 0.3, H, false)
	r.plate(BR + "planetfitless/notice_rack.png", Vector3(X1 - 0.02, F + 1.9, 2.2), Vector3(-1, 0, 0), 0.6, 0.3)
	r.plate(BR + "planetfitless/notice_grunt.png", Vector3(X1 - 0.02, F + 1.9, -2.2), Vector3(-1, 0, 0), 0.6, 0.3)
	for mx: float in [5.8, 7.0]: r.box("mirror", Vector3(mx, F + 1.6, ZB + 0.03), Vector3(1.1, 2.0, 0.02))
	# ---- STRETCH: mats on the floor at the back, GYM WORDS over them
	for mtx: float in [-5.4, -3.9, -2.4, -0.9]: r.box("mat_rubber", Vector3(mtx, F + 0.006, -4.6), Vector3(0.65, 0.012, 1.8))
	r.plate(BR + "planetfitless/words.png", Vector3(0.0, F + 1.9, ZB + 0.03), Vector3(0, 0, 1), 2.0, 1.0)
	_hang(r, BR + "planetfitless/zone_stretch.png", -3.2, -3.2, 2.7, 1.2, 0.3, H)
	# ---- drinks at the back right
	r.prop("vending_soda", 5.0, ZB + 0.72, 0.0)
	r.prop("water_cooler", 6.4, -2.6, 0.0)
	r.prop("indoor_bin", 4.1, ZB + 0.25)
	# ---- light: panels over each zone, one in the lockers
	for lp: Vector2 in [Vector2(-7.6, 4.0), Vector2(-7.6, 0.8), Vector2(-2.0, 2.0), Vector2(-3.0, -4.0), Vector2(4.0, 4.0), Vector2(8.0, 0.0), Vector2(5.0, -4.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.96), 1.0, 6.5, true)
	r.pendant(-9.3, -4.3, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 4.5, true)
	_wear(r, F, [[0.0, 4.0, 1.4, 4.0], [-7.6, 4.8, 7.0, 2.0], [8.6, 0.0, 2.0, 6.0], [-3.2, -4.6, 5.0, 2.0]])
	# ---- outside: the brand over the old board front and back, a long sign each side of the porch
	r.board_art(c, "front", 0.0, BR + "planetfitless/band_front.png")
	r.board_art(c, "back", 0.0, BR + "planetfitless/band_front.png")
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.3, 0.14, 0.48))
	for sx: float in [-5.0, 5.0]:
		r.box("sign_box", Vector3(sx, 4.27, 7.06), Vector3(5.4, 0.56, 0.12))
		r.plate(BR + "planetfitless/band_side.png", Vector3(sx, 4.27, 7.125), Vector3(0, 0, 1), 5.3, 0.53, true)
	var fronts := [["w1", "z", 6.9, ZF, -9.0, -7.6, 1.2, 3.2, 1], ["w2", "z", 6.9, ZF, -4.8, -3.4, 1.2, 3.2, 1],
		["w3", "z", 6.9, ZF, 3.4, 4.8, 1.2, 3.2, 1], ["w4", "z", 6.9, ZF, 7.6, 9.0, 1.2, 3.2, 1]]
	_storefronts(r, "pf_un_se", fronts, "", 0.0, 0.0)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "gym", "name": "Planet Fitless", "chain": "planetfitless"})
	r.save("pf_un_se")
	root.free()

## ================================================================================================= CROWNADO PUBLIC LIBRARY
## The civic square, v_ne: civic/civ_library, one tall room 23.4 x 15.25 m, 4.9 m high (the floor 0.3 up). Front: the
## civic door in the middle, three windows each side; windows down both sides and on the back; a back door.
## A learning place (KEEP_LIST A2). From the door: the desk on the right under ASK HERE (ASK A LIBRARIAN: "I'd like a
## library card"), new books and the local-history case on the left; the stacks (FICTION) in three rows behind them;
## the children's tables in the front-left windows (STORY TIME); the reading room and the study desks on the right, LEARN
## ENGLISH with the lesson pages on the right wall; the computers on the back wall under the WORD OF THE DAY and the
## WORD WALL; the newspaper corner in the front-right windows. (After the 17 Nov plan, rooms_civic_apt.gd _library.)
func _library() -> void:
	var s := _start("lb_v_ne", 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["civic/civ_library"]
	var X0 := -11.7; var X1 := 11.7; var ZB := -7.62; var ZF := 7.45; var F := 0.32; var H := 4.9
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Carpet012", "Carpet012", Color(0.97, 0.94, 0.86))
	r.mat("floor", "Carpet012", 2.0, Color(0.5, 0.6, 0.52))
	r.mat("wains", "Wood058", 1.0, Color(0.58, 0.44, 0.3))
	r.plain("pendant_shade", Color(0.12, 0.3, 0.2), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	r.box("wains", Vector3(0, F + 0.45, ZB + 0.015), Vector3(X1 - X0, 0.9, 0.03))
	# ---- the desk: two counters in green, the staff, the reserve shelf and the files behind; ASK HERE
	r.prop("shop_counter", 2.9, 3.6); r.prop("shop_counter", 4.72, 3.6)
	for dx: float in [2.9, 4.72]: r.plate(BR + "library/counter_front.png", Vector3(dx, F + 0.5, 3.945), Vector3(0, 0, 1), 1.82, 0.95)
	r.prop("cash_register", 2.6, 3.55, 180.0, 0.964)
	r.prop("office_chair", 4.5, 2.75, 0.0)      # (the clerk stands at the till: CityShops)
	r.prop("bookcase", 3.8, 1.75, 0.0); r.prop("filing_cabinet", X1 - 0.34, 4.4, -90.0)      # (on the right wall, by the desk)
	_hang(r, BR + "library/sec_ask.png", 3.8, 4.3, 3.7, 1.2, 0.3, H)
	_hang(r, BR + "library/ask.png", 3.8, 4.45, 2.55, 1.2, 0.8, H)
	r.prop("indoor_bin", 6.0, 3.6)
	# ---- by the door: leaflets, new books, the local-history case, staff picks
	r.prop("brochure_rack", -1.7, 7.0, 180.0); r.prop("brochure_rack", 1.7, 7.0, 180.0)
	r.prop("card_spinner", 1.7, 5.0)
	r.prop("display_table", -2.6, 4.6, 90.0)
	r.prop("glass_display_case", -2.6, 2.4, 90.0)
	r.prop("display_table", -2.6, 0.4, 90.0)
	_hang(r, BR + "library/sec_history.png", -2.6, 2.4, 3.2, 1.2, 0.3, H, false)
	r.plate(BR + "library/hours.png", Vector3(-1.8, F + 2.2, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	# ---- the stacks: three double-sided rows front to back
	for rx: float in [-9.6, -7.0, -4.4]:
		for i in 7:
			var z := -5.5 + i * 1.02
			r.prop("bookcase", rx - 0.18, z, -90.0); r.prop("bookcase", rx + 0.18, z, 90.0)
	_hang(r, BR + "library/sec_fiction.png", -8.3, -2.4, 3.2, 1.2, 0.3, H, false)
	_hang(r, BR + "library/sec_nonfiction.png", -5.7, -2.4, 3.2, 1.2, 0.3, H, false)
	# wall cases between the windows
	for z2: float in [-4.0, -2.95, -1.9, 1.25, 2.3, 3.35, -6.9]: r.prop("bookcase", X0 + 0.18, z2, 90.0)
	for x2: float in [-7.8, -6.8, -5.8, -4.8]: r.prop("bookcase", x2, ZB + 0.18, 0.0)
	for z3: float in [1.6, 2.6, 3.6, -2.0, -3.0]: r.prop("bookcase", X1 - 0.18, z3, -90.0)
	r.plate(BR + "library/notice_quiet.png", Vector3(-6.3, F + 2.7, ZB + 0.02), Vector3(0, 0, 1), 0.8, 0.4)
	# ---- LEARN ENGLISH: the cases on the right wall, the lesson pages over them
	_hang(r, BR + "library/sec_learn.png", X1 - 0.7, 2.6, 3.2, 1.2, 0.3, H, false)
	r.plate(BR + "library/notice_lessons.png", Vector3(X1 - 0.02, F + 2.75, 2.6), Vector3(-1, 0, 0), 1.0, 0.5)
	# ---- the children's tables in the front-left windows, STORY TIME
	for tx: float in [-9.0, -6.0]:
		r.prop("restaurant_table", tx, 5.2)
		for cx: float in [-0.32, 0.32]:
			r.prop("side_chair", tx + cx, 4.55, 0.0); r.prop("side_chair", tx + cx, 5.85, 180.0)
	_hang(r, BR + "library/sec_children.png", -7.5, 5.2, 3.2, 1.2, 0.3, H)
	r.plate(BR + "library/notice_story.png", Vector3(-4.8, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 0.8, 0.4)
	# ---- the reading room: two long tables; study desks under the right windows
	for tz: float in [-1.6, -4.6]:
		for tx2: float in [6.0, 7.2]: r.prop("restaurant_table", tx2, tz)
		for cx2: float in [5.7, 6.6, 7.5]:
			r.prop("side_chair", cx2, tz - 0.65, 0.0); r.prop("side_chair", cx2, tz + 0.65, 180.0)
	_hang(r, BR + "library/sec_reading.png", 6.6, -3.1, 3.2, 1.2, 0.3, H)
	for wz: float in [0.0, -5.4]:
		r.prop("office_desk", X1 - 0.42, wz, -90.0); r.prop("office_chair", X1 - 1.05, wz, 90.0)
	# ---- the computers on the back wall; the word of the day and the word wall between the back windows
	for dx2: float in [4.6, 6.2, 10.6]:
		r.prop("office_desk", dx2, ZB + 0.42, 0.0); r.prop("office_chair", dx2, ZB + 1.05, 180.0)
	_hang(r, BR + "library/sec_computers.png", 6.2, -6.2, 3.2, 1.2, 0.3, H)
	r.plate(BR + "library/word_of_day.png", Vector3(0.0, F + 1.85, ZB + 0.02), Vector3(0, 0, 1), 1.6, 0.93)
	r.plate(BR + "library/word_wall.png", Vector3(0.0, F + 3.4, ZB + 0.02), Vector3(0, 0, 1), 3.6, 1.58)
	# ---- the newspaper corner
	r.prop("waiting_bench", 7.6, 7.12, 180.0); r.prop("display_table", 7.6, 6.0, 0.0)
	r.prop("side_chair", 6.5, 6.0, 90.0); r.prop("side_chair", 8.7, 6.0, -90.0)
	_hang(r, BR + "library/sec_news.png", 7.6, 5.2, 3.2, 1.2, 0.3, H)
	r.prop("magazine_rack", 10.3, ZF - 0.22, 180.0)
	# ---- art, plants, bins
	r.prop("gallery_frame", 4.8, ZF - 0.04, 180.0, 1.6)
	r.plate(BR + "library/logo.png", Vector3(-1.8, F + 3.6, ZF - 0.02), Vector3(0, 0, -1), 0.8, 0.8)
	r.prop("potted_plant", -11.3, 7.05); r.prop("potted_plant", 11.25, 7.0); r.prop("potted_plant", -1.6, 5.4)
	r.prop("potted_plant", 7.5, -7.25); r.prop("potted_plant", -3.4, -7.15)
	r.prop("indoor_bin", 2.25, ZF - 0.25); r.prop("indoor_bin", 9.4, -6.9); r.prop("indoor_bin", -5.0, 6.9)
	# ---- light: warm pendants over the tables, panels over the stacks and the desk
	for lp: Vector2 in [Vector2(-7.5, 5.2), Vector2(6.6, -1.6), Vector2(6.6, -4.6), Vector2(7.6, 6.0)]:
		r.pendant(lp.x, lp.y, H, 1.4, Color(1.0, 0.85, 0.62), 1.2, 6.0)
	for pp: Vector2 in [Vector2(-7.0, -3.5), Vector2(-7.0, 1.0), Vector2(0.0, -4.0), Vector2(3.8, 2.6), Vector2(0.0, 2.0)]:
		r.pendant(pp.x, pp.y, H, 0.0, Color(1.0, 0.96, 0.88), 1.2, 7.0, true)
	_daylight(r, -5.0, F + 1.9, 6.6, 0.5, 6.0); _daylight(r, 6.0, F + 1.9, 6.6, 0.5, 6.0)
	_wear(r, F, [[0, 5.5, 1.6, 3.0], [0, 2.0, 1.4, 3.0], [3.8, 4.5, 3.0, 1.0], [-8.3, -1.6, 1.2, 6.0], [-5.7, -1.6, 1.2, 6.0], [6.6, -3.1, 3.0, 1.0], [7.6, 6.6, 1.6, 0.8]])
	# ---- outside: the library's name over the door under the porch; the room's pictures in the front windows
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.1, 0.3, 0.18))
	r.box("sign_box", Vector3(0.0, 3.47, 8.06), Vector3(5.2, 0.44, 0.12))
	r.plate(BR + "library/band_front.png", Vector3(0.0, 3.47, 8.125), Vector3(0, 0, 1), 5.1, 0.4, true)
	var fronts := []
	for wx: float in [-9.0, -6.2, -3.4, 3.4, 6.2, 9.0]: fronts.append(["w%d" % fronts.size(), "z", 7.9, ZF, wx - 0.7, wx + 0.7, 1.2, 3.2, 1])
	_storefronts(r, "lb_v_ne", fronts, "", 0.0, 0.0)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "library", "name": "Crownado Public Library", "chain": "library"})
	r.save("lb_v_ne")
	root.free()

## ===================================================================================================== ENGLISH CLUB
## Glorietta hill, n_apt_b2_bw: civic/civ_community_center (the Glorietta Hill community room), a hall 23.4 x 13.25 m,
## 4.4 m high (the floor 0.3 up). Front: the door under the porch, three windows each side; windows round the hall.
## A learning place (KEEP_LIST A3), on club night. From the door: HELLO my name is and the stickers on the right, the
## club's week and the conversation starters on the front wall; eight tables with a TALK ABOUT card on each; tea and
## coffee on the left wall, the book swap on the right; the stage at the back right with TODAY: AT THE DOCTOR on the
## board and the club's banner over it; the pool table; the kitchen behind its hatch at the back left.
func _english_club() -> void:
	var s := _start("ec_apt_b2", 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["civic/civ_community_center"]
	var X0 := -11.7; var X1 := 11.7; var ZB := -6.7; var ZF := 6.55; var F := 0.32; var H := 4.4; var KX := -6.5; var KZ := -3.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "Tiles143", Color(0.98, 0.95, 0.88))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.9, 0.78, 0.6))
	r.mat("kfloor", "Tiles143", 1.0, Color(0.9, 0.9, 0.9))
	r.mat("wall_blue", "PaintedPlaster017", 2.0, Color(0.2, 0.45, 0.72))
	r.mat("wains", "Wood058", 1.0, Color(0.55, 0.4, 0.26))
	r.plain("board_frame", Color(0.55, 0.57, 0.6), 0.4)
	r.plain("pendant_shade", Color(0.95, 0.55, 0.16), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	r.flat("kfloor", X0, ZB, KX, KZ, F + 0.002)
	for wz: Array in [[X0, 1.0, KZ, ZF], [X1, -1.0, ZB, ZF]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.5, (float(wz[2]) + float(wz[3])) * 0.5), Vector3(0.03, 1.0, float(wz[3]) - float(wz[2])))
	# ---- the kitchen: blue walls, a serving hatch with its shelf, the door at the partition's end
	_wall_z(r, "wall_blue", KZ, [[X0, -9.5, F, H], [-8.3, KX, F, H], [-9.5, -8.3, F, 1.0], [-9.5, -8.3, 2.1, H]])
	r.box("wains", Vector3(-8.9, F + 1.02, KZ), Vector3(1.3, 0.05, 0.45))
	_wall_x(r, "wall_blue", KX, [[ZB, -4.9, F, H], [-4.0, KZ, F, H], [-4.9, -4.0, 2.2, H]])
	r.plate(BR + "englishclub/notice_kitchen.png", Vector3(KX + 0.07, F + 2.45, -4.45), Vector3(1, 0, 0), 0.5, 0.25)
	r.prop("drinks_fridge", X0 + 0.4, -5.6, 90.0)
	r.prop("storage_cabinet", -10.6, ZB + 0.26, 0.0); r.prop("storage_cabinet", -7.6, ZB + 0.26, 0.0)
	r.prop("display_table", -9.0, -4.4, 0.0)
	r.plate(BR + "englishclub/notice_tea.png", Vector3(-8.9, F + 2.3, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# ---- the conversation tables, a TALK ABOUT card standing on each
	var k := 0
	for tz: float in [3.4, 0.3]:
		for tx: float in [-6.5, -2.6, 2.6, 6.5]:
			r.prop("folding_table_chairs", tx, tz, 0.0)
			r.plate(BR + "englishclub/topic_%d.png" % (k % 6), Vector3(tx + 0.3, F + 0.86, tz), Vector3(0, 0, 1), 0.3, 0.15, false, true)
			k += 1
	# ---- the welcome table, HELLO my name is, the week, the conversation starters, the notice board
	r.prop("display_table", 2.3, 5.75, 0.0)
	r.plate(BR + "englishclub/notice_hello.png", Vector3(1.85, F + 1.9, ZF - 0.02), Vector3(0, 0, -1), 0.8, 0.4)
	r.plate(BR + "englishclub/schedule.png", Vector3(-4.8, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(BR + "englishclub/starters.png", Vector3(4.8, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.prop("noticeboard_wall", -1.85, ZF - 0.06, 180.0, 1.0)
	# ---- tea and coffee on the left wall, spare chairs; the book swap on the right wall
	r.prop("display_table", X0 + 0.4, 2.2, 90.0)
	r.plate(BR + "englishclub/notice_tea.png", Vector3(X0 + 0.02, F + 1.9, 2.2), Vector3(1, 0, 0), 0.6, 0.3)
	r.prop("water_cooler", X0 + 0.25, 3.2, 90.0)
	for cz: float in [-1.0, -1.6, -2.2]: r.prop("side_chair", X0 + 0.3, cz, 90.0)
	r.prop("bookcase", X1 - 0.18, 1.5, -90.0); r.prop("bookcase", X1 - 0.18, 2.5, -90.0)
	r.plate(BR + "englishclub/notice_books.png", Vector3(X1 - 0.02, F + 2.55, 2.0), Vector3(-1, 0, 0), 0.8, 0.4)
	# ---- the stage at the back right: today's topic on a board behind it, the banner over it; the pool table
	r.prop("stage_platform", 6.0, ZB + 1.6, 0.0)
	r.box("board_frame", Vector3(5.75, F + 2.4, ZB + 0.02), Vector3(2.5, 1.3, 0.03))
	r.plate(BR + "englishclub/today.png", Vector3(5.75, F + 2.4, ZB + 0.045), Vector3(0, 0, 1), 2.4, 1.2)
	r.plate(BR + "englishclub/banner.png", Vector3(5.75, F + 3.55, ZB + 0.02), Vector3(0, 0, 1), 4.0, 0.6)
	r.prop("pool_table", -2.0, -4.6, 90.0)
	r.prop("waiting_bench", 0.6, ZB + 0.3, 0.0); r.prop("side_chair", -4.4, -5.9, 0.0)
	for sc: float in [3.4, 4.6, 5.8, 7.0, 8.2]: r.prop("side_chair", sc, -2.7, 180.0)      # (the audience for the stage)
	r.prop("lectern", 9.6, -2.9, 180.0)
	r.prop("magazine_rack", X1 - 0.2, -1.6, -90.0); r.prop("lounge_chair", X1 - 0.8, -2.8, -90.0)
	r.prop("potted_plant", -5.6, ZF - 0.3); r.prop("potted_plant", 5.6, ZF - 0.3)
	r.prop("clock_wall_sunburst", -0.2, ZB + 0.08, 0.0, 3.0)
	r.prop("potted_plant", X1 - 0.3, ZF - 0.3); r.prop("potted_plant", X0 + 0.3, ZF - 0.3)
	r.prop("indoor_bin", 1.9, ZB + 0.25); r.prop("indoor_bin", X0 + 0.25, 4.7)
	# ---- light: warm pendants over the tables, panels over the stage and in the kitchen
	for lp: Vector2 in [Vector2(-6.5, 1.85), Vector2(-2.6, 1.85), Vector2(2.6, 1.85), Vector2(6.5, 1.85)]:
		r.pendant(lp.x, lp.y, H, 1.2, Color(1.0, 0.84, 0.6), 1.2, 6.0)
	r.pendant(6.0, -4.0, H, 0.0, Color(1.0, 0.97, 0.9), 1.0, 6.0, true)
	r.pendant(-2.0, -4.6, H, 0.9, Color(1.0, 0.9, 0.7), 0.9, 5.0)
	r.pendant(-9.0, -4.8, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 4.5, true)
	_daylight(r, 0.0, F + 1.9, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 3.5, 1.6, 6.0], [-4.6, 1.85, 6.0, 1.2], [4.6, 1.85, 6.0, 1.2], [X0 + 1.0, 2.2, 1.0, 1.6]])
	# ---- outside: TONIGHT posters either side of the porch
	for px: float in [-4.8, 4.8]: r.plate(BR + "englishclub/poster_tonight.png", Vector3(px, 2.2, 7.02), Vector3(0, 0, 1), 1.4, 0.82, true)
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "community", "name": "Crownado English Club", "chain": "englishclub",
		# (29 Nov) no till: the host behind the welcome table (HELLO my name is), the newcomer in front of it
		"staff": [2.3, 6.2, PI], "queue": [2.3, 4.95, 0.0]})
	r.save("ec_apt_b2")
	root.free()

## ================================================================================================ CROWNADO DRIVING SCHOOL
## Strand / Adela, m_gr_ad5ne: commercial/com_orange_row, its left bay (the old Strand Auto Parts), next to Iffy Lube:
## inside 11.6 x 13.25 m, 3.5 m high. Front: the door (x -4.08; the second door at x -1.92 stays shut), a storefront
## either side; two windows on the left; back: two doors (shut) and two small windows.
## A learning place (KEEP_LIST A4). From the door: RECEPTION on the right (LESSONS and the prices behind it), waiting
## chairs in the left window, PASS RATE 98%*; through the partition the classroom: sixteen chairs facing the whiteboard
## on the left wall, ROAD SIGNS and ROAD RULES beside it, the teacher's desk; the theory test computers on the right wall.
func _driving_school() -> void:
	var s := _start("ds_ad5ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = _shut_doors("commercial/com_orange_row", [-1.92])
	var X0 := -8.7; var X1 := 2.94; var ZB := -6.7; var ZF := 6.35; var F := 0.02; var H := 3.5; var PZ := 1.2      # (ZF: the door's plane is 6.55)
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "Tiles141", "Carpet012", Color(0.97, 0.97, 0.96), {"front": true, "back": true, "left": true, "right": false})
	r.mat("bfloor", "Carpet012", 1.5, Color(0.42, 0.45, 0.5))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.75, 0.16, 0.16))
	r.plain("stripe", Color(1.0, 0.76, 0.03), 0.6)
	# the partition (red), the classroom's doorway in line with the entrance
	_wall_z(r, "wall_red", PZ, [[X0, -4.5, F, H], [-3.6, X1, F, H], [-4.5, -3.6, 2.2, H]])
	_hang(r, BR + "drivingschool/classroom.png", -4.05, PZ + 0.6, 2.55, 1.0, 0.25, H)
	# ---- reception: the counter faces the shop, the clerk between it and the party wall; LESSONS behind
	r.prop("shop_counter", 1.6, 3.2, -90.0)
	r.plate(BR + "drivingschool/counter_front.png", Vector3(1.255, F + 0.5, 3.2), Vector3(-1, 0, 0), 1.82, 0.95)
	r.prop("cash_register", 1.65, 2.75, 90.0, 0.964)
	r.prop("office_chair", 2.35, 3.4, -90.0)
	r.plate(BR + "drivingschool/prices.png", Vector3(X1 - 0.02, F + 1.85, 3.2), Vector3(-1, 0, 0), 1.2, 0.8)
	_hang(r, BR + "drivingschool/reception.png", 0.9, 3.2, 2.45, 1.0, 0.25, H, false)
	# ---- waiting: chairs in the left window, leaflets, the notices on the partition
	for wx: float in [-8.0, -7.4, -6.8, -6.2]: r.prop("side_chair", wx, ZF - 0.4, 180.0)
	r.prop("brochure_rack", X0 + 0.22, 3.5, 90.0)
	r.plate(BR + "drivingschool/notice_pass.png", Vector3(-6.6, F + 1.75, PZ + 0.07), Vector3(0, 0, 1), 0.8, 0.4)
	r.plate(BR + "drivingschool/notice_book.png", Vector3(-1.6, F + 1.75, PZ + 0.07), Vector3(0, 0, 1), 0.8, 0.4)
	r.prop("potted_plant", -0.6, ZF - 0.3); r.prop("indoor_bin", -0.3, PZ + 0.3)      # (30 Nov, R11 "prop in front of a door": the plant was at x -2.4, before the shut second door)
	# ---- the classroom: the whiteboard on the left wall, the signs and the rules beside it, sixteen chairs facing it,
	# the teacher's desk (she faces the class)
	r.prop("whiteboard_wall", X0 + 0.07, -2.2, 90.0, 0.85)
	r.plate(BR + "drivingschool/road_signs.png", Vector3(X0 + 0.02, F + 1.6, 0.2), Vector3(1, 0, 0), 1.6, 0.8)
	r.plate(BR + "drivingschool/rules.png", Vector3(X0 + 0.02, F + 1.6, -5.9), Vector3(1, 0, 0), 1.0, 0.67)
	for cx: float in [-6.6, -5.5, -3.9, -2.8]:      # (an aisle up the middle)
		for cz: float in [-0.4, -1.6, -2.8, -4.0]: r.prop("tablet_arm_chair", cx, cz, -90.0)
	r.prop("office_desk", -7.6, -4.4, -90.0); r.prop("office_chair", -8.25, -4.4, 90.0)
	# ---- the theory test: computers on the party wall, THEORY TEST, quiet please
	for dz: float in [-1.0, -2.8, -4.6]:
		r.prop("office_desk", X1 - 0.4, dz, -90.0); r.prop("office_chair", 1.85, dz, 90.0)
	_hang(r, BR + "drivingschool/theory.png", 1.3, -2.8, 2.55, 1.0, 0.25, H, false)
	r.plate(BR + "drivingschool/notice_quiet.png", Vector3(X1 - 0.02, F + 1.9, -3.7), Vector3(-1, 0, 0), 0.6, 0.3)
	r.prop("storage_cabinet", -4.2, ZB + 0.26, 0.0)
	r.prop("indoor_bin", 0.3, ZB + 0.25)
	r.goods("cone_18in", Transform3D(Basis(), Vector3(-7.9, F, 0.6))); r.goods("cone_18in", Transform3D(Basis(), Vector3(-0.4, F, 5.9)))
	# ---- light
	for lp: Vector2 in [Vector2(-5.0, -1.9), Vector2(-5.0, -4.6), Vector2(1.3, -2.8), Vector2(-6.5, 4.6), Vector2(0.6, 3.6)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.95), 0.9, 5.5, true)
	_daylight(r, -6.95, F + 1.7, ZF - 0.8, 0.5, 5.0); _daylight(r, 1.0, F + 1.7, ZF - 0.8, 0.4, 5.0)
	_wear(r, F, [[-4.1, 3.9, 1.2, 5.0], [-4.85, -1.9, 5.0, 4.0], [1.0, 3.2, 1.0, 2.0]])
	# ---- outside: the school's name on both of the bay's boards, the window decals and pictures
	r.board_art(c, "front", -6.0, BR + "drivingschool/band_front.png")
	r.board_art(c, "front", 0.0, BR + "drivingschool/band_side.png")
	var fronts := [["w1", "z", 6.88, ZF, -8.565, -5.335, 0.55, 2.75, 2], ["w2", "z", 6.88, ZF, -0.675, 2.715, 0.55, 2.75, 2]]
	_storefronts(r, "ds_ad5ne", fronts, BR + "drivingschool/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "driving_school", "name": "Crownado Driving School", "chain": "drivingschool"})
	r.save("ds_ad5ne")
	root.free()

## ================================================================================================= TEXTBOOK PAWN & LOAN
## Gritty edge, g_v3_j5sw: ck/mod_fastfood, the whole box (the old Textbook Pawn & Loan and its neighbour), the Burger
## Kong box: inside 11.36 x 10.97 m, 3.4 m high. Front: the door at x 1.2 (the one at x -4.8 stays shut), two storefronts.
## A one-off place (KEEP_LIST B7): selling things. From the door: the counter across the back behind its grilles (WE BUY,
## WE SELL, LOANS; TODAY'S DEALS and AT THE PAWN SHOP on the wall over it), guitars on the left wall, the TVs and the tools
## on the right, the jewellery cases in the middle, records, a bike and the phones; the stock room behind the counter.
func _pawn() -> void:
	var s := _start("pw_j5sw", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = _shut_doors("ck/mod_fastfood", [-4.8])
	var X0 := -5.68; var X1 := 5.68; var ZB := -5.62; var ZF := 5.35; var F := 0.02; var H := 3.4; var KZ := -2.2
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Tiles141", "Concrete034", Color(0.93, 0.91, 0.85))
	r.mat("floor", "Tiles141", 1.0, Color(0.82, 0.8, 0.72))
	r.mat("wall_green", "PaintedPlaster017", 2.0, Color(0.15, 0.3, 0.22))
	# the counter line: walls either side, the staff door at the right end, the wall over the grilles
	_wall_z(r, "wall_green", KZ, [[X0, -3.0, F, H], [3.0, 3.4, F, H], [4.3, X1, F, H], [3.4, 4.3, 2.2, H], [-3.0, 3.0, 2.4, H]])
	for gx: float in [-2.25, -0.75, 0.75, 2.25]: r.prop("security_grille_counter", gx, KZ + 0.37, 0.0)
	r.plate(BR + "pawn/notice_staff.png", Vector3(3.85, F + 2.45, KZ + 0.07), Vector3(0, 0, 1), 0.5, 0.25)
	r.plate(BR + "pawn/deals.png", Vector3(-1.5, F + 2.9, KZ + 0.07), Vector3(0, 0, 1), 1.4, 0.93)
	r.plate(BR + "pawn/phrases.png", Vector3(1.5, F + 2.9, KZ + 0.07), Vector3(0, 0, 1), 1.4, 0.93)
	_hang(r, BR + "pawn/we_buy.png", -1.5, KZ + 1.2, 2.3, 1.0, 0.25, H)
	_hang(r, BR + "pawn/loans.png", 1.5, KZ + 1.2, 2.3, 1.0, 0.25, H)
	r.plate(BR + "pawn/notice_id.png", Vector3(-4.3, F + 1.7, KZ + 0.07), Vector3(0, 0, 1), 0.8, 0.4)
	r.plate(BR + "pawn/notice_loan.png", Vector3(4.9, F + 1.7, KZ + 0.07), Vector3(0, 0, 1), 0.8, 0.4)
	# ---- the stock room behind: cabinets, TVs waiting, the safe, the desk
	for sx: float in [-4.9, -3.95, 1.0, 2.0]: r.prop("storage_cabinet", sx, ZB + 0.26, 0.0)
	r.prop("tv_electronics_stack", X1 - 0.32, -3.4, -90.0)      # (30 Nov, R11 "prop in front of staff door": at x -2.6 on the back wall it stood in front of the back door x -2.3 .. -1.3; the back wall has no room for it between its two doors: against the right wall, as the shop's own stacks stand)
	r.prop("office_desk", 3.0, -3.6, 0.0); r.prop("office_chair", 3.0, -2.9, 180.0)
	r.prop("wall_safe", -0.4, ZB + 0.08, 0.0, 1.0)      # (clear of the back doors)
	# ---- the shop: guitars on the left wall, TVs and tools on the right, jewellery in the middle, the rest about
	r.prop("guitar_wall", X0 + 0.09, 1.0, 90.0, 0.45); r.prop("guitar_wall", X0 + 0.09, 2.9, 90.0, 0.45)
	r.prop("tv_electronics_stack", X1 - 0.32, 0.2, -90.0); r.prop("tv_electronics_stack", X1 - 0.32, 1.7, -90.0)
	r.prop("tool_chest", X1 - 0.26, 3.2, -90.0)
	r.prop("glass_display_case", -1.3, 1.3, 0.0); r.prop("glass_display_case", -1.3, 0.7, 180.0)
	r.prop("glass_display_case", 0.0, 1.3, 0.0); r.prop("glass_display_case", 0.0, 0.7, 180.0)
	_hang(r, BR + "pawn/we_sell.png", -0.65, 1.0, 2.5, 1.0, 0.25, H)
	r.prop("phone_display_table", 2.6, 1.0, 0.0)
	r.prop("record_crate_bins", -3.6, 3.9, 0.0)
	r.prop("bike_stand", 4.0, 4.2, 0.0)
	r.prop("security_mirror", X0 + 0.25, KZ + 0.95, 45.0, 2.45)
	r.prop("indoor_bin", -0.6, ZF - 0.25)
	for lp: Vector2 in [Vector2(-0.6, 1.0), Vector2(-3.3, 2.6), Vector2(3.3, 2.0), Vector2(0.0, -1.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.5, true)
	r.pendant(0.0, -4.0, H, 0.0, Color(1.0, 0.97, 0.9), 0.7, 5.0, true)
	_daylight(r, 1.2, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[1.2, 3.0, 1.2, 4.0], [0.0, -1.0, 6.0, 0.8], [-0.6, 1.0, 3.6, 1.6]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.12, 0.24, 0.17))
	r.box("sign_box", Vector3(0.0, 3.5, 6.06), Vector3(11.3, 0.98, 0.12))
	r.plate(BR + "pawn/band_front.png", Vector3(0.0, 3.5, 6.125), Vector3(0, 0, 1), 11.2, 0.94, true)
	var fronts := [["w1", "z", 5.9, ZF, -3.0, -0.2, 1.35, 2.15, 2], ["w2", "z", 5.9, ZF, 3.0, 5.75, 1.35, 2.15, 2]]
	_storefronts(r, "pw_j5sw", fronts, BR + "pawn/window.png", 1.3, 0.76, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "pawn", "name": "Textbook Pawn & Loan", "chain": "pawn"})
	r.save("pw_j5sw")
	root.free()

## ==================================================================================================== BLACK ANCHOR TATTOO
## Gritty edge, g_v2_j5ne: ck/ck_svc_trade_1d (the old Black Anchor Tattoo), the 6 Seven box: inside 11 x 10.95 m, 3.4 m
## high. Front: the door at x -3, a small storefront either side; back: a roll-up (shut).
## A one-off place (KEEP_LIST B8): the look. From the door: the bench and the flash sheets on the left, the counter on the
## right (PRICES, 18+); the two stations at the back (the bed, the artist's stool, the tray), the flash on the back wall,
## WHERE DO YOU WANT IT? (arm, shoulder, back ...) and AFTERCARE on the right wall, a mirror to see it.
func _tattoo() -> void:
	var s := _start("tt_j5ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/ck_svc_trade_1d"]
	var X0 := -5.5; var X1 := 5.5; var ZB := -5.6; var ZF := 5.35; var F := 0.02; var H := 3.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Concrete034", "Concrete034", Color(0.86, 0.84, 0.8))
	r.mat("floor", "Concrete034", 3.0, Color(0.42, 0.42, 0.44))
	r.mat("wall_black", "PaintedPlaster017", 2.0, Color(0.1, 0.1, 0.11))
	r.plain("pendant_shade", Color(0.08, 0.08, 0.08), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.82, 0.55), 0.3, 6.0)
	r.box("wall_black", Vector3(X0 + 0.012, F + 0.7, 0.0), Vector3(0.02, 1.4, ZF - ZB))
	r.box("wall_black", Vector3(X1 - 0.012, F + 0.7, 0.0), Vector3(0.02, 1.4, ZF - ZB))
	# ---- the counter on the right of the door: the artist's book, the till, the prices
	r.prop("shop_counter", 0.9, 3.4, -90.0)
	r.plate(BR + "tattoo/counter_front.png", Vector3(0.555, F + 0.5, 3.4), Vector3(-1, 0, 0), 1.82, 0.95)
	r.prop("cash_register", 0.95, 3.0, 90.0, 0.964)
	r.prop("office_chair", 2.1, 3.6, -90.0)
	r.plate(BR + "tattoo/prices.png", Vector3(2.6, F + 1.9, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(BR + "tattoo/notice_18.png", Vector3(0.3, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	r.plate(BR + "tattoo/notice_drunk.png", Vector3(4.2, F + 1.9, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	# ---- waiting: the bench and the flash on the left wall, the portfolio on a table
	r.prop("waiting_bench", X0 + 0.28, 3.2, 90.0)
	r.prop("flash_art_wall", X0 + 0.1, 0.6, 90.0, 0.9); r.prop("flash_art_wall", X0 + 0.1, -1.1, 90.0, 0.9)
	r.prop("magazine_rack", -4.6, ZF - 0.22, 180.0)
	r.prop("potted_plant", -1.6, ZF - 0.3)
	# ---- the studio: two stations (the bed, the artist's stool, the tray), the flash on the back wall
	for st: Vector2 in [Vector2(-3.0, -3.3), Vector2(1.6, -3.3)]:
		r.prop("tattoo_bed_chair", st.x, st.y, 0.0)
		r.prop("office_chair", st.x + 0.2, st.y + 1.45, 180.0)      # (the artist, room to sit)
		r.prop("cafe_table", st.x - 1.2, st.y + 0.9)
		r.pendant(st.x, st.y, H, 0.0, Color(1.0, 1.0, 0.98), 1.0, 4.5, true)
	r.prop("flash_art_wall", -4.3, ZB + 0.1, 0.0, 0.9); r.prop("flash_art_wall", -2.0, ZB + 0.1, 0.0, 0.9)
	r.plate(BR + "tattoo/body_words.png", Vector3(X1 - 0.02, F + 1.7, -2.4), Vector3(-1, 0, 0), 1.6, 0.8)
	r.plate(BR + "tattoo/aftercare.png", Vector3(X1 - 0.02, F + 1.7, 0.2), Vector3(-1, 0, 0), 1.1, 0.73)
	r.prop("mirror_rect", X1 - 0.04, -4.5, -90.0, 1.0)
	r.prop("storage_cabinet", X1 - 0.26, 1.6, -90.0)
	r.prop("indoor_bin", 4.9, -4.2)
	r.plate(BR + "tattoo/logo.png", Vector3(X0 + 0.02, F + 2.4, 3.2), Vector3(1, 0, 0), 0.8, 0.8)
	r.pendant(-3.6, 2.6, H, 0.6, Color(1.0, 0.82, 0.6), 0.9, 4.5)
	r.pendant(1.5, 3.4, H, 0.6, Color(1.0, 0.82, 0.6), 0.9, 4.5)
	r.pendant(-0.7, -0.6, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 5.0, true)
	_daylight(r, -3.0, F + 1.8, ZF - 0.7, 0.5, 5.0)
	_wear(r, F, [[-3.0, 3.8, 1.4, 2.6], [-0.7, -0.6, 6.0, 1.2], [0.0, 3.4, 1.0, 1.8]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.08, 0.08, 0.08))
	r.box("sign_box", Vector3(0.0, 3.8, 6.06), Vector3(11.3, 0.88, 0.12))
	r.plate(BR + "tattoo/band_front.png", Vector3(0.0, 3.8, 6.125), Vector3(0, 0, 1), 11.2, 0.84, true)
	var fronts := [["w1", "z", 5.9, ZF, -5.65, -4.15, 1.35, 2.75, 1], ["w2", "z", 5.9, ZF, -1.85, -0.35, 1.35, 2.75, 1]]
	_storefronts(r, "tt_j5ne", fronts, BR + "tattoo/window.png", 1.3, 0.76, 2.05)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "tattoo", "name": "Black Anchor Tattoo", "chain": "tattoo"})
	r.save("tt_j5ne")
	root.free()

## ================================================================================================== THE CROWN & ANCHOR
## High Street south, n_hs_b4_amber: commercial/com_bar_crown (the old Crown & Anchor), a long narrow pub 8.4 x 13 m,
## 3.5 m high. Front: the door (x -3.26) and a wide storefront; a window each side; back: a door, a small window.
## A one-off place (KEEP_LIST B9): drinks, karaoke, people. From the door: the pool table in the window (POOL $1 A GAME),
## the dartboard on the left wall; the bar down the right wall (ON TAP over the back bar, the stools, the kegs at its
## end); booths down the left wall (AT THE BAR between them), two tables in the middle; QUIZ NIGHT and KARAOKE on the back
## wall by the jukebox.
func _pub() -> void:
	var s := _start("pb_hs_b4", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_bar_crown"]
	var X0 := -4.2; var X1 := 4.2; var ZB := -6.62; var ZF := 6.25; var F := 0.02; var H := 3.5
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "WoodFloor034", Color(0.9, 0.84, 0.7))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.62, 0.45, 0.3))
	r.mat("wains", "Wood058", 1.0, Color(0.3, 0.17, 0.1))
	r.mat("wall_green", "PaintedPlaster017", 2.0, Color(0.13, 0.27, 0.2))
	r.plain("pendant_shade", Color(0.12, 0.3, 0.2), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.82, 0.55), 0.3, 6.0)
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.6, (ZB + ZF) * 0.5), Vector3(0.03, 1.2, ZF - ZB))
	# (30 Nov, R11 "wall built on a window ... game wide"): the green band ran the whole back wall, over its door (x -2.3 ..
	# -1.3) and its window (x 2.71 .. 3.41): split round them
	for gs: Array in [[X0, -2.3], [-1.3, 2.71], [3.41, X1]]:
		r.box("wall_green", Vector3((float(gs[0]) + float(gs[1])) * 0.5, (F + H) * 0.5 + 0.6, ZB + 0.012), Vector3(float(gs[1]) - float(gs[0]), H - F - 1.2, 0.02))
	# ---- the bar down the right wall: three counters, the till, stools; the back bar (shelves, fridge, kegs), ON TAP
	for bz: float in [1.4, -0.8, -3.0]: r.prop("bar_counter", 2.4, bz, -90.0)
	r.prop("cash_register", 2.35, 0.3, 90.0, 1.0)
	for k in 9: r.prop("bar_stool", 1.5, 2.2 - k * 0.75, 90.0)
	for sz: float in [1.6, 0.5, -0.6]: r.prop("wall_shelf", X1 - 0.17, sz, -90.0)
	r.prop("drinks_fridge", X1 - 0.38, -2.2, -90.0)
	r.prop("keg_stack", X1 - 0.3, -4.4, -90.0)
	r.plate(BR + "pub/on_tap.png", Vector3(X1 - 0.02, F + 2.6, 0.5), Vector3(-1, 0, 0), 1.0, 0.67)
	r.plate(BR + "pub/logo.png", Vector3(X1 - 0.02, F + 2.65, -2.2), Vector3(-1, 0, 0), 0.7, 0.7)
	# ---- booths down the left wall, two tables in the middle, AT THE BAR between the booths
	# (30 Nov, R11 "prop in front of staff door"): the third booth stood in front of the shut side door (z -5.5 .. -4.5):
	# the three now share the wall between that door and the dartboard
	for bz2: float in [1.0, -1.2, -3.4]:
		r.prop("restaurant_table", X0 + 0.66, bz2, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz2 - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz2 + 0.74, 180.0)
	r.plate(BR + "pub/phrases.png", Vector3(X0 + 0.02, F + 2.15, -0.4), Vector3(1, 0, 0), 1.2, 0.8)
	for tz: float in [-0.4, -3.2]:
		r.prop("cafe_table", -1.2, tz)
		r.prop("cafe_chair", -1.75, tz, 90.0); r.prop("cafe_chair", -0.65, tz, -90.0)
	# ---- the pool table in the window, the dartboard on the left wall, POOL $1 A GAME
	r.prop("pool_table", 0.6, 4.3, 0.0)
	r.prop("dartboard", X0 + 0.09, 2.8, 90.0, 1.4)
	r.plate(BR + "pub/notice_pool.png", Vector3(X1 - 0.02, F + 1.8, 3.0), Vector3(-1, 0, 0), 0.6, 0.3)
	# ---- the back wall: the jukebox, QUIZ NIGHT, KARAOKE
	r.prop("jukebox", -3.0, ZB + 0.32, 0.0)
	r.plate(BR + "pub/notice_quiz.png", Vector3(0.6, F + 1.8, ZB + 0.03), Vector3(0, 0, 1), 0.8, 0.4)
	r.plate(BR + "pub/notice_karaoke.png", Vector3(1.9, F + 1.8, ZB + 0.03), Vector3(0, 0, 1), 0.8, 0.4)
	r.prop("indoor_bin", -1.0, ZB + 0.25)
	# ---- light: low warm pendants over the booths and the bar, the pool table's lamp
	for lp: Vector2 in [Vector2(X0 + 0.66, 1.0), Vector2(X0 + 0.66, -1.2), Vector2(X0 + 0.66, -3.4), Vector2(2.4, 1.0), Vector2(2.4, -2.2), Vector2(-1.2, -1.8)]:
		r.pendant(lp.x, lp.y, H, 1.1, Color(1.0, 0.78, 0.5), 0.8, 4.5)
	r.pendant(0.6, 4.3, H, 1.6, Color(1.0, 0.9, 0.7), 1.1, 4.0)
	_daylight(r, 1.0, F + 1.7, ZF - 0.8, 0.4, 5.0)
	_wear(r, F, [[-3.3, 4.5, 1.4, 3.0], [1.5, -0.8, 0.9, 6.5], [0.6, 4.3, 3.6, 2.4], [-1.2, -1.8, 1.4, 4.0]])
	# ---- outside: the pub's name on its boards
	r.board_art(c, "front", 0.0, BR + "pub/band_front.png")
	r.board_art(c, "right", 7.55, BR + "pub/logo.png"); r.board_art(c, "left", 7.55, BR + "pub/logo.png")
	r.board_art(c, "left", 0.0, BR + "pub/board_side.png")
	var fronts := [["w1", "z", 6.88, ZF, -2.0, 4.04, 0.55, 2.75, 3]]
	_storefronts(r, "pb_hs_b4", fronts, BR + "pub/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "bar", "name": "The Crown & Anchor", "chain": "pub"})
	r.save("pb_hs_b4")
	root.free()

## ======================================================================================================= THE ALLEY CAT
## City centre, n_cc_b2_n: ck/ck_brk3_corner2, its corner bay under the flats (the old Alley Cat): inside 7.4 x 13 m,
## 2.95 m high. Front: the door on the corner (x 4.9) and a storefront (x 2.1); right wall: two windows; back: a door, a
## small window.
## A one-off place (KEEP_LIST B10): the rough side. Dark walls, neon. From the door: two-tops in the window; the bar down
## the left wall (the neon over the back bar, CHEAP, the kegs at its end), the stools; the pool table in the middle under
## its lamp, the dartboard and BAR TALK on the right wall; the jukebox at the back, NO FIGHTING by the door, the posters.
func _divebar() -> void:
	var s := _start("ac_cc_b2", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["ck/ck_brk3_corner2"]
	var X0 := -1.74; var X1 := 5.7; var ZB := -6.62; var ZF := 6.35; var F := 0.02; var H := 2.95
	r.mat("floor", "WoodFloor034", 2.0, Color(0.35, 0.25, 0.2)); r.mat("bfloor", "WoodFloor034", 2.0, Color(0.35, 0.25, 0.2))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.24, 0.2, 0.23))
	r.mat("ceil", "OfficeCeiling002", 1.2, Color(0.35, 0.33, 0.35))
	r.mat("door", "Wood058", 1.0, Color(0.3, 0.2, 0.15))
	r.mat("brick", "Bricks066", 2.5, Color(0.62, 0.42, 0.38))
	r.plain("skirt", Color(0.08, 0.07, 0.07), 0.5)
	r.plain("rod", Color(0.1, 0.1, 0.1), 0.4)
	r.plain("pendant_shade", Color(0.1, 0.1, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.75, 0.45), 0.3, 6.0)
	r.plain("light_panel", Color(1.0, 0.95, 0.85), 0.3, 1.2)
	r.flat("floor", X0, ZB, X1, ZF, F); r.flat("ceil", X0, ZB, X1, ZF, H, false)
	r.walls4(c, X0, X1, ZB, ZF, F, H, {"front": true, "back": true, "left": false, "right": true})
	r.box("brick", Vector3(X0 + 0.012, (F + H) * 0.5, (ZB + 3.0) * 0.5), Vector3(0.02, H - F, 3.0 - ZB))
	# ---- the bar down the left wall: three counters, the till, the stools; neon over the back bar, CHEAP, the kegs
	for bz: float in [1.5, -0.7, -2.9]: r.prop("bar_counter", -0.6, bz, 90.0)
	r.prop("cash_register", -0.55, 0.4, -90.0, 1.0)
	# (30 Nov, the room walker: nine stools 0.75 m apart filled the whole bar front, 0.35 m between them: nobody could step
	# up to the bar or its till. The two in front of the till are left out: a 1 m place to order and pay)
	for k in 9:
		if k == 2 or k == 3: continue
		r.prop("bar_stool", 0.55, 2.4 - k * 0.75, -90.0)
	r.prop("neon_wall_sign", X0 + 0.03, 1.5, 90.0, 1.7); r.prop("neon_wall_sign", X0 + 0.03, -1.6, 90.0, 1.7)
	r.plate(BR + "divebar/drinks.png", Vector3(X0 + 0.03, F + 2.2, 0.0), Vector3(1, 0, 0), 0.9, 0.6)
	r.prop("keg_stack", -1.25, -4.6, 90.0)
	# ---- the pool table under its lamp, the dartboard, BAR TALK, the posters
	r.prop("pool_table", 3.1, -1.5, 90.0)
	r.prop("dartboard", X1 - 0.09, 1.6, -90.0, 1.4)
	r.plate(BR + "divebar/slang.png", Vector3(X1 - 0.02, F + 1.8, -0.2), Vector3(-1, 0, 0), 1.1, 0.73)
	r.plate(BR + "divebar/poster_band.png", Vector3(X1 - 0.02, F + 1.6, -2.6), Vector3(-1, 0, 0), 0.5, 0.7)
	r.plate(BR + "divebar/poster_pool.png", Vector3(X1 - 0.02, F + 1.6, -5.4), Vector3(-1, 0, 0), 0.5, 0.7)
	r.plate(BR + "divebar/notice_rules.png", Vector3(X1 - 0.02, F + 1.9, 5.4), Vector3(-1, 0, 0), 0.8, 0.4)
	# ---- two-tops in the window, a table at the back, the jukebox
	for wx: float in [1.0, 2.9]:
		r.prop("cafe_table", wx, 5.2)
		r.prop("cafe_chair", wx - 0.55, 5.2, 90.0); r.prop("cafe_chair", wx + 0.55, 5.2, -90.0)
	r.prop("cafe_table", 2.0, -5.4); r.prop("cafe_chair", 1.45, -5.4, 90.0); r.prop("cafe_chair", 2.55, -5.4, -90.0)
	r.prop("jukebox", X1 - 0.33, -4.2, -90.0)
	r.prop("indoor_bin", 0.0, ZB + 0.25)
	r.plate(BR + "divebar/logo.png", Vector3(4.6, F + 1.5, ZB + 0.02), Vector3(0, 0, 1), 0.7, 0.7)      # (30 Nov, R11 poster on a window: was x 1.4, under the back window x 1.05 - 1.75; clear of the back door x 2.5 - 3.5 too)
	# ---- light: dim, warm, the pool lamp, neon pink and cyan
	r.pendant(3.1, -1.5, H, 0.9, Color(1.0, 0.9, 0.7), 1.0, 3.5)
	for lp: Vector2 in [Vector2(-0.6, 1.5), Vector2(-0.6, -2.9), Vector2(1.9, 5.2), Vector2(2.0, -5.0)]:
		r.pendant(lp.x, lp.y, H, 0.6, Color(1.0, 0.72, 0.45), 0.7, 4.0)
	for nl: Array in [[1.5, Color(1.0, 0.25, 0.65)], [-1.6, Color(0.2, 0.9, 0.95)]]:
		var o := OmniLight3D.new(); o.position = Vector3(X0 + 0.4, F + 1.9, float(nl[0])); o.light_color = nl[1]; o.light_energy = 0.6; o.omni_range = 3.0
		r.lights.add_child(o)
	_daylight(r, 2.1, F + 1.7, ZF - 0.8, 0.35, 4.5)
	_wear(r, F, [[4.6, 4.0, 1.2, 4.0], [0.6, -0.7, 0.9, 6.6], [3.1, -1.5, 3.4, 4.0]])
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.07, 0.06, 0.08))
	r.box("sign_box", Vector3(2.7, 3.56, 7.06), Vector3(5.8, 0.62, 0.12))
	r.plate(BR + "divebar/band_front.png", Vector3(2.7, 3.56, 7.125), Vector3(0, 0, 1), 5.7, 0.59, true)
	var fronts := [["w1", "z", 6.88, ZF, 0.5, 3.7, 0.55, 2.75, 2]]
	_storefronts(r, "ac_cc_b2", fronts, BR + "divebar/window.png", 1.5, 0.88, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "bar", "name": "The Alley Cat", "chain": "divebar"})
	r.save("ac_cc_b2")
	root.free()

## ===================================================================================================== CASA DEL MAR INN
## The waterfront, n_wf_b1w: apartments/apt_spanish_revival (the old Casa del Mar Inn), its ground floor's middle: the
## lobby 11.2 x 9.25 m, 2.4 m clear (the floor 0.3 up). Front: the double door in the middle, a window each side; back:
## the luggage room's and the office's doors (shut), a small window.
## A one-off place (KEEP_LIST B11): a room for the night. From the door: the reception desk at the back right (the keys
## behind it, CHECK-OUT), the luggage cart; the lounge on the left (a sofa, two armchairs, HOTEL WORDS); AT THE HOTEL and
## CROWNADO: THINGS TO DO on the front wall either side of the door; BREAKFAST, brochures, plants.
func _hotel() -> void:
	var s := _start("ci_wf_b1", 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["apartments/apt_spanish_revival"]
	# (30 Nov, R11 "wall built on a window"): the bathroom's wall at z -2.0 reached 6 cm into the side window (z -3.2 ..
	# -2.0): at -1.94 it meets the window's edge, the bed 6 cm forward with it
	var X0 := -5.6; var X1 := 5.6; var ZB := -4.7; var ZF := 4.55; var F := 0.32; var H := 2.7; var RX1 := 8.7; var BZ := -1.94
	# (29 Nov, Yasin: "build the hotel rooms") the shell runs on to the east end: ROOM 1 beside the lobby (x 5.6 .. 8.7)
	_shell(r, c, X0, RX1, ZB, ZF, F, H, ZB, "Tiles143", "Tiles143", Color(0.97, 0.93, 0.84), {"front": true, "back": true, "left": false, "right": true})
	r.mat("floor", "Tiles143", 1.0, Color(0.88, 0.58, 0.42))
	r.mat("wains", "Wood058", 1.0, Color(0.42, 0.26, 0.16))
	r.plain("pendant_shade", Color(0.75, 0.35, 0.22), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.85, 0.6), 0.3, 6.0)
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.45, (ZB + ZF) * 0.5), Vector3(0.03, 0.9, ZF - ZB))
	# ---- the reception desk, the clerk, the keys, the bell cart, CHECK-OUT
	r.prop("reception_desk", 2.8, -1.9, 0.0)
	r.prop("office_chair", 2.8, -3.55, 0.0)
	r.prop("key_rack_wall", 1.6, ZB + 0.09, 0.0, 1.3)
	r.plate(BR + "hotel/logo.png", Vector3(2.4, F + 1.55, ZB + 0.02), Vector3(0, 0, 1), 0.6, 0.6)
	_hang(r, BR + "hotel/reception.png", 2.8, -0.9, 2.15, 1.0, 0.25, H)
	r.plate(BR + "hotel/notice_checkout.png", Vector3(4.9, F + 1.6, ZB + 0.02), Vector3(0, 0, 1), 0.6, 0.3)
	r.prop("luggage_cart", 4.9, 0.4, 90.0)
	# ---- the lounge on the left: a sofa, two armchairs facing it, a low table, a rug, HOTEL WORDS over the sofa
	r.prop("rug_living_jute", -4.1, 0.0, 90.0)
	r.prop("sofa_3seat", X0 + 0.45, 0.0, 90.0)
	r.prop("coffee_table", -4.3, 0.0, 90.0)
	r.prop("lounge_chair", -3.1, -0.8, -90.0); r.prop("lounge_chair", -3.1, 0.8, -90.0)
	r.plate(BR + "hotel/words.png", Vector3(X0 + 0.02, F + 1.75, 0.0), Vector3(1, 0, 0), 1.6, 0.8)
	_hang(r, BR + "hotel/lounge.png", -4.1, 0.0, 2.15, 1.0, 0.25, H, false)
	# ---- the front wall either side of the door: AT THE HOTEL, THINGS TO DO; brochures; BREAKFAST on the back wall
	r.plate(BR + "hotel/phrases.png", Vector3(2.35, F + 1.5, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(BR + "hotel/things_to_do.png", Vector3(-2.35, F + 1.5, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.prop("brochure_rack", -1.4, 3.6, 0.0)
	r.plate(BR + "hotel/notice_breakfast.png", Vector3(-1.6, F + 1.6, ZB + 0.02), Vector3(0, 0, 1), 0.8, 0.4)
	r.prop("water_cooler", -0.8, ZB + 0.22, 0.0)
	r.prop("potted_plant", X0 + 0.3, ZF - 0.3); r.prop("potted_plant", X1 - 0.3, ZF - 0.3); r.prop("potted_plant", X0 + 0.3, ZB + 0.3)
	r.prop("indoor_bin", 0.6, ZB + 0.25)
	r.prop("clock_wall_sunburst", -2.6, ZB + 0.08, 0.0, 1.8)
	# ---- ROOM 1 (29 Nov): its door off the lobby (z 1.4 .. 2.3), the bed against the bathroom's wall, the dresser and the
	# TV, the armchair by the street door (the painted door at 6.4 stays shut), the bathroom at the back
	r.mat("wall_room", "PaintedPlaster017", 2.0, Color(0.95, 0.9, 0.8))
	r.mat("tile", "Tiles143", 1.0, Color(0.95, 0.95, 0.95))
	_wall_x(r, "wall_room", X1, [[ZB, 1.4, F, H], [2.3, ZF, F, H], [1.4, 2.3, F + 2.1, H]])
	r.plate(HB + "hb_door1.png", Vector3(X1 - 0.08, F + 1.6, 2.75), Vector3(-1, 0, 0), 0.4, 0.2)
	_wall_z(r, "wall_room", BZ, [[6.6, RX1, F, H], [X1, 5.8, F, H], [5.8, 6.6, F + 2.1, H]])
	r.flat("tile", X1 + 0.06, ZB, RX1, BZ - 0.06, F + 0.003)
	r.prop("toilet", RX1 - 0.35, -3.0, -90.0)
	r.prop("vanity_sink", 7.3, ZB + 0.3, 0.0)
	r.prop("bath_mat", 7.2, -2.7, 0.0)
	r.prop("bed_queen", 7.6, -0.84, 0.0)
	r.prop("rug_motel_floral", 7.4, 0.9, 90.0)
	r.prop("dresser", RX1 - 0.28, 2.4, -90.0)
	r.prop("tv_set", RX1 - 0.28, 2.4, -90.0, 0.85)
	# (30 Nov, R11 "prop in front of staff door, game wide": it stood in front of the painted street door at x 5.9 - 6.9;
	# now past the dresser's end, facing the bed)
	r.prop("lounge_chair", 7.9, 3.85, 180.0)
	r.prop("frame_motel_floral", 7.6, BZ + 0.06, 0.0, 1.5)
	r.pendant(7.2, 0.6, H, 0.3, Color(1.0, 0.84, 0.62), 0.7, 4.5)
	r.pendant(7.2, -3.4, H, 0.0, Color(1.0, 0.95, 0.88), 0.5, 3.5, true)
	# ---- light: low pendants
	for lp: Vector2 in [Vector2(-4.1, 0.0), Vector2(2.8, -1.8), Vector2(0.0, 2.0), Vector2(-1.8, -3.0)]:
		r.pendant(lp.x, lp.y, H, 0.35, Color(1.0, 0.84, 0.62), 0.8, 4.5)
	_daylight(r, 0.0, F + 1.6, ZF - 0.7, 0.45, 5.0)
	_wear(r, F, [[0.0, 2.5, 1.4, 4.0], [2.0, -0.8, 3.0, 1.0], [-3.6, 0.0, 1.0, 2.0]])
	# ---- outside: the inn's name either side of the door
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.12, 0.21, 0.34))
	for sx: float in [-2.35, 2.35]:
		r.box("sign_box", Vector3(sx, 2.2, 5.06), Vector3(2.5, 0.56, 0.12))
		r.plate(BR + "hotel/band_front.png", Vector3(sx, 2.2, 5.125), Vector3(0, 0, 1), 2.4, 0.51, true)
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "hotel", "name": "Casa del Mar Inn", "chain": "hotel"})
	r.save("ci_wf_b1")
	root.free()

## ============================================================================================================= SHOAL
## The strip, m_ne: commercial/com_gas_station (the old Crown Fuel), the kiosk: inside 9.4 x 8.25 m, 3.4 m high. Front:
## the door (x 3.76) and a long storefront onto the pumps.
## From the door: the till on the right at the back (PAY HERE FOR PUMPS), the coffee and hot dogs on the right wall; two
## aisles ahead (SNACKS, CAR CARE), the cold drinks along the back wall, ice by the window, the lottery, AT THE GAS
## STATION on the left wall. Outside every board of the station: the shop's, the canopy's, the pumps', the price pylon.
func _shoal() -> void:
	var s := _start("sh_m_ne", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_gas_station"]
	var X0 := -4.7; var X1 := 4.7; var ZB := -4.2; var ZF := 3.85; var F := 0.02; var H := 3.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Tiles141", "Tiles141", Color(0.98, 0.97, 0.94))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.85, 0.12, 0.14))
	r.plain("stripe", Color(1.0, 0.82, 0.0), 0.6)
	r.box("stripe", Vector3(0.0, F + 2.3, ZB + 0.012), Vector3(X1 - X0, 0.25, 0.02))
	# ---- the till (the cashier's side to the back wall), PAY HERE, the cigarettes behind
	r.prop("checkout_counter", 3.3, -1.4, 180.0)
	r.prop("cash_register", 2.95, -1.45, 180.0, 0.95)
	r.plate(BR + "shoal/counter_front.png", Vector3(3.3, F + 0.5, -1.01), Vector3(0, 0, 1), 1.9, 0.95)
	_hang(r, BR + "shoal/pay_here.png", 3.3, -0.7, 2.45, 1.5, 0.25, H)
	r.prop("cigarette_cabinet", 1.9, ZB + 0.22, 0.0)
	r.prop("lottery_atm_stand", 1.2, 1.9, 0.0)
	# ---- coffee and hot dogs on the right wall
	r.prop("coffee_station_roller_grill", X1 - 0.35, 0.2, -90.0)
	r.plate(BR + "shoal/logo.png", Vector3(X1 - 0.02, F + 2.3, 0.2), Vector3(-1, 0, 0), 0.6, 0.6)
	r.plate(BR + "shoal/notice_prepay.png", Vector3(X1 - 0.02, F + 1.9, 3.2), Vector3(-1, 0, 0), 0.6, 0.3)
	# ---- two aisles, the cold drinks on the back wall, ice in the window, AT THE GAS STATION
	for ar: Array in [[-2.6, "aisle_snacks"], [-0.4, "aisle_car"]]:
		var ax := float(ar[0])
		for az: float in [-1.6, -0.38, 0.84]:
			r.prop("gondola_aisle", ax - 0.27, az, -90.0); r.prop("gondola_aisle", ax + 0.27, az, 90.0)
		_hang(r, BR + "shoal/%s.png" % ar[1], ax, -0.4, 2.6, 1.0, 0.25, H, false)
	for fx: float in [-4.3, -3.5, -1.1, -0.3]: r.prop("drinks_fridge", fx, ZB + 0.4, 0.0)
	_hang(r, BR + "shoal/aisle_drinks.png", -2.3, -3.2, 2.6, 1.0, 0.25, H)
	r.prop("ice_merchandiser", -3.9, ZF - 0.45, 180.0)
	r.plate(BR + "shoal/phrases.png", Vector3(X0 + 0.02, F + 1.7, -0.2), Vector3(1, 0, 0), 1.2, 0.8)
	r.prop("indoor_bin", 2.3, ZF - 0.25)
	for lp: Vector2 in [Vector2(-1.5, -0.4), Vector2(-1.5, -3.0), Vector2(3.0, -1.2), Vector2(3.0, 2.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 1.0, 0.97), 0.9, 5.5, true)
	_daylight(r, -1.0, F + 1.7, ZF - 0.7, 0.55, 5.0)
	_wear(r, F, [[3.76, 1.5, 1.2, 4.0], [3.0, -0.6, 2.4, 0.8], [-1.5, -0.4, 0.9, 3.6]])
	# ---- outside: every board of the station by its size (two face the front at the same place: the shop's, the canopy's)
	for sg: Dictionary in c.get("signs", []):
		var fac := String(sg.facade); var al := float(sg.along); var pl := float(sg.plane)
		var w := float(sg.w); var h := float(sg.y1) - float(sg.y0)
		var png := BR + "shoal/pump.png"
		if w > 8.0: png = BR + "shoal/band_front.png"
		elif w > 2.5: png = BR + "shoal/canopy.png"
		elif h > 0.8: png = BR + "shoal/prices.png"
		var n: Vector3 = r._facade_n(fac)
		var fr := fac == "front" or fac == "back"
		var cpos := Vector3(al if fr else pl, (float(sg.y0) + float(sg.y1)) * 0.5, pl if fr else al) + n * 0.025
		r.plate(png, cpos, n, w + 0.02, h + 0.02, true)
	var fronts := [["w1", "z", 4.38, ZF, -4.565, 2.505, 0.55, 2.75, 4]]
	_storefronts(r, "sh_m_ne", fronts, BR + "shoal/window.png", 1.5, 0.88, 1.75)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "gas", "name": "Shoal", "chain": "shoal"})
	r.save("sh_m_ne")
	root.free()

## ===================================================================================================== DRUNKIN' DONUTS
## Seventh, n_apt_b1_7th: commercial/com_boutique_row, its right bay (the old Sunrise Donuts): inside 5.6 x 13 m, 3.5 m
## high. Front: the door (x 7.76) and a storefront; right wall: two windows; back: a door, a small window.
## From the door: the counter across the shop (ORDER HERE), the donuts on their racks behind it, the menus over it
## (DONUTS, COFFEE, COUNTING DONUTS: a couple, a few, half a dozen ...); the window counter and two tables in front,
## ORDERING on the right wall; the fryer and the coffee at the back.
func _drunkin() -> void:
	var s := _start("dd_b1_7th", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_boutique_row"]
	var X0 := 3.06; var X1 := 8.7; var ZB := -6.7; var ZF := 6.35; var F := 0.02; var H := 3.5; var KZ := -1.6
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Tiles141", "Tiles143", Color(1.0, 0.95, 0.92), {"front": true, "back": true, "left": false, "right": true})
	r.mat("floor", "Tiles141", 1.0, Color(1.0, 0.9, 0.88))
	r.mat("wall_pink", "PaintedPlaster017", 2.0, Color(0.88, 0.1, 0.5))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.plain("pendant_shade", Color(1.0, 0.4, 0.12), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	# ---- the counter (pink), the till, ORDER HERE; the menus on a soffit over the staff
	r.prop("shop_counter", 4.0, KZ + 0.42, 0.0); r.prop("shop_counter", 5.82, KZ + 0.42, 0.0)
	r.prop("pastry_case", 7.4, KZ + 0.42, 0.0)
	r.prop("cash_register", 4.3, KZ + 0.38, 180.0, 0.964)
	for cx: float in [4.0, 5.82]: r.plate(BR + "drunkin/counter_front.png", Vector3(cx, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "drunkin/order_here.png", 4.6, KZ + 1.0, 2.2, 1.0, 0.25, H)
	r.box("wall_pink", Vector3((X0 + X1) * 0.5, (2.5 + H) * 0.5, KZ - 0.35), Vector3(X1 - X0, H - 2.5, 0.12))
	for mb: Array in [["menu_donuts", 4.2], ["menu_coffee", 5.75], ["counting", 7.3]]:
		r.plate(BR + "drunkin/%s.png" % mb[0], Vector3(float(mb[1]), 2.98, KZ - 0.28), Vector3(0, 0, 1), 1.2, 0.8)
	# ---- behind: the donut racks facing the shop, the coffee, the fryer, a cabinet
	r.prop("donut_display_rack", 4.2, -2.9, 0.0); r.prop("donut_display_rack", 5.6, -2.9, 0.0)
	r.prop("coffee_station_roller_grill", 7.6, -2.9, 0.0)
	r.prop("kitchen_line", 6.6, ZB + 0.45, 0.0)
	r.prop("storage_cabinet", 3.6, ZB + 0.26, 0.0)
	r.plate(BR + "drunkin/notice_fresh.png", Vector3(X0 + 0.02, F + 1.9, -4.0), Vector3(1, 0, 0), 0.6, 0.3)
	# ---- the front: a counter under the window with stools, two tables, condiments, ORDERING, the badge
	r.box("oak", Vector3(4.85, F + 1.04, ZF - 0.2), Vector3(3.1, 0.05, 0.4))
	for bx: float in [3.6, 6.1]: r.box("rod", Vector3(bx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [3.9, 4.85, 5.8]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	for tz: float in [2.6, 0.7]:
		r.prop("cafe_table", 4.3, tz)
		r.prop("cafe_chair", 3.75, tz, 90.0); r.prop("cafe_chair", 4.85, tz, -90.0)
	r.prop("condiment_station", X1 - 0.32, 1.4, -90.0)
	r.plate(BR + "drunkin/phrases.png", Vector3(X1 - 0.02, F + 1.75, 2.9), Vector3(-1, 0, 0), 1.2, 0.8)
	r.plate(BR + "drunkin/logo.png", Vector3(X0 + 0.02, F + 1.8, 2.0), Vector3(1, 0, 0), 0.8, 0.8)
	r.prop("indoor_bin", X1 - 0.25, 2.3)
	for lp: Vector2 in [Vector2(4.3, 2.6), Vector2(4.3, 0.7), Vector2(4.85, 5.4)]:
		r.pendant(lp.x, lp.y, H, 0.6, Color(1.0, 0.85, 0.62), 0.9, 4.5)
	r.pendant(5.8, -2.6, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	r.pendant(5.8, -5.2, H, 0.0, Color(1.0, 0.98, 0.94), 0.7, 5.0, true)
	_daylight(r, 4.9, F + 1.7, ZF - 0.8, 0.5, 5.0)
	_wear(r, F, [[7.76, 3.0, 1.2, 5.0], [5.6, -0.6, 4.4, 0.9], [5.8, -2.3, 4.0, 0.8]])
	r.board_art(c, "front", 6.0, BR + "drunkin/band_front.png")
	var fronts := [["w1", "z", 6.88, ZF, 3.275, 6.505, 0.55, 2.75, 2]]
	_storefronts(r, "dd_b1_7th", fronts, BR + "drunkin/window.png", 1.5, 0.88, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "donuts", "name": "Drunkin' Donuts", "chain": "drunkin"})
	r.save("dd_b1_7th")
	root.free()

## ========================================================================================================== TACO HELL
## Glorietta hill, n_apt_b1_be: commercial/com_bistro (the old Taqueria La Esquina): inside 11.4 x 13 m, 3.5 m high.
## Front: the door on the right (x 4.76) and a storefront nine metres long; windows down both sides; back: a door.
## From the door: the counter ahead on the right (ORDER HERE, PICK UP) under TACOS, COMBOS, DRINKS; the kitchen behind it;
## the drinks machine and the fire sauce; HOW HOT? (mild ... HELL) and YOUR WAY on the partition; booths down the left
## wall, family tables, two-tops in the long window.
func _tacohell() -> void:
	var s := _start("th_b1_be", 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_bistro"]
	var X0 := -5.7; var X1 := 5.7; var ZB := -6.7; var ZF := 6.35; var F := 0.02; var H := 3.5; var KZ := -2.6
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Tiles141", "Tiles143", Color(1.0, 0.96, 0.9))
	r.mat("floor", "Tiles141", 1.0, Color(0.95, 0.92, 0.98))
	r.mat("wall_purple", "PaintedPlaster017", 2.0, Color(0.42, 0.11, 0.6))
	r.plain("pendant_shade", Color(0.91, 0.12, 0.39), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.85, 0.6), 0.3, 6.0)
	# the partition: the staff doorway, the counter's opening under the menus
	_wall_z(r, "wall_purple", KZ, [[X0, -1.7, F, H], [-0.8, 0.4, F, H], [4.2, X1, F, H], [-1.7, -0.8, 2.2, H], [0.4, 4.2, 2.3, H]])
	r.plate(BR + "starducks/door_staff.png", Vector3(-1.25, F + 2.45, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	for mb: Array in [["menu_tacos", 1.05], ["menu_combos", 2.3], ["menu_drinks", 3.55]]:
		r.plate(BR + "tacohell/%s.png" % mb[0], Vector3(float(mb[1]), 2.85, KZ + 0.07), Vector3(0, 0, 1), 1.22, 0.81)
	r.prop("shop_counter", 1.4, KZ + 0.42, 0.0); r.prop("shop_counter", 3.22, KZ + 0.42, 0.0)
	r.prop("cash_register", 1.15, KZ + 0.38, 180.0, 0.964)
	for cx: float in [1.4, 3.22]: r.plate(BR + "tacohell/counter_front.png", Vector3(cx, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "tacohell/order_here.png", 1.4, KZ + 1.0, 2.4, 1.0, 0.25, H)
	_hang(r, BR + "tacohell/pick_up.png", 3.22, KZ + 1.0, 2.4, 1.0, 0.25, H)
	# ---- the kitchen
	r.prop("kitchen_line", 0.5, ZB + 0.45, 0.0); r.prop("kitchen_line", 2.8, ZB + 0.45, 0.0)
	r.prop("steam_table", 2.3, -3.6, 0.0)
	r.prop("drinks_fridge", -4.6, ZB + 0.42, 0.0)
	r.prop("storage_cabinet", X0 + 0.27, -3.8, 90.0)
	# ---- by the counter: the drinks machine, the fire sauce, HOW HOT?, YOUR WAY, the tray return
	r.prop("soda_fountain", -0.2, KZ + 0.4, 0.0)
	r.plate(BR + "tacohell/notice_sauce.png", Vector3(-0.2, F + 2.0, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.prop("condiment_station", -3.0, KZ + 0.32, 0.0)
	r.plate(BR + "tacohell/how_hot.png", Vector3(-3.0, F + 2.0, KZ + 0.07), Vector3(0, 0, 1), 1.6, 0.6)
	r.plate(BR + "tacohell/phrases.png", Vector3(-5.0, F + 1.9, KZ + 0.07), Vector3(0, 0, 1), 1.1, 0.73)
	r.prop("tray_return_condiment_station", 4.95, KZ + 0.38, 0.0)
	# ---- dining: booths down the left wall, a booth on the right wall, family tables, two-tops in the window
	for bz: float in [-1.0, 1.6]:
		r.prop("restaurant_table", X0 + 0.66, bz, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz + 0.74, 180.0)
	r.prop("restaurant_table", X1 - 0.66, 0.4, 0.0)
	r.prop("booth_bench", X1 - 0.66, -0.34, 0.0); r.prop("booth_bench", X1 - 0.66, 1.14, 180.0)
	for ft: Vector2 in [Vector2(-1.8, 0.3), Vector2(1.6, 1.0)]:
		r.prop("restaurant_table", ft.x, ft.y, 0.0)
		for cx2: float in [ft.x - 0.35, ft.x + 0.35]:
			r.prop("dining_chair", cx2, ft.y - 0.65, 0.0); r.prop("dining_chair", cx2, ft.y + 0.65, 180.0)
	r.prop("high_chair", -0.9, 0.3, -90.0)
	for wx: float in [-4.2, -2.2, -0.2, 1.8]:
		r.prop("cafe_table", wx, ZF - 1.1)
		r.prop("cafe_chair", wx, ZF - 1.65, 0.0); r.prop("cafe_chair", wx, ZF - 0.55, 180.0)
	r.prop("indoor_bin", X1 - 0.25, 2.4)
	r.prop("potted_plant", X0 + 0.3, 4.6)
	for pp: Vector2 in [Vector2(X0 + 0.66, -1.0), Vector2(X0 + 0.66, 1.6), Vector2(-1.8, 0.3), Vector2(1.6, 1.0), Vector2(-1.2, 5.2), Vector2(X1 - 0.66, 0.4)]:
		r.pendant(pp.x, pp.y, H, 0.6, Color(1.0, 0.8, 0.6), 0.9, 4.5)
	r.pendant(2.3, -1.6, H, 0.0, Color(1.0, 0.98, 0.94), 1.0, 5.5, true)
	r.pendant(1.6, -4.6, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	_daylight(r, -1.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[4.76, 2.0, 1.2, 6.0], [2.3, -1.5, 3.6, 1.0], [-1.0, 5.2, 7.0, 1.0]])
	r.board_art(c, "front", 0.0, BR + "tacohell/band_front.png")
	r.board_art(c, "right", 2.4, BR + "tacohell/board_side.png")
	var fronts := [["w1", "z", 6.88, ZF, -5.565, 3.505, 0.55, 2.75, 4]]
	_storefronts(r, "th_b1_be", fronts, BR + "tacohell/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "Taco Hell", "chain": "tacohell"})
	r.save("th_b1_be")
	root.free()

## ================================================================================= OPTION A: THE DESIGNS FITTED (29 Nov)
## Yasin 29 Nov: "Option A" - the chains with no other building of their flagship's model get their design fitted to
## another model: the same brand, the same reading from the door (counter ahead, kitchen behind, booths on the walls; the
## clerk facing the door; the departments under their signs), laid out again for the new walls, doors and windows.

## KFP in the orange corner (i_vc_w600_n1400_ne, the old Shift Canteen): Pizza Hurt's building - inside 11.2 x 12.87 m,
## two doors side by side in the middle, a storefront each side. From the doors: the counter straight ahead under the
## bucket menus, the fryers behind; the drinks and condiments left of it, the tray return right; booths on both walls,
## family tables, the window counter with stools on the left, two-tops on the right.
func _kfp_corner(id := "kfp_ind_ne") -> void:
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_orange_corner"]
	var X0 := -5.6; var X1 := 5.6; var ZB := -6.62; var ZF := 6.25; var F := 0.02; var H := 3.5; var KZ := -3.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Tiles101", "Tiles143", Color(0.98, 0.95, 0.9))
	r.mat("floor", "Tiles141", 1.0, Color(0.95, 0.93, 0.9))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.68, 0.1, 0.12))
	r.mat("bulkhead", "Wood058", 1.0, Color(0.25, 0.12, 0.1))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.plain("pendant_shade", Color(0.7, 0.08, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	# the kitchen wall: the counter's opening (x -2 .. 2) under the menus, the staff doorway (x 2.6 .. 3.5)
	_wall_z(r, "wall_red", KZ, [[X0, -2.0, F, H], [2.0, 2.6, F, H], [3.5, X1, F, H], [-2.0, 2.0, 2.35, H], [2.6, 3.5, 2.2, H]])
	r.plate(BR + "starducks/door_staff.png", Vector3(3.05, F + 2.45, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	for mb: Array in [["menu_buckets", -1.33], ["menu_meals", 0.0], ["menu_sides", 1.33]]:
		r.plate(BR + "kfp/%s.png" % mb[0], Vector3(float(mb[1]), 2.93, KZ + 0.07), Vector3(0, 0, 1), 1.22, 0.81)
	r.prop("shop_counter", -0.92, KZ + 0.42, 0.0); r.prop("shop_counter", 0.92, KZ + 0.42, 0.0)
	r.prop("cash_register", -1.17, KZ + 0.38, 180.0, 0.964); r.prop("cash_register", 0.67, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "kfp/counter_front.png", Vector3(-0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "kfp/counter_plain.png", Vector3(0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "kfp/order_here.png", -0.92, KZ + 1.0, 2.2, 1.0, 0.25, H)
	_hang(r, BR + "kfp/pick_up.png", 0.92, KZ + 1.0, 2.2, 1.0, 0.25, H)
	# ---- the kitchen: the fryers along the back wall, the warming table, the fridge by the staff door, the cabinet
	# (30 Nov, R11 "prop in front of staff door, game wide"): the line stood in front of the back door (x -4.7 .. -3.7): to its right, the warming
	# table along with it
	r.prop("kitchen_line", -2.5, ZB + 0.45, 0.0); r.prop("kitchen_line", -0.2, ZB + 0.45, 0.0)
	r.prop("steam_table", 1.7, -4.6, 0.0)
	r.prop("drinks_fridge", X1 - 0.4, -4.4, -90.0)
	r.prop("storage_cabinet", X0 + 0.27, -4.2, 90.0)
	# ---- by the counter: the drinks machine and the condiments on the left, the tray return on the right
	r.prop("soda_fountain", -2.9, KZ + 0.4, 0.0)
	r.prop("condiment_station", -4.5, KZ + 0.32, 0.0)
	r.plate(BR + "kfp/notice_hot.png", Vector3(-4.5, F + 1.9, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.prop("tray_return_condiment_station", 4.6, KZ + 0.38, 0.0)
	r.plate(BR + "kfp/notice_tray.png", Vector3(4.6, F + 2.0, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# ---- dining: booths on both walls, two family tables, the window counter (left), two-tops (right window)
	for bz: float in [-0.9, 1.7]:
		for side: float in [-1.0, 1.0]:
			var bx := (X0 + 0.66) if side < 0 else (X1 - 0.66)
			r.prop("restaurant_table", bx, bz, 0.0)
			r.prop("booth_bench", bx, bz - 0.74, 0.0); r.prop("booth_bench", bx, bz + 0.74, 180.0)
	for tx: float in [-2.55, 2.55]:
		r.prop("restaurant_table", tx, 3.0, 0.0)
		for cx: float in [tx - 0.35, tx + 0.35]:
			r.prop("dining_chair", cx, 2.35, 0.0); r.prop("dining_chair", cx, 3.65, 180.0)
	r.prop("high_chair", -1.55, 3.0, -90.0)
	r.box("oak", Vector3(-3.95, F + 1.04, ZF - 0.2), Vector3(2.9, 0.05, 0.4))
	for rx: float in [-5.2, -2.7]: r.box("rod", Vector3(rx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [-5.0, -4.0, -3.0]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	for wx: float in [3.0, 4.4]:
		r.prop("cafe_table", wx, ZF - 1.1)
		r.prop("cafe_chair", wx, ZF - 1.65, 0.0); r.prop("cafe_chair", wx, ZF - 0.55, 180.0)
	r.prop("indoor_bin", X0 + 0.25, 3.4)
	r.prop("potted_plant", X1 - 0.3, 3.4)
	for pp: Vector2 in [Vector2(-2.55, 3.0), Vector2(2.55, 3.0), Vector2(X0 + 0.66, 0.4), Vector2(X1 - 0.66, 0.4), Vector2(0.0, -1.9)]:
		r.pendant(pp.x, pp.y, H, 0.6, Color(1.0, 0.82, 0.6), 1.0, 4.5)
	r.pendant(-1.5, -4.8, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	r.pendant(2.6, -4.8, H, 0.0, Color(1.0, 0.98, 0.94), 0.7, 4.5, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 5.5)
	_wear(r, F, [[0.0, 2.0, 2.4, 5.0], [0.0, -2.0, 3.6, 0.9], [-2.2, -4.6, 4.0, 1.0]])
	# ---- outside: the band over both storefronts, the side board, the logos on the corner boards
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.5, 0.06, 0.08))
	r.box("sign_box", Vector3(0.0, 3.41, 7.06), Vector3(11.3, 0.66, 0.12))
	r.plate(BR + "kfp/band_corner.png", Vector3(0.0, 3.41, 7.125), Vector3(0, 0, 1), 11.2, 0.62, true)
	r.board_art(c, "right", 2.4, BR + "kfp/board_side.png")
	r.board_art(c, "right", 7.55, BR + "kfp/logo.png"); r.board_art(c, "left", 7.55, BR + "kfp/logo.png")
	var fronts := [["w1", "z", 6.88, ZF, -5.565, -2.335, 0.55, 2.75, 2], ["w2", "z", 6.88, ZF, 2.325, 5.555, 0.55, 2.75, 2]]
	_storefronts(r, id, fronts, BR + "kfp/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "KFP", "chain": "kfp"})
	r.save(id)
	root.free()

## Burger Kong under the cream stucco flats (n_hs_b2_amber, the old Rosa's Taqueria): the whole ground floor, 18.4 x
## 11.25 m, 2.9 m high (the floor 0.3 up). Front: the door in the middle, two sliders each side; back: the crew door in
## the middle, four windows. From the door: the counter straight ahead under the menus, the kitchen behind; drinks,
## condiments and the tray return to the right of it; booths on both side walls, family tables and two-tops either side
## of the clear aisle, window counters with stools under the four front windows.
func _bk_flats(id := "bk_hs_b2") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["apartments/apt_stucco3_cream"]
	var X0 := -9.2; var X1 := 9.2; var ZB := -5.7; var ZF := 5.55; var F := 0.32; var H := 3.2; var KZ := -2.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Terrazzo005", "Tiles143", Color(1.0, 0.95, 0.86))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.98, 0.92, 0.85))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.72, 0.16, 0.12))
	r.mat("wains", "Wood058", 1.0, Color(0.42, 0.24, 0.14))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.plain("pendant_shade", Color(0.75, 0.15, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	# the kitchen wall: the counter's opening (x -2 .. 2) with the menus over it, the staff door at x -3.9 .. -3.0
	_wall_z(r, "wall_red", KZ, [[X0, -3.9, F, H], [-3.0, -2.0, F, H], [2.0, X1, F, H], [-3.9, -3.0, F + 2.1, H], [-2.0, 2.0, F + 2.0, H]])
	r.plate(BR + "starducks/door_staff.png", Vector3(-3.45, F + 2.35, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	for mb: Array in [["menu_burgers", -1.33], ["menu_sides", 0.0], ["menu_kids", 1.33]]:
		r.plate(BR + "burgerkong/%s.png" % mb[0], Vector3(float(mb[1]), F + 2.44, KZ + 0.07), Vector3(0, 0, 1), 1.22, 0.81)
	r.prop("shop_counter", -0.92, KZ + 0.42, 0.0); r.prop("shop_counter", 0.92, KZ + 0.42, 0.0)
	r.prop("cash_register", -1.17, KZ + 0.38, 180.0, 0.964); r.prop("cash_register", 0.67, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "burgerkong/counter_front.png", Vector3(-0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "burgerkong/counter_plain.png", Vector3(0.92, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "burgerkong/order_here.png", -0.92, KZ + 1.0, F + 1.95, 1.0, 0.25, H)
	_hang(r, BR + "burgerkong/pick_up.png", 0.92, KZ + 1.0, F + 1.95, 1.0, 0.25, H)
	# ---- the kitchen: two lines either side of the crew door, the warming table, fridges between the windows
	r.prop("kitchen_line", -1.5, ZB + 0.45, 0.0); r.prop("kitchen_line", 1.5, ZB + 0.45, 0.0)
	r.prop("steam_table", 1.4, -3.6, 0.0)
	r.prop("drinks_fridge", 5.4, ZB + 0.42, 0.0); r.prop("drinks_fridge", -5.4, ZB + 0.42, 0.0)
	r.prop("storage_cabinet", X1 - 0.27, -4.0, -90.0)
	r.prop("wall_shelf", X0 + 0.18, -4.0, 90.0)
	r.prop("box_stack", 7.4, -4.6, 10.0)
	r.plate(BR + "traderjoses/notice_staff.png", Vector3(0.0, F + 2.25, ZB + 0.02), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- right of the counter, on the way out: drinks, condiments, the tray return; the wifi notice on the left
	r.prop("soda_fountain", 2.75, KZ + 0.4, 0.0)
	r.prop("condiment_station", 3.9, KZ + 0.32, 0.0)
	r.prop("tray_return_condiment_station", 5.05, KZ + 0.38, 0.0)
	r.plate(BR + "burgerkong/notice_tray.png", Vector3(5.05, F + 1.8, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	r.plate(BR + "burgerkong/notice_wifi.png", Vector3(-5.6, F + 1.6, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# ---- booths on both side walls, the day's posters over them
	for bz: float in [-0.6, 2.0]:
		for bx: float in [X0 + 0.66, X1 - 0.66]:
			r.prop("restaurant_table", bx, bz, 0.0)
			r.prop("booth_bench", bx, bz - 0.74, 0.0); r.prop("booth_bench", bx, bz + 0.74, 180.0)
	r.plate(BR + "burgerkong/poster_kong.png", Vector3(X0 + 0.02, F + 1.55, 0.7), Vector3(1, 0, 0), 0.6, 0.84)
	r.plate(BR + "burgerkong/poster_meal.png", Vector3(X1 - 0.02, F + 1.55, 0.7), Vector3(-1, 0, 0), 0.6, 0.84)
	# ---- family tables (a high chair at one), two-tops by the aisle
	for ft: Vector2 in [Vector2(-6.0, -0.4), Vector2(-6.0, 2.2), Vector2(6.0, -0.4), Vector2(6.0, 2.2)]:
		r.prop("restaurant_table", ft.x, ft.y, 0.0)
		for cx: float in [ft.x - 0.35, ft.x + 0.35]:
			r.prop("cafe_chair", cx, ft.y - 0.62, 0.0); r.prop("cafe_chair", cx, ft.y + 0.62, 180.0)
	r.prop("high_chair", -5.0, 2.2, -90.0)
	for tt: float in [-3.4, 3.4]:
		r.prop("cafe_table", tt, 0.9)
		r.prop("cafe_chair", tt, 0.35, 0.0); r.prop("cafe_chair", tt, 1.45, 180.0)
	# ---- window counters with stools under the front windows, facing out
	for wc: Vector2 in [Vector2(-8.6, -2.3), Vector2(2.3, 8.6)]:
		r.box("oak", Vector3((wc.x + wc.y) * 0.5, F + 1.04, ZF - 0.2), Vector3(wc.y - wc.x, 0.05, 0.4))
		for rx: float in [wc.x + 0.3, wc.y - 0.3]: r.box("rod", Vector3(rx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [-8.0, -7.0, -4.0, -3.0, 3.0, 4.0, 7.0, 8.0]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	r.prop("indoor_bin", -1.6, ZF - 0.25)
	r.prop("potted_plant", X0 + 0.3, 4.9); r.prop("potted_plant", X1 - 0.3, 4.9)
	# ---- light
	for pp: Vector2 in [Vector2(-6.0, -0.4), Vector2(-6.0, 2.2), Vector2(6.0, -0.4), Vector2(6.0, 2.2), Vector2(-3.4, 0.9), Vector2(3.4, 0.9), Vector2(X0 + 0.66, 0.7), Vector2(X1 - 0.66, 0.7)]:
		r.pendant(pp.x, pp.y, H, 0.5, Color(1.0, 0.82, 0.6), 0.9, 4.5)
	r.pendant(0.0, -1.4, H, 0.0, Color(1.0, 0.98, 0.94), 1.0, 5.5, true)
	r.pendant(-2.0, -4.0, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	r.pendant(3.0, -4.0, H, 0.0, Color(1.0, 0.98, 0.94), 0.7, 4.5, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 2.0, 1.6, 7.0], [1.8, -1.6, 7.0, 1.0], [0.0, -3.6, 6.0, 1.2]])
	# ---- outside: a sign each side of the door between the windows' heads and the balconies; the pictures on the sliders
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.55, 0.12, 0.08))
	for sx2: float in [-5.2, 5.2]:
		r.box("sign_box", Vector3(sx2, 2.9, 6.06), Vector3(7.8, 0.7, 0.12))
		r.plate(BR + "burgerkong/band_wide.png", Vector3(sx2, 2.9, 6.125), Vector3(0, 0, 1), 7.7, 0.68, true)
	var fronts := [["s1", "z", 5.9, ZF, -4.25, -2.45, 1.15, 2.45, 1], ["s2", "z", 5.9, ZF, 2.45, 4.25, 1.15, 2.45, 1],
		["s3", "z", 5.9, ZF, -8.35, -6.55, 1.15, 2.45, 1], ["s4", "z", 5.9, ZF, 6.55, 8.35, 1.15, 2.45, 1]]
	_storefronts(r, id, fronts, BR + "burgerkong/window.png", 1.0, 0.59, 1.8)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "Burger Kong", "chain": "burgerkong"})
	r.save(id)
	root.free()

## 6 Seven under the cream stucco flats (n_hs_b6_ninth, the old Hilltop Market): 18.4 x 11.25 m, 2.9 m high. From the
## door: the clerk behind his counter on the right between the windows, facing the door, the cigarettes behind him; the
## coffee and the roller grill on the right wall, the donuts; four runs of aisles under their signs; the cold drinks along
## the back wall between the windows; the ice by the left wall; the stock room behind a navy partition at the back right.
func _six_seven_flats(id := "ss_hs_b6") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["apartments/apt_stucco3_cream"]
	var X0 := -9.2; var X1 := 9.2; var ZB := -5.7; var ZF := 5.55; var F := 0.32; var H := 3.2; var PZ := -3.4; var PX := 0.9
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Tiles141", "Concrete034", Color(0.97, 0.97, 0.95))
	r.mat("floor", "Tiles141", 1.2, Color(0.93, 0.93, 0.9))
	r.mat("sfloor", "Concrete034", 2.0, Color(0.8, 0.8, 0.78))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.16, 0.22, 0.45))
	r.mat("wall_low", "Wood058", 1.0, Color(0.3, 0.3, 0.32))
	r.plain("pendant_shade", Color(0.1, 0.12, 0.2), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.95, 0.85), 0.3, 6.0)
	# the stock room: a navy partition from x PX to the right wall, its staff door at x 6.0 .. 6.9
	_wall_z(r, "wall_navy", PZ, [[PX, 6.0, F, H], [6.9, X1, F, H], [6.0, 6.9, F + 2.1, H]])
	_wall_x(r, "wall_navy", PX, [[ZB, PZ, F, H]])
	r.flat("sfloor", PX + 0.06, ZB, X1, PZ - 0.06, F + 0.002)
	r.plate(BR + "starducks/door_staff.png", Vector3(6.45, F + 2.35, PZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	# ---- the clerk's counter between the right windows, facing into the store; the cigarettes behind him
	r.prop("checkout_counter", 5.4, 3.6, 0.0)
	r.prop("cash_register", 5.75, 3.65, 0.0, 0.95)
	r.prop("sideboard", 5.4, ZF - 0.27, 180.0)
	r.prop("cigarette_cabinet", 5.4, ZF - 0.19, 180.0, 0.85)
	r.box("wall_low", Vector3(6.56, F + 0.55, 4.67), Vector3(0.1, 1.1, 1.36))
	r.plate(BR + "6seven/notice_id.png", Vector3(5.4, F + 2.3, ZF - 0.02), Vector3(0, 0, -1), 0.8, 0.4)
	r.plate(BR + "6seven/pay_here.png", Vector3(5.4, H - 0.45, 3.15), Vector3(0, 0, 1), 1.2, 0.3, false, true)
	for rx: float in [4.9, 5.9]: r.box("rod", Vector3(rx, H - 0.15, 3.15), Vector3(0.012, 0.3, 0.012))
	# ---- the hot bar on the right wall, the donuts; the ATM and lottery by the door, the baskets, the ice, a bin
	r.prop("coffee_station_roller_grill", X1 - 0.36, 1.2, -90.0)
	r.plate(BR + "6seven/poster_coffee.png", Vector3(X1 - 0.02, F + 2.1, 0.8), Vector3(-1, 0, 0), 0.5, 0.7)
	r.plate(BR + "6seven/poster_hotdog.png", Vector3(X1 - 0.02, F + 2.1, 1.6), Vector3(-1, 0, 0), 0.5, 0.7)
	r.prop("donut_display_rack", X1 - 0.33, -0.4, -90.0)
	r.prop("lottery_atm_stand", 1.6, ZF - 0.31, 180.0)
	r.prop("shopping_basket_stack", -1.4, ZF - 0.3)
	r.prop("ice_merchandiser", X0 + 0.42, 1.2, 90.0)
	r.plate(BR + "6seven/poster_ice.png", Vector3(X0 + 0.02, F + 2.1, 1.2), Vector3(1, 0, 0), 0.5, 0.7)
	r.prop("indoor_bin", -5.4, ZF - 0.25)
	r.plate(BR + "6seven/notice_shoes.png", Vector3(-1.4, F + 2.0, ZF - 0.02), Vector3(0, 0, -1), 0.7, 0.35)
	r.plate(BR + "6seven/notice_thanks.png", Vector3(1.6, F + 2.2, ZF - 0.02), Vector3(0, 0, -1), 0.6, 0.3)
	# ---- the aisles: four runs of two double-sided gondolas under their signs; magazines and a bargain bin at the ends
	for ar: Array in [[-6.2, "aisle_snacks"], [-4.0, "aisle_food"], [-1.8, "aisle_home"], [2.8, "aisle_snacks"]]:
		var ax := float(ar[0])
		r.prop("gondola_aisle", ax, -1.9, 90.0); r.prop("gondola_aisle", ax, -0.68, 90.0)
		r.plate(BR + "6seven/%s.png" % ar[1], Vector3(ax, H - 0.4, -1.3), Vector3(0, 0, 1), 1.2, 0.3, false, true)
		r.box("rod", Vector3(ax - 0.5, H - 0.12, -1.3), Vector3(0.012, 0.24, 0.012)); r.box("rod", Vector3(ax + 0.5, H - 0.12, -1.3), Vector3(0.012, 0.24, 0.012))
	r.prop("magazine_rack", -1.8, 0.17, 0.0)
	r.prop("bargain_bin", -4.0, 0.4, 0.0)
	# ---- the cold drinks along the back wall between the windows (left of the crew door), DRINKS over them
	for fx: float in [-8.65, -6.46, -5.68, -4.9, -2.36, -1.58]: r.prop("drinks_fridge", fx, ZB + 0.39, 0.0)
	r.plate(BR + "6seven/aisle_drinks.png", Vector3(-5.68, F + 2.3, ZB + 0.02), Vector3(0, 0, 1), 2.0, 0.5)
	for lz: float in [-1.8, -0.6]: r.prop("grocery_shelf", X0 + 0.24, lz, 90.0)
	r.prop("chest_freezer", X1 - 0.38, -2.2, -90.0)
	r.prop("grocery_shelf", 2.0, PZ + 0.3, 0.0); r.prop("grocery_shelf", 3.2, PZ + 0.3, 0.0)
	r.prop("security_mirror", X0 + 0.25, ZB + 0.25, 45.0, 2.2)
	# ---- the stock room
	r.prop("pallet_racking", 5.0, ZB + 0.62, 0.0)
	r.prop("box_stack", 2.0, -4.6, 15.0); r.prop("box_open", 8.3, -4.3, -20.0)
	r.prop("wall_shelf", X1 - 0.18, -4.9, -90.0)
	# ---- light
	for lp: Vector2 in [Vector2(-6.2, -1.3), Vector2(-4.0, -1.3), Vector2(-1.8, -1.3), Vector2(2.8, -1.3), Vector2(-4.0, 2.4), Vector2(0.0, 2.4), Vector2(5.4, 3.9), Vector2(7.6, 0.6)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 6.0, true)
	r.pendant(5.0, -4.6, H, 0.0, Color(0.95, 0.97, 1.0), 0.8, 4.5, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 3.5, 1.6, 4.0], [3.0, 2.8, 5.0, 1.0], [-3.0, -1.3, 0.9, 2.6], [-0.6, -1.3, 0.9, 2.6], [-4.0, -4.3, 8.0, 0.9]])
	# ---- outside
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.1, 0.16, 0.36))
	for sx2: float in [-5.2, 5.2]:
		r.box("sign_box", Vector3(sx2, 2.9, 6.06), Vector3(7.8, 0.7, 0.12))
		r.plate(BR + "6seven/band_wide.png", Vector3(sx2, 2.9, 6.125), Vector3(0, 0, 1), 7.7, 0.68, true)
	var fronts := [["s1", "z", 5.9, ZF, -4.25, -2.45, 1.15, 2.45, 1], ["s2", "z", 5.9, ZF, 2.45, 4.25, 1.15, 2.45, 1],
		["s3", "z", 5.9, ZF, -8.35, -6.55, 1.15, 2.45, 1], ["s4", "z", 5.9, ZF, 6.55, 8.35, 1.15, 2.45, 1]]
	_storefronts(r, id, fronts, BR + "6seven/window.png", 1.0, 0.62, 1.8)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "corner_shop", "name": "6 Seven", "chain": "6seven"})
	r.save(id)
	root.free()

## Old Gravy under the beach condos (n_hs_b3_amber, the old Swim & Sun): 17.4 x 10.25 m, 2.9 m high. Front: the door in
## the middle, two sliders each side (mannequins in them, looking out); the stock room behind a navy partition at the
## back. From the door: SALE bins either side of the way in; WOMEN on the left with the fitting rooms and the clothes
## words at the back; MEN in the middle right with the T-shirt walls; the tills on the right, KIDS and the boots by the
## right wall.
func _old_gravy_condo(id := "og_hs_b3") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["apartments/apt_beach_condo"]
	# (30 Nov, R11 "wall built on a window"): the stock room's partition at z -3.0 ended in both side walls' windows
	# (z -3.5 .. -2.3): at z -3.6, the manager's desk out of its doorway with it
	var X0 := -8.7; var X1 := 8.7; var ZB := -5.2; var ZF := 5.05; var F := 0.32; var H := 3.2; var PZ := -3.6
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "WoodFloor034", "Concrete034", Color(0.97, 0.97, 0.96))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.92, 0.86, 0.78))
	r.mat("bfloor", "Concrete034", 3.0, Color(0.75, 0.75, 0.73))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.05, 0.17, 0.36))
	_wall_z(r, "wall_navy", PZ, [[X0, 5.4, F, H], [6.3, X1, F, H], [5.4, 6.3, F + 2.1, H]])
	r.plate(BR + "oldgravy/notice_staff.png", Vector3(5.85, F + 2.35, PZ + 0.07), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- the windows: mannequins looking out, a plinth between each pair of windows
	for mx: float in [-7.6, -6.6, -3.7, -2.8, 2.8, 3.7, 6.6, 7.6]: r.prop("mannequin", mx, ZF - 0.55, 0.0)
	for px: float in [-5.15, 5.15]: r.prop("display_plinth", px, ZF - 0.5)
	# ---- SALE bins either side of the way in
	for bx: Vector2 in [Vector2(-1.8, 3.0), Vector2(1.8, 3.0)]: r.prop("bargain_bin", bx.x, bx.y)
	_hang(r, BR + "oldgravy/dept_sale.png", 0.0, 3.0, F + 2.2, 1.2, 0.3, H)
	# ---- the tills on the right, the clerks between them and the windows
	for tx: float in [4.6, 6.42]:
		r.prop("shop_counter", tx, 1.8, 180.0)
		r.plate(BR + "oldgravy/counter_front.png", Vector3(tx, F + 0.5, 1.455), Vector3(0, 0, -1), 1.82, 0.95)
	r.prop("cash_register", 4.85, 1.84, 0.0, 0.964)
	_hang(r, BR + "oldgravy/checkout.png", 5.5, 1.0, F + 2.2, 1.4, 0.35, H)
	# ---- WOMEN (left): rails, a folded table; the fitting rooms against the partition, the words beside them
	for wx: float in [-6.8, -4.4]:
		for wz: float in [1.6, -0.9]: r.prop("clothes_rack", wx, wz, 0.0)
	r.prop("folded_stack_table", -2.6, 0.4)
	_hang(r, BR + "oldgravy/dept_women.png", -5.6, 0.35, F + 2.2, 1.2, 0.3, H)
	for fx: float in [-7.9, -6.76, -5.62]: r.prop("fitting_room", fx, PZ + 0.74, 0.0)
	r.plate(BR + "oldgravy/fitting.png", Vector3(-6.76, F + 2.45, PZ + 0.07), Vector3(0, 0, 1), 1.4, 0.35)
	r.prop("mirror_rect", X0 + 0.04, 0.4, 90.0, 0.7)
	r.plate(BR + "oldgravy/words.png", Vector3(-4.0, F + 1.5, PZ + 0.07), Vector3(0, 0, 1), 1.6, 0.8)
	r.plate(BR + "oldgravy/phrases.png", Vector3(-2.3, F + 1.5, PZ + 0.07), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(BR + "oldgravy/sizes.png", Vector3(-0.9, F + 1.5, PZ + 0.07), Vector3(0, 0, 1), 1.2, 0.8)
	# ---- MEN (middle right): rails, the T-shirt walls on the partition
	for mx2: float in [1.6, 3.6]: r.prop("clothes_rack", mx2, -0.6, 0.0)
	for tw: float in [1.0, 2.6, 4.2]: r.prop("tshirt_wall", tw, PZ + 0.24, 0.0)
	_hang(r, BR + "oldgravy/dept_men.png", 2.6, -0.6, F + 2.2, 1.2, 0.3, H)
	r.plate(BR + "oldgravy/poster_jeans.png", Vector3(0.4, F + 1.5, PZ + 0.07), Vector3(0, 0, 1), 0.6, 0.84)
	# ---- KIDS and the boots by the right wall
	r.prop("clothes_rack", 6.8, -1.7, 0.0)
	r.prop("folded_stack_table", 6.6, 0.0)
	r.prop("boot_display_wall", X1 - 0.17, -1.0, -90.0)
	_hang(r, BR + "oldgravy/dept_kids.png", 6.8, -0.85, F + 2.2, 1.2, 0.3, H)
	r.plate(BR + "oldgravy/poster_sale.png", Vector3(X1 - 0.02, F + 1.5, 1.2), Vector3(-1, 0, 0), 0.6, 0.84)
	r.prop("potted_plant", X0 + 0.35, 3.0); r.prop("indoor_bin", X1 - 0.3, 3.0)
	r.prop("shopping_basket_stack", 1.8, ZF - 0.3)
	# ---- the stock room: new stock on rails, cabinets, the manager's desk by the back door
	for gx: float in [-6.5, -3.6, 3.0]: r.prop("garment_rail", gx, -4.1, 0.0)
	r.prop("storage_cabinet", X0 + 0.26, -4.1, 90.0)
	r.prop("office_desk", 7.6, -4.2, 180.0); r.prop("office_chair", 7.6, -4.85, 0.0)
	# ---- light
	for lp: Vector2 in [Vector2(-5.6, 0.4), Vector2(-5.6, 3.0), Vector2(0.0, 1.6), Vector2(2.6, -1.0), Vector2(5.5, 2.6), Vector2(6.8, -1.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.95), 0.9, 6.0, true)
	r.pendant(-3.0, -4.1, H, 0.0, Color(1.0, 0.98, 0.95), 0.7, 5.0, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 3.0, 1.6, 4.0], [3.0, 1.0, 6.0, 1.0], [-3.0, -2.0, 8.0, 1.0]])
	# ---- outside
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.0, 0.14, 0.32))
	for sx2: float in [-4.85, 4.85]:
		r.box("sign_box", Vector3(sx2, 2.88, 5.56), Vector3(7.1, 0.7, 0.12))
		r.plate(BR + "oldgravy/band_wide.png", Vector3(sx2, 2.88, 5.625), Vector3(0, 0, 1), 7.0, 0.68, true)
	var fronts := [["s1", "z", 5.4, ZF, -4.13, -2.33, 1.15, 2.45, 1], ["s2", "z", 5.4, ZF, 2.32, 4.12, 1.15, 2.45, 1],
		["s3", "z", 5.4, ZF, -7.98, -6.18, 1.15, 2.45, 1], ["s4", "z", 5.4, ZF, 6.17, 7.97, 1.15, 2.45, 1]]
	_storefronts(r, id, fronts, BR + "oldgravy/window.png", 1.0, 0.59, 1.8)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "clothes", "name": "Old Gravy", "chain": "oldgravy"})
	r.save(id)
	root.free()

## Burger Kong in a bay of the Crown Plaza strip mall (m_nw, the old Cove Kitchen): x 6.0 .. 14.37 of the mall, 8.37 x
## 11 m, 3.6 m high; the side walls are the neighbours' (no openings cut). Front: the storefront to the ground (x 6.3 ..
## 12.0) and the door at its right end (x 13.3); back: the crew door (x 11.9). From the door: the counter at the back
## under the menus, the kitchen behind it; booths on the left wall, a family table, the window counter on the parking.
func _bk_strip(id := "bk_m_nw") -> void:
	var s := _start(id, 0.02); var r: R = s[0]; var e: Dictionary = s[1]
	var c: Dictionary = rc["commercial/com_strip_mall_l"]
	var X0 := 6.0; var X1 := 14.37; var ZB := -9.6; var ZF := 1.4; var F := 0.02; var H := 3.6; var KZ := -6.2
	_shell(r, c, X0, X1, ZB, ZF, F, H, KZ, "Terrazzo005", "Tiles143", Color(1.0, 0.95, 0.86), {"front": true, "back": true})
	r.mat("floor", "Terrazzo005", 2.0, Color(0.98, 0.92, 0.85))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.72, 0.16, 0.12))
	r.mat("oak", "Wood058", 1.0, Color(0.7, 0.5, 0.3))
	r.plain("pendant_shade", Color(0.75, 0.15, 0.1), 0.4); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	_wall_z(r, "wall_red", KZ, [[X0, 8.4, F, H], [11.6, 12.6, F, H], [13.5, X1, F, H], [8.4, 11.6, 2.35, H], [12.6, 13.5, 2.2, H]])
	r.plate(BR + "starducks/door_staff.png", Vector3(13.05, F + 2.45, KZ + 0.07), Vector3(0, 0, 1), 0.42, 0.28)
	for mb: Array in [["menu_burgers", 8.7], ["menu_sides", 10.0], ["menu_kids", 11.3]]:
		r.plate(BR + "burgerkong/%s.png" % mb[0], Vector3(float(mb[1]), 2.95, KZ + 0.07), Vector3(0, 0, 1), 1.22, 0.81)
	r.prop("shop_counter", 9.09, KZ + 0.42, 0.0); r.prop("shop_counter", 10.91, KZ + 0.42, 0.0)
	r.prop("cash_register", 8.84, KZ + 0.38, 180.0, 0.964); r.prop("cash_register", 10.66, KZ + 0.38, 180.0, 0.964)
	r.plate(BR + "burgerkong/counter_front.png", Vector3(9.09, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	r.plate(BR + "burgerkong/counter_plain.png", Vector3(10.91, F + 0.5, KZ + 0.765), Vector3(0, 0, 1), 1.82, 0.95)
	_hang(r, BR + "burgerkong/order_here.png", 9.09, KZ + 1.0, 2.25, 1.0, 0.25, H)
	_hang(r, BR + "burgerkong/pick_up.png", 10.91, KZ + 1.0, 2.25, 1.0, 0.25, H)
	# ---- the kitchen
	r.prop("kitchen_line", 7.4, ZB + 0.45, 0.0); r.prop("kitchen_line", 9.7, ZB + 0.45, 0.0)
	r.prop("steam_table", 10.0, -7.4, 0.0)
	r.prop("drinks_fridge", X1 - 0.4, -8.6, -90.0)
	r.prop("storage_cabinet", X0 + 0.27, -7.4, 90.0)
	r.plate(BR + "traderjoses/notice_staff.png", Vector3(11.86, F + 2.45, ZB + 0.02), Vector3(0, 0, 1), 0.5, 0.25)
	# ---- by the counter: condiments on the left, drinks on the right, the tray return on the way out
	r.prop("condiment_station", 7.0, KZ + 0.32, 0.0)
	r.prop("soda_fountain", 12.15, KZ + 0.4, 0.0)
	r.prop("tray_return_condiment_station", X1 - 0.38, -1.3, -90.0)
	r.plate(BR + "burgerkong/notice_tray.png", Vector3(X1 - 0.02, F + 2.0, -1.3), Vector3(-1, 0, 0), 0.6, 0.3)
	r.plate(BR + "burgerkong/notice_wifi.png", Vector3(7.6, F + 1.8, KZ + 0.07), Vector3(0, 0, 1), 0.6, 0.3)
	# ---- dining: booths on the left wall, one on the right at the back, a family table, a two-top, the window counter
	for bz: float in [-4.0, -1.4]:
		r.prop("restaurant_table", X0 + 0.66, bz, 0.0)
		r.prop("booth_bench", X0 + 0.66, bz - 0.74, 0.0); r.prop("booth_bench", X0 + 0.66, bz + 0.74, 180.0)
	r.prop("restaurant_table", X1 - 0.66, -3.5, 0.0)      # (forward of the staff door's way in)
	r.prop("booth_bench", X1 - 0.66, -4.24, 0.0); r.prop("booth_bench", X1 - 0.66, -2.76, 180.0)
	r.prop("restaurant_table", 10.0, -2.8, 0.0)
	for cx: float in [9.65, 10.35]:
		r.prop("cafe_chair", cx, -3.42, 0.0); r.prop("cafe_chair", cx, -2.18, 180.0)
	r.prop("high_chair", 11.0, -2.8, -90.0)
	r.prop("cafe_table", 9.4, -0.7)
	r.prop("cafe_chair", 9.4, -1.25, 0.0); r.prop("cafe_chair", 9.4, -0.15, 180.0)
	r.box("oak", Vector3(9.15, F + 1.04, ZF - 0.2), Vector3(5.5, 0.05, 0.4))
	for rx: float in [6.7, 11.6]: r.box("rod", Vector3(rx, F + 0.52, ZF - 0.08), Vector3(0.04, 1.0, 0.04))
	for sx: float in [7.0, 8.0, 9.0, 10.0, 11.0]: r.prop("bar_stool", sx, ZF - 0.7, 0.0)
	r.plate(BR + "burgerkong/poster_kong.png", Vector3(X0 + 0.02, F + 1.75, -2.7), Vector3(1, 0, 0), 0.6, 0.84)
	r.plate(BR + "burgerkong/poster_meal.png", Vector3(X1 - 0.02, F + 1.75, -3.5), Vector3(-1, 0, 0), 0.6, 0.84)
	r.prop("indoor_bin", 12.0, ZF - 0.25)
	r.prop("potted_plant", X0 + 0.3, -5.6)
	# ---- light
	for pp: Vector2 in [Vector2(X0 + 0.66, -4.0), Vector2(X0 + 0.66, -1.4), Vector2(X1 - 0.66, -3.5), Vector2(10.0, -2.8), Vector2(9.4, -0.7)]:
		r.pendant(pp.x, pp.y, H, 0.6, Color(1.0, 0.82, 0.6), 1.0, 4.5)
	r.pendant(10.0, -5.4, H, 0.0, Color(1.0, 0.98, 0.94), 1.0, 5.5, true)
	r.pendant(9.0, -8.0, H, 0.0, Color(1.0, 0.98, 0.94), 0.9, 5.0, true)
	_daylight(r, 9.2, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[13.2, -1.0, 1.4, 4.6], [10.0, -5.2, 4.0, 1.0], [9.0, -8.0, 5.0, 1.2]])
	# ---- outside: the box sign on the parapet over the arcade's roof (the wall under the arcade has 0.23 m between the
	# storefront head and the arcade ceiling at 3.35, and is hidden from the car park); the picture on the glass
	r.mat("sign_box", "PaintedPlaster017", 1.0, Color(0.55, 0.12, 0.08))
	r.box("sign_box", Vector3(10.18, 4.6, 2.06), Vector3(8.2, 0.68, 0.12))
	r.plate(BR + "burgerkong/band_strip.png", Vector3(10.18, 4.6, 2.125), Vector3(0, 0, 1), 8.1, 0.66, true)
	var fronts := [["w1", "z", 1.88, ZF, 6.28, 12.04, 0.55, 2.75, 3]]
	_storefronts(r, id, fronts, BR + "burgerkong/window.png", 1.7, 1.0, 1.7)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "fast_food", "name": "Burger Kong", "chain": "burgerkong"})
	r.save(id)
	root.free()

## ============================================================================================ THE HERO PLACES (29 Nov)
## Yasin 29 Nov: "Build the hotel rooms, hospital ward and main lobby, indoors of hero locations too ... then work
## nonstop until everything is done other than the bake". Each is the building's ground floor, made by hand from the
## kit's props; the boards from brand_art.py heroes() (brands/heroes/<place>_*.png), each with its A1 words.
const HB := BR + "heroes/"

func _cm(model: String) -> Dictionary:
	return rc[model] if rc.has(model) else _contract_any(model)

func _frame_wall(r: R, base: String, x: float, z: float, yaw: float, y := 1.4) -> void:
	r.prop(base, x, z, yaw, y)

## ------------------------------------------------------------------------------------------------------- HOTEL BEL
## The beach, n_hs_b4_amber: landmarks/lmk_hotel_bel, the grand old hotel. Its ground floor behind the 6.9 m frontage:
## 34.5 x 14.5 m, 3.7 m high (the floor 0.5 up); the main door (x -0.97) in the porch bay, the west door into the Crown
## Room, the east door into the rooms' corridor, the back door to the beach. From the main door: the lounge on the left
## round its rug, the reception desk at the back right with the keys behind it, the bell cart; the Crown Room through
## the arch on the left (the bar along the west wall, tables); on the right past the pillars the corridor of the east
## wing (ROOMS 101 - 110) and the door of room 101: the bed against the east wall, the dresser and TV, two armchairs at
## the windows, the desk; its bathroom at the back (the tub, the basin, the toilet).
func _hotel_bel(id := "hb_hs_b4") -> void:
	var s := _start(id, 0.52); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("landmarks/lmk_hotel_bel")
	# (30 Nov, R11 "wall built on a window ... game wide"): room 101's wall (x 10.0) ended in the back window (x 9.83 ..
	# 11.03) - at 11.15 it meets neither the front windows nor the back ones; its bathroom's wall (z -4.2) ended in the
	# shut patio doors (z -4.25 .. -2.75) - at -4.4
	var X0 := -18.2; var X1 := 16.3; var ZB := -7.75; var ZF := 6.75; var F := 0.52; var H := 4.2; var RX := 11.15; var BZ := -4.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "WoodFloor034", Color(0.97, 0.94, 0.86))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.78, 0.6, 0.42))
	r.mat("wains", "Wood058", 1.0, Color(0.36, 0.22, 0.13))
	r.mat("wall_wood", "Wood058", 1.0, Color(0.4, 0.25, 0.15))
	r.mat("wall_room", "PaintedPlaster017", 2.0, Color(0.93, 0.9, 0.82))
	r.mat("wall_col", "PaintedPlaster017", 1.0, Color(0.98, 0.97, 0.94))
	r.mat("tile", "Tiles143", 1.0, Color(0.95, 0.95, 0.95))
	r.plain("pendant_shade", Color(0.85, 0.72, 0.35), 0.3); r.plain("pendant_cord", Color(0.2, 0.16, 0.08), 0.5); r.plain("bulb", Color(1, 0.88, 0.65), 0.3, 6.0)
	for wz: Array in [[X0, 1.0], [RX, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.5, (ZB + ZF) * 0.5), Vector3(0.03, 1.0, ZF - ZB))
	# ---- the Crown Room's wall (dark wood): the arch to the lobby (z -2 .. 3)
	# (30 Nov, R11 "wall built on a window"): it stood at x -6.0, in the front and the back windows (x -6.97 .. -5.77):
	# at x -7.1, its sign and the menu with it
	_wall_x(r, "wall_wood", -7.1, [[ZB, -2.0, F, H], [3.0, ZF, F, H], [-2.0, 3.0, F + 2.9, H]])
	_hang(r, HB + "hb_crown_room.png", -7.7, 0.5, F + 2.6, 1.4, 0.35, H, false)
	r.plate(HB + "hb_menu.png", Vector3(-7.18, F + 1.6, -4.5), Vector3(-1, 0, 0), 1.2, 0.8)
	r.prop("bar_counter", X0 + 1.5, -4.75, 90.0); r.prop("bar_counter", X0 + 1.5, -2.45, 90.0)
	r.prop("wine_backbar", X0 + 0.25, -3.6, 90.0)
	r.prop("beer_taps", X0 + 1.5, -4.4, 90.0, 1.05)
	for bz: float in [-5.2, -4.2, -3.2, -2.2]: r.prop("bar_stool", X0 + 2.5, bz, -90.0)
	for tb: Vector2 in [Vector2(-13.2, -5.4), Vector2(-9.8, -5.4), Vector2(-13.2, -0.6), Vector2(-9.8, -0.6), Vector2(-13.6, 3.4), Vector2(-8.2, 3.4)]:
		r.prop("restaurant_table", tb.x, tb.y, 0.0)
		for cx: float in [tb.x - 0.35, tb.x + 0.35]:
			r.prop("dining_chair", cx, tb.y - 0.65, 0.0); r.prop("dining_chair", cx, tb.y + 0.65, 180.0)
	r.prop("potted_plant", -6.5, ZF - 0.35); r.prop("potted_plant", X0 + 0.35, ZF - 0.35)
	# ---- the lobby: the lounge round its rug (west), the reception at the back right, the bell cart, the palms
	r.prop("rug_living_mcm", -4.2, 2.0, 90.0)
	r.prop("sofa_3seat", -5.4, 2.0, 90.0)
	r.prop("coffee_table", -4.2, 2.0, 90.0)
	r.prop("lounge_chair", -3.0, 1.2, -90.0); r.prop("lounge_chair", -3.0, 2.8, -90.0)
	r.prop("floor_lamp", -5.5, 0.4)
	r.prop("reception_desk", 2.4, -5.6, 0.0)
	r.prop("key_rack_wall", 2.4, ZB + 0.09, 0.0, 1.3)
	_hang(r, HB + "hb_reception.png", 2.4, -4.4, F + 2.7, 1.4, 0.35, H)
	r.plate(HB + "hb_checkin.png", Vector3(3.0, F + 1.7, ZB + 0.02), Vector3(0, 0, 1), 0.7, 0.35)      # (30 Nov, R11 poster on a window: was x 4.6, over the window x 3.83 - 5.03)
	r.plate(HB + "hb_words.png", Vector3(-3.9, F + 1.6, ZB + 0.02), Vector3(0, 0, 1), 1.5, 1.0)
	r.prop("luggage_cart", 5.6, -3.4, 90.0)
	r.prop("brochure_rack", -5.4, ZB + 0.3, 0.0)
	for pc: Vector2 in [Vector2(4.6, -2.4), Vector2(4.6, 2.4)]: r.box("wall_col", Vector3(pc.x, (F + H) * 0.5, pc.y), Vector3(0.5, H - F, 0.5))
	r.prop("potted_plant", -2.4, ZF - 0.35); r.prop("potted_plant", 0.8, ZF - 0.35); r.prop("potted_plant", 5.6, ZB + 0.35)
	# ---- the corridor of the east wing: the console, the mirror, a bench, ROOMS 101 - 110
	r.prop("sideboard", 9.0, ZB + 0.3, 0.0)
	r.prop("vase_tall", 8.6, ZB + 0.3, 0.0, 0.85)
	r.prop("mirror_round", 9.0, ZB + 0.05, 0.0, 1.6)
	r.prop("waiting_bench", RX - 0.4, -2.0, -90.0)
	r.prop("frame_print_large", RX - 0.06, 4.6, -90.0, 1.5)
	_hang(r, HB + "hb_rooms.png", 7.3, 0.4, F + 2.7, 1.4, 0.35, H)
	r.prop("potted_plant", RX - 0.35, ZF - 0.35)
	# ---- room 101: its door off the corridor, the bathroom at the back
	_wall_x(r, "wall_room", RX, [[ZB, 1.6, F, H], [2.6, ZF, F, H], [1.6, 2.6, F + 2.2, H]])
	r.plate(HB + "hb_door101.png", Vector3(RX - 0.08, F + 1.6, 3.0), Vector3(-1, 0, 0), 0.3, 0.15)
	_wall_z(r, "wall_room", BZ, [[RX, 11.5, F, H], [12.3, X1, F, H], [11.5, 12.3, F + 2.2, H]])
	r.flat("tile", RX + 0.06, ZB, X1, BZ - 0.06, F + 0.003)
	r.prop("bathtub", 14.6, ZB + 0.5, 0.0)
	r.prop("toilet", 12.6, ZB + 0.35, 0.0)
	r.prop("vanity_sink", X1 - 0.3, -5.8, -90.0)
	r.prop("bath_mat", 14.4, -6.4, 0.0)
	# (the bed's head on the bathroom's wall: the east wall has the shut patio doors)
	r.prop("bed_queen", 13.9, BZ + 1.1, 0.0)      # (the bed and its nightstands 0.7 m east: the bathroom's door at x 11.5 .. 12.3 stays clear)
	for nx: float in [12.65, 15.15]:
		r.prop("nightstand", nx, BZ + 0.3, 0.0)
		r.prop("hurricane_lamp", nx, BZ + 0.3, 0.0, 0.6)
	r.prop("frame_ocean", 13.9, BZ + 0.06, 0.0, 1.6)
	r.prop("rug_living_jute", 13.9, -0.6, 0.0)
	r.prop("dresser", RX + 0.36, 0.6, 90.0)
	r.prop("tv_set", RX + 0.36, 0.6, 90.0, 0.85)
	r.prop("lounge_chair", 12.2, 5.2, 90.0); r.prop("lounge_chair", 13.8, 5.2, -90.0)
	r.prop("side_table", 13.0, 5.2)
	r.prop("office_desk", X1 - 0.45, 3.4, -90.0); r.prop("dining_chair", X1 - 1.1, 3.4, 90.0)
	r.plate(HB + "hb_dnd.png", Vector3(RX + 0.08, F + 1.5, 3.2), Vector3(1, 0, 0), 0.5, 0.25)
	# (a suite: the sofa facing the TV, the low table, a lamp, plants)
	r.prop("sofa_3seat", 13.4, 0.6, -90.0)
	r.prop("coffee_table", 12.15, 0.6, 90.0)
	r.prop("floor_lamp", 13.1, 2.0)
	r.prop("potted_plant", X1 - 0.35, ZF - 0.35); r.prop("potted_plant", RX + 0.4, ZF - 0.35)
	r.prop("laundry_hamper", X1 - 0.35, -4.7)
	# ---- light: chandeliers in the lobby and the Crown Room, lamps in the corridor and room 101
	for lp: Vector2 in [Vector2(-1.0, 0.0), Vector2(1.6, -3.6), Vector2(-4.2, 2.0), Vector2(-12.0, -3.0), Vector2(-12.0, 2.0), Vector2(7.3, -2.0), Vector2(7.3, 3.0)]:
		r.pendant(lp.x, lp.y, H, 0.7, Color(1.0, 0.84, 0.6), 1.0, 6.0)
	for lp2: Vector2 in [Vector2(13.0, -2.0), Vector2(13.0, 1.4), Vector2(13.0, 4.6), Vector2(13.0, -6.0)]:
		r.pendant(lp2.x, lp2.y, H, 0.0, Color(1.0, 0.92, 0.8), 1.0, 6.0, true)
	_daylight(r, -1.0, F + 1.8, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[-1.0, 3.5, 1.6, 5.0], [1.0, -2.0, 6.0, 1.2], [-6.0, 0.5, 2.0, 4.0], [7.3, 0.0, 2.0, 8.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "hotel", "name": "Hotel Bel", "chain": "hotel",
		"staff": [2.4, -6.32, 0.0], "queue": [2.4, -4.6, PI]})      # (the clerk at RECEPTION, not behind the Crown Room's bar)
	r.save(id)
	root.free()

## ---------------------------------------------------------------------------------------------- MOTEL 5 1/2: ROOM 6
## The strip, m_gr_ad3se: extras/motel_inn_court (Motel 5 1/2), the unit at x 0.75 .. 4.5 by its door at 1.5 (the office
## is at the east end): 3.75 x 9.25 m, 3 m high. Its own door off the court (room_lib entry: an apt door used as the
## entrance). From the door: the TV on the left wall, the bed against the bathroom's wall, the armchair at the window,
## the rules; the bathroom at the back (the toilet, the basin).
func _motel_room(id := "m5_room") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("extras/motel_inn_court")
	var X0 := 0.75; var X1 := 4.5; var ZB := -4.6; var ZF := 4.55; var F := 0.32; var H := 3.0; var BZ := -1.6      # (the floor at the unit door's sill, 0.3)
	r.entry = [["front", 1.5]]
	_shell(r, c, X0, X1, ZB, ZF, F, H, BZ, "Tiles143", "Tiles143", Color(0.93, 0.88, 0.76), {"front": true, "back": true})
	r.mat("floor", "Concrete034", 1.0, Color(0.55, 0.42, 0.36))
	r.mat("wall_room", "PaintedPlaster017", 2.0, Color(0.9, 0.84, 0.7))
	r.plain("pendant_shade", Color(0.8, 0.7, 0.5), 0.5); r.plain("pendant_cord", Color(0.05, 0.05, 0.05), 0.5); r.plain("bulb", Color(1, 0.86, 0.62), 0.3, 6.0)
	_wall_z(r, "wall_room", BZ, [[1.7, X1, F, H], [X0, 0.9, F, H], [0.9, 1.7, F + 2.1, H]])
	r.prop("toilet", X1 - 0.35, -3.0, -90.0)
	r.prop("vanity_sink", 3.0, ZB + 0.3, 0.0)
	r.prop("bath_mat", 2.6, -2.6, 0.0)
	r.prop("bed_queen", 3.45, -0.45, 0.0)
	r.prop("nightstand", 2.35, -1.28, 0.0)
	r.prop("frame_motel_floral", 3.45, BZ + 0.06, 0.0, 1.5)
	r.prop("rug_motel_floral", 3.3, 0.9, 90.0)
	r.prop("tv_console", X0 + 0.25, 0.4, 90.0)
	r.prop("tv_set", X0 + 0.25, 0.4, 90.0, 0.5)
	r.prop("lounge_chair", 3.7, 3.4, 180.0)
	r.prop("side_table", 2.8, 3.6)
	r.plate(HB + "hb_motel_rules.png", Vector3(X0 + 0.02, F + 1.6, -0.9), Vector3(1, 0, 0), 0.9, 0.6)
	r.plate(HB + "hb_door6.png", Vector3(2.15, F + 1.7, 4.93), Vector3(0, 0, 1), 0.3, 0.15)
	r.pendant(2.6, 0.6, H, 0.3, Color(1.0, 0.84, 0.6), 0.8, 4.5)
	r.pendant(2.6, -3.2, H, 0.0, Color(1.0, 0.95, 0.88), 0.6, 3.5, true)
	_daylight(r, 3.2, F + 1.6, ZF - 0.7, 0.4, 4.0)
	_wear(r, F, [[1.6, 2.5, 1.0, 4.0], [1.6, -0.4, 1.0, 2.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "motel_room", "name": "Motel 5½ Room 6", "chain": "motel5"})
	r.save(id)
	root.free()

## ------------------------------------------------------------------------------------------------- ISLAND HOSPITAL
## The hospital, n_hp_main: public/pub_hospital, the main building's ground floor: 35.2 x 19.05 m, 2.7 m high. Front: two
## doors (x -2.2, 2.2) between two long storefronts. From the doors: INFORMATION straight ahead (a nurse at the desk),
## the waiting benches either side, the floor guide; the Atrium Cafe on the left (its counter, the tables in the
## window), the flowers and cards on the right; through the partition on the right WARD 3: the nurses' station, five
## beds along the back wall with their curtains, a chair for each visitor; on the left the corridor to X-ray.
func _hospital_main(id := "hm_hp_main") -> void:
	var s := _start(id, 0.22); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("public/pub_hospital")
	var X0 := -17.6; var X1 := 17.6; var ZB := -9.6; var ZF := 9.45; var F := 0.22; var H := 2.7; var PZ := -1.5; var WX := 2.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "Terrazzo005", "Tiles143", Color(0.95, 0.97, 0.98))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.88, 0.92, 0.94))
	r.mat("bfloor", "Tiles143", 1.0, Color(0.9, 0.93, 0.95))
	r.mat("wall_green", "PaintedPlaster017", 2.0, Color(0.62, 0.8, 0.74))
	r.mat("wall_room", "PaintedPlaster017", 2.0, Color(0.95, 0.97, 0.98))
	r.mat("curtain", "Fabric061", 1.0, Color(0.55, 0.75, 0.85))
	r.plain("pendant_shade", Color(0.9, 0.9, 0.9), 0.4); r.plain("pendant_cord", Color(0.3, 0.3, 0.3), 0.5); r.plain("bulb", Color(1, 0.97, 0.9), 0.3, 6.0)
	# the partition: to the corridor (x -1 .. 1) and into the ward (x 7 .. 8.6); the ward's wall at x 2
	_wall_z(r, "wall_green", PZ, [[X0, -1.0, F, H], [1.0, 7.0, F, H], [8.6, X1, F, H], [-1.0, 1.0, F + 2.2, H], [7.0, 8.6, F + 2.2, H]])
	_wall_x(r, "wall_room", WX, [[ZB, PZ, F, H]])
	# ---- INFORMATION, the waiting benches, the guide, the cooler, the blood pressure machine
	r.prop("reception_desk", 0.0, 3.0, 0.0)
	_hang(r, HB + "hm_information.png", 0.0, 3.6, F + 2.2, 1.4, 0.35, H)
	r.plate(HB + "hm_guide.png", Vector3(-3.6, F + 1.5, PZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(HB + "hm_visiting.png", Vector3(4.2, F + 1.6, PZ + 0.08), Vector3(0, 0, 1), 0.7, 0.35)
	for bz: float in [3.2, 5.6]:
		r.prop("waiting_bench", -4.6, bz, 90.0); r.prop("waiting_bench", 4.6, bz, -90.0)
	r.prop("water_cooler", 2.0, PZ + 0.3, 0.0)
	r.prop("blood_pressure_kiosk", -2.2, PZ + 0.5, 0.0)
	r.prop("potted_plant", -5.6, ZF - 0.35); r.prop("potted_plant", 5.6, ZF - 0.35)
	# ---- the Atrium Cafe (west): the counter, the pastries, tables by the window
	r.prop("shop_counter", -14.6, 0.2, 0.0); r.prop("shop_counter", -12.8, 0.2, 0.0)
	r.prop("espresso_machine", -14.6, 0.15, 180.0, 0.96)
	r.prop("pastry_case", -10.9, 0.2, 0.0)
	_hang(r, HB + "hm_cafe.png", -12.8, 1.2, F + 2.2, 1.4, 0.35, H)
	r.plate(HB + "hm_cafe_menu.png", Vector3(-12.8, F + 1.6, PZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	for ct: Vector2 in [Vector2(-15.0, 4.0), Vector2(-12.6, 4.0), Vector2(-10.2, 4.0), Vector2(-15.0, 6.8), Vector2(-12.6, 6.8), Vector2(-10.2, 6.8), Vector2(-7.8, 5.4)]:
		r.prop("cafe_table", ct.x, ct.y)
		r.prop("cafe_chair", ct.x, ct.y - 0.55, 0.0); r.prop("cafe_chair", ct.x, ct.y + 0.55, 180.0)
	r.prop("indoor_bin", X0 + 0.3, 2.2)
	# ---- flowers and cards (east front), the benches by the window
	r.prop("flower_bucket_stand", 9.0, 2.0, 0.0); r.prop("flower_bucket_stand", 10.4, 2.0, 0.0)
	r.prop("card_spinner", 12.0, 2.4); r.prop("magazine_rack", 13.4, 0.0, 0.0)
	r.prop("shop_counter", 15.4, 2.2, -90.0)
	for wb: float in [8.0, 11.0, 14.0]: r.prop("waiting_bench", wb, 7.6, 180.0)
	r.prop("potted_plant", 16.9, ZF - 0.35); r.prop("potted_plant", 16.9, 0.0); r.prop("potted_plant", -16.9, ZF - 0.35)
	r.prop("water_cooler", 16.9, 4.4, -90.0)
	r.prop("potted_plant", -6.4, PZ + 0.4); r.prop("potted_plant", 6.4, PZ + 0.4); r.prop("magazine_rack", -5.6, 7.6, 180.0)
	for wb3: float in [3.2, 5.6]: r.prop("waiting_bench", -2.4, wb3, 90.0)
	# ---- WARD 3: the nurses' station, five beds along the back wall with their curtains, a chair for each visitor
	_hang(r, HB + "hm_ward3.png", 7.8, PZ - 0.6, F + 2.2, 1.2, 0.3, H)
	r.prop("reception_desk", 4.2, -3.6, 90.0)
	r.prop("storage_cabinet", WX + 0.3, -6.0, 90.0)
	r.prop("blood_pressure_kiosk", WX + 0.5, -8.6, 90.0)
	for bx: float in [5.6, 8.2, 10.8, 13.4, 16.0]:
		r.prop("exam_bed", bx, ZB + 1.1, 90.0)
		r.prop("nightstand", bx + 0.75, ZB + 0.3, 0.0)
		r.prop("side_chair", bx + 0.95, -6.4, 180.0)
	# the curtains between the beds (the kit's cubicle rail is a 2.5 m square: no room for it here), hung from the ceiling
	for cx2: float in [6.9, 9.5, 12.1, 14.7]: r.box("curtain", Vector3(cx2, (F + 0.35 + H) * 0.5, ZB + 1.25), Vector3(0.04, H - F - 0.35, 2.3))
	r.plate(HB + "hm_words.png", Vector3(10.0, F + 1.5, PZ - 0.08), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(HB + "hm_quiet.png", Vector3(13.6, F + 1.6, PZ - 0.08), Vector3(0, 0, -1), 0.6, 0.3)
	# ---- the corridor to X-ray (west back): benches, the lockers, the staff table
	# (30 Nov, R11 "prop in front of staff door, game wide"): two benches stood in front of the back roll-up (x -11.6 ..
	# -8.4): now either side of it
	for cb: float in [-4.0, -7.0, -13.0]: r.prop("waiting_bench", cb, ZB + 0.35, 0.0)
	for cb2: float in [-6.0, -10.0]: r.prop("waiting_bench", cb2, PZ - 0.35, 180.0)
	r.prop("potted_plant", -1.6, ZB + 0.35); r.prop("potted_plant", -16.9, ZB + 0.35)
	r.prop("brochure_rack", -14.0, ZB + 0.3, 0.0)
	r.prop("storage_cabinet", X0 + 0.3, -4.0, 90.0); r.prop("storage_cabinet", X0 + 0.3, -5.2, 90.0)
	r.prop("folding_table_chairs", -15.0, -6.6, 0.0)
	r.prop("water_cooler", 1.6, -9.2, 0.0)
	# ---- light
	for lx: float in [-14.0, -9.0, -4.0, 0.0, 4.0, 9.0, 14.0]:
		for lz: float in [1.5, 6.5]: r.pendant(lx, lz, H, 0.0, Color(1.0, 1.0, 0.97), 0.7, 5.5, true)
	for lx2: float in [-14.0, -8.0, -2.0, 5.0, 9.0, 13.0, 16.5]: r.pendant(lx2, -5.6, H, 0.0, Color(1.0, 1.0, 0.97), 0.6, 5.0, true)
	_daylight(r, 0.0, F + 1.5, ZF - 0.8, 0.5, 7.0)
	_wear(r, F, [[0.0, 6.0, 4.0, 6.0], [0.0, 1.5, 8.0, 1.0], [7.8, -3.0, 2.0, 3.0], [11.0, -5.6, 10.0, 1.2]])
	var fronts := [["w1", "z", 9.9, ZF, -14.0, -6.0, 0.85, 2.75, 4], ["w2", "z", 9.9, ZF, 6.0, 14.0, 0.85, 2.75, 4]]
	_storefronts(r, id, fronts, "", 0.0, 0.0)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "clinic", "name": "Island Hospital",
		"staff": [0.0, 2.28, 0.0], "queue": [0.0, 4.0, PI],      # (INFORMATION: the nurse at the desk, not the cafe's till)
		"staff_cast": [{"npc": "npc_30", "female": true}]})
	r.save(id)
	root.free()

## -------------------------------------------------------------------------------------------------- VILLAGE THEATRE
## Downtown, b_ne: landmarks/lmk_village_theatre, the old cinema: 15.2 x 22.95 m, 3.9 m high (the floor 0.3 up). Two
## doors under the marquee. From the doors: the BOX OFFICE on the left, SNACKS on the right (the popcorn behind the
## counter), the posters on both walls; through the doorways at both ends the auditorium: rows of seats either side of
## the middle, the stage and the screen at the back, red curtains.
func _theatre(id := "vt_b_ne") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("landmarks/lmk_village_theatre")
	var X0 := -7.6; var X1 := 7.6; var ZB := -11.6; var ZF := 11.35; var F := 0.32; var H := 4.2; var FZ := 4.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, FZ, "Terrazzo005", "Carpet012", Color(0.95, 0.9, 0.82))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.9, 0.82, 0.72))
	r.mat("bfloor", "Carpet012", 1.0, Color(0.55, 0.12, 0.14))
	r.mat("wall_red", "PaintedPlaster017", 2.0, Color(0.5, 0.08, 0.1))
	r.mat("curtain", "Fabric061", 1.0, Color(0.6, 0.06, 0.1))
	r.plain("pendant_shade", Color(0.8, 0.62, 0.2), 0.3); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.85, 0.6), 0.3, 6.0)
	# the auditorium's wall: a doorway at each end
	_wall_z(r, "wall_red", FZ, [[-5.4, 5.4, F, H], [X0, -6.6, F, H], [6.6, X1, F, H], [-6.6, -5.4, F + 2.2, H], [5.4, 6.6, F + 2.2, H]])
	_hang(r, HB + "vt_screen1.png", 6.0, FZ + 0.8, F + 2.6, 1.2, 0.3, H)
	# ---- the foyer: the box office, the snacks counter with the popcorn, the posters, a bench
	r.prop("ticket_booth", -4.4, 6.2, 0.0)
	_hang(r, HB + "vt_box_office.png", -4.4, 7.2, F + 2.7, 1.4, 0.35, H)
	r.plate(HB + "vt_prices.png", Vector3(-2.6, F + 1.7, FZ + 0.08), Vector3(0, 0, 1), 0.9, 0.6)
	r.prop("shop_counter", 1.4, 5.4, 0.0); r.prop("shop_counter", 3.22, 5.4, 0.0)
	r.prop("cash_register", 1.15, 5.36, 180.0, 0.964)
	r.prop("concession_popcorn_machine", 3.4, FZ + 0.45, 0.0)
	r.prop("soda_fountain", 1.2, FZ + 0.4, 0.0)
	_hang(r, HB + "vt_snacks.png", 2.3, 6.4, F + 2.7, 1.4, 0.35, H)
	r.plate(HB + "vt_snacks_menu.png", Vector3(2.3, F + 2.4, FZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	# (30 Nov, Yasin on R11: "night ferry poster is painted on what was supposed to be a window") the third poster hung
	# at z 9.2, over the left wall's window (z 8.7 - 10.1): the three now share the wall between the auditorium's wall
	# and that window (z 4.4 - 8.1)
	for k in 3:
		r.plate(HB + "vt_poster%d.png" % k, Vector3(X0 + 0.02, F + 1.6, 4.9 + k * 1.35), Vector3(1, 0, 0), 1.0, 0.5)
	r.prop("poster_case", X1 - 0.12, 5.4, -90.0, 0.4); r.prop("poster_case", X1 - 0.12, 6.6, -90.0, 0.4)
	r.plate(HB + "vt_words.png", Vector3(X1 - 0.02, F + 1.6, 7.9), Vector3(-1, 0, 0), 1.2, 0.8)
	r.prop("waiting_bench", X0 + 0.35, 10.0, 90.0)
	r.prop("indoor_bin", 5.0, 10.8); r.prop("potted_plant", -5.6, ZF - 0.35)
	# ---- the auditorium: the stage, the screen over it, curtains, rows of seats facing it either side of the middle
	r.prop("stage_platform", 0.0, -10.0, 0.0)
	for cx2: float in [-5.4, 5.4]: r.box("curtain", Vector3(cx2, (F + H) * 0.5, ZB + 0.25), Vector3(3.2, H - F, 0.15))
	# (7 rows of 14: the seats are 0.63 m wide, 1.2 m from row to row to get along them)
	for rz: float in [-6.6, -5.4, -4.2, -3.0, -1.8, -0.6, 0.6]:
		for k in 7:
			r.prop("theatre_seat", -(1.3 + k * 0.66), rz, 180.0); r.prop("theatre_seat", 1.3 + k * 0.66, rz, 180.0)
	# ---- light: warm sconces in the foyer, dim panels in the auditorium
	for lp: Vector2 in [Vector2(-4.0, 8.5), Vector2(2.0, 8.5), Vector2(0.0, 6.0)]: r.pendant(lp.x, lp.y, H, 0.6, Color(1.0, 0.82, 0.55), 1.0, 5.5)
	for lp2: Vector2 in [Vector2(-3.6, -2.5), Vector2(3.6, -2.5), Vector2(0.0, -9.0)]: r.pendant(lp2.x, lp2.y, H, 0.0, Color(1.0, 0.85, 0.65), 0.5, 7.0, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 8.0, 3.0, 5.0], [6.0, 4.0, 1.2, 2.0], [-6.0, 4.0, 1.2, 2.0], [0.0, -3.0, 2.0, 8.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "theatre", "name": "Village Theatre", "chain": "theatre"})
	r.save(id)
	root.free()

## ------------------------------------------------------------------------------------------------- RED SPIRE CHURCH
## The high street, n_hs_b2_amber: landmarks/lmk_red_spire_church: the nave 11.2 x 21.05 m, 7 m high (the floor 0.3 up).
## The door under the porch, the lancets down both sides. From the door: WELCOME and THIS WEEK by the door, the pews in
## two blocks either side of the aisle, the step, the altar under the east window, the lectern, the hymn board.
func _church(id := "rc_hs_b2") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("landmarks/lmk_red_spire_church")
	var X0 := -5.6; var X1 := 5.6; var ZB := -10.6; var ZF := 10.45; var F := 0.32; var H := 7.4
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "WoodFloor034", Color(0.97, 0.95, 0.9))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.7, 0.52, 0.36))
	r.mat("wains", "Wood058", 1.0, Color(0.45, 0.3, 0.18))
	r.mat("runner", "Fabric061", 1.0, Color(0.55, 0.1, 0.12))
	r.plain("pendant_shade", Color(0.25, 0.22, 0.18), 0.4); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.86, 0.6), 0.3, 6.0)
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.6, (ZB + ZF) * 0.5), Vector3(0.03, 1.2, ZF - ZB))
	r.flat("runner", -0.6, -7.4, 0.6, ZF - 0.4, F + 0.004)
	# ---- the chancel: the step, the altar, the lectern, flowers, the hymn board
	r.prop("altar_table", 0.0, -9.9, 0.0)      # (its candles and its cross are its own)
	r.prop("lectern", -3.2, -7.2, 0.0)
	r.prop("flower_bucket_stand", 3.0, -8.6, 0.0)
	r.prop("flower_bucket_stand", -1.8, -10.0, 0.0)
	r.plate(HB + "rc_hymns.png", Vector3(X1 - 0.02, F + 2.0, -7.4), Vector3(-1, 0, 0), 0.9, 0.6)      # (30 Nov, R11 poster on a window: was z -6.6, over a lancet)
	# ---- the pews: two blocks either side of the aisle, facing the altar
	for pz: float in [-5.8, -4.6, -3.4, -2.2, -1.0, 0.2, 1.4, 2.6, 3.8, 5.0, 6.2]:
		r.prop("church_pew", -2.9, pz, 180.0); r.prop("church_pew", 2.9, pz, 180.0)
	# ---- by the door: WELCOME, THIS WEEK, the noticeboard, the box for the food bank
	r.plate(HB + "rc_welcome.png", Vector3(X0 + 0.02, F + 1.7, 9.5), Vector3(1, 0, 0), 0.8, 0.4)      # (30 Nov, R11 poster on a window: was z 8.8, over a lancet)
	r.plate(HB + "rc_notices.png", Vector3(X1 - 0.02, F + 1.6, 7.3), Vector3(-1, 0, 0), 1.0, 0.67)      # (30 Nov, R11 poster on a window: was z 8.8, over a lancet)
	r.prop("brochure_rack", X0 + 0.3, 9.8, 90.0)
	r.prop("box_open", X1 - 0.5, 9.9, 20.0)
	r.prop("potted_plant", -3.6, -8.6)
	# ---- light: three lanterns down the nave, the altar's light
	for lz: float in [6.0, 1.0, -4.0]: r.pendant(0.0, lz, H, 2.6, Color(1.0, 0.84, 0.58), 1.1, 7.0)
	r.pendant(0.0, -9.0, H, 3.0, Color(1.0, 0.88, 0.66), 1.2, 6.0)
	_daylight(r, 0.0, F + 2.0, ZF - 1.0, 0.5, 6.0)
	_wear(r, F, [[0.0, 2.0, 1.4, 16.0], [0.0, 9.0, 4.0, 1.4]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "church", "name": "Red Spire Church"})
	r.save(id)
	root.free()

## ---------------------------------------------------------------------------------------------- THE FERRY LANDING
## The ferry landing, n_ferry_landing: landmarks/lmk_ferry_landing, the terminal: 19.2 x 9.85 m, a tall hall (the floor
## 0.3 up). The door from the plaza; the pier's door at the back left. From the door: the ticket windows and the
## DEPARTURES board on the back wall, the machines beside them, rows of benches facing them; the newsstand on the right;
## the timetable, the fares and AT THE FERRY on the left wall; TO THE FERRY over the pier's door.
func _ferry(id := "fl_ferry") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("landmarks/lmk_ferry_landing")
	var X0 := -9.6; var X1 := 9.6; var ZB := -5.1; var ZF := 4.95; var F := 0.32; var H := 6.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Terrazzo005", "Terrazzo005", Color(0.95, 0.96, 0.95))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.86, 0.88, 0.86))
	r.mat("wains", "Wood058", 1.0, Color(0.5, 0.38, 0.26))
	r.plain("pendant_shade", Color(0.2, 0.3, 0.35), 0.4); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.95, 0.85), 0.3, 6.0)
	for wz: Array in [[X0, 1.0], [X1, -1.0]]:
		r.box("wains", Vector3(float(wz[0]) + float(wz[1]) * 0.015, F + 0.6, (ZB + ZF) * 0.5), Vector3(0.03, 1.2, ZF - ZB))
	# ---- the ticket windows, the board, the machines
	r.prop("ticket_booth", -3.0, ZB + 0.7, 0.0); r.prop("ticket_booth", -0.8, ZB + 0.7, 0.0)
	_hang(r, HB + "fl_tickets.png", -1.9, -3.4, F + 3.0, 1.6, 0.4, H)
	r.prop("departure_board", 5.2, ZB + 0.06, 0.0, 2.4)
	r.prop("ticket_machine", 2.0, ZB + 0.4, 0.0); r.prop("ticket_machine", 3.2, ZB + 0.4, 0.0)
	_hang(r, HB + "fl_to_ferry.png", -7.0, -3.6, F + 2.8, 1.6, 0.4, H)
	# ---- the benches facing them
	for bz: float in [-0.6, 1.0, 2.6]:
		for bx: float in [-4.6, -1.8, 1.0, 3.8]: r.prop("waiting_bench", bx, bz, 180.0)
	# ---- the newsstand on the right
	r.prop("shop_counter", 7.6, -1.4, -90.0)
	r.prop("cash_register", 7.64, -1.65, 90.0, 0.964)
	r.prop("drinks_fridge", X1 - 0.4, -3.8, -90.0)
	r.prop("magazine_rack", 7.4, 1.4, -90.0); r.prop("postcard_rack", 6.6, 3.4)
	# ---- the left wall: the timetable, the fares, AT THE FERRY
	# (30 Nov, R11 "poster ... painted on what was supposed to be a window"): the timetable and AT THE FERRY hung over the
	# left wall's two windows (z -3.6 .. -2.2, 2.2 .. 3.6): the three boards now share the wall between them
	r.plate(HB + "fl_timetable.png", Vector3(X0 + 0.02, F + 1.8, -1.3), Vector3(1, 0, 0), 1.5, 1.0)
	r.plate(HB + "fl_fares.png", Vector3(X0 + 0.02, F + 1.8, 0.25), Vector3(1, 0, 0), 1.2, 0.8)
	r.plate(HB + "fl_words.png", Vector3(X0 + 0.02, F + 1.8, 1.55), Vector3(1, 0, 0), 1.2, 0.8)
	r.prop("indoor_bin", -6.4, 4.4); r.prop("potted_plant", X0 + 0.35, ZF - 0.35); r.prop("potted_plant", 5.6, ZF - 0.35)
	for lp: Vector2 in [Vector2(-5.0, 0.0), Vector2(0.0, 0.0), Vector2(5.0, 0.0), Vector2(0.0, -3.6)]: r.pendant(lp.x, lp.y, H, 1.8, Color(1.0, 0.92, 0.78), 1.0, 7.0)
	_daylight(r, 0.0, F + 1.8, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 3.0, 2.0, 3.0], [-1.9, -3.8, 4.0, 1.0], [7.0, -0.5, 1.2, 3.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "transit", "name": "Crownado Ferry Landing", "chain": "ferry"})
	r.save(id)
	root.free()

## ----------------------------------------------------------------------------------------------- MARITIME MUSEUM
## The ferry landing, n_ferry_landing: public/pub_museum, the maritime and naval air museum: 27.2 x 19.05 m, 4.2 m high.
## The door between two storefronts. From the door: ADMISSION on the right, the museum shop on the left; THE BAY ahead:
## the old Crown launch on its stands, the chart table, cases of ship models, paintings of the bay, a bench; through the
## doorway at the back NAVAL AIR: cases, the pictures, the film on the screen.
func _maritime(id := "mm_ferry") -> void:
	var s := _start(id, 0.82); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("public/pub_museum")
	var X0 := -13.6; var X1 := 13.6; var ZB := -9.6; var ZF := 9.45; var F := 0.82; var H := 4.2; var PZ := -4.6      # (the floor at the door's sill, 0.8)
	_shell(r, c, X0, X1, ZB, ZF, F, H, PZ, "WoodFloor034", "WoodFloor034", Color(0.93, 0.92, 0.88))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.72, 0.6, 0.48))
	r.mat("bfloor", "WoodFloor034", 2.0, Color(0.6, 0.52, 0.44))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.15, 0.22, 0.32))
	r.plain("pendant_shade", Color(0.6, 0.46, 0.2), 0.3); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.9, 0.72), 0.3, 6.0)
	_wall_z(r, "wall_navy", PZ, [[X0, -1.6, F, H], [1.6, X1, F, H], [-1.6, 1.6, F + 2.6, H]])
	_hang(r, HB + "mm_gallery_air.png", 0.0, PZ + 0.7, F + 3.0, 1.4, 0.35, H)
	# ---- admission (right of the door), the prices, the museum shop (left)
	r.prop("reception_desk", 3.8, 6.4, -90.0)
	_hang(r, HB + "mm_admission.png", 3.0, 6.4, F + 2.8, 1.4, 0.35, H, false)
	r.plate(HB + "mm_prices.png", Vector3(1.9, F + 1.8, ZF - 0.02), Vector3(0, 0, -1), 1.0, 0.67)
	r.prop("shop_counter", -6.0, 6.0, 0.0)
	r.prop("cash_register", -6.25, 5.96, 180.0, 0.964)
	r.prop("postcard_rack", -9.0, 5.2); r.prop("glass_display_case", -11.4, 6.0, 90.0); r.prop("poster_case", -12.0, ZF - 0.06, 180.0, 0.4)
	_hang(r, HB + "mm_shop.png", -7.6, 4.6, F + 2.8, 1.4, 0.35, H)
	# ---- THE BAY: the launch, the chart table, model cases, paintings, a bench, the words
	_hang(r, HB + "mm_gallery_bay.png", 0.0, 3.4, F + 3.0, 1.4, 0.35, H)
	r.prop("boat_on_stands", -1.0, -0.6, 0.0)
	r.plate(HB + "mm_panel_boat.png", Vector3(-6.2, F + 1.6, PZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	r.prop("chart_table", -9.6, -1.0, 0.0)
	for gx: float in [6.0, 8.6, 11.2]: r.prop("glass_display_case", gx, PZ + 0.5, 0.0)
	r.prop("crate_rope", 4.6, 1.8, 20.0); r.prop("crate_wine", -12.6, -3.6, 0.0)
	# the paintings of the bay (flat pictures in their frames, brand_art heroes()), two kit frames
	for k in 3:
		r.plate(HB + "mm_paint_ship%d.png" % k, Vector3(X0 + 0.02, F + 1.8, -2.6 + k * 2.8), Vector3(1, 0, 0), 1.3, 0.98)
		r.plate(HB + "mm_paint_ship%d.png" % (k + 3), Vector3(X1 - 0.02, F + 1.8, -2.6 + k * 2.8), Vector3(-1, 0, 0), 1.3, 0.98)
	r.prop("gallery_frame", -4.0, PZ + 0.06, 0.0, 1.4)
	for dc: Vector2 in [Vector2(-6.0, 1.6), Vector2(4.0, 1.6), Vector2(-6.0, -2.6), Vector2(4.0, -2.6)]: r.prop("glass_display_case", dc.x, dc.y, 90.0)
	for pb: Vector2 in [Vector2(8.6, 1.4), Vector2(11.0, 1.4)]:
		r.prop("display_plinth", pb.x, pb.y); r.prop("statue_bust", pb.x, pb.y, 0.0, 1.05)
	r.prop("crate_rope", -12.4, 2.8, -10.0); r.prop("box_long", 11.8, -2.6, 90.0)
	r.prop("chart_table", 8.6, -2.6, 0.0)
	for sn: Vector2 in [Vector2(-4.4, -2.6), Vector2(-4.4, 1.4), Vector2(2.4, -2.6), Vector2(2.4, 1.4), Vector2(-1.0, -2.6), Vector2(-1.0, 1.4)]: r.prop("stanchion", sn.x, sn.y)
	for gc: Vector2 in [Vector2(-9.0, 2.6), Vector2(-11.4, -2.4), Vector2(11.4, -0.2), Vector2(6.0, 4.0)]: r.prop("glass_display_case", gc.x, gc.y, 90.0)
	r.prop("waiting_bench", 6.6, 1.0, -90.0); r.prop("waiting_bench", -7.6, 1.0, 90.0)
	for pb3: Vector2 in [Vector2(-8.0, -7.4), Vector2(8.0, -7.4)]: r.prop("display_plinth", pb3.x, pb3.y); r.prop("statue_bust", pb3.x, pb3.y, 0.0, 1.05)
	r.prop("crate_produce", 12.6, 2.8, 15.0); r.prop("box_long", -12.4, -6.0, 90.0); r.prop("crate_rope", 12.4, -5.6, 40.0); r.prop("potted_plant", -13.1, -9.1); r.prop("potted_plant", 13.1, -9.1)
	r.prop("waiting_bench", -1.0, 2.8, 180.0)
	r.plate(HB + "mm_words.png", Vector3(X1 - 0.02, F + 1.6, 4.6), Vector3(-1, 0, 0), 1.2, 0.8)
	# ---- NAVAL AIR: cases, pictures, the film, a bench
	for ax: float in [-9.0, -5.0, 5.0, 9.0]: r.prop("glass_display_case", ax, -7.2, 0.0)
	r.prop("projector_screen", 3.6, ZB + 0.06, 0.0, 1.2)
	r.prop("waiting_bench", 3.6, -6.8, 180.0); r.prop("waiting_bench", 2.0, -6.8, 180.0)
	for pb2: Vector2 in [Vector2(-11.6, -7.4), Vector2(11.6, -7.4)]: r.prop("display_plinth", pb2.x, pb2.y); r.prop("statue_bust", pb2.x, pb2.y, 0.0, 1.05)
	r.plate(HB + "mm_panel_air.png", Vector3(-11.0, F + 1.6, ZB + 0.02), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(HB + "am_paint_sea0.png", Vector3(X0 + 0.02, F + 1.8, -7.2), Vector3(1, 0, 0), 1.3, 0.98)
	r.plate(HB + "am_paint_sea1.png", Vector3(X1 - 0.02, F + 1.8, -7.2), Vector3(-1, 0, 0), 1.3, 0.98)
	r.prop("potted_plant", X0 + 0.4, ZF - 0.4); r.prop("potted_plant", X1 - 0.4, ZF - 0.4); r.prop("indoor_bin", -2.6, ZF - 0.3)
	r.prop("potted_plant", -1.9, PZ + 0.4); r.prop("potted_plant", 1.9, PZ + 0.4)
	for lp: Vector2 in [Vector2(-1.0, -0.6), Vector2(-9.6, -1.0), Vector2(8.0, -1.0), Vector2(-7.0, 6.4), Vector2(3.8, 6.4), Vector2(-6.0, -7.2), Vector2(6.0, -7.2)]:
		r.pendant(lp.x, lp.y, H, 0.6, Color(1.0, 0.9, 0.72), 0.9, 6.0)
	_daylight(r, 0.0, F + 1.6, ZF - 0.8, 0.5, 7.0)
	_wear(r, F, [[0.0, 6.0, 3.0, 6.0], [0.0, 1.0, 10.0, 1.2], [0.0, -4.6, 3.0, 2.0]])
	var fronts := [["w1", "z", 9.88, ZF, -9.0, -3.0, 1.35, 3.75, 3], ["w2", "z", 9.88, ZF, 3.0, 9.0, 1.35, 3.75, 3]]
	_storefronts(r, id, fronts, "", 0.0, 0.0)
	var root := r.build()
	root.set_meta(&"storefronts", fronts)
	root.set_meta(&"shop", {"id": String(e.id), "kind": "museum", "name": "Crownado Maritime Museum", "chain": "museum",
		"staff": [4.52, 6.4, PI * 0.5], "queue": [2.8, 6.4, -PI * 0.5]})      # (ADMISSION, not the shop's till)
	r.save(id)
	root.free()

## --------------------------------------------------------------------------------------------------------- CITY HALL
## Civic square, v_ne: civic/civ_city_hall: 25.2 x 13.95 m, 3.4 m high (the floor 0.3 up). The door in the middle.
## From the door: INFORMATION ahead, TAKE A NUMBER, the benches; PERMITS and PAY BILLS at the counters on the right (the
## offices behind them); the COUNCIL CHAMBER on the left: the council's table, the public's chairs facing it.
func _city_hall(id := "ch_v_ne") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("civic/civ_city_hall")
	# (30 Nov, R11 "wall built on a window"): the council chamber's partition stood at x -4.4 and ended in the front
	# window at x -4.95 .. -3.75 (and x -3.4 would end in the back one, -3.72 .. -2.52): moved to x -5.1, clear of both
	var X0 := -12.6; var X1 := 12.6; var ZB := -7.1; var ZF := 6.85; var F := 0.32; var H := 3.6; var CX := -5.1; var OZ := -3.6
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "Terrazzo005", "Terrazzo005", Color(0.96, 0.95, 0.92))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.85, 0.84, 0.8))
	r.mat("wall_green", "PaintedPlaster017", 2.0, Color(0.3, 0.48, 0.38))
	r.mat("wains", "Wood058", 1.0, Color(0.42, 0.28, 0.18))
	r.plain("pendant_shade", Color(0.85, 0.85, 0.82), 0.4); r.plain("pendant_cord", Color(0.2, 0.2, 0.2), 0.5); r.plain("bulb", Color(1, 0.96, 0.88), 0.3, 6.0)
	_wall_x(r, "wall_green", CX, [[ZB, -1.0, F, H], [1.0, ZF, F, H], [-1.0, 1.0, F + 2.3, H]])
	_hang(r, HB + "ch_council.png", CX + 0.6, 0.0, F + 2.6, 1.4, 0.35, H, false)
	_wall_z(r, "wall_green", OZ, [[5.9, X1, F, H], [4.6, 5.0, F, H], [5.0, 5.9, F + 2.1, H]])      # (the offices' door)
	_wall_x(r, "wall_green", 4.6, [[ZB, OZ, F, H]])
	# ---- INFORMATION, the number machine, the benches, the directory
	r.prop("reception_desk", 0.0, 1.8, 0.0)
	_hang(r, HB + "ch_information.png", 0.0, 2.6, F + 2.5, 1.4, 0.35, H)
	r.prop("queue_ticket_dispenser", -2.0, 4.6, 0.0)
	r.plate(HB + "ch_number.png", Vector3(-2.6, F + 1.6, ZF - 0.02), Vector3(0, 0, -1), 0.7, 0.35)
	for bz: float in [3.0, 4.8]: r.prop("waiting_bench", 2.8, bz, -90.0)
	r.prop("directory_board", -1.2, ZB + 0.05, 0.0)
	r.plate(HB + "ch_words.png", Vector3(1.6, F + 1.6, ZB + 0.02), Vector3(0, 0, 1), 1.2, 0.8)
	r.prop("potted_plant", -3.8, ZF - 0.35); r.prop("potted_plant", 3.8, ZF - 0.35)
	# ---- the counters: PERMITS, PAY BILLS; the offices behind
	for kx: Array in [[7.0, "ch_permits"], [10.2, "ch_bills"]]:
		r.prop("shop_counter", float(kx[0]), OZ + 1.2, 0.0)
		r.prop("cash_register", float(kx[0]) - 0.25, OZ + 1.16, 180.0, 0.964)
		_hang(r, HB + "%s.png" % kx[1], float(kx[0]), OZ + 2.2, F + 2.5, 1.2, 0.3, H)
	for ox: float in [6.4, 9.0, 11.6]: r.prop("filing_cabinet", ox, ZB + 0.38, 0.0)
	r.prop("office_desk", 8.0, -5.6, 180.0); r.prop("office_chair", 8.0, -6.2, 0.0)
	r.prop("copier_large_format_printer", 11.8, -5.0, -90.0)
	for wb2: float in [7.0, 10.0]: r.prop("waiting_bench", wb2, 3.8, 180.0)
	# ---- the council chamber: the council's table at the back, the public's chairs facing it
	r.prop("conference_table", -7.5, -4.6, 0.0)      # (30 Nov: the council's table and chairs 1 m east, clear of the back door x -10.5 .. -9.5)
	for cc: float in [-9.2, -7.5, -5.8]: r.prop("office_chair", cc, -6.25, 0.0)
	r.prop("lectern", -7.5, -2.4, 180.0)
	for prz: float in [0.0, 1.4, 2.8, 4.2]:
		for prx: float in [-11.9, -11.1, -10.3, -9.5, -7.9, -7.1, -6.3]: r.prop("side_chair", prx, prz, 180.0)      # (30 Nov: 0.5 m west with the chamber's wall, clear of its doorway)
	for lp: Vector2 in [Vector2(0.0, 3.0), Vector2(0.0, -3.0), Vector2(8.6, 0.5), Vector2(8.6, -5.4), Vector2(-7.5, -4.0), Vector2(-8.5, 2.0)]:
		r.pendant(lp.x, lp.y, H, 0.6, Color(1.0, 0.92, 0.78), 0.9, 6.0)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 4.5, 2.0, 4.0], [8.6, -1.6, 6.0, 1.0], [-4.4, 0.0, 2.0, 2.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "office", "name": "Crownado City Hall", "chain": "cityhall"})
	r.save(id)
	root.free()

## ------------------------------------------------------------------------------------------------------- COURTHOUSE
## City centre, n_cc_b1_court: urban/urb_courthouse: 27.2 x 19.05 m, 3.5 m high (the floor 1.2 up). The door in the
## middle. From the door: the hall - the information desk, the benches, TODAY IN COURTROOM 1; through the doors
## COURTROOM 1: the judge's bench at the back, the witness box beside it, the jury box on the right, the two counsel
## tables, the rail, the public's benches; the jury room on the left, the judge's chambers on the right.
func _courthouse(id := "ct_cc_b1") -> void:
	var s := _start(id, 1.22); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("urban/urb_courthouse")
	var X0 := -13.6; var X1 := 13.6; var ZB := -9.6; var ZF := 9.45; var F := 1.22; var H := 4.6; var HZ := 4.0; var SX := 9.2
	_shell(r, c, X0, X1, ZB, ZF, F, H, HZ, "WoodFloor034", "Terrazzo005", Color(0.95, 0.93, 0.88))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.84, 0.82, 0.78))
	r.mat("bfloor", "WoodFloor034", 2.0, Color(0.6, 0.44, 0.3))
	r.mat("wall_wood", "Wood058", 1.0, Color(0.36, 0.22, 0.13))
	r.mat("rail", "Wood058", 1.0, Color(0.4, 0.25, 0.15))
	r.plain("pendant_shade", Color(0.8, 0.7, 0.4), 0.3); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.9, 0.7), 0.3, 6.0)
	_wall_z(r, "wall_wood", HZ, [[X0, -1.0, F, H], [1.0, X1, F, H], [-1.0, 1.0, F + 2.6, H]])
	for wx: float in [-SX, SX]: _wall_x(r, "wall_wood", wx, [[ZB, -2.4, F, H], [-1.4, HZ, F, H], [-2.4, -1.4, F + 2.2, H]])
	_hang(r, HB + "ct_courtroom1.png", 0.0, HZ + 0.6, F + 2.9, 1.4, 0.35, H)
	# ---- the hall
	r.prop("reception_desk", 6.0, 6.8, 0.0)
	for hb2: float in [-9.0, -5.6, 5.6, 9.6]: r.prop("court_bench", hb2, HZ + 0.4, 0.0)
	r.prop("water_cooler", 12.9, 5.4, -90.0); r.prop("potted_plant", -12.9, 8.9); r.prop("potted_plant", 12.9, 8.9)
	r.prop("brochure_rack", -12.9, 5.6, 90.0)
	for st: float in [-2.6, -1.4, 1.4, 2.6]: r.prop("stanchion", st, 7.4)
	for st2: float in [-2.6, 2.6]: r.prop("stanchion", st2, 6.0)
	r.prop("potted_plant", -7.4, 8.9); r.prop("potted_plant", 7.4, 8.9)
	r.prop("filing_cabinet", 12.4, -9.2, 0.0); r.prop("filing_cabinet", 11.9, -9.2, 0.0)
	r.prop("waiting_bench", -12.9, -2.0, 90.0); r.prop("potted_plant", 9.6, -9.2)
	r.prop("directory_board", X0 + 0.04, 7.4, 90.0)
	r.plate(HB + "ct_list.png", Vector3(-2.6, F + 1.7, HZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(HB + "ct_silence.png", Vector3(2.4, F + 1.7, HZ + 0.08), Vector3(0, 0, 1), 0.7, 0.35)
	r.plate(HB + "ct_words.png", Vector3(X1 - 0.02, F + 1.7, 8.05), Vector3(-1, 0, 0), 1.2, 0.8)      # (30 Nov, R11 poster on a window: was z 6.6, over the window z 5.35 - 6.65)
	r.prop("potted_plant", -2.0, ZF - 0.4); r.prop("potted_plant", 2.0, ZF - 0.4)
	# ---- courtroom 1
	r.prop("judge_bench", 0.0, -7.6, 0.0)
	r.prop("office_chair", 0.0, -9.15, 0.0)
	r.prop("witness_box", 3.4, -7.4, -20.0)
	r.prop("jury_box", 7.6, -4.6, -90.0)
	r.prop("office_desk", -4.6, -7.0, 0.0); r.prop("office_chair", -4.6, -7.7, 0.0)
	for tx: float in [-2.6, 2.6]:
		r.prop("dining_table", tx, -4.0, 0.0)
		for cx: float in [tx - 0.45, tx + 0.45]: r.prop("dining_chair", cx, -3.3, 180.0)
	r.plate(HB + "ct_all_rise.png", Vector3(-5.0, F + 2.0, ZB + 0.02), Vector3(0, 0, 1), 0.8, 0.4)      # (30 Nov, R11 poster on a window: was x -6.6, over the window x -7.65 - -6.35)
	for rl: Vector2 in [Vector2(-7.0, -0.8), Vector2(0.8, 7.0)]: r.box("rail", Vector3((rl.x + rl.y) * 0.5, F + 0.45, -2.0), Vector3(rl.y - rl.x, 0.9, 0.08))
	for bz: float in [-0.8, 0.5, 1.8, 3.1]:
		for bx: float in [-4.6, 4.6]: r.prop("court_bench", bx, bz, 180.0)
	# ---- the jury room (west), the judge's chambers (east)
	r.prop("conference_table", -11.4, -5.0, 90.0)
	for jz: float in [-6.4, -5.0, -3.6]: r.prop("dining_chair", -12.4, jz, 90.0); r.prop("dining_chair", -10.4, jz, -90.0)
	r.prop("dining_chair", -11.4, -7.2, 0.0); r.prop("bookcase", -10.3, -8.9, 0.0); r.prop("potted_plant", -12.9, 3.4)
	r.prop("water_cooler", -12.9, -0.4, 90.0)
	r.prop("office_desk", 11.4, -6.4, 0.0); r.prop("office_chair", 11.4, -7.1, 0.0)
	r.prop("bookcase", X1 - 0.25, -3.6, -90.0); r.prop("bookcase", X1 - 0.25, -1.8, -90.0)
	r.prop("lounge_chair", 10.6, 1.6, 180.0); r.prop("side_table", 11.6, 1.6); r.prop("potted_plant", 12.9, 3.4); r.prop("filing_cabinet", 12.9, -9.2, 0.0)
	for lp: Vector2 in [Vector2(0.0, -6.0), Vector2(0.0, 0.8), Vector2(-4.0, -3.0), Vector2(4.0, -3.0), Vector2(0.0, 6.8), Vector2(-8.0, 6.8), Vector2(8.0, 6.8), Vector2(-11.4, -4.0), Vector2(11.4, -4.0)]:
		r.pendant(lp.x, lp.y, H, 0.8, Color(1.0, 0.9, 0.72), 0.9, 6.0)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 6.6, 3.0, 5.0], [0.0, 0.6, 1.4, 6.0], [0.0, -5.6, 6.0, 1.2]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "court", "name": "Crownado County Courthouse", "chain": "court"})
	r.save(id)
	root.free()

## ---------------------------------------------------------------------------------------------------- FOUNDERS HALL
## The university, n_un_ne: public/pub_university, Founders Hall: 31.2 x 17.0 m, 3.1 m high (the floor 0.6 up). The door
## in the middle. From the door: the entrance hall (the information desk, the noticeboard, TODAY IN HALL A, benches, the
## trophy case); through the doors at both ends LECTURE HALL A: rows of seats facing the lectern, the screen and the
## whiteboard; the study room on the west, the professors' office on the east.
func _founders(id := "fh_un_ne") -> void:
	var s := _start(id, 0.62); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("public/pub_university")
	# (30 Nov, R11 "wall built on a window"): the lecture hall's side walls at x +-10.0 ended in the back windows (x +-9.4 ..
	# 10.6): at x +-11.0
	var X0 := -15.6; var X1 := 15.6; var ZB := -8.6; var ZF := 8.4; var F := 0.62; var H := 3.6; var HZ := 3.0; var SX := 11.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, HZ, "WoodFloor034", "Terrazzo005", Color(0.96, 0.95, 0.92))
	r.mat("floor", "Terrazzo005", 2.0, Color(0.86, 0.84, 0.8))
	r.mat("bfloor", "WoodFloor034", 2.0, Color(0.68, 0.52, 0.36))
	r.mat("wall_navy", "PaintedPlaster017", 2.0, Color(0.2, 0.28, 0.48))
	r.plain("pendant_shade", Color(0.9, 0.9, 0.88), 0.4); r.plain("pendant_cord", Color(0.2, 0.2, 0.2), 0.5); r.plain("bulb", Color(1, 0.96, 0.88), 0.3, 6.0)
	_wall_z(r, "wall_navy", HZ, [[X0, -8.0, F, H], [-6.8, 6.8, F, H], [8.0, X1, F, H], [-8.0, -6.8, F + 2.2, H], [6.8, 8.0, F + 2.2, H]])
	for wx: float in [-SX, SX]: _wall_x(r, "wall_navy", wx, [[ZB, 0.6, F, H], [1.8, HZ, F, H], [0.6, 1.8, F + 2.2, H]])
	_hang(r, HB + "fh_welcome.png", 0.0, 6.4, F + 2.3, 1.6, 0.4, H)
	_hang(r, HB + "fh_lecture.png", 7.4, HZ + 0.6, F + 2.3, 1.4, 0.35, H)
	# ---- the hall
	r.prop("reception_desk", 3.6, 5.4, 0.0)
	r.prop("noticeboard_wall", -3.4, HZ + 0.06, 0.0, 1.0)
	r.plate(HB + "fh_timetable.png", Vector3(5.2, F + 1.6, HZ + 0.08), Vector3(0, 0, 1), 1.2, 0.8)
	r.plate(HB + "fh_words.png", Vector3(X0 + 0.02, F + 1.6, 7.2), Vector3(1, 0, 0), 1.2, 0.8)      # (30 Nov, R11 poster on a window: was z 5.8, over the window z 4.4 - 5.6)
	for hb2: float in [-11.0, -5.6, 11.6]: r.prop("waiting_bench", hb2, ZF - 0.4, 180.0)
	for hb3: float in [-12.6, 12.6]: r.prop("waiting_bench", hb3, HZ + 0.4, 0.0)
	r.prop("potted_plant", -15.2, ZF - 0.35); r.prop("potted_plant", 15.2, ZF - 0.35); r.prop("water_cooler", 15.2, 4.4, -90.0)
	r.prop("glass_display_case", 10.4, HZ + 0.5, 0.0)
	r.prop("potted_plant", -8.6, HZ + 0.4); r.prop("potted_plant", 9.0, HZ + 0.4); r.prop("potted_plant", -10.6, 2.4)
	r.prop("waiting_bench", -8.6, ZF - 0.4, 180.0); r.prop("waiting_bench", 8.6, ZF - 0.4, 180.0)
	r.prop("glass_display_case", -10.0, HZ + 0.5, 0.0)
	r.prop("brochure_rack", 1.4, HZ + 0.3, 0.0)
	r.prop("potted_plant", -1.6, ZF - 0.35); r.prop("potted_plant", 1.6, ZF - 0.35)
	# ---- lecture hall A
	r.prop("lectern", 0.0, -6.8, 0.0)
	r.prop("projector_screen", 1.8, ZB + 0.06, 0.0, 1.2)
	r.prop("whiteboard_wall", -7.0, ZB + 0.04, 0.0, 1.0)
	r.prop("office_desk", -2.4, -7.6, 180.0)
	for lz: float in [-4.6, -3.4, -2.2, -1.0, 0.2, 1.4]:
		for lx: float in [-4.0, 4.0]: r.prop("lecture_seating_row", lx, lz, 180.0)
	# ---- the study room (west), the professors' office (east)
	for st: Vector2 in [Vector2(-13.4, -5.8), Vector2(-13.4, -2.2), Vector2(-13.4, 1.2)]:
		r.prop("dining_table", st.x, st.y, 90.0)
		for sz: float in [st.y - 0.45, st.y + 0.45]: r.prop("dining_chair", st.x - 0.75, sz, 90.0); r.prop("dining_chair", st.x + 0.75, sz, -90.0)
	r.prop("bookcase", X0 + 0.25, -7.6, 90.0); r.prop("bookcase", X0 + 0.25, 2.2, 90.0); r.prop("potted_plant", -10.5, -8.2)
	for od: Vector2 in [Vector2(12.4, -6.8), Vector2(12.4, -3.0)]:
		r.prop("office_desk", od.x, od.y, 0.0); r.prop("office_chair", od.x, od.y - 0.7, 0.0)
	r.prop("bookcase", X1 - 0.25, 0.6, -90.0); r.prop("filing_cabinet", 14.8, -8.2, 0.0); r.prop("filing_cabinet", 14.2, -8.2, 0.0)
	r.prop("side_chair", 12.4, -5.6, 180.0); r.prop("side_chair", 12.4, -1.8, 180.0); r.prop("potted_plant", 10.5, 2.4)
	for lp: Vector2 in [Vector2(0.0, 5.8), Vector2(-8.0, 5.8), Vector2(8.0, 5.8), Vector2(-4.0, -2.0), Vector2(4.0, -2.0), Vector2(0.0, -6.0), Vector2(-12.8, -2.0), Vector2(12.8, -3.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.98, 0.94), 0.8, 6.0, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 6.0, 3.0, 4.0], [7.4, 3.0, 1.2, 2.0], [-7.4, 3.0, 1.2, 2.0], [0.0, -2.0, 1.4, 8.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "lecture", "name": "Founders Hall", "chain": "university"})
	r.save(id)
	root.free()

## ------------------------------------------------------------------------------------------------ UNIVERSITY ART MUSEUM
## The university, n_un_nw: civic/civ_museum: 23.2 x 13.95 m, 3.9 m high (the floor 0.3 up). The door in the middle.
## From the door: ADMISSION (free) ahead, the sculpture court behind it; GALLERY 1: THE SEA on the left, GALLERY 2: PEOPLE
## on the right, each through its doorway: paintings on every wall, a sculpture on its plinth, a bench in the middle.
func _art_museum(id := "am_un_nw") -> void:
	var s := _start(id, 0.32); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("civic/civ_museum")
	# (30 Nov, Yasin on R11: "wall built on a window ... game wide") the galleries' partitions stood at x +-3.0 and ended
	# in the back wall's two windows (x +-2.28 .. 3.48): moved out to x +-4.0, between those windows and the paintings;
	# at x +-4.0 their front part would end in the front windows (x +-3.5 .. 4.7): the galleries open onto the foyer there
	var X0 := -11.6; var X1 := 11.6; var ZB := -7.1; var ZF := 6.85; var F := 0.32; var H := 4.1; var GX := 4.0
	_shell(r, c, X0, X1, ZB, ZF, F, H, ZB, "WoodFloor034", "WoodFloor034", Color(0.98, 0.98, 0.97))
	r.mat("floor", "WoodFloor034", 2.0, Color(0.82, 0.74, 0.64))
	r.mat("wall_white", "PaintedPlaster017", 2.0, Color(0.98, 0.98, 0.97))
	r.plain("pendant_shade", Color(0.15, 0.15, 0.15), 0.4); r.plain("pendant_cord", Color(0.1, 0.1, 0.1), 0.5); r.plain("bulb", Color(1, 0.97, 0.9), 0.3, 6.0)
	for wx: float in [-GX, GX]: _wall_x(r, "wall_white", wx, [[ZB, 2.6, F, H]])
	_hang(r, HB + "am_gallery1.png", -GX - 0.8, 3.4, F + 3.0, 1.6, 0.4, H, false)
	_hang(r, HB + "am_gallery2.png", GX + 0.8, 3.4, F + 3.0, 1.6, 0.4, H, false)
	# ---- the foyer: ADMISSION, the words, the sculpture court
	r.prop("reception_desk", 0.0, 1.4, 0.0)
	_hang(r, HB + "am_admission.png", 0.0, 2.2, F + 2.8, 1.6, 0.4, H)
	r.plate(HB + "am_words.png", Vector3(-1.6, F + 1.6, ZF - 0.02), Vector3(0, 0, -1), 1.2, 0.8)
	r.plate(HB + "am_touch.png", Vector3(1.8, F + 1.6, ZF - 0.02), Vector3(0, 0, -1), 0.7, 0.35)
	for sc: Array in [[-1.4, -4.0, "statue_bust"], [1.4, -4.0, "sculpture_organic"], [0.0, -6.0, "sculpture_coral"]]:
		r.prop("display_plinth", float(sc[0]), float(sc[1]))
		r.prop(String(sc[2]), float(sc[0]), float(sc[1]), 0.0, 1.05)
	# ---- gallery 1: THE SEA (west)
	# the paintings (flat pictures in their frames, brand_art heroes(): a gallery is all walls), between the windows
	for k in 2: r.plate(HB + "am_paint_sea%d.png" % k, Vector3(X0 + 0.02, F + 1.7, -2.45 + k * 4.9), Vector3(1, 0, 0), 1.6, 1.2)
	for k2 in 2: r.plate(HB + "am_paint_sea%d.png" % (k2 + 2), Vector3(-7.4 + k2 * 2.6, F + 1.7, ZB + 0.02), Vector3(0, 0, 1), 1.6, 1.2)
	for k3 in 2: r.plate(HB + "am_paint_sea%d.png" % (k3 + 4), Vector3(-GX - 0.08, F + 1.7, -4.6 + k3 * 3.6), Vector3(-1, 0, 0), 1.6, 1.2)
	r.prop("frame_ocean", -GX - 0.06, 1.4, -90.0, 1.5)
	r.prop("waiting_bench", -7.4, -1.4, 90.0)
	r.prop("display_plinth", -7.4, 2.6); r.prop("vase_ginger", -7.4, 2.6, 0.0, 1.05)
	# ---- gallery 2: PEOPLE (east)
	for k in 2: r.plate(HB + "am_paint_people%d.png" % k, Vector3(X1 - 0.02, F + 1.7, -2.45 + k * 4.9), Vector3(-1, 0, 0), 1.0, 1.33)
	for k2 in 2: r.plate(HB + "am_paint_people%d.png" % (k2 + 2), Vector3(5.0 + k2 * 1.8, F + 1.7, ZB + 0.02), Vector3(0, 0, 1), 1.0, 1.33)
	for k3 in 2: r.plate(HB + "am_paint_people%d.png" % (k3 + 4), Vector3(GX + 0.08, F + 1.7, -4.6 + k3 * 3.6), Vector3(1, 0, 0), 1.0, 1.33)
	r.prop("frame_print_tall", GX + 0.06, 1.4, 90.0, 1.3)
	r.prop("waiting_bench", 7.4, -1.4, -90.0)
	r.prop("display_plinth", 7.4, 2.6); r.prop("statue_bust", 7.4, 2.6, 180.0, 1.05)
	r.prop("potted_plant", -2.4, ZF - 0.35); r.prop("potted_plant", 2.4, ZF - 0.35); r.prop("indoor_bin", 3.0, ZF - 0.25)      # (30 Nov: by the front wall: the partition it stood by is open there now)
	r.prop("waiting_bench", -7.4, -4.6, 90.0); r.prop("waiting_bench", 7.4, -4.6, -90.0); r.prop("potted_plant", -10.9, -6.5); r.prop("potted_plant", 10.9, -6.5)
	for sn: Vector2 in [Vector2(-10.6, -3.6), Vector2(-10.6, -1.3), Vector2(-10.6, 1.3), Vector2(-10.6, 3.6), Vector2(10.6, -3.6), Vector2(10.6, -1.3), Vector2(10.6, 1.3), Vector2(10.6, 3.6)]: r.prop("stanchion", sn.x, sn.y)
	for pp2: Vector2 in [Vector2(-5.4, -6.0), Vector2(5.4, -6.0)]: r.prop("display_plinth", pp2.x, pp2.y); r.prop("sculpture_organic", pp2.x, pp2.y, 0.0, 1.05)
	r.prop("glass_display_case", -5.0, 5.6, 180.0); r.prop("glass_display_case", 5.0, 5.6, 180.0);      # (30 Nov, the room walker: they faced the front wall, 0.95 m from it: turned to face the room)
	r.prop("brochure_rack", -2.4, 4.4, 0.0); r.prop("potted_plant", -10.9, 6.3); r.prop("potted_plant", 10.9, 6.3)
	for lp: Vector2 in [Vector2(0.0, 0.0), Vector2(0.0, -4.6), Vector2(-7.4, -3.0), Vector2(-7.4, 2.0), Vector2(7.4, -3.0), Vector2(7.4, 2.0)]:
		r.pendant(lp.x, lp.y, H, 0.0, Color(1.0, 0.97, 0.92), 0.9, 6.0, true)
	_daylight(r, 0.0, F + 1.7, ZF - 0.8, 0.5, 6.0)
	_wear(r, F, [[0.0, 4.0, 2.0, 4.0], [-GX, 3.4, 1.4, 2.0], [GX, 3.4, 1.4, 2.0], [-7.4, -1.0, 3.0, 6.0], [7.4, -1.0, 3.0, 6.0]])
	var root := r.build()
	root.set_meta(&"shop", {"id": String(e.id), "kind": "gallery", "name": "University Art Museum", "chain": "artmuseum"})
	r.save(id)
	root.free()

## =========================================================================================================== HOME
## (30 Nov, Yasin: "Find our home in the game and give it a major internal overhaul, it looks terrible now"; "Change
## everything about the indoors, most furniture in that home didn't have reason to exist, and face the wrong way.
## Completely remake it.") The player's home: 10th St, lot n1 of n_hs_b6_tenth, houses/tudor_brick - remade from nothing
## as a hand-made room like every other walk-in place (the kit variant tudor_brick_player and its furniture.json are no
## longer used). One storey: the bake's room collision is the floor's outline at ground level and a block per piece of
## furniture, so a stair and an attic floor could be drawn but not walked; the roof space stays the roof's.
## Inside 11.4 x 8.9 m and the front wing's bay (3.3 x 1.2 m), 2.9 m high (the floor 0.5 up). Every piece is there for
## something the player does at home, facing the way it is used:
##   HALL      the door; sit on the bench to take your shoes off, coat on the hooks, keys on the rack, a look in the mirror
##   LIVING    the sofa facing the TV across the rug and the low table; the reading chair in the bay window with its lamp
##             and a side table for the book; the bookcase; a plant in the corner
##   KITCHEN   the fridge, the sink under the side window, the stove; the table for four by the front window, a fruit bowl;
##             the sideboard
##   BEDROOM   the bed's head on the inner wall, a nightstand and a lamp each side, the dresser and its mirror, a hamper
##   BATHROOM  the basin under the small high window and its mirror, the tub along the wall, the toilet, the washer
##   STUDY     the learner's desk under the back window (sit facing it), the bookcases, the word board, a reading chair
func _home(id := "home_n1") -> void:
	var s := _start(id, 0.52); var r: R = s[0]; var e: Dictionary = s[1]
	var c := _cm("houses/tudor_brick").duplicate(true)
	# (the contract records a roll-up over the front door's place: a duplicate of the door's region, not a door)
	c.openings = (c.openings as Array).filter(func(o: Dictionary) -> bool: return String(o.region) != "O_rollup")
	var X0 := -5.7; var X1 := 5.7; var ZB := -5.05; var ZF := 3.85; var F := 0.52; var H := 3.4
	var BX0 := -5.0; var BX1 := -1.7; var BZ := 5.05      # the front wing's bay
	# the stair: from the hall (z 1.6) up toward the back (z -2.4), 16 steps; the attic under the roof (the roof's
	# underside y = 8.5 - 1.036 |z + 0.6|): its floor at 3.72, knee walls at z 2.76 / -3.96 (1.3 m), the collar at 6.4
	var SX0 := 0.25; var SX1 := 1.14; var SZ0 := 1.6; var SZ1 := -2.4; var N := 16
	var A2 := 3.70; var FA := A2 + 0.02; var KF := 2.76; var KB := -3.96; var KY := 5.02; var CF := 1.43; var CB := -2.63; var CY := 6.4
	var A := FA - F      # (props upstairs: their height over the ground floor's)
	r.mat("floor", "WoodFloor034", 2.0, Color(0.74, 0.55, 0.38))
	r.mat("floor_tile", "Tiles143", 1.0, Color(0.9, 0.9, 0.88))
	r.mat("floor_attic", "WoodFloor034", 2.0, Color(0.8, 0.62, 0.44))
	r.mat("wall", "PaintedPlaster017", 2.0, Color(0.96, 0.92, 0.84))
	r.mat("wall_in", "PaintedPlaster017", 2.0, Color(0.95, 0.91, 0.83))
	r.mat("wall_tile", "Tiles143", 1.0, Color(0.92, 0.94, 0.95))
	r.mat("wall_att", "PaintedPlaster017", 2.0, Color(0.97, 0.95, 0.9))
	r.mat("ceil", "PaintedPlaster017", 2.0, Color(0.98, 0.97, 0.95))
	r.mat("roof_in", "Wood058", 1.5, Color(0.78, 0.62, 0.45))
	r.mat("wains", "Wood058", 1.0, Color(0.42, 0.27, 0.16))
	r.mat("stair", "Wood058", 1.0, Color(0.5, 0.33, 0.2))
	r.mat("rail", "Wood058", 1.0, Color(0.36, 0.22, 0.13))
	r.mat("door", "Wood058", 1.0, Color(0.48, 0.32, 0.2))
	r.plain("skirt", Color(0.3, 0.2, 0.12), 0.5)
	r.plain("rod", Color(0.15, 0.13, 0.1), 0.4)
	r.plain("light_panel", Color(1.0, 0.97, 0.92), 0.3, 1.2)
	r.plain("pendant_shade", Color(0.92, 0.86, 0.72), 0.5); r.plain("pendant_cord", Color(0.12, 0.1, 0.08), 0.5); r.plain("bulb", Color(1, 0.86, 0.62), 0.3, 6.0)
	# ================================================================================================ GROUND FLOOR
	var gfl := [[X0, -1.4, 1.2, ZF], [X0, ZB, -1.6, -1.4], [-1.6, -2.4, 1.4, -1.4], [1.2, -1.4, X1, ZF], [-1.6, ZB, 1.4, -2.4], [1.4, ZB, X1, -1.4], [BX0, ZF, BX1, BZ]]
	var gkey := ["floor", "floor", "floor", "floor_tile", "floor_tile", "floor_tile", "floor"]
	for k in gfl.size(): r.flat(String(gkey[k]), float(gfl[k][0]), float(gfl[k][1]), float(gfl[k][2]), float(gfl[k][3]), F)
	# the ceiling, open over the stair
	for cr: Array in [[X0, ZB, SX0, ZF], [SX1, ZB, X1, ZF], [SX0, ZB, SX1, SZ1], [SX0, 0.6, SX1, ZF], [BX0, ZF, BX1, BZ]]:
		r.flat("ceil", float(cr[0]), float(cr[1]), float(cr[2]), float(cr[3]), H, false)
	var hb: Dictionary = r.openings(c, {"back": ZB, "left": X0, "right": X1}, [X0, ZB, X1, ZF], {"back": true, "left": true, "right": true})
	r.kit_door = "houses/tudor_brick"      # (30 Nov, Yasin: "it should be the wooden door that already comes with the house model")
	var hf: Dictionary = r.openings(c, {"front": ZF}, [BX1, ZB, X1, ZF], {"front": true})
	r.kit_door = ""
	var hw: Dictionary = r.openings(c, {"front": BZ}, [BX0, ZB, BX1, BZ], {"front": true})
	r.wall("wall", "z", ZB, X0, X1, F, H, 1.0, hb.back)
	r.wall("wall", "x", X0, ZB, ZF, F, H, 1.0, hb.left)
	r.wall("wall", "x", X1, ZB, ZF, F, H, -1.0, hb.right)
	r.wall("wall", "z", ZF, BX1, X1, F, H, -1.0, hf.front)
	r.wall("wall", "z", ZF, X0, BX0, F, H, -1.0)
	r.wall("wall", "z", BZ, BX0, BX1, F, H, -1.0, hw.front)
	r.wall("wall", "x", BX0, ZF, BZ, F, H, 1.0); r.wall("wall", "x", BX1, ZF, BZ, F, H, -1.0)
	for sw: Array in [["z", ZB, X0, X1], ["x", X0, ZB, ZF], ["x", X1, ZB, ZF], ["z", ZF, BX1, X1], ["z", ZF, X0, BX0], ["z", BZ, BX0, BX1], ["x", BX0, ZF, BZ], ["x", BX1, ZF, BZ]]:
		r._seals.append([sw[0], float(sw[1]), float(sw[2]), float(sw[3]), F - 0.3, CY])
	r._seals.append(["y", CY + 0.03, X0 - 0.1, X1 + 0.1, ZB - 0.1, BZ + 0.1])
	# the inner walls (each with its doorway)
	_wall_z(r, "wall_in", -0.8, [[X0, -1.6, F, H]])                                                            # living | study
	_wall_x(r, "wall_in", -1.6, [[ZB, -1.7, F, H], [-0.9, -0.8, F, H], [-1.7, -0.9, F + 2.1, H]])               # study | corridor
	_wall_x(r, "wall_in", -1.4, [[-0.8, 2.2, F, H], [3.4, ZF, F, H], [2.2, 3.4, F + 2.3, H]])                    # living | hall
	_wall_z(r, "wall_tile", -2.4, [[-1.6, -0.6, F, H], [0.2, 1.4, F, H], [-0.6, 0.2, F + 2.1, H]])               # bathroom | corridor
	_wall_x(r, "wall_in", 1.4, [[ZB, -1.4, F, H]])                                                             # bathroom | utility
	_wall_z(r, "wall_in", -1.4, [[1.2, 1.8, F, H], [2.6, X1, F, H], [1.8, 2.6, F + 2.1, H]])                    # utility | kitchen
	_wall_x(r, "wall_in", 1.2, [[-1.4, 1.9, F, H], [2.9, ZF, F, H], [1.9, 2.9, F + 2.2, H]])                    # hall | kitchen
	r.box("wains", Vector3(X0 + 0.015, F + 0.5, 1.5), Vector3(0.03, 1.0, 4.6))
	# the stair: sixteen steps, the slab's edges round the opening
	var rise := (FA - F) / float(N)
	for k in N:
		var top := F + rise * float(k + 1)
		var z0 := SZ0 - 0.25 * float(k + 1); var z1 := SZ0 - 0.25 * float(k)
		var bc := Vector3((SX0 + SX1) * 0.5, (F + top) * 0.5, (z0 + z1) * 0.5); var bs := Vector3(SX1 - SX0, top - F, 0.25)
		r.box("stair", bc, bs)
		r.walk_boxes.append([bc.x, bc.y, bc.z, bs.x, bs.y, bs.z])
	# (30 Nov, Yasin on R11, shot 29: "we cant get into our house") the kit's collision under the front steps could not be
	# stood on: the player stayed on the ground and met a 0.5 m ledge at the landing (the room walker,
	# tools/city/rooms/room_walk.gd, stopped him 0.6 m short). The steps as the house draws them (house_tudor_brick_near:
	# treads 0.17 and 0.33 m, the landing 0.5 m), outside the door, as walking boxes
	for st: Array in [[-0.85, 0.45, 5.55, 5.85, 0.17], [-0.85, 0.45, 5.25, 5.55, 0.33], [-0.95, 0.55, 4.07, 5.25, 0.5]]:
		r.walk_boxes.append([(float(st[0]) + float(st[1])) * 0.5, float(st[4]) * 0.5, (float(st[2]) + float(st[3])) * 0.5, float(st[1]) - float(st[0]), float(st[4]), float(st[3]) - float(st[2])])
	for ed: Array in [[SX0 - 0.02, SZ1, SX0, 0.6], [SX1, SZ1, SX1 + 0.02, 0.6], [SX0, 0.6, SX1, 0.62]]:
		r.box("ceil", Vector3((float(ed[0]) + float(ed[2])) * 0.5, (H + A2) * 0.5, (float(ed[1]) + float(ed[3])) * 0.5), Vector3(float(ed[2]) - float(ed[0]), A2 - H, float(ed[3]) - float(ed[1])))
	# ======== HALL: sit on the bench for the shoes (the key rack over it), the coat hooks by the door, the mirror
	r.prop("shoe_bench", -1.14, 1.6, 90.0)
	r.prop("key_rack_wall", -1.36, 1.6, 90.0, 1.35)
	r.prop("coat_hook_rail", 0.75, ZF - 0.05, 180.0, 1.75)
	r.prop("mirror_rect", -1.36, 3.62, 90.0, 1.1)
	# ======== LIVING: the sofa faces the TV across the rug; the reading chair in the bay with its lamp and a side table
	r.prop("tv_console", X0 + 0.24, 0.6, 90.0)
	r.prop("tv_set", X0 + 0.24, 0.6, 90.0, 0.55)
	r.prop("rug_living_jute", -3.7, 0.6, 90.0)
	r.prop("coffee_table", -3.7, 0.6, 90.0)
	r.prop("sofa_3seat", -2.35, 0.6, -90.0)
	r.prop("clock_wall_sunburst", X0 + 0.03, 0.6, 90.0, 1.9)
	r.prop("lounge_chair", -3.3, 4.35, 180.0)
	r.prop("floor_lamp", -4.55, 4.6)
	r.prop("side_table", -2.2, 4.5)
	r.prop("books_stack", -2.2, 4.5, 20.0, 0.55)
	r.prop("bookcase", -4.4, -0.8 + 0.25, 0.0)
	r.prop("frame_print_large", -1.44, 0.6, -90.0, 1.5)
	r.prop("potted_plant", X0 + 0.3, 3.5)
	# ======== KITCHEN-DINER: fridge, sink under the side window, stove; the table by the front window; the sideboard
	r.prop("fridge_home", X1 - 0.48, -0.85, -90.0)
	r.prop("sink_base", X1 - 0.37, 0.4, -90.0)
	r.prop("dish_rack", X1 - 0.3, 0.75, -90.0, 1.06)
	r.prop("range_gas", X1 - 0.36, 1.6, -90.0)
	r.prop("kettle", X1 - 0.3, 1.45, -90.0, 0.92)
	r.prop("upper_cabinet", X1 - 0.2, 1.6, -90.0, 1.6)
	r.prop("dining_table", 3.2, 2.6, 0.0)
	for cx: float in [2.85, 3.55]:
		r.prop("dining_chair", cx, 1.95, 0.0); r.prop("dining_chair", cx, 3.25, 180.0)
	r.prop("fruit_bowl", 3.2, 2.6, 0.0, 0.75)
	r.prop("sideboard", 3.8, -1.4 + 0.3, 0.0)
	r.prop("frame_print_medium", 3.8, -1.4 + 0.08, 0.0, 1.55)
	r.prop("indoor_bin", 1.55, -1.15)
	# ======== STUDY (back left, its two windows): the desk under the back window, the bookcases, the word board
	r.prop("office_desk", -4.0, ZB + 0.39, 180.0)
	r.prop("office_chair", -4.0, -4.0, 180.0)
	r.prop("globe_desktop", -3.5, ZB + 0.3, 0.0, 0.76)
	r.prop("books_stack", -4.6, ZB + 0.35, 10.0, 0.76)
	r.prop("bookcase", -1.85, -3.4, -90.0); r.prop("bookcase", -1.85, -4.5, -90.0)
	r.prop("whiteboard_wall", -3.6, -0.86, 180.0, 1.0)
	r.prop("lounge_chair", -5.1, -2.0, 90.0)
	r.prop("potted_plant", X0 + 0.3, ZB + 0.3)
	# ======== BATHROOM: the tub under the high window, the basin and its mirror on the west wall, the toilet
	r.prop("bathtub", -0.7, ZB + 0.38, 0.0)
	r.prop("vanity_sink", -1.26, -3.2, 90.0)
	r.prop("mirror_rect", -1.56, -3.2, 90.0, 1.15)
	r.prop("toiletry_set", -1.24, -2.95, 90.0, 0.97)
	r.prop("toilet", 1.0, -4.4, -90.0)
	r.prop("bath_mat", -0.6, -4.1, 0.0)
	r.prop("towel_hand", 0.95, -2.46, 180.0, 1.3)
	# ======== UTILITY (back right, from the kitchen): washer and dryer under the window, the pantry, the ironing board
	r.prop("washer_home", 3.6, ZB + 0.38, 0.0); r.prop("dryer_home", 4.4, ZB + 0.38, 0.0)
	r.prop("upper_cabinet", X1 - 0.2, -3.2, -90.0, 1.5)
	r.prop("laundry_hamper", 2.8, ZB + 0.3)
	r.prop("storage_cabinet", X1 - 0.25, -2.0, -90.0)
	r.prop("ironing_board", 3.4, -2.6, 0.0)
	r.prop("woven_basket", 1.8, ZB + 0.25)
	# ============================================================================================== THE ATTIC
	var afl := [[X0, KB, SX0, KF], [SX1, KB, X1, KF], [SX0, KB, SX1, SZ1], [SX0, 0.6, SX1, KF]]
	for af: Array in afl:
		r.flat("floor_attic", float(af[0]), float(af[1]), float(af[2]), float(af[3]), A2)
		r.walk_boxes.append([(float(af[0]) + float(af[2])) * 0.5, (H + FA) * 0.5, (float(af[1]) + float(af[3])) * 0.5, float(af[2]) - float(af[0]), FA - H, float(af[3]) - float(af[1])])
	# the knee walls, the gables, the sloped ceilings and the collar
	r.wall("wall_att", "z", KF, X0, X1, FA, KY, -1.0); r.wall("wall_att", "z", KB, X0, X1, FA, KY, 1.0)
	r.wall("wall_att", "x", X0, KB, KF, FA, CY, 1.0); r.wall("wall_att", "x", X1, KB, KF, FA, CY, -1.0)
	for kw: Array in [[KF, KF + 0.1], [KB - 0.1, KB]]: r.walk_boxes.append([0.0, (FA + KY) * 0.5, (float(kw[0]) + float(kw[1])) * 0.5, X1 - X0, KY - FA, 0.1])
	var t: float = r._mats["roof_in"][1]
	for sl: Array in [[CF, CY, KF, KY, -1.0], [KB, KY, CB, CY, 1.0]]:
		var za := float(sl[0]); var ya := float(sl[1]); var zb := float(sl[2]); var yb := float(sl[3])
		var n := Vector3(0, -(zb - za), (yb - ya)).normalized()
		if n.y > 0.0: n = -n
		r._q("roof_in", Vector3(X0, ya, za), Vector3(X1, ya, za), Vector3(X1, yb, zb), Vector3(X0, yb, zb), n,
			Vector2(X0, za) / t, Vector2(X1, za) / t, Vector2(X1, zb) / t, Vector2(X0, zb) / t)
	r.flat("roof_in", X0, CB, X1, CF, CY, false)
	# the bedroom's and the guest room's walls (doors off the landing, z -2.4 .. -1.6) and the railing round the stairwell
	for px: float in [-1.0, 2.3]:
		_wall_x(r, "wall_att", px, [[KB, -2.4, FA, CY], [-1.6, KF, FA, CY], [-2.4, -1.6, FA + 2.1, CY]])
		for seg: Array in [[KB, -2.4], [-1.6, KF]]: r.walk_boxes.append([px, (FA + CY) * 0.5, (float(seg[0]) + float(seg[1])) * 0.5, 0.12, CY - FA, float(seg[1]) - float(seg[0])])
	var rails := [[SX0 - 0.06, SZ1, SX0 - 0.02, 0.62], [SX1 + 0.02, SZ1, SX1 + 0.06, 0.62], [SX0 - 0.06, 0.62, SX1 + 0.06, 0.66]]
	for rl: Array in rails:
		var rc := Vector3((float(rl[0]) + float(rl[2])) * 0.5, FA + 0.47, (float(rl[1]) + float(rl[3])) * 0.5); var rs := Vector3(float(rl[2]) - float(rl[0]), 0.94, float(rl[3]) - float(rl[1]))
		r.box("rail", rc, rs)
		r.walk_boxes.append([rc.x, rc.y, rc.z, rs.x, rs.y, rs.z])
	# ======== BEDROOM (west): the bed's head on the gable wall under the ridge, a nightstand and lamp each side, the
	# dresser and its mirror on the partition, the armchair at the knee wall, the hamper
	r.prop("bed_queen", -4.64, -0.6, 90.0, A)
	for nz: float in [-1.75, 0.55]:
		r.prop("nightstand", -5.45, nz, 90.0, A)
		r.prop("hurricane_lamp", -5.45, nz, 90.0, A + 0.58)
	r.prop("frame_ocean", X0 + 0.04, -0.6, 90.0, A + 1.55)
	r.prop("rug_round", -3.4, -0.6, 0.0, A)
	r.prop("dresser", -1.36, 0.7, -90.0, A)
	r.prop("mirror_rect", -1.08, 0.7, -90.0, A + 1.15)
	r.prop("lounge_chair", -3.2, 2.15, 180.0, A)
	r.prop("laundry_hamper", -1.4, -3.4, 0.0, A)
	r.prop("potted_plant", -5.3, 2.3, 0.0, A)
	# ======== GUEST ROOM (east): the bed's head on the gable, a nightstand and lamp, a chair, a plant
	r.prop("bed_queen", 4.64, -0.6, -90.0, A)
	r.prop("nightstand", 5.45, 0.55, -90.0, A); r.prop("hurricane_lamp", 5.45, 0.55, -90.0, A + 0.58)
	r.prop("frame_print_large", X1 - 0.04, -0.6, -90.0, A + 1.6)
	r.prop("rug_round", 3.4, -0.6, 0.0, A)
	r.prop("lounge_chair", 3.4, 2.15, 180.0, A)
	r.prop("potted_plant", 5.3, 2.3, 0.0, A)
	# ======== LANDING: a plant and a lamp by the rail
	r.prop("potted_plant", -0.6, 2.3, 0.0, A)
	r.prop("floor_lamp", 1.75, 2.3, 0.0, A)
	# ---- light: a warm pendant in each room, the reading lamp, daylight at the windows; upstairs under the collar
	for lp: Array in [[-0.6, 2.6, 0.4], [-3.7, 0.8, 0.5], [3.2, 2.6, 0.6], [4.4, 0.4, 0.0], [-3.6, -3.0, 0.4], [0.0, -3.7, 0.0], [3.6, -3.2, 0.0], [-0.6, -1.0, 0.0]]:
		r.pendant(float(lp[0]), float(lp[1]), H, float(lp[2]), Color(1.0, 0.86, 0.64), 0.8, 5.0, float(lp[2]) == 0.0)
	for la: Vector2 in [Vector2(-3.4, -0.6), Vector2(4.0, -0.6), Vector2(-0.4, -0.6)]:
		r.pendant(la.x, la.y, CY, 0.6, Color(1.0, 0.86, 0.64), 0.9, 6.0)
	_daylight(r, -3.3, F + 1.6, 4.5, 0.4, 4.0)
	_daylight(r, 4.2, F + 1.6, ZF - 0.7, 0.4, 4.5)
	_wear(r, F, [[-0.6, 2.6, 1.2, 2.4], [-0.6, -0.8, 1.2, 3.0], [3.8, 1.0, 2.0, 1.2], [-2.8, 1.8, 1.4, 1.0]])
	var root := r.build()
	# ---- the two floors for the indoor checker (check_rooms.gd "levels"): each its floors, partitions, way in
	var gsol: Array = r._solids.duplicate(); gsol.append([SX0, SZ1, SX1, SZ0, FA])
	var asol: Array = []
	for px2: float in [-1.0, 2.3]:
		for seg2: Array in [[KB, -2.4], [-1.6, KF]]: asol.append([px2 - 0.06, float(seg2[0]), px2 + 0.06, float(seg2[1])])
	for rl2: Array in rails: asol.append([float(rl2[0]), float(rl2[1]), float(rl2[2]), float(rl2[3])])
	root.set_meta(&"levels", [
		{"name": "ground", "y0": -1.0, "y1": 3.55, "floors": gfl, "solids": gsol, "doors": root.get_meta(&"entrances", [])},
		{"name": "attic", "y0": 3.55, "y1": 9.0, "floors": afl, "solids": asol, "doors": [["z", SZ1, SX0, SX1, SZ1 + 0.4]]}])
	root.set_meta(&"shop", {"id": String(e.id), "kind": "home", "name": "Home"})
	r.save(id)
	root.free()
