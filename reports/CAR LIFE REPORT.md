# Car life: in-car, phone and hijack animations (28-29 Nov 2026; follow-ups 29 Nov)

Branch `claude/charming-cannon-p04l82` (cut from `claude/night-28nov`; nothing merged anywhere). A cloud session:
code, data and headless tests only; no phone run, no Windows or Android build.

## What exists now

| Part | Where |
|---|---|
| Car marks per car id (seat hips, seat top, floor, roof lining, wheel and rim, both doors, handle, window, standing spot), derived from each model's mesh with rays | `tools/vehicles_doors/car_marks.gd` -> `vehicles/car_marks.json` |
| 20 new animations (his own Mixamo takes, Kimodo takes on his skeleton, mirrors) | `traversal_lab/traversal/character/clips/CL_*.res`, `library.res`; credits: `reports/CAR CLIP CREDITS.md` |
| Bake and checks of the takes | `traversal_lab/tools/build_clips_car.gd`, `tools/limit_clips_car.gd`, `tests/test_car_clips.gd` |
| The car moves in C++: TravCar (all flows) and TravSeatFit (fits the seated pose to each car) | `native/traversal/src/trav_car.*` |
| The game: CityCar's new-character path (DR_TRAV_*), the hijack's NPC driver and passenger, NPC drivers in traffic, CityPlayer's car riding | `native/src/city_car_door.cpp`, `city_car.*`, `city_player.*`, `city_hud.cpp`, `city_traffic*.{h,cpp}`, `city_traffic_drivers.cpp` |
| Tests | lab `tests/test_car_life.gd` (16 flows), game `tests/game/test_car_life.gd` (14 flows and the fit in 17 cars), traffic `tests/traffic/test_wheel_men.gd` (the drivers on the baked streets) |
| Pictures | `traversal_lab/review/car_life/` (the game, real cars), `traversal_lab/review/car_life_lab/` (the lab) |

## Each clip, its source and licence

