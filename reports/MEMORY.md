# Memory on the phone: where it goes and how to get to ~1 GB (30 Nov 2026, perf-2x)

Yasin, 30 Nov: "look into where is all that memory usage going... It's way too much for a mobile game" - "Bring down the
memory as much as possible too, without giving up on the visuals more than 10%" - "Give me a detailed list of where that
memory goes to in the morning, We will need to stay around 1gb of memory used somehow, most phones don't have 8gigs of
ram" - "taking space in the drive is okay, we can have that up to 10 gb. but occupying space in the ram or vram is
another story".

All numbers: Redmi Note 11T Pro+ (Mali-G610, 8 GB), the game's autoplay at its defaults (`--autoplay`: New game, walk,
get in the car, drive, get out), `dumpsys meminfo` at 60 s, and the rig's own `mem` line after each phase
(`tools/city/rig/rig.gd mem_line`: Godot's counts and the Vulkan allocator's). On Android a phone's "RAM" and "VRAM" are
the same memory: graphics memory counts against the same 8 GB (or 4, or 3).

## In short

| Build | What changed | Total (60 s) | Graphics (driver) | Native heap |
|---|---|---|---|---|
| Q (last night) | - | 2,169 MB | 1,395 | 669 |
| R3 | the 3 cloud jobs, the interiors | 2,171 | 1,413 | 661 |
| R3 `--runtime=ab` | the props without shadow-only copies | **1,899** | 1,135 | 636 |
| R5 | that as the default, uniforms compressed | **1,885 - 1,898** | 1,134 | 640 |
| R6 | the hand-made rooms load again (see below) | **1,904 - 1,917** | 1,134 | 643 - 661 |

- **Saved tonight: about 280 MB (13 %)**, with no visual change and the same GPU time (walk 29.9 -> 26.0 ms, drive
  28.0 -> 28.2 ms; frames on the 30 fps slot the same).
- **Found:** the walk-in shops were not on the phone at all since the interiors merge: the export left out
  `interiors/rooms/*`, every room that woke failed to load (build R5's log). Fixed in R6 (55 room scenes in the app, no
  load errors); the rooms add about 20 MB.
- **~1 GB is reachable, but not with settings alone:** the list below. The biggest items are structural (what stays
  loaded around the player), not the art.

## Where it goes (build R5, walking; Godot's own counts unless said)

