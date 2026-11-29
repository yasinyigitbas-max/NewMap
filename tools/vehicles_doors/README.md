# Real doors for the old cars, and the parallax cabin

Yasin, 27 Nov: "make the doors off the existing cars truly openable"; "we don't have a real cabin, is it possible to
make the cabin look like it exists with some parallax effect?". The Sakura is done first: its two front doors only (no
bonnet or boot yet).

## What it does
- The car's own body mesh is cut along its door lines (read off the panel gaps in the car's AO map). Every triangle of
  the side skin that crosses the outline is clipped exactly; new vertices take position, normal, tangent and both UV
  sets from their edge, so paint, gap lines and the car maps carry on across the cut. Shut, the car looks as before.
- Each door gets a 5 cm thickness, a dark inner card and an edge strip; the body gets a 6 cm jamb round the opening.
  Each door is its own mesh in its hinge's frame (origin = the hinge, front edge, vertical axis).
- The cabin is not modelled. The glass shows it by interior mapping (`vehicles/car_paint.gdshader`, `cabin_*`): the view
  ray goes into the cabin box and samples a picture of a cabin where it leaves the box, so it moves with the camera.
  The picture (`<car>_cabin.png`, six 90-degree views packed 3 x 2) is rendered by `cabin_cube.py` from the car's own
  shell plus seats, dash, steering wheel and floor that exist only in the picture.
- An open door shows the same picture on an inward-facing cabin hull (`<car>_q_cabin.res`, `vehicles/cabin_box.gdshader`),
  drawn only while a door is open.

## Files (per car, `vehicles/models/`)
| file | what |
|---|---|
| `lod/<car>_q_body.res` | unchanged: the whole body (the traffic still draws this) |
| `lod/<car>_q_body_cut.res` | the body with the door openings and jambs; metas `wheels`, `cartex`, `doors` (hinge, max angle per side), `cabin` (box) |
| `lod/<car>_q_door_l.res`, `_door_r.res` | the doors, each in its hinge frame |
| `lod/<car>_q_cabin.res` | the cabin hull seen through an open door |
| `cartex/<car>_cabin.png` | the cabin picture |

`CityCar` (native/src/city_car.cpp, `fit_doors`, `door_pose`) uses them when all are there: `set_door` swings the
driver's door (left, +x), new `set_door_right` the passenger's, `has_real_doors()`. Other models: unchanged (the
shader's door).

## Rebuild (per car; numbers in `cut_doors.py` CARS and `cabin_cube.py` CABIN)
1. `godot --headless --path <project> -s mesh_dump.gd -- res://vehicles/models/lod/<car>_q_body.res <dump>`
2. `python3 cut_doors.py <dump> <cut_dir> <car>`
3. `blender -b -P cabin_cube.py -- <cut_dir> <car> <cut_dir>/<car>_cabin.png`
4. `godot --headless ... -s mesh_pack.gd -- <cut_dir>/<car>_body res://.../<car>_q_body_cut.res <cut_dir>/<car>_doors.json`,
   the same for `<car>_door_l`, `<car>_door_r`, `<car>_cabin` (-> `_q_cabin.res`)
5. Test: `godot --path . --rendering-method mobile --resolution 960x540 -s res://tests/car/test_real_doors.gd`
   (RESULT PASS and `OUT/real_doors_strip.png`). Review picture: `review/sakura_real_doors_strip.png`.

`build_linux_cloud.sh`: builds the native module for Linux in a cloud session (godot-cpp 4.5 at 27d9dd2 built once
with scons in /opt/native_tools); Yasin's PC keeps using `native/build.sh`.

## Not done / not checked
- Only the Sakura; only the front doors. The other 11 cars need their door outlines drawn (one list per car).
- Dents (`hit`) are drawn on the body only, not on the door meshes.
- The doors have no collision of their own (an open door passes through walls and people).
- Getting in (`test_car_entry.gd`) uses the driver's door through `set_door`; not re-run here (needs the player's
  clips). Nothing in the game opens the passenger's door yet.
- Two more draw calls per car with real doors (each door has its own material for its glass's cabin frame), one more
  while a door is open. Not measured on the phone.
- Tested in a cloud Godot 4.7.2 with the Compatibility renderer (no Vulkan here), not the Mobile renderer.

## 28 Nov: door depth, far wheels
- `cut_doors.py`: a door takes only what lies within `depth` (0.20 m) of the car's outer skin at that point of the side
  view (an outer-x grid, 4 cm cells). With the cabin modelled, the old `|x| > skin_x` also took seat bolsters and the dash's
  ends and the flat card went behind the deepest of them: half-metre black slabs beside every open door. The card is now
  the door's outward skin pushed in 8 cm (hidden behind the door's own modelled trim).
