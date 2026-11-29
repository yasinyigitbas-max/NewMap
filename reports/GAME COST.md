# Game cost: where the frame goes, the drive's 11 ms, and two fixes (29 Nov 2026)

Branch `claude/drive-cost`, from `claude/night-28nov` at 4373ca119. Asked: why the Redmi's drive got slower between
run E (eafcc42e3) and run I3 (4373ca119); widened by Yasin ("not only that 11 ms, EVERYTHING IN THE GAME"): every
phase, every system, the share no timer covers, fixes with before/after numbers.

**Measured on a cloud PC (4 vCPU x86, Linux), headless, stock Godot 4.7.2. Nothing here was measured on the phone.**
Read "What this cannot see" before quoting a number. The night session merges this branch and measures it on the
Redmi.

## In short

1. **The rig's "process" and "physics" numbers are the worst frame of each second, not an average.** Godot 4.7.2's
   `main.cpp` keeps `process_max` / `physics_process_max` (the longest process step, with the render sync, and the
   longest single physics step) and publishes them once a second as `Performance.TIME_PROCESS` / `TIME_PHYSICS_PROCESS`.
   The autoplay averages those per-second worst frames. That is why "process 39.2" could exceed I3's 23 ms mean frame.
   So the drive's "+11 ms process, +11 ms physics" was mostly **spikes**: frames over 50 ms went 1 -> 18. It was not a
   steady 11 ms on every frame.
2. **Bisect (PC bench):** the drive's slow frames came in with the cheaper-bodies merge (4907deb9, npccost6) and grew
   at the parks merge (dfddb9c5). The car animations add a little.
