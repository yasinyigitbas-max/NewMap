# Play test R11, package D: the city's ground and places (30 Nov 2026)

Branch `claude/kind-brahmagupta-p1h2gh` (from `claude/perf-2x` at 25a200d2). Problems 5, 6, 24, 25 and 26 (the place) of
`reports/PLAYTEST_R11.md`. Yasin, 30 Nov: "fix all of them" (his word for the pieces these problems need).
Pictures: `map_dc/coronado/city_kit/review/playtest_r11/fixed_D/` (same camera before and after; cloud preview, no
shadows; NOT the phone). Nothing here has been built into an APK or seen on the Redmi.

## 5. "characters feet sunk in the floor, ground collider too low" (shots 06, 07) - FIXED in the bake

- **Where:** shots 06 / 07 are the police front desk room `pd_v_se` (its checker floor, EMERGENCY? CALL 911). The bake
  (`tools/city/bake/bake_runtime.gd`, `_room_box`) laid every hand-made room's collision floor at y = 0, while
  `room_lib` draws the floor at the room's floor height F + 2 cm (F = 0.3 in the police, city hall, library, rec
  centre ...; up to 1.24 m in the courthouse). The 28 Nov fix covered the built-in (generated) rooms only.
- **Fix:** `_room_box` lays each floor rectangle at the shell's own floor height (`_room_floor_ys`: the lowest flat
  height that covers at least a quarter of the commonest), and the drawn floor triangles themselves are collision too
  (`_room_floor_tris`: from 5 cm under to 0.6 m over that height, so a mat laid 2 cm higher or a low platform is
  stood on; counters and desks stay out).
- **Check:** `tests/city_kit/test_room_floors.gd` (new). For all 54 hand-made rooms, on a 0.5 m grid over their floors:
  the floor that is seen against the collision the feet stand on (the highest collision face at or under it).

  | bake | points | collision > 2 cm off the drawn floor | rooms failing | worst |
  |---|---|---|---|---|
  | old `_room_box` (`OUT/bake_before`) | 47,634 | 43,043 | 54 of 54 | +1.24 m (courthouse); police +0.32 m |
  | this branch (`OUT/bake_after`) | 47,634 | 0 | 0 | 2.0 cm (a mat over the floor) - RESULT PASS |

  Per room: `fixed_D/p05_room_floors_before.txt` / `_after.txt`. Picture: `p05_police_feet_before.jpg` / `_after.jpg`
  (capsules standing where the baked collision puts the feet, in the police room).
- **Outdoors** the walking ground's collision is NOT too low: measured over the whole island (`ground_holes.py`,
  0.25 m grid, 106 M points with drawn ground and ground collision), mean |drawn - collision| 1.05 cm, 13,419 points
  (0.01 %) with the collision more than 2 cm under, the largest 3.3 cm (west-fill pieces n_w_c9, n_w_s2b, n_w_g1 ...).
  No drawn ground without collision under it. (The "collision over the drawn ground" count, 175,584 points up to
  21.7 m, is walls and other solid shapes of the pieces standing on the ground, not floors.)
- Both bakes were made here with `--area` round the police (the rooms' collision is written for every room whatever
  the area) and `--notrees`; the full game bake and the phone have not been run.
- **Package C:** this is in `_room_box` / two new functions beside it, next to the bake's room part that C edits.
  The change is 1 call + 2 functions; the merge must keep both.

## 6. "a park built inside a tennis court" (shot 09) - FIXED (two layout rows)

