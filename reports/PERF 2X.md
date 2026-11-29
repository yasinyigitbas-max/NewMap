# Perf 2x (29-30 Nov 2026, branch `claude/perf-2x`, from `claude/night-28nov`)

Yasin, 29 Nov night: "we need big wins ... im talking about a 2x gain or more", "the plan was always to achieve
about 90-120 fps band on samsung so median phones would run 30fps locked", "im totally okay with 30fps so long as it is
rock solid", "physics can go to 30 ... but the main characters traversal must be byte identical", "you can strip off new
traversal moves from npcs so long as they get them back when necessary".

**Everything here was measured on the two phones** (Redmi Note 11T Pro+: Dimensity 8100, Mali-G610 MC6, 120 Hz;
Galaxy S23: Snapdragon 8 Gen 2, Adreno 740, 60 Hz in the game), the rig's autoplay of the real game (settle, walk,
to the car, drive, stop), one run each unless a soak. Result files: `map_dc/coronado/city_kit/review/phone/perfK_*`
(build K, the start), `perfL_*`, `perfM4_*`, `perfN_*`.

## Final verdict (build Q, 30 Nov 02:10; the old game = build M4 with the old defaults, the same APK switches off)

Target (Yasin): the S23 at 90-120 fps uncapped, so that a median phone holds 30 locked. **Not reached.**

| | Old game | Final (Q) | |
|---|---|---|---|
| S23, uncapped: GPU ms a frame walking | 18.6 | 14.2 | 1.3x |
| S23, uncapped: GPU busy x clock at 60 fps | 87 % x 687 MHz | 82.5 % x 676 MHz | room for ~70-75 fps, not 90-120 |
| S23, uncapped: walking p95 | 34.4 ms | 24.8 ms | |
| Triangles a frame (S23 walking / driving) | 1243k / 1418k | 678k / 730k | -45 % / -49 % |
| Redmi, uncapped: walking median / p95 | 24.6 / 44.3 ms | 17.9 / 34.0 ms | 1.4x |
| Redmi, uncapped: driving median / p95 | 25.3 / 42.7 ms | 17.0 / 33.9 ms | 1.5x |
| S23 at 30 fps (the default now): frames on the 33.3 ms slot (screen) | - (judder at a cap) | **98.3 %** | rock solid |
| S23, 20 min soak at the default | throttling (status 1) in 5 min, 41 C in 8 min | **no throttling in 20 min**, 36 C, ~400 mA against ~1100 | heat ~2.5x less |
| Redmi at 30 fps, screen 60 Hz (Yasin set it) | 59 % | 80 % | not solid: load (its GPU ~30 ms a frame at the clock it drops to) |
| Redmi at 30 fps, screen 120 Hz | 58 % (judder) | ~21 fps (mode 0) | the engine must ask Android for 60 Hz |

- **Per frame: 1.3x (S23 GPU) to 1.5x (Redmi driving). Heat on the S23 at 30 fps: ~2.5x, and that phone no longer
  throttles.** The 2x per frame is not there.
- **The S23's GPU is not triangle-bound any more:** from M4 (everything on) to Q the triangles fell another 30 % (975k ->
  678k) and its GPU load did not move (81.5 -> 82.5 %). What is left is per-pixel shading and fixed passes: the look's
  building shader (normal / ORM / grime / windows: 6.5 ms of 30 at 1.5x in the apartments), the cut-out leaves (2-4 ms
  at 1.5x), the sky reflection read on every lit pixel (2-4 ms at 1.5x), the shadow pass, and the post chain at the
  screen's size (MSAA resolve, tonemap + colour table, FXAA, the SGSR upscale). The next 1.5-2x is there, and it costs
  look or art work: a building shader that turns cheap beyond ~25 m, trees with solid inner crowns and fewer leaf cards,
  the sky reflection only where it shows (glass, cars, wet), and for median phones a lower render scale (0.5 + SGSR).
- Occlusion culling (on now): 3-6 % fewer triangles and 5-11 % fewer draws than off, fewer frames over 40 ms.
  Most of the triangle cut came from drawing less detail far away and from culling what the renderer could not
  (the crowd's and the cars' island-wide batches).

## Bottom line (against the target: the S23 at 90-120 fps so that median phones hold 30)

- **Per frame: ~1.4-1.5x, not 2x.** S23 GPU 18.6 -> 12.5 ms (room for ~75-80 fps, not 90-120); Redmi walking
  24.6 -> 17.7 ms, driving 25.3 -> 21.8 ms.
- **Heat on the S23: ~2.5x less, no throttling.** 20 min soak at the new defaults (30 fps): battery 28.1 -> 36.0 C,
  thermal status 0 throughout, frames flat at 33.4 ms; the old defaults reached 41 C and throttling (status 1) in 5-8 min.
