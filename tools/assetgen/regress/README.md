# The regression baseline (2 Dec 2026)

`baseline_e8f51772b.json` holds, for each of the 105 old models, what the tool of commit e8f51772b (branch
`ccr-744faae9-jbjc01`) builds when it is run unchanged: triangles, vertices, triangles by part, collision boxes, what
was dropped to fit, and every check with its text. It was made once, inside Blender 5.3 (the `bpy` module), before any
change to the tool. `python tools/assetgen/ag_regress.py` builds all 105 again and must print `0 differences: PASS`.

Measured on the baseline: 105 models, 52,393 triangles together, 68 to 3,818 a model, median 340.

How it compares with the `report.json` files stored on the old branch (`review/assetgen`, `review/assetgen_sd` at e8f51772b):

- 98 San Diego models (`review/assetgen_sd`): triangles, vertices, parts, collision, dropped and every check text are the same.
- 4 houses of `review/assetgen`: the same, except that the stored reports have no `budget` line (the line was added to
  the tool after they were written).
- 3 towers of `review/assetgen` have STALE stored reports. They were last written at commit 2cf171a7; the tool's
  tower roof gear changed after that (an `ac` unit became `vent_stack` and `hatch`). With the tool of e8f51772b:
  `tower_glass` is 650 triangles (stored 644), `tower_office` 1,478 (stored 1,472), `tower_condo` 1,944 (stored 1,944,
  but its dropped list differs). The baseline holds what the tool of e8f51772b really builds.

So: 102 of 105 stored triangle counts are met exactly; the other 3 were already out of date on the old branch.

## The build without Blender (step 2), measured against the Blender build

The tool no longer needs Blender. All 105 models were built both ways and compared (`ag_regress.py`, then
`ag_compare.py <Blender build> <numpy build>`):

- reports: 0 differences (triangles, vertices, parts, collision, dropped, every check text);
- triangles 52,393 and vertices 103,299 on both sides; every vertex has a partner at the same place with the same uv;
- surface area: worst difference 0.00002 %; normals: none apart; tangents: none apart; wall strips: none apart;
- baked shade (vertex colour): 37 of 103,299 vertices differ by more than 0.005 (worst 0.23), 2 on each of 19 models,
  all at a gable's peak. There the old tool's ray starts exactly on the underside of the roof's edge, and whether that
  ray counts as stopped was decided by Blender's 32-bit rounding. Everywhere else the shade is the same.
- one picture pair (sd34_church_b, 960 x 720, three views): 188 of 691,200 pixels differ by more than 4 of 255 in one
  view, none in the other two.

Not compared: how a face of five or more corners is cut into triangles (the area is the same; the cut may differ).
Speed: 105 models in about 50 s in plain Python (Blender took about 9 s).
