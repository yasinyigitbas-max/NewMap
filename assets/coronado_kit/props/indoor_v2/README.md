# Indoor props v2 (page I2): remakes, NOT used by the game yet (2 Dec 2026)

Remakes of the 16 most-placed kit indoor props, asked for by Yasin ("they look very bad"). Nothing points at this
folder: the rooms still use `props/indoor/`, and the locked room scenes hold their own copies of the old meshes.
Swapping them in needs Yasin's word, then `lock.py unlock ... --by=Yasin`, a rebuild, the room checks and a relock.

## How they are made
`tools/story/blender/indoor_i2_build.py` (Blender 5.3; Yasin: "yes to the texture page, dont use CC0 models", so
nothing is downloaded):
- every prop is built twice: a detailed version (bevels, cushions, joints, bolts and screws, single books and
  bottles, keyboard keys) with procedural materials, and a game version under its triangle cap;
- colour, normals, AO, roughness and metalness of the detailed version are baked onto the game version's own tile of
  page I2 (`assets/coronado_kit/atlases/props_i2_color.png` 2048 x 1024, `_normal` 1024 x 512, `_orm` 512 x 256
  (R AO, G roughness, B metal); about 3.5 MB on the phone, loaded with the rooms like page I);
- `compose_i2.py` writes the page from the bake layers; the glbs point at it by relative uri (no images embedded);
- same names, origins, facing (+Z) and footprints as the old props; the shop counter faces like the old one
  (customer side +Z, staff side -Z).

The build stops a prop when (Yasin 2 Dec, on the café chair: "pieces floating in air", "clipping into the metal
bars and arent connected to the bar with bolts"):
- a part is not joined, through other parts, down to the floor (`--check` runs only this and the cap);
- it is over its triangle cap.
`CUTS` lines list parts of different materials whose faces cut through each other (fixings under 3.5 cm left out).
Most are parts resting flat on each other or joints that are meant to be there, so they are read by eye; the pictures
are the final check.

`indoor_v2_build.py` (the first pass on page I) writes to the same files: do not run it again.

## The props
| prop | old tris | new tris | cap | detailed tris | tile |
|---|---:|---:|---:|---:|---|
| `cafe_chair` | 494 | 484 | 600 | 6,236 | 256x256 |
| `side_chair` | 380 | 352 | 600 | 16,072 | 256x256 |
| `restaurant_table` | 756 | 236 | 1200 | 3,228 | 256x256 |
| `cafe_table` | 416 | 544 | 600 | 4,064 | 256x256 |
| `booth_bench` | 524 | 552 | 600 | 58,280 | 512x512 |
| `waiting_bench` | 496 | 508 | 600 | 7,240 | 256x256 |
| `office_chair` | 801 | 1016 | 1200 | 20,096 | 256x256 |
| `potted_plant` | 349 | 564 | 600 | 18,468 | 256x256 |
| `indoor_bin` | 246 | 288 | 300 | 1,696 | 256x256 |
| `cash_register` | 482 | 508 | 600 | 6,240 | 256x256 |
| `shop_counter` | 1044 | 548 | 1200 | 9,032 | 512x512 |
| `bookcase` | 670 | 404 | 1200 | 21,844 | 512x512 |
| `drinks_fridge` | 722 | 784 | 1200 | 35,252 | 512x256 |
| `office_desk` | 1154 | 708 | 1200 | 23,276 | 512x512 |
| `brochure_rack` | 386 | 548 | 600 | 7,808 | 256x256 |
| `display_table` | 1000 | 1172 | 1200 | 170,172 | 512x256 |
| all 16 | 9,920 | 9,216 | | | |

The waiting bench is a different design from the old one (beam seating instead of a wooden settee); its footprint is
the same.

## Pictures (`preview/`)
- `i2_old_vs_new_1.png`, `i2_old_vs_new_2.png`: the 13 props done after the pilot, old (left two) and new (right two);
- `i2_pilot_old_vs_new.png`: the pilot (café chair, booth, bookcase);
- `i2_cafe_chair_fixed.png`: the café chair after Yasin's two fixes;
- `i2_room_old_vs_new.png`: one 8 x 6 m room furnished both ways (props 14,381 -> 13,536 triangles).

All of them are drawn with the rooms' own prop shader at wear 0.2 (`tools/story/preview/indoor_props_sheet.gd`,
`indoor_room_compare.gd`). The other pictures (`old_vs_new_*.png`, `room_old_vs_new.png`, `waiting_bench_472.png`) are
of the first pass and are kept for the record.

## Not checked
- on the phone;
- with shadows (the cloud renderer can't draw them);
- the room checker (`check_rooms.gd`);
- collision against the new shapes.
