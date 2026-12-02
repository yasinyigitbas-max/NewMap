# Smoothing and cleaning baked walk / run clips in Cascadeur 2026.2

Sureness tags used on every finding:
- **[Official]**: Cascadeur's own help pages, blog or release notes say it.
- **[Local]**: read in the installed 2026.2 files under `C:\Program Files\Cascadeur\resources` (Python scripts, stubs, and the English UI keys stored in `translations\app_ja_JP.qm`). These show how 2026.2 is wired today. Nothing was run, and the app and its script server were not touched.
- **[Several]**: more than one independent source agrees.
- **[Single]**: one source only (often press, a blog post or a forum post).
- **[Inference]**: my reading of the code or the docs. Not stated anywhere.

Version flag: most help pages carry no version stamp, and some were written for 2024.x. Where a help page and the 2026.2 install disagree (for example on button names), both are given.

Local file links (read-only):
- `L1` = [ml/editable_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/ml/editable_animation.py), the "Editable animation" command behind Animation Unbaking step 2.
- `L2` = [models/keyframe_reduction/model.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/models/keyframe_reduction/model.py) and [view.qml](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/models/keyframe_reduction/view.qml), the Keyframe reduction dialog.
- `L3` = [translations/app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm), the English source keys of the 2026.2 UI (menu, toolbar, settings and tooltip names).
- `L4` = [scripts/python/scripts/](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/), the bundled Scripts menu (animation_scripts, rig_additional and others).
- `L5` = [stubs/csc/tools/__init__.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/tools/__init__.pyi), the Python API stubs (AnimationUnbakingTool, FulcrumCollisionInfo).

---

## 1. What Animation Unbaking is, where it lives, what it needs, its settings, and what it produces

### Takeaway
Animation Unbaking arrived in **2024.1**. It is not in a menu. It is a **Toolbar section** with three step buttons, and its settings sit in the **Scene Settings panel** and the **Settings Window**. Step 1 replaces the every-frame keys with keys where the foot contacts change. Step 2 adds keys back only where the curve strays more than "Interpolation difference" from the original, and picks Bezier or Bezier clamped and IK or FK for each gap. Step 3 unlocks the AutoPosing controllers so AutoPosing smooths away small noise. The result is a sparse, editable clip, smoother than the original but no longer an exact copy of it.

### Cited Findings
**What it is and which version**
- "This tool takes a baked (fully keyframed) animation and automatically transforms it into an un-baked one, with fewer keyframes and various types of interpolation." Meant for cleaning mocap or other recorded animation. **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)
- It was introduced in **Cascadeur 2024.1** (March 2024). **[Several]** [CG Channel 2024.1](https://www.cgchannel.com/2024/03/nekki-unveils-cascadeur-2024-1/); [80.lv, 20 Mar 2024](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1); [cgpress](https://cgpress.org/archives/cascadeur-2024-1-introduces-animation-unbaking.html)
- From **2024.2** it can run on separate Animation Tracks, so different body parts can get different levels of unbaking. **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)

**Where it is in the interface**
- "The tool is controlled by three buttons on the Toolbar." **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)
- The Toolbar page lists the sections in this order: ... AutoPosing, Collision Penetration Cleaning, Fulcrum Motion Cleaning, Mocap, Mocap Cleaning, **Animation Unbaking**, Inbetweening, Root Motion ... **[Official]** [Toolbar help](https://cascadeur.com/help/interface/toolbar)
- Some Toolbar sections are hidden by default. To show one: Settings menu > **Settings Window** > **Toolbar Visible**, then tick the tool. **[Official]** [Toolbar help](https://cascadeur.com/help/interface/toolbar)
- In the 2026.2 install, the Toolbar visibility key for this section is `TOOLBAR_VISIBLE/AutoInterpolation`, so the tick box to look for is "AutoInterpolation" or "Animation unbaking". **[Local]** `L3`
- Button names: the help page calls them **Auto Interpolation Keys**, **Adjust Keys and Interpolations** and **Auto Unlock**. **[Official, may be pre-2026]** [Animation Unbaking help](https://cascadeur.com/help/category/221). The 2026.2 UI strings name the actions `AutoInterpolation.Prepare keys by fulcrums`, `AutoInterpolation.Adjust keys and interpolation`, `AutoInterpolation.Adjust AutoPosing lock state` and `AutoInterpolation.Animation unbaking`, plus a View action `Actions.View.Animation unbaking`. **[Local]** `L3`
- The 2024.1 preview says one button usually runs all three steps, and each step can also be run on its own for more control. **[Official]** [2024.1 preview blog](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [80.lv](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1)
- Python API: the tool is `AnimationUnbakingTool` (a SceneTool). Its only exposed method is `get_interpolation_difference()`. Step 2 is the Python command "Editable animation", which reads its settings from that tool and from the setting manager. **[Local]** `L5`, `L1`

**What each step does**
- Step 1, "Auto Interpolation Keys" / "Prepare keys by fulcrums": "Sets keys where fulcrums are changed. If the character performs a jump, the algorithm would set an additional keyframe at the top of the jumping trajectory." **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221). The blog calls this "a preparation stage for checking the fulcrum intervals". **[Official]** [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)
- Step 2, "Adjust Keys and Interpolations": sets extra keys, interpolation intervals and kinematic types (IK or FK). **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)
- Step 3, "Auto Unlock" / "Adjust AutoPosing lock state": converts the pose to an AutoPosing pose with the fewest locked (blue) controllers. The blog says AutoPosing then smooths noise and jitter. **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221); [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)

**How step 2 works, read from the 2026.2 code** **[Local]** `L1`
- It turns Inbetweening auto-update off while it runs and restores it afterwards.
- It needs **one character**. With several rigs in the scene and none selected, it shows "Please select one character".
- It needs **at least one character track** (layer) included in the Timeline's track selection. Otherwise it shows "Select at least one character layer".
- It works on the **selected frame interval**, clipped to the animation's visible range. If only one frame is selected (first frame = last frame), it uses the whole range from the first key to the last.
- It sets keys at both ends of the interval, holding the original pose there.
- **All selected body tracks must share the same keys.** Otherwise it stops with "Each layer must contain the same keys. Use prepare keys by fulcrums at the beginning." Finger tracks of one hand must also match each other.
- Loop: for each gap between keys it measures the error. The error is the largest straight-line distance, over all frames in the gap and all rig points of the track, between the unbaked position and the original. Where that error is above **Interpolation difference** and the gap is longer than 3 frames, it adds one key at the worst frame (at least 2 frames from either end key; in a 4-frame gap, at the middle). It repeats until no gap is over the limit.
- For each gap it tries Bezier and Bezier clamped, with IK, FK and GR kinematics. Starting from the first candidate in its list (the code does not show that list being sorted), it switches to **IK** if IK's error is within **IK Preference** of that candidate's, then to **Bezier clamped** if clamped's error is within **Clamp Preference**.
- **Planted feet:** if the leg track (`Leg_R` with `Foot_R`, `Leg_L` with `Foot_L`) is a fulcrum at both keys of a gap, that gap is forced to **Bezier clamped + IK**. Fulcrums come from `csc.tools.FulcrumCollisionInfo`, the same contact detection AutoPhysics uses.
- Fingers always get **Bezier clamped + FK**, with their own limit (Interpolation Fingers Difference).
- If a child track of a selected track is not selected but holds Fixed or Step intervals, a dialog asks: **Yes** / **Select these layers** / **Cancel**.
- It refuses tracks whose objects form a loop in the hierarchy ("Cyclic objects detected in layers"). This is very likely the "cycle detection" named in the 2025.1 notes.

**Settings**
- **Scene Settings panel**, Animation Unbaking group **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221); keys `ViewSettings.Animation unbaking.*` in 2026.2 **[Local]** `L3`:
  - **Interpolation difference** (default 20): how close the unbaked animation must stay to the original. Used by step 2.
  - **AutoPosing precision** (default 1): the largest allowed pose difference between baked and unbaked. Used by step 3.
  - **Fingers relative difference** (default 1): the largest allowed finger distance, relative to finger length.
  - **Adjust fingers lock state** (default on): when off, fingers are ignored.
