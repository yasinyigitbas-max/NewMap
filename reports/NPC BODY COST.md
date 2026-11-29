# NPC body cost (29 Nov 2026, branch `claude/npc-body-cost`, from `claude/night-28nov`)

Yasin, 29 Nov: "do all three, start with making each body cheaper". This is the first of the three: each crowd
person's new body (TravBody + TravNpcCharacter and their modifiers, driven by `native/src/city_crowd_trav.cpp`)
made cheaper a frame. Measured on a cloud PC, headless. **No phone here: nothing in this report was measured on the
Redmi.** The PC session measures the phone after merging.

## The result (PC, same scene, same bodies)

`tests/people/bench_trav_cost.gd`: the street scene of `test_trav_people.gd` (the real streets over a flat floor, the
player among the people), up to 18 near bodies (14.3 shown on average), seen from the player's own follow camera,
the native per-system timers (`perf_marks.h`) summed a frame over 40 s after a 16 s settle. Four alternating rounds of
each, medians (ms a frame). A = the night branch's code, B = this branch with the two distance-gated changes switched
off (`--trav-full-pose`), C = this branch as it is.

| | A before | B exact changes only | C all changes |
|---|---:|---:|---:|
| **the whole frame** | **5.37** | **4.40** (−18 %) | **3.53** (−34 %) |
| the frame with no bodies at all | 0.34 | 0.36 | 0.36 |
| **a body, all of it (engine included)** | **0.35** | **0.28** | **0.22** (−37 %) |
| trav_body | 1.235 | 1.143 | 1.130 |
| trav_char | 0.800 | 0.306 | 0.297 |
| tb_ground | 0.435 | 0.411 | 0.411 |
| trav_mods | 0.392 | 0.375 | 0.293 |
| crowd_phys (trav_people_update, making bodies) | 0.327 | 0.136 | 0.146 |
| trav_hold | 0.200 | 0.070 | 0.068 |
| tb_stairs | 0.194 | 0.187 | 0.182 |
| trav_interact | 0.063 | 0.024 | 0.021 |
| tb_move | 0.053 | 0.051 | 0.050 |

Ranges over the four runs (whole frame): A 5.10–5.38, B 4.20–4.59, C 3.39–3.60. This PC's runs vary by about
±0.3 ms; single runs are not to be trusted, only alternating rounds.

Where a body's time went before (measured by switching parts off in the bench, an experiment only, not a change):
of 4.31 ms a frame (after the first exact changes), the AnimationTree ~1.07 ms, the skeleton modifiers with the IK
~0.57 ms, the old figures' animation under the new bodies ~0.6 ms; the rest is the body's own tick, its rays and
probes, the character's tick and the crowd's leading of the bodies.

## The changes, one by one

