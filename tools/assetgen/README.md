# assetgen - the asset tool of the final rebuild (3 Dec 2026)

Yasin, 3 Dec: "upgrade the tool, give me pro max version of it, upgrade its texture quality and detail creation as much as
you can within the budgets ... make sure they keep our budgets in mind." The plan it follows is
`reports/FOUNDATION PLAN.md` (sections 2.3, 3, 4.2-4.4, 5, 6). Where a brief and the plan differ, the plan wins.

The tool makes ASSETS only. It never places anything on the map (Yasin's rule "no generators" stands for placement).

It has two paths, kept apart:

| path | what | where it writes |
|---|---|---|
| **the new kit** | street fronts and corners for a closed street wall: one material, one 2048 x 2304 sheet a district, one colour read a pixel; every building also in six damaged forms | models: wherever `--out` says; sheets: `assets/coronado_kit/textures_q/newkit/` ONLY |
| the old path | the 105 quartered models of 2 Dec (houses, towers, San Diego batch), the three-read `kit_q.gdshader` | kept ONLY as the regression check and for a phone comparison |

**Nothing of the old game goes into the new kit** (Yasin, 3 Dec: "nothing should come here from that inefficient mess").
A new-kit model and its report build with no file of `assets/coronado_kit/` other than the tool's own output folder
`assets/coronado_kit/textures_q/newkit/`. The sheets are painted fresh by the tool: no old texture is shrunk or sampled,
no colour is taken from an old model. The gate fails a model that points at an old kit file (check `old_kit`).

## Run it (no Blender)

Needs Python 3.12 or newer with numpy, PIL and scipy. No Blender. Fonts are the tool's own (`fonts/`). Pictures need a
Godot 4.7 binary; on Linux with no screen put `xvfb-run -a` in front.

```
python3 tools/assetgen/ag_sheets.py district            # paint the district sheet "oldquarter" (about 20 s)
python3 tools/assetgen/ag_signsheet.py                  # paint the sign sheet "signs_a1"
python3 tools/assetgen/ag_run.py tools/assetgen/specs/fronts/*.json --out review/assetgen_fronts
                                                        # build + all checks; prints RESULT PASS / FAIL
python3 tools/assetgen/ag_gate.py <model.glb> <spec.json>   # self-test: breaks the model in 20 ways, each must be caught
python3 tools/assetgen/ag_regress.py                    # the 105 old models still build to the same numbers
godot --path tools/assetgen/render --rendering-method mobile --resolution 1200x540 -s res://ag_render.gd -- <shots> \
   views=street,quarter,night,nightq,open,marks,walk signs=<newkit>/signs_a1_layout.json <tag>=<glb> ...
python3 tools/assetgen/ag_proof.py <shots> review/assetgen_fronts     # the two picture sheets for Yasin
```

Each model gets a folder with `<name>.glb` and `report.json` (numbers, what was left out to fit, every mark, every check).

## The budgets: one table

All numbers live in **`budgets.json`** and nowhere else. Change a number there and every build and check follows.

| what | triangles | collision (boxes) |
|---|---|---|
| building, usual (a 12 m front) | 500 | 24 |
| building, corner or large | 1,000 | 40 |
| landmark (may have its own 1024 sheet) | 2,500 | 60 |
| shadow box | 10, 5 cm inside the walls; a thin box of 10 for each arcade, awning, bridge | |
| wall or fence, a 3 m run | 8 | 1 |
| prop small / medium / large | 40 / 120 / 300 | 1 / 1 / 12 |
| tree | 250 | 1 |

- **A front's working budget is the smaller of its class and 40 triangles a metre of street front** (both fronts of a
  corner count). So a 12 m front works to **480**, a corner (12 + 12 m) or a 24 m front to **960**. The plan's sum for a
  street only holds at 40 a metre, so here the plan wins over the round 500 / 1,000.