See `reports/CAR CLIP CREDITS.md` (one row per clip with the exact Kimodo sentence and seed). In short: his own Mixamo
takes from the Drive folder `player_v4` (Adobe's Mixamo terms: royalty-free in a commercial game, raw files not
redistributed); X Bot Mixamo takes (none kept in the end); Kimodo on Replicate (code Apache-2.0, model under the
NVIDIA Open Model licence: the licence text itself has NOT been read, Yasin to confirm before release). No CMU or
Bandai-Namco data (Bandai-Namco's set is non-commercial).

## Wired in, and how it was proven

| Flow | Lab test | Game test |
|---|---|---|
| Walk to the driver's door, open, get in, close; seated on the seat mark | PASS | PASS (real car) |
| The passenger's door, in and out (the take mirrored) | PASS | PASS: GET IN from the car's right goes in by the passenger's door and shuffles across to the wheel (29 Nov) |
| Seated idle, both hands on the rim, steering as a continuous turn of the rim from the input | PASS (palms within 1 mm of the rim) | PASS (A / D keys reach his hands) |
| Looking back over the right shoulder while reversing | PASS | PASS (S held at a standstill) |
| Bracing and the crash hit | PASS | PASS: driven at a wall at 10 m/s he braces 0.48 s before the hit (29 Nov) |
| The phone at the wheel (texting, a call; hands off the wheel) | PASS | PASS (the game's phone) |
| Out calmly, in a hurry, diving out of a moving car | PASS | PASS (by the car's speed: <0.8, <2.5, faster) |
| Hotwiring a parked car | PASS | PASS (a parked car taken) |
| An elbow through the window of a locked car | PASS | PASS (one parked car in three locked); the window drawn broken (29 Nov) |
| Hijack (a): dragged out, falls, gets up, runs; fighting back; the passenger cowers, gets out, runs | PASS | PASS (CityCar::hijack, the HUD's TAKE CAR calls it); then both join the crowd (29 Nov) |
| Hijack (b): at gunpoint with TravHold's pistol hold, hands up, out by himself, backs off, runs; the passenger the same | PASS | PASS |
| NPC drivers idle and on the phone at the wheel | PASS (lab cars) | PASS on the baked streets (29 Nov): seated, hips 8 mm off the seat on average; but NOT SEEN through the opaque glass |
| People standing on the phone | PASS (the body's own phone hold) | already in the game since 28 Nov (the crowd's new bodies) |
| He fits in every car (head under the lining, feet on the floor) | PASS (the Stern G) | PASS in all 17 cars with cut doors |

The player's existing moves are untouched: `tools/traversal/parity.sh` PARITY RESULT PASS, and the four runs' output
files are byte for byte the same as before this work (C++ and scripts); every stage test, C++ and scripts, RESULT
PASS; the locked audit fails the same 26 of 114 lines as before. (Parity and the suite were run after the library and
the character's act table changed; TravCar and TravSeatFit are not made in any of those runs.)

## What each check cannot see

- The joint-limit check reads joint angles only: it cannot see a hand through a seat, a foot through a door, or a
  pose that is inside the limits and still looks wrong.
- The flow tests check order, places and timing; they cannot see how a move looks. Only small frames were looked at.
- The fit check measures the head against one roof point over the seat, and the feet against the floor height; it
  cannot see a knee through the dashboard or an elbow through the door.
- The hijacks' contact (his hands on the driver) is lined up by time only: no hand is held on the other person.
- The game tests run on a bare floor with cars set down by the test, not in the baked city with its traffic.

## 29 Nov follow-ups (Yasin: "Fix all of these too, autonomously")

| What was not done | What was done | Proven by | What the check cannot see |
|---|---|---|---|
| No way in by the passenger's side from the game's controls | `CityCar::enter` takes the nearer front door: from the car's right half he goes in by the passenger's door (a locked one: its own window; a parked one: hotwired after), then TravCar's new "shuffle" moves him across to the driver's seat over 1.3 s (hips lifted 5 cm over the middle; no take of it exists; mine, NOT in the study) | game flow 5b: the passenger's door opens to 0.71, he crosses, hips 0.000 m off the driver's seat mark, the door shut | how the shuffle looks (a seated hold moved, not a take) |
| Brace never called in the game | `CityCar::brace_ahead`: over 6 m/s, three rays from the car's front along its path, 0.7 s of travel ahead; something solid facing it braces him; asked again while braced, the pose is held (TravCar) | game flow 3b: no brace with nothing ahead; at a wall at 10 m/s he braces at 0.95 s, the hit comes 0.48 s later | a swerve past something for a moment still braces him; only things with collision are seen (traffic cars have it, layer 16) |
| A broken window did not look broken | `vehicles/car_marks.json` gains each door's window box (`glass_l`, `glass_r`, from the door mesh and the car's own glass mask); `car_paint.gdshader` GLASS_OUT (an `#ifdef`, off for every car) cuts the window out but for a jagged fringe of crazed shards; only the broken door's own material is switched to it | game flow 9: one door on GLASS_OUT with its box; picture `09_broken_window_close.png` (him seen at the wheel through the hole) | the fringe is thin; no glass falls; the passenger's side was not pictured |
| The hijack's people vanished 8 s after running | `CityCrowd::adopt_robbed`: each becomes a walker of the crowd in the robbed driver's role (runs on 22 m away from the player, calls, the law hears of it; then lives as the crowd does), his TravCar body put away. Done where the change of body cannot be seen: out of the camera's view or past 22 m, 6 s after getting out at the latest | game flow 11b: both handed over, the crowd's `hijacked_joined` 2 | at the 6 s limit the change of body can be seen |
| The traffic's drivers never run in the city | `tests/traffic/test_wheel_men.gd` on the baked streets (`streets.bin`): it found the driver trailing his car by a tick's travel (0.38 m on average when drawn faster than the ticks) and a new driver shown for a frame where the slot's last car was (430 m off). Fixed: carried with the seat every drawn frame; shown once a tick has seated him | now every driver seated (7840 looks), hips 0.008 m off on average, 0.023 m at worst; 2 to 4 of 10 on the phone | **they cannot be seen**: the traffic's glass is opaque (picture `13_traffic_drivers.png`) |

## The new cars merged (29 Nov)

Yasin: "yes merge it, but dont make the traffic see thru just yet". The branch `ccr-744faae9-jbjc01` (crash parts:
bonnet, boot lid, bumpers, front doors; see-through windows on the car he drives and the CityCars beside it; the whole
fleet re-cut) is merged. The broken window now uses its glass surface (no shader variant); the car marks were measured
again (the same but for the cars' length); a loose door swings while the new character drives; a torn-off door leaves a
locked car open on that side. Game test_car_life and the branch's car tests PASS; the pictures in
`traversal_lab/review/car_life/` are made again on the new cars. The traffic's glass is still opaque, as he asked.

## Not done

- **The traffic's drivers are invisible** behind the opaque glass (Yasin's rule of 27 Nov: "keep opaque glass
  everywhere"). Not changed without him: either the near traffic cars get see-through tinted glass, or the drivers are
  turned off (`CityTraffic.set_wheel_men(false)`) to save four bodies.
- The bonnet slide (no clip anywhere, as before).
- The game tests that draw a plate crash AFTER they print their result, at quit: static caches in
  `native/src/ui_plate.cpp` (fonts; gdb shows the StyleBox map too) are destroyed after the engine. Not part of this
  work; not changed here.
- `tests/game/test_trav_drive.gd` cannot run in this repository: it starts a whole new game with the city streamer,
  which this repo does not make (the game's baked world). Its start check fails here, as it did before this work.
- Android and Windows builds, the export, the phone run.

## What needs Yasin

- A decision: the traffic's drivers behind opaque glass (see "Not done", first line).
- A look at the four new things in play: the shuffle across the seats, the brace before a wall, the broken window
  (`09_broken_window_close.png`), a hijack's people running off into the crowd.
- The numbers marked mine in the follow-ups: the shuffle's 1.3 s and 5 cm, the brace's 6 m/s and 0.7 s, the shard
  fringe, the crowd handover's 22 m and 6 s.
- A look before anything is locked: every new take (they were seen only in small frames), and the pictures in
  `traversal_lab/review/car_life/`. The weakest takes: the hijacker's pull (the reach and pull read, the drag does
  not), the victim's take starts standing rather than seated.
- The Stern E, Taxi and Police E: his fists sit just over the dashboard; their wheel mark (found at 0.39 m over the
  hips) is most likely the instrument hood, not the rim.
- The Sakura: to keep his head under its lining he leans back 31 + 13 degrees and his palms stay 8 cm off the rim
  (its cabin is too low for a 1.80 m man at its seat height).
- Every number marked NOT in the study (timings, the 6 cm sink, the split of the look back, the speeds that choose
  calm / hurry / dive, the share of locked cars, passengers and drivers on the phone).
- The Kimodo licence text, before release.
- Downloads only he can do: none were needed. Mixamo's live catalogue could not be searched from the cloud, so it is
  not known whether it has seated driving, hands-up or pulled-out takes for his character; if he wants to try better
  takes than Kimodo's for the pull, the drag and the seated hands up, that search is on his PC.
