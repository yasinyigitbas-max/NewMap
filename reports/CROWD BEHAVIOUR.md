# Crowd behaviour (30 Nov 2026, branch `claude/compassionate-mendel-w61ifa`, from `claude/perf-2x` 4ee5c1d2)

Yasin, 30 Nov, on his S23 screenshot: "our npcs dont follow any logic or the logic is very much broken. they just
migrate from place to place around us, in long lines. it has nothing to do with how gta npcs work."

**All of it is behind one switch, off by default:** `--localpeds` (rig/phone args) or the crowd meta `local_peds`.
Off, the crowd is byte identical to before. Nothing was run on a phone, and no frame of the game was looked at.

## Why the lines

1. **Everybody was crossing the city.** Every walker picked a place 120-520 m away and took the shortest way. Near
   the player almost nobody was going anywhere near: of the people within 40 m of a standing player, 6 % were still
   there 90 s later. Shortest ways pile onto the same few streets, so the street the player stands on carries a
   stream of through walkers.
2. **Wide pavements were walked like narrow ones.** Most pavements are 1.5 m wide, but the centre's are 4-6 m and
   the promenade's 4 m, and those carry the densest crowd (density 3 x 9-12 people per 100 m). Everybody kept to two
   files 0.42 m either side of the middle, so a 4 m promenade had everybody in single file down its middle.
3. **Walkers closed up to 0.30 m behind the one in front** (0.72 m centre to centre) and passed only when nobody
   came the other way. A slow walker or a family pulled a tight file behind it.

On the promenade this gives what the screenshot shows: the longest file in view averages 6.6 people, worst 24, and
in 31 % of looks there is a file of 8 or more. Only 9 % walk against the stream.

## What changed (only when the switch is on)

- **Most people are locals.** A local's home ground is where he appeared (60-140 m round it). He goes on errands near
  by (a shop, a bench, a bus stop, a cafe, a park, home; within 150 m), or wanders one to three pavements and takes
  random turns at corners. Past his home ground he turns back, at a corner or mid-block.
- **A few go far:** 10 % (15 % on busy streets and the promenade), plus joggers. Each one prefers some streets over
  others, so they spread over the streets beside the shortest way.
- **More lingering:** a call standing, a call walking, a shop window, a stop to look round, more often (every 12-32 s,
  was 18-50). 12 % of lone newcomers start out standing.
- **Spacing:** the gap behind somebody grows with the pace (0.30 m + 1.1 s of it: about 1.5 m at a walk; still
  0.30 m behind somebody standing, so queues at kerbs work as before). A faster walker passes sooner.
- **Lanes on wide pavements:** each walker keeps his own place across his half, and passes by moving to another lane.
  Oncoming people step half a metre aside instead of everybody hugging the edge.
- **Shops:** the one who comes out of a shop is the one who went in.
- **Appearing:** newcomers are set down a few degrees outside the screen's edge. Before, one set down exactly on the
  edge could step into view.
- **An old bug, fixed only under the switch:** a group leader's `left_far` flag was never set for a new row, so a
  reused row kept the last occupant's flag. Fixed only under the switch so the old logic stays identical; it should
  be fixed for both.

Code: `native/src/ped_crowd.h` (`Config::local` and its numbers), `ped_goals.cpp` (`pick_goal_local`,
`near_errand`, the route preference), `ped_crowd.cpp` (lanes, gap, passing, corners, spawning), `ped_life.cpp`
(lingering, turning back), `city_crowd.cpp` (the switch), `tools/city/rig/rig.gd` (`--localpeds`).

## The numbers (the lines bench, eight seeds each, 8 minutes a scene, 200 people at density 3 as in the game)

`bash native/tests/run_crowd_lines.sh`. It looks at the people the camera sees (within 50 m, inside the screen's
width) every half second.

- A **file** is people within 1.5 m of each other, heading the same way, both walking.
- An **overlap** is two people closer than 0.34 m, centre to centre.