3. **Fix 1, the spikes (commit drive-cost 4):** the old figure under a new body was held by switching its
   AnimationPlayer to MANUAL and back. In Godot 4.7.2 that switch clears the player's caches, and the next advance
   rebuilt them over every clip of the figure: **5-8 ms a figure on the PC**, at every hand-over. Driving hands people
   over all the time. Now it is held by its processing, and the caches stay. Movement identical (pose hash).
   Drive: frames over 8 ms **71.7 -> 12.7** (run E's code: 13), p95 9.0 -> 5.3 ms. Walk 28 -> 9, to_car 53 -> 16.
4. **Fix 2, getting in and out (commit drive-cost 5):** TravCar loaded each take's ClipData and copied its arrays three
   times a tick while he got in or out: 1.2 ms a tick on the PC (the Redmi's I3: trav_body 6.5 ms a frame in to_car,
   6.1 in stop). Now read once. Movement identical (pose hash). TravCar's move: to_car **1.25 -> 0.05 ms**, stop
   **0.95 -> 0.05 ms**.
5. **The autoplay measured itself while driving (commit drive-cost 2).** Since 3752685d its `_people()` swept the whole
   scene three times, in script, twice a second, in the drive phase too. Run E's drive had no sampling at all. The
   drive phase now takes only the counts.
6. **The crowd is about three quarters of the PC frame.** With no crowd: walk 0.96 ms against 4.04, drive 1.27
   against 3.15. Of what remains, the full bodies count most: 4 instead of 8 gives walk 2.53 ms. These are Yasin's
   numbers to choose; nothing here changed them.
7. **What no timer covers is 1.4-2.0 ms a frame on the PC (40-67 %).** That is the engine's own work: the
   AnimationTrees, skeleton updates, the Jolt step and the scene's notifications. About 0.6 ms of it is there with no
   crowd at all.

## The phone runs, read again

| run | commit | drove? | drive median | over 33 / over 50 ms | process / physics (per-second worst) |
|---|---|---|---:|---:|---:|
| E | eafcc42e3 | 566 m | 19.9 | 38 / 1 | 28.0 / 15.4 |
| H | 49b2f3db2 | **no** (GET IN failed, 0 m) | 19.0 | 57 / 1 | 21.6 / 24.0 |
| I | 5923b151a | **no** | 18.9 | 55 / 1 | 25.3 / 17.5 |
| I2 | 5923b151a | **no** | 18.7 | 54 / 2 | 26.1 / 19.6 |
| I3 | 5923b151a + autoplay (4373ca119) | 573 m | 22.9 | 78 / 18 | 39.2 / 26.2 |

- H, I and I2 never drove: their "drive" lines are him standing beside the car on foot. I3 is the only real drive
  since the car-life merge. So "today's features made driving 3 ms worse" rests on one run, E against I3.
- H, I and I2's "drive" phases had the autoplay's twice-a-second sweeps running (since 3752685d), with 1-2 frames
  over 50 ms. So the sweeps alone are not I3's 18. Driving itself, with the new code, is.
- Run E's results file (`E_auto.txt`) is not in git on any branch, so E's per-system drive line could not be read
  here. The numbers above for E are the ones in the task.

## The bench

`tests/game/bench_drive_cost.gd` (headless; options in its header):

    godot --headless --fixed-fps 60 --path . -s res://tests/game/bench_drive_cost.gd -- [--nomid] [--nearmax=N]
          [--traffic=N] [--wheelmen] [--nopeople] [--oldspawn] [--trav-full-pose] [--sample] [--hash] [--slow=8]

The scene is the real streets (`city_kit/traffic/streets.bin`) over a flat floor. The crowd is set as the rig's
`--olddefaults` (200 people, density 1, near_max 8), with 40 cars of traffic (no parked cars: they need the
streamer's cells), the new character and a Stern G. It runs the autoplay's phases: settle 10 s, walk 15 s (W), to_car
(put beside the car, CityCar.enter until seated), drive 20 s (W), stop (S, leave, on foot).

Per phase it prints wall ms a frame (all the work of a frame; no drawing headless), median, p95, worst, frames over
8 ms, every timer a frame and in the slow frames alone, and the crowd's counters. `--hash` prints a hash of his body,
every bone's finished pose and the car every 30 ticks: the proof that a change left his movement as it was.

It ran in a small project of symlinks (only what the car, player, crowd and traffic load; Jolt; the
`physics_engine.android` line made the default). The bisect ran the same bench, copied into a sparse worktree of each
commit, built there.

The PC is about 6-7 times faster than the Redmi on these frames (bench walk 3.9 ms, Redmi walk mean 20.5 ms). One
bench run is noisy: frames over 8 ms vary by up to 2x between runs. Every number below is a mean of 2-3 runs.

## Bisect of the drive (first-parent steps of the night branch, PC bench, W held 20 s)

| commit | what | drove | drive wall ms | median | frames over 8 ms (each run) |
|---|---|---:|---:|---:|---|
| eafcc42e3 | run E | 171 m | 3.85, 3.97 | 3.6-3.7 | 13, 13 |
| 3752685d0 | crowd and traffic round the player | 519-526 m | 3.71, 3.18 | 2.9-3.3 | 18, 8 |
| 4669137a1 | the car animations (TravCar) | 568-573 m | 4.01, 3.47 | 3.0-3.7 | 25, 20 |
| a77edcbe3 | the doors of all 17 cars | 112-573 m | 3.79, 3.30 | 3.0-3.7 | 21, 10 |
| 80759843d | car life follow-ups (brace, drivers, hijack hand-over) | 573 m | 3.52, 3.55 | 3.1 | 11, 29 |
| 4907deb99 | **the cheaper NPC bodies (npccost1-6)** | 559-573 m | 3.19, 2.91 | 2.5-2.7 | **51**, 18 |
| dfddb9c57 | **people in parks** | 573 m | 3.69, 3.75 | 3.0-3.1 | **80, 82** |
| 5923b151a | the middle tier and cards (run I's code) | 573 m | 3.21, 3.00 | 2.5-2.7 | 48, 41 |
| HEAD (+ timers) | | 573 m | 3.28-3.43 | 2.6-2.8 | 56, 65, 66 |

- The mean frame got cheaper over the day: the cheaper bodies took the median from 3.0-3.7 ms to 2.5-2.7 ms. The slow
  frames came in at the same step, with npccost6's hold of the old figures (fix 1 below), and grew at the parks merge:
  more people are standing or sitting near the road, so more hand-overs.
- Run E's car drove 171 m in the bench, not 566 m as on the phone; later commits drove 519-573 m. Most likely the car met E's
  traffic (its spawn ring was the old one) and was slowed; not traced. With so much less road, fewer people pass, so E's bench drive is lighter than
  its phone drive was.
- The slow frames' timers before the fix pointed at `crowd_phys` (3.5-4.0 ms in each slow frame). Inside it the new
  marks split it down to `trav_old_pause` (2.5 ms) and in it the player's `advance()` (2.6 ms; 5-8 ms each call).

## Fix 1: the old figure's hold kept its caches (commit drive-cost 4)

npccost6 (merged in 4907deb9) pauses the old CityPed's AnimationPlayer while a new body walks for him. It switched the
player's `callback_mode_process` to MANUAL and back. In Godot 4.7.2,
`AnimationMixer::set_callback_mode_process` calls `set_active(false)` and `set_active(true)`, and `set_active(false)`
calls `_clear_caches()` (scene/animation/animation_mixer.cpp). So the first `advance()` after every hold rebuilt the
track caches over every animation of the figure's libraries (its own, ual/, step/, mx/): 5-8 ms a call on the PC, 39
calls in one 20 s drive.

Now `CityPed::set_anim_held` turns the player's internal processing off and on; its mode and caches stay.
`play()`/`seek()`/`pause()` act at once in both ways. A clip CityPed starts while the player is held is held again in
the same call (CityPed's own calls are the only ones on that player). Let go, processing is on exactly while a clip
plays, as the mode switch gave it.

Proof of the same movement: `tests/people/bench_trav_cost.gd --near=18 --secs=40 --hash --acts`. All 40 hash lines
(every body's place and every bone's finished pose, once a second) were identical before and after, with 17 acts and
the pose copy on 1.56 bodies a frame.

## Fix 2: getting in and out reads its takes once (commit drive-cost 5)

`TravCar::_along`, `_dir` and `_turn` loaded the take's ClipData (`ResourceLoader::load`) and copied its `hips` / `yaw`
arrays on every call, three calls a tick: 0.4 ms each on the PC. Now `TravCar::_nums` reads them once per clip and
keeps them. They are the same arrays that ResourceLoader's cache gave each time.

Proof: `bench_drive_cost.gd --nopeople --traffic=0 --hash`. All 129 hash lines were identical before and after (settle,
walk, to_car, drive, stop). Study: "Vehicle entry is a chain of named tasks (go to door, align, open door, enter seat,
close door) with clip sets per vehicle layout". The chain and its takes are as they were.

## Every phase, every system: before and after (PC bench, ms a frame, mean of 3 runs)

A = HEAD with the timers (a13b11a0c); B = + fix 1 (f44bc3f70); C = + fix 2 (c833651a5). Top-level marks are in plain
type; the indented ones are parts of one above (perf_marks.h lists which). "Untimed" is wall minus the top-level marks:
the engine's own work, plus the bench's own script (small). Only marks of 0.01 ms or more are listed.

### settle

| | A (HEAD + timers) | B (+ fix 4: old figure's cache) | C (+ fix 5: ClipData once) |
|---|---:|---:|---:|
| **wall ms a frame** | 4.84 | 4.56 | 4.71 |
| **p95 ms** | 10.60 | 8.57 | 8.15 |
| **frames over 8 ms** | 33.7 | 30.7 | 29.3 |
| **timed (top-level marks)** | 2.85 | 2.70 | 2.76 |
| **untimed (engine: trees, skeletons, Jolt, scene)** | 1.99 | 1.86 | 1.95 |
| trav_body | 0.642 | 0.597 | 0.622 |
| trav_mods | 0.358 | 0.330 | 0.347 |
| trav_char | 0.304 | 0.290 | 0.299 |
| trav_hold | 0.081 | 0.074 | 0.076 |
| trav_interact | 0.020 | 0.018 | 0.019 |
| trav_traverse | 0.015 | 0.013 | 0.014 |
| crowd_phys | 1.027 | 1.028 | 1.021 |
| crowd | 0.153 | 0.122 | 0.128 |
| traffic | 0.070 | 0.062 | 0.058 |
| car | 0.032 | 0.030 | 0.031 |
| car_forces | 0.038 | 0.035 | 0.037 |
| player | 0.013 | 0.012 | 0.013 |
| player_phys | 0.025 | 0.023 | 0.026 |
| engine | 0.023 | 0.021 | 0.025 |
| ambience | 0.036 | 0.037 | 0.036 |
| &nbsp;&nbsp;crowd_trav | 1.020 | 1.022 | 1.014 |
| &nbsp;&nbsp;ct_loop | 0.161 | 0.139 | 0.139 |
| &nbsp;&nbsp;ct_make | 0.924 | 0.944 | 0.936 |
| &nbsp;&nbsp;crowd_brain | 0.019 | 0.018 | 0.019 |
| &nbsp;&nbsp;crowd_near | 0.079 | 0.052 | 0.055 |
| &nbsp;&nbsp;crowd_draw | 0.043 | 0.040 | 0.041 |
| &nbsp;&nbsp;crowd_mid | 0.012 | 0.011 | 0.011 |
| &nbsp;&nbsp;tb_ground | 0.213 | 0.200 | 0.207 |
| &nbsp;&nbsp;tb_stairs | 0.108 | 0.100 | 0.104 |
| &nbsp;&nbsp;tb_move | 0.034 | 0.032 | 0.034 |
| &nbsp;&nbsp;tb_sample | 0.017 | 0.015 | 0.015 |
| &nbsp;&nbsp;tb_squeeze | 0.010 | 0.009 | 0.010 |

### walk

| | A (HEAD + timers) | B (+ fix 4: old figure's cache) | C (+ fix 5: ClipData once) |
|---|---:|---:|---:|
| **wall ms a frame** | 4.14 | 3.74 | 3.87 |
| **p95 ms** | 6.62 | 5.17 | 5.42 |
| **frames over 8 ms** | 28.3 | 8.7 | 9.7 |
| **timed (top-level marks)** | 2.04 | 1.86 | 1.90 |
| **untimed (engine: trees, skeletons, Jolt, scene)** | 2.10 | 1.88 | 1.96 |
| trav_body | 0.676 | 0.642 | 0.652 |
| trav_mods | 0.424 | 0.399 | 0.408 |
| trav_char | 0.260 | 0.230 | 0.241 |
| trav_hold | 0.047 | 0.044 | 0.045 |
| trav_interact | 0.019 | 0.018 | 0.018 |
| trav_traverse | 0.033 | 0.030 | 0.032 |
| crowd_phys | 0.176 | 0.144 | 0.145 |
| crowd | 0.150 | 0.120 | 0.125 |
| traffic | 0.071 | 0.068 | 0.067 |
| car | 0.031 | 0.027 | 0.028 |
| car_forces | 0.038 | 0.036 | 0.036 |
| player | 0.014 | 0.013 | 0.013 |
| player_phys | 0.025 | 0.023 | 0.024 |
| ped_phys | 0.023 | 0.022 | 0.022 |
| engine | 0.021 | 0.020 | 0.020 |
| ambience | 0.019 | 0.016 | 0.018 |
| &nbsp;&nbsp;crowd_trav | 0.170 | 0.139 | 0.140 |
| &nbsp;&nbsp;ct_loop | 0.167 | 0.136 | 0.137 |
| &nbsp;&nbsp;ct_make | 0.047 | 0.049 | 0.048 |
| &nbsp;&nbsp;crowd_brain | 0.024 | 0.018 | 0.019 |
| &nbsp;&nbsp;crowd_near | 0.072 | 0.052 | 0.055 |
| &nbsp;&nbsp;crowd_draw | 0.042 | 0.039 | 0.040 |
| &nbsp;&nbsp;crowd_mid | 0.011 | 0.010 | 0.011 |
| &nbsp;&nbsp;tb_ground | 0.217 | 0.210 | 0.209 |
| &nbsp;&nbsp;tb_stairs | 0.113 | 0.107 | 0.110 |
| &nbsp;&nbsp;tb_move | 0.037 | 0.033 | 0.034 |
| &nbsp;&nbsp;tb_sample | 0.017 | 0.015 | 0.016 |

### to_car

| | A (HEAD + timers) | B (+ fix 4: old figure's cache) | C (+ fix 5: ClipData once) |
|---|---:|---:|---:|
| **wall ms a frame** | 5.79 | 5.18 | 3.92 |
| **p95 ms** | 9.28 | 7.43 | 5.61 |
| **frames over 8 ms** | 52.7 | 15.7 | 4.3 |
| **timed (top-level marks)** | 3.51 | 3.16 | 1.92 |
| **untimed (engine: trees, skeletons, Jolt, scene)** | 2.28 | 2.01 | 2.00 |
| trav_body | 2.050 | 1.893 | 0.690 |
| trav_mods | 0.489 | 0.451 | 0.440 |
| trav_char | 0.335 | 0.286 | 0.272 |
| trav_hold | 0.056 | 0.051 | 0.049 |
| trav_interact | 0.020 | 0.017 | 0.017 |
| crowd_phys | 0.110 | 0.083 | 0.082 |
| crowd | 0.167 | 0.135 | 0.130 |
| traffic | 0.088 | 0.074 | 0.074 |
| traffic_phys | 0.010 | 0.010 | 0.009 |
| car | 0.045 | 0.040 | 0.036 |
| car_forces | 0.039 | 0.036 | 0.036 |
| player | 0.015 | 0.014 | 0.014 |
| player_phys | 0.025 | 0.022 | 0.023 |
| engine | 0.022 | 0.019 | 0.019 |
| ambience | 0.021 | 0.018 | 0.017 |
| &nbsp;&nbsp;crowd_trav | 0.105 | 0.078 | 0.077 |
| &nbsp;&nbsp;ct_loop | 0.101 | 0.076 | 0.074 |
| &nbsp;&nbsp;crowd_brain | 0.022 | 0.020 | 0.020 |
| &nbsp;&nbsp;crowd_near | 0.085 | 0.061 | 0.057 |
| &nbsp;&nbsp;crowd_draw | 0.045 | 0.041 | 0.040 |
| &nbsp;&nbsp;crowd_mid | 0.012 | 0.012 | 0.011 |
| &nbsp;&nbsp;trav_car_step | 1.345 | 1.252 | 0.052 |
| &nbsp;&nbsp;tb_ground | 0.245 | 0.234 | 0.235 |
| &nbsp;&nbsp;tb_stairs | 0.120 | 0.106 | 0.107 |
| &nbsp;&nbsp;tb_move | 0.032 | 0.028 | 0.028 |
| &nbsp;&nbsp;tb_sample | 0.018 | 0.016 | 0.015 |

### drive

| | A (HEAD + timers) | B (+ fix 4: old figure's cache) | C (+ fix 5: ClipData once) |
|---|---:|---:|---:|
| **wall ms a frame** | 3.65 | 3.02 | 3.28 |
| **p95 ms** | 9.03 | 5.31 | 5.91 |
| **frames over 8 ms** | 71.7 | 12.7 | 21.3 |
| **timed (top-level marks)** | 1.51 | 1.20 | 1.30 |
| **untimed (engine: trees, skeletons, Jolt, scene)** | 2.15 | 1.82 | 1.98 |
| trav_body | 0.290 | 0.270 | 0.285 |
| trav_mods | 0.182 | 0.171 | 0.183 |
| trav_char | 0.165 | 0.145 | 0.160 |
| trav_hold | 0.026 | 0.024 | 0.038 |
| trav_seatfit | 0.013 | 0.012 | 0.013 |
| crowd_phys | 0.307 | 0.119 | 0.124 |
| crowd | 0.111 | 0.099 | 0.109 |
| traffic | 0.104 | 0.096 | 0.098 |
| traffic_phys | 0.012 | 0.010 | 0.011 |
| car | 0.093 | 0.081 | 0.087 |
| car_forces | 0.047 | 0.043 | 0.046 |
| player | 0.021 | 0.019 | 0.021 |
| player_phys | 0.022 | 0.020 | 0.021 |
| ped_phys | 0.046 | 0.033 | 0.040 |
| engine | 0.033 | 0.029 | 0.031 |
| ambience | 0.020 | 0.017 | 0.018 |
| &nbsp;&nbsp;crowd_trav | 0.304 | 0.116 | 0.121 |
| &nbsp;&nbsp;ct_loop | 0.301 | 0.113 | 0.117 |
| &nbsp;&nbsp;ct_make | 0.035 | 0.036 | 0.037 |
| &nbsp;&nbsp;crowd_brain | 0.021 | 0.018 | 0.021 |
| &nbsp;&nbsp;crowd_near | 0.036 | 0.032 | 0.035 |
| &nbsp;&nbsp;crowd_draw | 0.038 | 0.035 | 0.037 |
| &nbsp;&nbsp;trav_car_step | 0.030 | 0.027 | 0.029 |
| &nbsp;&nbsp;tb_ground | 0.085 | 0.083 | 0.088 |
| &nbsp;&nbsp;tb_stairs | 0.045 | 0.042 | 0.044 |
| &nbsp;&nbsp;tb_move | 0.012 | 0.011 | 0.011 |
| &nbsp;&nbsp;tb_sample | 0.011 | 0.009 | 0.010 |

### stop

| | A (HEAD + timers) | B (+ fix 4: old figure's cache) | C (+ fix 5: ClipData once) |
|---|---:|---:|---:|
| **wall ms a frame** | 3.02 | 2.88 | 2.08 |
| **p95 ms** | 4.53 | 4.19 | 3.46 |
| **frames over 8 ms** | 12.0 | 4.3 | 4.0 |
| **timed (top-level marks)** | 1.64 | 1.56 | 0.69 |
| **untimed (engine: trees, skeletons, Jolt, scene)** | 1.38 | 1.32 | 1.39 |
| trav_body | 1.037 | 1.009 | 0.103 |
| trav_mods | 0.071 | 0.070 | 0.068 |
| trav_char | 0.067 | 0.066 | 0.065 |
| trav_hold | 0.011 | 0.011 | 0.010 |
| crowd_phys | 0.095 | 0.059 | 0.062 |
| crowd | 0.080 | 0.077 | 0.081 |
| traffic | 0.064 | 0.066 | 0.074 |
| car | 0.070 | 0.065 | 0.069 |
| car_forces | 0.035 | 0.035 | 0.036 |
| player | 0.019 | 0.018 | 0.020 |
| player_phys | 0.020 | 0.020 | 0.021 |
| ped_phys | 0.010 | 0.004 | 0.010 |
| engine | 0.025 | 0.025 | 0.026 |
| ambience | 0.018 | 0.017 | 0.018 |
| &nbsp;&nbsp;crowd_trav | 0.093 | 0.058 | 0.061 |
| &nbsp;&nbsp;ct_loop | 0.090 | 0.055 | 0.057 |
| &nbsp;&nbsp;ct_make | 0.033 | 0.031 | 0.033 |
| &nbsp;&nbsp;crowd_brain | 0.018 | 0.017 | 0.017 |
| &nbsp;&nbsp;crowd_near | 0.012 | 0.012 | 0.012 |
| &nbsp;&nbsp;crowd_draw | 0.038 | 0.037 | 0.039 |
| &nbsp;&nbsp;trav_car_step | 0.981 | 0.952 | 0.046 |
| &nbsp;&nbsp;tb_move | 0.016 | 0.016 | 0.016 |

## The cheap switches (C's code, walk / drive / to_car: wall ms, p95 ms, frames over 8 ms; 2 runs each)

| switch | walk | drive | to_car |
|---|---|---|---|
| as the game (--olddefaults) | 4.04 / 5.95 / 12 | 3.15 / 5.46 / 14 | 3.87 / 5.56 / 5 |
| middle tier off (`mid_tier` false) | 3.77 / 5.21 / 14 | 3.58 / 6.33 / 28 | 3.83 / 5.38 / 6 |
| 4 full bodies (`--nearmax=4`) | **2.53** / 3.53 / 4 | 2.68 / 4.78 / 16 | 2.61 / 3.85 / 1 |
| `--oldspawn` (ring and doors as before 29 Nov) | 3.16 / 4.68 / 4 | 2.78 / 5.13 / 18 | 2.81 / 3.76 / 2 |
| traffic drivers on (`set_wheel_men`) | 3.73 / 5.29 / 9 | 3.16 / 5.53 / 20 | 4.08 / 5.79 / 4 |
| no traffic | 3.29 / 4.83 / 6 | 3.24 / 5.62 / 24 | 3.61 / 5.07 / 3 |
| no crowd at all | **0.96** / 1.34 / 0 | **1.27** / 1.77 / 0 | 0.93 / 1.26 / 0 |
| `--trav-full-pose` (npccost3 off) | 4.41 / 6.36 / 17 | 3.27 / 5.81 / 22 | 4.65 / 5.89 / 6 |

- The crowd is 75 % of the walking frame and 60 % of the driving frame here. The player alone, walking or seated, is
  under 1 ms. His seated body (trav_* while driving) is about 0.2 ms on the PC; it was not made cheaper here, as there
  was not enough in it to be worth a change to how he is run.
- The middle tier off makes driving worse, not better: more people come in as full bodies.
- The traffic's drivers (off in the game since b09131d2) cost nothing measurable here.
- Each full body costs about 0.4 ms a frame walking on the PC (8 -> 4 bodies: 1.5 ms).

## The next biggest costs, in order (PC bench, after both fixes)

1. **The crowd's full bodies' engine work** (untimed: their AnimationTrees and skeletons). It is the bulk of the
   1.4 ms untimed share that the crowd brings. `bench_trav_cost.gd --exp-nopose` measures it (reports/NPC BODY
   COST.md). On the phone, engine patch g already runs the skeleton stage on worker threads.
2. **trav_body + trav_mods + trav_char of the full bodies**: 1.3 ms a frame walking (0.65 + 0.41 + 0.24). The probes
   (tb_ground 0.2, tb_stairs 0.1) are the biggest parts of trav_body.
3. **Building a new body** (TravNpcCharacter's `_ready`): up to 30 ms each on the PC (`body_build_ms_worst`). It runs
   once per person at the start (settle: ct_make 0.94 ms a frame, worst frames 46-59 ms, physics worst step 100+ ms)
   and at most every 2 s in play. On the phone this is the likely cause of the settle and teleport worst frames
   (teleport worst frame: H 43 ms; after the 15:09 merges I 135, I2 77, I3 137 ms; the streamer's share 0.02 ms).
   It was not fixed here; it needs a look at what TravCharacter makes in `_ready`.
4. **ct_loop**, the leading of the bodies (0.14 ms walking, 0.12 driving), and the crowd's own step (crowd 0.13).
5. Everything else is under 0.1 ms a frame each on the PC: traffic 0.07-0.10, car 0.03-0.09, car_forces 0.04,
   engine sound 0.02-0.03, ambience 0.04, player 0.01-0.02.

## Settle and the teleport

Settle (the first 10 s of a new game) is the most expensive phase: 4.7 ms a frame and 29-34 frames over 8 ms on the
PC. The worst physics step of a second is 70-160 ms. That is the made-ahead bodies: the middle tier's "one body of each
person of the far table made ahead, one a tick". It is a choice made to keep those builds out of play, so it was left
as it is. Its size is item 3 above.

The phone's settle line (E: physics 126.7 ms with crowd 9.27 and game 9.10) has `game` (CityGame's frame: the menu
and the start) at 9-10 ms, which this bench does not run. The teleport worst frame needs the streamer and the baked
city; neither runs in the cloud (`map_dc/coronado/city_kit/runtime` is not in git).

## The GPU

Not measurable here: headless has no drawing, and the cloud has no phone GPU. From the phone runs: I3's drive drew
249 calls and 1331k triangles, against E's 247 and 1312k: about the same. The standing "drive" phases of H, I and I2
(206-210 calls, 900-925k) are not comparable: he was not driving through the city. What is drawn that cannot be seen
can only be found with the drawing census on the phone (`tools/city/rig`, census runs) or in frames. Not done here.

## What this cannot see (say so before trusting it)

- **No phone.** The fixes remove PC milliseconds, and the phone will gain a different amount. Fix 1 should be larger
  on the phone: the cache rebuild is pure CPU work over every clip of every library (the Redmi took about 6-7 times
  the PC's time for the same frames). That is an estimate, not a measurement.
- **A stock Godot 4.7.2, not Coronado's engine** (ed_all3 / all8: batched rays, the shadow interval, threaded
  skeletons). The AnimationMixer code cited is the stock 4.7.2 source; if Coronado's engine patches touched
  `animation_mixer.cpp`, fix 1's cause should be checked there (the patches known to this session, rays, the shadow
  interval, the light grid and threaded skeletons, are not about the mixer; their code was not read here).
- Physics (Jolt) ran on the main thread here; on the phone it has its own thread.
- **No city:** a flat floor under the real streets. No buildings, no streamer, no rooms, no parked cars, no breakables.
  The rooms, streamer, breakables, HUD, talk and game marks are zero or near zero here; on the phone they are not.
  The new marks (stream, damage, law, phone, shops, car_lights, ped_mods, ...) will show their phone cost in the next
  rig run.
- The autoplay's whole-scene sweeps cost 0.07 ms a frame in the bench's small scene; in the game they grow with the
  city's node count, which could not be measured here.
- **Nothing was looked at in frames.** Both fixes are proven by pose hashes (bit-identical) and the tests below, not
  by eye.
- Built for Linux only. The Windows dll and the Android library are the PC's to build (`native/build.sh`);
  nothing in the changes is Linux-only.

## Checks

- `tests/game/test_car_life.gd`: CARLIFE RESULT PASS
- `traversal_lab/tests/test_car_life.gd`: RESULT PASS (lab library built from native/traversal with fix 2)
- `tests/traffic/test_wheel_men.gd`: WHEELMEN RESULT PASS
- `native/tests/run_crowd_test.sh`: RESULT PASS
- `tests/people/test_crowd_tiers.gd`: RESULT PASS (0)
- `tests/people/test_trav_people.gd`: RESULT PASS (0)
- `tests/people/test_crowd_game.gd`: **RESULT FAIL (1)**, the same line before these changes and on the night branch's
  own code: "the player walks up to a person who stands and is stopped by him: nearest 0.39 m centre to centre, the
  player's speed then 0.81 m/s". It passes at E, 3752685d, 4669137a, a77edcbe, 80759843 and 4907deb9, and fails from
  the parks merge dfddb9c57 on. It is not caused by this branch and was not touched (no check was changed). It is
  waiting on whoever owns the parks work.

## Commits

1. a13b11a0c timers on what ran outside any timer, and the bench
2. f6d37d260 the autoplay's drive phase without its scene sweeps
3. 967cb3fdb three timers inside trav_people_update
4. f44bc3f70 fix 1: the old figure held without clearing its animation caches
5. c833651a5 fix 2: getting in and out reads each take's ClipData once
6. this report (and perf_marks.h's note on which marks are parts of which)

## Rerun

    GODOT_CPP=<godot-cpp 27d9dd2> bash native/build.sh linux
    bash tools/traversal/sync_to_game.sh && godot --headless --path . --import
    godot --headless --fixed-fps 60 --path . -s res://tests/game/bench_drive_cost.gd
    godot --headless --fixed-fps 60 --path . -s res://tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash
    godot --headless --fixed-fps 60 --path . -s res://tests/people/bench_trav_cost.gd -- --near=18 --secs=40 --hash --acts

On the phone: the rig's autoplay as before (`phone_rig.sh run NAME --autoplay --olddefaults`). The new marks show in
its cost lines.
