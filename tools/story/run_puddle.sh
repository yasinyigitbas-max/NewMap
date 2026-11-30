#!/bin/bash
# Rebuilds the puddle and the hats. bash tools/story/run_puddle.sh <godot project dir>   (Goo first: it shares Goo's material)
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/puddle
python3 tools/story/blender/paint_hat.py $D
BLEND_OUT=${BLEND_OUT:-} blender -b --python tools/story/blender/puddle_build.py -- $D 2>&1 | grep -E "^(TRIS|CLIPS|WROTE)|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
python3 tools/story/blender/set_glb_import.py $D/puddle.glb.import goo=res://$D/puddle_mat.tres
python3 tools/story/blender/set_glb_import.py $D/hat_cap.glb.import hat=res://$D/hat_mat.tres
python3 tools/story/blender/set_glb_import.py $D/hat_fedora.glb.import hat=res://$D/hat_mat.tres
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/hat.png.import
rm -f "$GP"/.godot/imported/puddle.glb-* "$GP"/.godot/imported/hat_*.glb-*
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/puddle_scenes.gd 2>&1 | grep -E "PUDDLE_SCENES|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 320x320 \
  -s res://tools/story/preview/puddle_sheet.gd -- --out=res://$D/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
