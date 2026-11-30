# Tree crowns: a solid inner crown and fewer leaf cards (30 Nov 2026)

Branch `claude/loving-dirac-jq9k3m`, from `claude/perf-2x` (453887ad). Not merged. Everything is behind a bake
switch, `--crowns`, off by default: without it the bake and every shader draw exactly as before.

## In short

- **What:** for the 10 broadleaf trees (coral, eucalyptus, ficus, jacaranda, magnolia; a and b of each), a crown
  model made from the tree's own model: an opaque inner crown (a closed, lumpy volume shaped from where that tree's
  leaves really are, drawn in its own leaf picture, darker inside and underneath), the trunk and branches moved to
  that opaque part, and about half the leaf cards (the cards hidden inside, or adding least to any view, left out;
  every card at the edge kept).
- **Cost (counted on the CPU, not measured on a phone):** a near broadleaf tree shades **12.7 layers per pixel
  before, 4.0 after** (3.2x fewer); cut-out card area 13,886 -> 7,390 m2 for the ten; triangles 9,376 -> 9,022.
  Mid tier: 4.6 -> 2.7 layers, triangles +46 % (1,542 -> 2,250; the opaque crown adds 80 triangles to each). Draws:
  about +5 % in the area baked here (the opaque part is a batch of its own per 64 m square: 5,317 -> 5,679 draw nodes).
- **Look:** from the street (8 m, 35 m, 120 m), day, golden hour and night, the crown models are very close to the
  kit's; the outline is kept (IoU 0.97-0.99, worst view of 12). **Worse:** standing under a tree and looking up, the
  crown is denser and darker: most of the sky gaps through its middle are gone and the upper branches are hidden.
  The Torrey pines were tried and left out (their clumps filled into one blob). Palms, Norfolk pines and shrubs
  unchanged.
- **What it should save on the phone:** a guess, to be measured: the census's plants were 10.9 ms of 40.9 (Redmi,
  1.5x, apartments) and their cut-out 2-4 ms (`plants_opaque`); palms, shrubs and hedges are not touched, so maybe
  2-5 ms at 1.5x in the tree-heavy views, about a quarter of that at the phone's own render size. The commands are
  below.

## How it is built

| Part | File | What |
|---|---|---|
| crown models | `assets/coronado_kit/foliage/crowns/<tree>_crown_{near,mid}.glb` | two surfaces: 0 = the leaf cards (the kit's own cards, texture, normals: fewer of them), 1 = opaque (bark + solid crown, vertex colour alpha 0 on the crown). New files only; no kit model changed. |
| maker | `tools/city/foliage/make_crowns.py` | from each kit near / mid model; see below |
| counter | `tools/city/foliage/crown_stats.py` | cards, card area, triangles, shaded layers, outline kept, gaps filled; `--maps=` the layer pictures |
| shader | `rt_foliage.gdshaderinc` `RT_CROWN`; new `rt_foliage_{merged,inst}_crown.gdshader` | the opaque part: bark as before; the solid crown in the tree's leaf picture (a 128-texel square of its densest leaves, mirrored, projected three ways in the tree's rest space so it does not swim in the wind; the picture's gaps darker, the vertex colour its shade). No normal map on it. The material draws before the cards (`render_priority` 1), so card pixels behind it fail the depth test before they are shaded. The existing plant shaders compile as before. |
| bake | `bake_runtime.gd --crowns`, `--crownshadow=solid` | trees with a crown model are baked from it: cards into the plants' usual batches, the opaque part into a batch of its own (`fol_crown_*` material). `--crownshadow=solid`: only the opaque part casts the sun's shadow (default: both). |
| rig | `rig.gd --runtime=NAME` | reads `city_kit/runtime_NAME/` instead of `runtime/`: two bakes in one build, for an A/B. The export holds `runtime_crowns/manifest.json` when it exists. |
| pictures | `tools/city/foliage/crown_shots.gd`, `crown_sheets.py`; `rt_shots.gd --cloudcut` | see "Pictures" |

The maker, per tree (numbers in `make_crowns.py` DEFAULT):
1. Samples where the cards really have leaves (alpha >= 0.5), about 25,000-57,000 points a tree.
2. The solid crown: an icosphere (320 triangles; 80 for the mid tier) round the crown's centre, each corner at the
   distance holding 50 % of the leaves in its direction (58 % upward, 36 % straight down, and never lower than 16 %
   of the crown's height above its lowest leaves: from below you still see branches and the underside's leaves),
   one smoothing pass, a few soft bumps and dents of its own; normals half its own, half the crown's ellipsoid (one
   round mass, soft light).
