# Story art (Alien Status): the things that are not people

Made 30 Nov 2026 for the new story (`docs/story/alien_status/` on `story/alien-status`: BIBLE.md, CUTSCENES.md
section 6, OPEN_WORLD.md sections 9-10). Characters (heroes, NPCs, Orla, Zib) are made on Meshy elsewhere; everything
here is made in Blender 5.3 by script (no hand edits, nothing downloaded), checked in Godot 4.7.2 (Mobile renderer).

**Not wired into the game.** These are assets and demo scenes only; no game code loads them yet. Yasin decides.

## How it is made and checked
| Step | What |
|---|---|
| shape, rig, clips | `tools/story/blender/<thing>_build.py` (Blender, `blender -b --python ... -- <out dir>`) |
| textures | painted by numpy scripts (`tools/story/blender/paint_*.py`), AO baked into the colour (kit rule) |
| Godot import | `.import` files set by `tools/story/blender/set_glb_import.py` (external ShaderMaterial, no auto LOD, no tangents) |
| scenes | `tools/story/build/*_scenes.gd` (run with a real renderer: MultiMesh data saves empty under `--headless`) |
| pictures | `tools/story/preview/*_sheet.gd` (xvfb + lavapipe Vulkan, Mobile renderer). **No shadows in the pictures** (lavapipe breaks them) |
| numbers | `tools/story/preview/inspect.gd` (triangles, bones, clips, materials of the imported scene) |
| one command | `bash tools/story/run_<thing>.sh <godot project dir>` rebuilds a family end to end |

What the checks cannot see: nothing here has run on the Redmi or the S23. The pictures are from a software renderer
without shadows, fog or the game's look; the sea, sky and city are not in them. CPU numbers below are from the cloud
x86 CPU and are only relative. Draw calls and triangles are counted from the imported meshes, not measured in a frame.

## 1. Birds (`birds/`): one rig, three skins
They are everywhere (the aliens' cameras), so the near bird is very cheap and the flock is one draw.

| | near (skinned) | far / flock (VAT) |
|---|---|---|
| file | `bird_near.glb` (+ `bird_gull.tscn`, `bird_pigeon.tscn`, `bird_crow.tscn`) | `bird_far.glb` + `bird_vat.png`, demo `bird_flock_demo.tscn` |
| triangles | **291** | **89** |
| bones | 15 (root, body, neck, head, tail, wing/wing2/leg x2, lid x2, eyefx x2) | none (positions baked per frame) |
| draw calls | 1 per bird (+1 in the shadow pass if it casts) | **1 for the whole flock** (one MultiMesh, any count) |
| material | `bird_mat.tres` (`bird.gdshader`) | `bird_flock_mat.tres` (`bird_flock.gdshader`) |
| shader cost | 1 texture read a pixel, lambert, no specular, no normal map, opaque, cull off | same per pixel; per vertex 2-4 texel fetches of the VAT |
| CPU per frame | AnimationPlayer + Skeleton3D: 0.0075 ms a bird on the cloud CPU (30 birds 0.22 ms); guess 3-5x that on the Redmi | **none** (no script, no skeleton, no AnimationPlayer; the shader moves them) |

- **Texture:** one atlas `bird_atlas.png` 512 x 512 for all three skins (four 256 px tiles: gull, pigeon, crow, the
  green eye). ASTC/ETC2 with mipmaps: ~0.35 MB in memory. The VAT `bird_vat.png` is 128 x 256 RGB8, lossless, no
  mipmaps: ~0.1 MB. Skin is picked per bird by the instance uniform `skin` (0 gull, 1 pigeon, 2 crow): every bird on
  screen shares one material. Sizes in the scenes: gull x1.6, crow x1.35, pigeon x1.0 (the unit bird is 0.33 m).
- **Clips (near, 30 fps):** `perch_idle` (4 s loop, two blinks, head turns, tail flick), `look_left` / `look_right` /
  `look_up` / `look_down` (one-frame poses for an additive blend or a BlendSpace2D), `peck` (1.2 s), `hop` (0.6 s,
  0.12 m root motion on bone `root`), `takeoff` (0.8 s, rises 0.55 m and 0.55 m forward on `root`), `flap` (0.3 s
  loop), `glide` (2 s loop), `land` (0.9 s, from 0.45 m up and 0.6 m back onto the perch), and the story ones:
  **`watch_turn`** (1.6 s: the head turns right round in jerks, the eye goes green at the end, no blink),
  **`watch_hold`** (loop: head round, green eye, tiny tremor, no blink), `watch_return`.
  Gulls look right with the flap played at ~0.6x speed, pigeons at 1x.
- **Head follows a target:** bone-driven works too: the head bone is `head` (neck `neck`), forward is the bird's +Z;
  a `LookAtModifier3D` on `head` (and a little on `neck`) does it with no clip. The look_* poses are there if a blend
  is preferred.
- **The green eye and the blink cost nothing until seen:** two small patches per eye sit just inside the head; the
  clips scale their bones (`lid_*`, `eyefx_*`) so they come out through the skin. The green patch is emissive (atlas
  tile 3).
- **Flock (VAT):** clips baked: flap, glide, perch idle, peck (226 rows). Per bird (MultiMesh custom data): clip
  (4 = flap and glide in turn), time offset, skin, orbit speed (a bird circles its transform's origin and banks, with
  no script). `bird_flock_demo.tscn`: 18 gulls wheeling + 12 pigeons on a wire = 30 birds, **1 draw, 2,670 triangles,
  ~2,100 vertices, no CPU per frame**, no shadows (off on the flock). Set the MultiMesh `custom_aabb` to cover the
  orbit (the demo does).
- **What a flock of 30 costs (the question asked):** 1 draw call, 2,670 triangles, 0 CPU per frame. The same 30 as
  skinned birds: 30 draws, 8,730 triangles, 30 skeletons and AnimationPlayers (0.22 ms on the cloud CPU, likely
  ~0.7-1 ms on the Redmi) plus GPU skinning. Suggested: the 1-3 "watcher" birds near the player (and in cutscenes)
  skinned, every other bird in the flock MultiMesh.
- Pictures: `birds/preview/bird_skins.png` (the three skins), `bird_clips.png` (frame sheet), `bird_watch_turn.png`
  (the story clip close up, the blink), `bird_flock.png` (the 30-bird flock).
- Not done / limits: feathers are painted, not modelled (291 triangles); the far bird has fixed normals (lighting does
  not follow the flapping); no separate gull wing shape (same mesh, scaled); the shadow of a near bird was not seen
  (no shadows in the cloud pictures).
- Found while making it: **Godot's glTF import drops a one-frame spike and position keys under ~5 mm** even with the
  optimizer off; small moves (the blink) are made with bone scale held for 3 frames. Per-clip import settings were
  not used: Godot expands them into ~1 MB of defaults in the `.import` file.
