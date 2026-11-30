# Play test R11, package E: traffic (30 Nov 2026)

Branch `claude/gracious-hypatia-1h3t82`, from `claude/perf-2x` at 25a200d2. Three commits, one per problem:
e40439cf (#11), e0b540c0 (#29), c678b481 (#31). Not merged. Yasin's words are the spec; his pictures are in
`map_dc/coronado/city_kit/review/playtest_r11/`, the proof in `.../playtest_r11/fixed_E/`.

**Where this was run:** a cloud PC (Linux, Godot 4.7.2 official, the module built for Linux, software Vulkan for the
pictures). The real streets (`streets.bin`) over a flat floor; no streamer, no baked city, no phone. **Nothing here
was seen on the Redmi or in the real city.** The integrating session's phone run is the proof that counts.

## The three problems

### #11 Road works: "cars just wait endlessly at the road work, they dont attempt steering to the other lane, after a long wait, the cars just vanish in front of the player, none of them honk too."

What the road works are: a sewer crew's coned-off manhole (the crowd, `city_crowd.cpp`): to the drivers a standing
3.5 x 3.5 m box in the lane (`DYN_OTHER`, on the road).

Found (each measured, not guessed):
1. **No pass from where they stood.** The core passes a standing blocker only after the driver has stood behind it
   for his patience, and only if he can move over 0.35 m sideways for every metre to it. A driver standing 4.5 m
   behind a box that fills his lane needs 3.1 m sideways in 4 m: never. So nobody ever went round.
2. **No honk was ever heard.** The core made honk events (18 in the "before" run) and `CityTraffic` threw them away
   (`sim->events.clear()`); nothing in the game played a traffic horn.
3. **Vanishing in view.** The far-ring rule took cars away inside the camera's view cone at 220-300 m (20 in one
   "before" run); the stuck rule took a car away in view when it was over 180 m off (its "far" tier).

Changed (`native/src/traffic_step.cpp`, `traffic_sim.h`, `city_traffic*.cpp/h`):
- A standing box that is not a person is gone round like a parked car: the driver decides on his way up to it, while
  he can still steer out. One who must wait for the other lane stops where he can still pull out (as far back as the
  sideways move needs, 6.5-15 m), and on his way round creeps past its corner (the move veto still keeps the bodies
  apart). The pass keeps its length beside the works (it ran out there). A driver deciding on a pass looks 170 m down
  the other lane (was 110 m).
- Head-on stand-offs: an oncoming driver keeps 18 m (was 10) from a car that is out passing; a passer beside the works
  keeps his pass line for an oncoming car that stopped for him and creeps up to it (0.3 m) to finish and slant back in;
  a stopped oncoming car that the line clears is not stopped behind because the body still pokes out.
- Courtesy: an oncoming driver who can still stop for it stops 35 m short of a car waiting at road works in his lane
  (indicator on, waiting over 4 s) and lets it round.
- Honks: the step hands the core's honks over, and `CityTraffic` plays the car's horn set (`audio/sfx/car/horn_*`, the
  player's car's sets, the class by model) where the car stands, within 120 m of the camera. A car out round a blocker
  standing for oncoming cars, and a car queued behind a car held by a box, now honk too (after twice its patience).
- No car inside the camera's view cone nearer than 300 m is taken away by any rule (far ring, stuck, dead end, cell
  gone, bus done): it waits until it is out of view. The core counts any that still are (`road_stats`, must stay 0).

Check: `tests/traffic/test_road_works.gd` (real time; the crowd's same box in the middle of a lane of a two-way street,
45 m ahead of a car; the camera on the pavement beside it looking down the lane, as in shot 13). PASS needs: every
car that comes up to the works goes round through the other lane, standing first in line 30 s at most; a horn heard
when a driver was held over 8 s, and every honk of the core heard; no car vanished in the camera's frustum (watched
from the outside) and the core took none away in its view cone.

