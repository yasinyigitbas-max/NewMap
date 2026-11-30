#!/bin/bash
# Rebuilds the birds end to end: atlas -> Blender (mesh, rig, clips, VAT) -> Godot import -> scenes -> preview sheets.
#   bash tools/story/run_birds.sh <godot project dir that links assets/story and tools>
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
python3 tools/story/blender/paint_bird_atlas.py assets/story/birds/bird_atlas.png
BLEND_OUT=${BLEND_OUT:-} blender -b --python tools/story/blender/bird_build.py -- assets/story/birds 2>&1 | grep -E "^(TRIS|CLIPS|VAT|WROTE)|Error|error|Traceback|assert" || true
python3 tools/story/blender/write_bird_mats.py assets/story/birds
python3 tools/story/blender/set_glb_import.py assets/story/birds/bird_near.glb.import bird=res://assets/story/birds/bird_mat.tres
python3 tools/story/blender/set_glb_import.py assets/story/birds/bird_far.glb.import bird=res://assets/story/birds/bird_flock_mat.tres
rm -f "$GP"/.godot/imported/bird_*.glb-*     # Godot does not always see a changed .import
godot --headless --path "$GP" --import 2>&1 | grep -iE "^(ERROR|SCRIPT ERROR)" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/bird_scenes.gd 2>&1 | grep -E "BIRD_SCENES|ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 320x320 \
  -s res://tools/story/preview/bird_sheet.gd -- --out=res://assets/story/birds/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
