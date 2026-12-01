# The old crowd and the player, measured on the Redmi (phase 0 baseline)

1 Dec 2026. These measurements come before the old crowd is cut (reports/NEW CROWD DESIGN.md, section 4: "the old crowd's
cost is measured on the same phone first, and the new crowd must cost less than it, never more"). Yasin also asked: "i
think the player traversal is extremely wasteful as it is. can you also measure how much it costs?"

## How it was measured

- **Phone:** Redmi 22041216UG (Mali-G610), Android 13, plugged in by USB, not touched. Battery 22.0 to 28.7 °C over the
  four runs, so it never got hot.
- **Build:** the rig APK exported from branch claude/perf-2x at commit b5285472b, plus the rig's new walk options (this
  commit). The baked city came from this same branch, baked in this worktree. Nothing came from another folder.
- **Scene:** the pavement by the Crown Cafe (-12.5, -620), 10:00, traffic 60, density 1.5. The settings match the game:
  local people, active ragdolls, clothes dye and the sky are on.
- **Timing:** each run lasts 150 s. The first 30 s are not counted, while the street fills in. The remaining 120 s are
  measured.
- **Walking:** `--walkturn=8` walks him ahead for 8 s, then back for 8 s, over and over (about 190 m in each walking run).
- **The four runs:** (files in map_dc/coronado/city_kit/review/phone/)
  - `player_alone_stand`: `--people=0`, he stands.
  - `player_alone_walk`: `--people=0 --walkturn=8`.
  - `baseline_old_crowd2`: `--people=200`, he stands.
  - `crowd_walk`: `--people=200 --walkturn=8`.

  `baseline_old_crowd` was the first, 12 s run and is not used.
- **Ignore one line in the log:** it says "STREAM HEALTH FAIL: no drive in the file". The health checker expects a drive
  run, and these runs had none. It is not a fault in the game.

## 1. Frames (ms; a 30 fps frame is 33 ms)

| Run | frames in 120 s | frames a second | median | 95% under | 99% under | worst |
|---|---|---|---|---|---|---|
| You alone, standing | 5820 | 48.5 | 17.0 | 33.6 | 34.3 | 59 |
| You alone, walking | 5587 | 46.6 | 19.6 | 33.7 | 34.4 | 42 |
| Old crowd (130 people, 7.7 full bodies near), you standing | 4542 | 37.9 | 25.6 | 42.3 | 48.6 | 75 |
| Old crowd (131 people, 8.0 full bodies near), you walking | 3547 | 29.6 | 32.6 | 58.6 | 67.7 | 82 |

The old crowd adds about 9 ms to the median frame with you standing, and about 13 ms with you walking through it. Its
worst frames (75 and 82 ms) are over the new crowd's limit of 50 ms. Without the crowd, the worst frame was 59 ms
standing and 42 ms walking.

## 2. Memory

| Run | the game's own memory (static) | graphics memory | the whole app (Android's count at 60 s) |
|---|---|---|---|
| You alone, standing | 286 MB | 761 MB | 1714 MB |
| You alone, walking | 284 MB | 761 MB | 1723 MB |
| Old crowd, standing | 459 MB | 1051 MB | 2194 MB |
| Old crowd, walking | 459 MB | 1083 MB | 2208 MB |

**The old crowd costs about 175 MB of memory, 290 to 320 MB of graphics memory, and about 480 MB for the whole app.**

## 3. A warning about comparing runs: the phone changes its own speed

The player's narrow-gap check, squeeze check and player physics run only for the player, never for the crowd's people.
They do the same work in every run. Yet they ran **2.0 to 2.8 times faster in the crowd runs than in the runs alone**:

| Check (ms each physics step) | alone, standing | crowd, standing | alone, walking | crowd, walking |
|---|---|---|---|---|
| narrow gaps (tb_narrow) | 0.181 | 0.065 | 0.177 | 0.067 |
| squeeze (tb_squeeze) | 0.108 | 0.039 | 0.102 | 0.040 |
| player physics (player_phys) | 0.213 | 0.089 | 0.182 | 0.092 |

The likely cause is Android's power saving. When the game is light, the phone runs it on slow cores or at a low clock.
When it is busy, the phone moves it to the fast cores. This is likely, not proven: the rig does not yet read the cores'
clocks.

What this means:

- **The run alone shows the player's cost on a phone that is saving power.**
- **Runs cannot be subtracted from each other directly.** "Crowd minus alone" would make the crowd look cheaper than it
  is. The numbers below correct for this with the measured speed ratio: 2.65 standing, 2.4 walking.
