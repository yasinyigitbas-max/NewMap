extends SceneTree
## Preview shots of kit rooms in their buildings (17 Nov, interiors session). Loads the city-kit layout, opens each
## room's doorway in its building (preview only: the door quad of the near mesh is dropped in memory, the locked piece
## files are not touched - the game will cut doors at bake time, PLAN.md section 3), places the room with the
## building's transform and shoots: from the street through the open door, and inside. Prints draws / primitives.
## godot --path <preview> --rendering-method mobile -s res://map_dc/coronado/city_kit/interiors/rooms/room_shots.gd -- --out=DIR
const K := preload("res://tools/city/pilot/kit_lib.gd")
const D := "res://map_dc/coronado/city_kit/interiors/"
## room scene, piece, building label, door region
## + two inside cameras per room in the building's model frame: [from, to] (back of the room, a corner)
const ROOMS := [["wf_cafe", "f_ne", "seaside_cafe", "O_shopdoor", [Vector3(-0.9, 1.7, -1.3), Vector3(0.8, 1.0, 5.5)], [Vector3(2.3, 2.0, 5.7), Vector3(-0.5, 0.9, -3.5)]],
	["wf_beach_shop", "f_nw", "surf_shop", "O_shopdoor", [Vector3(3.0, 1.8, -3.0), Vector3(-2.5, 1.0, 4.5)], [Vector3(-3.8, 2.0, 5.8), Vector3(2.0, 0.8, -3.0)]],
	["wf_marina_office", "f_se", "marina_office", "O_civic_door", [Vector3(5.5, 2.1, -3.0), Vector3(-3.0, 1.2, 3.5)], [Vector3(-5.8, 2.4, 3.8), Vector3(3.0, 1.2, -3.0)]],
	["wf_harbor_office", "f_ne", "civ_harbor_office", "O_civic_door", [Vector3(6.8, 2.2, -4.9), Vector3(-2.0, 1.2, 3.5)], [Vector3(-6.9, 2.4, 4.9), Vector3(3.0, 1.0, -3.0)]],
	["cv_library", "v_ne", "library", "O_civic_door", [Vector3(9.5, 2.3, -6.8), Vector3(-3.0, 1.2, 5.0)], [Vector3(-10.8, 2.4, 6.6), Vector3(4.0, 1.0, -4.0)]],
	["cv_city_hall", "v_ne", "city_hall", "O_civic_door", [Vector3(10.5, 2.2, -6.4), Vector3(-2.0, 1.2, 4.0)], [Vector3(-11.8, 2.4, 6.2), Vector3(3.0, 1.0, -3.0)]],
	["cv_rec_center", "v_nw", "rec_center", "O_civic_door", [Vector3(-10.5, 2.3, -5.8), Vector3(5.0, 1.0, 3.0)], [Vector3(10.8, 2.4, 5.6), Vector3(-4.0, 1.0, -3.0)]],
	["cv_police", "v_se", "police", "O_civic_door", [Vector3(9.8, 2.2, 5.6), Vector3(-3.0, 1.2, 1.5)], [Vector3(-9.8, 2.4, 0.0), Vector3(5.0, 1.0, -5.0)]],
	["ap_corner_market", "a_ne", "corner_market", "O_shopdoor", [Vector3(-5.0, 2.1, -6.0), Vector3(2.0, 1.0, 5.0)], [Vector3(5.0, 2.2, 5.6), Vector3(-3.0, 1.0, -4.0)], 1.08],
	["ap_laundromat", "a_nw", "laundromat", "O_shopdoor", [Vector3(1.0, 2.1, -5.0), Vector3(4.0, 1.0, 4.5)], [Vector3(5.1, 2.2, 4.9), Vector3(1.5, 1.0, -4.5)], 4.6,
		[["dryers", Vector3(1.6, 1.6, 4.2), Vector3(5.2, 0.7, -0.6)], ["washers", Vector3(4.3, 1.6, 4.2), Vector3(0.5, 0.7, -0.6)]]],
	["ap_corner_bar", "a_se", "corner_bar", "O_shopdoor", [Vector3(-3.5, 2.0, -3.0), Vector3(2.0, 1.0, 5.5)], [Vector3(3.6, 2.1, 5.8), Vector3(-2.0, 1.0, -2.5)]],
	["ap_corner_cafe", "a_sw", "corner_cafe", "O_shopdoor", [Vector3(0.6, 1.9, -3.0), Vector3(4.5, 1.0, 5.0)], [Vector3(5.2, 2.0, 5.9), Vector3(0.8, 1.0, -2.5)], 4.9],
	# (29 Nov) the Starducks flagship (rooms_chains.gd): opaque windows, only the corner door is cut
	["sd_b_nw", "b_nw", "urb_brick_corner", "O_shopdoor", [Vector3(-7.8, 1.75, 6.7), Vector3(1.5, 1.0, -2.5)], [Vector3(7.0, 1.8, -3.5), Vector3(-4.0, 1.0, 4.0)], 6.8,
		[["counter", Vector3(4.6, 1.65, 2.2), Vector3(0.3, 1.2, -2.6)], ["menus", Vector3(1.2, 1.6, 0.6), Vector3(0.3, 1.9, -4.9)],
		["staff", Vector3(0.6, 1.65, -3.7), Vector3(0.5, 1.3, 6.5)], ["lounge", Vector3(3.6, 1.6, 5.0), Vector3(8.2, 0.8, 1.2)],
		["booths", Vector3(-2.6, 1.6, 6.3), Vector3(-8.4, 1.2, 0.5)], ["communal", Vector3(-1.2, 1.7, 0.3), Vector3(-5.6, 0.9, 3.2)],
		["window_bar", Vector3(-6.6, 1.7, 3.6), Vector3(0.5, 1.1, 6.9)], ["grabgo", Vector3(4.2, 1.6, 0.6), Vector3(8.5, 1.0, -3.5)],
		["back_room", Vector3(3.9, 1.7, -5.3), Vector3(-6.0, 0.9, -7.3)],
		["street_corner", Vector3(17.0, 2.0, 17.0), Vector3(6.0, 3.0, 6.0)], ["street_front", Vector3(0.0, 1.8, 20.0), Vector3(0.0, 2.6, 7.6)],
		["street_side", Vector3(16.0, 1.8, 3.0), Vector3(8.8, 2.4, 3.0)]]],
	["ss_g4sw", "g_v3_g4sw", "corner_shop", "O_shopdoor", [Vector3(-4.9, 1.75, -3.3), Vector3(2.0, 1.0, 4.0)], [Vector3(4.9, 1.8, -2.5), Vector3(-3.0, 1.0, 3.0)], -3.0,
		[["counter", Vector3(-1.5, 1.65, 1.8), Vector3(2.4, 1.2, 4.4)], ["clerk", Vector3(2.2, 1.65, 4.6), Vector3(-2.0, 1.2, -3.0)],
		["drinks", Vector3(-2.6, 1.6, 1.5), Vector3(-2.6, 1.2, -5.6)], ["aisle", Vector3(-4.6, 1.7, 3.0), Vector3(0.5, 1.0, -3.0)],
		["stock", Vector3(4.5, 1.7, -3.9), Vector3(1.0, 0.9, -5.4)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)],
		["street_near", Vector3(-3.0, 1.7, 10.5), Vector3(-2.5, 2.0, 5.9)]]],
	["es_cc_b2", "n_cc_b2_n", "sixth_e_dentist", "O_shopdoor", [Vector3(1.8, 1.7, -6.2), Vector3(-3.0, 1.0, 1.5)], [Vector3(-5.2, 1.75, -6.2), Vector3(0.5, 1.0, 0.5)], -1.1,
		[["class", Vector3(-1.4, 1.6, 1.9), Vector3(-0.9, 1.3, -6.6)], ["lobby", Vector3(-5.0, 1.7, 5.8), Vector3(1.5, 1.1, 3.0)],
		["reception", Vector3(-2.0, 1.6, 5.6), Vector3(1.4, 1.1, 3.5)], ["walls_l", Vector3(0.8, 1.6, -1.0), Vector3(-5.5, 1.5, -0.5)],
		["walls_r", Vector3(-4.0, 1.6, -1.0), Vector3(2.1, 1.5, -1.4)], ["street_front", Vector3(-2.0, 1.8, 18.0), Vector3(-2.0, 2.4, 7.0)],
		["street_near", Vector3(-1.0, 1.7, 11.5), Vector3(-2.2, 2.2, 6.9)]]],
	["bk_m_ne", "m_ne", "burger_barn", "O_shopdoor", [Vector3(-5.0, 1.75, 4.6), Vector3(0.5, 1.2, -2.6)], [Vector3(5.0, 1.75, -1.6), Vector3(-3.0, 1.0, 3.0)], 1.2,
		[["counter", Vector3(1.2, 1.65, 2.5), Vector3(-0.5, 1.6, -2.6)], ["kitchen", Vector3(-0.5, 1.65, -1.4), Vector3(-1.5, 1.0, -5.4)],
		["dining", Vector3(2.0, 1.7, -1.5), Vector3(-4.0, 0.9, 3.5)], ["exit", Vector3(-3.0, 1.7, 1.0), Vector3(4.5, 1.1, -2.2)],
		["street_front", Vector3(0.0, 1.8, 16.0), Vector3(0.0, 2.4, 6.0)], ["street_near", Vector3(2.0, 1.7, 10.0), Vector3(1.0, 2.0, 6.0)]]],
	["bb_j4se", "g_v2_j4se", "row_b", "O_shopdoor", [Vector3(-4.8, 1.75, 4.8), Vector3(1.5, 1.2, -1.5)], [Vector3(5.0, 1.75, 4.6), Vector3(-2.0, 1.2, -1.0)], -1.4,
		[["cases", Vector3(1.4, 1.6, 1.6), Vector3(1.4, 1.1, -1.8)], ["rack", Vector3(2.0, 1.65, 0.9), Vector3(2.0, 1.4, -2.2)],
		["range", Vector3(-4.9, 1.7, -3.4), Vector3(5.5, 1.4, -3.4)], ["range_window", Vector3(-2.0, 1.65, 0.6), Vector3(-2.0, 1.4, -5.0)],
		["street_front", Vector3(0.0, 1.8, 16.0), Vector3(0.0, 2.4, 6.0)], ["street_near", Vector3(-2.5, 1.7, 10.0), Vector3(-2.0, 2.0, 6.0)]]],
	["pd_v_se", "v_se", "police", "O_civic_door", [Vector3(-9.8, 2.1, 5.8), Vector3(2.0, 1.5, 0.8)], [Vector3(9.8, 2.1, -6.0), Vector3(-3.0, 1.5, -1.0)], 0.0,
		[["lobby", Vector3(0.0, 2.0, 5.6), Vector3(0.0, 1.9, 0.8)], ["wanted", Vector3(-6.5, 2.0, 3.6), Vector3(-8.5, 2.1, 0.8)],
		["squad", Vector3(9.5, 2.1, 0.2), Vector3(-2.0, 1.5, -5.0)], ["interview", Vector3(-6.0, 2.05, -3.6), Vector3(-9.5, 1.3, -6.0)],
		["briefing", Vector3(0.0, 2.05, -0.4), Vector3(0.0, 1.9, -6.6)], ["street_front", Vector3(0.0, 2.0, 20.0), Vector3(0.0, 3.0, 6.9)]]],
	["er_hp", "n_hp_main", "er_wing", "O_civic_door", [Vector3(-4.8, 2.1, 6.8), Vector3(4.0, 1.5, 1.0)], [Vector3(14.0, 2.1, 6.8), Vector3(2.0, 1.5, 1.0)], 0.0,
		[["checkin", Vector3(1.6, 2.0, 6.4), Vector3(1.6, 1.8, 1.0)], ["waiting", Vector3(-0.5, 2.0, 6.5), Vector3(-5.0, 1.5, 2.5)],
		["waiting_r", Vector3(5.5, 2.0, 6.5), Vector3(12.0, 1.5, 1.5)], ["bays", Vector3(6.0, 2.05, -0.4), Vector3(6.0, 1.3, -7.4)],
		["bays2", Vector3(13.8, 2.05, -2.0), Vector3(1.0, 1.3, -6.5)], ["doctors", Vector3(-1.6, 2.0, -3.8), Vector3(-4.5, 1.3, -7.0)],
		["street_front", Vector3(0.0, 2.0, 20.0), Vector3(0.0, 3.0, 7.7)]]],
	["kfp_ad5ne", "m_gr_ad5ne", "chicken_drive", "O_shopdoor", [Vector3(-5.0, 1.75, 4.6), Vector3(2.0, 1.2, -2.6)], [Vector3(5.0, 1.75, 4.4), Vector3(-3.0, 1.0, -1.0)], 1.2,
		[["counter", Vector3(2.3, 1.65, 2.6), Vector3(2.3, 1.6, -2.6)], ["kitchen", Vector3(-2.15, 1.65, -2.2), Vector3(2.0, 1.0, -5.4)],
		["dining", Vector3(1.5, 1.7, -1.6), Vector3(-4.5, 0.9, 2.0)], ["street_front", Vector3(0.0, 1.8, 16.0), Vector3(0.0, 2.4, 6.0)]]],
	["ph_ad5nw", "m_gr_ad5nw", "adela_plaza_corner", "O_shopdoor", [Vector3(-5.0, 1.75, 5.8), Vector3(1.0, 1.2, -3.0)], [Vector3(5.0, 1.75, 5.8), Vector3(-1.0, 1.2, -3.0)], -1.08,
		[["counter", Vector3(0.0, 1.65, 2.0), Vector3(0.0, 1.4, -4.9)], ["dining", Vector3(0.0, 1.75, -2.0), Vector3(-3.0, 0.9, 5.0)],
		["kitchen", Vector3(3.05, 1.65, -2.6), Vector3(-1.0, 1.0, -5.6)], ["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.6, 7.0)],
		["street_side", Vector3(16.0, 1.8, 2.4), Vector3(6.0, 4.0, 2.4)]]],
	["wg_hp_west", "n_hp_west", "pharmacy", "O_shopdoor", [Vector3(-4.9, 1.75, -3.3), Vector3(2.0, 1.0, 4.0)], [Vector3(4.9, 1.8, 2.6), Vector3(-3.0, 1.0, -3.0)], -3.0,
		[["pharmacy", Vector3(2.0, 1.65, 0.5), Vector3(3.3, 1.4, -5.4)], ["aisles", Vector3(-2.0, 1.65, 3.2), Vector3(-2.0, 1.0, -3.0)],
		["checkout", Vector3(-1.0, 1.65, 1.6), Vector3(2.4, 1.2, 4.4)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)]]],
	["wc_hs_b2", "n_hs_b2_amber", "bank", "O_civic_door", [Vector3(-6.0, 1.75, 6.0), Vector3(2.0, 1.6, -3.0)], [Vector3(6.0, 1.75, 6.0), Vector3(-2.0, 1.6, -3.0)], 0.0,
		[["tellers", Vector3(0.0, 1.65, 2.6), Vector3(0.0, 1.8, -4.6)], ["officers", Vector3(-1.5, 1.65, 4.5), Vector3(-5.0, 1.0, 0.6)],
		["vault", Vector3(-1.5, 1.65, -3.4), Vector3(-4.3, 1.2, -4.6)], ["street_front", Vector3(0.0, 2.0, 22.0), Vector3(0.0, 3.6, 7.0)]]],
	["il_ad5ne", "m_gr_ad5ne", "quick_lube", "O_shopdoor", [Vector3(-7.0, 1.75, 6.0), Vector3(-3.0, 1.2, 0.5)], [Vector3(8.2, 2.4, 7.0), Vector3(0.0, 1.0, -4.0)], -6.5,
		[["desk", Vector3(-6.5, 1.65, 5.5), Vector3(-4.7, 1.3, -1.0)], ["bays", Vector3(-1.6, 2.6, -6.8), Vector3(4.0, 1.0, 5.0)],
		["waiting", Vector3(-3.0, 1.65, 0.2), Vector3(-8.0, 1.2, 5.0)], ["street_front", Vector3(0.0, 2.0, 24.0), Vector3(0.0, 3.0, 8.0)]]],
	["m5_ad3se", "m_gr_ad3se", "harbor_view_motel", "O_shopdoor", [Vector3(12.5, 1.75, 4.2), Vector3(16.0, 1.2, -1.0)], [Vector3(17.4, 1.75, 4.2), Vector3(13.0, 1.2, -1.0)], 13.3,
		[["desk", Vector3(15.0, 1.65, 3.5), Vector3(15.0, 1.4, -2.0)], ["lobby", Vector3(13.0, 1.65, -1.2), Vector3(16.5, 1.0, 4.5)],
		["back_office", Vector3(12.7, 1.65, -2.3), Vector3(15.5, 1.0, -4.6)], ["street_front", Vector3(15.0, 1.8, 16.0), Vector3(15.0, 2.6, 5.0)]]],
	["gc_apt_b1", "n_apt_b1_bw", "barber", "O_shopdoor", [Vector3(-5.2, 1.75, 6.0), Vector3(0.0, 1.0, -3.0)], [Vector3(1.8, 1.75, 6.0), Vector3(-4.0, 1.0, -2.0)], -1.1,
		[["stations", Vector3(-1.0, 1.65, 3.5), Vector3(-5.0, 1.2, -1.0)], ["till", Vector3(-3.0, 1.65, 1.0), Vector3(1.5, 1.2, 4.5)],
		["basins", Vector3(-1.5, 1.65, 1.5), Vector3(-1.8, 1.0, -3.2)], ["street_front", Vector3(-1.5, 1.8, 16.0), Vector3(-1.5, 2.6, 7.0)]]],
	["tj_cc_b6", "n_cc_b6", "eighth_s_grocer_block", "O_shopdoor", [Vector3(-8.6, 2.0, 5.0), Vector3(2.0, 1.0, -3.0)], [Vector3(8.6, 2.0, 5.0), Vector3(-2.0, 1.0, -3.0)], 0.0,
		[["produce", Vector3(-1.0, 1.8, 4.6), Vector3(-6.0, 1.0, 1.5)], ["aisles", Vector3(0.6, 1.7, 1.8), Vector3(0.6, 1.2, -5.0)],
		["checkouts", Vector3(1.0, 1.7, 0.8), Vector3(5.0, 1.2, 4.5)], ["back_wall", Vector3(0.0, 1.7, 1.5), Vector3(-4.0, 0.8, -5.5)],
		["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.4, 6.0)]]],
	["og_cc_b2", "n_cc_b2_7th", "seventh_dept_store", "O_shopdoor", [Vector3(-17.0, 2.3, 11.0), Vector3(0.0, 1.0, -3.0)], [Vector3(17.0, 2.3, 0.0), Vector3(-5.0, 1.0, 5.0)], 15.4,
		[["tills", Vector3(15.0, 1.7, 9.5), Vector3(11.0, 1.2, 4.0)], ["women", Vector3(-6.0, 1.8, 10.0), Vector3(-14.0, 1.0, 0.0)],
		["men", Vector3(3.0, 1.8, 10.0), Vector3(-2.0, 1.0, -5.0)], ["shoes", Vector3(9.0, 1.7, 2.0), Vector3(13.0, 1.0, -5.0)],
		["fitting", Vector3(-9.0, 1.7, 1.0), Vector3(-14.6, 1.2, -5.0)], ["street_front", Vector3(0.0, 2.5, 34.0), Vector3(0.0, 2.6, 12.0)]]],
	["pf_un_se", "n_un_se", "uni_rec", "O_civic_door", [Vector3(-11.0, 2.3, 6.0), Vector3(3.0, 1.0, -4.0)], [Vector3(11.0, 2.3, 6.0), Vector3(-5.0, 1.0, -3.0)], 0.0,
		[["cardio", Vector3(-1.5, 1.8, 1.0), Vector3(-8.0, 1.0, 5.0)], ["weights", Vector3(3.0, 1.8, 3.0), Vector3(10.0, 0.9, -1.0)],
		["stretch", Vector3(2.0, 1.8, 1.5), Vector3(-3.0, 0.6, -6.0)], ["lockers", Vector3(-7.2, 1.7, -2.6), Vector3(-10.5, 1.0, -5.5)],
		["desk", Vector3(0.0, 1.7, 3.0), Vector3(3.5, 1.2, 4.6)], ["street_front", Vector3(0.0, 2.5, 22.0), Vector3(0.0, 3.4, 7.0)]]],
	["lb_v_ne", "v_ne", "library", "O_civic_door", [Vector3(-11.0, 2.4, 7.0), Vector3(2.0, 1.0, -4.0)], [Vector3(11.0, 2.4, 7.0), Vector3(-3.0, 1.0, -4.0)], 0.0,
		[["desk", Vector3(0.5, 1.7, 6.5), Vector3(3.8, 1.3, 2.5)], ["stacks", Vector3(-2.0, 1.7, -6.5), Vector3(-8.0, 1.0, 2.0)],
		["reading", Vector3(2.0, 1.7, 0.5), Vector3(8.0, 1.0, -4.0)], ["words", Vector3(0.0, 1.7, -2.0), Vector3(0.0, 2.5, -7.6)],
		["children", Vector3(-3.5, 1.7, 3.0), Vector3(-8.0, 0.8, 6.0)], ["street_front", Vector3(0.0, 2.2, 22.0), Vector3(0.0, 2.6, 8.0)]]],
	["ec_apt_b2", "n_apt_b2_bw", "community_room", "O_civic_door", [Vector3(-11.0, 2.2, 6.0), Vector3(3.0, 1.0, -3.0)], [Vector3(11.0, 2.2, 6.0), Vector3(-4.0, 1.0, -3.0)], 0.0,
		[["tables", Vector3(0.0, 1.8, -1.5), Vector3(-5.0, 0.8, 4.0)], ["stage", Vector3(2.0, 1.7, 4.0), Vector3(6.0, 1.6, -6.5)],
		["kitchen", Vector3(-5.5, 1.7, -1.5), Vector3(-9.5, 1.0, -6.0)], ["front_wall", Vector3(0.0, 1.8, -2.0), Vector3(0.0, 1.8, 6.5)],
		["street_front", Vector3(0.0, 2.2, 20.0), Vector3(0.0, 2.6, 7.0)]]],
	["ds_ad5ne", "m_gr_ad5ne", "crown_car_care_row", "O_shopdoor", [Vector3(-8.3, 1.75, 5.8), Vector3(1.0, 1.2, 1.5)], [Vector3(2.5, 1.75, 5.8), Vector3(-6.0, 1.2, 2.0)], -4.08,
		[["classroom", Vector3(1.0, 1.7, 0.6), Vector3(-8.5, 1.2, -3.0)], ["theory", Vector3(-6.0, 1.7, 0.6), Vector3(2.5, 1.0, -3.5)],
		["reception", Vector3(-6.0, 1.7, 4.0), Vector3(2.5, 1.3, 3.2)], ["street_front", Vector3(-3.0, 1.8, 16.0), Vector3(-3.0, 2.6, 7.0)]]],
	["pw_j5sw", "g_v3_j5sw", "corner_shop", "O_shopdoor", [Vector3(-5.0, 1.75, 4.6), Vector3(2.0, 1.2, -2.2)], [Vector3(5.0, 1.75, 4.4), Vector3(-2.0, 1.2, -1.0)], 1.2,
		[["counter", Vector3(0.0, 1.65, 3.5), Vector3(0.0, 1.4, -2.2)], ["guitars", Vector3(2.0, 1.65, 2.5), Vector3(-5.6, 1.2, 2.0)],
		["stock", Vector3(3.85, 1.65, -1.0), Vector3(-2.0, 1.0, -5.4)], ["street_front", Vector3(0.0, 1.8, 16.0), Vector3(0.0, 2.4, 6.0)]]],
	["tt_j5ne", "g_v2_j5ne", "corner_next", "O_shopdoor", [Vector3(-4.9, 1.75, 4.8), Vector3(1.0, 1.0, -3.0)], [Vector3(4.9, 1.8, 4.6), Vector3(-3.0, 1.0, -3.0)], -3.0,
		[["studio", Vector3(-0.7, 1.65, 0.8), Vector3(-0.7, 0.8, -5.0)], ["counter", Vector3(-3.0, 1.65, 1.5), Vector3(1.2, 1.2, 3.6)],
		["words", Vector3(0.0, 1.65, -1.0), Vector3(5.5, 1.6, -1.2)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)]]],
	["pb_hs_b4", "n_hs_b4_amber", "pub", "O_shopdoor", [Vector3(-3.8, 1.75, 5.8), Vector3(1.0, 1.2, -3.0)], [Vector3(3.8, 1.75, 5.8), Vector3(-1.0, 1.2, -3.0)], -3.26,
		[["bar", Vector3(-1.5, 1.65, 4.0), Vector3(3.0, 1.3, -2.0)], ["booths", Vector3(1.0, 1.65, -5.8), Vector3(-3.5, 1.0, 1.5)],
		["pool", Vector3(-1.5, 1.7, 1.5), Vector3(1.0, 0.8, 5.0)], ["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.6, 7.0)],
		["street_side", Vector3(-16.0, 1.8, 2.0), Vector3(-4.5, 2.8, 2.0)]]],
	["ac_cc_b2", "n_cc_b2_n", "sixth_e_corner_bar", "O_shopdoor", [Vector3(5.2, 1.75, 5.8), Vector3(0.0, 1.2, -3.0)], [Vector3(-1.2, 1.75, 5.8), Vector3(4.0, 1.0, -3.0)], 4.9,
		[["bar", Vector3(3.5, 1.65, 4.0), Vector3(-1.0, 1.3, -2.0)], ["pool", Vector3(0.6, 1.7, -5.8), Vector3(3.1, 0.8, 0.0)],
		["street_front", Vector3(2.7, 1.8, 16.0), Vector3(2.7, 2.6, 7.0)]]],
	["sh_m_ne", "m_ne", "crown_fuel", "O_shopdoor", [Vector3(-4.3, 1.75, 3.4), Vector3(2.0, 1.2, -2.0)], [Vector3(4.3, 1.75, 3.4), Vector3(-2.0, 1.0, -2.0)], 3.76,
		[["till", Vector3(0.0, 1.65, 2.6), Vector3(3.3, 1.3, -1.8)], ["aisles", Vector3(-1.5, 1.7, 3.2), Vector3(-1.5, 1.0, -4.0)],
		["street_front", Vector3(0.0, 4.0, 30.0), Vector3(0.0, 3.0, 4.0)], ["pumps", Vector3(14.0, 3.0, 18.0), Vector3(0.0, 3.0, 10.0)]]],
	["dd_b1_7th", "n_apt_b1_7th", "corner_shops_7th", "O_shopdoor", [Vector3(3.4, 1.75, 5.8), Vector3(6.5, 1.3, -2.5)], [Vector3(8.4, 1.75, 5.8), Vector3(4.5, 1.3, -2.5)], 7.76,
		[["counter", Vector3(6.5, 1.65, 3.0), Vector3(5.5, 1.8, -2.2)], ["front", Vector3(6.0, 1.7, -0.2), Vector3(4.5, 1.0, 6.0)],
		["street_front", Vector3(5.9, 1.8, 16.0), Vector3(5.9, 2.6, 7.0)]]],
	["th_b1_be", "n_apt_b1_be", "taqueria", "O_shopdoor", [Vector3(-5.0, 1.75, 5.8), Vector3(1.5, 1.2, -2.6)], [Vector3(5.0, 1.75, 5.8), Vector3(-2.0, 1.0, -1.0)], 4.76,
		[["counter", Vector3(2.3, 1.65, 2.0), Vector3(2.3, 1.6, -2.6)], ["dining", Vector3(2.0, 1.75, -1.6), Vector3(-4.0, 0.9, 3.0)],
		["how_hot", Vector3(-3.0, 1.65, 1.0), Vector3(-3.0, 1.9, -2.6)], ["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.6, 7.0)]]],
	["sd_cc_b5w", "n_cc_b5_w", "amber6ne_corner", "O_shopdoor", [Vector3(-7.8, 1.75, 6.7), Vector3(1.5, 1.0, -2.5)], [Vector3(7.0, 1.8, -3.5), Vector3(-4.0, 1.0, 4.0)], 6.8,
		[["counter", Vector3(4.6, 1.65, 2.2), Vector3(0.3, 1.2, -2.6)], ["menus", Vector3(1.2, 1.6, 0.6), Vector3(0.3, 1.9, -4.9)],
		["staff", Vector3(0.6, 1.65, -3.7), Vector3(0.5, 1.3, 6.5)], ["lounge", Vector3(3.6, 1.6, 5.0), Vector3(8.2, 0.8, 1.2)],
		["booths", Vector3(-2.6, 1.6, 6.3), Vector3(-8.4, 1.2, 0.5)], ["communal", Vector3(-1.2, 1.7, 0.3), Vector3(-5.6, 0.9, 3.2)],
		["window_bar", Vector3(-6.6, 1.7, 3.6), Vector3(0.5, 1.1, 6.9)], ["grabgo", Vector3(4.2, 1.6, 0.6), Vector3(8.5, 1.0, -3.5)],
		["back_room", Vector3(3.9, 1.7, -5.3), Vector3(-6.0, 0.9, -7.3)],
		["street_corner", Vector3(17.0, 2.0, 17.0), Vector3(6.0, 3.0, 6.0)], ["street_front", Vector3(0.0, 1.8, 20.0), Vector3(0.0, 2.6, 7.6)],
		["street_side", Vector3(16.0, 1.8, 3.0), Vector3(8.8, 2.4, 3.0)]]],
	["sd_g4nw", "g_v2_g4nw", "corner_block", "O_shopdoor", [Vector3(-7.8, 1.75, 6.7), Vector3(1.5, 1.0, -2.5)], [Vector3(7.0, 1.8, -3.5), Vector3(-4.0, 1.0, 4.0)], 6.8,
		[["counter", Vector3(4.6, 1.65, 2.2), Vector3(0.3, 1.2, -2.6)], ["menus", Vector3(1.2, 1.6, 0.6), Vector3(0.3, 1.9, -4.9)],
		["staff", Vector3(0.6, 1.65, -3.7), Vector3(0.5, 1.3, 6.5)], ["lounge", Vector3(3.6, 1.6, 5.0), Vector3(8.2, 0.8, 1.2)],
		["booths", Vector3(-2.6, 1.6, 6.3), Vector3(-8.4, 1.2, 0.5)], ["communal", Vector3(-1.2, 1.7, 0.3), Vector3(-5.6, 0.9, 3.2)],
		["window_bar", Vector3(-6.6, 1.7, 3.6), Vector3(0.5, 1.1, 6.9)], ["grabgo", Vector3(4.2, 1.6, 0.6), Vector3(8.5, 1.0, -3.5)],
		["back_room", Vector3(3.9, 1.7, -5.3), Vector3(-6.0, 0.9, -7.3)],
		["street_corner", Vector3(17.0, 2.0, 17.0), Vector3(6.0, 3.0, 6.0)], ["street_front", Vector3(0.0, 1.8, 20.0), Vector3(0.0, 2.6, 7.6)],
		["street_side", Vector3(16.0, 1.8, 3.0), Vector3(8.8, 2.4, 3.0)]]],
	["ss_cc_b1n", "n_cc_b1_n", "alleyc_bike_repair", "O_shopdoor", [Vector3(-4.9, 1.75, -3.3), Vector3(2.0, 1.0, 4.0)], [Vector3(4.9, 1.8, -2.5), Vector3(-3.0, 1.0, 3.0)], -3.0,
		[["counter", Vector3(-1.5, 1.65, 1.8), Vector3(2.4, 1.2, 4.4)], ["clerk", Vector3(2.2, 1.65, 4.6), Vector3(-2.0, 1.2, -3.0)],
		["drinks", Vector3(-2.6, 1.6, 1.5), Vector3(-2.6, 1.2, -5.6)], ["aisle", Vector3(-4.6, 1.7, 3.0), Vector3(0.5, 1.0, -3.0)],
		["stock", Vector3(4.5, 1.7, -3.9), Vector3(1.0, 0.9, -5.4)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)],
		["street_near", Vector3(-3.0, 1.7, 10.5), Vector3(-2.5, 2.0, 5.9)]]],
	["ss_ind_nw", "i_vb_w600_n1400_nw", "truck_parts", "O_shopdoor", [Vector3(-4.9, 1.75, -3.3), Vector3(2.0, 1.0, 4.0)], [Vector3(4.9, 1.8, -2.5), Vector3(-3.0, 1.0, 3.0)], -3.0,
		[["counter", Vector3(-1.5, 1.65, 1.8), Vector3(2.4, 1.2, 4.4)], ["clerk", Vector3(2.2, 1.65, 4.6), Vector3(-2.0, 1.2, -3.0)],
		["drinks", Vector3(-2.6, 1.6, 1.5), Vector3(-2.6, 1.2, -5.6)], ["aisle", Vector3(-4.6, 1.7, 3.0), Vector3(0.5, 1.0, -3.0)],
		["stock", Vector3(4.5, 1.7, -3.9), Vector3(1.0, 0.9, -5.4)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)],
		["street_near", Vector3(-3.0, 1.7, 10.5), Vector3(-2.5, 2.0, 5.9)]]],
	["wg_fw_crest", "n_fw_crest", "salon", "O_shopdoor", [Vector3(-4.9, 1.75, -3.3), Vector3(2.0, 1.0, 4.0)], [Vector3(4.9, 1.8, 2.6), Vector3(-3.0, 1.0, -3.0)], -3.0,
		[["pharmacy", Vector3(2.0, 1.65, 0.5), Vector3(3.3, 1.4, -5.4)], ["aisles", Vector3(-2.0, 1.65, 3.2), Vector3(-2.0, 1.0, -3.0)],
		["checkout", Vector3(-1.0, 1.65, 1.6), Vector3(2.4, 1.2, 4.4)], ["street_front", Vector3(-1.0, 1.8, 16.0), Vector3(-1.0, 2.6, 6.0)]]],
	["wc_c_sw", "c_sw", "com_bank", "O_civic_door", [Vector3(-6.0, 1.75, 6.0), Vector3(2.0, 1.6, -3.0)], [Vector3(6.0, 1.75, 6.0), Vector3(-2.0, 1.6, -3.0)], 0.0,
		[["tellers", Vector3(0.0, 1.65, 2.6), Vector3(0.0, 1.8, -4.6)], ["officers", Vector3(-1.5, 1.65, 4.5), Vector3(-5.0, 1.0, 0.6)],
		["vault", Vector3(-1.5, 1.65, -3.4), Vector3(-4.3, 1.2, -4.6)], ["street_front", Vector3(0.0, 2.0, 22.0), Vector3(0.0, 3.6, 7.0)]]],
	["gc_cc_b3m", "n_cc_b3_main", "eighth_optician", "O_shopdoor", [Vector3(-5.2, 1.75, 6.0), Vector3(0.0, 1.0, -3.0)], [Vector3(1.8, 1.75, 6.0), Vector3(-4.0, 1.0, -2.0)], -1.1,
		[["stations", Vector3(-1.0, 1.65, 3.5), Vector3(-5.0, 1.2, -1.0)], ["till", Vector3(-3.0, 1.65, 1.0), Vector3(1.5, 1.2, 4.5)],
		["basins", Vector3(-1.5, 1.65, 1.5), Vector3(-1.8, 1.0, -3.2)], ["street_front", Vector3(-1.5, 1.8, 16.0), Vector3(-1.5, 2.6, 7.0)]]],
	["ph_wf_b2w", "n_wf_b2w", "cove_deli_and_wine", "O_shopdoor", [Vector3(-5.0, 1.75, 5.8), Vector3(1.0, 1.2, -3.0)], [Vector3(5.0, 1.75, 5.8), Vector3(-1.0, 1.2, -3.0)], -1.08,
		[["counter", Vector3(0.0, 1.65, 2.0), Vector3(0.0, 1.4, -4.9)], ["dining", Vector3(0.0, 1.75, -2.0), Vector3(-3.0, 0.9, 5.0)],
		["kitchen", Vector3(3.05, 1.65, -2.6), Vector3(-1.0, 1.0, -5.6)], ["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.6, 7.0)],
		["street_side", Vector3(16.0, 1.8, 2.4), Vector3(6.0, 4.0, 2.4)]]],
	["bb_ind_se", "i_vb_w800_n1600_se", "workwear_store", "O_shopdoor", [Vector3(-4.8, 1.75, 4.8), Vector3(1.5, 1.2, -1.5)], [Vector3(5.0, 1.75, 4.6), Vector3(-2.0, 1.2, -1.0)], -1.4,
		[["cases", Vector3(1.4, 1.6, 1.6), Vector3(1.4, 1.1, -1.8)], ["rack", Vector3(2.0, 1.65, 0.9), Vector3(2.0, 1.4, -2.2)],
		["range", Vector3(-4.9, 1.7, -3.4), Vector3(5.5, 1.4, -3.4)], ["range_window", Vector3(-2.0, 1.65, 0.6), Vector3(-2.0, 1.4, -5.0)],
		["street_front", Vector3(0.0, 1.8, 16.0), Vector3(0.0, 2.4, 6.0)], ["street_near", Vector3(-2.5, 1.7, 10.0), Vector3(-2.0, 2.0, 6.0)]]],
	["kfp_ind_ne", "i_vc_w600_n1400_ne", "shift_canteen", "O_shopdoor", [Vector3(-5.0, 1.75, 5.8), Vector3(1.0, 1.2, -3.0)], [Vector3(5.0, 1.75, 5.8), Vector3(-1.0, 1.2, -3.0)], -1.08,
		[["counter", Vector3(0.0, 1.65, 2.0), Vector3(0.0, 1.4, -4.9)], ["dining", Vector3(0.0, 1.75, -2.0), Vector3(-3.0, 0.9, 5.0)],
		["street_front", Vector3(0.0, 1.8, 18.0), Vector3(0.0, 2.6, 7.0)], ["street_side", Vector3(16.0, 1.8, 2.4), Vector3(6.0, 4.0, 2.4)]]],
	["bk_hs_b2", "n_hs_b2_amber", "stucco", "O_shopdoor", [Vector3(-8.6, 2.05, 5.0), Vector3(1.0, 1.4, -2.4)], [Vector3(8.6, 2.05, 5.0), Vector3(-1.0, 1.4, -2.4)], 0.0,
		[["counter", Vector3(0.0, 1.95, 4.0), Vector3(0.0, 1.8, -2.4)], ["dining", Vector3(3.0, 2.0, -1.8), Vector3(-6.0, 1.2, 3.0)],
		["street_front", Vector3(0.0, 2.0, 20.0), Vector3(0.0, 2.8, 6.0)]]],
	["ss_hs_b6", "n_hs_b6_ninth", "a1", "O_shopdoor", [Vector3(-8.6, 2.05, 5.0), Vector3(2.0, 1.3, -2.0)], [Vector3(8.6, 2.05, -2.6), Vector3(-2.0, 1.3, 3.0)], 0.0,
		[["clerk", Vector3(1.0, 1.95, 1.2), Vector3(5.4, 1.5, 4.4)], ["aisles", Vector3(0.0, 2.0, 4.5), Vector3(-4.0, 1.3, -4.0)],
		["street_front", Vector3(0.0, 2.0, 20.0), Vector3(0.0, 2.8, 6.0)]]],
	["og_hs_b3", "n_hs_b3_amber", "condo", "O_shopdoor", [Vector3(-8.1, 2.05, 4.5), Vector3(2.0, 1.3, -2.0)], [Vector3(8.1, 2.05, 4.5), Vector3(-2.0, 1.3, -2.0)], 0.0,
		[["tills", Vector3(1.0, 1.95, -1.5), Vector3(5.5, 1.3, 2.5)], ["women", Vector3(0.0, 1.95, 3.5), Vector3(-6.0, 1.3, -2.5)],
		["street_front", Vector3(0.0, 2.0, 19.0), Vector3(0.0, 2.8, 5.5)]]],
	["bk_m_nw", "m_nw", "crown_plaza", "O_shopdoor", [Vector3(13.6, 1.75, 0.8), Vector3(9.0, 1.2, -6.0)], [Vector3(6.6, 1.75, 0.8), Vector3(12.0, 1.2, -6.0)], 13.29,
		[["counter", Vector3(10.0, 1.65, -1.0), Vector3(10.0, 1.6, -6.2)], ["dining", Vector3(13.0, 1.75, -5.5), Vector3(7.0, 1.0, 0.0)],
		["street_front", Vector3(10.2, 1.8, 14.0), Vector3(10.2, 2.6, 2.0)]]],
	["hb_hs_b4", "n_hs_b4_amber", "hotel_bel", "O_civic_door", [Vector3(-1.0, 2.2, 6.0), Vector3(2.4, 1.8, -5.6)], [Vector3(-17.4, 2.3, 6.0), Vector3(-11.0, 1.4, -3.0)], -0.97,
		[["lobby", Vector3(-4.5, 2.3, 5.6), Vector3(2.4, 1.6, -6.0)], ["crown_room", Vector3(-6.6, 2.3, 5.6), Vector3(-16.0, 1.4, -3.6)], ["room101", Vector3(10.6, 2.3, 6.2), Vector3(13.2, 1.2, -3.2)], ["bathroom", Vector3(10.8, 2.2, -4.6), Vector3(14.6, 1.0, -7.3)], ["corridor", Vector3(4.0, 2.2, 5.6), Vector3(9.6, 1.6, -6.0)], ["street_front", Vector3(-1.0, 2.4, 24.0), Vector3(-1.0, 4.0, 7.0)]]],
	["m5_room", "m_gr_ad3se", "harbor_view_motel", "O_apt_door", [Vector3(1.2, 2.0, 4.2), Vector3(3.4, 0.9, -1.0)], [Vector3(4.2, 2.0, 4.2), Vector3(1.0, 1.0, -0.5)], 1.5,
		[["bed", Vector3(1.2, 2.0, 3.8), Vector3(3.6, 0.8, -1.2)], ["bathroom", Vector3(1.3, 2.0, -1.9), Vector3(3.2, 0.9, -4.4)], ["tv", Vector3(4.1, 1.9, -0.6), Vector3(1.0, 1.0, 0.4)], ["street_front", Vector3(1.5, 1.8, 14.0), Vector3(1.5, 2.0, 4.0)]]],
	["hm_hp_main", "n_hp_main", "hospital", "O_shopdoor", [Vector3(-1.6, 1.9, 8.8), Vector3(0.0, 1.2, 2.0)], [Vector3(16.6, 1.9, 8.6), Vector3(-4.0, 1.2, 0.0)], 2.2,
		[["information", Vector3(0.0, 1.9, 8.0), Vector3(0.0, 1.3, 1.0)], ["cafe", Vector3(-6.0, 1.9, 8.6), Vector3(-14.0, 1.2, 1.0)], ["ward", Vector3(7.8, 1.9, -2.0), Vector3(12.0, 1.0, -8.6)], ["ward_beds", Vector3(17.2, 1.9, -2.0), Vector3(8.0, 1.0, -8.0)], ["corridor", Vector3(1.0, 1.9, -2.0), Vector3(-12.0, 1.0, -8.0)], ["street_front", Vector3(0.0, 2.0, 24.0), Vector3(0.0, 2.6, 9.0)]]],
	["vt_b_ne", "b_ne", "lmk_village_theatre", "O_civic_door", [Vector3(-1.75, 2.1, 10.8), Vector3(-4.0, 1.4, 5.0)], [Vector3(6.6, 2.1, 10.8), Vector3(1.5, 1.3, 5.0)], 1.75,
		[["foyer", Vector3(-6.6, 2.2, 10.8), Vector3(3.0, 1.4, 4.5)], ["snacks", Vector3(0.0, 2.0, 9.0), Vector3(2.3, 1.4, 4.4)], ["auditorium", Vector3(6.8, 2.6, 3.4), Vector3(0.0, 1.2, -9.5)], ["stage", Vector3(0.0, 2.4, 2.6), Vector3(0.0, 1.4, -11.0)], ["street_front", Vector3(0.0, 2.4, 24.0), Vector3(0.0, 3.4, 10.0)]]],
	["rc_hs_b2", "n_hs_b2_amber", "church", "O_civic_door", [Vector3(0.0, 2.0, 9.8), Vector3(0.0, 1.4, -9.0)], [Vector3(-5.0, 2.4, 9.8), Vector3(2.0, 1.2, -4.0)], 0.0,
		[["nave", Vector3(0.0, 2.0, 9.6), Vector3(0.0, 1.6, -10.0)], ["altar", Vector3(-4.6, 2.0, -4.0), Vector3(0.0, 1.2, -10.0)], ["back", Vector3(0.0, 2.6, -6.6), Vector3(0.0, 1.4, 9.0)], ["street_front", Vector3(0.0, 2.4, 24.0), Vector3(0.0, 4.0, 10.0)]]],
	["fl_ferry", "n_ferry_landing", "terminal", "O_civic_door", [Vector3(0.0, 2.1, 4.4), Vector3(0.0, 2.0, -5.0)], [Vector3(-9.0, 2.2, 4.4), Vector3(4.0, 1.4, -3.0)], 0.0,
		[["tickets", Vector3(0.0, 2.1, 4.4), Vector3(0.0, 2.0, -5.0)], ["kiosk", Vector3(2.0, 2.0, 2.0), Vector3(8.0, 1.2, -1.4)], ["left_wall", Vector3(4.0, 2.0, 0.0), Vector3(-9.6, 1.8, 0.0)], ["street_front", Vector3(0.0, 2.4, 22.0), Vector3(0.0, 3.6, 5.0)]]],
	["mm_ferry", "n_ferry_landing", "museum", "O_shopdoor", [Vector3(0.0, 2.6, 8.8), Vector3(0.0, 1.6, -3.0)], [Vector3(-13.0, 2.6, 8.8), Vector3(3.0, 1.6, -2.0)], 0.0,
		[["the_bay", Vector3(0.0, 2.6, 8.4), Vector3(-1.0, 1.8, -1.0)], ["admission", Vector3(-2.0, 2.5, 8.0), Vector3(4.0, 1.8, 6.0)], ["naval_air", Vector3(0.0, 2.6, -3.6), Vector3(0.0, 1.6, -9.0)], ["shop", Vector3(0.0, 2.5, 4.0), Vector3(-10.0, 1.6, 6.0)], ["street_front", Vector3(0.0, 2.4, 24.0), Vector3(0.0, 3.0, 9.0)]]],
	["ch_v_ne", "v_ne", "city_hall", "O_civic_door", [Vector3(0.0, 2.0, 6.2), Vector3(0.0, 1.4, -3.0)], [Vector3(-12.0, 2.2, 6.2), Vector3(-8.5, 1.0, -4.6)], 0.0,
		[["information", Vector3(0.0, 2.0, 6.2), Vector3(0.0, 1.4, 0.0)], ["counters", Vector3(3.0, 2.0, 5.0), Vector3(9.0, 1.4, -3.0)], ["council", Vector3(-3.6, 2.2, 5.6), Vector3(-8.5, 1.0, -5.0)], ["street_front", Vector3(0.0, 2.4, 22.0), Vector3(0.0, 3.0, 7.0)]]],
	["ct_cc_b1", "n_cc_b1_court", "courthouse", "O_civic_door", [Vector3(0.0, 2.9, 8.8), Vector3(0.0, 2.4, -5.0)], [Vector3(-12.6, 3.0, 8.8), Vector3(4.0, 2.2, 5.0)], 0.0,
		[["hall", Vector3(-6.0, 3.0, 8.8), Vector3(6.0, 2.2, 5.0)], ["courtroom", Vector3(0.0, 3.0, 3.4), Vector3(0.0, 2.2, -8.0)], ["jury", Vector3(-5.0, 3.0, -1.0), Vector3(7.6, 2.0, -4.6)], ["gallery", Vector3(0.0, 3.2, -6.4), Vector3(0.0, 2.2, 3.0)], ["street_front", Vector3(0.0, 3.0, 24.0), Vector3(0.0, 4.0, 10.0)]]],
	["fh_un_ne", "n_un_ne", "uni_hall", "O_civic_door", [Vector3(0.0, 2.3, 7.8), Vector3(0.0, 1.6, 3.0)], [Vector3(-15.0, 2.4, 7.8), Vector3(4.0, 1.4, 3.0)], 0.0,
		[["hall", Vector3(-8.0, 2.4, 7.8), Vector3(6.0, 1.4, 4.0)], ["lecture", Vector3(7.4, 2.6, 2.4), Vector3(0.0, 1.2, -7.0)], ["front_of_hall", Vector3(-6.0, 2.4, -7.8), Vector3(5.0, 1.2, 2.0)], ["study", Vector3(-11.0, 2.4, 2.4), Vector3(-14.0, 1.0, -5.0)], ["street_front", Vector3(0.0, 2.6, 24.0), Vector3(0.0, 3.2, 9.0)]]],
	["am_un_nw", "n_un_nw", "uni_museum", "O_civic_door", [Vector3(0.0, 2.0, 6.2), Vector3(0.0, 1.6, -4.0)], [Vector3(-11.0, 2.2, 6.2), Vector3(-7.0, 1.8, -4.0)], 0.0,
		[["foyer", Vector3(0.0, 2.0, 6.2), Vector3(0.0, 1.6, -4.0)], ["gallery1", Vector3(-3.6, 2.0, 5.6), Vector3(-9.0, 1.8, -4.0)], ["gallery2", Vector3(3.6, 2.0, 5.6), Vector3(9.0, 1.8, -4.0)], ["sea_wall", Vector3(-6.0, 2.0, 0.0), Vector3(-11.6, 1.9, 0.0)], ["street_front", Vector3(0.0, 2.4, 22.0), Vector3(0.0, 3.4, 7.0)]]],
	["ci_wf_b1", "n_wf_b1w", "casa_del_mar_inn", "O_civic_door", [Vector3(0.0, 1.9, 4.0), Vector3(2.8, 1.4, -2.0)], [Vector3(-5.2, 2.0, 4.2), Vector3(3.0, 1.2, -2.0)], 0.0,
		[["room1", Vector3(6.0, 1.9, 4.2), Vector3(8.0, 0.8, -1.6)], ["room1_bath", Vector3(6.2, 1.9, -2.3), Vector3(8.0, 0.9, -4.4)], ["lobby", Vector3(5.2, 1.9, 3.8), Vector3(-4.0, 1.2, -2.0)], ["street_front", Vector3(0.0, 2.2, 18.0), Vector3(0.0, 2.6, 5.0)]]],
	["home_n1", "n_hs_b6_tenth", "n1", "O_shopdoor", [Vector3(-0.2, 2.1, 3.5), Vector3(-0.2, 1.4, 0.0)], [Vector3(5.2, 2.1, 3.4), Vector3(-2.0, 1.2, -1.0)], -0.2,
		[["hall", Vector3(-0.5, 2.1, 3.5), Vector3(0.7, 1.6, -1.0)], ["stair", Vector3(-0.9, 2.0, 2.6), Vector3(0.7, 2.6, -2.4)], ["living", Vector3(-1.6, 2.1, 3.2), Vector3(-5.4, 1.2, 0.4)], ["reading_bay", Vector3(-2.0, 2.1, 1.0), Vector3(-3.3, 1.1, 4.6)], ["kitchen", Vector3(1.6, 2.1, 3.4), Vector3(5.6, 1.3, -0.4)], ["dining", Vector3(1.8, 2.1, -1.0), Vector3(3.6, 1.0, 3.4)], ["study", Vector3(-1.9, 2.1, -1.1), Vector3(-4.2, 1.1, -4.6)], ["bathroom", Vector3(-0.2, 2.1, -2.55), Vector3(-0.4, 1.0, -5.0)], ["utility", Vector3(2.2, 2.1, -1.6), Vector3(4.2, 1.0, -5.0)], ["landing", Vector3(0.7, 5.3, -3.4), Vector3(0.7, 4.4, 2.0)], ["bedroom", Vector3(-1.5, 5.3, -2.2), Vector3(-5.4, 4.2, 0.0)], ["guest_room", Vector3(2.8, 5.3, -2.2), Vector3(5.4, 4.2, 0.2)], ["street_front", Vector3(-0.2, 2.6, 18.0), Vector3(-0.2, 3.4, 4.0)]]]]
var out := "user://room_shots"
var only: PackedStringArray = []   # --only=room,room
var nosun := false
var alone := false
var quick := false

func _init() -> void: _run.call_deferred()

func _run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--only="): only = a.trim_prefix("--only=").split(",")
		if a == "--alone": alone = true
		if a == "--quick": quick = true      # (29 Nov) 8 frames a view, and only door, back, corner and the room's own views (no swing / edge)      # (29 Nov, Yasin: "I really don't need to see what's around the shops") only the shop's building
		if a == "--nosun": nosun = true      # (29 Nov) diagnosis: no sunlight, to tell light leaks from the room's own lights
	DirAccess.make_dir_recursive_absolute(out)
	var env := Environment.new()
	var sky := Sky.new(); var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color(0.32, 0.52, 0.82); psm.sky_horizon_color = Color(0.72, 0.8, 0.88)
	sky.sky_material = psm; env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.62, 0.64, 0.68); env.ambient_light_energy = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new(); we.environment = env; root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-48, -35, 0); sun.light_energy = 1.25; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 120.0; root.add_child(sun)
	if nosun: sun.visible = false
	var world := Node3D.new(); world.name = "World"; root.add_child(world)
	var pieces: Array = [] if alone else K.place_layout(world)
	var gp := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(4000, 4000); gp.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.36, 0.42, 0.3); gp.material_override = gm; gp.position.y = -0.05
	world.add_child(gp)
	# water (as the city-kit preview draws it; the ground plane is cut round it)
	var wrects: Array = []
	for pc: Node in world.find_children("*", "Node3D", true, false):
		if not pc.has_meta(&"water"): continue
		var o := (pc as Node3D).global_position
		for e: Array in pc.get_meta(&"water"): wrects.append([o.x + float(e[0]), o.z + float(e[1]), o.x + float(e[2]), o.z + float(e[3]), o.y + float(e[4])])
	if not wrects.is_empty():
		var wm := StandardMaterial3D.new(); wm.albedo_color = Color(0.07, 0.24, 0.25); wm.roughness = 0.12
		var hb := Rect2(Vector2(wrects[0][0], wrects[0][1]), Vector2.ZERO)
		for r: Array in wrects:
			var wq := MeshInstance3D.new(); var qm := PlaneMesh.new(); qm.size = Vector2(float(r[2]) - float(r[0]), float(r[3]) - float(r[1])); wq.mesh = qm
			wq.position = Vector3((float(r[0]) + float(r[2])) * 0.5, float(r[4]), (float(r[1]) + float(r[3])) * 0.5); wq.material_override = wm; world.add_child(wq)
			hb = hb.expand(Vector2(r[0], r[1])).expand(Vector2(r[2], r[3]))
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var L := -2000.0; var Rr := 2000.0
		for q: Rect2 in [Rect2(L, L, Rr - L, hb.position.y - L), Rect2(L, hb.end.y, Rr - L, Rr - hb.end.y), Rect2(L, hb.position.y, hb.position.x - L, hb.size.y), Rect2(hb.end.x, hb.position.y, Rr - hb.end.x, hb.size.y)]:
			var p0 := Vector3(q.position.x, 0, q.position.y); var p1 := Vector3(q.end.x, 0, q.position.y); var p2 := Vector3(q.end.x, 0, q.end.y); var p3 := Vector3(q.position.x, 0, q.end.y)
			for v: Vector3 in [p0, p1, p2, p0, p2, p3]: st.set_normal(Vector3.UP); st.add_vertex(v)
		gp.mesh = st.commit(); gm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var regs: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/coronado_kit/textures/city_layout.json")).regions
	var rc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(D + "room_contracts.json")).models
	for cf in DirAccess.get_files_at(D):      # (29 Nov) the other zones' contracts too: a model only they list stopped the script
		if cf.begins_with("room_contracts_") and cf.ends_with(".json"):
			var cv: Variant = JSON.parse_string(FileAccess.get_file_as_string(D + cf))
			if cv is Dictionary: rc.merge((cv as Dictionary).get("models", {}), false)
	var cam := Camera3D.new(); cam.fov = 62.0; cam.near = 0.05; cam.far = 1500.0; root.add_child(cam)
	var shots: Array = []
	for rr: Array in ROOMS:
		if not only.is_empty() and not only.has(String(rr[0])): continue
		var bld: Node3D = null
		for n: Node3D in pieces:
			if String(n.get_meta(&"piece")) != String(rr[1]): continue
			var b := n.get_node_or_null("Buildings/" + String(rr[2])) as Node3D
			if b: bld = b
		if bld == null and alone: bld = _alone_building(String(rr[0]), world)
		if bld == null: print("RS no building ", rr); continue
		var model := String(bld.get_meta(&"kit")) if bld.has_meta(&"kit") else ""
		var door: Dictionary = _front_door(rc, model, String(rr[3]), float(rr[6]) if rr.size() > 6 else INF)
		if door.is_empty(): print("RS no door ", model, " ", rr[3], " ", rr[6] if rr.size() > 6 else "", " ", rc.has(model))
		_open_ground_floor(bld, regs, rc[model], room_meta(String(rr[0])))
		var room: Node3D = (load(D + "rooms/" + String(rr[0]) + ".scn") as PackedScene).instantiate()
		room.transform = bld.global_transform
		world.add_child(room)
		# cameras in the building's frame: street (through the door), at the door looking in, back corner looking out
		var xf := bld.global_transform
		var dx := float(door.along); var dz := float(door.plane); var fy := float(door.y0)
		var c: Dictionary = rc[model]; var fw: Array = c.footprint_wd
		var hw := float(fw[0]) * 0.5 - 0.6; var back := -float(fw[1]) * 0.5 + 0.9
		var views := [["street", Vector3(dx + 1.2, fy + 1.6, dz + 5.0), Vector3(dx, fy + 1.3, dz - 4.0)],
			["door", Vector3(dx, fy + 1.65, dz - 0.6), Vector3(dx * 0.4, fy + 1.0, back)],
			["back", rr[4][0], rr[4][1]], ["corner", rr[5][0], rr[5][1]],
			["front", Vector3(dx * 0.6 + 0.6, fy + 1.7, dz + 9.0), Vector3(dx * 0.6 + 0.6, fy + 1.4, dz - 3.0)],
			["doorclose", Vector3(dx + 1.6, fy + 1.6, dz + 2.2), Vector3(dx, fy + 1.2, dz)],
			["swing", Vector3(dx + 2.6, fy + 1.7, dz + 3.4), Vector3(dx, fy + 1.1, dz)],
			["swingout", Vector3(dx - 1.2, fy + 1.7, dz - 2.6), Vector3(dx + 0.3, fy + 1.1, dz + 1.0)]]
		for o: Dictionary in c.openings:
			if int(o.floor) == 0 and String(o.facade) == "front" and (String(o.region) == "O_storefront" or String(o.region) == "O_civic_win"):
				var e1 := float(o.along) + float(o.w) * 0.5
				views.append(["edge", Vector3(e1 + 1.4, float(o.y0) + 1.5, float(o.plane) + 1.8), Vector3(e1 - 0.2, float(o.y0) + 1.3, float(o.plane))])
				break
		if quick: views = views.filter(func(v: Array) -> bool: return String(v[0]) in ["door", "back", "corner"])
		if rr.size() > 7:
			for ev: Array in rr[7]: views.append(ev)
		for v: Array in views:
			cam.global_position = xf * (v[1] as Vector3); cam.look_at(xf * (v[2] as Vector3))
			# the doors: held shut for every view but "swing", where they stand 75 % open (the preview cannot walk)
			for lf: Node in room.find_children("DoorLeaf_*", "Node3D", false, false):
				if lf.get_script() != null:
					lf.set("amount", 0.0); lf.set("force_open", 0.75 if String(v[0]).begins_with("swing") else 0.0)
			for i in (8 if quick else 40): await process_frame
			await RenderingServer.frame_post_draw
			var p := out.path_join("%s_%s.png" % [rr[0], v[0]])
			root.get_viewport().get_texture().get_image().save_png(p); shots.append(p)
			print("RS %s_%s draws=%d prims=%d" % [rr[0], v[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		# the room's own cost
		var tris := 0; var draws := 0
		for gi: GeometryInstance3D in room.find_children("*", "GeometryInstance3D", true, false):
			var m: Mesh = (gi as MeshInstance3D).mesh if gi is MeshInstance3D else ((gi as MultiMeshInstance3D).multimesh.mesh if gi is MultiMeshInstance3D else null)
			var cnt := (gi as MultiMeshInstance3D).multimesh.instance_count if gi is MultiMeshInstance3D else 1
			if m == null: continue
			draws += m.get_surface_count()
			tris += (m.get_faces().size() / 3) * cnt
		print("RS_ROOM %s draws=%d tris=%d lights=%d" % [rr[0], draws, tris, room.get_node("Lights").get_child_count()])
		if alone: room.queue_free(); bld.queue_free()      # (alone: every shop stands at the origin, one at a time)
	quit()

## --alone: the room's kit building by itself at the origin (its model from the room's assignment row)
func _alone_building(room: String, world: Node3D) -> Node3D:
	for f in DirAccess.get_files_at(D):
		if not (f.begins_with("assignment_") and f.ends_with(".json")): continue
		var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(D + f))
		var rows: Array = (v as Dictionary).get("rooms", []) if v is Dictionary else (v if v is Array else [])
		for r: Variant in rows:
			if not (r is Dictionary) or String((r as Dictionary).get("built", "")) != room: continue
			var model := String(r.model); var base := model.get_file()
			var p := "res://map_dc/coronado/city_kit/buildings/%s/%s_near.scn" % [base, base]
			if not ResourceLoader.exists(p):      # the kit's own model (civic, extras, urban ... are not copied into the city kit)
				var kd := "res://assets/coronado_kit/buildings/%s/%s/" % [model.get_base_dir(), base]
				for kf in DirAccess.get_files_at(kd):
					if kf.ends_with("_near.glb"): p = kd + kf; break
			if not ResourceLoader.exists(p): print("RS no building scene ", p); return null
			var holder := Node3D.new(); holder.name = room + "_building"; holder.set_meta(&"kit", model)
			var near: Node3D = (load(p) as PackedScene).instantiate(); near.name = "near"; holder.add_child(near)
			world.add_child(holder)
			return holder
	return null

func _front_door(rc: Dictionary, model: String, region: String, along := INF) -> Dictionary:
	for o: Dictionary in (rc[model] as Dictionary).openings:
		if String(o.region) == region and String(o.facade) == "front" and int(o.floor) == 0 and (along == INF or absf(float(o.along) - along) < 0.1): return o
	return {}

## preview only: drop the near mesh's ground-floor door and window panels (triangles mapped into an opening region,
## inside that opening's rectangle) in memory; the room supplies frames, glass and reveals there. The game cuts the
## same openings at bake time (PLAN.md section 3); the locked piece files are not touched.
const OPEN := ["O_shopdoor", "O_civic_door", "O_storefront", "O_win_", "O_glass_plain", "O_civic_win", "O_small_"]
func room_meta(name: String) -> Array:
	var rn: Node = (load(D + "rooms/" + name + ".scn") as PackedScene).instantiate()
	var c: Array = rn.get_meta(&"cut", [])
	rn.free()
	return c

func _open_ground_floor(bld: Node3D, regs: Dictionary, contract: Dictionary, cut: Array = []) -> void:
	var near := bld.get_node_or_null("near") as MeshInstance3D
	if near == null: return
	var ops: Array = []
	for o: Dictionary in contract.openings:
		if int(o.floor) != 0: continue
		if not OPEN.any(func(p: String) -> bool: return String(o.region).begins_with(p)): continue
		if not regs.has(o.region): continue
		if not cut.is_empty() and not cut.any(func(c: Array) -> bool: return String(c[0]) == String(o.facade) and absf(float(c[1]) - float(o.along)) < 0.05): continue
		ops.append(o)
	var src: Mesh = near.mesh
	var am := ArrayMesh.new(); var dropped := 0
	for si in src.get_surface_count():
		var a := src.surface_get_arrays(si)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var t: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		for k in idx.size() / 3:
			var i0 := idx[k * 3]; var i1 := idx[k * 3 + 1]; var i2 := idx[k * 3 + 2]
			var cu := (t[i0] + t[i1] + t[i2]) / 3.0; cu.x = fposmod(cu.x, 1.0)
			var cp := near.transform * ((v[i0] + v[i1] + v[i2]) / 3.0)
			var drop := false
			for o: Dictionary in ops:
				var uv: Array = regs[o.region].uv
				if not (cu.x >= float(uv[0]) and cu.x <= float(uv[2]) and cu.y >= float(uv[1]) and cu.y <= float(uv[3])): continue
				var fr := String(o.facade) == "front" or String(o.facade) == "back"
				var along := cp.x if fr else cp.z; var pl := cp.z if fr else cp.x
				if absf(along - float(o.along)) <= float(o.w) * 0.5 + 0.05 and cp.y >= float(o.y0) - 0.05 and cp.y <= float(o.y1) + 0.05 and absf(pl - float(o.plane)) < 0.3: drop = true; break
			if drop: dropped += 1; continue
			keep.append(i0); keep.append(i1); keep.append(i2)
		a[Mesh.ARRAY_INDEX] = keep
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		am.surface_set_material(si, src.surface_get_material(si))
	near.mesh = am
	print("RS opened %s: %d openings, %d triangles dropped" % [bld.name, ops.size(), dropped])
