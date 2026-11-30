#!/bin/bash
# Rebuilds the shark end to end: textures -> Blender -> Godot import -> scenes -> preview sheets.
#   bash tools/story/run_shark.sh <godot project dir that links assets/story and tools>
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/shark
python3 tools/story/blender/paint_shark.py $D
BLEND_OUT=${BLEND_OUT:-} blender -b --python tools/story/blender/shark_build.py -- $D 2>&1 | grep -E "^(TRIS|CLIPS|WROTE)|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
python3 tools/story/blender/set_glb_import.py $D/shark.glb.import shark=res://$D/shark_mat.tres shark_wake=res://$D/water_foam_mat.tres
python3 tools/story/blender/set_glb_import.py $D/shark_fin_far.glb.import shark=res://$D/shark_mat.tres
python3 tools/story/blender/set_glb_import.py $D/splash.glb.import splash=res://$D/water_foam_mat.tres
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/shark_atlas.png.import $D/water_foam.png.import
rm -f "$GP"/.godot/imported/shark*.glb-* "$GP"/.godot/imported/splash.glb-*     # Godot does not always see a changed .import
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/shark_scenes.gd 2>&1 | grep -E "SHARK_SCENES|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 360x270 \
  -s res://tools/story/preview/shark_sheet.gd -- --out=res://$D/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
