# Indoor props v2: work in progress, NOT used by the game (2 Dec 2026)

Remakes of the 16 most-placed kit indoor props (page I), asked for by Yasin ("they look very bad"). Nothing points at
this folder: the rooms still use `props/indoor/`, and the locked room scenes hold their own copies of the old meshes.
Yasin's verdict on this first pass: "some are better but some are worse". The next steps wait on his answers
(which ones are worse; a new texture page of ~3-4 MB loaded with rooms; whether CC0 models/textures may be used).

- Built by `tools/story/blender/indoor_v2_build.py` (Blender 5.3): primitives with bevels and smooth shading, page I's
  trims and flat swatches, AO baked into the vertex colour (the kit shader takes its hue and half its darkness). Same
  names, origins, facing (+Z) and footprints (within ~2 cm; the plant's leaves reach 5 cm wider) as the old props;
  the old collision files still fit. Material: the old glb's page I material copied in (no textures embedded).
- Pictures: `preview/old_vs_new_1.png`, `old_vs_new_2.png` (each prop with the rooms' shader at wear 0.2),
  `room_old_vs_new.png` (one room furnished both ways: props 14,381 -> 15,428 triangles before the bench was cut),
  `waiting_bench_472.png`. Made with `tools/story/preview/indoor_props_sheet.gd` and `indoor_room_compare.gd`.
- Not checked: the room checker, the phone, collision against the new shapes.

| prop | old tris | new tris | cap |
|---|---:|---:|---:|
| `cafe_chair` | 494 | 536 | 600 |
| `side_chair` | 380 | 552 | 600 |
| `restaurant_table` | 756 | 380 | 1200 |
| `cafe_table` | 416 | 556 | 600 |
| `booth_bench` | 524 | 584 | 600 |
| `waiting_bench` | 496 | 472 | 600 |
| `office_chair` | 801 | 1072 | 1200 |
| `potted_plant` | 349 | 498 | 600 |
| `indoor_bin` | 246 | 220 | 300 |
| `cash_register` | 482 | 584 | 600 |
| `shop_counter` | 1044 | 660 | 1200 |
| `bookcase` | 670 | 868 | 1200 |
| `drinks_fridge` | 722 | 704 | 1200 |
| `office_desk` | 1154 | 896 | 1200 |
| `brochure_rack` | 386 | 540 | 600 |
| `display_table` | 1000 | 1028 | 1200 |