- **Check:** `tools/city/audit/ground_holes.py` OVERLAP: points where two different layout rows both have ground within
  30 cm of the top. 1,264 pairs of 1 m2 or more; the biggest are all the same fault: the west fill (University
  session, 20 Nov) took the holes the samples cut under their kit parks (`civ_lib.park` paints "-" under the kit's park
  ground, which is not named "ground") for empty land and built pieces into them:

  | fill piece | what it is | lies on | m2 | done |
  |---|---|---|---|---|
  | `n_w_p1` | memorial green (paths, benches, flower beds) | v_nw's kit **tennis courts** (shot 09) | 1,620 | **row removed** |
  | `n_w_h1` | two more tennis courts in concrete, a bench on them | one of the stadium's kit **tennis courts** | 1,620 | **row removed** |
  | `n_w_s2c` | student pocket park | g_se's kit park | 1,821 | waits for Yasin |
  | `n_w_p2` | succulent garden ("the spot Yasin marked") | v_ne's kit park | 1,218 | waits for Yasin |
  | `n_w_q4` | playground | v_se's kit park | 1,024 | waits for Yasin |
  | `n_w_q2` | seating garden | v_nw's kit park | 734 | waits for Yasin |
  | `n_w_q3` | lunch corner | v_sw's kit park | 592 | waits for Yasin |
  | `n_w_q1` | pocket garden | g_sw's kit park | 183 | waits for Yasin |

  In each, both grounds z-fight (top surface alternates between the two pieces). Only the two tennis-court cases were
  changed (what Yasin pointed at); the other six need his word (one is a spot he marked). Pictures: `p06_court_civic_*`
  (the view of shot 09), `p06_court_civic_top_*`, `p06_court_stadium_*`.
- Smaller overlaps (fx_holes / fill pieces round the island 60-200 m2 each, n_eb_* / n_ec_* neighbours 60-110 m2)
  are listed in `fixed_D/ground_check_before.txt`, not looked at.

## 24. "patches with no material like those connections between kerbs and zebra crossings" (shots 24, 25) - FIXED (holes)

