# Story art (Alien Status): the things that are not people

Made 30 Nov 2026 for the new story (`docs/story/alien_status/` on `story/alien-status`: BIBLE.md, CUTSCENES.md
section 6, OPEN_WORLD.md sections 9-10). Characters (heroes, NPCs, Orla, Zib) are made on Meshy elsewhere; everything
here is made in Blender 5.3 by script (no hand edits, nothing downloaded), checked in Godot 4.7.2 (Mobile renderer).

**Not wired into the game.** These are assets and demo scenes only; no game code loads them yet. Yasin decides.

## What it costs (summary)
| family | triangles | draws | textures (compressed, with mipmaps) | CPU per frame |
|---|---|---|---|---|
| birds | near 291 (skinned, 15 bones) / flock 89 a bird | 1 a near bird; **1 for a whole flock** | 512 atlas ~0.34 MB + VAT 128x256 ~0.1 MB | near: an AnimationPlayer + skeleton each; flock: none |
| shark | 356 + wake 48; far fin 18; splash 60 | 2 (+1 a splash) | 512 ~0.34 MB + foam 256 ~0.09 MB | one AnimationPlayer + skeleton |
| Goo | 760 / low 264; tank 140 | 1; tank 2 | 256 + 128 ~0.1 MB | one AnimationPlayer + skeleton (+ 2 shape keys while filling the tank) |
| puddle | 308 (+ a hat 110-176) | 1 (+1) | Goo's + hat 128 | one AnimationPlayer + skeleton |
| ship | hull 1,668 / 468 / 144; beam 48; water 128; interior 1,544 | hull 1 (+ beam, + water); interior 2 + 3 lights | 1024 ~1.3 MB (can be 512) + placeholder 512 ~0.34 MB | the demo's AnimationPlayer moves one node |
| props | 14-592 each; sky wall 792 | 1 each | 512 ~0.34 MB for all 29 | none |
| aircraft | zeppelin 1,244 / 564 / 264; jet 620 / 470 / 294; afterburner 144; airliner 840 / 504 / 324 | 1 each (+1 the burner) | 1024 ~1.3 MB for all | the demos' AnimationPlayers move nodes |

All opaque except: the shark's wake and the splash, the ship's beam and water curtain, the tank glass (alpha-blended,
small) and the net (cut-out). Nothing casts a shadow it should not (alpha materials do not; the flock is off).
Against the game's gate (150 draws, 300k triangles a busy spot, `docs/PERF_BUDGET.md`): a street with three watching
birds and a flock of 30 adds 4 draws and ~3.5k triangles.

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
- Godot import traps met here: see the end of this file.

## 2. Shark (`shark/`)
The usual view is a dorsal fin circling and going under; it is seen whole only in the lunge.

| | |
|---|---|
| files | `shark.glb` (rig, body, wake, clips), `shark_fin_circle_demo.tscn` (fin circling r = 6 m, 14 s a lap), `shark_lunge_demo.tscn` (the lunge + two splashes on cue), `splash.glb` / `splash.tscn`, `shark_fin_far.glb` |
| triangles | body + fins + jaw + teeth **356**; wake 48; far fin **18**; splash 60 |
| bones | 11: root, spine0-2, tail, head, jaw, pec_L/R, `bite` (socket: parent the swimmer here with a BoneAttachment3D), `wake` |
| draw calls | shark 2 (opaque body; the wake is alpha-blended); a splash 1; far fin 1 |
| textures | `shark_atlas.png` 512 (colour, AO baked in, ~0.35 MB compressed) + `water_foam.png` 256 RGBA (wake streaks + spray, ~0.09 MB), both mipmapped |
| shaders | `shark.gdshader`: lambert + soft wet specular, one texture read, cull off (fins are plates). `water_foam.gdshader`: unshaded, alpha-blended, no depth write, scrolling wake; `fade` instance uniform for the splash |
| clips | `fin_circle` (1.6 s loop: body 0.55 m under, only the fin and the wake above the water), `fin_dive` (1.2 s, the fin goes under), `fin_surface` (1.2 s), `swim` (loop, 2.5 m down), **`lunge`** (2.6 s: from 6 m below straight up under the swimmer, jaws open, out to the chest, jaws shut on the swimmer at 1.2 s, falls back sideways and sinks; root motion on `root`), `bite` (1 s, jaws open and shut, for a close shot) |