- **The Redmi at 30 fps is not solved** (its frames are not paced; see below).
- The three hidden costs (the crowd's and the cars' never-culled batches, the crowd bodies) are found and fixed.
  What remains on the GPU is the city itself, spread over plants, buildings, shadows, ground, sky reflection and the
  post chain at 1-2 ms each: the next 1.5x costs some of the look.

## In short

1. **The middle tier of the crowd was the biggest hidden GPU cost: ~5 ms a frame on both phones.** Its batch is
   bounded by the whole island, so the renderer never culled a figure, and every figure was drawn with the full
   ~5,100-triangle mesh (unindexed, ~29 texel reads a corner). Culled on the CPU and the simplified level used from
   14 m: S23 GPU 18.6 -> 13.6 ms, Redmi 22.2 -> 16.8 ms (build L).
2. **The cars had the same bounds:** never culled. Culled on the CPU (6 m margin for their shadows): ~270k fewer
   triangles a frame (S23 1243k -> 975k with everything on).
3. **The crowd's full bodies** (8 TravBody + TravNpcCharacter): to the people in view first, off-screen ones cheap,
   feet/hands fitted only within 12 m, one pose per drawn frame at 30 fps, stepped once per drawn frame at 30 fps,
   calm ones probing the ground every 2nd/3rd step, shadows within 10 m. Redmi worker-thread time (trav_mods)
   5.6 -> 1.3 ms walking.
4. **30 fps held by Android's frame pacing:** on the S23 98.5 % of frames on the 33.3 ms slot (the screen's own
   present times), at less than half the old power. The default pacing mode showed a 30 cap as 16.7 / 33.3 / 50 ms
   frames (judder) although the game's own timer said 33.3. **On the Redmi this is not solved** (below).
5. **The player is untouched:** his movement hashed (body and every bone, 129 lines over all phases) identical
   before and after every native change.

## Build M4, everything on (one run each, walking; review/phone/perfM4_*)

| | Defaults (old game) | Everything on, uncapped | Everything on, 30 fps |
|---|---|---|---|
| S23 frame median / p95 ms | 16.7 / 34.4 | 16.7 / **19.6** | 33.3 / 33.9 |
| S23 frames over 33 ms | 106 | **14** | (see pacing) |
| S23 GPU ms / triangles | 18.6 / 1243k | **12.5 / 975k** | 20.6 (clock lowered) |
| S23 GPU busy x clock / battery drain | 87 % x 687 MHz / 1237 mA | 82 % x 657 / 880 mA | **70 % x 449 / 550 mA** |
| Redmi frame median / p95 ms | 24.6 / 44.3 | **17.7 / 31.7** | not paced (see below) |
| Redmi frames over 40 ms | 82 | **17** | |
| Redmi GPU ms / triangles | 21.9 / 1267k | **16.4 / 978k** | |

Driving (Redmi): 25.3 / 42.7 -> 21.8 / 37.6 ms. The two "defaults" runs at the start and end of each matrix agreed
within ~1 ms (heat drift small); differences under ~1 ms and battery current under ~15 % are noise.

## What each change is (all switches; the game's defaults now: rig.gd game mode)

| Switch | What | Default now |
|---|---|---|
| `--perf=N` (crowd meta "perf", `CityCrowd::PERF_*`) | 1 bands (feet/hands within 12 m, pose every 2nd tick beyond 6 m, 3rd beyond 12 m); 2 off-screen bodies cheap; 4 one pose per drawn frame when held at <= 35 fps; 8 people's shadows within 10 m; 16 full bodies to people in view first; 32 middle tier culled; 64 bodies stepped once per drawn frame when held; 128 calm bodies probe every 2nd/3rd step | 255 (all) |
| `--midsplit=A,B` | the middle tier's simplified level from A m | 14,16 |
| `--carcull=1` | cars out of the view not drawn | on |
| `--shadowmap=N` | the sun's shadow map | 4096 as before (2048: Yasin's S23 picture showed stair-stepped shadows; its saving was noise) |
| `--fxaa=0` | FXAA off (MSAA 2x stays) | FXAA stays on: no measured gain |
| `--lodpx=N` | the meshes' LOD threshold | off: no clear gain |
| `--fps=N`, Settings > Frame rate | 30 / 60 / Max (`CityGame` "fps") | 30 on a phone |
| `project.godot` `window/frame_pacing/android/swappy_mode` | Swappy's pacing mode | 0: 30 rock solid on the S23. In mode 0 the game ran at 30 also with Settings > Frame rate at Max (measured): 60 / Max need another mode or an engine change |
| `project.godot` occlusion culling | the bake's building occluders | on (`--occ=0` off for a run) |
| bake `--fenceend=250 --fencetile=200` | far fences end at 250 m on 200 m tiles | the phones' bake |
| bake `--groundlod --groundsub=100 --submid=100` | the ground in 100 m squares with its own LOD levels, mid props merged per 100 m | the phones' bake |

Measured and not kept: physics at 30 for everything (`--physhz=30`, test only: changes the player; made driving worse
on the Redmi), MSAA off (no gain on either GPU: tile-based), render scale 0.5 (S23 -25..35 % battery drain, Redmi walk
-11 %, drive 0: a Settings choice, not a default).

