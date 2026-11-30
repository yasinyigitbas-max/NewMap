#!/bin/bash
# Rebuilds the story props and the sky wall. bash tools/story/run_props.sh <godot project dir>  (after birds and puddle)
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)
GP=${1:?godot project dir}
cd "$REPO"
D=assets/story/props
python3 tools/story/blender/paint_props.py $D
blender -b --python tools/story/blender/props_build.py -- $D 2>&1 | grep -E "^(TRIS|PROPS)|Error|Traceback" || true
godot --headless --path "$GP" --import >/dev/null 2>&1 || true
for f in $D/*.glb.import; do
  python3 tools/story/blender/set_glb_import.py $f story_props=res://$D/story_props_mat.tres story_net=res://$D/story_net_mat.tres \
    sky_wall=res://$D/sky_wall_mat.tres goo=res://assets/story/puddle/puddle_mat.tres >/dev/null
done
sed -i 's/^compress\/mode=.*/compress\/mode=2/; s/^mipmaps\/generate=.*/mipmaps\/generate=true/' $D/story_props_atlas.png.import
rm -f "$GP"/.godot/imported/alien_*.glb-* "$GP"/.godot/imported/melee_*.glb-* "$GP"/.godot/imported/navy_*.glb-* "$GP"/.godot/imported/finch_*.glb-* \
  "$GP"/.godot/imported/zib_*.glb-* "$GP"/.godot/imported/feather_*.glb-* "$GP"/.godot/imported/prop_*.glb-* "$GP"/.godot/imported/sky_wall.glb-*
godot --headless --path "$GP" --import 2>&1 | grep -E "^ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 240x240 \
  -s res://tools/story/preview/props_sheet.gd -- --out=res://$D/preview --part=props 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
xvfb-run -a godot --path "$GP" --rendering-method mobile --rendering-driver vulkan --resolution 640x360 \
  -s res://tools/story/preview/props_sheet.gd -- --out=res://$D/preview --part=wall 2>&1 | grep -E "^SHEET|SCRIPT ERROR" || true
