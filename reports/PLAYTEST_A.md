# Play test R11, package A: people's bodies on things (30 Nov 2026)

Branch `claude/pensive-thompson-egcwrk`, from `claude/perf-2x` 25a200d2. Not merged. Built and tested in the cloud only
(Linux, stock Godot 4.7.2, software Vulkan). **No phone run, no Windows or Android build.**

**The assets.** Every test and picture here uses what is in git on `claude/perf-2x`: the raw room scenes
(`interiors/rooms/*.scn`, not the baked and merged phone rooms, which are not in git), the kit park bench on a flat
grey floor (not the city) and the people from `traversal_lab` (`sync_to_game.sh`). Yasin, 30 Nov, on reading the
pictures: "all of the pictures show the old assets". If the build he played has newer rooms, props or people, the
pictures show the old ones; the fixes measure the floor, the seats and the furniture at run time and do not depend on
any one asset, but that is not proven on his.

| # | Yasin's words | What was wrong | Fixed? |
|---|---|---|---|
| 3 | "sunk in the bench ... police officer sunk in the chair. its a game wide issue" | the pose copy sat people 0.1-0.4 m too low | yes, in rooms; street bench within 3 cm |
| 3 | "looping between sitting on the ground and sitting on furniture ... sinking further" | not reproduced; one cause found and closed | not proven |
| 7 | "another phone floating around them as they move" | the hidden old figure's phone drawn every frame | yes |
| 10 | "the guy who is supposed to be on foot at the counter is sitting on nothing" | clerk's feet 0.18 m in the floor, knees bent; standing in a chair | yes in the test rooms |
| 12 | "he is sunk to the floor" (the beggar) | his body at his walker's path height, not the floor | partly: see the floor below |
| 13 | "woman trapped inside prop" | the cinema's staff spot is inside its soda fountain | yes (moved out) |

## What was wrong, and what changed

**1. The pose copy's height (#3, #10, #12).** People in an act the new bodies have no take for (sitting in a room,
on a cafe seat, the clerk's counter clips, the beggar, lying...) are drawn by copying the old figure's pose bone by
bone. The body was put at the walker's height and its hips at the old hips' height times the share of the two
bodies' hip heights. A sitting pose made for a 0.45 m seat came out 0.1-0.4 m low on the shorter new bodies (into the
chair, or under it); a standing clerk's feet went 0.18 m into the floor with his knees bent (the "sitting on nothing"
look); the beggar sat at the path's height. An older fix (seat_dy) moved the body after the copy, which only partly
helped. Now (`city_crowd_trav.cpp`, `trav_copy_ground`), after each copied pose: the floor under him is found (a ray,
every 0.5 s) and the lowest part of him that rests on something (ankle, toe, knee, the seat of his trousers, back,
head, a hand; each bone less its flesh) is put on it; someone down on the ground rests on his seat, not his ankles; a
sitter's hip joints go a thigh's flesh (0.085 m at 1.75 m) over the seat's top.

**2. The seat's real top and place (#3).** A room's collision is one box a piece of furniture (the bake), as high as
the chair's back, so a seat's top cannot be read from it, and the old code took a box over 1.0 m as "no seat" (he then
stood up inside the booth). And some rooms' seat spots are not over a seat (the police desk's lie under the desk's
edge: he sat on the desk). Now `CityShops` (`seat_top`) finds each seat before anybody is sent to it: vertical lines
against the triangles of the room's furniture (`Props`) at the spot and in rings out to 0.5 m; the first place whose
highest surface is 0.3-0.72 m over the foot of its own piece of furniture, flat 8 cm round, is the seat. The spot is
moved there, nobody is sent where no seat is, and its top is handed to the crowd (`CityCrowd::trav_seat_top`).
Measured tops: cafe chairs 0.53, booths 0.56, cinema seats 0.78, police chairs 0.81 m over the room's origin.

**3. The bench take (#3, the loop).** A street bench is sat on with the body's own take; its seat was put at the
body's feet's height, whatever they were, so a body a little low sat a little lower each time round. Now at the ground
where he stands to sit down; a body off that ground is set down on it first. I did not see the loop itself (see below).

**4. The staff spot (#10, #13).** `CityShops::staff_spot`: when a shop opens (or once its collision is there, at most
3 s later), a 0.2 m body is tried at the spot, with 0.3 m free behind him at a seat's height (the police officer
leaned into the office chair behind him). In furniture, he is moved along his counter, a step back at a time, the
counter still within reach in front; else the nearest free place on his side of it. Cinema: 0.6 m out of the soda
fountain; police desk: 0.45 m out of the office chair.

**5. The second phone (#7).** Under each new body the old figure goes on, not drawn, and kept its own phone of a call,
a text or filming. The crowd's physics step hid it; its drawn-frame update (`near_update`) showed it again before every
frame was drawn, at the hidden figure's hand (shot 10's floating phone; `street_phone_w35.jpg`). With the new people on,
an old figure's phone is never shown now.