- **Check:** BARE (ground whose material has no texture): **0 m2** on the whole island; every ground material of every
  piece has a texture that is in the bake's ground array. What IS there: HOLES, enclosed patches with no piece ground
  (the land, or nothing, shows through): on the 0.25 m grid 267 patches, 139.8 m2 (not under a building), that the
  28 Nov hole filler (fx_holes, 0.5 m grid) did not close - thin wedges exactly where a kerb return meets the next piece
  beside a crossing (both corners of the junction on 4th at u -800, A Ave x G3 at u -600, the ring road's corners ...),
  street / block seams, three gaps on the south-east shore streets. Pictures `p24_corner_*_before.jpg` show the green
  preview floor through them.
- **Fix:** new piece `fx_holes_d` (layout row [0,0,0], beside fx_holes): `tools/city/audit/holes_fill_plan.py`
  measures each patch again on a 5 cm grid and plans its fill, 1 cm under the ground round it, in the commonest
  material round it (never paint, kerb, wall or tactile); `tools/city/pilot/pieces/fx_holes_d.gd` builds it (one part
  per 200 m bake cell, ground and collision). It decides nothing but what the measurement gives.
- **After** (same check, the city + fx_holes_d, 0.25 m grid, not under a building): **0 patches of 0.25 m2 or more**,
  2.1 m2 in all left in specks under 0.25 m2 each (before: 267 patches, 139.8 m2). The two shore gaps the plan left out
  for the sea (518, 348) and (590, 80) closed too (their cracks reached the filled ones). The two big "holes" near
  (27, 24) and (-26, 42), 325 and 165 m2, lie under buildings (not seen). Pictures `p24_corner_*_after.jpg`.
- **Not fixed, measured:** `tools/city/audit/ground_poke.py` POKE, the LAND (zoning/terrain_grid.npz, read
  bilinearly) more than 2 cm over the piece ground: 458,700 m2, almost all under the land-fill pieces fl_* (426,400 m2
  in one, fl_m9_m3) and the unfitted fill blocks (n_cc_b4/b5/b6, n_hs_b2..b6: the "land NOT written" of 19 Nov);
  along streets 206 patches, 623 m2. If the game draws the land under the city, these show the land's surface over the
  street; changing the land is Yasin's call (not done). This check reads the zoning grid, not the game's baked land
  (`height.f32z`), so its numbers can differ from the game.
- I could not find the exact place of shots 24 / 25 from the pictures alone; the holes fixed are the ones the check
  found everywhere, the class Yasin named. Whether his dark patch was one of them is not proven.

## 25. "humongous empty spaces with nothing in it" / "another huge empty space with only one bench in" (26, 27)

**NOT DONE (30 Nov, after Yasin looked at the pictures: "what are these").** The overlay below adds small props to
spaces of 1,000-3,700 m2; from eye height the pictures still read as empty (the dog run is still a gravel field with a
bench, the lawn in front of the lot still empty, the lot's own asphalt still a bare strip; the cars are the preview's
stand-in for the parked-car layer, not proven in the game). The shade sails render as bare poles and a dark sliver:
not checked, do not use them until they are. What would fill them is a change of the spaces themselves (a smaller
run, a smaller lot, a real feature on the lawn): waiting for Yasin's word. x_civic_park_life is NOT to be counted
as the fix.

- **Where:** next to shot 09's tennis courts (the civic heart): shot 27 is the civic park's DOG RUN (`n_w_c2`: 34 x 30 m
  of gravel in a cage, one bench); shot 26 looks across the park's empty east lawn at the SHARED LOT behind the fire
  station, post office and St. Andrew's (`n_w_c1`: 122 x 30 m of asphalt, no stall, no line, no car). Also the
  university's quads (problem 26).
- **Fix:** overlay piece `x_civic_park_life` (the two locked pieces untouched), every item one line with its reason:
  dog run: 2 more benches, a shade sail over the old one, water by the gate, a bin outside it, a table, a hose cart,
  the gravel worn from the gate; east lawn: 2 tables under shade sails, 2 benches, a grill, a bin; the lot: 81 stalls
  (lines, wheel stops, oil) recorded as the piece's "stalls" so the game's parked-car layer fills them; the fire
  training yard: a second store, hose cart, second barricade, tyre rack, the instructors' table, the drill lane painted.
  Pictures `p25_dog_run_*`, `p25_park_to_lot_*`, `p25_lot_*`, `p25_yard_*` (the cars in the after pictures are the
  preview's stand-in for the game's parked cars).
- No other empty area of the city was looked at. The dog run still reads as a big open run (that is what one is).

## 26. "this is supposed to be the university, but there is neither university nor anybody in it" (28) - the place

**Yasin, 30 Nov, on the pictures: "they look okay, still mostly empty space tho".** The halls and signs stay as a draft
(not locked); the quads and the lawns round the campus still read as open grass. Not done: filling them.

- **What was wrong** (top view `p26_campus_top_before.jpg`): the campus is a 381 m square of lawn; both quads are
  108-132 x 115 m of open grass framed on one or two sides; nothing says "university" anywhere; the union and the
  dining commons are the kit's rec-centre model whose board says RECREATION CENTER, the art museum's CROWNADO MUSEUM.
- **Fix:** new overlay piece `n_un_core` (`tools/city/pilot/pieces/n_un_core.gd`, row (-600, 6, -600)):
  - four halls closing the quads' open south sides, doors on the quad, each on a pad with a plinth face, a walk from
    the quad's cross path, benches, a bin, a bike rack: SCIENCE HALL (kit university model) and ENGINEERING (school
    wing) on the main quad, the LAW SCHOOL and the BUSINESS SCHOOL on the west quad;
  - CROWNADO UNIVERSITY monuments at the four gates; a name monument at the walk of every campus building (Founders
    Hall, Lecture Halls, University Library, Life Sciences, Humanities, School of Arts, Student Union, University Art
    Museum, University Chapel, Kinesiology, Dining Commons and the four new halls); name boards over the painted
    RECREATION CENTER (union, dining commons) and CROWNADO MUSEUM boards.
  - To make room, from the locked quarters (unlocked on Yasin's word, `tools/city/pilot/remove_props.gd`, new, which
    refuses to save unless everything else is identical; `diff_piece.gd` confirms): n_un_ne 2 picnic tables
    (30, -30), (100, -20); n_un_nw 2 picnic tables (-30, -30), (-110, -30) and a sprinkler (-90, -20); t_un_campus 6
    trees: queen palms (20, -22), (38, -18), (-28, -18), jacaranda (-104, -18), coral trees (88, -30), (108, -16)
    (their lines in t_un_campus.gd are commented with the reason). Campus-local coordinates.
  - Pictures: `p26_campus_top_*`, `p26_ne_quad_*`, `p26_nw_quad_*`, `p26_quad_eye_*`, `p26_north_gate_*`.
