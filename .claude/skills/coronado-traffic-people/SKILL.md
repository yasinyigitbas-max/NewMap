---
name: coronado-traffic-people
description: Traffic, parked cars and the walking crowd of Coronado's city kit map, all in C++ (the native module in native/, classes CityTraffic, CityCrowd, StreetGraph). Read before touching native/src, tools/city/traffic, tests/traffic, tests/crowd, streets.bin, the rig's --traffic options, or any phone measurement of traffic or people; for "cars go on the pavement", "cars stand at a green", "parked cars cost too much", "people stand inside each other", "is the city sunk under the terrain", and before telling Yasin any of it is done. Holds the build, the pipeline after a bake, the checks that must be 0, the traps that cost hours on 19 Nov 2026, and how to do this work without burning Yasin's usage or his PC.
---

# Coronado traffic and people (C++), learned 19 Nov 2026

The full record is `docs/TRAFFIC_PEOPLE_PORT.md` (sections 13-20 are results). The job board entry is at the top of
`map_dc/coronado/city_kit/JOB_BOARD.md`. Read those two, not old transcripts.

## Where it stands (branch `claude/strange-jang-5426ac`, not merged)
- DONE: the module on PC and phone; the streets tool; the old traffic core on the new streets; drawing; parked cars
  that pull out and park; signal lamps on the traffic's clock; phone numbers.
- STARTED, NOT PASSING: the walking crowd (`crowd_sim.*`, `city_crowd.*`, `tests/crowd/test_crowd_core.gd`). It walks
  the pavements, queues at kerbs, uses the signals; people still stand inside each other on narrow pavements.
  `city_crowd.cpp` and the test still carry DEBUG lines (`dbg_kinds`, `near_kinds`): remove before "done".
- NOT STARTED: drawing people (far figures, 18 near bodies), places (doors, benches), reactions, speaking.
- NOT DONE in traffic: wheels turning on screen, indicators, reversing into a stall, car parks, roll on cross slopes,
  a hit traffic car handed to the physical car (`CityCar`).

## Since 19 Nov ~14:00 (working branch `claude/festive-faraday-20ltx2`; doc section 21)
- Traffic cars are STEERED BODIES (`traffic_body.h`): the core's (s, lat) is the line the driver aims for, the body
  follows it on turned wheels. Never bring back a pose made from the line (`pose_at`) for a moving car.
- The physical car: `veh_dyn.*` (plain C++) + `CityCar` (`city_car.*`); two feels (IV, V). Tests:
  `bash native/tests/run_veh_test.sh` (console, seconds) and `tests/car/test_city_car.gd` (headless, `--fixed-fps 60`).
- Traps paid for on 19 Nov: (1) a sideways move must be one a car can steer: lay it along the ROAD (the S of `plan()`),
  not along the clock, or a slow car never finishes it. (2) The body must FOLLOW its line, never lead it: the core has
  only cleared the way as far as the line has gone. (3) A car standing a hand's width off its line took the parked car
  beside it for one ahead of it and stood for good: the body's own corridor has no margin. (4) A car out of its lane
  must keep seeing the parked cars until it is back, not for a fixed time. (5) Junction speed must fit the SHARPEST
  part of a path. (6) `make_streets.gd` on a newer bake silently gives other streets: compare the report's first line
  (layout_sha) and its CHECK lines with git's before keeping the file. (7) One car's history beats ten guesses:
  `--trace=ID --only=PART_OF_RUN_NAME` on the traffic test prints it. (8) A heredoc with an apostrophe in it broke
  again: notes and patches go into a file made with the Write tool. (9) A thing set on the streamed city needs the
  place made ready first (`st.prepare` / `is_ready`), and a ray exactly on a cell's edge (every 200 m) finds no ground.

- People, step 1 (19 Nov ~17:00, doc section 22): `ped_body.*` = a body that balances, staggers, falls, lies (plain
  C++; test `bash native/tests/run_ped_test.sh`, `N` as argument traces case N frame by frame); `city_ped.*` = class
  `CityPed`, the old game's 50-bone figure driven by animation or by that body (tests/people). Paid for: two passive
  spring legs never come to rest after a saving step (the rear leg keeps pushing): the body must choose WHERE ON ITS
  FEET IT PRESSES and step to where it WILL be falling when the foot lands; a foot must not step twice in a row
  because of a sideways drift; a test shove must last (a fifth of a second), a hammer blow folds the body at the
  waist. The walking crowd is still NOT on this branch.

