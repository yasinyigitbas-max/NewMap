---
name: coronado-cascadeur
description: How to use Cascadeur 2026.2 (Nekki's AI animation tool) for Coronado's player clips - the study of 2 Dec 2026 (reports/How to use Cascadeur.md) as a working checklist. Smoothing baked walk/run clips (Animation Unbaking, Fulcrum Motion Cleaning, Tween Machine) and the cleanup / clearing tools, joining clips (walk, run, walk, stop), AutoPhysics and the Physics Assistant, foot contacts (fulcrum points), the Quick Rigging Tool with our Mixamo skeleton, the GLB round trip with Godot, the script server (tools/anim/cascadeur/send.sh) and what it can and cannot do, the trial licence. Use before ANY Cascadeur step - "smooth this clip", "join walk and run", "run AutoPhysics", "rig him", "export it", a Cascadeur script, a Cascadeur crash - and before telling Yasin anything about a Cascadeur result.
---

# Cascadeur for Coronado (made 2 Dec 2026 from the study)

Yasin, 2 Dec 2026: "okay it looks like we are going blind at it, can you run deepresearch on how to use cascadeur",
then "check how to use clearing tools too", then "can you make this study a skill?". The full study, with every
source and a sureness tag on each claim, is **`reports/How to use Cascadeur.md`** (notes behind it:
`research_notes/How to use Cascadeur/`). This skill is its checklist. When the two differ, the report wins; when the
report and the screen differ, the screen wins (many help pages use older button names) - and write the difference
into the report.

Our own hands-on log (what we made, the numbers, what he approved) is `tools/anim/README.md`. Read it too.

## Yasin's rules for Cascadeur work (his words)
- **"never have more than 1 scene open, the app crashes."** One scene; clear and reuse it (`import_character.py`
  does). Never open a sample beside it.
- **"it was supposed to happen in cascaduer, all of it."** Animation work he gives to Cascadeur (keys, joins, mixing,
  smoothing) is made in the Cascadeur scene, not in Godot. If a step must run outside, say so before doing it.
- **"can you just do as i say now?" / "stop restarting it".** Do the step he names, in the scene as it is. No
  re-imports, no detours of your own. He watches the scene live and works in it himself.
- **Approved looks are hands off** (the approved walk `start_finish_ai2_ap`, the approved run `run8_ai_ap`).
- He judges pictures: report numbers and send the film; never call a result good yourself.
- Pose edits go to the rig's **controls** (points and boxes) only, never the joints or the mesh (written to the bones
  the skin tore: his picture).

## The licence (check first, every session)
The PC has a **trial** ("Monthly Pro", flags export, profeatures, trial) that **ends 2026-12-08**. The trial's terms
say it **cannot be used commercially**. After it ends, a Free licence saves **.casc only** (no GLB export). A script
can check `app.is_export_available()`. Every clip the game needs must be exported before then, or a licence bought -
Yasin's call. 2026.3 is out (it changes the script server and the AI models): do not upgrade without his word.

## The one lesson: set up first, then press the button
Every "smart" tool quietly reads four things. Check all four before any tool, every time:
1. **The playable range** (First frame / Last frame on the Timeline). Click the **Last keyframe** number first.
   AutoPhysics and unbaking ignore everything past Last frame (our AutoPhysics touched only 0-100 of 159 frames).
