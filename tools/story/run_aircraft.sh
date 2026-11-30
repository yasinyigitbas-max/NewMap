#!/bin/bash
# Rebuilds the zeppelins and the jet. bash tools/story/run_aircraft.sh <godot project dir>   (uses the ship's shader)
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/aircraft
python3 tools/story/blender/paint_aircraft.py $D | grep -v "^BRAND"
blender -b --python tools/story/blender/aircraft_build.py -- $D 2>&1 | grep -E "^TRIS|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
for f in $D/*.glb.import; do python3 tools/story/blender/set_glb_import.py $f aircraft=res://$D/aircraft_mat.tres afterburner=res://$D/afterburner_mat.tres >/dev/null; done
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/aircraft_atlas.png.import
rm -f "$GP"/.godot/imported/zeppelin_*.glb-* "$GP"/.godot/imported/jet_navy_*.glb-* "$GP"/.godot/imported/airliner_*.glb-* "$GP"/.godot/imported/jet_afterburner.glb-*
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 64x64 -s res://tools/story/build/aircraft_scenes.gd 2>&1 | grep -E "AIRCRAFT_SCENES|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 420x300 \
  -s res://tools/story/preview/aircraft_sheet.gd -- --out=res://$D/preview 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
