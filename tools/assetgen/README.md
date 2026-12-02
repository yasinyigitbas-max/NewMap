# assetgen - the building generator (2 Dec 2026)

Yasin: "make a hell of an asset generator" ... "our new full size is the quarter of the originals we have now, tris and
textures and everything can be maximum a quarter of what we have now. Make it expert at making that ... make it able to
make sky scrapers if necessary."

A building is described in a spec (`specs/*.json`); the generator designs ONE model for it at a quarter of today's budget,
checks it, and writes the kit's glb layout (one mesh, one material) plus collision and a report.

```
python tools/assetgen/ag_run.py tools/assetgen/specs/*.json --out review/assetgen     # build + check (RESULT PASS/FAIL); no Blender
python tools/assetgen/ag_regress.py                                                  # the 105 old models still build to the same numbers
godot --path tools/assetgen/render --rendering-method mobile -s res://ag_render.gd -- <shots> tag=<glb> ...   # (Linux with no screen: xvfb-run in front)
python tools/assetgen/ag_sheet.py review/assetgen <shots> review/assetgen_sheet.png
```
Needs Python 3.12 or newer with numpy, PIL and scipy. Fonts are the tool's own (`fonts/`).

| file | what |
|---|---|
| `ag_mesh.py` | geometry on the atlases, the priority fitter (`feature`, `fit`), AO bake into vertex colour, glb writer |
| `ag_house.py` | houses: blocks and wings (height-aware), gable / hip / shed / flat roofs, openings, porch, steps and rails, chimney, fixtures |
| `ag_tower.py` | towers: podium, tiers with setbacks, facades grid / curtain / ribbon / punched (balconies), crowns penthouse / spire / mast / fins |
| `ag_check.py` | house checks (budget, atlas, faces, facing, openings, plan, kept detail, collision); tower checks live in `ag_tower.check` |
| `kit_q.gdshader` | the material: wraps tile strips in the shader so a whole wall / roof / tower face is ONE quad |
| `ag_textures.py` | `assets/coronado_kit/textures_q/`: colour 1024 RGBA (alpha = roughness), normal 512, emissive 512, no ORM: 2.0 MB a set (today 9.33) |

Budgets: small house 375 tris (today 1500), tower 100 a storey (today 400), collision a few boxes.
How it spends them: silhouette in geometry, flat detail as atlas cards, small solids show only the faces a person sees, and
every feature has a priority by how much it is seen (0 shell, 1 street front, 2 sides, 3 back / small things, 4+ luxuries).
`fit()` drops the least seen first, never the protected minimum of a required detail, and drops patterns whole (all of a
face's balconies, never a random few). The report lists what was dropped.

What the checks cannot see: how it looks (the renders are for that), colour harmony, a chimney clipping a roof edge.
Integration note: the models need `kit_q.gdshader` (a tiled face's uv.y counts rows and its strip is in UV2); in a plain
glTF viewer the walls show the wrong rows.
