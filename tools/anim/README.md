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

## The approved run (OUT/anim/run8_ai_ap.glb, not in git; Yasin, 2 Dec: "Looks very convincing, I don't see a problem with it")
The same recipe with `--take=start_finish_run8 --set=dist=8` (the standing poses 8 m apart, frame 0 and 110) and
Timeline > Style > Run. Select the keys by clicking the key at frame 0 and shift-clicking the key at frame 110 (Yasin:
"you need to select atleast 2 keys"). Top speed 3.97 m/s (study 2.5-4.5), 189 steps a minute, both feet off the floor
in 25 of 58 moving frames (a flight phase), rise and fall 10.4 cm (8-9.5), knees up to 100-102 deg (94-119), thighs
47-49 forward (44-61) and 27-30 back (11.8); planted feet drift at most 0.9 cm, nothing in the floor.
At 12 m apart the AI stepped back and crouched for 55 frames, then dashed at 8 m/s; the same poses give the same
motion every time (tried twice). A middle running pose is written (`--take=start_mid_finish_run`) but not needed.

## Walk into run: crossfade against the AI filling a gap (2 Dec, Yasin: "lets try both and compare the results")
Both from the approved walk and run, one character in the one scene, AutoPhysics after (films OUT/anim/walk_run_*.avi).
- **A, crossfade** (`crossfade_takes.gd -- --a=start_finish_ai2_ap:44:74 --b=run8_ai_ap:45:65 --n=25`): the walk to
  frame 44, one stride of each mixed over 25 frames (left foot flat under him at both ends, the playing speed easing
  from the walk's to the run's), the run from 66. Speed rises 1.3 to 4.2 m/s with no dip; planted feet slide at most
  1 cm; the right foot skims 2-5 cm above the floor for 56 cm before it plants (the walk puts it down earlier in the
  stride than the run). AutoPhysics moved it at most 7 cm and raised the head's largest jolt from 653 to 2347.
- **B, the AI fills a gap** (`make_transition.gd -- --from=start_finish_ai2_ap:60 --to=run8_ai_ap:65 --gap=24
  --dist=2.1 --n=62 --nb=46`, Style Run): the same stall as every earlier try, 1.41 to 0.47 m/s, the left foot sliding
  back 22 cm, then 5.06 m/s; AutoPhysics turned it into a leap, both feet off the floor for 23 frames, up to 96 cm.