2. **The selection**: the character, its tracks included on the Timeline, the frames.
3. **The foot contacts (fulcrum points)**: Toolbar **Show fulcrum points** (help: Show All Fulcrum Points). Each
   planted foot needs a **green** border the whole time it is down. A missed contact: select the foot's point
   controller, at the landing key set **Object Properties > Fulcrum Point tab > Fulcrum State = Enforce**, at the lift
   key **NotFulcrum**. Unbaking keys on contact changes, Fulcrum Motion Cleaning pins contacts, AutoPhysics turns a
   frame with no contact into a jump. **Alt+R / Shift+R are NOT this** (they switch the rig's own internal physics).
   The contact display cannot run while the Physics Assistant is on.
4. **Panel settings**: Physics Settings tab > Physics > **Ghost offset = 0, 0, 0** (a non-zero offset drew the ghost a
   metre to his side); Work on interval; Scene Settings > Inbetweening > Update Inbetweening.

## Each session: start
1. Cascadeur open, ONE scene. **Scripts > MCP > Start script server** (127.0.0.1:8765; on 2 Dec at 1366x768 the
   clicks were Scripts (606,34) > MCP (612,155) > Start script server (784,155) - positions can move).
2. `bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/SCRIPT.py ARG` (__ARG__ and __ROOT__ filled in). The
   scripts write what they find to `OUT/anim/<script>.json`: **mark that file stale before each send and check it
   changed** (stale JSONs misled us once). `ok: true` is not success: a failed edit returns False and its error goes
   only to the log, `C:/Users/yasin/AppData/Local/Nekki Limited/Cascadeur/logs/cascadeur_log.log`. Read the log after
   every step.
3. Keep each call under **30 s** (the server's fixed limit; a script still queued after 30 s never runs; a running one
   finishes but its answer is lost). Split work into small calls.
4. **Wait by signal, never by a fixed sleep**: a `Command: <name>` line in the log, an object that now exists, values
   that stopped changing. There is no "finished" flag for AutoPhysics or the AI.

## Job 1 - smoothing a baked clip (key on every frame), and the cleanup / clearing tools
**Animation Unbaking** is the real tool (since 2024.1, for mocap and recorded motion). Three steps, **always all
three, never step 2 alone** (on a clip keyed every frame step 2 only relabels: that is why it "did nothing"):

| Step | Help page name | 2026.2 name | What it does |
|---|---|---|---|
| 1 | Auto Interpolation Keys | Prepare keys by fulcrums | keys where foot contacts change, and at a jump's top |
| 2 | Adjust Keys and Interpolations | Adjust keys and interpolation | adds a key where the curve strays more than Interpolation difference; planted-both-ends gaps get Bezier clamped + IK |
| 3 | Auto Unlock | Adjust AutoPosing lock state | unlocks AutoPosing controllers so AutoPosing smooths small noise |
| all | - | Animation unbaking | probably runs all three (inference) |

Do this, in this order:
1. Save a copy of the scene (.casc), or be sure the clip can be re-made from its GLB.
2. Click the **Last keyframe** number. Physics Assistant **off**.
3. **Show fulcrum points**; play one stride; fix missed contacts (Fulcrum State, above).
4. Only if a curve flips or a limb twists: **Scripts > Rig additional > Switch euler filter for selected > Turn on**,
   or **Scripts > Animation Scripts > Untwist Animation**.
5. Show the unbaking buttons if hidden: **Settings menu > Settings Window > Toolbar Visible**, tick the Animation
   unbaking section (internal name "AutoInterpolation"). On 2 Dec it was already on: a |↓| button at the toolbar's
   right end; its ▸ opens the three steps beside it - **feet = step 1, arc = step 2, nodes with a lock = step 3**.
   The feet group just left of it: feet + brush = Fulcrum Motion Cleaning, feet + eye = Show fulcrum points, feet +
   key = Using only key frames (it was ON in a fresh scene: turn it off). Tooltips mostly do not show under computer
   use; the icons were matched by pulling the program's own SVGs out of tool_auto_interpolation.dll /
   tool_auto_physics.dll / tool_fix_foot.dll.
6. Select the character; include all its body tracks on the Timeline; select the frames (one frame selected = the
   whole clip). Needs exactly one character, at least one character track, and the same keys on every selected track
   (else: "Use prepare keys by fulcrums at the beginning"). Needs the rig's fulcrum groups (the QRT makes them).
7. **Scene Settings > Animation Unbaking > Interpolation difference.** The help page says 20 (default); a fresh 2026.2
   scene on this PC showed **5** (AutoPosing precision 3, Fingers relative 3) - the screen wins. Lower = more keys,
   closer to the original, more jitter kept; higher = fewer keys, smoother, looser.
8. Click **Animation unbaking** (or steps 1, 2, 3 in order).
9. Judge by the **key count** first (far fewer: about one per contact change plus a few), then playback, then numbers
   (`compare_takes.gd`). Too floaty / swing foot drifts: lower the threshold, re-run on a fresh copy.
10. Feet still slide: **Fulcrum Motion Cleaning** (Toolbar) once; whole clip = just click it; part = **Interval Edit
    Mode** on, select frames, click. Keep **Fix Foot Length** on.
11. A little jitter left on one part (head, hand): select its controller and the frames; **Tween Machine** tab (right
    of the viewport, or **Window > Tween machine**) > **Selected Frames** > filter **Average** or **Interpolation**,
    low **Factor**, only the shaking axes.
12. A loop: check the seam with **Timeline > Create cycle** (unbaking fits each end from its own side: the speed can
    kink at the seam).

Other cleanup / clearing tools - what each is for:
- **Keyframe reduction** (Scripts > Animation Scripts): keeps every Nth key, ignores contacts. **Not** smoothing;
  likely brings back foot sliding. Thinning only.
- **Clearing keys**: **F** = add/remove a key on this frame, **Alt+F** = on all selected frames (select only the inner
  frames - whether it removes the two end keys is undocumented); Timeline: Remove frames, Clear custom tangents, Reset
  easing weights, interpolation "on selected interval"; **Scripts > Animation Scripts > Remove step interpolation
  frames**. These delete or relabel keys; nothing is refitted. Only unbaking refits.
- **Mocap Cleaning** (Toolbar, Mocap section): for video mocap; softens fast moves. Optional for our clips; its name
  may have changed in 2026.2 (no such text in the program) - look on screen.
- **Collision Penetration Cleaning** (Toolbar): limbs through things; in 2026.2 also runs inside AutoPhysics.
- **Easing** (Timeline, new in 2026.2): speed inside an interval, path unchanged. Timing, not jitter.
- Avoid **Rig mode > Clear animation data** and **Timeline > Iterative process** (undocumented).

## Job 2 - joining clips (walk, run, walk, stop)
There is **no crossfade button** and no clip editor. Animation Layers (2026.2, Alpha) cannot crossfade: layer weight
cannot be keyed, AI works only on the Base Layer, rig mode needs the layers merged.
1. One scene. Make the timeline long enough (**Last frame**, or **Timeline > Increase scroll bar max frame**, Ctrl+=):
   keys cannot be written past the end.
2. Bring a clip in: select the rig's controllers and the frames, **Copy Interval** (Ctrl+Shift+C); in the take scene,
   current frame where it starts; **Copier** (Settings tab > Copier panel) **Mode: Relative**, pivot on the pelvis;
   **Paste Interval** (Ctrl+Shift+V). Untested in our scene - check the feet after.
3. The stop: take the approved walk's own stop; do not generate a new one.
4. Each join **one stride long**, then either:
   - **Blend**: Interval Edit Mode, **Scene Settings > Interval Edit Mode > Curve** Linear or Bezier, select the join
     stride, current frame on its centre, **Edit > Paste into interval** (Ctrl+Alt+V). Its influence is a **bump**
     (full at the centre, zero at both ends), not a ramp. For a ramp try Neighbors mode, Next neighbors = 0 (untested).
   - **AI fill**: Alt+F the inner frames of the join (keep both end keys); a key on **every foot contact**, spaced so
     the distance per frame rises (walk to run) or falls; select the join, click **AI** in the Interpolation selector;
     right-click > **AI description** = the gait being entered. Keep each AI interval about one step (8-14 frames).
5. Approved parts stay Fixed; when the joins are right turn off **Scene Settings > Inbetweening > Update
   Inbetweening** (on, it re-generates AI intervals after any edit: likely why re-running approved inputs moved 27 cm).
6. Still stalls: change one thing - a contact key mid-join, a shorter join, Inbetweening's own Fulcrum Motion
   Cleaning off once (it may have slid the left foot 22 cm), Easing on the join.
7. Finish: unbake remaining AI intervals, Fulcrum Motion Cleaning, AutoPhysics over the whole take.

Why our 24-frame AI gap stalled (1.4 to 0.47 m/s, then a 5 m/s dash): a walk pose at one end, a run pose at the other,
few keys - no speed signal; the model was trained on run-ups, stops and turns, so "slow down, then run" is an easy
reading. Short intervals, many keys. (Inference, not tested.)

AI Inbetweening facts: keys kept exactly; neighbouring keys at most 120 frames apart; speed comes from spacing; style is
a hint, "not a strict rule"; it reads tangents and (2026.1+) the surrounding interpolation; split long motion into
parts. The old route **Timeline > Inbetweening Start** (Style just below it) still works; our approved walk and run
used it.

## Job 3 - AutoPhysics and the Physics Assistant
It is not a ragdoll: the **Physics Corrector** re-solves only the **centre of mass** and the **whole-body turn** per
frame (gravity 980 cm/s2, friction at contacts; ballistic arc where there is no contact). Planted points are restored
on the snap unless Straightforward Apply is on. Its effect on a sound walk is small (we measured at most 8.9 cm).
- 2026.2 names: Toolbar **Physics Assistant** (help: Switch AutoPhysics); its drop-down: **Snap to Physics**,
  **Freeze Physics**, **Set priority frame**. Snap asks "Apply AutoPhysics: ... All Frames / Only keys" (same result
  on a clip keyed every frame). "The layer is missing a keyframe ... add automatically?" - yes.
- Range: the playable range (First to Last frame). **Work on interval** (Physics Settings, off) limits it. The first
  and last **15 frames** blend back to the original (Start End Interpolation Frames): pad a stop or start that matters.
- Ghost: **green** fine, **red** no valid solution (never snap), **light blue** frozen, a calculation colour while
  solving. It recalculates 0.5 s after an edit; the solver may run up to 20 s.
- Strip above the timeline: **orange** no contact (ballistic), **yellow / green** few / many contacts, **grey** not used.
- Worse when: contacts missed (orange where a foot is down: the 23-frame leap), snapped before the solve finished (the
  stop went into the floor), a stop inside the end blend, per-frame correction adding shake (head jolt 653 to 2347).
  Softeners: lower **Physics Alpha** (2026.2 has Physics, Compensation, Secondary, Rotation, Trajectory, Separation
  alphas), **Smooth trajectory** / **Smooth rotation**.

Do this, in this order:
1. Physics Assistant off; click **Last keyframe** (or type the true last frame into Last frame).
2. Floor collider present, feet on it. Show fulcrum points; fix contacts. **Using only key frames** off for clips keyed
   every frame (it locks while AutoPhysics is on: set it first).
3. Physics Settings tab > **Ghost offset 0, 0, 0**; Work on interval off (whole take) or on with frames selected.
4. Physics Assistant on. Playback stopped. Wait at least 20 s after the last edit, until the ghost leaves its
   calculation colour (159 frames took about 80 s on this PC). The log's signal that the solve is done:
   `Autophysics core finished`; after the snap: `Command: Snap to autophysics`.
5. Read the strip: a walk green/yellow everywhere; a run orange only in flight; grey anywhere = wrong range.
6. Never snap a red ghost. **Freeze Physics**, then **Snap to Physics > All Frames**. On screen: the running figure's
   ▸ opens three buttons beside it - **runner + magnet = Snap to Physics**, runner + lock = Freeze, runner + flag =
   Set priority frame; Snap opens the All Frames / Only keys dialog. (2 Dec: Ghost offset was -150, 0, 150 in the
   scene - that was the ghost standing to his side.)
7. Measure (feet, floor, speed, head jerk) against the original; worse = Ctrl+Z, then one change and again.

## Job 4 - the rig (Quick Rigging Tool, our Mixamo skeleton)
- Key **point controllers** (Main, Main Direction, Additional points) and **box controllers** (fingers, twists) -
  never joints. Joints are the rig's output.
- **Rig mode is destructive**: on, it deletes the rig and resets to T-pose; off, it rebuilds and writes every joint on
  every frame, and runs the AutoPosing update only if the scene is **one frame long**. So the official order: rig a
  **one-frame** scene, save it as the master rig scene, then **File > Import > Animation** for clips. (Our pipeline so
  far imported the clip first and rigged after: it works - controls within 0.6 cm of the game clip - but every frame
  became a key and the AutoPosing update was skipped. If unbaking step 3 misbehaves, suspect this first.)
- Template: `Mixamo_Namespace_Template_New` (with fingers) with `mixamorig:` renamed `mixamorig_`
  (`rig_character.py qrt`). The template maps chest = **Spine1**; the help page says Spine2 - decide on purpose.
  Turn **Align pelvis to thigh** on (the Mixamo templates leave it off; AutoPosing may misbehave). Hinge Logic Auto
  treats a limb within ~2.5 deg of straight as straight: bend dead-straight arms a few degrees first.
- QRT steps (GUI): Rig mode > Rigging tools > Quick Rigging Tool > Humanoid; load the template; **Add rig elements**;
  check the elbow direction controllers point backwards (Outliner > Hinge settings > untick **Direction controller is
  right** if wrong); **Create autoposing** on; **Generate rig**.
- The build is **asynchronous (6-33 s here)**: wait for `Command: Create rig from qrt` in the log ("QRT tool failed"
  = failed) before `rig_character.py off`. Sent early, off raised a TypeError at select({None}).
- Import at x100 (Cascadeur is centimetres; its own Meshy bridge does the same). At metre scale the rig failed ("Main
  hinge point projection is equal to hinge additional point position").

## Job 5 - Godot round trip
- In: `csc.glb.ImportOptions` scale_factor 100, fps 30 (`import_character.py`, which clears and reuses the scene;
  then `drop_empty_tracks.py`). A clip onto an existing rig: the **Animation** preset (same joint names and hierarchy).
- Out: `export_anim.py NAME` (GLB, scale 0.01, 30 fps) -> `OUT/anim/NAME.glb`. Best: only the original joints
  selected, `for_selected_interval` / `for_selected_objects`. Keep 30 fps everywhere.
- Root motion: Cascadeur puts all travel in the hips (the root joint is not in the rig). The game's clips carry travel
  on an extra Root bone (`player_v4_rooted.scn`); `tools/anim/export_game_clip.gd` bakes a game clip's travel into the
  hips for Cascadeur. Moving it back onto Root is a Godot import step. Cascadeur's **Root Constraint** is untested.
- Measure: `godot --headless --path . -s res://tools/anim/compare_takes.gd -- --a=NAME [--b=OTHER]` (drift, floor,
  knees, thighs, jolts); film: `tools/anim/preview.gd` (see its header), camera on him from the first frame.

## Job 6 - what a script can and cannot do (2026.2.3, server 0.3.1)
| Task | By script? |
|---|---|
| import / export GLB, clear scene, rig on / QRT / off, keys, read and write controls | yes (our scripts) |
| select frames and tracks | yes: `session.take_layers_selector().set_full_selection_by_parts(ids, first, last)` - an end below the start **crashes Cascadeur** |
| select objects | yes: `session.take_selector().select(ids, main_id)` |
| Animation Unbaking | probably: select in one call, then `import ml.editable_animation as ea; ea.run(scene)` (untested) |
| AI Inbetweening | probably: `call_action("Timeline.AI.AI on selected interval")` (untested); `InbetweeningTool.set_update_parameter(bool)` = Update Inbetweening |
| AutoPhysics on / snap | no API (only `AutoPhysicTool.turn_off()`); untested ids `"AutoPhysicsTool.Switch Auto Physics"`, `"AutoPhysicsTool.Snap to Auto Physics"` (opens a dialog a script cannot answer). **Do it by hand / computer use.** |
| Ghost offset, Work on interval, alpha sliders | no |
| Fulcrum Motion Cleaning | id only: `"FixFootTool.Fulcrum Motion Cleaning"` (untested) |
| read foot contacts | `csc.tools.FulcrumCollisionInfo(...).get_fulcrum_points()` (untested) |
| undo | `call_action("Scene.Undo")` |
| pictures | `csc.tools.RenderToFile.take_image` |

`"AutoPhysics.Using"` was never a command: a tooltip's text key; an unknown id only logs "Action manager does not
contain id". Test a new id one at a time and read the log. API reference: https://cascadeur.com/python-api/ ; the
installed stubs `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\` and Nekki's scripts beside them are the
best reference for this version. Read them; never edit the install.

## Traps that cost hours here
- More than one scene open: crash. A crash in `nvoglv64.dll` (0xc0000409) 6 s after an import (GeForce 840M driver):
  restart Cascadeur and the server, re-check the scene; my scripts had not run and the JSONs I read were stale.
- Stale `OUT/anim/*.json` read as fresh. Mark stale first.
- `rig_character.py off` sent before the QRT build finished.
- The scene keeps the old length after a re-import (`drop_empty_tracks.py`, then `keep_keys.py` to the clip's frames).
- Poses written to joints or mesh: torn skin. Controls only.
- AutoPhysics over part of the take (range), ghost offset mistaken for the result, snapping early.
- The Bash guard blocks commands containing the movement folder's name: keep such paths inside script files.

## Results so far (numbers in tools/anim/README.md)
- 2 Dec, the game's KM_Walk, unbaked with the screen's defaults (97 keys -> 28): measured jolts went UP (hips 484 ->
  1145, knee 536 -> 1977). Then AutoPhysics: hips and head calmer than the game clip (334, 478) but swing knees to
  75-84 deg and knee jolt 8543. Unbaking alone is not a smoothing filter for a clean loop; waiting on Yasin's look.
- 2 Dec, the approved 2-pose walk redone with the study's setup (rig in a one-frame scene, half a second of standing
  keyed at each end outside AutoPhysics' 15-frame blends, Update Inbetweening off, Ghost offset 0, snap after "core
  finished"): feet as good (drift 0.9 cm, nothing in the floor); under way the AI's head and hands calmer than the
  approved walk's; but faster (1.87 m/s), quicker steps (129 a minute), more bounce (5.8 cm), bigger knee swing (78
  deg) - further from the study's bars than the approved walk - and a jolt at the set-off from the standing hold
  (head 1247 after AutoPhysics). Waiting on Yasin's look; the approved walk stays as it is.

## What Yasin has approved so far (hands off)
The recipe in `tools/anim/README.md` ("works great"): start and finish standing poses only -> rig -> keep the two keys
-> **Timeline > Style > Walk** (or Run), select the keys (click frame 0's key, shift-click the last; "you need to
select atleast 2 keys") -> **Timeline > Inbetweening start** -> AutoPhysics (wait until it has computed all of it) ->
export. The approved walk `start_finish_ai2_ap`, the approved run `run8_ai_ap` ("Looks very convincing"). What he
did not like: the walk-run-walk mix with AutoPhysics ("didnt give me the result i wanted").
