# Cascadeur: set up first, then press the button

Cascadeur 2026.2 already has a proper tool for each of our seven jobs. Most of what went wrong came from the setup those tools read, not from the tools. Every tool quietly reads four things. First, the timeline's playable range (First frame to Last frame). Second, the frames and tracks selected on the Timeline. Third, the foot contacts it detects ("fulcrum points"). Fourth, a few panel settings, such as Ghost offset. When those are right, the official order works. Rig a one-frame scene with the Quick Rigging Tool. Import the clip and check the foot contacts. Run Animation Unbaking (all three steps, never step 2 alone). Run Fulcrum Motion Cleaning for sliding feet and smooth small jitter with Tween Machine. Use AutoPhysics as a checker, and snap only a finished green ghost. Then export the joints only, as GLB at scale 0.01 and 30 fps. There is no crossfade button. To join walk, run, walk and stop, copy the clips into one scene and blend one short stride at each join, either with Paste into interval or with a short AI interval that has a key on every foot contact. Scripts can select frames and can probably run unbaking. AutoPhysics has no script switch, only some untested command names, and nothing tells a script when a slow step has finished. Two facts matter more than any setting. The trial licence on this PC ends on **8 December 2026**, and after that a Free licence saves only .casc files. The trial's terms also say it **cannot be used commercially**.

## How to read this report

Each important statement has a sureness tag in square brackets.

| Tag | Meaning |
|---|---|
| [official] | Cascadeur's own help pages, blog or release notes say it. |
| [local install] | Read in the installed program files or the log on this PC. It shows how our version really works. Nothing was run. |
| [several sources] | Two or more independent sources agree. |
| [single source] | One source only: a press article, a forum post or a search excerpt. |
| [inference] | Our reasoning from the facts. No source says it. Test it first. |

