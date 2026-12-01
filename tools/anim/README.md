# The movement remade in Cascadeur (phase 0, 2 Dec 2026)

Yasin's plan: one matching set of moves for the player (and later the crowd), made by Cascadeur's AI from a few poses,
so the game needs no run-time foot fixing. The study's numbers (reports/Hybrid character traversal study.md,
traversal_lab/study/bars.json) are the yardstick. Nothing here touches the game or the movement code yet.

## The recipe that works (Yasin, 2 Dec, on the result: "works great")
1. **Poses only.** `godot --headless --path . -s res://tools/anim/make_locomotion.gd -- --take=start_finish`
   writes OUT/anim/start_finish.glb: the shared standing pose at frame 0 and the same pose 4 m ahead at frame 110.
   Nothing between. (Yasin: "just make start and finish pose". A frame-by-frame walk of mine came out jaggy: dropped.)
2. **Into Cascadeur** (2026.2.3; Scripts > MCP > Start script server once per session):
   `bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/import_character.py start_finish`, then
   `rig_character.py on`, `qrt`, `off` (Cascadeur's own rig, from its Mixamo template), then
   `keep_keys.py "0,110"` (the import puts a key on every frame: the AI needs the gap).
3. **AI inbetweening, by hand in Cascadeur** (no script reaches it): Timeline > Style > Walk; show the timeline to
   frame 111 (the visible-end number at the bottom right); drag across frames 0-110 on the Scene track;
   Timeline > Inbetweening start ("Inbetweening: done").
4. **AutoPhysics, by hand** (a script's "AutoPhysics.Using" does nothing exported): playback stopped; the Physics
   Assistant icon (running figure); WAIT until it has computed the whole take (40 s here; snapped early, the stop went
   into the floor); the arrow beside it > Snap to Physics > All Frames.
5. **Out and measured:** `export_anim.py NAME` -> OUT/anim/NAME.glb;
   `godot --headless --path . -s res://tools/anim/compare_takes.gd -- --a=NAME [--b=OTHER]` (drift, floor, knee and
   thigh ranges, smoothness); `preview.gd` films it (see its header).

## The approved walk (OUT/anim/start_finish_ai2_ap.glb, not in git)
Start, about 5 steps, stop: steps every ~15 frames (~120 a minute; study 115-120), 0.75-0.88 m long; top speed about
1.6 m/s (study 1.27-1.46: 4 m in 3.7 s with a start and a stop). Planted feet drift at most 0.7 cm (study: under 2);
no foot below its resting 1.2 cm. Knees 11-67 deg (60 in swing); thighs 31-32 forward, 14-16 back (study 25 / 10).
Largest jolts (m/s^3; my earlier frame-by-frame walk in brackets): knee 1720 (3954), foot 1400 (3476), hips 308 (40),
head 358 (40), hand 458 (138). AutoPhysics moved the AI's walk at most 1.6 cm at the hips, 4.3 cm at the hands.

Cascadeur here is a trial licence (its start screen says Trial): export and the Pro tools may stop when it ends.