**6. The phone in the hand (#7).** Past 10-12 m, or out of view, the crowd stops fitting a body's hands, while its
phone is still drawn where its head and chest put it: up to 0.47 m from the hand. While a body has a phone up, in view
and within 30 m, its hand modifiers now stay on.

## Files

- `native/src/city_crowd_trav.cpp`, `native/src/city_shops.cpp`, `native/src/city_shops.h` (package A's).
- `native/src/city_crowd.h` (package B's): declarations of `trav_copy_ground`, `trav_copy_forget`, `trav_seat_top`,
  and one field, `TravNb::lod_far_hands`.
- `native/src/city_crowd.cpp` (package B's): two conditions in `near_update`, `&& !trav_people` on the two old-figure
  phones. That is where the phone was shown; the least change I found.
- `tests/people/test_bodies_on_things.gd`, `tests/people/test_street_bodies.gd` (new).
- Pictures: `map_dc/coronado/city_kit/review/playtest_r11/fixed_A/` (before | after, one sheet each).

## The checks (before = perf-2x 25a200d2's library, after = this branch's; same scene and seed)

**`tests/people/test_bodies_on_things.gd`** (renderer needed: a MultiMesh's transforms are zero headless): the cafe
`sd_b_nw`, the cinema `vt_b_ne`, the police desk `pd_v_se`, with the bake's room collision, CityShops' clerk and
sitters. Hips against the real seat (the furniture's own meshes on a test-only layer), feet and ground sits against
the floor, hips inside furniture.
- before: **RESULT FAIL (12)**: cinema and police sitters' hip joints 0.10-0.11 m under the floor (in or under the
  chair), feet 0.13-0.15 m in it; the beggar 0.54 m in the air; the police officer inside the office chair (in other
  runs also the cinema clerk inside the soda fountain).
- after: **RESULT PASS**. Every sitter's hip joints 0.07-0.13 m over the real seat's top.

**`tests/people/test_street_bodies.gd`**: the streets at noon with the game's switches (`local_peds`, `active_rag`,
perf 255), a kit park bench at each of 28 bench places, five bench sitters watched 40 s each with the player beside
them, people on the phone from 3 m and 14 m, phones checked just before each frame is drawn.
- old figure's phone drawn with its figure hidden: before **2730 frames**, after **0**.
- bench sitter 21: before sunk up to 3.4 cm for 16 s; after not sunk. Sitter 32: after 3.3 cm low for 7 s (the
  body's own bench take; before, the same run had it at 1.6 cm). Both start standing in front of the bench and sit
  down when their body is first given to them (the 6 s "in the air" and one change each): as designed on 29 Nov.
- **still FAIL**: a body's own phone more than 0.15 m from both hands' fingers, 481 before, 482 after, of 2,237 times
  a phone was up. Seen close (`phone_w181`): a texting woman holds hers in both hands. I did not find out how many of
  these are a real float and how many are a two-handed hold farther than 0.15 m from the finger roots.

**Not changed (the player and the old tests):**
- `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash`: **129 of 129 BENCH_HASH lines identical** to the
  old library. (Both crash on exit after "BENCH done", as noted in reports/CROWD BEHAVIOUR.md.)
- `test_shop_staff` PASS, `test_trav_bench` PASS (0), `test_shops` PASS, `test_crowd_game` PASS.
- `test_trav_people` FAIL (3): the 3 lines that already failed in this cloud (reports/CROWD BEHAVIOUR.md).

## What the checks cannot see

- **The loop (#3).** "Looping between sitting on the ground and sitting on furniture" did not happen in my runs (two
  bench sitters watched 40 s each, the player beside them, ragdolls on). I closed one way it could sink further each
  time (the bench take's height), not proven to be his. Worth his eyes first.
- **A FLOOR PROBLEM THAT IS NOT PACKAGE A'S.** 23 of the 55 room scenes draw their floor 0.22-1.27 m over the room's
  origin (cinema and police 0.32 m; `ct_cc_b1` 1.22, `home_n1` 1.27, `fh_un_ne` 0.62, `mm_ferry` 0.82), and the bake
  puts the room's collision floor at the origin (`_room_box` in `tools/city/bake/bake_runtime.gd`: the floors' quads at
  y = 0). Unless the building's own collision has a slab there, everybody in those rooms, the player too, stands 0.3 m
  under the drawn floor. That would be the cinema beggar "sunk to the floor" (#12), and maybe #5's "feet sunk ...
  ground collider too low". My fixes put bodies on the collision floor; they cannot lift them to a floor that is only
  drawn. **For package C (the bake's room part) or D (the ground)**; not checked in the city.
- **The cinema clerk** is out of the soda fountain, but beside it, not behind the counter: the room's own staff spot is
  inside the fountain (room data, package C).
- **Seats in merged rooms.** The phone's rooms are merged (`room_merge.gd`); their furniture stays under `Props`
  (`props_one` / `props_two`), which is what the seat finder reads. Not run on a merged room.
- **Seats out of rooms.** Picnic tables, cafe tables on the pavement and yards still use the seat ray and 0.45 m where
  only a box is known. Not measured.
- **Bodies.** The rooms carried four or five people each, all of seven body models; the street two bench sitters and
  three phone users. Other bodies' proportions were not measured.
- **Cost.** One ray every 0.5 s per copied pose; a seat's triangles once per seat; the hands kept fitted for phone
  users within 30 m. Not measured on a phone.
- **Pictures.** Close-ups are placed by the body's own position, so a before and after can differ where the fix moved
  him; some "before" close-ups look into furniture because the body was inside it. The police clerk's camera stands
  behind a wall in both. Rendered with lavapipe (no sun shadows), on a flat floor, not the city.
- Every number in the fixes is mine; none is the study's.

## Rerun

```bash
bash tools/traversal/sync_to_game.sh
```

```bash
xvfb-run -a godot --rendering-driver vulkan --fixed-fps 60 --resolution 1280x720 --path . -s res://tests/people/test_bodies_on_things.gd -- --shots=OUT/fixed_A
```

```bash
xvfb-run -a godot --rendering-driver vulkan --fixed-fps 60 --resolution 1280x720 --path . -s res://tests/people/test_street_bodies.gd -- --sitters=6 --secs=40 --shots=OUT/fixed_A
```

For the phone run, play the game near a bench, a shop with seats (a cafe, the cinema, the police desk) and people on
the phone. Look for people sitting on the seat and not in it, the clerk on his feet behind his counter, and no second
phone.