| | went round | horns | taken away in view |
|---|---|---|---|
| before (perf-2x + the test's hooks) | 0 of 4 (all "never") | 0 (18 honks dropped) | 20 (the far ring, 221-300 m) |
| after, street 0 (the busiest) | 8 of 8 (5 stood first in line: 5-21 s) | 9 of 9 honks heard | 0 |
| after, street 1 | 7 of 7 (1 stood 11 s) | 1 of 1 | 0 |
| after, street 2 | 6 of 6 (1 stood 7 s) | 0 (nobody held over 8 s) | 0 |

All three RESULT PASS on the final build (`fixed_E/11_road_works_AFTER_spot*.txt`).

Most cars now go round on their way up without stopping. A driver first in line waits for a gap in the other lane:
up to 21 s seen at the game's density. At twice the density (`--density=2`) two drivers waited 28 s and 38 s for a
steady oncoming stream: real, but long.

### #29 Brake lamps: "cars stop lights arent on the models stop light, they trail behind at least half a meter as floating red dots"

Found: every car's glows were drawn at made-up places of its box (x 0.70 of its half width, y 0.47 of its height,
z 1.01 of its half length), whatever the model. Against each model's own lamps that is 0.10-0.38 m off: behind the
car and below the lens (stern_g 0.20 m behind and 0.16 m under, the ambulance 0.38 m). **It is not a lag:** the glow's
row already used the car's drawn (interpolated) pose, the same as its model's row; the error is exactly the same at
30, 60 and 100 km/h. The glow is additive and never writes depth, so from behind it reads as a red dot floating
behind the car.

Changed:
- `tools/city/traffic/make_lamps.gd` (new): finds each model's tail lamps on the mesh CityTraffic draws
  (`vehicles/models/lod/<id>_q.res`) by the colour of the texture its near material shows (as `CityTraffic::_ready`
  picks it): red texels, bright or dark, on faces that look back, behind the rear axle; a red band reaching from the
  car's middle to its side is a stripe, not a lamp (the ambulance). A weak find (not a mirrored pair, too small, more
  than 0.45 m in from the car's end) is not used. It writes the C++ table `native/src/veh_lamps.h` (no data file at
  run time, so nothing to add to the phone export), `car_lamps.json` and `car_lamps_report.txt`.
  **18 of 19 models found.** `bus_mini` has no lamp colour in its trim sheet (no vertex colours either): its glow is on
  its own rear face at the old share of its height and width, and sits just under its red lens in the picture.
- `CityTraffic`: one tail-lamp row per car at its drawn pose, leaned as its model leans, carrying its model's lamp, the
  glow 3 cm out from the lens; `map_dc/coronado/city_kit/traffic/shaders/traffic_lamps.gdshader` places the pair from
  the row (the traffic's own lamp shader; no other package uses it). Still one draw for all lamps.
- **The head lamps are exactly as before** (their old place, size, not leaned): only the stop lights were pointed at.
  The tool's head-lamp finds are in its report but less sure (white texels are chrome and grilles too).

Check: `tests/traffic/test_brake_lamps.gd`. A made-up car row (`CityTraffic.set_test_car`, tests only) drives
straight, braking, at 30, 60 and 100 km/h through the same snapshot, interpolation and drawing as the traffic's cars;
`CityTraffic.drawn_rows()` hands back the model's row and the lamp row drawn that frame. Six models (stern_g,
sakura_t, van, taxi, bus_mini, ambulance).

| | stern_g | sakura_t | van | taxi | bus_mini | ambulance | grows with speed? |
|---|---|---|---|---|---|---|---|
| before, glow to lamp | 0.26 m | 0.16 m | 0.10 m | 0.20 m | 0.19 m | 0.38 m | no (same at 30/60/100) |
| after | 0.03 m | 0.03 m | 0.03 m | 0.03 m | 0.03 m | 0.03 m | no |

(0.03 m is the glow's own distance out from the lens. That number is the drawn rows against the lamp table, so it
proves the glow goes where the table says; that the table is right is shown by the pictures:
`fixed_E/29_brake_lamps_before_after.jpg`, same camera, 60 km/h, software Vulkan.)

