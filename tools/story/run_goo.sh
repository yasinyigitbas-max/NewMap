#!/bin/bash
# Rebuilds Goo (and its tank) end to end. bash tools/story/run_goo.sh <godot project dir>
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/goo
python3 tools/story/blender/paint_goo.py $D
BLEND_OUT=${BLEND_OUT:-} blender -b --python tools/story/blender/goo_build.py -- $D 2>&1 | grep -E "^(TRIS|CLIPS|WROTE)|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
python3 tools/story/blender/set_glb_import.py $D/goo.glb.import goo=res://$D/goo_mat.tres
python3 tools/story/blender/set_glb_import.py $D/goo_low.glb.import goo=res://$D/goo_mat.tres
python3 tools/story/blender/set_glb_import.py $D/goo_tank.glb.import tank_frame=res://$D/tank_frame_mat.tres tank_glass=res://$D/tank_glass_mat.tres
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/goo_color.png.import $D/goo_noise.png.import
rm -f "$GP"/.godot/imported/goo*.glb-*
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
python3 tools/story/build/write_inherited.py $D/goo_small.tscn res://$D/goo_low.glb goo_small 0.15
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/goo_scenes.gd 2>&1 | grep -E "GOO_SCENES|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 320x320 \
  -s res://tools/story/preview/goo_sheet.gd -- --out=res://$D/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
