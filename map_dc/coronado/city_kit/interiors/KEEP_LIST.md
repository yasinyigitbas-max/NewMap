# Indoor places to keep (draft, 29 Nov 2026, agreed with Yasin in chat; NOT built yet)

## Why
- On main there are 194 enterable places (`interiors/builtin/indoors_spec.json`), all furnished by the template generator
  (`tools/city/rooms/builtin/indoors/layouts.py`, 129 templates for 96 kinds): mostly empty, copies, and props facing
  the wrong way (the facing check reads the slot marker, never the prop model's real front).
- Yasin, 29 Nov: "there are still too many indoor rooms". GTA SA had about 150 interior entries, with chains openly reusing
  1-5 designs (24/7: 3, Ammu-Nation: 5, Cluckin' Bell: 1); GTA IV had fewer, but each one was hand-dressed and dense.
- The plan: about 45 places in about 28 hand-made designs. Chains reuse their one design across branches.

## Yasin's decisions (29 Nov)
- Kept shops are parody chains with their full dressing: signs, logo, menu boards, cups / bags, uniforms, posters.
- "Burger Kong", not McTrump. "6 Seven", not 6-Twelve.
- A gun shop is needed: there are guns in the game, and it is a learning game for adults.
- "Forget about the story locations. Story will change entirely." Nothing here is kept for the story.
- It is an English-learning game: a few places where learning takes place.

## The closed shops' land: unchanged
A closed room changes no piece, land, layout or lock: the building, its shopfront and its sign stay, and the bake simply
does not open that bay. Option (not decided): a cheap painted "fake room" in closed shop windows, or "For Lease" signs.

## A. Learning places (4, one of a kind)
| # | Place | What is learned there |
|---|---|---|
| 1 | English school classroom | lessons, picture cards, the practice tests, the word book |
| 2 | Crownado Public Library | reading, the lesson pages, a word wall |
| 3 | Community centre "English Club" | drop-in conversation practice with NPCs, repeats the lessons already met |
| 4 | Driving school office | road rules as imperatives, the theory test as a quiz |

## B. Services (7, one of a kind)
| # | Place | Use |
|---|---|---|
| 5 | Hospital emergency department | healing / waking up after a fall |
| 6 | Police station front desk | arrest / bail / reporting |
| 7 | Pawn shop | selling things |
| 8 | Tattoo parlour | the look |
| 9 | Pub | drinks, karaoke, people |
| 10 | Dive bar | the rough side |
| 11 | Hotel lobby | a room for the night |

## C. Parody chains (one design each, reused)
| Kind | Name | Parody of | Branches |
|---|---|---|---|
| Coffee | Starducks | Starbucks | 3 |
| Burgers | Burger Kong | Burger King / McDonald's | 3 |
| Chicken | KFP: Kentucky Fried Pigeon | KFC | 2 |
| Pizza | Pizza Hurt | Pizza Hut | 2 |
| Tacos | Taco Hell | Taco Bell | 1 |
| Donuts | Drunkin' Donuts | Dunkin' | 1 |
| Convenience, 24h | 6 Seven | 7-Eleven | 4 |
| Gas station shop | Shoal | Shell | every gas station (only 1 kiosk room today) |
| Pharmacy | Wallgreed's | Walgreens | 2 |
| Bank | Wells Cargo | Wells Fargo | 2 |
| Supermarket | Trader Jose's | Trader Joe's | 1 |
| Clothes | Old Gravy | Old Navy | 2 |
| Barber | Grate Clips | Great Clips | 2 |
| Gym | Planet Fitless | Planet Fitness | 1 |
| Car repair / respray | Iffy Lube | Jiffy Lube | 1 |
| Motel | Motel 5½ | Motel 6 | 1 |
| Gun shop | Big Bang Firearms | (not Ammu-Nation: that is Rockstar's) | 2 |

Total: 11 one-of-a-kind + about 30 chain branches = about 41 places, 28 designs (plus gas stations).

## Order of work
1. ~~Prop facing for all 165 props~~ dropped (Yasin: "since we will be hand making all the new ones, can't we skip
   this"): facing is checked per room, for the props each design uses (facing_audit.gd --props=...).
2. Pilot: Starducks (b_nw), 6 Seven (g_v3_g4sw) and the Crownado English School (n_cc_b2_n): built as drafts on
   29 Nov, waiting for Yasin's look (review/chains_29nov). Names say Crownado, never Coronado (Yasin 29 Nov).
   Then Burger Kong (m_ne, the old McDowell's) and Big Bang Firearms with its range (g_v2_j4se row_b, the old Taco
   Shack), 29 Nov, drafts. Pictures: room_shots.gd --alone --quick (the shop's building only).
   Then the police front desk (pd_v_se, v_se) and the Island Hospital emergency department (er_hp, n_hp_main er_wing),
   29 Nov, drafts; the buildings keep their painted POLICE / ISLAND HOSPITAL / EMERGENCY signs.
   Then KFP (m_gr_ad5ne), Pizza Hurt (m_gr_ad5nw, the whole corner), Wallgreed's (n_hp_west) and Wells Cargo
   (n_hs_b2_amber), 29 Nov, drafts.
   Then Iffy Lube (m_gr_ad5ne quick_lube, with its two bays), Motel 5½ (m_gr_ad3se, the motel's office) and Grate
   Clips (n_apt_b1_bw), 29 Nov, drafts.
   Then Trader José's (n_cc_b6, the whole ground floor of the flats), Old Gravy (n_cc_b2_7th, the department store's
   ground floor) and Planet Fitless (n_un_se, the campus Rec Center: the Iron Tide Gym lost its room on 22 Nov), 29 Nov, drafts.
   Then the learning places: the Crownado Public Library (v_ne), the English Club (n_apt_b2_bw, the Glorietta Hill
   community room on club night) and the Crownado Driving School (m_gr_ad5ne, the old Strand Auto Parts), 29 Nov, drafts.
   Then the one-off places: Textbook Pawn & Loan (g_v3_j5sw), Black Anchor Tattoo (g_v2_j5ne), The Crown & Anchor pub
   (n_hs_b4_amber), The Alley Cat dive bar (n_cc_b2_n) and the Casa del Mar Inn's lobby (n_wf_b1w), 29 Nov, drafts; a pool
   table in both bars (Yasin: "don't forget to use the pool table in bars"); each with its clerk in its own uniform.
   Then Shoal (m_ne, the gas station: every board of it, the canopy, the pumps, the price pylon), Drunkin' Donuts
   (n_apt_b1_7th) and Taco Hell (n_apt_b1_be), 29 Nov, drafts. Every kind on the list now has its first place.
   Then 9 branches (Yasin: "go for them"), each the flagship's design in another building of the same kit model:
   Starducks n_cc_b5_w, g_v2_g4nw; 6 Seven n_cc_b1_n, i_vb_w600_n1400_nw; Wallgreed's n_fw_crest; Wells Cargo c_sw;
   Grate Clips n_cc_b3_main; Pizza Hurt n_wf_b2w; Big Bang i_vb_w800_n1600_se. 39 places.
   No branch possible this way (no other building of the model has a shop): Burger Kong, KFP (mod_fastfood: the
   only other one is the pawn shop), Old Gravy (the only department store); the third 6 Seven (every
   ck_svc_trade_1d with a shop is taken). These need a design fitted to another model, or a building that has no
   shop today - Yasin's call.
   Yasin 29 Nov: "Option A" (the design fitted to another model). Built: KFP in i_vc_w600_n1400_ne (orange corner,
   the old Shift Canteen); Burger Kong in n_hs_b2_amber (stucco flats, the old Rosa's Taqueria) and in m_nw's Crown
   Plaza strip mall bay x 6 .. 14.37 (the old Cove Kitchen, the sign on the parapet over the arcade); 6 Seven in
   n_hs_b6_ninth (stucco flats, the old Hilltop Market); Old Gravy in n_hs_b3_amber (beach condo, the old Swim & Sun).
   check_rooms 0, clerks in uniform (test_shop_staff PASS). 44 places.
3. The rest of the list, one design at a time; Yasin approves the buildings for each branch.
4. The other ~150 rooms closed in the bake (no piece changes).

## Yasin's decisions on the rooms' build (29 Nov)
- Opaque windows everywhere ("replace them all with their opaque window variants"; see-through windows cost too much on
  a phone): only the entrance is cut. Inside, windows are dressed shut (frame, lit frosted pane, blinds). From the
  street a kept shop's storefront shows a picture of its own room (tools/city/rooms/storefront_pics.gd), one quad.
- Above the old indoor budgets is fine without see-through windows ("outside world won't be rendered in the shops").
- Zero loading: the room wakes with its building, the door is the only way in, nothing waits.
- Signs sized to the shop ("the outside sign is way too small for the size of the shop"): a box sign the length of
  each storefront, a blade sign at the door.
- Clerks in the chain's uniform ("change their aprons and accessories to match the chain stores designs").

## The hero places, the hotel rooms, the hospital (Yasin 29 Nov: "Build the hotel rooms, hospital ward and main lobby, indoors of hero locations too")
Built 29 Nov, drafts, check_rooms 0, the staff in uniform (test_shop_staff PASS on all 51 staffed places):
- Hotel Bel (hb_hs_b4, landmarks/lmk_hotel_bel): the grand lobby, the Crown Room (bar and tables), the east corridor and
  ROOM 101 (a suite: bed, sofa and TV, desk, armchairs, its bathroom with the tub). Four working doors.
- Casa del Mar Inn (ci_wf_b1): ROOM 1 off the lobby (bed, dresser and TV, its bathroom).
- Motel 5 1/2 room 6 (m5_room): a guest room behind its own unit door. NEEDS THE BAKE: the bake opens only shop and civic
  doors (bake_runtime.gd ROOM_OPEN / ROOM_DOORS); add O_apt_door there for a room that names it (room_lib "entry").
- Island Hospital (hm_hp_main, public/pub_hospital): INFORMATION with the nurse, the waiting benches, the Atrium Cafe,
  flowers and cards, WARD 3 (five beds behind curtains, the nurses' station, a chair for each visitor), the corridor.
- Village Theatre (vt_b_ne): the foyer (box office, snacks, posters) and the auditorium (98 seats, the stage, curtains).
- Red Spire Church (rc_hs_b2): the nave, 22 pews, the altar, the lectern, hymns, WELCOME, THIS WEEK.
- Ferry Landing terminal (fl_ferry): ticket windows, DEPARTURES, machines, benches, the newsstand, timetable and fares.
- Maritime Museum (mm_ferry): ADMISSION, the shop, THE BAY (the old launch, cases, paintings, the chart table), NAVAL AIR.
- City Hall (ch_v_ne): INFORMATION, TAKE A NUMBER, PERMITS and PAY BILLS with the offices behind, the council chamber.
- Courthouse (ct_cc_b1): the hall (the line, TODAY IN COURTROOM 1), courtroom 1 (judge, witness, jury, counsel, the
  public), the jury room, the judge's chambers.
- Founders Hall (fh_un_ne): the entrance hall and LECTURE HALL A, the study room, the professors' office.
- University Art Museum (am_un_nw): ADMISSION, the sculpture court, GALLERY 1: THE SEA, GALLERY 2: PEOPLE.
- Not built: the stadium (public/pub_stadium is an open bowl: the kit model has no door to walk in by).
- Each place has its A1 words board (brand_art.py heroes()); the new uniforms: theatre, ferry, museum, cityhall, court,
  university, artmuseum. The map of every walk-in place: review/walkin_map.png (tools/city/rooms/walkin_map.py).

## The player's home (30 Nov, Yasin: "Completely remake it"; "Unlock and work")
home_n1: 10th St, n_hs_b6_tenth lot n1, the plain houses/tudor_brick, two floors.
- Ground: HALL (the bench for the shoes with the key rack over it, coat hooks, mirror, the stair), LIVING (sofa facing the
  TV, the reading chair in the bay with its lamp, bookcase), KITCHEN-DINER (fridge, sink under the side window, stove; the
  table by the front window; sideboard), STUDY (back left: the desk under the back window, bookcases, the word board),
  BATHROOM (tub under the high window, basin and mirror, toilet), UTILITY (washer and dryer, pantry, ironing board).
- Attic (a 16-step stair; the floor at 3.72, knee walls 1.3 m, the collar at 6.4): BEDROOM (the bed's head on the gable
  under the ridge, nightstands and lamps, dresser and mirror, an armchair), GUEST ROOM, the LANDING round the stairwell.
- The kit variant tudor_brick_player and its furniture.json are no longer used (assets/: left as they are).
- The bake gives the stair, the attic floor, its railings and walls collision (meta walk_boxes), and every room's
  partitions (meta solids) - to be seen in the game at the next bake.

## For the city roll-out (Yasin 29 Nov: "I want these cheap extras too when the time comes to roll out to the city")
- Closed shops: a painted "fake room" in the window (an interior-mapping shader on the storefront glass: a room seen
  in depth, no room drawn), or, on a few, "For Lease" / "Closed" signs. They then read as real shops, not dead boxes.
- 29 Nov (Yasin: "go for all other than the bake and build"): MADE, NOT WIRED INTO THE BAKE.
  - fake_rooms/fake_room.gdshader: one quad per window, the view ray traced into a 6 x 3 x 5 m box, each face painted
    from a photograph; unshaded, a little glass reflection; one material per set, the window's numbers as instance
    uniforms (floor height, room width, where the glass sits in the room, the shop's light).
  - fake_rooms/<set>_{back,left,right,floor,ceil}.jpg: five rooms built from the kit's own indoor props and
    photographed flat (tools/city/rooms/fake_room_sets.gd): shop, cafe, office, clothes, empty.
  - fake_rooms/sign_{for_lease,for_rent,opening_soon,closed}.png (brand_art.py closed): A1 English on the glass / door.
  - closed_extras.json (tools/city/rooms/closed_plan.py): 116 closed shops - the set by kind, about 1 in 6 empty with
    FOR LEASE / FOR RENT / OPENING SOON, about 1 in 8 SORRY WE'RE CLOSED on the door; 34 civic places (churches,
    halls, lobbies, lecture rooms) keep their painted windows.
  - rooms/closed_extras.gd: dress(plan entry, contract) -> the quads in the building's frame (ground floor, front, in
    the shop's bay; a long bay: the windows by its door). The bake adds it under the building when it closes a room.
  - Preview: tools/city/rooms/closed_preview.gd; review/chains_29nov/closed_extras.jpg (10 shops in their pieces).

## Open
- The clerks (29 Nov, Yasin: "do all of the uniforms and put them behind the counters"): every place with a counter has
  its uniform (tools/city/rooms/brands/make_uniform.py all -> assets/people/uniforms/<chain>/), and CityShops puts the
  cast's shop clerk (npc_09 or npc_10, by the room's name) in it behind the counter: a new body of the clerk's own
  (CityCrowd::set_actor_look). Test: tests/people/test_shop_staff.gd (16 rooms, PASS in the cloud's Linux build).
  NOT done: the Windows / Android build and the phone (Yasin's PC).
  29 Nov (Yasin: "go for all other than the bake and build"): the police desk has an officer (the cast's npc_07 or
  npc_08) and the emergency check-in the nurse (npc_30), in the bodies' own uniforms (room meta / room_people
  "staff_cast", CityShops); the English School's receptionist stands at her desk and the English Club's host behind
  the welcome table, in their places' colours (room meta "staff" / "queue": rooms with no till). test_shop_staff PASS
  on all 42 places. Review: review/chains_29nov/desk_staff.jpg.
- Kit counters have blue fronts: clad with the brand's oak plate (counter_front.png). The kit's coffee-bag shelf is
  reported "bare" by check_rooms (its goods are in its baked picture, the rule reads only tg_ trims): not changed.
  The same for the oil can shelf in Iffy Lube (its cans are modelled; the kit's manifest lists no goods trims for it).
- The light seal (room_lib): rooms built before 29 Nov still show the sun's L on the floor until rebuilt.
