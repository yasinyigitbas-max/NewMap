#!/bin/bash
# Rebuilds the ship (hull tiers, beam, water curtain, interior) end to end. bash tools/story/run_ship.sh <godot project dir>
# (needs the shark's water_foam and Goo's noise texture: run those first)
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/ship
python3 tools/story/blender/paint_ship.py $D
BLEND_OUT=${BLEND_OUT:-} blender -b --python tools/story/blender/ship_build.py -- $D 2>&1 | grep -E "^(TRIS|WROTE)|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
for t in near mid far; do python3 tools/story/blender/set_glb_import.py $D/ship_hull_$t.glb.import ship=res://$D/ship_mat.tres; done
python3 tools/story/blender/set_glb_import.py $D/ship_beam.glb.import ship_beam=res://$D/ship_beam_mat.tres
python3 tools/story/blender/set_glb_import.py $D/ship_water.glb.import ship_water=res://$D/ship_water_mat.tres
python3 tools/story/blender/set_glb_import.py $D/ship_interior.glb.import ship=res://$D/ship_mat.tres ship_glass_floor=res://$D/ship_glass_floor_mat.tres
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/ship_atlas.png.import $D/ship_below_placeholder.png.import
rm -f "$GP"/.godot/imported/ship_*.glb-*
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/ship_scenes.gd 2>&1 | grep -E "SHIP_SCENES|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 400x300 \
  -s res://tools/story/preview/ship_sheet.gd -- --out=res://$D/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
