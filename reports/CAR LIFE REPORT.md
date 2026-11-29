# Car life: in-car, phone and hijack animations (28-29 Nov 2026)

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
| Tests | lab `tests/test_car_life.gd` (16 flows), game `tests/game/test_car_life.gd` (11 flows and the fit in 17 cars) |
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
| The passenger's door, in and out (the take mirrored) | PASS | not run in the game (the HUD has no passenger entry) |
| Seated idle, both hands on the rim, steering as a continuous turn of the rim from the input | PASS (palms within 1 mm of the rim) | PASS (A / D keys reach his hands) |
| Looking back over the right shoulder while reversing | PASS | PASS (S held at a standstill) |
| Bracing and the crash hit | PASS | crash PASS (CityCar::hit over 4 m/s); brace NOT wired in the game |
| The phone at the wheel (texting, a call; hands off the wheel) | PASS | PASS (the game's phone) |
| Out calmly, in a hurry, diving out of a moving car | PASS | PASS (by the car's speed: <0.8, <2.5, faster) |
| Hotwiring a parked car | PASS | PASS (a parked car taken) |
| An elbow through the window of a locked car | PASS | PASS (one parked car in three locked) |
| Hijack (a): dragged out, falls, gets up, runs; fighting back; the passenger cowers, gets out, runs | PASS | PASS (CityCar::hijack, the HUD's TAKE CAR calls it) |
| Hijack (b): at gunpoint with TravHold's pistol hold, hands up, out by himself, backs off, runs; the passenger the same | PASS | PASS |
| NPC drivers idle and on the phone at the wheel | PASS (lab cars) | wired for the 4 nearest moving cars; NOT run (needs the baked city's traffic) |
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

## Not done

- The bonnet slide (no clip anywhere, as before).
- Brace is not called in the game (nothing predicts an impact); the crash hit is.
- A broken window does not look broken (the glass has no broken look); its sound plays and the car unlocks.
- The hijack's driver and passenger run off and are put away 8 s later; they are not handed to the crowd's brain.
- The NPC drivers in traffic have not been seen in the city; they follow the row's drawn pose, which is set every
  drawn frame while the body runs at the physics tick (a small lag is possible).
- The HUD has no way to take the passenger's seat.
- The game test aborts AFTER it prints its result, at quit: a static font cache in `native/src/ui_plate.cpp` (not part
  of this work) is destroyed after the engine. Not changed here.
- Android and Windows builds, the export, the phone run.

## What needs Yasin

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