- **How it works with the sea:** the sea (`tools/city/look/sea.gdshader`, CitySea) is an opaque plane at y = 0 drawn
  after the city, so it hides everything under it: no clipping, no extra pass. Put the shark node on the water
  surface (y = sea level); in the fin clips only the fin (and the wake) is above y = 0. The wake hangs on bone
  `wake`; in the other clips that bone is scaled to nothing, and when the fin dives the wake goes under with it.
- The lunge is made for a swimmer floating at the shark node's origin: at 1.2 s the jaws close; from there the
  swimmer can be parented to bone `bite`. The demo's master AnimationPlayer `lunge` starts the shark's clip and the
  splashes (0.95 s breach, 1.75 s fall back).
- Pictures: `shark/preview/shark_fin.png` (circling, the wake close up, diving, the far fin at 60 m),
  `shark_lunge.png` (nine frames with a capsule standing in for the swimmer), `shark_whole.png` (side, from above,
  jaws open). They use the game's sea shader with a plain gradient for the sky map, so the water looks paler and
  blotchier than in the game.
- Limits: the splash is plain (a crown of droplets and a foam ring, 60 triangles); no underwater view was made (the
  game has none); no blood or bubbles; the swimmer's own animation (struggle) is not part of this.

## 3. Goo (`goo/`): the green jelly
| | |
|---|---|
| files | `goo.glb` (cat size, 0.42 m wide), `goo_low.glb` / `goo_small.tscn` (spoon size = x0.15), `goo_tank.glb` + `goo_tank_demo.tscn` |
| triangles | **760** near (the blob 440 + five small Goos 64 each, hidden inside it until the split); **264** low; tank 132 (frame) + 8 (glass) |
| bones | 12: root, body, top, front, back, left, right (the soft body), mini_1-5 (the five small Goos) |
| shape keys | 2: `tank_low` (a 3 cm layer on the tank floor), `tank_full` (the tank's inside) |
| draw calls | Goo 1; the tank 2 (opaque frame + alpha glass) |
| textures | `goo_color.png` 256 RGBA (greens, two eyes; alpha marks the eyes) + `goo_noise.png` 128 (bubbles, cloud) ~0.1 MB together |
| shader | `goo.gdshader`: **opaque** (no sorting, no overdraw) but reads as see-through: Fresnel rim glow, bubbles "inside" from the noise at two depths with a little view parallax, a sharp wet highlight, a surface wobble in the vertex shader (instance uniform `wobble_amp`, no CPU). 3 texture reads a pixel |
| clips | `idle` (2 s loop, wobble), `squash_stretch` (0.9 s), `hop` (1.1 s, 0.4 m root motion), `split` (2 s: the big Goo shrinks away as five small ones come out round it), `merge` (the reverse), `small_five` (loop, the five bobbing), `flow_under_door` (3.3 s: flat as a 2 cm sheet, 1.1 m under a door, back up on the other side), `fill_tank` (3 s: drops in, spreads on the floor, rises to fill the tank: bones + shape keys) |

- Sizes: cat size is the model; the story's spoon-sized Goo is the same scene at x0.15 (`goo_small.tscn` uses the
  264-triangle `goo_low`). Bubble size follows `bubble_scale` (per metre), so scale the material's value with Goo.
- After `split`, the game can swap the one Goo for five `goo_small` scenes; the clip ends with the five where they stand.
- The tank fits the cat-size Goo (inside 0.50 x 0.30 x 0.32 m); `fill_tank` is made for Goo standing in the tank's
  middle. The glass is alpha-blended (4 faces): seen through, it costs its pixels twice.
- Pictures: `goo/preview/goo_clips.png` (every clip, the door with a 2 cm gap, the tank, low and spoon size).
- Limits: the five small Goos are part of the one mesh (they cannot walk off on their own: swap to separate scenes
  for that); the split is a shrink-and-grow, not a real tear; while the tank fills, Goo's eyes slide to the front
  face; the jelly is not really transparent (things behind Goo do not show through).