- Knocked cars (19 Nov ~20:00, doc section 23): `CityTraffic::knock` hands a row or a parked car to one of six
  pooled `CityCar`s a moment before the player's car touches it; `tests/traffic/test_knock.gd` (real time, no
  `--fixed-fps`: the traffic steps by the clock on its own thread, and car boxes exist only near the CAMERA, so the
  test's camera must stay over the car). Paid for: a KINEMATIC body that is teleported hands the jump on as speed
  (28,000 m/s): the traffic's boxes are static.

- The walking crowd, new (19 Nov ~23:00, doc section 25): `ped_crowd.*` = `pc::Crowd`, plain C++, on the walk
  graph of streets.bin; test `bash native/tests/run_crowd_test.sh [seed]` (console, a minute). NOT the old core
  (`crowd_sim.*` on the other branch). Paid for: the crossings are 13-29 m long and the lights give 15 s (at a stroll
  nobody ever starts: people step out and jog); waiting people must stand behind the kerb on their OWN half or the
  ones coming over cannot land; somebody standing must be gone round or one phone call jams a street; a clot at a
  1 m corner only clears when people may turn sideways; test cars of the next junction close this one's gaps.

- The whole brain and the places (20 Nov, doc section 26, WITH THE LEDGER of Yasin's list): after every bake run
  `make_streets.gd`, THEN `make_places.gd` (class `PeoplePlaces` -> `traffic/places.bin`), then
  `bash native/tests/run_crowd_test.sh`. Paid for: a crossing's kerb is the kerb of the pavement that runs ACROSS it,
  not the narrower of the two at the corner; a row moved at once (out of a door, onto a seat) must be moved in the
  neighbours' grid too, and never onto somebody; "sideways" must stay until there is room, not until a state changes;
  a group's leader blocked by its own people stands for good; a follower left behind on a crossing finishes it alone
  and late; a jump out of a car's way must not jump back while the car still comes; a bus: off first, then on;
  walkers the test places need shops' doors to stay shut or the counts are off.

- The crowd in the game (20 Nov, doc sections 27-29): `CityCrowd` (far figures = one draw from `far_poses.bin`; the
  nearest 12 are `CityPed` bodies with the Quaternius clips, `characters/rocketbox/clips_ual_*.res`), `CityPlayer`
  (a player on foot), `city_crowd_extra.cpp` (capsules, umbrellas, towels, murmur). Tests: `tests/people/
  test_city_ped.gd` and `tests/people/test_crowd_game.gd` (headless, `--fixed-fps 60`). After a change of clips:
  `make_anims.gd`, then `make_people.gd`. Paid for: an AnimationPlayer does not run and a Skeleton3D gives its rest
  pose in a tool that draws nothing (the tools read the tracks and do the bone maths themselves); a shader's vec4 is
  set with a Vector4, not a Quaternion; the Write tool will not overwrite a file a patch script changed until it is
  read again.

- Talking (20 Nov, doc section 30): `CityTalk` (`city_talk.*`), data `city_kit/traffic/talk.json` and the clips in
  `audio/npc/<f|m>/` come from `python -I tools/city/traffic/make_talk.py <old game's project>` (never edit the json
  by hand; a new line needs its clip rendered first). Test `tests/people/test_talk.gd`. A clip's file name is the
  line in small letters and digits with underscores; a templated line is cut into sentences and round a place's
  name; if one part has no clip the whole line is a caption only.

- Buses (20 Nov, doc section 31): lines are made at load from places.bin's bus stops (`make_bus_lines`), through
  junctions only. Test `tests/traffic/test_bus.gd` (`-- --trace=ID` one car's history, `-- --nobus` the same run
  without buses: ALWAYS compare with it before blaming the buses). Paid for: a routed car that must change lanes
  between a kerb stop and a turn stands at the end of its lane for good; the whole city WITH parked cars had never
  been run and hid a parked car pulling out into another row's parked car.

- Acts and clips (20 Nov, doc section 32): `make_anims.gd` has three lists: SRC (the pro packs), SKIP (families not
  fitted), LAYERS (mixed clips: base + another clip's arms and head). What a walker does picks the clip in
  `CityCrowd::clip_of`; the way INTO an act is played once by the body, the way OUT is the brain's A_RISE (the walker
  waits for it). `tests/people/test_acts.gd` reads `near_bodies()` and checks clips BY NAME: use it, a still picture
  hid two faults (bodies never handed to nearer people; a body's choice blocked by somebody it cannot be). Somebody
  set down this instant has no animated body for a frame or two: tests wait a second before making him act.
  Pushes, falls, staggering stay the physical body: never play a clip that falls (Hit_Knockback lies down: not used).

- The queue of 20 Nov (doc section 33), paid for: (1) a body's own test from a standing pose can pass while the same
  shove out of another pose never ends: trace the body in the engine (`test_acts -- --trace`) before believing the
  console. (2) Anything the game moves and people must mind (the player's car) has to be TOLD to the crowd; and a
  body must be fed the cars' boxes while its physics has it, not only before. (3) The traffic and the crowd number
  places differently (the crowd leaves some out): pass numbers of places.bin through `place_from_file`. (4) Any
  change of who pauses when changes the brain's course and can surface a one-in-a-million fault in another check:
  run three seeds, and keep a change of chances from changing how long anybody stands if you can. (5) The phone
  app's export preset lists the raw files it packs (include_filter): a new data file the C++ reads with FileAccess
  must be added there, and a sound must be loaded as the engine imported it (ResourceLoader) before the raw file.
  (6) Pictures in the real city: test app `--walk=1 --people=N --at=x,z --walkshot=KIND/FILE`.

## Yasin's rules for this job (his words are in the doc)
- Everything in C++: no script in any frame or tick, no script fallback. Tool-time scripts are fine.
- Parked cars are LOW DETAIL only. Cars must never touch a pavement, a kerb or grass. Cars move naturally.
- Keep draw calls low; triangles matter less. Budget: 150 draws.
- Short plain words. Say what was NOT checked. "Done" needs the test output.
- Do not merge, do not open a pull request, unless he says so. Locked pieces never change.

## How to work without wasting his usage or his PC (the lesson that hurt most)
Yasin: "half of my fable usage ... went to toilet", "the PC is choking". This PC has 4 threads and 8 GB.
- ONE question, ONE run. Decide what number or picture settles the question before starting anything.
- Never rerun a 12-run test to see one line: print the line you need the first time. Add counters, not reruns.
- No picture hunting. A wide lens at street level lies (parallel parked cars looked angled): take ONE picture from
  straight above, or print the numbers. Do not read picture after picture into the conversation.
- A long run goes to the background, and nothing else heavy runs beside it. Do not run tests, builds or exports while
  Yasin is working on the PC unless he asked.
- Bash heredocs break on apostrophes and turn `\n` inside C strings into real newlines. Write patch scripts with the
  Write tool into `OUT/`, and fix a single line with the Edit tool. Do not fight the shell twice.
- Read a file once. Grep for the lines you need instead of reading 100-line windows again.
- When a check fails, trace the ONE car or walker named in the failure (an id), not the whole run.

## Build
`bash native/build.sh [windows|android|all]`. No scons: it compiles `native/src/*.cpp` and links the prebuilt
godot-cpp libraries in `C:\Users\yasin\NewMap\OUT\native_tools\godot-cpp`. Binaries and the `.gdextension` file are
NOT in git. `-ftrivial-auto-var-init=zero` stays: the old traffic core reads a value it never set.
Do not build Android while a phone export is copying the library.

## The pipeline after EVERY bake (heights and streets are data, never code)
1. `godot --path . --rendering-method mobile --resolution 320x180 -s res://tools/city/traffic/make_streets.gd -- --nopics`
   -> `city_kit/traffic/streets.bin` + `streets_report.txt`. These must be 0: lane points off the asphalt, paths
   touching a kerb, kerb stalls off the asphalt, stalls without ground, signal heads in another clock tile.
2. `godot --headless --path . -s res://tools/city/traffic/ground_vs_terrain.gd` then
   `python tools/city/traffic/ground_vs_terrain.py` -> buried / floating ground against `zoning/terrain_grid.npz`
   and `review/traffic/ground_vs_terrain.png`.
3. `godot --headless --path . -s res://tests/traffic/test_traffic_core.gd -- --minutes=30` -> RESULT PASS
   (12 runs; no overlap, nobody over 2 minutes, no moving car touching a parked one, same seed same state).
4. `godot --headless --path . -s res://tests/city_kit/test_locked_pieces.gd` -> RESULT PASS.
A stale `streets.bin` gives broken car rows (coloured squares on screen). When a field of the file changes, rebuild it.

## THE TERRAIN (Yasin found the zone sessions' work "sunk in elevation")
- No height is written in the C++ or the tests. Lanes, pavements, stalls, cars and walkers take their height from the
  baked ground through `make_streets.gd`. Fix the elevation, bake, run the pipeline: everything stands on the new ground.
- This code never reads the terrain files. Nobody was checking the built ground against the terrain: step 2 above is
  that check. Run it on the bake you are working on, and say which bake that was.
- Know what your branch contains before answering. On 19 Nov this branch had 443 pieces and the working branch 521:
  the numbers measured here said nothing about the new blocks.
- Wait for the elevation before attaching PLACES to blocks (doors, benches, bus stops). Streets and walking can go on.

## How it is built (so nobody rebuilds it worse)
- TRAFFIC: `tc::Sim` (old game's core, plain C++) on its own thread, 20 steps a second. The main thread copies the
  last two poses and draws between them. It never touches the engine's thread pool.
- DRAWING: no node per car. Rows of a few RenderingServer multimeshes: near model (4 nearest within 22 m), light model
  to 85 m, one 60-triangle shape beyond. Parked: light model within 35 m, the shape to 280 m, nothing beyond; the far
  batch is rebuilt when the camera moved 40 m or a stall changed, never per frame. No car model casts a shadow: one
  shadows-only batch of the shape does it for every car within 55 m. Lamps are one batch of glows.
- PARKING: `traffic_parking.h` on the core's own pull-over (`Sim::park_at`, `Sim::unpark`). A stall's first car comes
  from the stall's number: the same street every time. A cell that leaves resets its stalls.
- SIGNALS: lamps and traffic share `ck_signal_time`; the junction's tile comes from `ck_signal_grid`, searched by the
  streets tool so every head stands in its junction's tile.
- CELLS: the streamer's `cell_in` / `cell_out` signals only. Nothing in `city_stream.gd` or `bake_runtime.gd` changed.
- CROWD: `cc::Sim` (old core) fed by `CityCrowd::load_streets`: the tool's pavement stretches cut into 8 m pieces
  (the core spawns and plans by piece), each with its own measured half width, crossings whole.

## Traps, each paid for
- A fixed lattice for the signal clock put heads of one junction on two clocks (junctions at x = 250, 500, -951).
- The old core starved a car going straight at a green behind oncoming left-turners, and a car standing with its nose
  ON its line never let anybody through. Both fixed in `can_enter`; the test is sensitive to signal offsets.
- A parking car "avoided" the car in the next stall and never entered its own. A parking car must steer at the lane
  change rate or it stops with the sideways move unfinished.
- The car models do not mark their lamp texels: lamps cannot be lit from the car's own shader.
- `vehicles/*` was excluded from the phone export: the car models were not in the app.
- The first run after installing the app can have one slow frame (the engine prepares the car shaders): not solved.
- The crowd core was written for pavements 2-6 m wide; this map's are 1.4-1.6 m. Parties must go single file, waiting
  people must queue, and the old "walk through after 1.5 s" must not be the answer.
- `new cc::Sim()` for every test run: the old `reset()` kept party numbers and slot contents, so one seed gave two runs.
- Its own audit measures followers against a stale centre line: use `CityCrowd::off_walk()` (true distance to any piece).

## The phone (Redmi, shared with other sessions)
`bash tools/city/rig/phone_rig.sh export | install | run NAME args` (`PUSH=0` to keep results local until the end).
Before a run: `adb shell pidof com.yasin.citykit.rig` must be empty; tell the other session by SendMessage; when done
put ITS app back with `adb install -r` and send "phone free". One fresh run after an install proves less than two runs.
Measure with a no-traffic run of the SAME app in the SAME session. Numbers of 19 Nov: doc section 18.

- Cyclists and the route finder (doc section 34), paid for: (1) ANOTHER SESSION'S `git pull --autostash` IN THIS
  FOLDER took the uncommitted work into a stash and a hung git held a file for an hour (it ran as admin: only Yasin
  could end it). Push a backup branch of uncommitted work before long runs (a temporary GIT_INDEX_FILE + commit-tree +
  push to claude/wip-*), and tell other sessions to commit from their own worktree. (2) A slow road user in the core
  changes who waits where: it brought out a left-turner starved for five greens and a parked car the core was never
  shown; run all 12 core runs, with and without (`--bikes=0`), and trace the one id the failure names. (3) A car may
  not overtake anything inside its lane up to a stop line: side by side at the line, its nose sits in a turning path.
- Throwing a body (doc section 36), paid for: never push ONE part with the whole body's momentum (it flies like a kite):
  CityPed::launch starts every part at one speed. The body's ground is the world's only: a ray that can hit a car or a
  bicycle puts the ground above the legs and the solver shoots the body 20 m up. Film it (`--write-movie`) before
  saying a crash looks right: the numbers said "thrown, got up" while he flew.

- Where people go (30 Nov, `reports/CROWD BEHAVIOUR.md`): `Config::local` (switch `--localpeds` / crowd meta
  `local_peds`, off by default) = street life: locals with a home ground, errands near by, wandering, lingering; a few
  far walkers with their own route preference; gap 0.30 m + 1.1 s of pace; lanes on wide pavements. Bench:
  `bash native/tests/run_crowd_lines.sh` (files, overlaps, lingering, both ways, step cost; `--pics=DIR` +
  `tools/city/traffic/crowd_lines_pics.py`). Paid for: (1) the centre's and promenade's pavements are 4-6 m wide but
  everybody walked two files 0.42 m off the middle (`file_off`): the lines were there, not only in the goals.
  (2) One 8-minute run is noise: judge a change on eight seeds. (3) A row used again keeps fields `new_row` does not
  set (`left_far`): a reset crowd ran differently on the same seed; find it by stepping a reused and a fresh `Crowd`
  side by side. (4) Somebody set down exactly on the screen's edge steps into view on his first step: keep a margin.
  (5) Phone runs read their args from `rig_args.txt` through rig.gd: a switch only the C++ reads from the command
  line never reaches the phone; set a meta from rig.gd.

- Ragdolls and touches (30 Nov, `reports/RAGDOLL STUDY.md`, switch `--activerag` / crowd meta `active_rag`, off by
  default): `ped_react.h` (grades by one impulse), `city_react.*` (the balancing body on the NEW skeleton, legs solved,
  the study's joint limits; ReactMod; ReactMove), `city_crowd_react.cpp`; test `tests/people/test_ragdoll.gd` (`--trace`,
  `--only=`, `--shots=DIR` + `tests/people/ragdoll_sheets.py`). Paid for: (1) `pb::Person` in world coordinates loses
  float precision hundreds of metres out (8 position steps a frame): it fell from STANDING STILL at z = -670 and stood at
  the origin; run it in a local frame (the old CityPed still does not). (2) Read a take-over's heading from the pose,
  not the body's last state. (3) Build it from the skeleton it draws (the mixamo Hips bone is 8.5 cm over the hip joints:
  the body sank and leaned). (4) Never hand a standing-balance body a walker's walking speed. (5) Measure planted feet
  on the DRAWN bones. (6) In a picture run the player's camera is current: keep your own and make it current each tick.
  (7) A replay of one take-over in the console (dump with env REACT_DUMP=1) settles a balance question in seconds.

- Play test R11, package E (30 Nov, `reports/PLAYTEST_E.md`; tests `tests/traffic/test_road_works.gd`,
  `test_brake_lamps.gd`, `test_run_over.gd`, `test_people_hits.gd`). Paid for: (1) the core's honk events were made
  and thrown away (`sim->events.clear()`): nothing sounded; an event the game should hear must be handed over by
  the step (as `honks_shared`). (2) A driver may only pass a blocker if he decided on the way up to it; one who stopped
  close behind it could never pull out (0.35 m sideways a metre). Stop him where he still can, and on the way round
  let him creep past the corner (the veto keeps the bodies apart). (3) Nose to nose with an oncoming car that stopped
  for him, a passer that gave up his pass line stood for good: once beside the blocker he keeps it. (4) "In view" is
  the camera's cone from `set_view`: every rule that takes a car away must ask it (the far ring took cars at 220-300 m
  in view). (5) The lamp glows were never on the model's lamps (made-up box places): `tools/city/traffic/make_lamps.gd`
  finds them on the mesh by the texture's colour and writes `native/src/veh_lamps.h`. A dark red lens is red too; a red
  stripe across the car is not a lamp. (6) The move veto is what made the player un-hittable; the crowd's far people
  have no body to take a blow, so the veto stays for them. A box id can be negative (the player is -3): never use a
  negative id as "empty". (7) Test runs that move the player with `stand_at` while his body is still down leave the
  drivers' box for him behind: wait until `road_stats().player_box` is where he stands. (8) In the cloud the game's
  player is on the traversal body only after `bash tools/traversal/sync_to_game.sh` and an import.
