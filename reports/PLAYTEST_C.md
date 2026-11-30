# Package C of PLAYTEST_R11 - rooms and doors (30 Nov 2026)

Branch `claude/dreamy-galileo-7b8w8w` (from `claude/perf-2x`, not merged). Pictures: `map_dc/coronado/city_kit/review/playtest_r11/fixed_C/`
(`*_before.png` / `*_after.png`, same camera). Everything was run in a cloud session: Godot 4.7.2 Linux, the native module
built for Linux, the software renderer. Nothing here was seen on the phone.

## What each problem came to

| # | Yasin's words | Cause found | Fix | Proof |
|---|---|---|---|---|
| 27 | "we cant get into our house ... its door is half" | (1) the bake built a room's collision walls as the box round its floors: the home's front bay put that box's front wall across the porch, 1.2 m in front of the door, no gap; (2) the house paints its door with two atlas regions, the bake cut one (the half door); (3) the porch steps' collision could not be stood on | the bake follows the floors' outline (`_floor_outline`; rectangular rooms as before); both regions cut; the steps as walking boxes; the door is the house model's own wooden door, hinged (Yasin: "it should be the wooden door that already comes with the house model") | walker: home 15 of 15 legs (was: stopped 0.6 m short of the door); `27_home_door_before/after/after_open.png` |
| 15 | "night ferry poster is painted on what was supposed to be a window" | posters (picture plates) hung over windows; 13 in 8 rooms | moved to wall between the windows | new check kind `poster`: 13 -> 0; `15_cinema_posters_*` |
| 21 | "wall built on a window ... game wide" | partitions and wall panels ending in or covering windows/doors: 28 in 16 rooms (the bank's red wall in shot 22) | each wall moved, split or stepped round the opening | new kind `cover`: 28 -> 0; `21_bank_wall_window_*`, `21_starducks_*` |
| 22 | "prop in front of staff door, game wide" | props in front of back/staff doors and partition doorways: 35 in 20 rooms (the bank's lockers in shot 22) | each prop moved (or the room's door kept shut where the painted roll-up never opens: Wallgreed's) | new kind `blockdoor`: 35 -> 0; `22_bank_lockers_door_*`, `22_burgerkong_*` |
| 18 | "most props are visible from only one side" | 46 of 209 kit props are single sheets the game drew with back faces culled (teller screens 40 % see-through, reception desk 50 %) | drawn two-sided (`two_sided_props.json`, measured, used by room_lib and room_merge) | `room_sides.gd --check`: RESULT PASS; `18_bank_tellers_staff_side_*` |
| 8 | "inside of the shop isnt shown parallax, just painted over the window static" | the OPEN places' storefronts carried one flat photo of their room (the closed shops' depth shader works) | each of 83 storefronts shows its room in depth: five faces + a furniture layer from the room itself, the fake-room shader with its 12 cm depth pull (no flicker); decals pulled 16 cm | `08_starducks_storefront_left/right_*` (the view changes with the angle) |
| 26 | "neither university nor anybody in it" (rooms part) | Founders Hall listed only the hall's benches as seats | lecture rows and study chairs: 24 seats | `traffic/room_people.json`; the place itself is package D, who comes is package B |
| 16, 14 | "neither door worked and i was trapped"; "invisible wall ... ticket office" | **NOT reproduced.** On the game's final collision both cinema doors and the ticket booth pass with the real body, walking and running | none | walker vt_b_ne: all legs ok. Not loaded by the walker: the crowd (people are solid to the player: shot 17 shows people standing in the bank's doorway, package B) and the order the room's collision arrives in. Not fixed. |

## The checks and their output

- **Room walker** `tools/city/rooms/room_walk.gd`: the game's CityPlayer on its traversal body, on the bake's own collision
  (bake_runtime.gd loaded as a library), walks in through every entrance of the 54 hand-made places, to every counter /
  desk / floor area, out again, and in and out running. Before the fixes: **15 failed legs of 497**. Last full run:
  16 of 511 (before the home's outline fix and walker fixes); last partial runs: **9 failed legs in 6 places**:
  Starducks (corner), Burger Kong (strip), Pizza Hurt, English Club, Driving School, Burger Kong (running in).
  **Not all PASS.** Most are the automatic vault lifting the body onto furniture it ends close to; part is the walker
  itself (its last change, steering onto the stopping spot, is committed but untested: the run was stopped). Some may
  be ways too tight beside furniture: not checked one by one.
- **Indoor checker** `check_rooms.gd` with the three new kinds: 80 problems -> **4**, the 4 "bare shelf" findings
  that were there before (kit models shipped without goods).
- **One-sided props** `room_sides.gd --check`: **RESULT PASS** (the places the game opens; the locked
  `wf_harbor_office` is not one and was not rebuilt).
- **Export** `room_export_deps.gd`: 110 room scenes (built and merged), 692 dependencies, **0 missing, RESULT PASS**.
- `room_diff.gd`: the rebuild moved only the props the fixes moved.

## Not done / not checked
- 16 and 14 above. The 9 walker legs above.
- The hospital's sign atlas is full (`hm_ward3.png` dropped) - already so before this work.
- Nothing was looked at on the phone or in the full game; the walker does not load people or traffic.
- `room_people.json` was rewritten for the hand-made rooms only; other entries kept as they were.