- In the scene by script: `stand_ahead.py` writes a pose to the rig's controls only (points and boxes); written to the
  bones and the mesh too, the skin tore (Yasin's picture). `drop_empty_tracks.py` after every import into the reused
  scene (the deleted character's tracks keep their keys and the old length otherwise).

## Walk, run, walk, stop: the mix made in Cascadeur's scene (2 Dec, Yasin: "it was supposed to happen in cascaduer, all of it"; "Write mix into scene")
The crossfade A, made in Cascadeur this time, with a run back into a walk before the stop. In the one scene, in order
(`step`: mark the result file stale, run, check it): `import_character.py start_finish_ai2_ap`, `drop_empty_tracks.py`,
`rig_character.py on | qrt | off`, `dump_controls.py walk` (every frame of the rig's 102 controls to OUT/anim/ctl_walk.json:
each point's place, each box's turn as a quaternion); the same for `run8_ai_ap` as `run`; then, into the run's rig,
`write_mix.py "walk:44:74,run:45:65:76:101,walk:28:60,25,28,0.55"`: the walk to 44, one stride of each mixed over 25
frames, the run 66-76, its right-foot stride 76-101 mixed into the walk's 28-60 over 28 frames (the mix done by 0.55 of
the stride: done over the whole of it, the run's lifting left foot dragged the walk's planted one 21 cm), the walk 61 to
its stop. 159 frames, every one a key on the controls (never the joints or the mesh); `export_anim.py walk_run_walk_casc`.
Measured on the export: speed 1.4 up to 3.95 and back to 1.5 m/s; planted feet slide at most 2.4 cm (the approved walk's
own stop 3); no foot below its resting 1.2 cm; the right foot swings 3-5 cm above the floor for 16-20 cm a frame in both
mixes (frames 46-49, 94-97); largest speed change 9.9 m/s2 (frame 64, the push into the run); jolts (m/s^3) hips 491,
head 531, hand 1541, foot 1401, knee 1849. Film OUT/anim/walk_run_walk_casc.avi.
AutoPhysics on it (Yasin: "yes"), exported as walk_run_walk_casc_ap: it moved him at most 8.9 cm (hips), 12.8 cm (a
hand); planted feet still within 2.5 cm, nothing below 1.2 cm; top speed 3.80 m/s; the left knee straightens fully once
(0 deg, 11 before); largest speed change 11.1 m/s2 (frame 64); jolts hips 528, head 645, hand 1827, foot 1779, knee 2171.
AutoPhysics works only on the frames the timeline shows: the first pass, with the timeline showing 0-100, left 101-158
as they were and he jerked back 3 cm at 101 (speed 1.98 to 1.07 m/s, head jolt 2120); undone (Ctrl+Z, the hips back
where they were), the visible end set to 158, run again. While it computed, its ghost stood about a metre to his side
at frame 0 and its path started there; the result did not move him that far (8.9 cm), so the ghost's place is no guide.
Cascadeur crashed once in the graphics driver (nvoglv64.dll) 6 s after an import, before any script read it; restarted,
the same steps ran through.

## The game's walk smoothed in Cascadeur (2 Dec; Yasin: "can we run our existing clips on cascadeur and make them smoother?", then "make one version with auto physics too")
The game's own KM_Walk (res://traversal/character/library.res on this branch), 3 loops = 97 frames, out by
`export_game_clip.gd -- --clip=KM_Walk --cycles=3`, in by `import_character.py game_KM_Walk`, `drop_empty_tracks.py`,
`rig_character.py on | qrt | off` (waited for "Command: Create rig from qrt" in the log, 20 s). Rigged, it matches the
game's clip within 0.6 cm (left knee 1.8 cm once; its knee jolt 1218 against the game's 536: the rig adds it).
Then the study's Job 1 (`.claude/skills/coronado-cascadeur`), by hand: Last keyframe clicked (range 0-96); "Using only
key frames" was ON, turned off; Show fulcrum points: a contact on every frame (yellow, green at each double support, no
orange), the left foot green while planted at 46; Scene settings > Animation unbaking as the fresh scene had it
(Interpolation difference 5, AutoPosing precision 3, Fingers 3 - not the help page's 20 / 1 / 1); frames 0-96 dragged on
the Scene track; the three steps in order ("Auto keys: done", "interpolation" after 50 s, "Auto unlock: done").
97 keys became 28. Exported `game_KM_Walk_unbaked`. Then AutoPhysics on it: Ghost offset was -150, 0, 150 (why the ghost
stood a metre and a half to his side before), set 0, 0, 0; Physics Assistant on, ~60 s, ghost green, strip yellow/green;
Snap to Physics > All Frames. Exported `game_KM_Walk_unbaked_ap`. Films OUT/anim/game_KM_Walk_unbaked(_ap).avi.

| | game clip | unbaked | unbaked + AutoPhysics |
|---|---|---|---|
| largest jolt, hips / head / hand (m/s^3) | 484 / 532 / 465 | 1145 / 1104 / 799 | 334 / 478 / 767 |
| largest jolt, foot / knee | 708 / 536 | 1913 / 1977 | 4289 / 8543 |
| apart from the game clip, largest | - | hips 2.5, feet 3.2, knees 6.6 cm | hips 2.2, left foot 13.6, left knee 15.1 cm |
| planted foot drift, left / right | 2.3 / 0.6 cm | 2.3 / 1.9 cm | 2.4 / 2.0 cm |
| lowest foot (under 0 = in the floor) | -1.6 cm | -1.5 cm | -1.5 cm |
| knee range, left / right | 1-54 / 1-52 deg | 0-52 / 1-53 deg | 0-84 / 8-75 deg |
| top speed, steps a minute | 1.54 m/s, 110 | 1.58 m/s, 110 | 1.57 m/s, 110 |

Unbaking made the measured jolts larger, not smaller (Bezier curves between 28 keys bend sharply at the keys).
AutoPhysics then calmed the hips and head below the game clip's but lifted the swing knees to 75-84 deg and made the
feet and knees jerkier. Yasin judges the films.

## The 2-pose walk redone with the study's setup (2 Dec; Yasin: "do it in the way you think is gonna give the best results in the light of the study")
The approved recipe, with what the study (reports/How to use Cascadeur.md) says to set up first. In the one scene:
`make_locomotion.gd -- --take=start_finish_stand1 --set=at=0 --set=dist=0` (the shared standing pose, one frame),
`import_character.py start_finish_stand1`, `drop_empty_tracks.py`, `keep_keys.py 0` (the scene one frame long, so the
rig's AutoPosing update runs when rig mode goes off), `rig_character.py on | qrt | off`. Then the poses on the rig's
controls only (`stand_ahead.py`): standing at frames 0 and 15, the same pose 4 m ahead at 125 and 140 - half a second
of standing at each end, because AutoPhysics blends its first and last 15 frames back to the original and the start
and the stop must lie outside that blend. Timeline > Style > Walk; Scene settings > Inbetweening: Update Inbetweening
off (no re-solve after later edits), "Using only key frames" off; the keys at 15 and 125 selected; Inbetweening start
(the same 110 frames as the approved walk). Exported `walk_study_ai`. Then AutoPhysics on the whole take (Last
keyframe 140, Ghost offset 0, 0, 0): the strip yellow / green with one-frame orange specks at 74, 89 and 105 (a heel
landing as the other foot's toes leave); snapped on all frames only after the log said "Autophysics core finished".
It moved him at most 3.3 cm at the hips, 7.1 cm at a knee. Exported `walk_study_ap`. Films OUT/anim/walk_study_ai.avi,
walk_study_ap.avi; OUT/anim/walk_study_compare.png stacks the approved walk (top), the new AI walk and the new walk
after AutoPhysics, the same moment of the stride in each column (the new walk's frames are 15 later).

| | approved (start_finish_ai2_ap) | new, AI only | new, + AutoPhysics | study |
|---|---|---|---|---|
| top speed | 1.66 m/s | 1.79 m/s | 1.87 m/s | 1.27-1.46 |
| steps, steps a minute | 6, 120 | 5, 124 | 4, 129 | 115-120 |
| hips rise and fall | 4.5 cm | 5.3 cm | 5.8 cm | 2.7-4.8 |
| knees, left / right | 11-67 / 11-64 deg | - | 12-78 / 16-74 deg | |
| thighs forward / back (left) | 32 / 14 deg | - | 35 / 22 deg | 25 / 10 |
| planted feet drift, left / right | 0.7 / 0.5 cm | 0.8 / 0.9 cm | 0.8 / 0.9 cm | under 2 |
| lowest foot (resting 1.2) | 1.2 cm | 1.2 cm | 1.2 cm | |
| largest jolt, hips / head / hand (m/s^3) | 308 / 358 / 458 | 162 / 554 / 504 | 320 / 1247 / 474 | |
| the same once he is under way (frame 21 on) | 308 / 358 / 458 | 135 / 166 / 125 | 320 / 322 / 397 | |
| largest jolt, foot / knee | 1400 / 1720 | 847 / 1365 | 1155 / 2221 | |

The new walk's largest head and hand jolts are all at frames 15-17, the moment he sets off from standing (AutoPhysics
doubled that one, 554 to 1247). The approved walk sets off at frame 0, where the measure cannot see (it needs three
frames before), so its set-off is not in its numbers. Under way, the new AI walk's head and hands are calmer than the
approved walk's; after AutoPhysics they are about the same, its knees jerkier (2221 against 1720), its feet less so.
Against the study's bars the new walk is further off than the approved one: faster, quicker steps, more bounce, bigger
knee and thigh swings. Yasin judges the films.

## Cascadeur rules
- Read `reports/How to use Cascadeur.md` first (2 Dec, Yasin: "we are going blind at it, can you run deepresearch on
  how to use cascadeur"): each tool, where it is, what it needs selected, the order, and why our guesses failed.
- ONE scene open only (Yasin: "never have more than 1 scene open, the app crashes").
- The AI and AutoPhysics are buttons, not scripts: computer use, as above. ("AutoPhysics.Using" was never a command:
  a tooltip's text key; the log says "Action manager does not contain id".)

Cascadeur here is a trial licence (its start screen says Trial): export and the Pro tools may stop when it ends.
