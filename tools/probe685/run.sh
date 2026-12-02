#!/bin/bash
# Probe 685 on a phone (stage 0 of reports/FOUNDATION PLAN.md). Run from anywhere:
#   bash tools/probe685/run.sh export            build the APK with the game's own engine (debug template, as the rig)
#   bash tools/probe685/run.sh install
#   bash tools/probe685/run.sh run NAME          one launch (about 35 s); result in tools/probe685/OUT/NAME.txt
#   bash tools/probe685/run.sh status
# DEV=<serial> picks the phone (default: the Redmi, as tools/city/rig/phone_rig.sh). TEMPLATE=<folder> is the Android
# build template of the game's engine (default: the game checkout's android/build on this PC).
# While the app runs, the phone's clocks are read from the PC every second (the shell may read what an app may not).
set -u
cd "$(dirname "$0")" || exit 1
P=$(pwd)
ED=${GODOT_EXPORT:-/c/Users/yasin/tools_native/ed_all3/Godot_v4.7.2-coronado_ed_all3_win64_console.exe}
ADB=${ADB:-/c/Users/yasin/AppData/Local/Android/Sdk/platform-tools/adb.exe}
DEV=${DEV:-FEMFRK8PYDMBKBAQ}
TEMPLATE=${TEMPLATE:-/c/Users/yasin/NewMap/android}
PKG=com.yasin.probe685
JAVA_HOME="${JAVA_HOME:-/c/Program Files/Eclipse Adoptium/jdk-17.0.21.9-hotspot}"
command -v cygpath >/dev/null && JAVA_HOME=$(cygpath -w "$JAVA_HOME")
export JAVA_HOME
export MSYS_NO_PATHCONV=1
OUT=$P/OUT; mkdir -p "$OUT"
A() { "$ADB" -s "$DEV" "$@"; }
die() { echo "PROBE STOP: $*"; exit 2; }
winpath() { command -v cygpath >/dev/null && cygpath -w "$1" || echo "$1"; }

do_export() {
  [ -f "$ED" ] || die "the game's editor not found: $ED"
  if [ ! -d android/build ]; then
    [ -d "$TEMPLATE/build" ] || die "no Android template at $TEMPLATE/build"
    echo "PROBE copying the Android template from $TEMPLATE (the engine's own; not the game's build outputs)"
    mkdir -p android/build
    for e in "$TEMPLATE/build"/* "$TEMPLATE/build"/.[!.]*; do
      case "$(basename "$e")" in build|.gradle) continue ;; esac
      cp -r "$e" android/build/ || die "copy failed"
    done
    rm -rf android/build/src/main/assets android/build/src/instrumented/assets
    [ -f "$TEMPLATE/.build_version" ] && cp "$TEMPLATE/.build_version" android/
  fi
  touch android/build/.gdignore
  export GRADLE_OPTS="${GRADLE_OPTS:-} -Dorg.gradle.daemon=false"
  "$ED" --headless --path . --import > "$OUT/import.log" 2>&1
  rm -f "$OUT/probe685.apk"
  echo "PROBE export with $(basename "$ED") (a few minutes)"
  "$ED" --headless --path . --export-debug Probe "$(winpath "$OUT/probe685.apk")" > "$OUT/export.log" 2>&1
  [ -f "$OUT/probe685.apk" ] || { tail -15 "$OUT/export.log"; die "no APK: see OUT/export.log"; }
  ls -la "$OUT/probe685.apk" | awk '{printf "PROBE apk %.1f MB\n", $5/1048576}'
}

clocks() {   # one line: every clock the shell can read
  A shell 'for p in /sys/devices/system/cpu/cpufreq/policy*; do echo -n "cpu$(basename $p | tr -d a-z)=$(($(cat $p/scaling_cur_freq)/1000))/$(($(cat $p/cpuinfo_max_freq)/1000)) "; done;
    for g in /sys/class/devfreq/*mali*/cur_freq /sys/class/devfreq/*kgsl-3d0/cur_freq /sys/class/kgsl/kgsl-3d0/gpuclk; do [ -r $g ] && echo -n "gpu=$(($(cat $g)/1000000)) "; done;
    [ -r /proc/gpufreqv2/gpufreq_status ] && echo -n "gpu_mtk=$(grep -m1 -i -o "freq: *[0-9]*" /proc/gpufreqv2/gpufreq_status | tr -d " ") ";
    echo -n "batt=$(dumpsys battery | grep -m1 temperature | tr -d -c 0-9)"' 2>/dev/null | tr -d '\r'
}

do_run() {
  NAME=${1:-run1}
  A get-state >/dev/null 2>&1 || die "phone $DEV is not attached (DEV=<serial> picks another)"
  R="$OUT/$NAME.txt"
  echo "# probe685 $NAME | phone $(A shell getprop ro.product.model | tr -d '\r') chip $(A shell getprop ro.soc.model | tr -d '\r') android $(A shell getprop ro.build.version.release | tr -d '\r') | battery $(A shell dumpsys battery | grep -m1 level | tr -d -c 0-9) %" > "$R"
  echo "# clocks before: $(clocks)" >> "$R"
  A shell am force-stop $PKG; A logcat -c
  A shell am start -n $PKG/com.godot.game.GodotAppLauncher >/dev/null || die "the app did not start (install first)"
  for i in $(seq 1 60); do
    sleep 1
    echo "# t=${i}s $(clocks)" >> "$R"
    A logcat -d -s godot:* | grep -aq "PROBE done" && break
  done
  A logcat -d -s godot:* | tr -d '\r' | grep -a "PROBE \|SCRIPT ERROR\|ERROR:" | sed 's/^.*godot *: //' >> "$R"
  A shell am force-stop $PKG
  grep -a -q "PROBE done" "$R" || echo "# NOT FINISHED: no 'PROBE done' within 60 s" >> "$R"
  grep -a "PROBE \|ERROR\|NOT FINISHED" "$R"
}

case "${1:-}" in
  export) do_export ;;
  install) A install -r "$(winpath "$OUT/probe685.apk")" || die "install failed" ;;
  run) shift; do_run "$@" ;;
  status) echo "editor: $ED"; echo "template: $TEMPLATE"; "$ADB" devices -l | sed 's/^\([A-Za-z0-9]\{6,\}\)/<serial>/' ;;
  *) echo "usage: run.sh export|install|run NAME|status" ;;
esac