## 4. The puddle (`puddle/`): a person melted by the Puddler
| | |
|---|---|
| files | `puddle.glb` (rig, clips), `puddle_hat_demo.tscn` (the cap riding it), `hat_cap.glb`, `hat_fedora.glb` |
| triangles | puddle **308**; cap 110; fedora 176 |
| bones | 9: root, centre, lobe_0-5 (the uneven edge creeps), `hat` (socket for the person's hat) |
| draw calls | 1 (+1 a hat) |
| material | `puddle_mat.tres`: Goo's shader (same textures) with the ripple on and less glow; `hat_mat.tres` (StandardMaterial3D, `hat.png` 128 px, both hats) |
| clips | `melt` (1.5 s: spreads out from the person's feet while their own KM_Melt plays; the hat bone comes down from head height to the puddle), `puddle_idle` (4 s loop: the edge creeps, the hat rocks on the ripples), `reform` (1.5 s: draws in and heaps up into a mound while KM_Reform plays; the hat bone goes back up) |

- The ripple is in the shader (rings running out from the middle, vertex shader, no CPU); the hat rides bone `hat`
  (use a BoneAttachment3D; the demo uses one with an external skeleton).
- The two hats are there for the gag (a person's hat staying on top); if the Meshy people's hats are part of their
  meshes, the game needs separate hat props like these.
- Pictures: `puddle/preview/puddle.png` (melt with a capsule standing in for the person, the puddle with the cap,
  reform, the hats).
- Limits: the person's melt itself is their clip, not this; the puddle is bright Goo-green.

## 5. The ship (`ship/`): Orla and Zib's
| | |
|---|---|
| files | `ship_hull_near/mid/far.glb`, `ship_beam.glb`, `ship_water.glb`, `ship_exterior_demo.tscn`; `ship_interior.glb`, `ship_interior.tscn` |
| hull triangles | near **1,668** / mid **468** / far **144** (14.2 m across, 4.4 m tall; a landmark-class object in the kit's table is 8,000 / 2,500 / 200) |
| beam / water | beam cone **48** (additive), water curtain **128** (alpha-blended, Goo-free: the shark's foam shader) |
| interior | room + console + three seats + door + portholes **1,512**, glass floor **32**; **2 draws**, 3 omni lights without shadows (the city rooms' budget: 26-32 draws, 13-16k triangles, at most 4 lights) |
| draw calls | hull 1; + beam 1 while it is on; + water 1 while it rises |
| textures | `ship_atlas.png` **1024** RGBA for hull and interior (alpha = what glows): ~1.3 MB compressed with mipmaps. It can be halved to 512 (~0.33 MB) if that is too much; `ship_below_placeholder.png` 512 (see below) |
| shaders | `ship.gdshader` (one texture read; glow from the atlas alpha; `lights_on` dims all glows for the tired ship), `ship_beam.gdshader` (additive, edges brighter, bands running down, `power` instance uniform), `ship_glass_floor.gdshader` (the world far below, see below) |
| demo clips (`ship_exterior_demo.tscn`, AnimationPlayer `anim`) | `hover` (4 s loop, 10 m up), `rise` (6 s: out of Glorietta Bay from 4.6 m down to 10 m up, water running off the hull, fading), `beam_on` (1.2 s), `beam_off` (0.8 s), `tired` (6 s loop: dips and tilts, chapter 4) |

- **The glass floor** shows the world far below as a window, not a picture on the floor: the view ray goes down
  `depth` (1,500 m) and reads a top-down picture there, so the city stays put far below while you move, with a
  cloud layer drifting in between. It takes any top-down picture: **at integration, point `below` at the bake's
  top-down ground picture of the island** (the far world already holds it, so it costs no memory).
  `ship_below_placeholder.png` is a painted stand-in, not our map.
- Tiers: like the kit, the game sets the visibility ranges; for this size, near to ~150 m, mid to ~600 m, far beyond.
- The beam is a big see-through cone: on a phone, full screen it is one extra blended layer per pixel; keep it short
  or the camera outside it.
- The seats are sized for who sits in them: Orla x1.3 (2.1 m tall), the guest x1.0, Zib x0.72 (1.2 m).
- Pictures: `ship/preview/ship_exterior.png` (tiers, from below, hover, the beam at night with a person under it,
  tired, rising out of the bay on the game's sea shader), `ship_interior.png` (from the door, the seats, down through
  the glass floor, the console).
- Limits: the hull is a smooth lathe shape (no greebles beyond painted panels, the rim lights and three pods); no
  ramp or opening door on the outside; the water curtain is a ring of falling foam (no spray particles); the interior
  door is a closed panel; the room is a stage set (it is not inside the hull's shape).

## 6. Story props that were not in the kit (`props/`)
**Story change (Yasin, 30 Nov): "remove the alien weapons and only use the weapons existing in the game".** The
alien weapons and the Earth weapons below that the story no longer names are kept (files untouched) but marked
**not used by the story; kept as world props** here and in `manifest_story_props.json` (`story_use`). The story's
weapons are the kit's own (`assets/coronado_kit/props/weapons/`): fists, bat, crowbar, golf club, knife, molotov,
the pistols, sawn-off, shotgun, SMG, rifle. Rule from now on: an asset is made only when the current story on
`story/alien-status` asks for it; anything else is listed for Yasin.

Checked first against the kit (`assets/coronado_kit/`, 536 named models): it already has the bat, the knife, the
crowbar, the golf club, pistols, rifle, shotguns and smg (`props/weapons`), buoys (`buoy_can`, `buoy_nun`,
`buoy_mooring`), the taxi, the panel and delivery vans, the water tower, the pool table, books, the lifeguard tower,
and the Navy gatehouse landmark. Made here, all on **one 512 atlas and one material** (`story_props_mat.tres`, glow
from the atlas alpha; ~0.35 MB), one draw each, with a manifest like the kit's weapons (`manifest_story_props.json`:
triangles, size, grip points, muzzle; hand props: Y up, business end +Z, origin = the right hand's grip):

| prop | triangles | what |
|---|---|---|
| `alien_stopper` | 376 | **Not used by the story; kept as world props.** freezes one person or car; a ring emitter with a teal core |
| `alien_puddler` | 452 | **Not used by the story; kept as world props.** turns a person into a green puddle (the "laser" that is not a laser): a glowing bulb on top |
| `alien_lifter` | 268 | **Not used by the story; kept as world props.** lifts a thing and throws it: a two-pronged wand, glow between the prongs |
| `alien_hummer` | 530 | **Not used by the story; kept as world props.** a push of sound: a horn that knocks people over and breaks glass; rings glow blue |
| `alien_shrinker` | 466 | **Not used by the story; kept as world props.** shrinks a car or a person to toy size: a slim tube with stacked lens rings |
| `alien_goo_bomb` | 592 | **Not used by the story; kept as world props.** thrown: a green ball in a white cage; where it lands use alien_goo_splat |
| `alien_goo_splat` | 432 | **Not used by the story; kept as world props.** the goo bomb on the road (2.4 m): feet and tyres stick; Goo's material (puddle_mat) |
| `melee_frying_pan` | 244 | **Not used by the story; kept as world props.** a cast-iron frying pan (the fuel-dock fight) |
| `melee_pool_cue` | 144 | **Billiards cue** (the pool tables in the Crown & Anchor, the Alley Cat and the English Club). Not a weapon. |
| `melee_wrench` | 156 | **Not used by the story; kept as world props.** a 35 cm open-end spanner |
| `melee_tyre_iron` | 120 | **Not used by the story; kept as world props.** a bent tyre iron (lug wrench and pry end) |
| `navy_net_gun` | 376 | **Not used by the story; kept as world props.** Navy net launcher: a wide orange mouth with four weights; fires navy_net |
| `navy_stun_rifle` | 408 | **Not used by the story; kept as world props.** Navy stun rifle: white and yellow, blue coil rings at the muzzle |
| `navy_net` | 264 | **Not used by the story; kept as world props.** the net (2 x 2 m, a 7 x 7 grid you can bend over a person; cord cut out of the atlas) |
| `finch_binoculars` | 320 | Finch's binoculars (he never lowers them): hold at the face, front +Z |
| `finch_telescope` | 260 | Finch's brass telescope on a tripod (the van at the Crest Lookout); stands on its feet at y = 0 |
| `zib_notebook` | 48 | Zib's notebook (everything Zib writes down, slightly wrong) and its glowing pen |
| `feather_gull` | 20 | a collectible feather (gull); lies flat, y up |
| `feather_pigeon` | 20 | a collectible feather (pigeon); lies flat, y up |
| `feather_crow` | 20 | a collectible feather (crow); lies flat, y up |
| `feather_pelican` | 20 | a collectible feather (pelican); lies flat, y up |
| `feather_hummingbird` | 20 | a collectible feather (hummingbird); lies flat, y up |
| `feather_green` | 20 | a collectible feather (green): glows; lies flat, y up |
| `prop_tape_recorder` | 72 | the tape recorder in the locked attic (your own voice at night) |
| `prop_stamp` | 172 | a rubber stamp (the release paper gets three) |
| `prop_clipboard` | 36 | the host's forms on a clipboard (the attic studio); Vince's contract uses the same |
| `prop_badge` | 16 | the release badge on a lanyard (worn; Goo steals it in 2.1) |
| `sky_wall` | 792 | the painted horizon at the edge (40 m section, curved), a ladder, a landing and the CREW door with its wheel; two materials: sky_wall (shader paint) and story_props. The water line is y = 0; the face is z = 0 at the middle; the visitor comes from -Z. |
| `bar_dart` | 112 | a dart for the kit's dartboard (ROMANCE.md: darts at the Crown & Anchor and the Alley Cat); point +Z, three instances make a set |
| `bar_karaoke_mic` | 320 | a karaoke microphone (ROMANCE.md: karaoke night at the Crown & Anchor; mx/Singing); head +Z |

- The goo-bomb splat uses Goo's puddle material; the net is cut out of the atlas (`story_net_mat.tres`, alpha scissor:
  a cut-out, allowed because it is small and brief); the sky wall's paint is a shader with no texture
  (`sky_wall.gdshader`) and its ladder, landing and door are on the props atlas.
- The six feathers' kinds are my choice (gull, pigeon, crow, pelican, hummingbird and a glowing green one): the story
  says "six kinds" without naming them.
- Pictures: `props/preview/story_props.png` (every prop), `props/preview/sky_wall.png` (the wall on the sea, the door,
  the sign, a gull on the ladder).
- Limits: plain shapes with colour swatches (no baked high-poly detail like the kit's weapons); the sky wall is one
  40 m section (the game repeats it round the island or keeps it in haze); the door does not open.

## 6b. Aircraft (`aircraft/`): zeppelins with ads, a Navy jet and an airliner (Yasin, 30 Nov)
| | |
|---|---|
| files | `zeppelin_starducks_near/mid/far.glb`, `zeppelin_burgerkong_near/mid/far.glb`, `jet_navy_near/mid/far.glb`; demos `zeppelins_demo.tscn` (three drifting round the island at 160-210 m, one AnimationPlayer, no script), `jet_flyby_demo.tscn` (a low pass at ~180 m/s, 8 s loop) |
| zeppelin | 70 m long, 16.4 m across: **1,244 / 564 / 264** triangles (near / mid / far); the ad is a panel on both sides, readable from either |
| jet | an original twin-tail design, 17 m, NAVY on the sides: **620 / 470 / 294** |
| draw calls | 1 each (one material for all of them) |
| texture | `aircraft_atlas.png` 1024 RGBA (envelope, both ads, gondola, fins, the jet's livery; alpha = glows: nav lights, burners): ~1.3 MB compressed |
| shader | the ship's (`ship.gdshader`, one texture read), `aircraft_mat.tres` |

- **The ads are the shops' own art:** drawn by the city's brand script (`tools/city/rooms/brands/brand_art.py`):
  Starducks with `sd_board`, Burger Kong with the band's logo, colours and slogan laid out bigger for the panel
  (`paint_aircraft.py`), so the sky matches the street signs.
- Tiers: the game sets the ranges (seen from far away: near to ~300 m, mid to ~1,200 m, far beyond).
- Pictures: `aircraft/preview/aircraft.png`.
- **Airliner** (`airliner_near/mid/far.glb`, demo `airliner_demo.tscn`: a pass at 440-520 m, ~70 m/s, 40 s loop): an
  original twin-engine narrow-body, 38 m long, 37 m span, **840 / 504 / 324** triangles, 1 draw, same atlas and
  material. The airline is invented: **PELICAN PACIFIC** (a white pelican on a gold sun on the tail, a blue and gold
  cheatline); the name reads the right way on both sides. Rename it in `paint_aircraft.py` (`AIRLINE`). For it the
  zeppelin's envelope texture gave up half its height and the jet's unused "100" decal became the tail logo.
- **Afterburner** (`jet_afterburner.glb`, `afterburner.gdshader`): two nested open cones per nozzle, **144
  triangles, 1 draw**, no texture, alpha-blended (an additive flame washes out to white against a day sky). A hot
  core, an orange flame going blue at the tail, shock diamonds, a flicker, all in the shader (no CPU). Its length and
  width follow the instance uniform `thrust` (0..1); hide the node when the burner is off. Put it on the jet with the
  jet's own transform (same origin). The flyby demo runs it at part throttle on the pass and full in the climb.
- Limits: the propellers are still blades (no spin; they are small at that distance); the jet has no landing gear,
  pilot or weapons; no sound (later, Yasin 30 Nov). We see these only far away or fast (Yasin).

## 7. Still missing (not made here; for Yasin)
- **Sets:** the **backstage** corridor and control room (a wall of bird-view screens, the board of mission cards, one
  chair: OPEN_WORLD 10) - the biggest one left; the camp, the interrogation room (to be ported from the old game);
  the attic studio dressed as the report room (kit indoor props + the tape recorder and clipboard here); Finch's van
  inside (the wall of photographs and string).
- **Vehicles:** the housemate's car, Sal's taxi with a second brake (the kit taxi plus a pedal), white Navy vans
  (a repaint of the kit's van), the book bike (a cargo bike with books), the ship as a flyable vehicle (the hull here
  is the base; it needs collision and a pilot seat).
- **Effects:** the green light in the bedroom (the ship's beam shader can do it), bubbles and blood for the shark
  (left out on purpose).
- **Clothing:** the CREW jacket (worn, and lying on the chair): the character side (Meshy).
- **Check in the kit:** that the kit buoys are orange (the story's buoy line); that the water tower can be climbed;
  a wine glass for 2.3 (the kit's food-service sets were not searched item by item).
- **UI pages** (BIBLE 10.7: forms, CV, release paper with three stamps, contract, car list, doctor's note, notebook
  pages, episode board): UI work, not models.

## Traps met while making these (they matter when the art goes into the game)
- **Godot's glTF import drops a one-frame spike and position keys under ~5 mm** even with the optimizer off (the bird's
  blink vanished): small moves are made with bone scale held for a few frames.
- **`animation/remove_immutable_tracks` must be off** (set in every story `.import`): a track that does not change in
  a clip (folded wings in `perch_idle`, the puddle's size in `puddle_idle`) is otherwise dropped, and the
  AnimationMixer then fills the bone from the first clip it played.
- **Godot strips `_loop` from clip names** (and sets the clip to loop): `perch_idle_loop` is `perch_idle` in the game.
- **Packing an instanced glb with editable children copies the whole mesh, skin and clips into the `.tscn`** (~240 KB
  each). The scenes here are tiny inherited scenes (`tools/story/build/write_inherited.py`) or demos that start the
  glb's clips with AnimationPlayer animation tracks.
- **MultiMesh data saves empty under `--headless`**: scenes with a MultiMesh are built with xvfb + Vulkan.
- Per-clip import settings were not used: Godot expands them into ~1 MB of defaults in the `.import` file.
