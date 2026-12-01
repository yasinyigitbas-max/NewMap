#!/bin/bash
# Run a Python script inside the open Cascadeur (2 Dec 2026, the movement remade in Cascadeur, phase 0).
# Cascadeur's own script server must be running: in Cascadeur, Scripts > MCP > Start script server (2026.2+; it listens
# on 127.0.0.1:8765 only). The script runs on Cascadeur's next idle moment with csc, scene, app in scope; its answer
# is {"ok", "value" (an expression's repr), "messages" (Cascadeur's event log), "error"}. The scripts here write
# what they find to OUT/anim/<name>.json.
#   bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/import_character.py
#   bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/rig_character.py on|qrt|off
#   bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/shot.py NAME
# The word after the script replaces __ARG__ in it. Needs jq and curl.
set -u
cd "$(dirname "$0")/../../.." || exit 1
ROOT=$(cygpath -w "$(pwd)" 2>/dev/null || pwd)
ARG=${2:-}
sed -e "s|__ARG__|$ARG|g" -e "s|__ROOT__|${ROOT//\\/\\\\}|g" "$1" | jq -Rs '{code: .}' |
  curl -s -m 120 -X POST -H "Content-Type: application/json" --data-binary @- http://127.0.0.1:8765/run
echo
