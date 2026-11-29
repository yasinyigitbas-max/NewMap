# The crowd's tiers: no triangle people (29 Nov 2026)

Branch `claude/crowd-mid-tier` (from `claude/crowd-parks-wip`). Only the drawing side changed: `city_crowd.cpp` (draw,
stats), `city_crowd_trav.cpp` (hand-offs, whose body), the new `city_crowd_mid.cpp`, two bake tools, two shaders, the
rig's full-body count. The crowd's brain, the traversal system and the far table were not touched.

Yasin: "triangle people are still there. fix it for good. i just saw them snap into near people", then on the first
pictures "there are still triangle people in every pic" and "make the tiers from scratch if necessary and make the
triangle people disappear".

## What each tier is now (with the new people on)

| Tier | Who | What is drawn | Triangles | Draws |
|---|---|---|---|---|
| FULL | the 8 nearest within 14 m (handed back by 24 m) | TravBody + the Meshy body, as before | ~5,100 + skeleton, IK | 1+ each |
| MIDDLE | everybody else within 24-30 m | the SAME Meshy body: whole mesh, its own picture, skinned on the GPU from a baked table | ~5,100 (up to 5,220) | 1 for all |
| FAR | everybody beyond 24-30 m | a picture CARD of his own body (8 directions, 8 walk frames, standing, sitting, crouching, lying) | 2 | 1 for all |

The old far figure (~700 triangles, one colour a corner: the "triangle people") is no longer drawn at all when the
middle tier is on. `-- --oldpeople`, or `mid_tier = false` before `set_trav_people`, gives the old drawing back.

- Same person in every tier: a walker's body is the far table's body for him (`npc_NN`); his middle figure, his card and
  his full body are all that body. Before, the full body was picked by the pool place, so a hand-off also changed who he
  was.
- MIDDLE to FAR: the two dissolve into each other between 24 and 30 m (every pixel is one or the other, the same
  screen-door number in both shaders).
- MIDDLE to FULL: the full body is set down where its walker is; the middle figure dissolves out over it in 0.3 s,
  drawn at the full body's place and in the full body's walk phase (read off its feet).
- FULL to MIDDLE: the full body stays seen 0.3 s longer while the middle figure dissolves in over it (same place, same
  phase), then the middle figure eases from where the body stood to where its walker is (about a second).
- The walk phase of the middle figure and the card moves with the walker's own steps as drawn (no stutter from the
  brain's 20 steps a second).

## Pictures (`reports/crowd_mid_tier/`)