| commit | what | saves (PC) | changes how anybody moves or looks? |
|---|---|---|---|
| npccost1 | the bench (`tests/people/bench_trav_cost.gd`), and a test-only clock for the new bodies' walker speed (crowd meta `trav_fixed_clock`, never set in the game) so two runs are the same | – | no |
| npccost2 | the character's tick gives its own modifiers' values directly instead of by name (33 a tick: each went through the engine's name lookup and the modifier's chain of name comparisons); the AnimationTree's ~25 parameter names made once, not a new name (or a `vformat`) every tick; the lab readout's line formatted only when read; TravHold gives the character its hold values directly; the body's shape probe keeps its query object; an NPC body reads the player's nine leg numbers once a run instead of loading and copying his whole scene for each new body | 5.39 → 4.33 (3 runs each) | **no**: every value is the one it was, through the same conversion |
| npccost3 | **far people's pose at a lower rate**: beyond 12 m from the camera a person's AnimationTree and skeleton (feet, hands, IK) are advanced every 2nd physics tick, beyond 24 m every 3rd, by the time of those ticks together | 4.31 → 3.87 (2 runs) | **yes, the look of far people** (their pose changes 30 or 20 times a second instead of 60); **not where they go**: the body still moves every tick |
| npccost4 | the modifiers read each other's values directly (feet goals, the five hold arrays, the hands' hip drop) | small (inside the 4.40) | no |
| npccost5 | TravInteract reads five body values directly; the body's ten input keys and the door group's name made once | small (inside the 4.40) | no |
| npccost6 | **the old figure under a new body is no longer animated while nobody reads or draws it**: its animation player is paused while the new body walks, stands or sits on his own; when the pose copy needs it (an act the new bodies have no take for: a wave, a fight, a fall, a shop seat) it is first advanced by the time it missed, in one step | 3.76 → 3.38 (4 alternating runs, ranges apart) | **yes, a little, only in a copied act**: the copied pose can differ slightly at its start (the clip advanced in one step, and an idle's takes do not cycle while paused). Walking people: no change |

The two that change anything are NPC-only and switch off together with the user arg `--trav-full-pose` (or the crowd
meta `trav_full_pose`); npccost6 alone with the crowd meta `trav_old_full`. With them off, everything moves and
looks exactly as before (proved below). The distances (12 / 10 m, 24 / 22 m) and the rates are **mine, not the
study's**. The existing switch-off of the feet and hands beyond 22 m is unchanged.

## How "the same" was proved

- **The player:** `bash tools/traversal/parity.sh <folder>` after npccost2, npccost4 and npccost5 (the lab's C++
  against its script reference): **PARITY RESULT PASS** each time, all four runs (lanes, r11, r23, acts), 203,200
  ticks byte for byte (every bone's finished pose, the body, the detector, every move's plan). The changes in files
  the player shares (trav_character, trav_body, trav_hold, trav_interact, trav_mods, trav_foot_place) are of the
  exact kind only. npccost3 and npccost6 are in TravNpcCharacter and the crowd: the player has neither.
- **The NPCs:** `bench_trav_cost.gd --hash` prints 40 hashes (one a second) of every shown body's place and of every
  bone's finished pose (read in `skeleton_updated`, after the modifiers). Two runs of the same build give the same
  40; changing the LOD distance changes all of them (so it sees the modifiers' work). After every change, with
  `--full-pose`, the 40 hashes are the same as the original build's.
- **The far pose rate:** `--feet` gives the lower toe's height over the body's ground at every finished pose, by
  distance band. With and without: 12–22 m mean 0.0352 / 0.0351 m, spread 0.0098 / 0.0099; beyond 22 m the same; the
  lowest moment in 12–22 m −0.015 m with it, −0.002 m without (one short dip, I think at a band change).
- **The old figure's pause:** `--acts` gives the nearest walker a wave every 2 s (18 in a run): the pose copy is used
  (1.78 bodies a frame), its feet the same in mean and spread; the lowest moment near the camera 1.0 cm under the
  ground with the pause, 0.4 cm over without.

## What this cannot see (say so before trusting it)

- **No phone.** Every number is a cloud x86 PC. The Redmi's marks (29 Nov: trav_mods 10.6, trav_body 6.9, trav_char
  2.45, tb_stairs 2.18, tb_ground 1.64 ms a frame) are of another machine and engine: the phone may gain more or less.
- **A stock Godot 4.7.2, not Coronado's engine.** No fast rays (patch p): here every ray goes one at a time through a
  Dictionary, so the rays weigh more on the PC than on the phone. No threaded skeletons (patch g): here the modifiers
  run on the main thread; on the phone `trav_mods` is the sum of worker threads' times, so its share of the frame is
  not what this bench shows.
- Physics (Jolt) ran on the main thread here; on the phone it has its own thread.
- **The player's own body is not in the bench** (the bench's CityPlayer has the traversal off); on the phone his body
  is one of the 19 the marks add up. He is unchanged by npccost3 and npccost6.
- Flat floor: stairs, kerbs and slopes were not in the bench scene (the lab's parity runs cover them for the player).
- **Nothing was looked at in frames.** The lower pose rate and the copied acts after a pause were checked by numbers
  only; Yasin should look at people 12–30 m away walking, and at a person starting an act (sitting in a shop, a wave).
- Built and run for Linux only. The Windows dll and the Android library were not built here (the game module is built
  on the PC with `native/build.sh`); nothing in the changes is Linux-only, but the first Android build is the PC's.
- The hitch at a new body (TravBodyFit loading the player's scene for each) was seen in the profile (15 % of the first
  20 s); its size on the phone was not measured.

## Ideas measured and not done

- **Far bodies' physics every 2nd tick.** Not done: it changes where they walk, and with physics interpolation a body
  that does not move every tick is drawn moving in steps unless it is moved half a step on the other tick. The body's
  own tick (trav_body + trav_char + hold + interact) is now ~1.5 ms a frame for 14 bodies here; halving it for the ~60 %
  beyond 12 m would save roughly 0.4 ms on the PC. Worth doing only with Yasin's word on the motion change.
- **Probes and rays cached on flat ground (tb_stairs, tb_ground).** Not done: no cache gives the same answer when the
  world under a person changes (a door, a car), so it is not exact; the motion would change in rare cases.
- **FootPlace's rays batched across both feet** (3 engine calls a tick instead of 6): only the phone's fast rays would
  gain from it; it cannot be measured here.
- **tb_squeeze / tb_narrow:** a crowd body is already "lite" (no squeeze or narrow probes); the phone's tb_squeeze is
  the player's own body.
- **trav_hold when nothing is held:** now 0.07 ms a frame for 14 bodies here; not worth a change.

## Rerun

    bash tools/traversal/sync_to_game.sh
    GODOT_CPP=<godot-cpp> bash native/build.sh linux
    godot --headless --fixed-fps 60 --path . -s res://tests/people/bench_trav_cost.gd -- --near=18 --secs=40
    # options: --hash (the pose hashes), --full-pose (both distance-gated changes off), --old-full (only the old
    # figures' pause off), --feet, --acts; experiments only: --exp-nopose, --exp-nomods, --exp-noped

The cloud run used a small project of its own (only what the crowd loads, Jolt, `import_etc2_astc` on so the game's
`.import` files are left as they are), not the game's whole project. On the phone: the same marks with and without
`--trav-full-pose` in the user args.