- Collision is counted in boxes (the plan's table gives "a box" for a small prop). `report.json` also gives the
  triangles if the boxes were ever made a mesh (12 a box).
- Textures: one 2048 x 2304 sheet (the 256 rows under 2048 are the damage rows, Yasin 3 Dec: "add row") and ONE material a district; signs on a sharp sheet of their own (1024, 100 texels a metre);
  ONE colour read a pixel; shade is baked into vertex colour (no normal map, no roughness map, no second glow read).
- Sizes: module 3 m, storey 3.3 m, door 1.0 x 2.2 m clear, corridor 1.4 m, stairs 0.17 / 0.28, ramps 1 in 12.
- Heights of tops a player can stand on or grab: only 0.15; 0.45; 0.90-1.00; 1.30; 1.80-2.00; 2.40; 2.80; or 3.20 m and
  up (not climbable). The bands (walk over, high step, vault, mantle, grab and climb, jump and grab, wall run) are in the
  table too, and each edge mark names its band.

## Spec of a street front (`specs/fronts/*.json`)

A front stands IN a street wall: its width is a whole number of 3 m bays, it touches its neighbours, so its party walls
have no faces (only the part above a lower neighbour), its back is plain.

| key | meaning |
|---|---|
| `name`, `about` | the model's name; one line on what it is |
| `kind` | `"front"` or `"corner"` |
| `district` | the sheet: `"oldquarter"` |
| `bays`, `storeys`, `depth` | width in 3 m bays; 2 to 4 storeys of 3.3 m; depth in metres |
| `facade`, `u_bay` | the wall strip (`F_brick`, `F_stucco`, `F_green`, `F_ochre`) and which of its 8 painted bays comes first |
| `back` | the plain back wall strip (`P_brick`, `P_stucco`) |
| `ground` | one entry a bay: `shop`, `door`, `shopdoor`, `doorc`, `hatch`, `wall`, `ledge` |
| `uses` | what each bay is: `cafe`, `bakery`, `market`, `books`, `pharmacy`, `barber`, `bar`, `shop`, `bank`, `hotel`, `theatre`, `tickets`. It picks the room behind the glass and the hint for the sign |
| `awnings`, `lamps` | lists of bays |
| `balconies` | list of `[storey, bay]` |
| `arcade` | `true`: the ground floor stands back 2.4 m behind piers |
| `parapet`, `crown` | parapet 0.45 or 0.9 m; `flat` or `pediment` |
| `top` | `"paint"` (default): the roofline is paint - cornice one flat quad, roof one lid, relief only up to the third floor. `"relief"`: the old projecting cornice and parapet |
| `rooms` | `false` turns the rooms behind the upper windows off (the painted window of the strip shows) |
| `party` | `{left, right, back}`: the neighbour's height in metres the model is made for |
| corner only | `side` (`right` / `left`), `side_bays`, `side_ground`, `side_uses`, `side_awnings`, `side_lamps`, `side_balconies` |
| `tints` | `{region: "#rrggbb"}`: a colour multiplied into a region through vertex colour (shop paint, doors, awnings, trim) |
| `gradient` | `[bottom, top]` brightness of the whole front by height (default `[0.84, 1.0]`) |
| `ground_style` | `{pier, door, trim, frame, awning}`: which card or swatch the ground floor uses |
| `walls` | `"tiles"` (default: a quad a storey, plain read) or `"wrap"` (comparison only, see below) |
| `budget`, `class` | overrides the table for one model: say why in `about` |

**Where the triangles go.** Every storey above the ground floor is one quad on a painted strip. The ground floor is
geometry, because that is where the player looks: piers, shop glass set back, real door openings (a hole in the wall and
in the collision, a lobby stub behind, the leaf a node of its own), hatch, ledge, sign band, awnings with stays, lamps.
What is left goes into relief on floors 2 and 3 (sills, hoods, strings, balconies, room windows), the lower floor first.
Every feature has a priority; `fit()` drops the least seen first and the report lists what it dropped. Roofs and tops
get as few triangles as possible (Yasin, 3 Dec: "keep roofs and tops ... with as little triangles as possible, give all
their detail by textures, keep the triangles for lower floors").

## What a model's glb holds (the marks format)

Frame of the glb: x along the street, y up, z toward the street (the front faces +z); metres.

| node | what |
|---|---|
| `<name>` | the model: one mesh, one material. extras: `kind, class, front_m, w, d, top, storeys, party, street_sides` |
| `door_<i>` | the leaf of a door that opens: 4 triangles, the model's material; the node's origin is the hinge; the game swings it about +y |
| `shadow` | the shadow box: 10 triangles (four walls and a top, no bottom), no material, 5 cm inside the walls |
| `shadow_thin_<i>` | a thin shadow box of an awning, a marquee or the storeys over an arcade: 10 triangles each |
| `col` | the collision boxes as one mesh; `extras.boxes = [{lo, hi, base, what}]` so the game makes box shapes without reading the mesh |
| `mark_<kind>_<i>` | a mark: an EMPTY node at the mark's place, the rest in extras |

Marks ("the game reads the marks; it never searches for them"):

| kind | extras |
|---|---|
| `door` | `normal` (the way out), `w`, `h`, `opens`, `leaf` (the leaf's node), `hinge`, `use` |
| `sign` | `normal`, `w`, `h`, `type` (fascia, blade, plate, marquee, marquee_side, neon), `sign` (a region of the sign sheet that fits), `two_sided` |
| `lamp` | `normal` (the way the light looks), `what` |
| `people` | `type` (doorway, window, bench, counter, counter_staff, queue), `normal` or `dir`, `places` / `seats` |
| `edge` | `to` (the other end), `height`, `band` (the move for that height), `what`; a roof edge also `from_roof`, `band_from_roof` |

The material (`nk_<district>`) names `kit_one.gdshader` in its extras. Vertex colour holds the baked shade (rgb) and the
night-light switch of the face (alpha). UV2 is used only by windows onto rooms (below).

## The textures

**Sheets** (in `assets/coronado_kit/textures_q/newkit/`, each with a `_layout.json` of its regions):

| sheet | size | holds | PNG | ETC2 | ASTC 6x6 |
|---|---|---|---|---|---|
| `oldquarter_color.png` | 2048 x 2304 | 69 regions, 85.3 texels a metre: 4 wall strips of 8 bays, 2 back walls, cornice, string, fascia, riser, awning, coping, doors, piers, ground windows, lamp, plate, roof, rail, 10 shop rooms, 12 flat rooms (2 of them burnt out), swatches; in the rows under 2048 the damage block: a rubble card, the inside of a wall laid open, the side of a heap, a broken wall in section, a broken floor edge, charred timber | 3.31 MB | 6.0 MB (3.0 without alpha) | 2.67 MB |
| `signs_a1_color.png` | 1024 x 1024 | 39 signs at 100 texels a metre (boards, blades, open / closed, marquees, neons), 16 words | 0.34 MB | 1.33 MB | 0.59 MB |

(Sizes with mip maps; ETC2 and ASTC are worked out from the format, not measured from an export.)

- **Alpha of the district sheet is the night light**: where a painted window, lamp or room is lit, alpha says how much.
  It costs memory in ETC2 (5.33 against 2.67 MB); ASTC 6x6 is 2.37 MB either way.
- **One read a pixel**: `kit_one.gdshader` reads the sheet once. Day colour = that read x vertex colour. Night glow =
  the same read's alpha x the face's switch (vertex alpha).
- Known: on the sign sheet the letters of `W_pharmacy` are 25 px high, under the table's 28 px (the word is too long for
  the board).

**The painter's rules** (Yasin, 3 Dec: "we need artist level textures, this is the only place we can give detail with
these triangle limits"). From a short study of hand-painted game textures; the tool follows them in `ag_sheets.py`:
1. One fixed light for the whole sheet: from the upper left. Every reveal, sill and bolt is lit and shaded by it.
2. Shade turns cool, light turns warm (never grey shade): `tint()`.
3. Detail in three sizes: big (large soft patches, and a brightness run over the whole front by height), medium (things
   on the wall: pipes, tie plates, vents, flower boxes, stains under sills), small (bricks, grain, chips).
4. Painted contact shadows under everything that stands proud, and worn, lighter edges.
5. Variety: the 8 bays of a strip are 8 different windows (curtains, blinds, plants, open, lit or dark).
6. No texture is shrunk from a photo or an old texture; flat colours are broken by slight hue shifts.

Sources: 80.lv "Hand-Painted Texture Guide from VSQUAD"
(https://80.lv/articles/001agt-hand-painted-texture-guide-from-vsquad/); Mitchell, Francke, Eng, "Illustrative
Rendering in Team Fortress 2" (https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf);
80.lv "Crafting a WoW Diorama" (https://80.lv/articles/002mrs-crafting-a-wow-diorama-textures-painting-lighting);
Lettier, "How to create hand-painted textures without painting"
(https://medium.com/@lettier/how-to-create-hand-painted-textures-without-painting-aa7374fef815); Creative Bloq, "How to
add textures to a basic game environment" (https://creativebloq.com/3d/how-add-textures-basic-game-environment-41514700/2);
Polycount, mobile building textures (https://polycount.com/discussion/comment/2484782).

**Rooms behind the glass** (Yasin, 3 Dec: "can we automate it to produce parallax effect indoors" and "store fronts need
this treatment too ... as varied as possible and detailed as possible"). `ag_rooms.py` paints each room as a small
picture of a box seen from the front (back wall = the middle half of the tile); the shader finds where the eye's ray
hits the box and reads that one pixel. So a room shifts as the camera moves, with still only ONE read a pixel.
- 10 shop rooms (cafe, bakery, market, books, pharmacy, barber, bar, clothes, bank, lobby), chosen by the bay's `uses`;
  one shop in seven is shut (dark at night). Shop glass costs no extra triangle.
- 10 flat rooms (living room, bedroom, kitchen, study, dining room, office, stair hall, store room, music room, studio)
  behind the windows of floors 2 and 3: 2 triangles a window, dropped first when the budget is tight (then the painted
  window of the strip shows). Arched windows get a room only below the spring line.
- The shader also draws the frame and glazing bars, a curtain (drapes, blind or net, 6 colours), a sky reflection that
  grows at glancing angles, and lights the room at night.
- How a window says what it is: `UV` = 0..1 across the window. `UV2.x = (px*0.5+0.5)*0.96+0.02 + 2*room`,
  `UV2.y = (py*0.5+0.5)*0.96+0.02 + 2*code`, `code = 1 + bars(0..3) + 4*curtain(0..3) + 16*lit + 32*colour(0..5)`;
  room 0..9 = flats, 32+k = shops. A face is a window when `UV2.y >= 2`. Vertex colour of a window = its curtain colour.
- The game must set the shader's `room_grid`, `room_tile`, `room_cols`, `room_m`, `shop_grid`, `shop_tile`, `shop_cols`,
  `shop_m`, `room_far` from the `rooms` part of `oldquarter_layout.json` (the tool's renderer does: `_one_material`).
- **Cost, not measured on a phone**: window pixels do more maths, use `textureGrad`, and their read depends on that
  maths (a "dependent read"). Wall pixels are as cheap as before.

**Tiles against wrap.** `"walls": "tiles"` (default) is a quad a storey and a plain read. `"wrap"` makes a wall one
polygon and lets `kit_one_wrap.gdshader` wrap its rows with `textureGrad`. Each report gives both counts under `walls`
(the six starter models: wrap would save 20 to 40 triangles a model). Wrap has no rooms. It is there for a phone
comparison only.

## The checks, and what each cannot see

`ag_gate.py` reads the WRITTEN glb back and checks it. A FAIL fails the run. Its self-test breaks a good model in 20
ways (a damaged form in 8 ways of its own) and each break must be caught; run it after any change to a check:
`python3 tools/assetgen/ag_gate.py <glb> <spec>`.

| check | what it checks | what it cannot see |
|---|---|---|
| `budget` | triangles (door leaves included) against the table | whether they are spent where the eye is |
| `share` | share of the budget used; a WARNING under 80 % | it is a share, not a judgement of the look |
| `collision` | number of collision boxes against the table | how closely the boxes follow the mesh |
| `module` | front (and a corner's side) on the 3 m module; the front wall runs 0 .. width | that every bay inside is on the grid |
| `party` | no face in a party plane looking at the neighbour, below the neighbour's height or the first-floor line (3.3 m), whichever is lower | a part sticking a few cm into the neighbour; whether the neighbour really is that high. End faces of parts in front of the building line (sign band, string) are kept and counted |
| `doors` | each opening door: 45 rays through a 1.0 x 2.2 m opening hit nothing; no collision box in it; the leaf is its own node | that a person can turn in the lobby stub behind; the leaf swinging |
| `marks` | door, sign, people and edge marks exist, each is a node of the file; each edge lies on a collision top | whether a sign or an awning hangs in the way of a grab |
| `heights` | tops of collision boxes and marked edges are on the listed heights | a top half covered by another box is taken as covered |
| `shadow` | the box: 10 triangles, closed top, no bottom, 5 cm inside the walls; thin boxes 10 each | light leaking in the game's shadow pass |
| `material` | one material, one sheet, one read declared | the game builds the real material; the one read is not measured on the phone |
| `old_kit` | sheet and layout lie in `textures_q/newkit/`; no tints from an old model | a later hand edit of the glb, or what the game loads |
| `rooms` | each window names a room the sheet holds; on a burnt-out or blown form every upstairs window names a burnt room | how the room looks through it |
| `form` | a damaged form only: no more triangles than its whole form; drawn mesh, collision and what touches the ground inside the whole form's outline (all measured in the file); the file name fits the form | whether two forms read as one building breaking (the forms sheet is for that); what the game does with people inside |

On a damaged form `budget` is the whole form's triangle count, `share` is not asked, `marks` asks for the kinds of
`damaged_forms.marks_kept` and refuses the others, and a ruin needs no door.

No check sees how a model LOOKS. Yasin judges pictures; the tool gives him numbers and the picture.

The old path keeps its own checks (`ag_check.py`, `ag_tower.check`) and the regression check: `ag_regress.py` builds
the 105 old models and compares triangles, vertices, triangles by part, collision boxes, what was dropped and every
check's text with `regress/baseline_e8f51772b.json`. It
must print `0 differences: PASS`.

## The damaged forms (staged destruction)

Yasin, 3 Dec: "i want destruction in real sense ... buildings shouldnt switch suddenly from fine to ruined". Every
street front is built in seven forms from the one spec, each a further stage of the one before. `ag_run.py` writes them
all into the model's folder; a spec may list its own under `"forms"` (`[]` for none). A `relief` top or `wrap` walls
have no damaged forms.

| form | file | what it is |
|---|---|---|
| whole | `name.glb` | the building |
| burnt, first stage | `name_burnt_a.glb` | the SAME mesh; about a third of the windows broken and black, light soot |
| burnt out | `name_burnt_b.glb` | the SAME mesh; every window broken, soot over every window, no light at night |
| blown open 1 | `name_blown_a.glb` | a bite out of the top storey at one end (a corner: at the street corner) |
| blown open 2 | `name_blown_b.glb` | the bite wider and a storey lower; what fell lies in the shop bays under it |
| blown open 3 | `name_blown_c.glb` | all but one quarter gone above the ground floor, through the whole depth |
| ruin | `name_ruin.glb` | the ground-floor walls whole to 3.3 m, no roof, a heap in steps inside, every opening stove in |

Rules every form keeps (checked by `form` and the other checks, on every form):

- never more triangles than its whole form (the whole form's count is its budget); the same sheet, the same material,
  one read a pixel;
- its own collision boxes, shadow box (10 triangles, plus thin ones under what still stands) and marks;
- **the ground-floor walls stay whole to 3.3 m on every outer side; no rubble outside the walls**; nothing drawn,
  solid or lying on the ground outside the whole form's outline, so streets and walk lines do not change;
- every top and edge on the height bands; a rubble heap is steps of 0.45 m, each with its edge mark;
- **every building, the whole form too, has plain faces on its side and back walls above 3.3 m**, because a
  neighbour's ruin uncovers them (one quad a storey a side, inside the budget: where it is full the fitter leaves out
  one small feature more). Below 3.3 m a party wall has none.

How the fire is made without a triangle or a texture read: a window's second uv names its room and its pane, so a
broken window is the same quad pointed at a burnt room with pane colour 7 (the shader then draws only teeth of glass
at the frame); soot is in the vertex colours, and a storey strip whose `UV2.y` lies in 1..2 gets soot from each
window's head from the shader (`soot_colour`, `soot_window`, `soot_half`). A blown form's cut walls, floors and heaps
use the damage rows; heaps are tinted with the building's colour.

The switches (`budgets.json` `damaged_forms`), all following Yasin's ruling of 3 Dec on the plan's destruction points
(relayed by the plan's session; plan sections 6 and 7.19) and kept as switches so a later word of his is one edit:

| key | now | means |
|---|---|---|
| `forms` | six | which forms are built, in order |
| `names` | `burnt_a` .. `ruin` | the file endings. The plan's gate refuses a number after a form word, so stages are letters |
| `side_faces_from_m` | 3.3 | side and back walls have faces above this line; `null` = only above the neighbour |
| `ruin_walls` | `ground_floor` | `stubs` = low broken walls and a heap on the ground: against the ruling, switched off |
| `ruin_doors` | `blocked` | a ruin has no room, no door mark, its doorways stove in |
| `marks_kept` | table | the kinds of marks a form carries. Burnt-out and blown: door, sign, lamp (signs and lamps carry `dead: true`), edge. Ruin: edges only. This is the tool's reading of "the places that are still there" |
| `burnt1_broken_share` | 0.34 | share of windows broken in the first burnt stage |

Each form's `report_<ending>.json` holds what `report.json` holds, plus `form`, `whole_form`, `whole` (the whole
form's triangles and outline) and `windows_broken`. The main node's extras carry `form` and `whole_form`; a ruin's
`top` is its real top.

Measured on the six starter models (triangles / collision boxes / marks):

| model | whole | burnt_a | burnt_b | blown_a | blown_b | blown_c | ruin |
|---|---|---|---|---|---|---|---|
| oq_front_a | 478 / 10 / 22 | 478 / 10 / 22 | 478 / 10 / 18 | 475 / 13 / 24 | 472 / 13 / 23 | 406 / 12 / 18 | 284 / 4 / 4 |
| oq_front_b | 474 / 15 / 24 | 474 / 15 / 24 | 474 / 15 / 19 | 472 / 18 / 25 | 458 / 18 / 25 | 370 / 17 / 19 | 262 / 11 / 5 |
| oq_front_c | 469 / 18 / 24 | 469 / 18 / 24 | 469 / 18 / 19 | 456 / 21 / 25 | 426 / 21 / 24 | 368 / 12 / 18 | 284 / 4 / 4 |
| oq_front_d | 472 / 10 / 20 | 472 / 10 / 20 | 472 / 10 / 17 | 461 / 13 / 23 | 470 / 13 / 22 | 385 / 12 / 17 | 284 / 4 / 4 |
| oq_corner_a | 946 / 16 / 41 | 946 / 16 / 41 | 946 / 16 / 31 | 945 / 19 / 38 | 855 / 18 / 35 | 776 / 18 / 33 | 536 / 4 / 5 |
| oq_large_a | 959 / 20 / 54 | 959 / 20 / 54 | 959 / 20 / 44 | 935 / 23 / 50 | 951 / 23 / 41 | 766 / 21 / 31 | 498 / 4 / 4 |

What is NOT there, said plainly:

- No scaffold form (ruled out). No broken forms of props, trees, walls or fences and no car wrecks: this tool makes
  buildings only.
- Windows that are PAINT on the wall strip (above the third floor, on a wall bay, on a standing fragment) stay painted
  glass on a burnt form; only soot darkens them.
- The inside of a wall laid open is painted at 49 texels a metre upward (the facade has 85): the rows were not there
  for more.
- The drawn sloping side of a heap step lies up to 0.4 m outside that step's collision box (inside the building).
- The soot and broken-glass maths in the shader add no texture read; their cost on the phone is not measured.
- No check sees whether the swap from one form to the next reads well. `ag_proof.py` makes
  `damaged_forms_sheet.jpg` (every model, every form, by day, three-quarter and at night) for Yasin to judge.

## Files

| file | what |
|---|---|
| `budgets.json`, `ag_budget.py` | the one table; reading it, the height bands |
| `ag_front.py` | the street-front and corner builder |
| `ag_newkit.py` | builds a new-kit model: mesh, shade, glb, report, gate |
| `ag_marks.py` | marks, shadow boxes and collision boxes into the glb |
| `ag_gate.py` | the checks of the new kit and their self-test |
| `ag_sheets.py`, `ag_rooms.py`, `ag_signsheet.py` | the painters: district sheet, rooms, sign sheet |
| `kit_one.gdshader` | the new kit's material: one read, night light, rooms behind windows |
| `kit_one_wrap.gdshader` | comparison only |
| `ag_mesh.py`, `ag_vec.py`, `ag_fonts.py` | geometry, the fitter, vertex-colour shade, glb in and out; vectors; fonts |
| `render/ag_render.gd`, `ag_proof.py` | pictures (street, three-quarter, night, door open, marks, pavement) and the sheets for Yasin: the starter kit, the texture pages, the damaged forms side by side |
| `ag_run.py` | runs any spec (new or old) |
| old path | `ag_house.py`, `ag_tower.py`, `ag_grid.py`, `ag_dress.py`, `ag_check.py`, `ag_textures.py`, `ag_texmaker.py`, `kit_q.gdshader`, `ag_sheet.py`, `ag_compare.py`, `catalog_sd.py`, `ag_regress.py`, `regress/`, `RESEARCH.md` |

## Not in this job, and how each could be added later

- **Props** (small 40, medium 120, large 300 triangles): a new kind in `ag_newkit.py` on the same district sheet, with
  cards for its faces; budget classes are already in the table. Tops must be on the listed heights (the `heights` check
  works on any model with a `col` node).
- **Walls and fences** (8 triangles a 3 m run): a run kind on the 3 m module with a post at every joint and edge marks.
- **Cars**: their own sheet and budget class; the mesh tools and the glb writer serve, the builder does not exist.
- **Trees** (250): crossed cards on a foliage region; needs alpha cut-out, which the one-read material does not have.
- **Trimming people**: not a job for this tool (skinned meshes); only the budget table could be shared.
- **Walk-in rooms**: the door marks, the lobby stub and the leaf node are the hooks; a room would be its own model
  behind the door. The parallax rooms are pictures, not places.
- **Landmarks** (2,500, own 1024 sheet): `class: "landmark"` builds a front today (tried once), but its triangles
  stay at 40 a metre unless the spec sets `budget`; free shapes (towers, domes) need a new builder. The old tower builder is on the old path and the old sheets, so it does not count.
- **More districts**: a new `district_layout` and painters in `ag_sheets.py`, a new entry in `ag_mesh.ATLASES`; one sheet
  and one material each.
