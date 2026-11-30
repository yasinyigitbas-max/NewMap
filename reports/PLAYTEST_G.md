# Play test R11, package G: stairs and ladders (problem 23)

Yasin, 30 Nov 2026, build R11, shot 23: "none of these stairs are climbable, neither are ladders, we need them".
Branch `claude/clever-dijkstra-7wakqg` (from `claude/perf-2x`; not merged into it: the perf-2x session merges).

## What was wrong

**Stairs: the collision, not the movement.** The outdoor stairs (the black steel flights along the dingbat, court,
garden and motel apartments: the stair in shot 23) are part of each building's model, not of its collision shell.
The bake (`tools/city/bake/bake_runtime.gd`, B15, 20 Nov) gave every part the shell leaves out ONE convex hull. A
flight with its railing became one solid wedge whose top is the railing: a wall about a metre high where the first
step is, and nothing above 3.5 m. The player's body already climbs stairs (its ground probe and its stair mode, with
the stair takes); it needs the steps themselves.

**Ladders: there was no ladder move**, and nothing told the movement where a ladder is. (The rungs are thin bars in
the models; the kit's collision covers them with a box, or not at all.)

## What was changed

| Where | What | Whose file |
|---|---|---|
| `tools/city/bake/climb_col.gd` (new) | finds each stair in a building's model from its treads (flat faces, one riser up and one tread on, at least 4) and gives the stair its own triangles, double-sided, in place of the B15 hulls that stood for it. Finds ladders from their rungs (buildings by their model; props by name: the tank, the slide, the crane, the quay, the pier) and writes one marker per ladder (a Node3D in the group `tl_ladder`) into its cell | new, mine |
| `tools/city/bake/bake_runtime.gd` | four lines: `_building` calls `_bld_gap` (the stairs) and `ClimbCol.add_building` (its ladders), `_props` calls `ClimbCol.add_props`, the cell writer calls `ClimbCol.write`; `--noclimbcol` gives the old way | **package D's file**: only these lines, nothing else touched |
| `native/traversal/src/trav_ladder.*` (new, C++) | the ladder move, `TravLadder`, a child of the body: walk into a ladder at its foot to get on; the stick climbs (forward up, back down, let go: he holds on); at the top he gets off onto what is behind it; walking off a top edge where a ladder is, he gets on from the top and climbs down; at the foot he stands | new, mine |
| `native/traversal/src/register.cpp`, `native/src/city_player.cpp` | the class registered; the player's body gets a `Ladder` node, last after the other five | two lines each |

**The player's existing movement is untouched**: no line of the body, the character or the other moves changed. The
ladder node makes no query and does nothing while no ladder marker is within 4 m; it runs first in a tick only so
that near a ladder the wall moves do not take the ladder's prop for a wall to climb (they did, on the slide).

## Proof

`tests/game/test_stairs_ladders.gd` (it extends the bake itself, so the collision it tests is the bake's own code):

    godot --headless --fixed-fps 60 --path . -s res://tests/game/test_stairs_ladders.gd              # after
    godot --headless --fixed-fps 60 --path . -s res://tests/game/test_stairs_ladders.gd -- --before  # as it was

- **Stairs**: every kit building with an outdoor stair that the city places (apt_garden_cream 9 pieces,
  apt_court_white 10, apt_dingbat_teal 2, motel_inn_court 3; ext_motel_crown, 1 piece, has the motel's stair too and
  is not in the sample). The game's player (CityPlayer on the traversal body) is set at the foot and told to walk up,
  then at the top tread and told to walk down. Each way: he gets there; over the flight the ground his probe stands on
  is a tread (less than one riser of the stair, 0.183 m, off a tread within his radius: his probe is a sphere of his
  radius and stands on nosings and stringers; a ramp or railing is 0.6 m and more off); the body's own stair mode took
  him and no other move was begun.
- **Ladders**: every ladder the city places: the fire escape on the brick row (ck_brk3_row2_fe, 1 piece), the vertical
  tank (1 piece), the park slide (2 pieces). On at the foot, up, off at the top standing, on again from the top, down,
  standing at the foot.
- Results: **after RESULT PASS (0); before RESULT FAIL (26)**: before, he never gets onto a stair (the hull stops him
  or turns him aside: highest 0.00 to 0.91 m) and, set at the top, he does not come down the steps (he leaves them
  and drops 0.6 to 2.6 m beside or onto the hull); no ladder is ever taken.
  The logs: `map_dc/coronado/city_kit/review/playtest_r11/fixed_G/check_after.txt`, `check_before.txt`.
- **His movement byte-identical**: `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash` prints the same 129
  `BENCH_HASH` lines before and after (`fixed_G/hash_before.txt`, `hash_after.txt`; compared with `cmp`).
- Frames, full size (1600 x 900 each, the game's own camera behind him, from the same check run with `--shots`):
  `fixed_G/` (listed at the end).

## For Yasin to decide (numbers the study does not give, or a pose it does not have)

1. **The ladder pose is a stand-in.** The study names the five clips ("`Start Climbing Ladder` (feet to 0.99 m),
   `Climbing ladder slow` (1.17 m in 2.97 s), `Climbing Ladder fast` (0.50 m in 0.77 s), `Climbing To Top ladder` (up
   1.63 m and off the top), `Climbing Down ladder` (1.26 m in 2.0 s)"), but they were never downloaded for his body
   (`reports/player_v4 clips what arrived.md`, batch 4). The move uses their numbers for its speeds and heights; the
   pose is from his own takes: Ascending_Stairs going up, KM_Stairs_Walk_Down going down, KM_Climb_Up off the top,
   Climbing_Down on from the top, with both hands held on the rungs by the hand IK. **To do on the PC:** download
   the five ladder clips for player_v4 (Mixamo, batch 4); the move then takes them in place of the stand-ins.
2. **Numbers that are mine** (marked `NOT in the study` in `trav_ladder.h`): he takes a ladder within 0.5 m of its
   rungs, with the stick within 45 degrees of it; getting on from the top takes 4.0 s (the top clip's length, played
   the other way: no clip or number for it in the study); hands 0.18 m either side of the middle, on the rung nearest
   his shoulders (the study's "shoulder 1.44 m"); his middle one body radius (0.25 m) in front of the rungs. The two
   clip lengths used (2.03 s getting on, 4.00 s off the top) are from our own measurement of the folder
   (`reports/Mixamo clip list by name.md`), not printed in the study.
3. The numbers that FIND a stair or a ladder in a model (`climb_col.gd`) are mine; they sort the kit's geometry and
   move nothing. The riser bounds are the study's ("0.10 to ... up to 0.24 m").

## Not done, not checked

- **NPCs on ladders and stairs**: the stairs are solid for anyone now. The ladder node works on any TravBody (an NPC's
  brain calls `take(ladder, from_top)`), but no NPC is given one: who uses ladders is package B's decision.
- **Not run in the baked city** (no bake in this container): the markers are tested in the check's own scene, the
  bake's ladder and stair code ran through the check, not through a full bake. After the next bake, look at the
  log for errors from `climb_col.gd`, and count `tl_ladder` nodes in the cells.
- **Seen in frames, not in motion**; nobody has watched it move. Yasin: the stair in shot 23 (dingbat), and the fire
  escape on the brick row, at walking and running pace, up and down.
- Seen in the frames: at the top of the fire escape he stands at 4.14 m, on the fire escape's own collision block,
  which reaches up to its railing; the grating is lower. That is the kit's collision shell (package D's), not changed.
- On the slide he gets off onto the top of the slide's collision box (2.10 m), which is the whole slide as one box.
- Running down stairs, crouching on them, and the ladder with a weapon or a carried box: not tried.
- The phone: not run (the perf-2x session builds and proves it on the Redmi).

## The frames (`map_dc/coronado/city_kit/review/playtest_r11/fixed_G/`)

Each sheet: 8 frames of one run of the check, full size (1600 x 900), 2 across, the tick on each. Scene: the kit
building alone on a grey floor (no city, no bake), lit by one sun; the camera is the game's own, behind him.

| Sheet | What it shows |
|---|---|
| `G1_stairs_up_BEFORE.jpg` | the dingbat's outdoor stair (the one in shot 23) with the collision as R11 had it: told to walk up, the hull turns him aside and he walks off along it |
| `G2_stairs_down_BEFORE.jpg` | the same, set at the top and told to walk down: he drops off beside the steps |
| `G3_stairs_up_AFTER.jpg` | the same stair now: up the steps with the stair take |
| `G4_stairs_down_AFTER.jpg` | down from the top |
| `G5_ladder_BEFORE.jpg` | the fire escape's ladder on the brick row, walking into it: nothing happens |
| `G6_ladder_up_AFTER.jpg` | on at the foot, hands on the rungs, up, off at the top (the stand-in pose) |
| `G7_ladder_down_AFTER.jpg` | on from the top, down, standing at the foot |

Looked at: G1, G2, G7 whole, G6 in a small copy, single frames of G3. Not looked at frame by frame: the feet on the
rungs (the stand-in pose keeps the take's own feet, not fitted to the rungs) and the hands' grip.