3. Cards with 90 % of their leaves inside it are left out (never seen).
4. Thinning: 12 views (8 sides, 2 from above, 2 from below), a CPU raster with the page's real alpha; the cards
   that are the front-most leaves on the fewest pixels go first, a few at a time, until 2.4 cut-out layers stand in
   front of the solid crown, or an outline would change by more than IoU 0.965 in some view, or 70 % are gone.
   **Every card that is the front-most leaf over the solid crown within 40 cm of the sky stays** (without this rule
   the solid crown's rim showed as a hard dark edge against the sky; first try, pictures in the session).
5. The mid model: its own cards, those inside the (coarser) solid crown left out; no thinning.

Wind: the opaque part runs the same vertex code as the cards (bend by height above the foot, flutter by distance
from the trunk), so both sway together. Each tree keeps its own shape: the solid crown is made from that tree's own
leaves, and its cards are its own.

## Per tree (near tier; mid in `reports/tree_crowns_stats.md`)

Shaded layers = every fragment a cut-out card shades (alpha passing or not) plus one for the opaque part, over the
pixels the tree covers, averaged over the 12 views. Outline kept: IoU of the outline (holes filled) against the kit
model, mean / worst view. Gaps: share of the kit model's outline that is see-through, and how much of it the crown
model fills.

| Tree | triangles | cut-out cards | card area m2 | shaded layers | outline kept | see-through gaps / filled |
|---|---|---|---|---|---|---|
| coral a | 880 -> 926 | 328 -> 191 | 1264 -> 770 | 13.7 -> 4.7 | 0.98 / 0.98 | 6 % / 9 % |
| coral b | 824 -> 932 | 300 -> 194 | 1195 -> 801 | 13.0 -> 4.5 | 0.98 / 0.98 | 6 % / 11 % |
| eucalyptus a | 876 -> 842 | 338 -> 161 | 1801 -> 877 | 11.5 -> 3.6 | 0.99 / 0.98 | 2 % / 5 % |
| eucalyptus b | 760 -> 820 | 280 -> 150 | 1504 -> 851 | 9.5 -> 3.4 | 0.99 / 0.98 | 3 % / 7 % |
| ficus a | 1252 -> 988 | 526 -> 234 | 1874 -> 852 | 13.4 -> 3.8 | 0.99 / 0.98 | 4 % / 10 % |
| ficus b | 1104 -> 1016 | 452 -> 248 | 1636 -> 933 | 11.9 -> 3.9 | 0.99 / 0.98 | 5 % / 11 % |
| jacaranda a | 964 -> 874 | 370 -> 165 | 1401 -> 662 | 15.3 -> 4.4 | 0.98 / 0.97 | 4 % / 6 % |
| jacaranda b | 868 -> 802 | 322 -> 129 | 1258 -> 528 | 13.9 -> 3.7 | 0.98 / 0.97 | 5 % / 8 % |
| magnolia a | 980 -> 918 | 402 -> 211 | 1047 -> 573 | 13.0 -> 4.2 | 0.99 / 0.98 | 4 % / 5 % |
| magnolia b | 868 -> 904 | 346 -> 204 | 905 -> 545 | 11.5 -> 4.0 | 0.98 / 0.97 | 4 % / 7 % |

The brief's limit for card area (2.5x the side outline) is still not met: e.g. coral a 770 m2 against an outline
of ~52 m2 (15x; it was 24x). The cards are the kit's own (big cards with much empty space); reaching the brief needs
new, tighter cards (an artist's job), not this.

## Pictures (`map_dc/coronado/city_kit/review/tree_crowns/`)

Cloud pictures (software Vulkan); before on the left, after on the right, the same camera. Wind off in the pictures
so both sides are the same frame.
- `<tree>_day.jpg` (10 trees): near (8 m), under the crown looking up, mid (35 m, a 1:1 crop of the 1640 x 720
  picture), far (120 m: the mid tier, crop 2x). `<tree>_golden_night.jpg`: near and under at golden hour and night.
  In the game's look (`look.gd`: sky, sun, haze, grade, 50 m shadow), one tree on a plain ground.
- `all_trees_row.jpg`: all ten side by side from 45 m, day / golden / night.
- `solid_shadow.jpg`: four trees, the crown model with both parts casting (default) against `--crownshadow=solid`.
- `city_*.jpg`: the baked city (16 cells round the apartments, civic and centre, baked twice: as now and with
  `--crowns`), `rt_shots.gd` from the same street spots; `*_crop.jpg` at 1:1 pixels; golden and night of three views.
- `layers/<tree>_layers.png`: per pixel, how many cut-out layers are shaded (colour 1..10+; grey = opaque), side,
  side 90 deg and from below, kit model over crown model.

What I see in them:
- Street level, 35 m and 120 m, all three times: very close to the kit's trees; outline and colour kept. The crown
  models read a little darker in the middle of the crown (the solid crown's shade) and a little more solid.
- **Under a tree looking up: worse.** Denser and darker: the sky gaps through the middle and the upper branches
  are gone (coral, ficus, jacaranda show it most; magnolia least). Jacaranda: fewer blue flowers in the middle.
- The mid tier (60-220 m) and far: no difference I can see at the game's pixels.
- `--crownshadow=solid`: **worse.** The shadow shrinks to a smooth ellipse (the solid crown sits inside the
  leaves) and the crown itself is lit brighter (the cards no longer shade each other). Not for the game as it is;
  it is there to measure what the cards' shadow pass costs.

## What to run on the phones (the PC session, "Latest game build")

1. Check out this branch (or merge it into the build branch), then import once (the crown models are new):
   ```bash
   "$GODOT" --headless --path . --import
   ```
2. Bake A as now (the phones' bake: `--all --groundlod --groundsub=100 --submid=100 --fenceend=250 --fencetile=200`).
   Bake B, the same plus `--crowns`, into its own folder:
   ```bash
   "$GODOT" --path . --render-thread safe --rendering-method mobile --resolution 640x360 -s res://tools/city/bake/bake_runtime.gd -- --all --groundlod --groundsub=100 --submid=100 --fenceend=250 --fencetile=200 --crowns --out=res://map_dc/coronado/city_kit/runtime_crowns/
   ```
   Its log ends with `BAKE crowns: on, ...`. (Here, 16 cells took 6 min; the folder is about the size of `runtime/`.)
3. Export once and install: the APK carries both (`export_presets.cfg` includes `runtime_crowns/manifest.json`). If
   the APK gets too big, bake B into `runtime/` instead and make a second APK.
4. Runs, each pair back to back (heat):
   ```bash
   bash tools/city/rig/phone_rig.sh run crownsA_day --plan=census --census=day --scale=1.5
   ```
   ```bash
   bash tools/city/rig/phone_rig.sh run crownsB_day --plan=census --census=day --scale=1.5 --runtime=crowns
   ```
   Read `baseline`, `hide_plants` and `plants_opaque` per view (apartments, civic, pilot have the most broadleaf
   trees; centre and waterfront are palms and will not move). B's `hide_plants` saving against A's is the trees'
   cost after against before; B's `plants_opaque` saving should be smaller than A's.
   Then the autoplay, uncapped, both:
   ```bash
   bash tools/city/rig/phone_rig.sh run crownsA_auto --autoplay --nocap
   ```
   ```bash
   bash tools/city/rig/phone_rig.sh run crownsB_auto --autoplay --nocap --runtime=crowns
   ```
   Check each result's `RIG start` line for the option before reading it.
5. Optional: bake C with `--crowns --crownshadow=solid` (shadow pass of the cards gone), same census.

## Not checked

- **No phone measurement.** All costs above are a CPU count of shaded fragments, not GPU time.
- **The draw order.** The saving depends on the opaque crown being drawn before the cards (`render_priority` 1 on
  its material). If the Mobile renderer orders them otherwise, the cut-out layers are 6.8 (not 3.4) for the near
  trees and the saving roughly halves. Not checked on a phone GPU; the census will show it.
- **`--runtime=crowns` in the game's autoplay** (the game boots the rig from its menu): written, not run here. If
  the `RIG start` line shows the default runtime, use two APKs.
- **Wind** was not watched moving; both parts run the same vertex code (read, not seen).
- **The cloud renderer** draws Godot's alpha-scissor pipeline black, so every cloud picture draws the cards with a
  `discard` instead (`CK_CUT_DISCARD`, `--cloudcut`; the same 0.5 test, never baked in). The real GPU may show
  small differences at leaf edges (MSAA). Shadows are drawn; lighting is close to, not the same as, the phone's.
- **The whole city** was not baked here: 16 cells round (20, -600). The bake log's tree count is over every piece's
  list, not the area.
- Mid tier: no thinning (its cards are few and big); it gains from the solid crown only.
- Not done: the mid tier earlier on the simpler shader (the census measured 0.2-0.7 ms for the mid tier's shader;
  with crowns the near tier is already close to the mid tier's layers); palms (fronds are cards by nature; ~100 m2
  of card each); Norfolk pines (their gaps between branch tiers would fill).