Cloud render (Godot 4.7.2, Mobile renderer, software Vulkan): a plain grey floor at the pavement's height, no city, no
shadows, flat light. One walker followed; the camera 3, 10, 20, 30 and 50 m from him. `wide` = the game's 74-degree lens;
`narrow` = a lens on him (the tier is chosen by distance, so it is the same figure, larger). The file name ends with the
tier he was drawn in.
- `near8_*`: as the rig runs it (8 full bodies).
- `near0_*`: no full bodies: everybody is a middle figure or a card, to show the middle figure up close (3 m).
- `old_*`: the same run with the middle tier off: the old far figures (before).
- `busy_street_mid.png` against `busyold_street_none.png`: density 3 (97 people within 50 m, like the Redmi's centre),
  new against old.

What the pictures show: at 3 m the middle figure (`near0_03m_narrow_mid`) and the full body (`near8_03m_narrow_full`)
are the same woman with the same proportions and walk. Cards at 30-50 m read as the same people (`near8_50m_narrow_card`
is a 32x64 card enlarged by the narrow lens, so it is soft; at its real size it is about 20 px tall).

## Numbers (cloud PC, Linux build of the module)

`tests/people/test_crowd_tiers.gd` (headless, a camera walking 56 m along the street in the centre, 40 s):

| | density 1 | density 3 |
|---|---|---|
| people within 50 m (most) | 28 | 97 |
| full bodies (most / average) | 8 / 3.9 | 8 / 6.5 |
| middle figures (most / average) | 13 / 6.7 | 60 / 36.7 |
| cards | ~40 | ~120 |
| old far figures within 10 m / within 22 m | 0 / 0 | 0 / 0 |
| hand-offs in / back with dissolve / back cut | 14 / 6 / 1 | 25 / 17 / 1 |
| crowd's main thread a frame (draw included) | 0.05-0.09 ms | 0.09-0.12 ms |

RESULT PASS both. The counters are in `stats()`: `mid_drawn`, `mid_most`, `mid_within_10`, `mid_within_24`,
`cards_drawn`, `cards_most`, `full_drawn`, `full_most`, `hand_in`, `hand_out`, `hand_out_cut`, `far_inside_mid`,
`bodies_*`; `far_within_10` / `far_within_24` (old far figures) read 0 with the middle tier on. `tier_of(walker)` says how
one walker was drawn last frame.

Street picture at density 3, one frame (`tier_shots.gd` prints it): new 199k triangles, 10 draws in the whole frame
(32 middle figures, 137 cards); old 138k triangles, 5 draws. The triangle count is high because every middle figure is
drawn with as many corners as the largest body (corners past a body's own are collapsed to nothing, but they are still
run through the vertex shader).

Memory (as used on the GPU, estimated from the sizes): the middle table 10.9 MB (RGBA half floats 512 x 2778); the
middle pictures 24 x 512 px (~4 MB compressed with mips); the cards 24 x 320 x 576 px (~6 MB compressed with mips).
Files in git: `characters/meshy_mid` 8.6 MB, `characters/meshy_imp` 5 MB, the pictures 6.9 MB.

Full bodies: building one costs 100-210 ms on this PC (88-190 ms of it is `TravNpcCharacter`'s `_ready`, in the
traversal code, not touched here). So one body of each of the 24 people is made ahead, one a physics tick from the
start (about 2.5 s of slow frames at the start: the game should do it behind its loading screen), kept as spares, and a
second copy of a body is made at most every 2 s in play (3-4 per 40 s here); until his body is there a walker stays his
middle figure. Up to 32 spares are kept.

## What could NOT be checked here

- The Redmi: no CPU or GPU number from the phone. The GPU time on this PC is meaningless (software Vulkan on the CPU).
  The worry is the middle tier's vertex work: 60 middle figures x ~5,200 corners each, every corner skinned from a
  texture (16 reads). If it is too slow, `mid_split` (Vector2, metres) lets the ~3,100-triangle level take over from a
  distance (e.g. `Vector2(10, 14)`); `mid_band` moves the card band (e.g. `Vector2(18, 22)`); `--nearmax=N` in the rig.
- The full game (`game/`, the streamer, the real city, the autoplay check in `tools/city/rig/autoplay.gd`): not run.
  The autoplay check reads `far_within_10_most`, which is 0 with the middle tier on by construction.
- Shadows: the middle figures and the cards cast none (the old far figures did not either). A full body casts one, so a
  shadow appears at a hand-off. Not judged in a picture (cloud shots have no shadows).
- A hand-off was not filmed: the dissolve and the phase match are checked only by counters, not seen in motion.
- What the middle figure shows: walking, jogging, a standing loop, sitting, crouching (on the ground, begging), lying.
  Everything else a walker does (phone, fight, wave, hug ...) is shown as standing until his full body has him.
- Faces at 3-5 m on the middle figure are the whole mesh and the 512 px picture; the full body's picture is larger, so a
  face up close is a little softer on the middle figure.
- Children stay off on this branch (`person_of`: no child scale with the new people) - not changed, not re-checked in a
  picture.

## How to remake the data (after a body changes)

```bash
bash tools/traversal/sync_to_game.sh
godot --headless --path . -s res://tools/city/traffic/make_people_mid.gd
xvfb-run -a godot --path . --rendering-method mobile -s res://tools/city/traffic/make_people_imp.gd
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . -s res://tests/people/test_crowd_tiers.gd -- --density=3 --people=600
```

The phone export packs `characters/meshy_mid/mid_people.bin` and `characters/meshy_imp/imp_meta.json` (read with
FileAccess): both are added to `export_presets.cfg` include_filter on this branch. Not exported here.