- **Not mine, found:** (1) the University Library is dressed FOR LEASE as a closed shop (`interiors/closed_extras.json`,
  `un_ne__uni_library__0`): package C's file - it should go. (2) "nor anybody in it": the crowd is package B. (3) The
  rooms of the new halls: none (closed buildings), package C's call. (4) The story (`docs/story/alien_status/PLACES.md`)
  calls it "Coronado University"; the signs say CROWNADO UNIVERSITY, as the city's other names do (Crownado Police,
  Crownado City Hall) - one of the two should change; Yasin's call.

## Checks

| check | result |
|---|---|
| `tests/city_kit/test_room_floors.gd` | before 54/54 rooms fail, after RESULT PASS (on bakes made here) |
| `ground_holes.py` + `ground_poke.py` HOLE (not under a building) | before 267 patches, 139.8 m2; after 0 patches of 0.25 m2 or more, 2.1 m2 in specks |
| `ground_holes.py` BARE | 0 m2 before (nothing to fix) |
| `ground_holes.py` OVERLAP, the two tennis courts | 1,620 m2 each -> rows removed |
| `tools/city/run/checks.sh`, whole city | validator: its last 30 lines name only other pieces (riprap on the shore fill, the ferry landing); its total was cut off by the script's `tail`; tree audit: no result (its 40 min ran out); sink: 2 props off the ground in `j_cc` (not mine); rooms: 4 problems, all 'bare' shelves in 4 rooms (known, package C's); lock test RESULT PASS |
| validator + tree audit on the changed area alone (the 4 campus quarters, t_un_campus, n_un_core, the civic band with x_civic_park_life: 37 pieces) | CHECKS 0 problems (5,429 props, 88 buildings); TREES 177 checked, 0 in hard ground |
| relock | n_un_ne, n_un_nw, t_un_campus locked again (Yasin's "fix all of them"); lock test RESULT PASS |
| `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash` | NOT run here: it needs the game's native module (not built in this cloud session). No file it reads changed: it builds its own flat floor and reads `city_kit/traffic/streets.bin`; no movement code, no native code, no streets file was touched |

What these checks cannot see: props and decals covering a hole; the land under the city as the game really draws it;
whether a new prop or sign reads well from every side; the runtime bake of the whole city and the phone.

## Files (package D's own)
- bake: `tools/city/bake/bake_runtime.gd` (`_room_box`, `_room_floor_ys`, `_room_floor_tris`)
- new pieces (drafts, NOT locked, waiting for Yasin's look): `n_un_core`, `fx_holes_d`, `x_civic_park_life`
- changed locked pieces (props out only): `n_un_ne`, `n_un_nw`, `t_un_campus` - relocked
- layout `city_grid_layout.json`: + n_un_core, + fx_holes_d, + x_civic_park_life, - n_w_p1, - n_w_h1
- tools: `tools/city/audit/ground_tris_dump.gd`, `ground_raster.c`, `ground_holes.py`, `ground_poke.py`,
  `holes_fill_plan.py`; `tools/city/pilot/remove_props.gd`; `tests/city_kit/test_room_floors.gd`

## Last changes (30 Nov, Yasin: "remove them fast. remove for lease dressing on the library too")
- The six other west-fill pieces built on the samples' kit parks taken out of city_grid_layout.json: n_w_s2c, n_w_p2,
  n_w_q4, n_w_q2, n_w_q3, n_w_q1 (piece files untouched). Not re-measured or pictured after.
- The University Library's FOR LEASE dressing removed: entry un_ne__uni_library__0 out of interiors/closed_extras.json
  (package C's file, on Yasin's word). Its building stays closed, without the sign.
