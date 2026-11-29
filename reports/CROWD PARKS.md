# Crowd: parks, back yards, the camera ring (29 Nov 2026, cloud session)

Branch `claude/crowd-parks-wip`. Finishes the PC session's WIP commit 2b3559cc. The PC session merges and measures on
the phone.

## What changed

1. **Test C's 3 people "within 35 m in front of the camera"** were one family (walkers 776-778, tick 8940): the
   leader appeared just beside the view, his three followers, placed 0.8-2.4 m behind him, 25 m in front. The view
   rule of `Crowd::population` is now `Crowd::spawn_seen` and is asked for every follower's spot in `make_party` too
   (a follower who would be seen is not made: the party is smaller). The settle code did not cause it: its extra draw
   of a random number changed the course and surfaced it. Test C now prints each walker it counts.
2. **The endless loop with `settle_share` on** was a grid list running round for ever (gdb on the stuck process:
   `make_party -> free_at`, always the same point). `kill()` left a dead row in its cell's list until the next
   `grid()`; `new_row` used the row again at once; `settle()`'s `move_row` put it back at the head of the same cell.
   Rows were reused while still listed long before (a check printed it from tick 156), but it only looped when a row
   came back into its old cell. Now every row knows the cell it is listed in (`g_cell`): `kill` takes it out,
   `move_row` takes it out of the list it is really in (walking moves x, z without changing lists), `new_row` can
   never list it twice. **`settle_share` is 0.35**: test C now checks that people were already at parks, benches,
   beaches when the camera came (144 at seed 20261119).
3. **Places nobody walks to** (`pc::Place::only_there`, places.bin `PLC2`; `PLC1` still loads): parks', benches',
   beaches' places with no pavement within their reach (45 / 60 / 70 m), and new back-yard places: a house's patio set
   with no cafe near (two seats, in the set's own frame, facing its table) and a grill (two people standing at it,
   facing it, on two of its four sides), each at the prop's own foot. A spot within 0.35 m of any building's box is
   refused. Such a place is in no pavement's list and never a goal: people are only ever already there
   (`Crowd::settle`). When their stay ends, or anything would send them walking (a fright, rain, a car, a bench
   knocked over, the game's hooks), they stand where they are while the camera could see them and are taken away
   once it cannot (`Crowd::there_step`). Each is tied to the nearest pavement within 250 m only for its zone (the hour's
   numbers) and its streamed cell; a far pavement's cell leaving does not take him away, only the distance.
4. `CityCrowd::trav_benches` (the player's seats): at such a place the seat's height is the prop's own foot, not a ray
   at the far pavement.

## Tests (this session, Linux: Godot 4.7.2-stable, the module built for Linux against godot-cpp 4.5@27d9dd2)

- `bash native/tests/run_crowd_test.sh`: RESULT PASS, seeds 20261119, 7, 99. New test K: every park, beach and bench
  place made an only-there place, the camera driving, then a minute of rain: people found there (123), none walks off
  his place (0), none vanishes where the camera sees him (0).
- `tests/game/test_hud.gd` (Xvfb + lavapipe, mobile renderer): RESULT PASS, including "no objective, a marked place
  to the camera's left: the arrow is white and points left (-90 deg)". Godot then crashes on exit (signal 11) after
  printing RESULT: the engine's teardown under lavapipe, not the test.
- `tests/people/test_crowd_game.gd` (headless, `--fixed-fps 60`): RESULT PASS.

## What each test cannot see

- The console test has no bodies, clips, ground or buildings: that a settled person sits ON the bench, a yard person
  stands on the yard's ground and not in a fence or a hedge, is not checked anywhere. Only building boxes are checked
  (and an L-shaped house's box covers its yard corner: those spots are refused, not wrong). Look at them in the game.
- Test K marks the ordinary places only-there; there is no rebuilt places.bin yet (see below), so the real far parks
  and yards have never been run.
- test_crowd_game runs over a flat test floor with the old bodies (CityPed): it does not run the new traversal bodies.
- test_hud checks the arrow's angle and colour flag, not the picture.

## Bodies by sex (checked by reading, not run)

`CityCrowd::make_near` makes the pool places half women, half men (`k & 1`); a walker is given only a pool place of
its own sex (`(look >> 3) & 1`, the same bit `CityCrowd::walker_female` gives `CityTalk::cast_voice`); `trav_make` gives
a pool place a body of that sex from `characters/meshy_far/npc_female.json` (47 bodies: 20 women, 27 men); the
json is in the phone export's include list. **Not run here: the bodies `res://traversal/npc/npc_NN.scn` are not in this
checkout**, so no test in the cloud gives out a new body. **npc_01, npc_03, npc_04** have sources in
`assets/people/meshy/` but are not in the cast list (`assets/people/meshy/cast.json`), so they are not in
npc_female.json and are never given out (only if one sex had no listed body at all would the whole list be used).
npc_02 does not exist.

## What was not done

- **places.bin is NOT rebuilt.** The code is written and compiles; the cloud could not make a valid file:
  - `make_places.gd` with a renderer (Xvfb + lavapipe, `--render-thread safe`; without that flag the tool deadlocks
    in `ResourceLoader::load`) was killed for memory three times at 8-8.7 GB (a software renderer keeps every texture
    in the machine's memory; drawing a frame every 40 pieces did not help and was taken out again).
  - Headless it finishes in 4 minutes but the file is wrong: the props are MultiMeshInstance3Ds and the headless
    renderer keeps no multimesh buffers, so every prop reads back at its piece's origin (bus stops 154 -> 68, swim
    spots 34 -> 0, cafe seats 6 -> 0, no grill within 2 m of a building). **Never keep a headless places.bin.**
  - The layout (`city_grid_layout.json`, 28 Nov) is newer than streets.bin and places.bin (27 Nov). On the PC run the
    whole pipeline (skill coronado-traffic-people): `make_streets.gd`, then `make_places.gd`, then
    `bash native/tests/run_crowd_test.sh`. The new report lines to read: "PLACES nobody walks to: ..." (how many far
    places were kept, patio sets and grills in yards, "N of them within 2 m of a building" and "N spots refused":
    if the first is large and the second 0, the building check is not working) and the old ones (bus stops, swim,
    benches turning their back) against the last file's.
  - Until then the game has no only-there places; everything else works with the old file (PLC1 loads).
- Children: `person_of` still makes family slot 2+ small when the new bodies are off (the old CityPed path); with them
  on, nobody is a child. Not changed here.
- The far-figure counters (`far_within_10/24`) and the uncapped frame rate: not touched or measured here (phone).
- Adirondack chairs (about 150 in house pieces) are not made seats: their seat is low and reclined, a bench-sitting
  body would hover over it. Clotheslines and arbors: no place.
