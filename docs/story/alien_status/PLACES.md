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
| `ss_hs_b6` | 6 Seven (the old Hilltop Market) | Ninth St, by home | **The first job: cashier**, the only one in chapter 1 (Sal's tip). Mr. Dunn's shop, the standard office behind its STAFF door (1.2, 1.5, 2.2). Sam. The shoplifter of 1.5. |
| `ss_g4sw`, `ss_cc_b1n`, `ss_ind_nw` | 6 Seven | gritty edge; city centre; industrial | Strangers, snacks, a hold-up in the open world. |
| `bk_hs_b2` | Burger Kong | Amber Ave (the high street) | An open-world shift after 1.5: kitchen hand. |
| `bk_m_ne`, `bk_m_nw` | Burger Kong | the strip (Crown Plaza) | Dates, strangers. |
| `ci_wf_b1` | Casa del Mar Inn: the lobby and ROOM 1 | the waterfront | An open-world shift after 1.5: room cleaner. Lt. Hale's safe room. |
| `ph_wf_b2w` | Pizza Hurt | the waterfront | An open-world shift after 1.5: delivery rider (the bike courier). The courier of 1.1 rides from here. |
| `ph_ad5nw` | Pizza Hurt (the whole corner, the oven, the jukebox) | the strip (Adela Ave at 4th / 5th St) | **{H}'s work** (a cook; was Little Frenchy). 3.5's kitchen night; L1 starts here at closing. {H} works Friday and Saturday nights. Dinner and a film with the Village Theatre (not with {H}: *"I work here."*). |
| `sd_b_nw` | Starducks (the flagship) | the main junction downtown | **The café** of 1.3 (was Trident Café). Where Mia ({F}) first talks to you. |
| `sd_cc_b5w`, `sd_g4nw` | Starducks | city centre; gritty edge | Coffee with Finch (he sits facing the window). Strangers. |
| `pb_hs_b4` | The Crown & Anchor (pool, darts, karaoke, quiz night) | Amber Ave (the high street), south | **The bar** of 1.4 ({H}'s night), the darts league, billiards, {H}'s karaoke, Hale's quiz night. |
| `ac_cc_b2` | The Alley Cat (pool under its lamp, NO FIGHTING) | city centre | The rough bar: Ivan's bar, Vince's men off duty, a fight club in the open world. |
| `lb_v_ne` | Crownado Public Library | the civic square | **The second job** (2.2). Mia's desk. The Book Club. F1 (a friend mission). |
| `es_cc_b2` | Crownado English School | city centre | Grace's day job (she teaches here); Goo School's lessons have the same pictures on its walls. |
| `ec_apt_b2` | Crownado English Club (pool table, eight TALK ABOUT tables) | B Ave at 6th St | **Grace's free night class** (was Christ Church Community Center): 3.4, 4.2's crew meets here. Dance Night on Thursdays ({H}'s favourite; L1). |
| `ds_ad5ne` | Crownado Driving School | the strip (Adela Ave at 4th / 5th St) | **The licence** (3.2): the theory as orders, the test drive. |
| `il_ad5ne` | Iffy Lube (BAY 1, BAY 2, the waiting room) | the strip (Adela Ave at 4th / 5th St) | **Ivan's night shift** (was Big Al's Tires). The respray in BAY 1 that clears stars. Where cars are hidden (was the car wash). |
| `kfp_ad5ne` | KFP | next door to Iffy Lube | The 2 a.m. bucket. |
| `kfp_ind_ne` | KFP (the old Shift Canteen) | industrial | **Omar cooks here.** |
| `pw_j5sw` | Textbook Pawn & Loan (WE BUY, WE SELL, LOANS; the stock room) | the gritty edge | **Vince Marlow's shop** (was the old loan shop): the only place that takes Orla's wet money (forty cents on the dollar); the loans, the contract, the safe, the raid of 3.10. Gina / Gino at the counter. Sells tools, bikes, guitars, and the golf club (a melee weapon). |
| `tt_j5ne` | Black Anchor Tattoo | the gritty edge | The look; Gina's flash; a date. |
| `bb_j4se`, `bb_ind_se` | Big Bang Firearms (counter, gun wall, the range) | the gritty edge; industrial | **Guns** (2.5 on). Clean money only. |
| `wc_c_sw` | Wells Cargo | city centre | **The bank of 3.7** (was Wagon Bank). Refuses Orla's wet money. |
| `wc_hs_b2` | Wells Cargo | Amber Ave (the high street) | Vince pays in; your account. |
| `m5_ad3se`, `m5_room` | Motel 5½: the office and Room 6 | the strip | **Lina works here** (the laundry and the rooms; was Adela Wash & Fold): 3.4's fight. Gina hides here in 3.10. |
| `og_hs_b3`, `og_cc_b2` | Old Gravy | Amber Ave (the high street); city centre | **Zib's jacket** (3.1, was Second Hand Rose). Clothes for dates. |
| `gc_apt_b1`, `gc_cc_b3m` | Grate Clips | the apartment band; city centre | A haircut (a new look after a wanted level, like a respray for you). |
| `tj_cc_b6` | Trader José's | city centre | Food shopping for the kitchen; flowers. |
| `wg_hp_west` | Wallgreed's | by the hospital | **The pharmacy of 2.5** (was Island Pharmacy). |
| `wg_fw_crest` | Wallgreed's | Hillcrest (not the Crest Lookout) | Strangers. |
| `dd_b1_7th` | Drunkin' Donuts | Seventh | Hale's table; cops. |
| `th_b1_be` | Taco Hell | the apartment band | {H}'s favourite (tacos, no fish!); late food; L1's dinner. |
| `sh_m_ne` | Shoal (the gas station and kiosk) | the strip | Fuel, a hold-up, the race meets of 3.9. |
| `pf_un_se` | Planet Fitless (the campus Rec Center) | the university | **The gym club** (was Sweat Circuit). |
| `er_hp`, `hm_hp_main` | Island Hospital: Emergency; INFORMATION, the Atrium Cafe, WARD 3 | the hospital | **2.4 and 2.5** (the drive and the doctor); Mei cleans here; wake up here when wasted. |
| `pd_v_se` | Crownado Police Front Desk | the civic square | Wake up here when busted; bail. |
| `ch_v_ne` | Crownado City Hall (INFORMATION, TAKE A NUMBER, PERMITS) | the civic square | **Officer Reyes's release desk:** the check-ins on days 20, 30, 40. Omar's permit. |
| `ct_cc_b1` | Crownado County Courthouse: the hall, courtroom 1, the jury room, the judge's chambers | the civic square | **The hearing** (4.5); the jury room is where you prepare (was Island Legal Aid). |
| `hb_hs_b4` | Hotel Bel: the lobby, the Crown Room, ROOM 101 | the beach | **Rhodes's table** (3.11, was the Overlook Cafe); a night away. |
| `vt_b_ne` | Village Theatre (box office, snacks, the auditorium) | downtown | **The cinema** (the ten films). |
| `rc_hs_b2` | Red Spire Church | Amber Ave (the high street) | Hale's pew; a funeral or a wedding in the open world. |
| `fl_ferry` | Crownado Ferry Landing (DEPARTURES, ticket windows, benches) | the ferry landing | **The release (P5)**, decided 30 Nov: the camp's boat brings the released across the bay; Reyes meets the hero in the terminal; the man with the cup sits by the terminal doors; Sal's taxi waits in the taxi bay outside (about (343, -1668)). Sal's fares; the ticket window (*"Next!"*: no ID, no ferry); 4.2's last ferry. |
| `mm_ferry` | Crownado Maritime Museum (THE BAY, NAVAL AIR, the shop) | the ferry landing | A field trip of Grace's class; Hale's father. |
| `fh_un_ne` | Founders Hall (LECTURE HALL A, the study room, the professors' office) | the university (Coronado University; the map also says Crown Bay University once) | **4.2: Rhodes's men hold Goo here** (was the Science Building). |
| `am_un_nw` | University Art Museum (GALLERY 1: THE SEA, GALLERY 2: PEOPLE) | the university | A field trip; a date. |

## 2. Home (`player_home.json`, `n_hs_b6_tenth`, 15 Tenth Street)

The brick house on 10th St, rebuilt on 30 Nov: **downstairs** the hall, the living room, the kitchen-diner, the
study (the computer for the CV), the bathroom, the utility room (washer, dryer, pantry, ironing board); a 16-step
stair to **the attic**: the landing with its railing, **your room** (the guest room) and **{H}'s room, locked**
(the bedroom under the ridge: the forms and the tape recorder are in there). The old game's line *"That door is my
room. It's locked."* now fits the house exactly.

## 3. Outdoors (checked on the map, 30 Nov)
Yasin, 30 Nov: *"dont assume any map spots, check them. we are about to start production."* The story uses only
these outdoor spots; each was checked against the map data (piece ids; places as grid (u, v)).

| Spot | On the map | In the story |
|---|---|---|
| The bay edge along 1st St by Harbor Freight Station | the sea about 40 m beyond 1st St; a sea wall. **No quay, no berth:** the ship lies offshore and a small boat comes in | P2: the landing, up the sea wall |
| Harbor Freight Station's container yard | `i_va_w800_n1600_sw` | P2: the lanes and stacks of containers; the searchlight on a light tower in the yard (a prop, section 4) |
| Bayline Logistics' truck court and its yard fence onto Alameda Blvd | `i_nw`; fences on the industrial lots. **No base fence on Alameda:** beyond it is the grass of the old base land | P2: under the trailers, the last fence |
| The Crownado Ferry Landing and its taxi bay | `fl_ferry`; the taxi bay outside, about (343, -1668) | P5 (the release), Sal, the Hill race start |
| 4th St over Crown Hill; Amber Ave (the high street); 10th St; Amber at 7th | the streets | P5's ride and its road rage |
| The bus stop on Amber Ave between 9th and 10th | about (-11.9, -157.5), about 100 m from 6 Seven. **No stop on 9th St** | 1.2, W1 |
| The flats over 6 Seven | `apt_stucco3_cream`: balconies on the 9th St side only (none at the back); a back yard with a clothesline, a picnic table, a dumpster | 1.5's chase |
| Hilltop Elementary | `n_hs_b5_school`, B Ave, about 100 m from home, with a gate (Ridgeview Elementary has none) | 2.2's book bike |
| The Crest Lookout | `n_ea_shore`, about (941, -1130): a deck, **no car access**; cars stop on the ring road at the junction below (v -1200) | Finch's telescope on the deck, his van at the junction (W1, W3, W4) |
| The town beach on the waterfront, Glorietta Bay | `f_sw`, about (600, 250): lifeguard towers, umbrellas, the boardwalk; the public pier `s_wf` next to it | 1.3, F1, the buoys (off `f_sw`), the fishing club on the pier |
| Amber Beach Plaza | `n_hs_b3_amber`, with its lookout house. **No lifeguard towers** at Amber's foot | 3.1's fight |
| The construction site at Amber x 7th | `c_se`: fenced, a rolling gate, a site office of two stacked containers, k-rails, cones, a billboard. **No structure, no top deck** | 2.1's chase ends on the stacked containers; the foreman stranger |
| The courthouse block's garage | a closed shell: **no inside, no decks**; only its alley C and the court green outside it | W2 (outside only). The campus garage likewise: outside only (4.2) |
| The stadium's Tailgate Lot | `n_w_c8`: lights, grills, parked cars (the stadium has no door) | 2.7's first shoot-out, 3.2's lessons, the Lot race; in 3.8 its vans are seen and avoided |
| The car pound in the gritty edge | `g_nw`: fenced, barbed chain-link, a rolling gate, two rows of cars. **No office:** beside it, a shut auto body shop, seen from outside | 3.3, 3.7 |
| The marina and its fuel dock, Glorietta Bay | `f_se`: a stair landing (**no boat ramp**) | 4.1, 4.3 |
| Shoal's forecourt | `sh_m_ne` (the marina car park is not a through road) | 3.9's short cut |
| Hotel Bel | `lmk_hotel_bel`: the ocean veranda's steps (its rails are not verified; the story does not state its roof colour) | the gulls of 3.11 |
| Two shut shops seen from outside | the shut laundromat with a bench outside `g_v2_j5ne`; the shut corner shop `g_v2_j4se`. Shut shops' names are not drawn on the map, so the story does not name them | 3.6's collections |
| The bridge | its span is **skyline only**; only the approach ramps are pieces | seen in the distance; closed for repairs (a police roadblock at the junction: the way off the island is shut); the last flight (4.3) goes past it, along its ramps over Glorietta Bay, never under the span |
| North Island base and its airfield | **skyline only**: never a place you go | Finch's and Hale's pasts, a view |

**Names on the map:** Amber Ave is the high street (there is no "High St"); the strip is Adela Ave at 4th / 5th St
(there is no "Strand"); the English Club is on B Ave at 6th St (there is no "Glorietta Hill"); there is no 2nd St;
Wallgreed's `wg_fw_crest` is at Hillcrest (so it is never confused with the Crest Lookout). There is **no golf
course**.

**Used, but not re-checked on 30 Nov** (from the first rewiring): the back gardens, garages and alleys of the hill
rows and 10th St; Bridge Meadow with its bandstand, and Bridge Beach; Harbor Steel and its water tower; the vacant
lot in the gritty edge; Tenth Street Park; the island ring roads (Alameda, Ocean Blvd, Glorietta Blvd, 1st St, J
Ave); the stadium's fan plazas and Stadium Walk (3.8 leaves by it); Union Plaza and C Avenue (4.2's run).

## 4. What the story needs that does not exist yet (for Yasin to decide)

Brought in line with `DECISIONS.md` (13 and 14) and the review's list of things "not listed to build"
(`REVIEW_30NOV.md` section B) on 30 Nov. Bodies are counted in `LOOKS.md`, clips in `CUTSCENES.md` section 5.

| Need | For | Kind |
|---|---|---|
| The interrogation room, the camp yard, the inside of the ship | P4 (the night of day 1), P3, 1.6 and the story nights | three stage sets (ported from the old game) |
| **The camp seen across the bay** | P3's night and P5-1 (the island's lights from the camp), 4.3's flight (the yard, the tents, the board, very small) | a far prop on the mainland shore: a lit fence, tents, a board; skyline only, never a place you go |
| **The barge and its screen** (was "the sky wall and backstage") | the edge (OPEN_WORLD.md section 10): visit 1 the screen, the ladder, the CREW door; visit 2 the corridor and the bird feeds; visit 3 the control room | an anchored barge about a kilometre past the buoys, its tall painted screen of sea and sky facing the island (the screen's piece is made on `claude/story-art`); a small set behind the door (corridor, control room with screens and one chair); the barge never shows from the island |
| **A light tower** in Harbor Freight Station's yard | P2 (the searchlight that sweeps the container roofs) | a prop: a lattice tower with a searchlight on a turning mount (the old "gatehouse" is gone) |
| A sea wall boarding point and a small boat on 1st St, by Harbor Freight Station | P2 (the landing) | a climbable stretch of the sea wall and a small open boat (a prop that moves on a path); the camp's boat that ties up at the Ferry Landing (P3-5, P5) |
| **The Navy patrol boat** | 4.1 (the searchlight across the bay), 4.3 (Rhodes's loudspeaker, the turn too late) | a boat on a path with a searchlight and a loudspeaker; never boarded, never shot at |
| **A helicopter that chases** | five stars; 2.7, 3.7, 4.2, 4.3 | a flyer on a path that follows the player at height with a searchlight cone; it never lands and cannot be shot down |
| Harbor Systems' white vans | 2.7, 3.1, 3.8, 4.1, L2; four stars | the kit's van, repainted white, no name on the side |
| Finch's white van | W1 to W4 | a vehicle (a kit van, painted) and its inside (a small set) |
| Home: a lock on {H}'s door, **a desk and a printer** under the roof window, the forms on the wall and a tape recorder | 1.1, 2.3, L1 | props in {H}'s attic room |
| A computer on the study desk at home | 1.2 (the CV) | a prop (the room has the desk) |
| Mr. Dunn and Sam in 6 Seven | 1.2 to 2.2 | cast: the clerk's place taken by named people (only 6 Seven: the other first jobs are open-world shifts with the chain's own clerk as manager) |
| Named people in their rooms: {H} at Pizza Hurt, Ivan at Iffy Lube, Omar at KFP `kfp_ind_ne`, Lina at Motel 5½, Mei at the hospital, Mia at the library, Grace at the English Club, Reyes at City Hall, Gina at the pawn shop, the bartender at the Crown & Anchor | everywhere | cast placed in rooms (the system exists: `staff_cast`) |
| **The standard office** (decided 30 Nov: *"use a standard office for job interviews"*) | 1.2 the interview, 1.5 the pay, 2.2 the firing, and any boss's talk | **one room design, reused** behind a STAFF door: a desk with a computer and papers, the boss's chair and one for you, a filing cabinet, a window with its blind down, a staff noticeboard (RULES, the rota), a wall clock, a plant. The story needs it only at 6 Seven `ss_hs_b6`; others later. **6 Seven's room is locked:** adding the door and the office changes a locked room, so it needs Yasin's word (`lock.py unlock ... --by=Yasin`), a rebuild, the checks and a relock. |
| A safe in the pawn shop's stock room | 3.10, L3 | a prop |
| A lab corner in Founders Hall (a tank for Goo, Navy screens) | 4.2 | props in the professors' office |
| A karaoke microphone, darts, a pool cue | the bars | props (the cue is made) |
| **Throwables and a throw** | the molotov (4.2, 4.3), what Ivan throws (tyres, wheels, a bin, the clamp: 3.3, 3.9) | no code today: a throw (release, arc, landing), the bottle that breaks and its fire; a clip (`CUTSCENES.md` section 5) |
| **The flare** | 4.3 (Mia holds up a lifeguard's flare at the fuel dock) | a prop that burns red and lights the dock; not a weapon (weapons are only the kit's) |
| The buoy line, the shark, the birds, Goo, the puddle, the ship | everywhere | being made (`claude/story-art`) |
| The shuttle bus and its stop at the end of Stadium Walk | 3.8 | a kit bus on a route and a stop; the crowd along Stadium Walk within the phone budget (a thinned crowd, filled out by sound) |
| **The microphone, asked for** | 1.1's tape (your own voice, recorded and played back behind {H}'s door), and Say It everywhere | the phone's permission, asked once, with a line on why; if refused, everything works by tapping and the tape plays the hero's recorded take (`ALAN` / `ELLEN`) instead of your voice. Your voice is kept only on the phone, only for the tape. |
| **Who catches your eye** | P1 | a choice under *"Who tells your story?"* (women, men, both), changeable in Settings: picks {H}, Hale and Marlow (`ROMANCE.md`) |
| The bodies | everyone | `LOOKS.md`: the new bodies and who wears which generic body; no children's bodies (none exist, and no child comes near the camera) |

### Found while rewiring each scene (30 Nov)
**Doors that are shut today and must open** (decided 30 Nov: *"doors can be opened and the hatch added"*)
- Iffy Lube `il_ad5ne`: both roll-ups (BAY 1, BAY 2), and a bay with no car in it, so a car can drive in (2.7, 3.7,
  3.9, I1, the respray in BAY 1). A respray effect.
- Old Gravy `og_cc_b2`: the back door (W2). 6 Seven `ss_cc_b1n`: the stock room's roll-up (W2).
- Textbook Pawn & Loan `pw_j5sw`: a roof hatch into the stock room, a fire escape on the next building (3.10); a dial
  on the wall safe; the shut second door (L3).
- Founders Hall `fh_un_ne`: front doors that can be chained from outside (4.2).
- Every one of these rooms is locked: each change needs Yasin's word to unlock, then the rebuild, the checks and the
  relock.

**Props**
- 6 Seven `ss_hs_b6` stock room: a staff sink and a hook for the name badge by the STAFF door (1.5's rules). (The
  interview and the firing are in the standard office.) A belt on the checkout counter if the conveyor
  minigame needs one.
- Starducks `sd_b_nw`: the coffee table's `books_stack` dressed as library books (Mia, 1.3).
- Motel 5½ back office: an ironing board, a laundry basket, soap powder (the kit has them; not placed there), a cash
  box at the front desk (3.4); grey housekeeping coats in the linen room (4.2).
- Driving School `ds_ad5ne`: a magnet car on the whiteboard (3.2).
- English Club `ec_apt_b2`: chalk words on the stage board (2.2), a FREE CLASS banner (3.4), a caller's microphone and
  a speaker for Dance Night on Thursdays.
- Founders Hall `fh_un_ne`: a walk-through metal detector at the door, a glass tank and Navy screens in the
  professors' office, a mop bucket (4.2). KFP `kfp_ind_ne`: Omar's food trolley with a cloth over its bottom shelf.
  Shoal `sh_m_ne`: glass soda bottles and a fuel can (4.2's molotovs).
- The pier: a bait box and the club book on the railing (fishing club). A sticky note (3.10).
- The bridge junction: a police roadblock (CLOSED FOR REPAIRS), all game.

**Cast** (named people placed in rooms, the `staff_cast` system; bodies in `LOOKS.md`)
Mr. Dunn and Sam (6 Seven), Ms. Bell (library), the pharmacist (Wallgreed's), a doctor in the ER exam bay, the
examiner and the theory teacher (Driving School), Ivan at Iffy Lube and the night man at the Motel 5½ desk, Big
Bang's talkative clerk, the legal aid lawyer (courthouse jury room), Reyes behind PERMITS (City Hall), the bartender
(Crown & Anchor), delivery riders in Pizza Hurt and Taco Hell uniforms, the Harbor Systems guards, a scientist and a
language expert in Founders Hall (4.2), Dance Night's caller.

**Checked 30 Nov.** Every outdoor spot in section 3's table was checked against the map data, and the story was
changed to fit it: the release is at the Ferry Landing (no Navy gatehouse); the landing is from a small boat up the
sea wall on 1st St (no quay); the last fence of P2 is Bayline's yard fence (no base fence); the bus stop is on
Amber between 9th and 10th; the shoplifter climbs the flats' street-side balconies or runs out through the back
yard; the pound has no office (the shut auto body shop's window beside it); Hilltop Elementary, not Ridgeview;
Hotel Bel's gulls on the ocean veranda's steps; the shut laundromat and the shut corner shop are not named; no golf
course (the golf club is sold at the pawn shop); the construction site has no top deck; the garages are seen from
outside only; Orla walks up the marina's stair landing (no boat ramp); 3.9's cut is across Shoal's forecourt.

(Checked and found: Bridge Motors' used-car lot `m_gr_e4s`, the Ocean Park skate plaza `n_hs_b4_ocean`.)

**Still unverified** (check before these scenes are built): whether Harbor Steel's water tower can be climbed (W3);
whether the old lookout tower at Amber Beach Plaza can be climbed (3.1's gulls on its rail, Finch's places); the
line of sight from the Crest Lookout's deck to Bridge Meadow's bandstand (W1's photographs); Hotel Bel's veranda
rails; the warehouse ledge and the pipe across to the next roof in P2 (Bayline's and Harbor Freight's buildings: if
they are not there, they are placed for the mission); where the light tower stands in Harbor Freight's yard; the
fire escape and roofs of 3.6's gritty-edge run; home's front and back gates; a shuttle bus stop at the end of
Stadium Walk (3.8); the places in section 3's "not re-checked" list.
