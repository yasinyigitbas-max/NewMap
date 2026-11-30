# ALIEN STATUS: where everything happens (the map of 30 Nov)

Yasin, 30 Nov (through the perf-2x session): "rewire the story to the new indoor places and map. after i approve
the story we will start building the game."

**The rule.** Indoors, the story uses only the **53 hand-made rooms** that open
(`map_dc/coronado/city_kit/interiors/assignment_chains.json`, why each was kept: `interiors/KEEP_LIST.md`, what is
in each: `interiors/rooms/rooms_chains.gd`) and **home** (`player_home.json`, rebuilt 30 Nov with its attic). Every
other shop is shut: it shows a painted room in its window and its sign (`interiors/closed_extras.json`) and nobody
goes in. A closed shop may still be *seen* in a scene (a sign, a window), never entered. Everything else happens
outdoors on the real map. Rooms are named by their room id and chain, e.g. **6 Seven `ss_hs_b6`**.

## 1. The 53 rooms and who the story puts in them

Staff in every room with a counter: the chain's clerk in its uniform (`traffic/room_people.json`); cast at the
police desk (an officer) and the emergency check-in (the nurse); the English School's receptionist; the English
Club's host.

| Room id | Place | Where | In the story |
|---|---|---|---|
| `ss_hs_b6` | 6 Seven (the old Hilltop Market) | Ninth St, by home | **The first job: cashier** (Sal's tip). Mr. Dunn's shop. Sam. The shoplifter of 1.5. |
| `ss_g4sw`, `ss_cc_b1n`, `ss_ind_nw` | 6 Seven | gritty edge; city centre; industrial | Strangers, snacks, a hold-up in the open world. |
| `bk_hs_b2` | Burger Kong | High St (Amber) | **The first job: kitchen hand.** |
| `bk_m_ne`, `bk_m_nw` | Burger Kong | the strip (Crown Plaza) | Dates, strangers. |
| `ci_wf_b1` | Casa del Mar Inn: the lobby and ROOM 1 | the waterfront | **The first job: room cleaner.** Lt. Hale's safe room. |
| `ph_wf_b2w` | Pizza Hurt | the waterfront | **The first job: delivery rider** (the bike courier). |
| `ph_ad5nw` | Pizza Hurt (the whole corner, the oven, the jukebox) | the Strand / Adela | **{H}'s work** (a cook; was Little Frenchy). 3.5's kitchen night. Dinner and a film with the Village Theatre. |
| `sd_b_nw` | Starducks (the flagship) | the main junction downtown | **The café** of 1.3 (was Trident Café). Where {F} first talks to you. |
| `sd_cc_b5w`, `sd_g4nw` | Starducks | city centre; gritty edge | Coffee with Finch (he sits facing the window). Strangers. |
| `pb_hs_b4` | The Crown & Anchor (pool, darts, karaoke, quiz night) | High St south | **The bar** of 1.4, the darts league, Dani's Fridays, billiards. |
| `ac_cc_b2` | The Alley Cat (pool under its lamp, NO FIGHTING) | city centre | The rough bar: Ivan's bar, Vince's men off duty, a fight club in the open world. |
| `lb_v_ne` | Crownado Public Library | the civic square | **The second job** (2.2). {F}'s desk. The Book Club. L1. |
| `es_cc_b2` | Crownado English School | city centre | Grace's day job (she teaches here); Goo School's lessons have the same pictures on its walls. |
| `ec_apt_b2` | Crownado English Club (pool table, eight TALK ABOUT tables) | Glorietta Hill | **Grace's free night class** (was Christ Church Community Center): 3.4, 4.2's crew meets here. |
| `ds_ad5ne` | Crownado Driving School | the Strand / Adela | **The licence** (3.2): the theory as orders, the test drive. |
| `il_ad5ne` | Iffy Lube (BAY 1, BAY 2, the waiting room) | the Strand / Adela | **Ivan's and Dani's night shift** (was Big Al's Tires). The respray that clears stars. Where cars are hidden (was the car wash). |
| `kfp_ad5ne` | KFP | next door to Iffy Lube | The 2 a.m. bucket. |
| `kfp_ind_ne` | KFP (the old Shift Canteen) | industrial | **Omar cooks here.** |
| `pw_j5sw` | Textbook Pawn & Loan (WE BUY, WE SELL, LOANS; the stock room) | the gritty edge | **Vince Marlow's shop** (was Payday Loans 4U): the loans, the contract, the safe, the raid of 3.10. Gina / Gino at the counter. |
| `tt_j5ne` | Black Anchor Tattoo | the gritty edge | The look; Gina's flash; a date. |
| `bb_j4se`, `bb_ind_se` | Big Bang Firearms (counter, gun wall, the range) | the gritty edge; industrial | **Guns** (2.5 on). |
| `wc_c_sw` | Wells Cargo | city centre | **The bank of 3.7** (was Wagon Bank). |
| `wc_hs_b2` | Wells Cargo | High St | Vince pays in; your account. |
| `m5_ad3se`, `m5_room` | Motel 5½: the office and Room 6 | the strip | **Lina works here** (the laundry and the rooms; was Adela Wash & Fold): 3.4's fight. Gina hides here in 3.10. |
| `og_hs_b3`, `og_cc_b2` | Old Gravy | High St; city centre | **Zib's jacket** (3.1, was Second Hand Rose). Clothes for dates. |
| `gc_apt_b1`, `gc_cc_b3m` | Grate Clips | the apartment band; city centre | A haircut (a new look after a wanted level, like a respray for you). |
| `tj_cc_b6` | Trader José's | city centre | Food shopping for the kitchen; flowers. |
| `wg_hp_west` | Wallgreed's | by the hospital | **The pharmacy of 2.5** (was Island Pharmacy). |
| `wg_fw_crest` | Wallgreed's | the Crest | Strangers. |
| `dd_b1_7th` | Drunkin' Donuts | Seventh | Hale's table; cops. |
| `th_b1_be` | Taco Hell | the apartment band | {H}'s favourite (tacos!); late food. |
| `sh_m_ne` | Shoal (the gas station and kiosk) | the strip | Fuel, a hold-up, the race meets of 3.9. |
| `pf_un_se` | Planet Fitless (the campus Rec Center) | the university | **The gym club** (was Sweat Circuit). |
| `er_hp`, `hm_hp_main` | Island Hospital: Emergency; INFORMATION, the Atrium Cafe, WARD 3 | the hospital | **2.4 and 2.5** (the drive and the doctor); Mei cleans here; wake up here when wasted. |
| `pd_v_se` | Crownado Police Front Desk | the civic square | Wake up here when busted; bail. |
| `ch_v_ne` | Crownado City Hall (INFORMATION, TAKE A NUMBER, PERMITS) | the civic square | **Officer Reyes's release desk:** the check-ins on days 20, 30, 40. Omar's permit. |
| `ct_cc_b1` | Crownado County Courthouse: the hall, courtroom 1, the jury room, the judge's chambers | the civic square | **The hearing** (4.5); the jury room is where you prepare (was Island Legal Aid). |
| `hb_hs_b4` | Hotel Bel: the lobby, the Crown Room, ROOM 101 | the beach | **Rhodes's table** (3.11, was the Overlook Cafe); a night away. |
| `vt_b_ne` | Village Theatre (box office, snacks, the auditorium) | downtown | **The cinema** (the ten films). |
| `rc_hs_b2` | Red Spire Church | High St | Hale's pew; a funeral or a wedding in the open world. |
| `fl_ferry` | Crownado Ferry Landing (DEPARTURES, ticket windows) | the ferry landing | Sal's taxi bay outside; the last ferry. |
| `mm_ferry` | Crownado Maritime Museum (THE BAY, NAVAL AIR, the shop) | the ferry landing | A field trip of Grace's class; Hale's father. |
| `fh_un_ne` | Founders Hall (LECTURE HALL A, the study room, the professors' office) | the university | **4.2: Rhodes's men hold Goo here** (was the Science Building). |
| `am_un_nw` | University Art Museum (GALLERY 1: THE SEA, GALLERY 2: PEOPLE) | the university | A field trip; a date. |

## 2. Home (`player_home.json`, `n_hs_b6_tenth`, 15 Tenth Street)

The brick house on 10th St, rebuilt on 30 Nov: **downstairs** the hall, the living room, the kitchen-diner, the
study (the computer for the CV), the bathroom, the utility room (washer, dryer, pantry, ironing board); a 16-step
stair to **the attic**: the landing with its railing, **your room** (the guest room) and **{H}'s room, locked**
(the bedroom under the ridge: the forms and the tape recorder are in there). The old game's line *"That door is my
room. It's locked."* now fits the house exactly.

## 3. Outdoors (the real map, unchanged)
The container depot, Bayline's truck court and the base fence on Alameda Blvd; 4th St over Crown Hill; Amber Ave
and 10th St; the back gardens, garages and alleys of the hill rows; the construction site at the city centre
corner; the courthouse block's parking garage (`extras/ext_parking_garage`); the Crest Lookout and the bridge;
Bridge Meadow and Bridge Beach; the town beach, the buoys, the pier; Amber Beach Plaza and its lookout tower; the
stadium and its fan plazas and Tailgate Lot (the stadium has no door: everything there is outside); the vacant lot
and the car pound in the gritty edge; Harbor Steel and its water tower; Glorietta Bay, the marina and its fuel dock;
Tenth Street Park; the island ring roads.

## 4. What the story needs that does not exist yet (for Yasin to decide)

| Need | For | Kind |
|---|---|---|
| The camp yard, the interrogation room, the inside of the ship | P3, P4, 1.6 and every Report | three stage sets (ported from the old game) |
| The Navy gatehouse at Alameda Blvd and 4th St | P5 | the kit's `lmk_navy_gatehouse`, placed |
| The sky wall and backstage | the edge (OPEN_WORLD) | two small sets (the sky wall's piece is made on `claude/story-art`) |
| Finch's white van | W1 to W4 | a vehicle (a kit van, painted) and its inside (a small set) |
| Home: a lock on {H}'s door, the forms and a tape recorder in there | 1.1, 2.3 | props |
| Mr. Dunn and Sam in 6 Seven (and in the other first-job places) | 1.2 to 2.2 | cast: the clerk's place taken by named people |
| Named people in their rooms: {H} at Pizza Hurt, Ivan and Dani at Iffy Lube, Omar at KFP `kfp_ind_ne`, Lina at Motel 5½, Mei at the hospital, Grace at the English Club, Reyes at City Hall, Gina at the pawn shop, the bartender at the Crown & Anchor | everywhere | cast placed in rooms (the system exists: `staff_cast`) |
| A back office in 6 Seven (the interview, the pay) | 1.2, 1.5 | the room's stock room, dressed as an office, or the interview at the counter |
| A safe in the pawn shop's stock room | 3.10, L4 | a prop |
| A lab corner in Founders Hall (a tank for Goo, Navy screens) | 4.2 | props in the professors' office |
| A karaoke microphone, darts, a pool cue | the bars | props (the cue is made) |
| The buoy line, the shark, the birds, Goo, the puddle, the ship | everywhere | being made (`claude/story-art`) |
| The love interests' bodies (eight) | ROMANCE.md | Meshy, not ordered yet |

### Found while rewiring each scene (30 Nov)
**Doors that are shut today and must open**
- Iffy Lube `il_ad5ne`: both roll-ups (BAY 1, BAY 2), and a bay with no car in it, so a car can drive in (2.7, 3.7, 3.9,
  L2, the respray). A respray effect.
- Old Gravy `og_cc_b2`: the back door (W2). 6 Seven `ss_cc_b1n`: the stock room's roll-up (W2).
- Textbook Pawn & Loan `pw_j5sw`: a roof hatch into the stock room, a fire escape on the next building (3.10); a dial
  on the wall safe; the shut second door (L4).
- Founders Hall `fh_un_ne`: front doors that can be chained from outside (4.2).

**Props**
- 6 Seven `ss_hs_b6` stock room: a folding table and two chairs (the interview, 1.2; the firing, 2.2); a staff sink
  and a hook for the name badge by the STAFF door (1.5's rules). A belt on the checkout counter if the conveyor
  minigame needs one.
- Starducks `sd_b_nw`: the coffee table's `books_stack` dressed as library books ({F}, 1.3).
- Motel 5½ back office: an ironing board, a laundry basket, soap powder (the kit has them; not placed there), a cash
  box at the front desk (3.4); grey housekeeping coats in the linen room (4.2).
- Big Bang Firearms `bb_j4se`: a hair dryer (2.5). Driving School `ds_ad5ne`: a magnet car on the whiteboard (3.2).
- English Club `ec_apt_b2`: chalk words on the stage board (2.2), a FREE CLASS banner (3.4), a caller's microphone and
  a speaker for Dance Night on Fridays.
- Founders Hall `fh_un_ne`: a walk-through metal detector at the door, a glass tank and Navy screens in the
  professors' office, a mop bucket (4.2). KFP `kfp_ind_ne`: Omar's food trolley with a cloth over its bottom shelf.
  Shoal `sh_m_ne`: glass soda bottles and a fuel can (4.2's molotovs).
- The pier: a bait box and the club book on the railing (fishing club). A sticky note (3.10).

**Cast** (named people placed in rooms, the `staff_cast` system)
Mr. Dunn and Sam (6 Seven), Ms. Bell (library), the pharmacist (Wallgreed's), a doctor in the ER exam bay, the
examiner and the theory teacher (Driving School), the night man at Iffy Lube and at the Motel 5½ desk, Big Bang's
talkative clerk, the legal aid lawyer (courthouse jury room), Reyes behind PERMITS (City Hall), the bartender (Crown
& Anchor), delivery riders in Pizza Hurt and Taco Hell uniforms, the Navy guards, a scientist and a language expert
in Founders Hall (4.2), Dance Night's caller.

**Outdoors, to check on the map** (assumed, not checked): a bus stop on Ninth St outside 6 Seven; balconies at the
back of the flats over 6 Seven (1.5's chase); the car pound's office window; the Ridgeview Elementary gate; Hotel
Bel's porch rail; a bench outside Bubbles Coin Wash (shut, seen from outside); Bridge Motors' outdoor lot; a skate
plaza at Ocean Park; the golf course by the ring road.