### #31 Getting run over: "its impossible to get ran over even when i try to do so. traffic is hyper aware of the user, getting ran over is impossible even if i jump right in front of them at the last moment."

Found:
1. **No reaction time.** A driver had the person in mind the instant he moved, and braked for where he was going to
   be (the core's guess of a walker stepping off the kerb).
2. **The move veto.** Every move of a car is refused if its body would overlap anything, a person included. So even
   when braking could not stop it, the car stopped dead: at 36 km/h, 0.3 m short of him after he jumped in 4 m ahead
   (12.5 m/s2, more than a car can brake).

Changed (`traffic_step.cpp`, `traffic_sim.h`):
- A driver brakes for a person only once he has had him **on the carriageway ahead** for his reaction time
  (`Config::t_react`: 0.9, 1.1, 1.3 s for calm, normal, pushy drivers). The clock starts where the person IS (any lane
  of the road, either way), not where he may be going: somebody already crossing is seen in time; a man who jumps
  from the kerb into the car's path at the last moment is not. Then the brakes: 9 m/s2 at most (the core's
  emergency braking, unchanged). So the stopping distance follows the speed: v x t_react + v^2 / 18.
- The move veto no longer refuses a move into **the player on foot**: the car hits him. The crowd's own run-over code
  (`city_crowd.cpp`, unchanged) knocks him down and throws his body; with `active_rag` his ragdoll takes it. The car
  counts the hit from as near as the crowd does (0.35 m), knows whom it hit, brakes as hard as it can and stands 3-6 s.
- **The crowd's people stay behind the veto, as before.** Only the crowd's near bodies can take a car's blow; a person
  farther out has no body, and a car would drive through him. Measured: with the veto gone for everybody, 3 people hit
  in 3 minutes of ordinary city flow against 0 before. With it kept for them: 0-1 (below).
- No call into the ragdoll or crowd code was needed: no crowd file changed.

Check: `tests/traffic/test_run_over.gd`. Real time; the crowd with its active ragdolls on (meta `active_rag`, as in
the game); the player set up as `rig.gd` sets him in the game: on the traversal body, the crowd's near people drawn
as the new bodies (`--oldplayer` for the old figure). Each trial a fresh car on a straight kerb lane, first in its
lane, at 30-50 km/h; he waits on the pavement, and when its nose is D metres from him he jumps into the middle of its
lane. PASS needs: every jump shorter than the stopping distance less 3 m is a hit and every one longer than it plus
3 m is not (the 3 m band either way is not judged); 2 hits and 2 stops at least; when hit he goes down (his body
thrown) and is up again within 12 s.

| run | hits (jumped in at) | stops (jumped in at) | as the stopping distance says? |
|---|---|---|---|
| before, old figure | none | all 7 (4-46 m: 0.3-6.2 m short of him, at 4 m a car at 36 km/h stood 0.3 m short) | no |
| after, old figure | 4, 8, 11, 14 m (and 6 m in the film) | 17-40 m, 0.4-8.8 m short | yes, RESULT PASS (twice) |
| after, traversal player, run 1 | 4-20 m | 24-40 m | yes, RESULT PASS |
| after, traversal player, run 2 | 4, 11-20 m | 24-40 m; at 8 m **no hit** (below) | one miss: FAIL |
| after, traversal player, run 3 | 4-11 m; 17 m a bump at 8 km/h, not knocked down | 14, 20-40 m | 8 km/h bump: FAIL by the test's rule |

When hit he goes down and is up again in 6-8 s; the car brakes to a stop 2-9 m past where he stood. (A touch under
2.5 m/s is the crowd's "bump": he staggers and is not knocked down. That is the crowd's own rule, `city_crowd.cpp`.)
The "before" with the traversal player could not be run: the old build has no `player_box` for the test to wait on.