- **For the new crowd, this is the safe way round.** A lighter crowd lets the phone slow down again, so the new crowd's
  numbers can only look worse than they really are, never better.

## 4. The player (Yasin's question)

All of the player's movement runs with physics, 60 steps a second. The add-ons (`trav_mods`) are the eight skeleton
add-ons that adjust his pose each step:

- feet on the ground;
- feet turned to the slope;
- seated feet;
- trunk turn;
- arms;
- hands on things;
- hand hold;
- finger grip.

They run on the engine's helper threads, so they do not all fall on the main thread.

**Measured alone (the phone saving power), ms each physics step:**

| Part | standing | walking |
|---|---|---|
| Add-ons on the skeleton (`trav_mods`) | 1.53 | 1.13 |
| The body (`trav_body`) | 0.78 | 1.32 |
| ... of it the ground (`tb_ground`) | 0.31 | 0.21 |
| ... of it the stairs check (`tb_stairs`) | 0.14 | 0.38 |
| ... of it the narrow-gap check | 0.18 | 0.18 |
| ... of it the squeeze check | 0.11 | 0.10 |
| ... of it the walking itself (`tb_move`) | 0.00 | 0.17 |
| Climbing and vaulting search (`trav_traverse`) | 0.06 | 0.40 |
| The animation driver (`trav_char`) | 0.23 | 0.19 |
| Player physics, holding, doors, car | 0.26 | 0.24 |
| **Total** | **2.9** | **3.3** |

That comes to 3.6 ms a frame standing and 4.3 ms walking: about a fifth of one phone core, all the time.

**In a busy street** (the same code on the faster cores, divided by the speed ratio in section 3): about **1.0 to 1.6 ms
each physics step**. At 30 frames a second there are 2 physics steps in each frame, so that is **about 2 to 3 ms of each
33 ms frame**. One of the old crowd's full bodies costs 0.8 to 0.9 ms a step, so **the player costs about one and a half
full bodies of the crowd.**

**Where the waste is (measured):**

1. **Standing still costs almost as much as walking:** 2.9 against 3.3 ms a step, 88%. Even when nothing moves, the
   body checks the ground, stairs, narrow gaps and squeezes every step, and the add-ons keep solving feet and hands.
2. **Everything runs 60 times a second, but the phone shows 30 to 48 frames.** The bodies, their animation and their
   add-ons are all set to run with physics. If the engine works out a pose for a step that is never drawn, that work is
   wasted. With two steps in each frame, that would be half of the pose work. **Not proven yet.** A check only needs the
   rig (no traversal change): count the skeleton's pose updates for each drawn frame.
3. **The stairs check is the biggest single part of every full body**, even on a flat pavement. In the crowd runs it
   cost 1.17 ms (standing) and 1.30 ms (walking) a step for all the bodies together, of 3.3 to 3.7 ms for their whole
   body work.
4. **Not counted at all:** the engine's own animation blending and the skinning of the meshes have no timer, so the true
   cost is higher than these numbers.

Changing any of this is traversal work. It needs Yasin's "traversal OK" and the study gate.

## 5. The old crowd's baseline (the numbers the new crowd must beat, same scene, same phone)

These come from the crowd runs, with the player's share taken out using section 3.

| What | You standing | You walking |
|---|---|---|
| People in the world / within 50 m | 130 / 67 | 131 / 68 |
| The crowd's own code, ms a frame (`crowd` + `crowd_phys`) | 0.85 | 1.24 |
| ... its thinking (`crowd_brain`) | 0.08 | 0.11 |
| ... the near bodies led (`crowd_trav`) | 0.36 | 0.49 |
| ... the reactions (`crowd_react`) | 0.05 | 0.19 |
| ... the drawing of the middle and far people (`crowd_draw`) | 0.15 | 0.18 |
| ... the crowd's own code, each second | 32 ms | 37 ms |
| Full bodies near you | 7.7 | 8.0 |
| All the full bodies together, ms a frame (thread times added up) | about 10.0 | about 14.1 |
| **One full body, ms each physics step** | **0.82** | **0.87** |
| One full body, ms a frame at these frame rates | 1.30 | 1.76 |
| Memory / graphics memory added by the crowd | +175 MB / +290 MB | +175 MB / +322 MB |
| Worst frame | 75 ms | 82 ms |

**The new crowd's ceilings (from the design):**

- Its thinking: under half of 0.85 to 1.24 ms a frame, counted per person.
- Each full body: under 0.82 to 0.87 ms a physics step.
- Middle and far drawing: under 0.15 to 0.18 ms.
- Memory: under +175 MB and +290 MB.
- No frame over 50 ms.

All of these are measured in this scene on this phone, then scaled to the Snapdragon 685.