At 12:30:

| scene | logic | people in view | longest file: mean / p95 / worst | looks with a file of 8+ | overlaps a minute (all within groups) | standing | walking the other way | still near 90 s later | crowd step ms | routes planned a minute |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| promenade, player stands | old | 26.9 | 6.60 / 12.5 / 24 | 31.2 % | 7.2 | 19 % | 9 % | 12 % | 0.021 | 28 |
| promenade, player stands | **new** | 21.5 | **3.57 / 5.8 / 11** | **0.9 %** | 5.5 | 23 % | **22 %** | 17 % | 0.016 | 18 |
| centre, player stands | old | 17.4 | 3.58 / 6.6 / 12 | 2.8 % | 1.9 | 13 % | 22 % | 6 % | 0.025 | 58 |
| centre, player stands | **new** | 24.9 | 3.36 / 5.4 / 11 | 0.8 % | 1.4 | 20 % | 30 % | **17 %** | 0.024 | 32 |
| player walks the pavements | old | 11.6 | 2.46 / 5.5 / 18 | 1.4 % | 2.0 | 18 % | 16 % | 15 % | 0.016 | 60 |
| player walks the pavements | **new** | 10.5 | 1.91 / 3.2 / 7 | 0.0 % | 0.9 | 24 % | 20 % | 8 % | 0.014 | 35 |
| driving past at 43 km/h | old | 12.4 | 2.40 / 4.0 / 8 | 0.0 % | 0.9 | 24 % | 22 % | 0 % | 0.017 | 410 |
| driving past at 43 km/h | **new** | 12.1 | 2.27 / 4.0 / 8 | 0.1 % | 0.5 | 24 % | 23 % | 0 % | 0.016 | 219 |

At 18:00 it is the same picture. On the promenade, looks with a file of 8+ went from 27.7 % to 1.3 % and walking the
other way from 13 % to 22 %. In the centre, still near 90 s later went from 5 % to 19 %.

- **Strangers were never inside each other**, with either logic. Every overlap is within one group: group members
  may walk 0.28 m apart, and a leader walks through his own group when he turns round. That is old behaviour; under
  the switch a leader no longer turns round for an errand. The rest is left as it was.
- **The crowd's CPU cost is the same or lower.** Its step costs 0.014-0.024 ms against 0.016-0.025, and it plans
  about half as many routes. The worst single steps are 0.15-0.5 ms with both logics, and they do not repeat on the
  same seed. One 19 ms step seen once did not come back: that was the cloud machine.

Pictures from straight above, the brain's positions at 4 minutes, seed 20261130 (`reports/crowd_behaviour/`):

| | old | new |
|---|---|---|
| promenade | ![](crowd_behaviour/prom_logic0.png) | ![](crowd_behaviour/prom_logic1.png) |
| centre | ![](crowd_behaviour/stand_logic0.png) | ![](crowd_behaviour/stand_logic1.png) |
| walking | ![](crowd_behaviour/walk_logic0.png) | ![](crowd_behaviour/walk_logic1.png) |

## Checks (Linux cloud build, stock Godot 4.7.2 headless)

- **Console crowd test** (`native/tests/crowd_test.cpp`, built with g++): RESULT PASS on 4 seeds. The old sections
  print line for line what they printed before any change (state hash `a378e6415402b86d`). The new section L runs the
  switch through the old checks: nobody inside anybody, nobody beside his pavement, nobody standing a minute, the
  same seed gives the same crowd, nobody appears within 35 m in front of the camera.
- **The player:** `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash` gives 129 of 129 hash lines
  identical, old library and new. Both crash on exit after "BENCH done", so that crash is not from this work.
- `tests/people/test_crowd_tiers.gd`: RESULT PASS, old library, new library off, and with `--localpeds`.
- `tests/people/test_crowd_game.gd`: RESULT PASS all three ways. The old library and the new one off print the same
  lines apart from timings. The crowd's main-thread time a frame, 3 runs each: 0.096-0.103 ms off, 0.089-0.105 ms on.