## 30 fps on the screen (SurfaceFlinger present times, `dumpsys SurfaceFlinger --latency`)

| Build / pacing mode | Phone | frames on the 33.3 ms slot | others |
|---|---|---|---|
| M4, default mode (2), --fps=30 | S23 (60 Hz) | 64.7 % | 16.7 ms 20 %, 50 ms 14 %: judder |
| M4, default mode (2), --fps=30 | Redmi (120 Hz) | 58.4 % | 8.3 ms 8 %, 25 ms 16 %, 41.7 ms 11 % |
| N, mode 0, Settings 30 | **S23** | **98.5 %** | 66.7 ms 1 % |
| N, mode 0, any cap or none | Redmi | 11 % | ~48 ms a frame: its GPU 46 ms (16 ms in M4) |
| O, mode 1, Settings 30 | Redmi, screen set to 60 Hz | 76 % | 16.7 ms 10 %, 50 ms 11 % |
| N, mode 0, Settings 30 | Redmi, screen set to 60 Hz | **79 %** | 16.7 ms 9 %, 50 ms 9 % |
| M4 / N with the app exempt from MIUI's battery saver | Redmi, 120 Hz | 59 % / 11 % | no change: not the battery saver |

The game's own frame timer (the autoplay's frames line) showed 33.3 ms medians in all the M4 runs: only the
screen's present times show the judder. With mode 0 the Redmi at 120 Hz runs ~21 fps whatever the cap (also with
none): its GPU and CPU are clocked far down (every system 2-3x its M4 time). With its screen at 60 Hz (Yasin set it)
mode 0 holds 30 on average and 79 % of frames on the slot: what is left is load (the GPU at its lowered clock
~30 ms a frame), not pacing. Mode 0 is kept (best on both).

## The player: byte-identical

`tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash` (his body and every bone's finished pose every 30
ticks, settle / walk / to_car / drive / stop): 129 of 129 lines identical between the library of 86d2d9cfb (before any
traversal change) and each later build (PERF_STEP, PERF_PROBES, the car cull). None of the crowd switches reach him:
he is not a `lite` body.

## Soaks (20 min of autoplay back to back, no rest)

S23 (soak.sh: the rig's autoplay again and again for 20 min; the sampler every 3-5 s):

| | Old game (build L, uncapped, 8 min before the export cut it) | Build N, the new defaults (30 fps) |
|---|---|---|
| battery | 32.9 -> 41.1 C in 8 min | 28.1 -> 36.0 C in 20 min |
| thermal status | 1 (throttling) from minute 5 | 0 throughout |
| frames | walking median 16.7 -> 18.0 ms by run 4 | 33.4 ms every run |
| battery current (USB on) | ~-850 to -1200 mA | ~-200 to -600 mA |

The Redmi's soaks were cut (an export restarted adb under one; the game hung at the start of another): not measured.

## Open

- **NPC behaviour** (Yasin, 30 Nov: walkers migrate round the player in long lines, overlapping): not a performance
  matter; `Crowd::pick_goal` sends everyone 120-520 m along shortest paths. A cloud session works on it (branch of its
  own, `reports/CROWD BEHAVIOUR.md`).
- **Settings > Frame rate 60 / Max** do not uncap the game with Swappy mode 0 (measured: 30 fps at Max).
- A hang on the Redmi (build M4, everything on): the game stopped after the rig's boot line (world start); stacks need
  root. The crowd's population loop has a known endless loop (commit 2b3559ccb). Not reproduced.

- **The Redmi at 30 fps.** Swappy mode 2 (Godot's default) does not hold a fixed interval (judder on both phones);
  mode 0 holds it on the S23 and slows the Redmi to ~21 fps. To test: mode 1; the Redmi's screen at 60 Hz for the game
  (the app would ask for it: Surface.setFrameRate, not called by the engine); Android's performance hints (ADPF) so that
  the Mali / MediaTek governor does not clock down under the cap.
- **S23 90-120 fps headroom:** everything on, uncapped, the S23's GPU is ~82 % busy at 60 fps: ~75-80 fps of room.
  The GPU per frame is now spread over many systems of 0.5-1.5 ms each (census); the next cuts are triangles (the
  ground 170-350k a view, near props 70-230k) and the shadow pass.
- Calm NPCs without the traversal body at all (kinematic followers): not done; the animation reads 30+ of the body's
  values (state, velocity, stairs, slope, the start/stop spots), the probes were thinned instead.
- `tests/people/test_trav_people.gd` varies run to run (FAIL 1 or 3, the same library): it times bodies by the wall
  clock. `tests/game/test_shell.gd` FAIL 1: it expects device file gfx_rev 2 (it is 3 since 29 Nov).
- An export restarts the adb server: never export while a phone runs (`.claude/skills/coronado-phone-runtime`).