**UNTESTED** marks a step nobody has tried in our scene. Many help pages are older than 2026.2 and use older button names. Where a help page and the program disagree, both names are given; the name you see on screen is the one from the program files. The installed version is **2026.2.3** [local install] ([log](file:///C:/Users/yasin/AppData/Local/Nekki%20Limited/Cascadeur/logs/cascadeur_log.log)).

## Five guesses failed because of setup, not faulty tools

Each problem we hit has a likely cause in the help pages or the program files. None of them needs a new tool. Each needs a setting checked before the button is pressed.

| What we saw | Most likely cause | What to do instead | How sure |
|---|---|---|---|
| **AutoPhysics changed only frames 0-100** of the 159-frame take, with a step back at frame 101. | The timeline's **Last frame** was 100. AutoPhysics works on "the whole Timeline", which means the playable range, not every key ([AutoPhysics settings](https://cascadeur.com/help/autophysics_settings); [Timeline help](https://cascadeur.com/help/timeline)). Its 15-frame start and end blend (**Start End Interpolation Frames** = 15) then pulled the last frames back towards the original. | Before you turn on the Physics Assistant, click the **Last keyframe** number on the Timeline. The coloured strip above the timeline must have no grey up to the end. | [inference], strong, built on [official] facts |
| **The ghost was about 1 m to the side** and its path started there, but the snap moved him by at most 9 cm. | **Ghost offset** (Physics Settings tab > Physics group) was not 0, 0, 0. It moves the drawing only. Dragging the ghost with the Translate tool also changes it ([Physics Settings panel](https://cascadeur.com/help/interface/physics_settings)). | Set Ghost offset to 0, 0, 0. | [inference], strong |
| **The AI-filled walk-to-run gap stalled.** Speed fell from 1.4 to 0.47 m/s, then a 5 m/s dash followed, and the left foot slid back 22 cm. A longer gap still stalled, and more clip frames made it worse. AutoPhysics then turned the gap into a leap. | One long interval that spans two gaits, with few keys, gives the model no clear speed signal. Its training data is mostly walking and running "including run-ups, stops, and turns" ([80.lv interview](https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate)). So "slow down, then start a run" is an easy reading for it. The foot slide may come from Inbetweening's own Fulcrum Motion Cleaning, which is on by default ([Inbetweening help](https://cascadeur.com/help/category/278)). The leap happened because the feet in the gap skimmed instead of planting. They were not detected as contacts, and "without fulcrums the only possible motion is ballistic" ([Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)). | Keep each AI interval to about one step. Put a key on every foot contact. Space the keys so speed rises step by step. Set the AI description to the new gait. Check the contacts before AutoPhysics. (Job 2) | [inference], medium |
| **Animation Unbaking seemed to do nothing.** | There are three possible causes. (a) Only step 2 ran on a clip keyed on every frame. Step 2 adds keys only in gaps longer than 3 frames, so on a baked clip it only relabels the interpolation. Its own error text says to run "prepare keys by fulcrums at the beginning" ([editable_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/ml/editable_animation.py)). (b) The selection was incomplete. It needs one character, at least one character track included, and the frames, all inside the playable range. Otherwise it stops and shows a message box inside Cascadeur. (c) It is built to stay close to the original (within **Interpolation difference**), so playback looks almost the same. The change shows on the Timeline as far fewer keys. | Run all three steps, or the one **Animation unbaking** button, with the character, its tracks and the frames selected. Judge by the key count first, then by playback. (Job 1) | [local install] for (a) and (b); [inference] for which one happened |
| **`call_action("AutoPhysics.Using")` did nothing.** | It is not a command. It is a cut-off tooltip text key, "AutoPhysics.Using only key frames". The log says "Action manager does not contain id: AutoPhysics.Using". An unknown command only writes an error to the log, and the script call still reports ok ([log](file:///C:/Users/yasin/AppData/Local/Nekki%20Limited/Cascadeur/logs/cascadeur_log.log)). | The real command names are of the form "AutoPhysicsTool.Switch Auto Physics". Try them one at a time and read the log. **UNTESTED.** (Job 6) | [local install] |

Three more problems follow the same pattern. **Snapping too early put the stop into the floor**: the snap took a half-finished solve, and the stop sat inside the last 15 frames, which are blended back to the original [inference]. **Writing poses onto the joints tore the skin**: the rig recomputes joints from its controllers, so only controllers should be keyed [inference, matches the [official] advice in Job 4]. **After Rig mode off, every frame became a key**: Rig mode off writes every joint's position, rotation and scale on every frame of the scene ([rig_mode/off.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/off.py)) [local install]. All of these share one root: each tool acted on a range, a selection, a contact or a display setting we had not checked.

## Job 1 — smoothing: Animation Unbaking does the real work, in three steps

A clip keyed on every frame is hard to smooth, because every key holds its own small error. **Animation Unbaking** rebuilds the clip from far fewer keys with smooth curves. It came in 2024.1 and is made for mocap and other recorded motion [several sources] ([Unbaking help](https://cascadeur.com/help/category/221); [CG Channel](https://www.cgchannel.com/2024/03/nekki-unveils-cascadeur-2024-1/); [80.lv](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1)). The result is smoother but no longer an exact copy, and fine detail can be lost [official] ([2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)).

| Step | Name on the help page | Name in 2026.2 | What it does |
|---|---|---|---|
| 1 | Auto Interpolation Keys | Prepare keys by fulcrums | Puts keys where the foot contacts change, and at the top of a jump [official]. |
| 2 | Adjust Keys and Interpolations | Adjust keys and interpolation | Adds a key only where the curve strays more than **Interpolation difference** from the original. Picks Bezier or Bezier clamped, and IK or FK, for each gap. A gap with the foot planted at both ends always gets **Bezier clamped + IK**, so the foot cannot slide [local install]. |
| 3 | Auto Unlock | Adjust AutoPosing lock state | Unlocks as many AutoPosing controllers as it can, so AutoPosing smooths away small noise [official]. |
| all | — | Animation unbaking | Probably the single button that runs all three steps [inference]. |

Sources: [Unbaking help](https://cascadeur.com/help/category/221); [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [editable_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/ml/editable_animation.py); UI names in [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm).

**What step 2 needs, read from its code** [local install]. It needs exactly one character; with several rigs and none selected it says "Please select one character". At least one character track must be included in the Timeline's track selection, or it says "Select at least one character layer". It works on the selected frames, cut to the playable timeline range. If only one frame is selected, it uses the whole clip from the first key to the last. All selected tracks must share the same keys, or it stops with "Each layer must contain the same keys. Use prepare keys by fulcrums at the beginning." It keeps the original pose on the first and last frame. Unbaking also needs **fulcrum groups** on the rig, and the Quick Rigging Tool makes them [official; local install] ([Unbaking help](https://cascadeur.com/help/category/221); [main_actions/actions.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/main_actions/actions.py)).

### The other cleanup and clearing tools

| Tool | Where it is | What to select first | Use it for |
|---|---|---|---|
| **Fulcrum Motion Cleaning** | Toolbar button | Nothing (whole clip), or Interval Edit Mode on + an interval | Foot sliding and foot popping [official] |
| **Tween Machine** | Its own tab on the right of the viewport, next to Scene Settings; also **Window > Tween machine** | The controllers and **Selected Frames** | Small jitter on one body part. The nearest thing to a smoothing filter [official] |
| **Keyframe reduction** | **Scripts > Animation Scripts > Keyframe reduction** | The tracks and frames | Thinning keys before hand work. It keeps every Nth key and ignores contacts, so it is **not** a smoothing tool [local install] |
| **Euler filter** | **Scripts > Rig additional > Switch euler filter for selected** > Turn on | The controllers | Sudden rotation flips [local install] |
| **Untwist** | **Scripts > Animation Scripts > Untwist Animation** | The object to untwist (plus children to keep) | A twisted limb [local install] |
| **Mocap Cleaning** | Toolbar, Mocap section | An interval | Jitter in video mocap. It "tends to smooth motion", so fast moves go soft [official]. Optional for Mixamo clips |
| **Collision Penetration Cleaning** | Toolbar button | The controllers + an interval, with **Muscle Stiffness** below 100 | Body parts passing through things. In 2026.2 it also runs inside AutoPhysics [official] |
| **Easing** (new in 2026.2) | **Easing** button on the Timeline | An interval | Changes speed inside an interval without changing the path. For timing bumps, not jitter [official] |
| **Clearing keys** | **F** = add or remove a key on this frame. **Alt+F** = on all selected frames. Timeline actions: Remove frames, Clear custom tangents, Reset easing weights, interpolation "on selected interval". **Scripts > Animation Scripts > Remove step interpolation frames** | Frames and tracks | Deleting or relabelling keys. Nothing is refitted [official; local install] |

Sources: [Fulcrum Motion Cleaning](https://cascadeur.com/help/category/206); [Tween Machine](https://cascadeur.com/help/tools/animation_tools/tween_machine); [keyframe_reduction model](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/models/keyframe_reduction/model.py); [switch_euler_filter.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/rig_additional/switch_euler_filter.py); [untwist_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/animation_scripts/untwist_animation.py); [Mocap help](https://cascadeur.com/help/category/203); [Collision Penetration Cleaning](https://cascadeur.com/help/category/310); [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages); [Keyframes help](https://cascadeur.com/help/tools/timeline_tools/keyframes).

### The settings that matter

| Setting | Where | Default | What it changes |
|---|---|---|---|
| Interpolation difference | Scene Settings > Animation Unbaking | 20 | Lower = more keys, closer to the original, more original jitter kept. Higher = fewer keys, smoother, looser [official; inference for the direction] |
| AutoPosing precision | Scene Settings > Animation Unbaking | 1 | Largest pose difference allowed in step 3 [official] |
| Adjust fingers lock state | Scene Settings > Animation Unbaking | on | Off = fingers ignored [official] |
| Clamp Preference / Ik Preference | Settings Window > Animation Unbaking Tool | 0.5 / 0.5 | Higher = prefer Bezier clamped / prefer IK [official] |
| Fix Foot Length | Scene Settings (Fulcrum Motion Cleaning) | on | Stops foot popping [official] |
| Inside Fulcrum Interval Smoothness Frame Count | Settings Window (Fulcrum Motion Cleaning) | 1 | Raise it if a foot lifts too fast. Above 1, the tool changes the clip again on every run [official] |
| Factor | Tween Machine > Advanced Settings | 0-100 | Strength of the pull towards the filter target [official] |

Sources: [Unbaking help](https://cascadeur.com/help/category/221); [Unbaking Tool settings](https://cascadeur.com/help/category/228); [Fulcrum Motion Cleaning settings](https://cascadeur.com/help/category/243); [Tween Machine](https://cascadeur.com/help/tools/animation_tools/tween_machine).

### Do this, in this order

1. **Save a copy** of the scene (.casc) before you start.
2. **Make the timeline cover the whole clip.** On the Timeline, click the **Last keyframe** number. This sets the end of the playable range to the last key [official] ([Timeline help](https://cascadeur.com/help/timeline)). Unbaking works only inside that range [local install].
3. **Turn the Physics Assistant off** if it is on. The contact display cannot run at the same time ("AutoPhysics is enabled. The Fulcrum Visualizer cannot be used simultaneously.") [local install].
4. **Check the foot contacts.** Click **Show fulcrum points** on the Toolbar (foot-and-eye icon; the help calls it Show All Fulcrum Points). Play one stride. Each planted foot must have a **green** border for the whole time it is down [official]. If a contact is missed, select that foot's point controller and go to the key where it lands. Set **Object Properties > Fulcrum Point tab > Fulcrum State = Enforce**. On the key where it lifts, set **NotFulcrum** [official] ([Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)). Do **not** use Alt+R or Shift+R for this; they belong to a different system (Job 3).
5. **Only if a curve flips or a limb twists:** use **Scripts > Rig additional > Switch euler filter for selected > Turn on**, or **Scripts > Animation Scripts > Untwist Animation** [local install].
6. **Show the unbaking buttons** if they are hidden: **Settings menu > Settings Window > Toolbar Visible**, then tick the Animation unbaking section. Inside 2026.2 it is called "AutoInterpolation" [official; local install] ([Toolbar help](https://cascadeur.com/help/interface/toolbar)).
7. **Select:** click the character. On the Timeline, include all its body tracks. Select the clip's frames, or leave one frame selected to mean the whole clip [local install].
8. **Leave Scene Settings > Animation Unbaking > Interpolation difference at 20** for the first try [official].
9. **Click Animation unbaking**, or click the three step buttons in the order 1, 2, 3. Never run step 2 alone on a baked clip [local install].
10. **Judge the result.** Look at the Timeline first: there should be far fewer keys, roughly one for each contact change plus a few more [inference]. Then compare playback with the original. If it is too floaty or the swing foot drifts, lower Interpolation difference and run again on a fresh copy. If the old jitter is still there, raise it [inference].
11. **If the feet still slide,** run **Fulcrum Motion Cleaning** once. For the whole clip, just click it. For part of the clip, turn on **Interval Edit Mode** (Timeline button), select the frames, then click it. Keep **Fix Foot Length** on [official].
12. **If a little jitter is left on one body part** (head or hand), select its controller and the frames. Open the **Tween Machine** tab and choose **Selected Frames**. Pick the **Average** or **Interpolation** filter, set a low **Factor**, and tick only the axes that shake [official; the values are inference].
13. **For a looping clip,** check the seam with **Timeline > Create cycle** [official] ([Animation Cycles](https://cascadeur.com/help/tools/timeline_tools/animation_cycles)). After unbaking, the speed can kink at the seam, because each end is fitted from its own side only [inference].
14. **Save.** Then run AutoPhysics if you want it (Job 3) and export (Job 5).

### Not sure or untested

The unit of Interpolation difference is not documented. **Seen on screen, 2 Dec 2026:** a fresh 2026.2.3 scene on this PC showed Interpolation difference **5**, AutoPosing precision **3** and Fingers relative difference **3**, not the help page's 20 / 1 / 1; "Using only key frames" was on; Ghost offset was -150, 0, 150. Unbaking the game's walk with those values turned 97 keys into 28 and made the measured jolts larger, not smaller (`tools/anim/README.md`). Nobody has documented whether steps 1 and 3 respect the selected frames the way step 2 does; they run in compiled code. 2026.2 has no "Mocap Cleaning" text in its interface files, so the button may have a new name; check the Toolbar ([app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)). A **Keep Key Frames** option for Fulcrum Motion Cleaning exists in 2026.2 but has no help text. It may be the 2025.2 feature that limits cleaning to keyframes ([Digital Production](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/)) [single source]. Nobody has documented whether **Alt+F** on a fully baked interval also deletes its two end keys; to be safe, select only the inner frames. Avoid Rig mode's **Clear animation data** and the Timeline's **Iterative process**; neither is documented. One press article claims 2026.2 added jitter "smoothing controls". The official 2026.2 post lists **Easing** instead, which is not a jitter filter [official contradicts single source] ([2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)).

## Job 2 — joining clips: no crossfade button exists, so blend one short stride at each join

Cascadeur has **no clip editor and no crossfade command**. No help page lists a clip track, a sequence editor or a crossfade between two clips [inference from the docs]. The new 2026.2 Animation Layers cannot crossfade over time either. Layer weight cannot be keyed ("Animatable layer weight" is listed as missing), and AI interpolation works only on the Base Layer [official] ([Additive Layers](https://cascadeur.com/help/category/318)). So a walk-run-walk-stop take is built from three groups of tools: copy tools to bring the clips into one scene, timing tools to fit them, and a blend at each join.

| Command | Shortcut | What it does |
|---|---|---|
| Copy / Paste | Ctrl+C / Ctrl+V | The positions of the selected controllers on one frame |
| **Paste into interval** | Ctrl+Alt+V | Pastes one pose over the whole interval around the current frame and makes it Fixed. In Interval Edit Mode with a Linear or Bezier curve, it **blends** with a fall-off |
| **Copy Interval / Paste Interval** | Ctrl+Shift+C / Ctrl+Shift+V | All positions of the selected objects over the selected frames |
| Copy / Paste timeline interval | Edit menu | The frames plus their interpolation types; only the frames that fit are pasted |
| Copy / Paste Tracks Hierarchy | Edit menu | Moves tracks between scenes that have the same objects |
| Resize Interval / Track Stretching Mode | Timeline menu / Timeline | Makes an interval longer or shorter; selected keys keep their relative places |

Sources: [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools); [Track Stretching](https://cascadeur.com/help/tools/timeline_tools/track_stretching_mode) [single source: search excerpt]. Shortcuts differ between help pages, and 2026.1 "moved some timeline items from Edit to Timeline menu" ([2026.1 notes](https://cascadeur.com/help/category/312)). Check both menus on screen.

The **Copier settings** (Settings tab > Copier panel) control a paste. **Mode** can be Global, Local or Relative (relative to a pivot you set by right-clicking a controller). **Factor** runs from 0 to 100, where 100 fully overwrites. **Pivot** can be Fixed or Moving [official] ([Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools)). Since 2025.2, relative-to-pivot copy works with AutoPosing [official] ([2025.2 notes](https://cascadeur.com/help/category/286)).

**The built-in blend is a bump, not a ramp.** Turn on Interval Edit Mode and set **Scene Settings > Interval Edit Mode > Curve** to Linear or Bezier. Select the target interval, put the current frame on its centre, and run **Edit > Paste into interval**. The centre frame gets full influence, and the influence falls to zero at both ends [official] ([Interval Edit Mode](https://cascadeur.com/help/tools/animation_tools/interval_edit_mode)). A crossfade needs influence that rises from 0 to 100% and stays there, so it takes a trick (see "Not sure or untested" below).

### How AI Inbetweening works and why it stalled

AI Inbetweening fills a selected interval from the poses on its keys. Your keys are kept exactly. The output is stored on every frame, like Fixed interpolation. It needs at least two keys, with neighbouring keys no more than **120 frames** apart [official] ([Inbetweening help](https://cascadeur.com/help/category/278)). Since 2025.3 it is an interpolation type: select an interval and click **AI** in the Interpolation selector on the Timeline. The old way, **Timeline menu > Inbetweening Start**, is still there [official] ([2025.3 notes](https://cascadeur.com/help/category/303)).

It reads the key poses, the timing and number of keys, the style, the tangents, and (since 2026.1) the surrounding interpolation [official] ([Inbetweening help](https://cascadeur.com/help/category/278); [2025.2 notes](https://cascadeur.com/help/category/286); [2026.1 notes](https://cascadeur.com/help/category/312)). **Speed comes from spacing**: more distance in fewer frames means faster [official]. The **style** of an AI interval is set from the Timeline right-click menu, in the **AI description** list. The Style item under Inbetweening Start in the Timeline menu applies only to that old button. Style is a hint, "not a strict rule" [official]. **Scene Settings > Inbetweening** has two switches, both on by default. **Update Inbetweening** re-generates AI intervals after any edit. **Fulcrum Motion Cleaning** cleans foot sliding in the result and "may overstretch limbs in some cases" [official]. It works only for humanoids, on the ground plane, with no props or stairs. Its advice for failures, which "often happens with long/complex motions", is to split the motion into parts and add more keys [official]. No source says whether it gives the same result twice; there is no seed setting [official, by absence].

**Why our gap stalled** [inference]: the model had a walk pose at one end, a run pose at the other, and a 24-frame gap between them. It had no clear speed cue. 2025.2 made it "much better on the short intervals" [official] ([2025.2 notes](https://cascadeur.com/help/category/286)), which points the same way: short intervals with many keys.

### Do this, in this order

1. **Keep one scene open at a time** (our own rule: Cascadeur crashes with more than one). Open the approved walk scene and save it as a new "take" scene.
2. **Make the timeline long enough for the whole take.** Type the final length into **Last frame**, or use **Timeline > Increase scroll bar max frame** (Ctrl+=) [official] ([Timeline menu](https://cascadeur.com/help/category/154)). Keys cannot be written past the end [local install].
3. **Bring the run in.** Open the run scene on its own. Select the rig's controllers, select the frames you need, and press **Copy Interval** (Ctrl+Shift+C). Close it and open the take scene. Put the current frame where the run should start, about one stride after the last full walk stride. Set the **Copier** to **Mode: Relative**, with **Relative to pivot** and the pivot on the pelvis. Press **Paste Interval** (Ctrl+Shift+V). 2026.2 fixed "a crash when pasting animation from a closed scene", so this path is meant to work [official] ([2026.2 notes](https://cascadeur.com/help/category/319)). **UNTESTED in our scene.** Check the feet after pasting.
4. **Repeat for the second walk.** Take the stop from the approved walk's own end. Do not generate a new stop [inference].
5. **Make each join exactly one stride long,** then choose one of these two:
   - **Blend (closest to a crossfade):** use Interval Edit Mode with Curve Linear or Bezier, select the join stride, put the current frame on its centre, then **Edit > Paste into interval** [official].
   - **AI fill:** select only the inner frames of the join stride and press **Alt+F** to delete their keys, keeping both end keys [official]. Add a key on each foot contact through the join, copying the poses from the nearest frames of the two clips. Space those keys so the distance per frame rises step by step (walk to run) or falls (run to walk). Select the join and click **AI**. Then right-click > **AI description** and pick the gait you are entering [official for the buttons; inference for the spacing]. Keep each AI interval to about one step, roughly 8-14 frames at 30 fps [inference].
6. **Protect the approved parts.** Leave them Fixed. When the joins look right, turn off **Scene Settings > Inbetweening > Update Inbetweening**, so later edits cannot re-generate them [official; inference].
7. **If a join still stalls,** change one thing at a time: add a contact key in the middle of the join; shorten the join; test once with Inbetweening's Fulcrum Motion Cleaning off; try **Easing** on the join [inference].
8. **Finish** with Animation Unbaking (if AI intervals remain), then Fulcrum Motion Cleaning, then AutoPhysics over the whole take. This is the official clean-up order after Inbetweening [official] ([Inbetweening help](https://cascadeur.com/help/category/278)).

### Not sure or untested

All of these are **UNTESTED** ideas [inference]. To turn the blend bump into a ramp, try **Neighbors** mode with **Next neighbors = 0** and **Previous neighbors = the blend length**, with the centre on the last frame of the blend. The help does not say Paste into interval follows the Neighbors setting. Another way: paste the run fully from the end of the blend stride onward, then blend a window centred on the blend's last frame, so only the rising half lands on the blend stride. **Motion Generation** (Toolbar > Run Motion Generation, with **Reference Mode** and **Edit > Select Root Motion Reference**) can make a gait change along a path. It "doesn't fully adhere to the keyframes", so treat its output as a draft only [official] ([Motion Generation](https://cascadeur.com/help/category/309)). No source says whether Easing or the Interval Edit Mode blend work on AI intervals, or how Paste Interval places a clip in space by default. No tutorial or forum thread on walk-to-run in Cascadeur was found. Results made in 2025.x will not match 2026.2, because the models were retrained "on larger datasets" [official] ([2026.2 notes](https://cascadeur.com/help/category/319)).

## Job 3 — AutoPhysics moves only the body's centre and turn, and only inside the playable range

**What it does.** AutoPhysics is not a ragdoll. Its core, the **Physics Corrector**, re-solves only two things on each frame: the **centre of mass position** and the **whole body's rotation**. It solves them to fit gravity, friction and the contacts at the fulcrum points. When no foot touches the ground, it fits a ballistic (thrown-object) arc [official] ([Physics Corrector](https://www.cascadeur.com/help/category/200)). It shows its proposal as a **ghost**, and nothing in your animation changes until you **snap** [official] ([AutoPhysics help](https://cascadeur.com/help/autophysics)). Planted fulcrum points are restored when you snap, unless **Straightforward Apply** is turned on (it is off by default) [official] ([AutoPhysics settings](https://cascadeur.com/help/autophysics_settings)). That is why its effect on a sound walk is small, a few cm at the hips, which matches the 8.9 cm we measured [inference].

**The 2026.2 names.** The help still says Switch AutoPhysics, Snap to AutoPhysics and Switch Frozen AutoPhysics. On screen, 2026.2 shows a **Physics Assistant** button on the Toolbar (ghost icon). Its drop-down holds **Snap to Physics**, **Freeze Physics** and **Set priority frame** [local install] ([tool_auto_physics.dll](file:///C:/Program%20Files/Cascadeur/tool_auto_physics.dll)).

**Which frames.** It works on **the whole Timeline**, meaning the playable range from First frame to Last frame. Keys beyond Last frame are ignored. To limit it, turn on **Work on interval** in the Physics Settings tab (off by default) and select an interval [official] ([Physics Settings panel](https://cascadeur.com/help/interface/physics_settings)). The first and last **15 frames** are blended back towards the original (**Start End Interpolation Frames** = 15, in the Settings Window's AutoPhysics settings) [official] ([AutoPhysics settings](https://cascadeur.com/help/autophysics_settings)).

**Contacts decide everything.** A point counts as a fulcrum when it is near the ground and still or nearly still. One fulcrum on an interval is enough for the body to count as standing. Mesh objects have **no collisions by default**, so make sure a floor collider exists [official] ([Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)). On a Quick-Rigged biped, only the hands, feet and toes can become contacts; every other body part is set to fulcrum state 2, which is most likely NotFulcrum [local install; inference for the name] ([qrt/biped/constants.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/rigs/qrt/biped/constants.py)). AutoPhysics "generally cannot work with stay-in-place animation", because a sliding foot is not a contact and the body jumps [official] ([Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points); [Cascadeur FAQ](https://teletype.in/@cascadeur/sHa-pJUR3-H)). Watch out for two confusing shortcuts: **Change fulcrum (Alt+R)** and **Change to fulcrum key (Shift+R)** switch the rig's own internal physics on keys. They do **not** set ground contacts [official] ([Interpolation menu](https://cascadeur.com/help/interface/main_menu/interpolation_menu); [Timeline menu](https://cascadeur.com/help/category/154)). The Toolbar button **Using only key frames** (foot-and-key icon) makes contact detection use keyframes only. It is locked while AutoPhysics is on, so set it first. Leave it off for clips keyed on every frame [local install; single source for the lock].

| What you see | Meaning |
|---|---|
| Ghost **green** | Fine, apart from small changes [official] |
| Ghost **red** | No physically valid solution. Fix the poses or timing by hand; never snap it [official] |
| Ghost **light blue** | Frozen; it does not show your latest edits [official] |
| Ghost in its **calculation** colour | Still solving. 2026.2 has separate Calculation, Error, Frozen and Finished colours [local install] |
| Strip above the timeline **orange** | No contacts (ballistic) [official] |
| Strip **yellow / green** | Few / many contacts [official] |
| Strip **grey** | AutoPhysics is not used on these frames [official] |

Sources: [AutoPhysics help](https://cascadeur.com/help/autophysics); [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm).

**Timing.** Recalculation starts **0.5 s** after an edit, and the solver can run for up to **20 s** (Max Solver Time Seconds) [official] ([AutoPhysics settings](https://cascadeur.com/help/autophysics_settings)). **Freeze Physics** stops updates, so the result you checked is the one you snap [official].

**Snapping.** In 2026.2, **Snap to Physics** opens a dialog: "Apply AutoPhysics: Which frames should AutoPhysics results be applied to? **All Frames / Only keys**" [local install] ([tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)). On a clip keyed on every frame the two give the same result. On a sparse, unbaked clip, "Only keys" keeps your keys but lets the curves fill the frames in between, so a heel strike between keys can differ from the ghost. "All Frames" bakes every frame [inference]. If a prompt says "The layer is missing a keyframe for AutoPhysics on frame {}", answer yes [local install; inference]. The Timeline button **Fixing interpolation on change interval** turns the snapped frames to Fixed when it is on [official]. After the snap, Cascadeur asks whether to turn off the extra features (Secondary Motion and the smoothing), which are "meant to be used once" [official] ([AutoPhysics help](https://cascadeur.com/help/autophysics)).

**When it makes motion worse.** It gets worse when contacts are missed (orange where a foot is down, which becomes a leap), when the snap is taken before the solve finishes, when a stop sits inside the 15-frame end blend, and when the per-frame correction of the centre of mass adds shaking. That last one is how head jerk rose from 653 to 2347 in one earlier run [inference]. The controls for this are the 2026.2 blend sliders: **Physics Alpha, Compensation alpha, Secondary alpha, Rotation alpha, Trajectory alpha, Separation alpha** [local install] ([app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)). There are also the toggles **Smooth trajectory** and **Smooth rotation**. Smooth trajectory is off by default; for Smooth rotation, sources disagree, so check the panel [official] ([AutoPhysics settings](https://cascadeur.com/help/autophysics_settings); [Smooth Trajectory](https://cascadeur.com/help/category/223)). **Set priority frame** keeps one frame's pose exactly. Use it sparingly: too many lower accuracy and slow the program [official] ([Physics help](https://cascadeur.com/help/animation/physics)).

### Do this, in this order

1. **Physics Assistant off.** Click the **Last keyframe** number on the Timeline, or type the true last frame into **Last frame** [official].
2. **If the start or the stop matters,** pad the take with about 15 still frames at each end, because of the end blend [inference].
3. **Check that a floor collider exists** and the feet touch it [official].
4. **Show fulcrum points** and check every stance phase (Job 1, step 4). Leave **Using only key frames** off for clips keyed on every frame [inference].
5. Open the **Physics Settings** tab (right of the viewport). In the **Physics** group, set **Ghost offset = 0, 0, 0**. Leave **Work on interval** off to cover the whole take, or turn it on and select the frames [official].
6. **Turn on the Physics Assistant.** Wait at least 20 s after your last edit, until the ghost leaves its calculation colour [official; inference for the wait].
7. **Read the strip.** A walk must show green or yellow everywhere. A run may show orange only in its flight phases. Grey anywhere means the range is wrong [official; inference].
8. **Fix any missed contacts** (Fulcrum State = Enforce) and wait again. **Never snap a red ghost** [official].
9. **Click Freeze Physics,** then **Snap to Physics > All Frames** [local install; inference].
10. **Measure** foot plants, the floor, speed and head jerk against the original. If anything is worse, undo (Ctrl+Z). Then try one change: lower **Physics Alpha**, or turn on **Smooth trajectory / Smooth rotation**, and run again [inference].

### Not sure or untested

The help pages do not explain All Frames and Only keys; the meaning above comes from the dialog wording. The default colour of each ghost state is not documented, so watch it once and note when it changes. The "4 sliders" of 2024.3 are not named in text; 2026.2 shows six alpha sliders [official; local install]. The per-frame fields `vertical_jerk`, `horizontal_jerk` and `rotation_blending` on the centre of mass have no documentation [local install]. No official text guide covers AutoPhysics on Mixamo imports. The video "Physics Pipeline | Everything You Need to Know about AutoPhysics" (25:54) covers it but could not be read ([tutorial](https://cascadeur.com/tutor/physicspipeline2025)).

## Job 4 — the rig: rig a one-frame scene, then key controllers, never joints

The Quick Rigging Tool (QRT) builds Cascadeur's standard rig on top of our Mixamo bones. The rig is driven by **point controllers** and **box controllers**, and those are what an animator keys. "The main rig elements used for working with characters are Point Controllers" [official] ([Kinematics](https://cascadeur.com/help/kinematics_in_cascadeur)). A joint (bone) is the rig's **output**, recomputed from the controllers on every update. A value written to a joint fights the rig, which is why the skin tore [inference]. Each body part usually has three point controllers: a **Main** point at the start of the joint, a **Main Direction** point that sets which way it faces, and an **Additional** point to the side that sets its roll [official] ([Point Controllers](https://cascadeur.com/help/point_controllers)). Box controllers drive the parts "not affected by physics", such as fingers and twist bones [official] ([Kinematics](https://cascadeur.com/help/kinematics_in_cascadeur)).

**Rig mode is destructive.** Entering Rig mode deletes the existing rig, replaces it with prototype objects and resets the character to its T-pose [single source] ([Rig Info](https://cascadeur.com/help/rig/rig_structure/rig_elements/rig_info); [rig_mode/on.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/on.py)). Leaving it rebuilds the rig and writes **every joint on every frame**. It runs the automatic **AutoPosing update** only when the scene is exactly **one frame long** [local install] ([rig_mode/off.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/off.py)). So rig a one-frame scene first and import the animation afterwards. That is also the official Mixamo order: build the rig, then use **File > Import > Animation** [official] ([Mixamo in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur)). The build takes **6-33 s** on this PC. It is done when the log shows "Command: Create rig from qrt", and it has failed if the log shows "QRT tool failed" [local install] ([log](file:///C:/Users/yasin/AppData/Local/Nekki%20Limited/Cascadeur/logs/cascadeur_log.log)).

**Template facts.** The bundled `Mixamo_Namespace_Template_New` expects `mixamorig:` names and includes fingers 1-3. `Mixamo_No_Namespace_Template_New` has no fingers. The `meshy` template is for Meshy's own bone names, not Mixamo names [local install] ([autorig_templates](file:///C:/Program%20Files/Cascadeur/resources/autorig_templates/)). Godot's GLB turns `mixamorig:` into `mixamorig_`, so a copy of the Namespace template with that one change is the right base [inference]. **The chest disagrees:** the template maps chest = **Spine1**, while the help page says **Spine2** [local install vs official]. No template maps the end bones (HeadTop_End, finger 4, Toe_End) [local install]. The **"Main hinge point projection is equal to hinge additional point position"** error fits a rig built at metre scale, where the elbow offsets are tiny. Importing at ×100, Cascadeur's centimetre scale, is the real fix and not a workaround [inference].

**AutoPosing.** It "predicts the pose that you want to make" from a few controllers, and needs the standard rig [official]. Select the whole character and click **Enable AutoPosing tool** on the Toolbar. Active controllers turn **blue**; inactive ones are **green** and follow the active ones. The ankles are always active. **Shift+Z** switches the lock. **R** fixes or unfixes a controller. Do not fix the elbows or knees [official] ([AutoPosing](https://cascadeur.com/help/autoposing)). An **IK** key fixes positions in world coordinates; an **FK** key is local to the parent. Parts you animate by hand next to Inbetweening should be FK, on their own tracks [official] ([Kinematics](https://cascadeur.com/help/kinematics_in_cascadeur)).

### Do this, in this order

1. **Start a new, empty, one-frame scene.** Import the player_v4 GLB at ×100 (Job 5). Check that the Root's **Local Scale** reads correctly [official] ([Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)).
2. Click **Rig mode** on the Toolbar. In the **Rigging tools** panel, click **Quick Rigging Tool**, then **Humanoid** (tabs: Body, Hand Left, Hand Right, Twists) [official] ([Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool)).
3. **Load our template:** click the button near the cross sign, then **Import**, and pick our `mixamorig_` copy of the Mixamo Namespace template. You can also put it in `C:\Program Files\Cascadeur\resources\autorig_templates` so the tool recognises the skeleton [official]. Blue joints are required for a working rig [official].
4. **Decide the chest on purpose:** Spine1 (template) or Spine2 (help page). The other spine joint can share the chest's prototype set ("Rigging Complex Skeletons") [official; inference].
5. **Additional Parameters:** turn **Align pelvis to thigh** on. The Mixamo templates leave it off, and the help warns that "otherwise, AutoPosing may not work properly". Leave **Hinge Logic** for Arms and Legs on **Auto** [official; local install].
6. **If the arms are perfectly straight,** bend each one a few degrees first. On Auto, a straight limb falls back to Joint or World axis instead of the real bend plane [local install] ([_qrt.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/rigs/qrt/_qrt.py)). The official way: **Joint Mode**; **Scene Settings > Manipulators > Fix rotation step** with **Fix angle** 5; **Local Mode** on the Toolbar; bend with the Rotate tool [official].
7. Click **Add rig elements** and close the QRT.
8. **Check that the elbow direction controllers point backwards.** If one is wrong, select that elbow's prototype point controller and open the **Hinge settings** tab in the Outliner. Untick **Direction controller is right** [official] ([Hinge Connections](https://cascadeur.com/help/rig/advanced_rigging/limbs/hinge_connections)).
9. Turn on **Create autoposing**, then click **Generate rig**. Wait for "Command: Create rig from qrt" in the log [official; local install].
10. **Save this as the master rig scene.** Never enter Rig mode on an animated scene again [inference].
11. **Edit only point and box controllers.** Never write to joints [official; inference].

### Not sure or untested

No 2024-2026 help page walks through the QRT for Mixamo with the current options; the Mixamo page is older. Nobody has documented what happens to the unmapped Mixamo bones after Generate rig, or which object types are safe to key from Python. No public source explains the "Main hinge point projection" error.

## Job 5 — Godot round trip: ×100 in, ×0.01 out, 30 fps, joints only

**Scale.** Cascadeur works in **centimetres**: "Cascadeur uses one unit per centimeter" [official] ([Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)). A GLB from Godot is in metres, so it comes in at ×100. Cascadeur's own Meshy bridge imports GLB with `scale_factor = 100.0` [local install] ([meshy_cascadeur_bridge.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/meshy/meshy_cascadeur_bridge.py)). The GLB import help page shows no scale or fps field [official] ([Import GLB](https://cascadeur.com/help/category/282)). The Python options do have both: `csc.glb.ImportOptions` has `scale_factor`, `fps`, `include_animation`, `include_objects` and `is_update_mode` [local install] ([glb.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/glb.pyi)).

**Import.** Use **File > Import > Import Glb/Gltf/Vrm(a)** with the **Model** or **Scene** preset for the character. Use the **Animation** preset to put a clip onto the existing skeleton. The Animation preset needs the same joint names and hierarchy, including Godot's extra "Root" bone; otherwise the Retargeting tool is needed [official] ([Import GLB](https://cascadeur.com/help/category/282); [Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)).

**Export.** The menu path is **File > Export > Export Glb/Gltf**, with the presets **Animation, Model, Scene, Scene from selected objects** and the options **Export selected intervals** and **Export selected objects** [official] ([Export GLB](https://cascadeur.com/help/category/283)). For FBX (Shift+F8), the **Animation** preset means "animation only, no models or auxiliary objects". **Bake animation** (on) writes every frame as a key, and **Apply euler filter on export** is on [official] ([Export FBX/DAE](https://cascadeur.com/help/getting_started/export_fbxdae)). For Godot, the reliable route is the script, because it sets scale and fps exactly: `csc.glb.ExportOptions` with `scale_factor = 0.01`, `fps = 30`, `include_animation = True`, `for_selected_interval = True` and `for_selected_objects = True`, with only the original joints selected, then `csc.glb.process_export(scene, path, options)` [local install] ([glb.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/glb.pyi)). This is the route that already imports correctly in Godot. Keep 30 fps everywhere. 60 fps doubles the data for no visible gain on a clip authored at 30 [inference].

**Root motion.** "Root joints are not linked to the rig. If you move the rig, the root stays where it is." So all travel ends up in the hips [official] ([Root Constraint](https://cascadeur.com/help/tools/animation_tools/root_constraint)). Cascadeur's way to fix that is the **Root Constraint**. In Rig mode, select the root joint, then the pelvis rigid body. The options include **Follow on Y axis** and **Follow Rotation** [official, page only partly read; local install] ([root_constraint.partscasc](file:///C:/Program%20Files/Cascadeur/resources/scripts/parts/final_rig/constraints/root_constraint.partscasc)). In Godot, `AnimationMixer.root_motion_track` must point at a bone that has a **position track** [official] ([Godot AnimationMixer](https://docs.godotengine.org/en/stable/classes/class_animationmixer.html)). The simpler, fully predictable route is to keep travel in the hips and move it onto Root in a Godot import step [inference]. **Commands > Custom Export > Export in-place animation** does the opposite: it zeroes the root's travel before export [local install] ([export_inplace_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/commands/custom_export/export_inplace_animation.py)). The **Motion Generation** tool (called Root Motion in 2026.1) generates motion from a path. It does **not** set up game root motion [official] ([2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)).

### Do this, in this order

1. **Import:** `csc.glb.ImportOptions` with `scale_factor = 100.0`, `fps = 30` and `include_animation = True`. For a clip onto the rigged character, use the **Animation** preset [local install; official].
2. **Before export,** click the **Last keyframe** number and select exactly the clip's frames on the Timeline.
3. **Select only the original joints** (Root and `mixamorig_*`), not controllers or rig objects.
4. **Export by script:** `scale_factor = 0.01`, `fps = 30`, `include_animation = True`, `for_selected_interval = True`, `for_selected_objects = True` [local install].
5. **In Godot,** check that the bone names are unchanged, the length and fps match, and the feet plant. Compare with the approved clip.
6. **Do every export you need before 8 December 2026** (Job 6).

### Not sure or untested

Nobody has confirmed whether the GLB exporter honours the per-joint FBX Export flags (**Is exported**, **Export Translate Animation**), or whether the GLB **Animation** preset drops the meshes. The Root Constraint route is **UNTESTED**. A user complaint says it "always lands the root bone to the ground" [single source] ([forum](https://cascadeur.com/forum/tips/678-root-motion-question)). There is no Cascadeur page about Godot.

## Job 6 — scripting: selection and unbaking yes, AutoPhysics barely, and no "finished" signal

**Where the API is.** The official reference is [cascadeur.com/python-api](https://cascadeur.com/python-api/) [official]. On this PC, the best reference is the stub folder `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\`, new in 2026.2, plus Nekki's own bundled scripts [local install]. The help says "Python 3.8", but 2026.2.3 ships Python 3.11 [official vs local install] ([Python Scripting](https://cascadeur.com/help/category/184)). Every scripted change is one undo step named after the edit [official] ([Python API help](https://cascadeur.com/help/category/215)).

**The MCP script server** ships in 2026.2.3 as version 0.3.1 [local install] ([server.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/mcp/script_server/server.py)). Start it with **Scripts > MCP > Start script server** [local install; single source for the menu]. It listens on `http://127.0.0.1:8765/mcp`, has no password, and has one tool, `run_script`. It runs code at the next idle moment and waits **30 s** at most. A script that runs longer still finishes, but its answer is lost. A script still queued after 30 s is **never run** [local install]. Output from `print()` comes back under "messages", not "stdout" [local install]. Nekki first advertised MCP in **2026.3**, which is already out and "connects external AI assistants such as Claude Code", so the server will likely change after an upgrade [official] ([2026.3 blog](https://cascadeur.com/blog/view/cascadeur-2026-3-mcp-facial-animation-creature-animation)).

| Task | Can a script do it? | How | Sureness |
|---|---|---|---|
| Select frames and tracks | **Yes** | `session.take_layers_selector().set_full_selection_by_parts(ids, first, last)` inside a modify with session. **An end below the start crashes Cascadeur** | [local install] |
| Select objects | **Yes** | `session.take_selector().select(ids, main_id)` | [local install] |
| Animation Unbaking | **Probably** | In a second call: `import ml.editable_animation as ea; ea.run(scene)`. This is the same module the button uses | [local install]; **UNTESTED** |
| AI Inbetweening | **Probably** | Select, then `call_action("Timeline.AI.AI on selected interval")`. Or set `Interval.interpolation = AI` (value 7) through the layers editor. `InbetweeningTool.set_update_parameter(bool)` is the Update switch | [local install]; **UNTESTED** |
| AutoPhysics on | **No API.** Command name only | `call_action("AutoPhysicsTool.Switch Auto Physics")`. The API itself can only turn it **off** (`AutoPhysicTool.turn_off()`) | [local install]; **UNTESTED** |
| Snap to Physics | **Not fully** | `call_action("AutoPhysicsTool.Snap to Auto Physics")` opens the All Frames / Only keys dialog, which a script cannot answer | [inference]; **UNTESTED** |
| Ghost offset, Work on interval, alpha sliders | **No** | No function found | [local install] |
| Fulcrum Motion Cleaning | Command name only | `"FixFootTool.Fulcrum Motion Cleaning"` or `"View.FixFoot"` | [local install]; **UNTESTED** |
| Read foot contacts | **Yes** | `csc.tools.FulcrumCollisionInfo(...).get_fulcrum_points()` | [local install] |
| QRT rig build | **Yes** | `RiggingWindow.create_from_qrt_by_fileName`, then wait | [local install] |
| GLB import and export | **Yes** | `csc.glb.process_import` / `process_export` | [local install] |
| Undo | **Yes** | `call_action("Scene.Undo")`, as Nekki's own export scripts do | [local install] |
| Review pictures | **Yes** | `csc.tools.RenderToFile.take_image` | [local install]; [single source] ([ysk424/cascadeur-mcp](https://github.com/ysk424/cascadeur-mcp)) |

Sources: [stubs](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/tools/__init__.pyi); [scenes.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/pycsc/datatypes/domain/scenes.py); [app stubs](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/app/__init__.pyi); [layer.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/layers/layer.pyi).

**Waiting for slow steps.** No function reports that a tool has finished [local install]. These signals work. Each finished edit writes a `Command: <name>` line to `%LOCALAPPDATA%\Nekki Limited\Cascadeur\logs\cascadeur_log.log`. A cheap check can be polled, such as whether a `RigInfo` object exists yet. `GET /health` shows how many scripts are queued [local install]. For AutoPhysics and AI there is no "computing" flag. The only way is to read positions on a few frames until two checks in a row match [inference]. A step sent too early fails: one rig step ran before the rig's main point existed and raised a `TypeError` [local install] ([log](file:///C:/Users/yasin/AppData/Local/Nekki%20Limited/Cascadeur/logs/cascadeur_log.log)).

**Silent failures and crashes.** A modify call that fails returns `False` and puts the error only in the log, while the MCP answer still says `ok: true` [local install] ([README](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/mcp/script_server/README.md)). An unknown command name only logs an error. Writing a key past the last frame raises "cannot set value on frame…". Deleting a non-empty layer is forbidden. "If scene_updater is in invalid state, the program will crash" [official; local install]. With several scenes open, the scene the server passes in and the current tab used by tools and printing can be different tabs; that is a likely cause of the multi-scene crash [inference]. The **nvoglv64.dll 0xc0000409** crash after a GLB import is a driver crash. It is reported in other OpenGL programs, never yet in Cascadeur. This PC has a 2014 GeForce 840M on OpenGL 4.1 with driver 581.80 [several sources, other apps] ([NVIDIA forum](https://forums.developer.nvidia.com/t/davinci-resolve-studio-crashes-caused-by-nvoglv64-dll-fatal-app-exit/330043)).

**The licence.** The log says "License name: Monthly Pro", "License flags: export, profeatures, trial", "License end data: 2026-12-08" [local install]. The trial has all the Pro tools, can be claimed once per major version, and "can't be used commercially". A Free licence exports **.casc only**. **Indie** lacks Retargeting, Scene Linking and "Environment Interaction in AutoPhysics" [official] ([Cascadeur FAQ](https://cascadeur.com/help/category/57); [Plans](https://cascadeur.com/plans)). A script can check `app.is_export_available()` at the start of a session [local install].

### Do this, in this order

1. **Keep one scene tab open.** Start the server with **Scripts > MCP > Start script server**. Check `GET /health`.
2. **Check the licence** with `app.is_export_available()`.
3. **Keep each call under 30 s.** Split work into small calls.
4. **Select in one call, act in the next.** For example, select the frames, then call `ea.run(scene)` for unbaking [inference].
5. **After each call,** read the return value **and** the log. `ok: true` is not proof of success.
6. **Wait by signal, never by a fixed sleep:** a `Command: <name>` line, an object that now exists, or values that have stopped changing.
7. **Do AutoPhysics by hand** (Job 3). To script it, test one command name at a time and read the log after each [inference].
8. **Undo a bad step** with `call_action("Scene.Undo")`.

## Job 7 — the whole workflow, in one place

This combines the six jobs into one path. It follows the official chain: import, rig, unbake, edit, AutoPhysics with the cleaning tools, export [official] ([2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [Mocap Cleanup Course](https://cascadeur.com/skill-path/mocapcleanupcourse)). Two rules hold at every step. Change one thing at a time, so you always know what caused a change. Save a copy before every step that cannot be cleanly undone.

**A. Once for the character**
1. New one-frame scene. Import the player_v4 GLB at ×100 (Job 5).
2. Rig mode > Quick Rigging Tool > Humanoid > our `mixamorig_` template. Decide the chest. Turn on Align pelvis to thigh. Click Add rig elements and check the elbows. Turn on Create autoposing and click Generate rig (Job 4).
3. Wait for "Command: Create rig from qrt". Save as the master rig scene.

**B. For each clip**

4. Open a copy of the master. Import the clip with the **Animation** preset at 30 fps.
5. Click the **Last keyframe** number on the Timeline.
6. Physics Assistant off. **Show fulcrum points.** Fix any missed contacts with Fulcrum State.
7. Select the character, its tracks and the frames. Run **Animation unbaking** (all three steps). Check the key count, then playback.
8. **Fulcrum Motion Cleaning** if the feet slide. **Tween Machine** for small leftover jitter. Save.

**C. Joining** (Job 2)

9. Build the take in one scene with Copy Interval / Paste Interval (Copier: Relative to pivot).
10. Make each join one stride long. Use Paste into interval in Interval Edit Mode, or a short AI interval with a key on every contact. Turn Update Inbetweening off when the joins are right.
11. Unbake any AI intervals that remain. Run Fulcrum Motion Cleaning once.

**D. Physics check** (Job 3)

12. Last keyframe clicked; Ghost offset 0, 0, 0; floor collider present; strip checked; ghost finished and green.
13. Freeze Physics > Snap to Physics > All Frames. Measure the result and undo if it is worse.

**E. Export** (Job 5), **before 8 December 2026**

14. Select the clip's frames and the original joints only. Export GLB with `scale_factor = 0.01` and `fps = 30`.
15. In Godot, check the bone names, the length, the foot plants, the floor and head jerk against the approved clip.

## Conclusion

The biggest change in understanding is that Cascadeur's "smart" tools are optimisers fed by **one shared input: the foot contacts**. Unbaking places its keys at contact changes and locks planted feet. Fulcrum Motion Cleaning pins contacts. AutoPhysics turns any frame without contacts into a jump. AI Inbetweening runs its own contact cleaning. So checking contacts with Show fulcrum points before each tool is the cheapest step with the widest effect. The second biggest is that **range and selection are invisible inputs**. The playable range limits both AutoPhysics and unbaking, and a missing track selection stops unbaking with a message box a script never sees. Most of our failed guesses were these hidden inputs, not bad tools.

For planning, scripting is best kept to what it does reliably: selecting, measuring, rigging, importing and exporting. The modal and slow steps, AutoPhysics above all, stay by hand until the command names are tested one at a time. Time is now the tightest limit. Six days remain on a trial that forbids commercial use and that, once it ends, stops GLB export. Before 8 December, decide whether to export every clip the game needs or to buy a licence. The three features Indie lacks (Retargeting, Scene Linking, Environment Interaction in AutoPhysics) do not seem to be ones this pipeline uses [inference], but check Indie's commercial terms first. Wait to upgrade to 2026.3 until that is settled, because it changes the MCP server, and the retrained AI models mean a re-run join will not match today's.

## Sources

**Cascadeur help pages** [official]
- Animation Unbaking: https://cascadeur.com/help/category/221 ; Unbaking Tool settings: https://cascadeur.com/help/category/228
- Toolbar: https://cascadeur.com/help/interface/toolbar
- Fulcrum Motion Cleaning: https://cascadeur.com/help/category/206 ; its settings: https://cascadeur.com/help/category/243
- Fulcrum Points: https://cascadeur.com/help/tools/physics_tools/fulcrum_points ; Custom Logic Fulcrum Point: https://cascadeur.com/help/category/291
- Tween Machine: https://cascadeur.com/help/tools/animation_tools/tween_machine
- Interval Edit Mode: https://cascadeur.com/help/tools/animation_tools/interval_edit_mode
- Collision Penetration Cleaning: https://cascadeur.com/help/category/310
- Mocap (Alpha): https://cascadeur.com/help/category/203
- Polishing: https://cascadeur.com/help/animation_pipeline/polishing
- Keyframes: https://cascadeur.com/help/tools/timeline_tools/keyframes ; Animation Cycles: https://cascadeur.com/help/tools/timeline_tools/animation_cycles
- Timeline: https://cascadeur.com/help/timeline ; Timeline menu: https://cascadeur.com/help/category/154 ; Interpolation menu: https://cascadeur.com/help/interface/main_menu/interpolation_menu
- Track Stretching Mode: https://cascadeur.com/help/tools/timeline_tools/track_stretching_mode
- Copy Tools: https://cascadeur.com/help/tools/animation_tools/copy_tools
- Inbetweening: https://cascadeur.com/help/category/278 ; Motion Generation: https://cascadeur.com/help/category/309 ; Additive Layers: https://cascadeur.com/help/category/318
- AutoPhysics: https://cascadeur.com/help/autophysics ; AutoPhysics settings: https://cascadeur.com/help/autophysics_settings ; Physics Settings panel: https://cascadeur.com/help/interface/physics_settings ; Physics Corrector: https://www.cascadeur.com/help/category/200 ; Smooth Trajectory: https://cascadeur.com/help/category/223 ; Physics: https://cascadeur.com/help/animation/physics
- Using Mixamo Rig in Cascadeur: https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur
- Quick Rigging Tool: https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool ; Rig Mode: https://cascadeur.com/help/rig/rig_mode ; Rig Info: https://cascadeur.com/help/rig/rig_structure/rig_elements/rig_info ; Hinge Connections: https://cascadeur.com/help/rig/advanced_rigging/limbs/hinge_connections
- AutoPosing: https://cascadeur.com/help/autoposing ; Point Controllers: https://cascadeur.com/help/point_controllers ; Kinematics: https://cascadeur.com/help/kinematics_in_cascadeur
- Import FBX/DAE: https://cascadeur.com/help/import_fbxdae ; Import GLB/GLTF: https://cascadeur.com/help/category/282 ; Export FBX/DAE: https://cascadeur.com/help/getting_started/export_fbxdae ; Export GLB/GLTF: https://cascadeur.com/help/category/283
- Root Constraint: https://cascadeur.com/help/tools/animation_tools/root_constraint
- Python Scripting: https://cascadeur.com/help/category/184 ; Python API help: https://cascadeur.com/help/category/215 ; API reference: https://cascadeur.com/python-api/
- Licence FAQ: https://cascadeur.com/help/category/57 ; Plans: https://cascadeur.com/plans

**Cascadeur release notes, blog and tutorials** [official]
- Release notes 2025.1: https://cascadeur.com/help/category/279 ; 2025.2: https://cascadeur.com/help/category/286 ; 2025.3: https://cascadeur.com/help/category/303 ; 2026.1: https://cascadeur.com/help/category/312 ; 2026.2: https://cascadeur.com/help/category/319
- 2024.1 preview: https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing
- 2025.1: https://cascadeur.com/blog/view/cascadeur-20251-released-faster-animation-workflows-with-ai-inbetweening ; 2025.2: https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades ; 2025.3: https://cascadeur.com/blog/view/cascadeur-2025-3-new-inbetweening-quadrupeds
- 2026.1: https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link ; 2026.2: https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages ; 2026.3: https://cascadeur.com/blog/view/cascadeur-2026-3-mcp-facial-animation-creature-animation
- Tutorials (titles and chapters only; videos not watched): Mixamo https://cascadeur.com/tutor/edit-improve-mixamo ; Unbaking https://cascadeur.com/tutor/animation-unbaking-mocap-cleanup ; Mocap Cleanup Course https://cascadeur.com/skill-path/mocapcleanupcourse ; Combining Inbetweening https://cascadeur.com/tutor/combineinbetweening ; Physics Pipeline https://cascadeur.com/tutor/physicspipeline2025 ; AutoPhysics sliders https://cascadeur.com/tutor/autophysics-sliders-simplified-workflow ; Fulcrum points https://cascadeur.com/tutor/fulcrum1
- Official FAQ (Discord copy): https://teletype.in/@cascadeur/sHa-pJUR3-H

**Press and community** [single source unless two agree]
- CG Channel 2024.1: https://www.cgchannel.com/2024/03/nekki-unveils-cascadeur-2024-1/ ; 80.lv 2024.1: https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1 ; cgpress: https://cgpress.org/archives/cascadeur-2024-1-introduces-animation-unbaking.html
- 80.lv interview on Inbetweening: https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate
- Digital Production 2025.2: https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/ ; 2026.2: https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/
- CG Channel 2026.2: https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/
- Root motion forum thread (search excerpt only): https://cascadeur.com/forum/tips/678-root-motion-question
- ysk424/cascadeur-mcp: https://github.com/ysk424/cascadeur-mcp
- nvoglv64.dll crash in other apps: https://forums.developer.nvidia.com/t/davinci-resolve-studio-crashes-caused-by-nvoglv64-dll-fatal-app-exit/330043

**Godot** [official]
- AnimationMixer: https://docs.godotengine.org/en/stable/classes/class_animationmixer.html
- Retargeting 3D skeletons: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html

**Local install, read only** [local install]
- Unbaking step 2: `C:\Program Files\Cascadeur\resources\scripts\python\ml\editable_animation.py`
- Keyframe reduction: `...\scripts\python\models\keyframe_reduction\model.py` and `view.qml`
- Interface names: `C:\Program Files\Cascadeur\resources\translations\app_ja_JP.qm`
- AutoPhysics toolbar and dialogs: `C:\Program Files\Cascadeur\tool_auto_physics.dll`, `tools.dll`
- Rig mode: `...\scripts\python\rig_mode\on.py`, `off.py`; QRT: `...\prototypes\rigs\qrt\_qrt.py`, `...\qrt\biped\constants.py`; templates: `C:\Program Files\Cascadeur\resources\autorig_templates\`
- GLB options: `...\scripts\stubs\csc\glb.pyi`; tools: `...\stubs\csc\tools\__init__.pyi`; layers: `...\stubs\csc\layers\layer.pyi`; app: `...\stubs\csc\app\__init__.pyi`
- Meshy bridge: `...\scripts\python\scripts\meshy\meshy_cascadeur_bridge.py`
- In-place export: `...\scripts\python\commands\custom_export\export_inplace_animation.py`
- Root Constraint part: `...\scripts\parts\final_rig\constraints\root_constraint.partscasc`
- MCP server: `...\scripts\python\scripts\mcp\script_server\server.py` and `README.md`; `...\scripts\python\AGENTS.md`
- Selection helper: `...\scripts\python\pycsc\datatypes\domain\scenes.py`
- Log: `C:\Users\yasin\AppData\Local\Nekki Limited\Cascadeur\logs\cascadeur_log.log`
