#!/bin/bash
# Builds and runs the "lines" bench of the walking crowd (no Godot): bash native/tests/run_crowd_lines.sh [--minutes=N] [--hour=H] [--seed=S] [--logic=0|1] [--pics=DIR]
# Both logics by default (0 = the old goals, 1 = cfg.local). Pictures: python3 -I tools/city/traffic/crowd_lines_pics.py DIR
set -u
cd "$(dirname "$0")/.." || exit 1
mkdir -p build/tests
CXX=${CXX:-g++}
if [ -n "${MINGW:-}" ]; then CXX="$MINGW/g++"; fi
"$CXX" -std=c++17 -O2 -Wall -ftrivial-auto-var-init=zero -DCROWD_LOCAL -o build/tests/crowd_lines tests/crowd_lines.cpp src/ped_crowd.cpp src/ped_goals.cpp src/ped_party.cpp src/ped_life.cpp src/street_build.cpp || { echo "LINES build failed"; exit 2; }
./build/tests/crowd_lines "$@"