- **Settings Window**, Animation Unbaking Tool group **[Official]** [Animation Unbaking Tool settings](https://cascadeur.com/help/category/228):
  - **Clamp Preference** (default 0.5): higher means Bezier clamped is preferred over Bezier.
  - **Ik Preference** (default 0.5): higher means IK is preferred over FK. Fingers always use FK.
  - **Interpolation fingers Difference** (default 2): an extra finger key is added when the error is over this value.
- Other 2026.2 settings with no help text found: `AnimationUnbakingTool/ValuableKeyFramesRatio`, `BaseAutoPosingDirectionDifference`, `BaseAutoPosingKeysDifference`, `BaseAutoPosingPositionDifference`. **[Local]** `L3`
- 2025.1 "added sliders for controlling the outcome to the Unbaking interface" and made Unbaking work on animations that are not fully baked. **[Official]** [2025.1 release notes](https://cascadeur.com/help/category/279)

**Rig requirements**
- Manually rigged characters need a **Fulcrum Group** for each set of rigid bodies that touches the ground (Rig Mode > Main Actions tab). **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)
- The Quick Rigging Tool creates fulcrum groups itself (`create_fulcrum_group_by_quick_rig`, called from `rigs/qrt/_qrt.py`). **[Local]** [prototypes/main_actions/actions.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/main_actions/actions.py)
- It works for humanoids of different proportions on the AutoPosing rig that Quick Rigging makes. **[Several]** [cgpress](https://cgpress.org/archives/cascadeur-2024-1-introduces-animation-unbaking.html); [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)

**Result**
- "A fully editable keyframe animation as if it was made from zero in Cascadeur." No key counts are published. **[Official, quoted by press]** [80.lv](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1)
- Subtle detail can be lost. The blog says AutoPhysics' Secondary Motion slider can bring it back. **[Official]** [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)
- A modding write-up warns that, as with any automatic tool, results are mixed. **[Single]** [Nexus Mods article](https://www.nexusmods.com/skyrimspecialedition/articles/6956)

### Inferences
- Step 2 run on a still fully baked clip does almost nothing: every gap is 1 frame, and keys are only added in gaps longer than 3. It only re-labels interpolation. So step 1 (or one-button unbaking) must come first. That is what the error text "Use prepare keys by fulcrums at the beginning" says.
- **Interpolation difference** is a distance limit. Raise it for fewer keys, smoother and looser motion. Lower it for more keys, closer to the original, and more of the original jitter kept. Keys always end at least about 2 frames apart.
- For a 30 fps walk with two contacts per stride, expect step 1 to leave roughly one key per contact change (about 4 per stride), then step 2 to add a few per stride where arms, hips or the swing leg drift past the limit.
- Planted-foot gaps get Bezier clamped + IK, which stops the foot overshooting between two planted keys. This is the main thing in unbaking that works against foot sliding.
- The end keys keep their original poses, so a loop seam that was closed stays closed in position. The tangents at the two ends are worked out separately, though, so a speed kink at the seam is possible.
- The "Actions.View.Animation unbaking" key is most likely the single button that runs all three steps.

### Gaps
- No video transcript could be read. The [unbaking tutorial](https://cascadeur.com/tutor/animation-unbaking-mocap-cleanup) (5:22, 19 Mar 2024, needs 2024.2, YouTube ID rILc0TNn7ZQ; YouTube refused the fetch) shows the exact clicks.
- The unit of Interpolation difference (cm or another scene unit) is not documented.
- No hotkey for the unbaking buttons was found.
- What the 2025.1 "sliders" are on screen (probably the four Scene Settings values) and what `ValuableKeyFramesRatio` does are not documented.
- Whether steps 1 and 3 respect the timeline interval in the same way step 2 does is not documented. They run in C++, not in the readable Python.

---

## 2. Other smoothing and cleanup tools: where each is and how to use it

### Takeaway
Besides unbaking, the cleanup tools in 2026.2 are:
- Fulcrum Motion Cleaning (Toolbar): planted feet, foot sliding and foot popping.
- AutoPhysics with its Smooth Trajectory and Smooth Rotation sliders: hips and body path.
- Tween Machine (its own tab in the right-hand panel, plus a menu): blends frames toward neighbours, an average or the interpolated pose. This is the closest thing to a manual smoothing filter.
- Interval Edit Mode: an edit spread over many frames.
- Collision Penetration Cleaning (2026.1+).
- Mocap Cleaning (Toolbar, video-mocap section).
- An Euler filter script.
- The Keyframe reduction script: plain every-Nth decimation, not smart.

No general noise filter (Gaussian or Butterworth smoothing of curves) was found in the 2026.2 UI or scripts.

### Cited Findings
**Keyframe reduction (Scripts menu)**
- Menu path: **Scripts > Animation Scripts > Keyframe reduction**. Description: "Removes every N keyframe on the selected timeline interval, from the selected animation tracks". **[Local]** [keyframe_reduction.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/animation_scripts/keyframe_reduction.py)
- It opens a dialog, "Reduce keyframes on the selected frames", with three settings **[Local]** `L2`:
  - **Preserve every N keyframe** (default 2)
  - **Preserve the first and last keyframes** (default on)
  - **Set Fixed interpolation** (default off)
- Despite its description, it **keeps** every Nth key in the interval (counting from the first key in the interval) and deletes the rest, on every track included in the track selection. With N = 0 it keeps none, apart from the first and last if that box is ticked. With "Set Fixed interpolation" on, the kept keys' intervals are set to Fixed. A track with fewer than 2 keys in the interval is skipped. **[Local]** `L2`

**Fulcrum Motion Cleaning (foot sliding and foot popping)**
- **What it does:** it finds fulcrum limbs, studies how they move, and changes the motion to keep the pivot inside the fulcrum area. **[Official]** [Fulcrum Motion Cleaning help](https://cascadeur.com/help/category/206)
- **To use it on the whole animation:** click **Fulcrum Motion Cleaning** on the Toolbar.
- **To use it on part of the animation:** turn on **Interval Edit Mode**, select an interval on the Timeline, then click the button.
- **Scene Settings panel:**
  - **Simple Cleaning Mode** (off): pins the limb at its average position over the contact.
  - **Fix Foot Length** (on): fixes foot popping.
  - **Shortening Leg** (99.5 %).
- **Settings Window:**
  - **Delta Weight** (0.1): keeps the pelvis path.
  - **Geometry Weight** (10000): limits limb stretch.
  - **Jerk Constraint Weight** (1): smooths the centre-of-mass path.
  - **Bezier Interpolation for Points** (on).
  - **Fulcrum Point Indent** (0.1).
  - **Inside Fulcrum Interval Smoothness Frame Count** (1). Raise it if a foot leaves the ground too fast. Values above 1 can change the animation again each time the tool is re-run.
  - **Outside Fulcrum Interval Smoothness Frame Count** (10).
  - **Remove Penetration** (on), **Use T-Pose Height** (on).
  - Knee settings: **Knee Shoot Weight**, **Knee Jerk Barrier**, **Knee Cos Barrier**.

  **[Official]** [Fulcrum Motion Cleaning help](https://cascadeur.com/help/category/206); [settings page](https://cascadeur.com/help/category/243)
- 2026.2 also has a **Keep Key Frames** setting for this tool and a second action, `Actions.View.FixFoot_KeepKeyFrames`. Both are undocumented. **[Local]** `L3`
- The foot-popping fix (Fix Foot Length, Shortening Leg) was added in **2025.1**. **[Official]** [2025.1 release notes](https://cascadeur.com/help/category/279)
- 2025.2 added a "more precise" **Motion Cleaning** mode under "Enhanced Fulcrum Tools". **[Official]** [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)

**Fulcrum points (the contact markers that foot locking depends on)**
- **Detection:** a point controller counts as a fulcrum when it is near the ground and still, or barely moving.
- **Show them:** Toolbar > **Show All Fulcrum Points**. Green is a fulcrum, blue is a contact point.
- **Per-key state:** Object Properties > **Fulcrum Point** tab: **Fulcrum** (default), **Enforce**, **NotFulcrum**. A state holds from its key to the next one.
- **Detection troubleshooting:** add collisions, raise Collision radius, or lower Activation Threshold from 0.01 to 0.001.
- **A foot that slides is not detected as a fulcrum.** Copying the foot position across the interval makes it one.

**[Official]** [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- Timeline actions in 2026.2: **Change to fulcrum key**, **Change to fulcrum key on interval**, **Change fulcrum**. **[Local]** `L3`

**AutoPhysics smoothing**
- Since 2024.1 AutoPhysics has four sliders: **Smooth Trajectory** (centre-of-mass path), **Smooth Rotation** (inertia of the whole-body turn), **Compensation Motion** and **Secondary Motion**. **[Several]** [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [80.lv](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1)
- **Smooth Trajectory:** enable AutoPhysics, then **Physics Settings** panel > **AutoPhysics** tab > enable **Smooth Trajectory** and set the slider.
- Smooth Trajectory weights and defaults:
  - Normal weight 0.01
  - Tangent weight 10
  - Frame weight 1
  - Key frame weight 10
  - Normal ballistic weight 1000
  - Tangent ballistic weight 1
  - First/last position weight 1000
  - Kinematic constraint weight 100
  - Geometrical constraint weight 100
  - Jerk constraint weight 100

  **[Official]** [Smooth Trajectory help](https://cascadeur.com/help/category/223)
- More AutoPhysics settings in 2026.2: `AutoPhysics Common/Fulcrum Smoothness Frames`, `AutoPhysics Rotation Smoothness/Rotation Damping`, `Start End Interpolation Frames`. **[Local]** `L3`
- 2025.1 added a slider for the **Physics Corrector**. **[Official]** [2025.1 notes](https://cascadeur.com/help/category/279)

**Tween Machine (a manual smoothing filter)**
- It is its own tab on the right side of the viewport, next to Scene Settings and Physics Settings, with an **Advanced Settings** tab below. There is also a **Tween Machine menu**.
- **Target:** **Current Frame** or **Selected Frames**, with **All frames** or **Only key frames**.
- **Filter type** pairs: **Previous/Next**, **Inverse/Forward inertial**, **Interpolation/Average**.
- **Mode:** Global, Local or Relative.
- **Advanced Settings:** per-axis Rotate, Position and Scale; **Factor 0-100**; **Relaxation** (Frame or Interpolation); **Frame change mode** (Set key, Set fixed, Do nothing); **Interval change mode** (Set fixed, Do nothing).

**[Official]** [Tween Machine help](https://cascadeur.com/help/tools/animation_tools/tween_machine)
- 2026.2 menu commands: "Attract to previous / next / average / interpolation / local interpolation / inertial / inverse inertial position", each for "Current frame" or "Selected frames", with "(hard)" versions. Also **Window > Tween machine**. **[Local]** `L3`
- The polishing guide fixes uneven trajectories with Tween Machine's "Attract to previous position", and says the filters are reached through hotkeys. **[Official, older page]** [Polishing help](https://cascadeur.com/help/animation_pipeline/polishing)

**Interval Edit Mode (and the "iterative process" actions)**
- Turn it on with the **Interval Edit Mode** button on the Timeline. The viewport gets a red border.
- **Mode:** Off, Selected or Neighbors.
- **Curve:** Step, Linear or Bezier. This sets how an edit fades across the interval.
- **Pivot:** Fixed or Moving.
- **Fixing interpolation on change:** edited frames become Fixed.
- With Tween Machine on a Linear or Bezier curve, the effect is strongest at the current frame and fades toward the edges.

**[Official]** [Interval Edit Mode help](https://cascadeur.com/help/interval_edit_mode)
- 2026.2 has Timeline actions named **Iterative process** and **Interval iterative process**. **[Local]** `L3` No documentation was found for either. **[Gap]**

**Collision Penetration Cleaning (2026.1+)**
- **What it does:** finds the deepest overlap with a collider, fixes it across the selected interval, then blends with the frames around it.
- **Steps:**
  1. Select the point controllers of the body parts that pass through something.
  2. In **Object Properties**, open the Collision Penetration Cleaning group and set **Muscle Stiffness**. The default of 100 changes nothing; lower values change more.
  3. Select an interval on the Timeline.
  4. Click the Toolbar button.
- **Scene Settings:** Clean Floor / Kinematic / Dynamic Collisions, Penetration Offset.
- **Settings Window:** Blending Window Size (5), Enable Blending (on), Enable Hinge Constraints (on), Filter Only Selected (on), Max Cleaning Iterations (10), Max IK Iterations (1000) and others.
- Older scenes must have the rig regenerated before it will work.

**[Official]** [Collision Penetration Cleaning help](https://cascadeur.com/help/category/310)
- In 2026.2 it "takes fulcrums into account" and is included by default in AutoPhysics passes with the ground or kinematic colliders. **[Official]** [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)

**Mocap Cleaning (video-mocap section)**
- Select an interval on the Timeline, then click **Mocap Cleaning** on the Toolbar.
- It fixes jitter, sliding and misplaced limbs.
- Warning: it "tends to smooth motion", which may be wrong for kicks and punches.

**[Official]** [Mocap (Alpha) help](https://cascadeur.com/help/category/203)
- The 2025.2 video mocap "automatically improves global positioning of the character and cleans foot sliding." **[Official]** [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)

**Euler filter and twist fixes**
- **Scripts > Rig additional > Switch euler filter for selected** ("correct rotation issues eliminating sharp jumps"). It asks Turn on / Turn off and applies to the selected objects' global and local rotation data. **[Local]** [switch_euler_filter.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/rig_additional/switch_euler_filter.py)
- The FBX export dialog has **Apply euler filter on export**. **[Local]** `L3`
- **Scripts > Animation Scripts > Untwist Animation**: select the object to untwist (plus children whose animation should be kept), then choose the axis. **[Local]** [untwist_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/animation_scripts/untwist_animation.py)

**Graph Editor and trajectories**
- There is a **Graph Editor** for curves and **Trajectory Edit Mode** for paths. **[Official]** [Animation Tools](https://cascadeur.com/help/tools/animation_tools)
- 2025.2 added viewport tangent handles in Trajectory Edit Mode (beta). **[Official]** [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)
- No "smooth curve" command was found in either.

**Unverified "smoothing controls" in 2026.2**
- One press article says 2026.2 added "smoothing controls" that remove jitter in keyframes. **[Single, low quality]** [foro3d](https://foro3d.com/en/2026/agosto/cascadeur-20262-anade-capas-suavizado-y-mas-idiomas-para-animar.html). The official 2026.2 post lists no such feature; it lists **Easing** controls (frame spacing along the curve without changing its shape). The article also gets the language list wrong. **[Contradicted]** [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)

### Inferences
- **Keyframe reduction** is uniform decimation. It ignores contacts and error, so on a walk it will cut through contacts and bring back foot sliding unless "Set Fixed interpolation" is on. But Fixed keeps the in-between frames as they are, so with Fixed on, nothing is smoothed. Use it only to thin a clip before hand work, never as the smoothing step. Animation Unbaking is the key reducer that knows about contacts and error.
- For leftover jitter on single controllers (hands, head, hips), use Tween Machine with **Selected Frames**, filter **Average** or **Interpolation**, a low **Factor**, and only the jittery axes ticked. That is the nearest thing to a smoothing filter in 2026.2.
- Mocap Cleaning is aimed at video-mocap output, and the docs warn that it softens fast moves. On a clean Mixamo walk it is optional. On a Kimodo clip that jitters, it may be worth trying on a copy.

### Gaps
- What "Iterative process" and "Interval iterative process" do: no documentation found.
- The 2026.2 translation file has no "Mocap Cleaning" string, so the button may have been renamed or merged into the Mocap section. Check the Toolbar on screen.
- Tween Machine hotkeys: not listed on the help page.
- No official tool was found that runs a frequency-type noise filter on curves.

---

## 3. Recommended order for cleaning a Mixamo or mocap clip

### Takeaway
The official order is: import, then retarget or rig, then Animation Unbaking, then edit poses and timing, then AutoPhysics (sliders to bring back secondary motion), with Fulcrum Motion Cleaning and Collision Penetration Cleaning to fix contacts, then export. The official course also cuts long takes into loop segments and fixes direction controllers and twists before the final cleanup.

### Cited Findings
- Official workflow: import the baked animation, retarget it to your character, use Animation Unbaking to get keys, edit poses and timing, turn on AutoPhysics, and use the AutoPhysics sliders to bring back secondary motion lost in unbaking. **[Several]** [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [80.lv](https://80.lv/articles/transform-baked-animations-into-editable-keyframes-in-cascadeur-2024-1)
- Official tutorial **"Edit and Improve Any Animation from Mixamo"**: 6:18, 20 May 2024, needs 2024.2 or later, YouTube ID LkM1zfsafLA. It credits Animation Unbaking and AutoPhysics for making editing "only one click away". **[Official]** [tutorial page](https://cascadeur.com/tutor/edit-improve-mixamo)
- Official **Mocap Cleanup Course** (7 lessons, 1 h 30 m), in this order **[Official]** [course page](https://cascadeur.com/skill-path/mocapcleanupcourse):
  1. Import and interface.
  2. Character set-up and retargeting.
  3. Controllers and posing.
  4. **Splitting longer mocap into segments**: cutting a loop, checking that the start and end poses match, removing keys.
  5. **Keys, tracks and interpolation, and the unbaking tool.**
  6. **Fixing limb direction controllers and twists**, in keyed and in baked animation.
  7. **Best Tools for Mocap Cleanup**: Fulcrum Motion Cleaning at about 1:05, Scene Linking at about 5:07, Interval Edit Mode at about 6:15, Unbaking at about 11:14 (YouTube A2_TWrXUtkI).
- Other official lessons on the same page: "Animation Unbaking | Mocap Cleanup and Editing Tutorial" (5:22), "All You Need to Know about Fulcrum Points" (5:42), "Mocap Cleanup in Cascadeur by Vegillito Can Studio" parts 1 and 2. **[Official]** [unbaking tutorial page](https://cascadeur.com/tutor/animation-unbaking-mocap-cleanup)
- The K-pop dance mocap cleanup tutorial covers Fulcrum Motion Cleaning at about 1:46, then a "Feet Cleanup" part at about 3:05. **[Single, search snippet]** [kpop mocap cleanup](https://cascadeur.com/tutor/kpopdancemocapcleanup)
- **Export:** baking is on by default (every frame becomes a key). To keep your own keys, go to Settings window > **APP** tab > **Bake Animation** = Off. **[Official]** [Polishing help](https://cascadeur.com/help/animation_pipeline/polishing)
- glTF/GLB support arrived in 2025.1. **[Official]** [2025.1 notes](https://cascadeur.com/help/category/279)

### Inferences
Suggested order for this case: Mixamo or Kimodo walk, run and jog clips, GLB in, Quick-Rigged with the Mixamo template, back to Godot 4.

1. Import the GLB and Quick Rig it (Mixamo template). Quick Rigging creates the fulcrum groups.
2. Save a copy of the scene before any destructive step.
3. **Show All Fulcrum Points** and scrub one stride. Every planted foot should be green across its whole contact. Fix bad contacts first: **Enforce** on contacts that are missed, **NotFulcrum** on false ones (Object Properties > Fulcrum Point), or adjust Activation Threshold. Unbaking places its keys from these contacts.
4. Select the character and all body tracks. Select the whole clip interval, or leave a single frame selected for the whole range. Run **Animation Unbaking**, either as one button or as step 1, then step 2, then step 3.
5. Check the stride and compare it with the original. If it is too floaty, lower **Interpolation difference** and run again on a copy. If it is too jittery, raise it.
6. If feet still slide, run **Fulcrum Motion Cleaning** on the clip (Interval Edit Mode plus an interval, if only part needs it). If there is foot popping, keep Fix Foot Length on.
7. Smooth the leftover controller jitter by hand with Tween Machine (Selected Frames, Average or Interpolation filter, low Factor).
8. Optionally, AutoPhysics with **Smooth Trajectory** and **Smooth Rotation** to even out the hips and centre-of-mass path, then apply the AutoPhysics result. In 2026.2, Collision Penetration Cleaning is already included in passes with ground contact.
9. Export a GLB with baking on. Baked output is what Godot imports most simply.

This order matches the official chain. The fulcrum check before unbaking comes from the code: both step 1 and the planted-foot rule in step 2 depend on detected fulcrums.

### Gaps
- The step-by-step clicks in the Mixamo and unbaking videos could not be read (no transcript, YouTube refused the fetch).
- The exact clicks to "apply" or bake AutoPhysics into keys were not found in the pages read.
- No official advice was found on glTF re-export settings for Godot.

---

## 4. Common mistakes and limits

### Takeaway
Unbaking and reduction trade faithfulness for smoothness. Bad contact detection, mismatched keys between tracks, unselected child tracks, Fixed interpolation left in place, and one-sided seams on loops are the usual traps. Mocap Cleaning and AutoPhysics can soften fast, sharp moves.

### Cited Findings
- All selected tracks must share keys, or step 2 stops: "Each layer must contain the same keys. Use prepare keys by fulcrums at the beginning." **[Local]** `L1`
- Unselected child tracks that hold Fixed or Step intervals trigger the "Some child layers aren't selected or interpolated, which may cause issues" dialog. **[Local]** `L1`
- A loop in the track hierarchy blocks unbaking ("Cyclic objects detected in layers"). 2025.1 improved this "cycle detection" and its error messages, and fixed a crash when unbaking single tracks. **[Local]** `L1`; **[Official]** [2025.1 notes](https://cascadeur.com/help/category/279)
- Manual rigs without fulcrum groups will not unbake properly. **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221)
- Feet that slide are not detected as fulcrums, and most stay-in-place animations will not work with AutoPhysics without contacts. **[Official]** [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- Bezier interpolation makes arcs, so a foot can slide between matching keys. The official fixes are:
  - **Bezier clamped** on the legs, which must be on their own Animation Track.
  - More keys on the feet.
  - Or **Fixed** on the sliding interval: copy the good foot position (Ctrl+C) and paste it on every frame of the interval (Ctrl+Alt+V).

  Use Fixed only when the animation is otherwise finished ("Fixed interpolation makes it difficult to work with"). **[Official]** [Polishing help](https://cascadeur.com/help/animation_pipeline/polishing)
- Fulcrum Motion Cleaning's Inside Fulcrum Interval Smoothness Frame Count above 1 can change the animation again on every later run, so it is not idempotent. **[Official]** [FMC settings](https://cascadeur.com/help/category/243)
- Mocap Cleaning can make the result differ from the original and smooths fast moves. **[Official]** [Mocap help](https://cascadeur.com/help/category/203)
- **Loops:** Timeline > **Create cycle**, **Create cycle with position offset**, or **Create cycle with position and rotation offsets** (the last needs at least one key in the interval). **[Official]** [Animation Cycles help](https://cascadeur.com/help/tools/timeline_tools/animation_cycles); action names **[Local]** `L3`
- One blogger closes a loop seam this way, and warns that it is destructive and says to save first **[Single]** [Versluis, Apr 2026](https://www.versluis.com/2026/04/how-to-loop-animations-in-cascadeur/):
  1. Copy the first key in Interval Edit Mode with the Bezier curve.
  2. Select about 20 frames at the end.
  3. Put the playhead on the last frame.
  4. Choose **Edit > Paste into Interval** (Ctrl+Alt+V).
- One user says that after tweaking, setting all keys back to **Bezier** removed most shakes and foot slides. **[Single, anecdotal]** [Reallusion forum](https://forum.reallusion.com/PrintTopic519932.aspx)

### Inferences
- **Keys at the ends:** step 2 keeps the original pose at the interval ends. Keyframe reduction keeps them only if "Preserve the first and last keyframes" is ticked. Leave it ticked for loops, or the seam opens.
- **Loop seam speed:** each end's tangent is fitted only from its own side. After unbaking a loop, check the joined playback in Godot (or with Create cycle) for a kink at the wrap. If there is one, blend the seam with Paste into Interval, or keep a few original keys at each end. A wider margin is to unbake an interval one stride longer than the loop on each side, then trim.
- **Unbaking makes things worse when:** contacts are misdetected (keys land in the wrong places); Interpolation difference is too high (floaty, sliding swing leg); or too low (keeps the original jitter). AI clips such as Kimodo with drifting feet may need the contacts fixed first, because a sliding foot is not a fulcrum.
- Run destructive tools (Keyframe reduction, Fixed paste, Create cycle) on a saved copy, and change one thing at a time so the cause of any change is known.

### Gaps
- No forum or Reddit thread was found that reports concrete numbers for unbaking failures on Mixamo walks.
- The Cascadeur forum thread "How can I use Cascadeur to clean up motion capture effectively" refused automated access (HTTP 403): [forum thread](https://cascadeur.com/forum/tips/1623-how-can-i-use-cascadeur-to-clean-up-motion-capture-effectively).

---

## 5. What changed in 2024.x, 2025.x and 2026.x

### Takeaway
- **2024.1:** introduced Unbaking and the AutoPhysics sliders.
- **2024.2:** made unbaking work per track.
- **2025.1:** hardened unbaking (partly baked clips, sliders) and gave Fulcrum Motion Cleaning a foot-popping fix.
- **2025.2:** improved video mocap foot cleaning.
- **2025.3:** made Inbetweening an interpolation type.
- **2026.1:** added Collision Penetration Cleaning.
- **2026.2:** added Easing, animation layers, fulcrum-aware penetration cleaning and BVH import.
- **2026.3:** teased with "new tools for mocap cleanup".

### Cited Findings
- **2024.1 (March 2024):** Animation Unbaking; AutoPhysics sliders Smooth Trajectory, Smooth Rotation, Compensation Motion and Secondary Motion. **[Several]** [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing); [CG Channel](https://www.cgchannel.com/2024/03/nekki-unveils-cascadeur-2024-1/)
- **2024.2:** unbaking on separate Animation Tracks. The Mixamo and unbaking tutorials need 2024.2. **[Official]** [Animation Unbaking help](https://cascadeur.com/help/category/221); [Mixamo tutorial](https://cascadeur.com/tutor/edit-improve-mixamo)
- **2025.1 (April 2025):** **[Official]** [2025.1 notes](https://cascadeur.com/help/category/279)
  - Unbaking: improved cycle detection and errors; fixed the crash on single tracks; works on not fully baked animations; added sliders.
  - Fulcrum Motion Cleaning fixes foot popping (Fix Foot Length, Shortening Leg).
  - GLTF/GLB support; Physics Corrector slider; AI Inbetweening.
- **2025.2:** Improved Video MoCap (global positioning, foot-sliding cleaning); a more precise "Motion Cleaning" mode under Enhanced Fulcrum Tools; viewport tangent handles (beta). **[Official]** [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)
- **2025.3 (November 2025):** Inbetweening became an interpolation type (the "AI" button in the interpolation selector). It needs at least 2 keys in the interval and at most 120 frames between neighbouring keys. Quadruped Quick Rigging. **[Several]** [Inbetweening help](https://cascadeur.com/help/category/278); [2025.3 blog](https://cascadeur.com/blog/view/cascadeur-2025-3-new-inbetweening-quadrupeds)
- **2026.1 (April 2026):** Collision Penetration Cleaning, constraints in AutoPhysics, Filament renderer, Unreal Live Link. **[Several]** [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link); [2024.1 page teaser list](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)
- **2026.2 (August 2026):** **[Official]** [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)
  - Additive Animation Layers (Alpha).
  - **Easing** controls (re-space frames on an interval without changing the path).
  - Collision Penetration Cleaning takes fulcrums into account and is on by default in AutoPhysics passes with ground or kinematic colliders.
  - Hands and feet adapt to geometry.
  - BVH import; PySide/QML custom UI; Python stubs.
- 2026.2 Timeline easing actions: "Activate easing", "Reset easing weights on current frame / on selected interval". **[Local]** `L3`
- **2026.3** is teased with "new tools for mocap cleanup and creature animation". No details yet. **[Official teaser]** [2024.1 page teaser list](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)

### Inferences
- The newest unbaking changes are from 2025.1. Nothing unbaking-specific was announced for 2026.1 or 2026.2, so the 2024.2 tutorials should still match the workflow, though some button labels have changed (see section 1).
- Easing (2026.2) is the right tool for timing bumps (a foot speeding up or slowing down wrongly within a step) without moving the path. It is not a jitter filter.

### Gaps
- Full 2026.1 and 2026.2 release-note pages (the help "Release Notes" category) were not read line by line. Only the blog posts were.
- Whether 2026.3 is out by December 2026 was not checked.

---

## 6. Cleanup and clearing tools (extra scope): mocap cleanup, clearing commands, and the order for a baked clip

### Takeaway
2026.2 has no single "Clean up" button.
- **Cleanup** is spread over Fulcrum Motion Cleaning (sliding and popping), Mocap Cleaning (video-mocap jitter and sliding), Collision Penetration Cleaning, AutoPhysics smoothing, the Euler-filter script and Tween Machine.
- **Clearing** is done with Timeline key commands (F, and Alt+F on an interval), interpolation changes on an interval, clearing custom tangents and easing, the Remove frames and Remove step interpolation frames commands, and Keyframe reduction.

These clearing commands only delete or re-label keys. Animation Unbaking is the only one that decides where keys must stay and refits the curves.

### Cited Findings
**(1) Mocap and video-mocap cleanup features**
- **Video mocap:**
  1. **File > Import > Reference video** (.mp4 only). In the Load Video window, click **Choose...**, optionally set From and To, then click **Import**.
  2. Select frames on the Timeline. You get one pose per selected frame.
  3. Click **Mocap** on the Toolbar. The first run downloads about 700 MB (`mocap.pt`).
- **Mocap Cleaning:** select an interval, then click **Mocap Cleaning** on the Toolbar. It fixes jitter, sliding and misplaced limbs, and smooths motion, so take care with fast strikes.

**[Official]** [Mocap (Alpha) help](https://cascadeur.com/help/category/203)
- **Foot locking and sliding:** Fulcrum Motion Cleaning (Toolbar; or Interval Edit Mode + interval + button). Settings are in section 2. **[Official]** [FMC help](https://cascadeur.com/help/category/206)
- **Foot locking by hand:** select the sliding interval, set it to **Fixed**, select the feet, go to a frame where they are right, press Ctrl+C, select the interval, press Ctrl+Alt+V. **[Official]** [Polishing help](https://cascadeur.com/help/animation_pipeline/polishing)
- **Euler or rotation filter:** **Scripts > Rig additional > Switch euler filter for selected** (dialog: Turn on / Turn off / Cancel; needs the objects selected). There is also the FBX export option **Apply euler filter on export**. **[Local]** [switch_euler_filter.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/rig_additional/switch_euler_filter.py); `L3`
- **Twist flips:** **Scripts > Animation Scripts > Untwist Animation**. **[Local]** [untwist_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/animation_scripts/untwist_animation.py)
- **Penetration:** Collision Penetration Cleaning (controllers selected + Muscle Stiffness below 100 + interval + Toolbar button). **[Official]** [CPC help](https://cascadeur.com/help/category/310)
- **Body-path jitter:** AutoPhysics > Smooth Trajectory / Smooth Rotation (Physics Settings panel > AutoPhysics tab). **[Official]** [Smooth Trajectory help](https://cascadeur.com/help/category/223)
- **Small controller jitter:** Tween Machine (Selected Frames + Average or Interpolation filter). **[Official]** [Tween Machine help](https://cascadeur.com/help/tools/animation_tools/tween_machine)
- 2026.2 also ships **Scripts > Animation Scripts > Add noise to selected objects**, which does the opposite of cleaning; ignore it here. **[Local]** `L4`

**(2) Clearing commands**
- **Add or remove a key on the current frame:** **F**, or the key button on the Timeline.
- **Add or remove keys on every selected frame:** select the frames, then **Alt+F**. Or set the Timeline scope switch from "on keys" to **"on interval"** and click the key button.

**[Official]** [Keyframes help](https://cascadeur.com/help/tools/timeline_tools/keyframes)
- 2026.2 Timeline actions **[Local]** `L3`:
  - **Add|Remove key**, **Add|Remove key on Interval**, **Add|Remove key on all tracks**.
  - **Remove frames**, **Add frame(s)**.
  - **Clear custom tangents on current frame / on selected interval**.
  - **Reset easing weights on current frame / on selected interval**.
  - Interpolation, each "on current frame" or "on selected interval": **Bezier**, **Bezier clamped**, **Bezier viscous**, **Linear**, **Step**, **Fixed**.
  - IK/FK/GR type, each "on current frame" or "on selected interval".
  - **Merge tracks**, **Remove track**, **Remove cycles**.
- **Copy and paste intervals:** **Edit > Copy Timeline Interval**, then **Edit > Paste Timeline Interval** (overwrites the target's keys and interpolation). For a falloff blend: **Edit > Paste into interval** (Ctrl+Alt+V) in Interval Edit Mode. **[Official]** [Keyframes help](https://cascadeur.com/help/tools/timeline_tools/keyframes); [Interval Edit Mode help](https://cascadeur.com/help/interval_edit_mode)
- **Scripts > Animation Scripts > Remove step interpolation frames**: "Removes step interpolation frames by shifting animation data to fill gaps". It needs a selected interval and selected tracks. **[Local]** [remove_step_interpolation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/animation_scripts/remove_step_interpolation.py)
- **Scripts > Animation Scripts > Keyframe reduction** (dialog settings in section 2). **[Local]** `L2`
- Rig Mode has a **Clear animation data** action (`RiggingTool.Clear animation data`). Its exact effect is not documented. **[Local]** `L3`
- **Before re-inbetweening an interval:** keep a key at each end. Inbetweening needs at least 2 keys in the interval and at most 120 frames between neighbouring keys. Since 2025.3, select the interval and click **AI** in the interpolation selector. **[Official]** [Inbetweening help](https://cascadeur.com/help/category/278)
- The course lesson "Splitting Longer Mocap Animations into Segments" covers marking and copying key intervals and **removing keys** when cutting a loop out of a long take. **[Official]** [course page](https://cascadeur.com/skill-path/mocapcleanupcourse)

**How the clearing commands differ from Keyframe reduction and Animation Unbaking**
- **Alt+F on an interval:** removes exactly the keys you selected. The frames left between keys follow the interval's interpolation. Nothing is refitted. **[Official]** [Keyframes help](https://cascadeur.com/help/tools/timeline_tools/keyframes); the effect on in-between frames is **[Inference]**.
- **Keyframe reduction:** keeps every Nth key (and optionally the ends) on the selected tracks. Blind to contacts and error. Can set Fixed. **[Local]** `L2`
- **Animation Unbaking:** keys at contact changes and the jump apex, then added only where the error is over the limit; interpolation and IK/FK chosen per gap; planted feet set to clamped + IK; then AutoPosing lock state adjusted. **[Official + Local]** [help](https://cascadeur.com/help/category/221); `L1`
- **Fulcrum Motion Cleaning:** changes the motion of planted limbs. It is not a key reducer. **[Official]** [FMC help](https://cascadeur.com/help/category/206)

**(3) Recommended order for cleaning an imported baked clip**
- The official order is in section 3: import, rig or retarget, cut into segments and loops, fix twists and direction controllers, unbake, edit, AutoPhysics plus the cleaning tools, export. **[Official]** [course page](https://cascadeur.com/skill-path/mocapcleanupcourse); [2024.1 preview](https://cascadeur.com/blog/general/preview-on-20241-cascadeur-for-animation-editing)

### Inferences
Practical order for a baked walk or run in 2026.2:
1. Save a copy of the scene.
2. Trim to whole strides. Use Remove frames, or copy the loop interval into a new scene.
3. Fix rotation flips: Switch euler filter on the rig controllers if curves flip; Untwist if a limb twists.
4. Check fulcrums (Show All Fulcrum Points; Enforce or NotFulcrum).
5. Run Animation Unbaking (all three steps).
6. Run Fulcrum Motion Cleaning for any remaining sliding.
7. Smooth the leftover jitter on single controllers with Tween Machine.
8. Optionally AutoPhysics (Smooth Trajectory, Smooth Rotation); Collision Penetration Cleaning comes with it in 2026.2.
9. Re-check that the loop seam is closed (Paste into Interval blend, or Create cycle).
10. Export baked.

"Reset pose" is not a cleanup step. To start a section over, delete its inner keys (Alt+F on the inner frames only, keeping both end keys) and refill it with Bezier, or with **AI** (Inbetweening) interpolation.

### Gaps
- No "reset pose" or "reset to rest / T-pose" command was found in the 2026.2 UI keys or the help pages read. The original or T-pose may only be reachable through the rig's saved original pose (Rig Mode). Unverified.
- What Remove frames and Rig Mode "Clear animation data" do exactly (shift later frames? clear all tracks?) is not documented in the pages read.
- Whether Alt+F on a fully baked interval also deletes the two end keys (you may need to narrow the selection by one frame at each end) is not documented. Test it on a copy.
