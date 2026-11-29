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

## Second round (29 Nov, Yasin's phone pictures): floating, sinking, who is where

Yasin: "Most npcs either float or sink into objects, also they are neither location or time dependent in spawning.
Hookers should appear only at specific times, npcs should belong to some zones"; "In the table they are sinking to
benches, half their body buried in"; "worn people are on the beach instead of people in bikini or tourists".

**Measured first** (new `tools/city/traffic/check_places.gd`, headless: every piece's colliders at its place, rays at
every place of places.bin; report `map_dc/coronado/city_kit/traffic/places_check.txt`). Before the fix:
- bench seats: all 884 on a bench and facing its front (the bench data is right). A bench's collider is its convex
  hull: straight down at the seat a ray meets the hull's slope at 0.8-0.9 m, not the 0.45 m seat. The 28 Nov seat check
  (0.25-0.7 m) therefore called real benches "no seat".
- picnic seats: 96 of 480 were 0.1-0.5 m off their bench; 2 bench seats have no seat within 1.5 m.
- standing and lying places: 1533 on the ground, 286 sunk 0.1 m or more (269 home doors: the door point at the
  pavement's height, its stoop higher), 31 floating.

**Changed**
- The picnic table: a park seat gave the GROUND sit (A_GSIT), so the body sat at ground level inside the bench. Now the
  seat sit (A_SIT), with the pose copy set onto the measured seat height (the body's own sit move, "stand in front, sit
  back", is for street benches only: at a table it walks onto the table).
- Every sitter is first checked for a seat under him (0.25-1.0 m up: the hull counts); none: he stands.
- Somebody already sitting when the player comes (settled) was set down by a ray at his seat, which met the bench's top
  (0.9 m): he began on top of the bench, and sat in the air beside it (the first picture, most likely; not seen in a
  frame here). Now he is set down on the ground in front of his seat and sits down from there.
- `check_places.gd -- --fix` set 306 standing and lying places onto the ground (doors up to 1 m, onto their stoop; any
  other up to 0.3 m: a bigger rise is more likely a prop's top and is left, listed) and moved the 96 picnic seats onto
  their seats. places.bin is committed with that. After: 1370 of 1372 seats on a seat, 1839 of 1850 places on the
  ground (8 sunk, 3 floating more than 0.3 m: listed in places_check.txt).
  **Pipeline on the PC: make_streets.gd, make_places.gd, then check_places.gd -- --fix, then the crowd test.**
- The cast (`city_crowd_cast.cpp`, roles `characters/meshy_far/npc_roles.json` from
  `tools/city/traffic/make_npc_roles.py`): every walker is one of the 47 bodies, of his sex, whose role fits where he
  is and the hour; decided once he has chosen where he goes; his far figure and his near body are the same person (far
  figures were mapped round-robin by sex, near slots had a fixed body each whoever took them). Going to or at the
  beach: beach goers, tourist, lifeguard (9-18), jogger, bodybuilder only. Street sex worker: only at a night corner
  (21-5, as before). Beggar and hobo: only at a beggar's spot. Police, paramedic: only those actors. Firefighter: never.
  Busy streets by day: clerks, business people, couriers, cooks; quiet streets: the elderly, students, joggers; the
  dealer only 18-5; and so on (the table in the tool). A near slot whose body is not the new walker's cast changes
  body (spares kept, at most one change a frame).
- Found on the way, in the crowd brain: a group's follower whose leader left was put back on the pavement in its books
  even when it stood 48 m past that pavement's end (two followers ended in one spot). It now takes the pavement it
  stands on (6 m at most).
- Found on the way, my own fault, fixed before committing: a comment swallowed the park seat's `break`.

**Tests**: crowd test RESULT PASS (seeds 20261119, 7, 99). test_crowd_game RESULT PASS with a new check: "the cast: 49
walkers as 22 different people at 12.5; wrong sex 0, not a beach role at the beach 0, a place's or a uniform's role
elsewhere 0".

**What these cannot see**: the new bodies are not in this checkout, so no new body has been seen sitting, being set
down or changing body in a frame. check_places measures places against colliders: it cannot see a sitting pose that
looks wrong on a correct seat, or a walker's height on a pavement (streets.bin was not checked against the ground).
A far figure (beyond 24 m) still sits at its place's height with no seat check (the places are now right).

## Third round (29 Nov, Yasin: "Fix them")

- **places.bin rebuilt here, headless**: `make_places` read every prop at its piece's origin without a renderer because
  `MultiMesh::get_instance_transform` asks the renderer; the multimesh's own buffer (the file's data) is there
  headless. PeoplePlaces now reads the buffer. Checked against the PC-built file where nothing changed: 154 bus stops,
  6 cafe seats, 442 benches of which 213 turn their back to their pavement (443 / 213 before: the new layout),
  1403 home doors, swim spots 80 (34: the far beaches now count). `make_places.gd` runs headless (no renderer, no
  memory problem).
- **All 1,144 dropped park, bench and beach places are kept now** (reach 800 m; their pavement gives only the zone
  and the streamed cell): 296 beach, 1589 park, 1270 bench places nobody walks to, with 338 yard patio sets and 664
  yard grills (163 grills within 2 m of a building; 14 spots refused for one).
- **check_places --fix on it**: 2856 of 2856 seats on a seat; 1478 bench seats all facing their front; 3520 of 3520
  standing and lying places on the ground (12 moved off a prop's top or a stair's foot, up to 1.5 m; 3 set down onto
  the ground). Run order on the PC is now: make_streets.gd (if the streets changed), make_places.gd (headless is fine),
  check_places.gd -- --fix, the crowd test.
- **Pavements**: 8008 of 8020 pavement points (one every 2 m) are on the ground. The other 12 are not the ground:
  props standing ON the walking line (a bench 1.9 x 0.6 m at (-608.7, -961.5) in s_grt; one 0.6 x 1.0 m at
  (-678.0, -991.5) in s_grt; a bin or bollard 0.6 x 0.6 x 1.1 m at (-764.0, -1407.7) in i_ne; a bench 1.8 x 0.6 m at
  (-128.0, -611.0) in v_ne), 0.15 m kerb steps at (+-12.6, -593.5), and two points 1.1 m under the later
  "coastline_paving" in i_sw (-867.5 / -831.8, -1392.3). The props are in LOCKED pieces: moving them needs Yasin's
  word. A near body walks into them (physics), a far figure walks through.
- **The crowd brain, found on the way**: a walker held up by the player chose the side away from the player measured
  from itself, so one already at the edge with the player a hand to his left stood there 7 minutes (crowd test H);
  now the side of the pavement with more room past the player, and one held by the player 3 s counts as blocked (then
  the free place beside, sideways, round, as for anybody).
- **Settling** stops while the people at places are 35 % of the crowd's target (it was 35 % of every newcomer, which
  with thousands of yard and far places would empty the streets).
- **Test H's count changed**: it counted only walkers in walking mode, so a couple passing the player counted as one;
  it now counts every person (the bar, more than 3 in 8 minutes, is unchanged). The traffic was checked first: on
  every promenade together 58-60 walking with the new places against 56-62 with the old, about 45 at places either way.
- **Not fixed**: seed 1 of the crowd test (not one of the three run as the gate) fails H "inside the player": the test
  sets the player down on a walker who stands there; it failed the same way before this round (11, now 42 samples).

## Merged with the night branch (29 Nov: the middle tier, drive-cost)

- The cast now goes through the middle tier's one rule: a walker is the same body in the full, middle and card tiers.
  `far_body_of(i)` asks the cast (`city_crowd_cast.cpp`); my own slot-swapping (trav_recast, a second spare pool,
  TravNb::id) is gone: the middle tier's trav_model_for / trav_spare / trav_warm do it. drive-cost's set_anim_held,
  the ClipData read once and trav_old_pause are kept as on night.
- The far table has 24 of the 47 bodies; the cast chooses only among those (else a walker would be another person
  in another tier). Not in it: the street sex worker (night corners get the femme fatale, 18-4), police, paramedic,
  nurse, lifeguard, tourist and others. Police actors fall back to a street body, as on night.
- Cost (tests/game/bench_drive_cost.gd, cloud PC, one run each): the cast is decided once per walker and cached per
  crowd row; crowd_draw 0.035 -> 0.034 ms a frame, crowd_mid 0.009 -> 0.008 (the cast is inside these): below what the
  bench resolves.
- test_trav_people FAILS on the merge (2): fewer people come within body range of its one spot (2-4 against 6-10), so
  it averages over 1-4 bodies; with night's places.bin and the same code it passes (11 bodies), with the cast off and
  my places.bin it fails the same way: it is the rebuilt places.bin changing the random course at that spot, not the
  cast; each body follows its walker as on night (about 1 m for a walker held up, in both). Not changed.