- `install_car.py`: the light model's wheels carry UV2.x = 10 + k; `traffic_car.gdshader` turns them about their hubs
  (`wheel_hub[4]`, from the body mesh's wheels meta) by the row's custom x (roll) and y (steer), set by
  `CityTraffic::mid_wheels`. No wheel batch at 22-85 m, no extra draw.

## 29 Nov: crash parts, cabin light, see-through windows
- `zh_build.py` tags the bonnet, boot lid and bumpers by their source objects (face attribute `dmg`) and dumps each alone
  (`<id>_part_<name>`); `cut_doors.py` lifts them out of the CityCar body and writes each about its pivot (bonnet / boot lid:
  the edge by the windows, axis x; bumper: its left end, axis z); `city_car_parts.cpp` makes them loose, then off.
- The AO bake: the high model's glass and the game mesh itself cast no rays (the cabin had baked black); the colour map keeps
  only part of the AO (`0.6 + 0.4 AO`), the ORM map has it for the shader.
- `install_car.py` puts the windows of the CityCar meshes (`_q_body_cut`, `_q_door_l/r`) last, `mesh_pack.gd --glass_from`
  makes them surface 1 (meta `glass_surface`); CityCar draws it with `vehicles/car_glass.gdshader` (the car material's code,
  `car_paint.gdshaderinc`, alpha-blended). The traffic's meshes keep one opaque surface.
- (29 Nov) The front doors are crash parts too (`city_car_parts.cpp`, `door` >= 0): a side blow loosens one (it hangs
  open and swings: out in a turn, trailing as the car speeds up, shut on braking; swung right out above 20 m/s it tears off),
  a harder one tears it off. While the driver gets in or out the door is in his hand. A blow is known by its direction only,
  so along its face it counts at any place (a side blow reaches a van's door well ahead of the hull's middle).
- (29 Nov) The colour maps' alpha is the paint mask: their imports keep `process/fix_alpha_border=false` (as the trim sheet's
  did). Godot's default filled every alpha-0 texel - the black trim beside the paint - with the paint's grey: white patches.

## 29 Nov (evening): cleaner door insides, the windscreen pillar kept, nothing see-through
Yasin: "can we make the inner side of the doors cleaner? they look like patch work, also the cabin beam in front of the
driver is lost in some of them"; "a part of the door is also invisible". Found and changed in `cut_doors.py`:
- The car is taken as the objects it was modelled from (triangles joined by shared corners). The outer skin is cut along
  the outline as before; an object mostly (80 % of its area, no corner 3 cm out) inside the outline under the side
  window's bottom goes with the door whole (its trim panel); a mirror (its own object, out past the side glass) goes with
  the door whole; every other object stays in the body whole. Before, every triangle within 20 cm of the skin inside the
  outline was clipped into the door: the dash's end, the pillar's trim and seat bolsters swung out with it in pieces.
- The windscreen pillar: the outlines run along the windscreen's edge and cut the pillar in two. Over the outline's front
  corner, ahead of the side glass's front edge (read at each height from the side panes), the faces not turned outward
  stay in the body; so do the skin's faces turned to the cabin more than 6 cm in.
- The door's inside: under the window, ONE smooth card (a 3 cm height grid of the outer panel, 8 cm in, the mirror and the
  handle filtered out, clipped exactly to the outline, a clean hole for the window, a reveal along its bottom); the frame
  over it a copy of its own skin 2 cm in; the corner ahead of the window, under the mirror, 1 cm in (a deeper card stood
  in front of the pillar from the seat). The old card was the whole outer skin pushed in: every fold, lip and the mirror.
- Winding: Godot's front faces are clockwise. The new faces, and the edge strip and the jamb (from before: half of them
  were back faces), now all face their way: the body's frame round an open door had holes, the door's edge too.
- The body's skin over the side windows' bottom (the pillars, the roof rails, the roof: sides and roof only) gets a lining
  6 mm in, facing the cabin, in the dark trim texel: from the seat one looked through the pillars' backs.
- `recut_doors.py <ids> --also=stern_g:volt_x`: the build sources are not in the repository; it puts the cut's input back
  together from the INSTALLED meshes (the cut's own faces carry one dark texel on every corner: dropped; the doors moved
  back by their hinges), cuts again, splits the glass out as install_car.py does and writes the three meshes back with
  their metas. Always from the committed meshes (`git checkout -- vehicles/models/lod/` first): run twice it would cut a
  cut. `mesh_dump_all.gd` dumps every surface.
- Checks: `tests/car/door_inner_shots.gd` (per car: the open door's inside, the pillar from the driver's eyes with the door
  shut, the opening with the door hidden), `door_x_ray.gd <id>` (faces coloured by what they are, both sides drawn: what
  each piece is), `review/door_inner_before_after.png` (all 17 cars, before | after). test_car_parts, test_real_doors,
  test_city_car, game test_car_life RESULT PASS; vehicles/car_marks.json measured again: the same within 1-2 cm (the roofs
  6 mm lower: the lining).
- Not seen by any check: how it looks in the phone's light; the van's and the trucks' doors only in these pictures; the
  utility truck keeps a small dark sliver by its pillar (in its model before the cut too).