### Graphics memory: 1,134 MB (what the Mali driver holds for the app)
| Part | MB | What |
|---|---|---|
| Mesh buffers (Godot) | 367 walking, 464 after the drive | the cells' merged props (most of it), ground, buildings, the far world, people, cars |
| Textures (Godot) | 442 | see the texture list |
| Outside Godot's count | ~190 - 300 | the driver's pools: it keeps the most the app ever asked for (the drive's peak), plus its own |

Mesh buffers, per baked cell (`tools/city/bake/cell_mem.gd`, the densest cells): props 26-48 MB, ground 1-2 MB,
buildings 2-3 MB (shared models). 10-16 cells stay loaded round the player (more at speed). The props are merged copies of
every bench, bin and plant per 64 m square, so the same model is held once per copy.

### Textures: 442 MB
What the drawn materials hold (rig `tex_list`, an estimate at one byte a texel): 190 MB in 105 textures:
| Folder | MB |
|---|---|
| `city_kit/runtime_tex` (the ground, plants, props texture arrays) | 50.5 |
| `traversal/npc` (the full bodies' clothes, 1024 each) | 31.9 |
| `assets/coronado_kit/textures` (building / city / LOD colours, 2048) | 29.6 |
| `characters/rocketbox/tex` (the middle tier's arrays, 41 layers) | 27.3 |
| `city_kit/interiors` (signs, fake rooms) | 19.0 |
| the far ground, the player, atlases, the skyline, cars | ~32 |

The other ~250 MB: the screen's buffers (the 3D picture at 0.67 with MSAA 2x, its depth, the upscaled picture at 2460 x
1080, FXAA, the colour treatment), the sun's shadow map (4096 x 4096), the lamps' shadow atlas, the sky's reflection
maps, and textures loaded but not drawn this moment (the warm-up's keep list, rooms near but not awake).

### Native heap: 640 MB (CPU memory)
| Part | MB | How measured |
|---|---|---|
| Godot's own allocations | 413 walking, 459 after the drive | `Performance.MEMORY_STATIC` |
| of which the crowd | ~100 - 185 | the rig's quick drives with and without people (`--people=0`) |
| of which collision (Jolt shapes) | ~44 | `--nocol` |
| of which traffic and parked cars | ~10 - 37 | `--gametraffic=0 --gameparked=0` |
| Outside Godot's count | ~180 | the C++ module's own tables (crowd, streets, places), the driver's CPU side |

## Done tonight (each its own commit, measured)
1. Bake: merged props compressed (`ARRAY_FLAG_COMPRESS_ATTRIBUTES`: 40 -> 28 bytes a vertex; one dense cell's props
   36.6 -> 25.9 MB). `--novcompress` = before.
2. Bake: no shadow-only copies of the props (they held as many triangles as the drawn props); the drawn props cast
   instead. -273 MB on the phone, GPU the same. `--shadowprops` = before.
3. The 66 shop uniforms: GPU-compressed with mipmaps (they were lossless, 4 bytes a texel, no mipmaps).
4. The GPU upload buffer at 32 MB (was 128): no stalls seen in the runs.
5. The player's four texture maps the same way (in build R5; **not committed**: the study gate asks for Yasin's word
   for anything under `traversal_lab`, even an import setting - see the end).

## The way to ~1 GB (ranked by MB saved for the look lost)
| # | Change | Saves (estimate) | Look | Work |
|---|---|---|---|---|
| 1 | **Near props streamed on their own**: each 64 m square of near props its own file, loaded within ~120 m, the cell keeps only mid / far props. Disk grows, memory falls | 150 - 250 MB | none | streamer (C++) + bake, 1-2 days |
| 2 | **Drop what the drive left behind**: at speed the streamer holds up to 30 cells; free them as soon as they are behind, and cap at ~14 (`--maxcells=12` measured -50 MB). The driver keeps the peak, so the peak is what counts | 50 - 150 MB | none | streamer settings, an hour |
| 3 | **The crowd's memory**: the full bodies' animation libraries shared between bodies instead of one per body, clips compressed, the middle tier's arrays at 512 (they are) - the crowd is the biggest single system (100 - 185 MB) | 80 - 120 MB | none | crowd C++, a day |
| 4 | **Textures by distance**: the 1024 clothes and 2048 building colours kept at 512 / 1024 until the camera is near (two sizes on disk, the big one loaded near) | 60 - 120 MB | none near, slightly softer far | a day |
| 5 | **MSAA off** (FXAA stays): MSAA 2x costs nothing in time on these GPUs but holds its own buffers | ~25 MB | edges a little softer (well under 10 %) | a setting |
| 6 | **Sun shadow map 4096 -> 3072** | ~28 MB | Yasin saw stair steps at 2048 (30 Nov): 3072 to be looked at | a setting |
| 7 | Collision only near the player (it is made for every loaded cell) | ~20 - 30 MB | none | streamer |

1 + 2 + 3 + 4 alone: roughly 350 - 600 MB, which brings 1.9 GB to about 1.3 - 1.5 GB; with 5 - 7 and the
smaller items about 1.2 GB. **1.0 GB on this phone needs one more structural step after these**: fewer full bodies near
(8 now), or a lower render scale on 4 GB phones (0.5 + SGSR measured in reports/PERF 2X.md). A median phone with 4 GB
gives a game about 1.2 - 1.5 GB before Android starts closing it.

## Waiting on Yasin
- The player's texture import (`traversal_lab/traversal/character/player_v4_*.import`: compressed with mipmaps, -12 MB,
  no longer shimmering at a distance). Staged, not committed: the study gate wants his word.
- Which of 1 - 7 to do, and in what order.