- `tests/people/test_trav_people.gd`: **RESULT FAIL (3)** with the old library, the same 3 lines in 3 runs, and the
  same 3 lines with the new library off. Pre-existing here: this cloud also lacks
  `city_kit/runtime/far/ground_class.json`, which is not in git. With `--localpeds`, 1 of those 3 still fails ("set down
  beside a walking person: 2").

## What this cannot see

- **No phone, no drawn frame.** Lines and overlaps are measured on the brain's positions. The bodies drawn on top
  (8 full bodies that follow their walkers, the middle figures) can lag and overlap in ways this cannot see.
- **The screenshot itself.** I did not have it. The bench reproduces lines on the promenade (worst 24, old logic). I
  did not check that this is the spot in his picture.
- **No cars, buildings or parked cars in the bench, and the whole map's streets are loaded.** In the game only
  streamed cells are.
- **Rain and night with the new logic:** only the console test's noon run and the bench's 12:30 and 18:00 runs.
  Rain was not measured with the switch on.
- **More people stay near the player with the new logic.** The caps are unchanged (8 full bodies; the middle tier),
  but the near pool was fuller in `test_crowd_game` (11.9 of 12 against 9.7). What that costs on a phone is not
  known.
- **Not built here:** the Windows dll and the Android library. The PC builds them with `native/build.sh`.
- "The one who went into the shop comes out" was not seen in frames.

## Phone runs for the PC session ("Latest game build")

Build from this branch, then one APK for everything:

```bash
bash native/build.sh all
```

```bash
bash tools/city/rig/phone_rig.sh export
```

```bash
bash tools/city/rig/phone_rig.sh install
```

**Cost on the Redmi** (the default phone): alternate old and new, two of each. Compare the walk and drive frame ms and
the crowd's marks.

```bash
bash tools/city/rig/phone_rig.sh run CB_old1 --autoplay
```

```bash
bash tools/city/rig/phone_rig.sh run CB_local1 --autoplay --localpeds
```

```bash
bash tools/city/rig/phone_rig.sh run CB_old2 --autoplay
```

```bash
bash tools/city/rig/phone_rig.sh run CB_local2 --autoplay --localpeds
```

**The same on the S23**, after installing there (one phone after the other: an export restarts adb):

```bash
DEV=<S23 serial> bash tools/city/rig/phone_rig.sh run CB_s23_old --autoplay
```

```bash
DEV=<S23 serial> bash tools/city/rig/phone_rig.sh run CB_s23_local --autoplay --localpeds
```

**For Yasin's eyes (S23):** the same APK started with `--localpeds` and left running, so he can walk the centre (the
start) and the promenade; then the same without it. To roll out after he says yes, one line in `rig.gd`'s game
mode, beside the `--localpeds` line, makes it the default with `--oldpeds` to go back:

```gdscript
if not ("--oldpeds" in all_args): people.set_meta(&"local_peds", true)
```

## Rerun (cloud or PC)

```bash
bash native/tests/run_crowd_lines.sh --pics=OUT/lines
```

```bash
python3 -I tools/city/traffic/crowd_lines_pics.py OUT/lines
```

`--logic=0|1`, `--seed=`, `--hour=`, `--minutes=`, `--worst` (the picture at the longest file), `--set=gap_s=1.1`
(and the other numbers of `Config::local`). `run_crowd_test.sh` is written for the PC's mingw. In the cloud, build
it with g++ the same way.

## Commits

1. `Crowd behaviour 1`: the new logic behind `cfg.local`, and the lines bench.
2. `Crowd behaviour 2`: the switch (`--localpeds` / meta `local_peds`) and crowd test L.
3. `Crowd behaviour 3`: the 1.1 s gap; the shop lets out who went in; newcomers clear of the screen's edge; the
   stale flag.
4. This report and its pictures.
