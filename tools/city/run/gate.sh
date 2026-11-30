#!/bin/bash
# THE GATE (30 Nov 2026, Yasin: "can you make sure nothing else breaks anymore after these also go in? so far whatever we
# added we went on freefall in performance and bugs exploded everywhere"). Every merge into perf-2x and every build
# handed to Yasin passes this first; a failure stops it. Two stages:
#   bash tools/city/run/gate.sh            the PC: the player's movement, the tests of tools/city/run/gate_tests.txt,
#                                          the export carrying every file the app needs
#   bash tools/city/run/gate.sh --phone    then the Redmi: export, install, the game's autoplay against
#                                          tools/city/run/gate_limits.txt (memory, frame times, errors, far cards)
# Prints GATE lines and "GATE PASS" or "GATE FAIL: <what>"; exit 0 only on PASS.
set -u
cd "$(dirname "$0")/../../.." || exit 2
export MSYS_NO_PATHCONV=1
ED=${ED:-/c/Users/yasin/tools_native/ed_all3/Godot_v4.7.2-coronado_ed_all3_win64_console.exe}
OUT=OUT/gate; mkdir -p "$OUT"
fails=()
say() { echo "GATE $*"; }

# ---- 1. the player's movement: byte-identical (129 lines of tests/game/bench_hash_baseline.txt)
timeout 900 "$ED" --headless --fixed-fps 60 --path . -s res://tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash 2>&1 | grep -a "BENCH_HASH" > "$OUT/hash.txt"
if [ "$(wc -l < "$OUT/hash.txt")" -eq 129 ] && diff -q tests/game/bench_hash_baseline.txt "$OUT/hash.txt" > /dev/null; then say "ok   the player's movement: 129 of 129 identical"
else say "FAIL the player's movement differs (diff tests/game/bench_hash_baseline.txt $OUT/hash.txt)"; fails+=("player movement"); fi

# ---- 2. the tests (one a line: path [headless|render]; a line's test must print RESULT PASS or VARIANTS PASS)
while read -r t mode; do
  [ -z "$t" ] || [ "${t:0:1}" = "#" ] && continue
  n=$(basename "$t" .gd)
  if [ "${mode:-headless}" = "render" ]; then
    timeout 1200 "$ED" --path . --render-thread safe --rendering-method mobile --rendering-driver vulkan --resolution 640x360 -s "res://$t" > "$OUT/$n.log" 2>&1
  else
    timeout 1200 "$ED" --headless --fixed-fps 60 --path . -s "res://$t" > "$OUT/$n.log" 2>&1
  fi
  r=$(grep -a -E "^RESULT|VARIANTS (PASS|FAIL)" "$OUT/$n.log" | tail -1)
  if echo "$r" | grep -q "PASS"; then say "ok   $t"
  elif grep -q "^$n " tools/city/run/gate_known.txt; then say "KNOWN $t: ${r:-no result line} - $(grep "^$n " tools/city/run/gate_known.txt | cut -d' ' -f2-)"
  else say "FAIL $t: ${r:-no result line} (see $OUT/$n.log)"; fails+=("$n"); fi
done < tools/city/run/gate_tests.txt

[ ${#fails[@]} -gt 0 ] && { echo "GATE FAIL: ${fails[*]}"; exit 1; }
[ "${1:-}" != "--phone" ] && { echo "GATE PASS (PC; the phone stage not run)"; exit 0; }

# ---- 3. the phone: export, install, the game's own autoplay, its numbers against the limits
lim() { grep -E "^$1 " tools/city/run/gate_limits.txt | awk '{print $2}'; }
DEV=${DEV:-FEMFRK8PYDMBKBAQ}
ADB=/c/Users/yasin/AppData/Local/Android/Sdk/platform-tools/adb.exe
# (30 Nov: a run on a phone asleep behind its lock screen draws nothing and measures nothing) awake and kept awake on USB
"$ADB" -s "$DEV" shell "svc power stayon usb; input keyevent KEYCODE_WAKEUP; input keyevent 82" > /dev/null 2>&1
if [ "${PHONE_ONLY:-0}" != "1" ] || [ ! -f OUT/citykit_rig.apk ]; then
  bash tools/city/rig/phone_rig.sh export > "$OUT/export.log" 2>&1 || { echo "GATE FAIL: export"; exit 1; }
fi
"$ADB" -s "$DEV" shell "dumpsys window | grep -q 'isKeyguardShowing=true'" && { echo "GATE FAIL: the phone is locked (unlock it, then run again)"; exit 1; }
DEV=$DEV bash tools/city/rig/phone_rig.sh install > "$OUT/install.log" 2>&1 || { echo "GATE FAIL: install"; exit 1; }
/c/Users/yasin/AppData/Local/Android/Sdk/platform-tools/adb.exe -s "$DEV" logcat -G 16M
DEV=$DEV PUSH=0 bash tools/city/rig/phone_rig.sh run gate_phone --autoplay > "$OUT/run.log" 2>&1
f=map_dc/coronado/city_kit/review/phone/gate_phone.txt; lc=OUT/logcat_gate_phone.txt
pss=$(sed -n 3p "$f" | grep -o "TOTAL PSS: *[0-9]*" | tr -dc 0-9); pss=$(( ${pss:-0} / 1024 ))
chk() { if awk "BEGIN{exit !($2)}"; then say "ok   $1"; else say "FAIL $1"; fails+=("$1"); fi; }
chk "memory at 60 s ${pss} MB (at most $(lim mem_mb))" "$pss > 0 && $pss <= $(lim mem_mb)"
for ph in walk drive; do
  line=$(grep -a "auto frames $ph:" "$f" | head -1)
  frames=$(echo "$line" | grep -o "$ph: [0-9]*" | tr -dc 0-9); med=$(echo "$line" | grep -o "median [0-9.]*" | grep -o "[0-9.]*$")
  o33=$(echo "$line" | grep -o "over 33 ms [0-9]*" | grep -o "[0-9]*$")
  [ -z "$frames" ] && { say "FAIL no $ph phase in the run"; fails+=("no $ph"); continue; }
  pct=$(awk "BEGIN{printf \"%.1f\", 100*$o33/$frames}")
  chk "$ph median ${med} ms (at most $(lim median_ms))" "$med <= $(lim median_ms)"
  chk "$ph frames over 33 ms ${pct} % (at most $(lim over33_pct))" "$pct <= $(lim over33_pct)"
done
le=$(grep -a -c "Failed loading\|load dependency\|Cannot open file" "$lc"); se=$(grep -a -c "SCRIPT ERROR" "$lc")
chk "load errors $le (none allowed)" "$le == 0"
chk "script errors $se (none allowed)" "$se == 0"
grep -a -q "cards on true" "$f" && say "ok   far cards on" || { say "FAIL far cards off"; fails+=("far cards"); }
grep -a -q "auto RESULT PASS" "$f" && say "ok   the autoplay's own checks" || { say "FAIL the autoplay: $(grep -a 'auto FAIL' "$f" | head -3 | sed 's/^.*auto FAIL: //' | tr '\n' ';')"; fails+=("autoplay"); }
[ ${#fails[@]} -gt 0 ] && { echo "GATE FAIL: ${fails[*]}"; exit 1; }
echo "GATE PASS (PC and phone)"