Before: 0 hits in 7 (`fixed_E/31_run_over_BEFORE.txt`). After: see the files `31_run_over_AFTER_*.txt`.
Film: `fixed_E/31_run_over_before_after.jpg` (a jump 6 m ahead of a car at 38 km/h: before it stops dead short of
him; after it hits him, his body is thrown and the car brakes to a stop; he gets up about 6 s later).

Side check, `tests/traffic/test_people_hits.gd` (the crowd and the traffic round the camera, nobody steered): people
hit by cars, the crowd's own count: before 0, 0, 0; after 1, 0, 0 (three runs, two places, 3-6 minutes each; the 1
came with no car of the core touching anybody: noise of the crowd's count).

## The checks that must stay as they were

- `tests/traffic/test_traffic_core.gd --minutes=30`: **RESULT PASS** after #11 and again after #31 (12 runs: 0
  overlaps, nobody standing over 2 minutes; `fixed_E/traffic_core_AFTER_*.txt`).
- `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash`: **the same 129 lines** on perf-2x (25a200d2,
  built here) and on this branch (`fixed_E/bench_drive_cost_hash_*.txt`). The player's movement code was not touched.
- The streets' "checks that must be 0" (`make_streets.gd`): the streets and `streets.bin` did not change; not re-run.

## Found, not fixed (other packages' files, or a decision for Yasin)

1. **The player's body is thrown far** (A or B: `city_crowd.cpp`'s knock-down, the ragdoll): carried 5-30 m at
   33-45 km/h in the test, once 44 m at 52 km/h (`31_run_over_AFTER_*.txt`, "carried"). Real throws at 40 km/h are
   about 10-15 m. The floor in the test is a flat box; on the real road it may differ. Not looked into.
2. **Crowd people can still not be hit by traffic** (as before): to let a car hit a person with a near body, the crowd
   would have to tell the traffic which people have one (a flag on their rows in `CityCrowd`'s `set_walkers` call;
   B's file). Then the veto could let a car into those too.
3. **A rare miss with the traversal player** (2 of 27 traversal trials in the full runs, 1 of 8 in a run of 8 m
   jumps; the old figure: none in 18): the car does hit him (the traffic counts it and brakes to a stop, its nose
   0.4 m short of his spot), but the crowd's run-over check (`city_crowd.cpp`, RUN OVER) does not fire: he is not
   knocked down, and his traversal body is shoved 2.2 m along the road instead (most likely the car's collision box
   pushing his capsule). This is in the crowd's / traversal player's code (A, B or G), not the traffic's; a hook from
   the traffic's side ("this car hit the player at v") would let the crowd knock him down every time: not done, it
   is their file. Trace: `fixed_E/31_run_over_miss_trace.txt`. (Another non-hit in that run was the test's own: he was
   already down before the car came, from something that was not a car.)
4. A road works box in a lane with no other lane and no oncoming lane (a one-way single-lane street) still holds the
   cars until the crew leaves; they now honk and wait in view (they are no longer taken away in front of him).
5. The tests' runs with the traversal player crash on exit after printing their result (teardown); the old figure
   does not. Not looked into.

## How to run (cloud)

```
pip install scons; git clone godot-cpp at 27d9dd2 (+ #include <cstdlib> in src/godot.cpp); scons platform=linux target=template_debug
GODOT_CPP=<it> bash tools/traversal/build_game_cloud.sh
bash tools/traversal/sync_to_game.sh; godot --headless --path . --import
godot --headless --path . -s res://tests/traffic/test_road_works.gd [-- --spot=0|1|2 --density=1 --trace]
godot --headless --path . -s res://tests/traffic/test_brake_lamps.gd   (pictures: xvfb-run ... --rendering-method mobile ... -- --shots=DIR)
godot --headless --path . -s res://tests/traffic/test_run_over.gd [-- --dists=4,8,... --oldplayer --trace]
godot --headless --path . -s res://tests/traffic/test_people_hits.gd [-- --secs=180 --at=x,z]
godot --headless --path . -s res://tools/city/traffic/make_lamps.gd   (after a car model changes)
```
