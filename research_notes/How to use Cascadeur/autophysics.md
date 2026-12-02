# AutoPhysics and the Physics Assistant in Cascadeur 2026.2 (Windows)

Confidence tags used on every line:
- **[Docs]**: official Cascadeur help page or official blog.
- **[Install]**: read directly from the local 2026.2 install (C:\Program Files\Cascadeur). Read-only. Nothing was run, the app was not touched, and nothing was sent to its script server. This is the most reliable source for the exact 2026.2 wording, because the help pages still use older button names.
- **[Several]**: several independent sources agree.
- **[Single]**: one source only, often secondary.
- **[Inference]**: my reasoning from the cited facts. Not confirmed.

Naming note: the help pages still say "Switch AutoPhysics / Snap to AutoPhysics / Switch Frozen AutoPhysics / Set Priority Frame". In 2026.2 the tooltips read **Physics Assistant / Snap to Physics / Freeze Physics / Set priority frame**. The internal action IDs keep the old names ("AutoPhysicsTool.Switch Auto Physics" and so on). They are the same four tools.

---

## Q1. What does AutoPhysics / the Physics Assistant compute, and what does it keep vs change?

### Takeaway
AutoPhysics does not simulate the body as a ragdoll. Its core, the **Physics Corrector**, re-solves only the **Center of Mass (CoM) position** and the **whole-character rotation** on every frame. It solves them so the motion is consistent with gravity, friction and the contacts found at the **fulcrum points**. On frames with no contact it fits a ballistic arc, and it uses whole-body rotation to fix spin in the air. The local pose (limbs relative to the body) is meant to stay as authored. It shows the result as a ghost, and nothing changes in your animation until you snap. Optional extra passes (smoothing, compensation, secondary motion) can be stacked on top.

### Cited Findings
- [Docs] AutoPhysics is "a set of tools that uses physics-based algorithms to analyze your animation and suggest a physically accurate version". The suggestion is shown as a ghost called the Physical/Physics Assistant. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] The Physics Corrector is "the core of the AutoPhysics simulation". It adjusts **the Center of Mass position and the character's rotation on each frame**, and it accounts for friction and collision surfaces at each fulcrum point. Rotation is used to fix ballistic trajectories that translation alone cannot solve. — [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] Collision types: **Surface** contact (ground or collider) and **Pin** contact (for example a climbing hold). When the character touches both, Surface takes priority. — [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] What it tries to keep, through weights: translation and rotation on keys and on interpolation (**Frame Weight**, **Key Frame Weight**), the first and last frames (**First/last position weight**, **First/last velocity weight**), the position relative to surfaces and pins, and fulcrum points during rotation. — [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] Ballistic options: **Strict ballistics** (default off; when on, the ballistic motion fully replaces the original), **Prioritize ballistics** (default on), **Prioritize first ballistic frame** (default on), **Prioritize last ballistic frame**. — [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] Gravity default **980** Cascadeur units/s² (1 unit = 1 cm). Presets: 0.01, 980, 2000. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings); [Physics Settings panel](https://cascadeur.com/help/interface/physics_settings)
- [Docs] **Enable Ghost Forces** (Nonlinear Solver, default on) "lets the solver add virtual fulcrum points when existing ones are insufficient". **Max Solver Time Seconds** has a default of 20. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Additional Geometry Filtration** (on) runs an extra pass "to remove leg stretching and knee shooting". **Jerk Constraint Weight** sets how strongly acceleration is filtered to keep the trajectory smooth. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] Extra features applied with the simulation: Compensation Motion, Smooth Rotation, Secondary Motion, Restore Unbound, Smooth Trajectory, Separation of Motion. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] Toggles in the AutoPhysics group of the Physics settings panel: **Physics corrector** (on), **Smooth trajectory** (off), **Smooth rotation** (off), **Compensation motion** (off), **Separation of motion** (off), **Secondary motion**, **Penetration cleaning** (on). — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings). Conflict: a search-engine summary of the same docs said Smooth Rotation is "enabled by default". Treat the Smooth rotation default as uncertain and check the panel.
- [Install] 2026.2 has a blend slider for each feature: **Physics Alpha, Compensation alpha, Secondary alpha, Rotation alpha, Trajectory alpha, Separation alpha** (strings ViewSettings.AutoPhysics.*). — [translations/app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm); [tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)
- [Docs] 2025.1 added "a new slider for controlling the Physics Corrector", which sets how strongly the corrector acts. Pose preservation was also improved with "Geometrical Constraints logic". — [2025.1 release blog](https://cascadeur.com/blog/view/cascadeur-20251-released-faster-animation-workflows-with-ai-inbetweening)
- [Install] The internal Physics Corrector weights include **Force Constraint Weight, Friction Constraint Weight, Torque Constraint Weight, Jerk Constraint Weight, Geometrical Constraint Weight, Ballistic Trajectory AM Constraint Weight, Moving Point Weight**. Other tools.dll strings include "Linear momentum weight" and "Angular momentum weight". — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm); [tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)
- [Docs] Apply behaviour on each point controller: the **AutoPhysics Apply** behaviour has **Keep global rotation** and **Keep global translation** (0 to 100; 0 = use the algorithm's value, 100 = fully keep the original global value). — [AutoPhysics help](https://cascadeur.com/help/autophysics). [Install] Both fields exist on every point in the rig parts. — [basic_point.partscasc](file:///C:/Program%20Files/Cascadeur/resources/scripts/parts/final_rig/points/basic_point.partscasc)
- [Docs] **Straightforward Apply** (default off): when on, it "stops fulcrum points from being restored" when Physics Corrector, Smooth Rotation or Smooth Trajectory run. So by default the fulcrum points are restored on apply. **Restore Direction In Apply** (on) keeps direction controllers where the original animation had them. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)

### Inferences
- [Inference] AutoPhysics is an optimiser, not a forward simulation. The install ships `ceres.dll` (a nonlinear least-squares solver) and `pinocchio_*.dll` (a rigid-body dynamics library), and the settings are all "weights" and "constraint weights". It looks for the CoM path and body rotation that stay closest to your animation while satisfying force, friction and torque limits at the contacts.
- [Inference] Because only the CoM and the root rotation are re-solved, and planted fulcrum points are restored on apply, the visible effect on a sound walk is small (a few cm at the hips). That matches the user's 8.9 cm maximum.
- [Inference] When contacts are wrong (feet not detected), the solver has to use ballistics or "ghost forces". That is the usual source of leaps and odd bobbing.

### Gaps
- No official text explains the exact objective function, or how angular momentum is handled outside ballistic phases.
- No default values are published for most of the corrector weights.

---

## Q2. Which frames does it act on, and how do you set the interval correctly?

### Takeaway
By default AutoPhysics runs over **the whole Timeline**, meaning the part of the timeline that is available for editing and playback (first frame to last frame). It does not mean "every frame that has keys". Keys that lie beyond the timeline's last frame are not processed. To limit it, turn on **Work on interval** in the Physics settings panel and select an interval. The first and last ~15 frames of the range are blended back towards the original. Grey on the AutoPhysics strip above the timeline marks frames that AutoPhysics is not using.

### Cited Findings
- [Docs] **Work on interval** (Physics settings panel, default **off**): "When enabled, the simulation runs only on the selected interval. When disabled, it runs on the whole Timeline." — [Physics Settings panel](https://cascadeur.com/help/interface/physics_settings); [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Install] The control exists in 2026.2 as "ViewSettings.Physics.Work on interval". — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)
- [Docs] The Physics Settings tab opens from the right side of the Viewport, alongside the other settings tabs. — [Physics Settings panel](https://cascadeur.com/help/interface/physics_settings)
- [Docs] Timeline: the "available part" is "the part of the Timeline available for editing (and playback)". **First frame** defaults to 0 (frames before it are excluded but "not deleted"). Changing **Last frame** changes "the overall length of the Timeline". Clicking the **Last keyframe** number sets the end of the available part to the last keyframe. — [Timeline help](https://cascadeur.com/help/timeline)
- [Docs] Timeline menu: **Set timeline by selected (F6)** shrinks the available part to the selection. **Increase scroll bar max frame (Ctrl+= / Ctrl++)** extends the available part. **Decrease scroll bar max frame (Ctrl+-)** shrinks it. **Resize Interval** (no shortcut) resizes a selected interval. — [Timeline Menu help](https://cascadeur.com/help/category/154)
- [Docs] Selecting an interval: click a frame, then hold the left mouse button and drag the black border. Or press **Ctrl+Left/Right Arrow** to grow the selection. — [Timeline help](https://cascadeur.com/help/timeline)
- [Docs] Strip colours above the timeline while AutoPhysics is on: **Orange** = no fulcrum points (ballistic). **Yellow** = few fulcrum points ("weak intervals"). **Green** = many fulcrum points ("strong intervals"). **Gray** = "AutoPhysics is not used on these frames". — [AutoPhysics help](https://cascadeur.com/help/autophysics). The Visualization settings name a separate colour for 0, 1, 2, 3 and 4+ fulcrums, plus "Interval Unused Color". — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Start End Interpolation Frames** (default **15**): "frames used to match the first and last poses to the original". **Priority Frame Interpolation Frames** (default 10). **Compensation Motion > Interpolation Frame Count** (default 15). — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Show CM on Interval** (default off) shows the ghost's CoM trajectory only on the selected interval. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Interval Edit Mode**: turn it on, select an interval, then snap. The result depends on the **Curve** setting (Step / Linear / Bezier). — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] The **Fixing interpolation on change interval** button on the Timeline matters when snapping. On, it changes interpolation to **Fixed**. Off, interpolation stays as it was. — [AutoPhysics help](https://cascadeur.com/help/autophysics). [Install] The action string is "Actions.Scene.Fixing interpolation on change interval". — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)

### Inferences
- [Inference, high] Observation (a), where only 0-100 of 159 frames changed, fits a scene whose timeline **Last frame** was 100 while keys ran to 158. AutoPhysics processed the "whole Timeline" (0-100), and the 15-frame end blend pulled frame ~100 back towards the original, which left a step at 101. Fix: before switching on the Physics Assistant, click the **Last keyframe** number (or type the real last frame, 158, into **Last frame**). Then check that the strip above the timeline is coloured, not grey, all the way to the end. Alternatively, turn on Work on interval and select 0-158.
- [Inference] Because of the 15-frame start/end blend, the first and last ~0.5 s at 30 fps are held near the original. A stop that sits within the last 15 frames will be only partly corrected. Pad the take with a few extra still frames, or lower Start End Interpolation Frames, if the end matters.

### Gaps
- No official page says in so many words "keys beyond the timeline length are ignored". This is inferred from "runs on the whole Timeline" plus the timeline docs.
- It is not documented whether the timeline's zoom (the scroll bar view) differs from the "available part" for AutoPhysics. The docs use "available part" for editing and playback, and the menu calls its end the "scroll bar max frame".

---

## Q3. Fulcrum (contact) points: what they are, how they are detected or set, why they matter for locomotion

### Takeaway
Fulcrum points are the point controllers (on a Quick Rigging Tool biped: hands, feet, toes) that touch the ground or a collider. Since 2025.2 they are detected automatically from height and speed (the "Custom Logic" algorithm). A foot that slides or floats is not a fulcrum. If no foot is a fulcrum, AutoPhysics must treat the body as airborne and will make it jump. You override detection per controller, per key, with **Object Properties > Fulcrum Point tab > Fulcrum State** (**Fulcrum / Enforce / NotFulcrum**). Warning: **Alt+R "Change fulcrum"** and **Shift+R / Alt+Shift+R "Change to fulcrum key"** are a different system. They switch the rig's own internal physics (stretch and squeeze fixing). They do not set AutoPhysics ground contacts.

### Cited Findings
- [Docs] Definition: "parts of the character that contact an obstacle, such as the ground, a collision object, or another character". They are used by AutoPhysics, Fulcrum Motion Cleaning, Interaction with Environment and Animation Unbaking. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] Automatic detection needs two conditions: the point is "close enough to the ground level", and between frames it does not move, or moves only a minimum distance. One fulcrum point on an interval is enough for the character to count as standing. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] Viewing them: Toolbar > **Show All Fulcrum Points** (hidden by default). A green border marks a regular fulcrum and a blue border a contact point. A circle means Surface collision and a square means Pin. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Install] In 2026.2 the fulcrum toolbar group has two buttons: **Show fulcrum points** (icon foot_eye, action "AutoPhysicsTool.Show all fucrum points" [sic]) and **Using only key frames** (icon foot_key, which toggles `isOnlyKeyFulcrumPoints`, the setting `CustomLogicFulcrumPoint/UseOnlyKey`). There is also an error string: "AutoPhysics is enabled. The Fulcrum Visualizer cannot be used simultaneously." — [tool_auto_physics.dll embedded QML](file:///C:/Program%20Files/Cascadeur/tool_auto_physics.dll); [tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)
- [Docs] Manual override: select the point controller, then **Object Properties > Fulcrum Point** tab > **Fulcrum State**:
  - **Fulcrum** (default; counts when the conditions are met)
  - **Enforce** (always a fulcrum)
  - **NotFulcrum** (never a fulcrum)

  The state applies to the current key and the interpolation interval after it. Example from the page: Enforce on one key and NotFulcrum on the next. **Collision radius**: larger values make contact easier to detect. **Max speed**: a point that moves no more than max speed × frames between keys is a fulcrum on that interval. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] Troubleshooting when points are not detected: make sure collision objects exist (mesh objects have **no collisions by default**), check that Fulcrum State is not NotFulcrum, raise Collision radius, raise Max speed (manual mode), or lower **Activation Threshold** from 0.01 (0.001 is suggested). Too many fulcrums: set the unwanted ones to NotFulcrum. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] **Custom Logic Fulcrum Point** (Settings Window): **Is Custom Logic Fulcrum Point** (enabled; "the algorithm introduced in 2025.2"; turn it off to get the older radius and velocity method). **Use Only Key** (disabled; detect from keyframes only). **Velocity Weight**, **Height Weight**, **Activation Threshold** 0.01, **Global Activation Threshold** 0.01 (raise it if too many frames lack fulcrums), **Window Size** (lower it for short or abrupt segments), **Percentile**, **Max Separation Distance**, **Character Threshold Height Percent**, **Post Filtration** (on), **N Elements Anomalities** 1, **Filtrate by Points** / **Filtrate by Groups** (on). — [Custom Logic Fulcrum Point help](https://cascadeur.com/help/category/291)
- [Docs] Why it matters, from the squat example: the feet slid backwards, were not recognised as fulcrums, and the character jumped. "Without fulcrums the only possible motion is ballistic." Copying the frame-0 foot positions across the interval fixed it. "AutoPhysics generally cannot work with stay-in-place animation." — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] Official Discord FAQ (July 2021): the jumping appears on in-place walk and run cycles because sliding feet are not fulcrums. "Currently, the tool is not suited for working with stay-in place animations." Workaround: animate with real travel, apply AutoPhysics, then squeeze it back into an in-place animation. — [Cascadeur FAQ on Teletype](https://teletype.in/@cascadeur/sHa-pJUR3-H)
- [Docs] **Move Fulcrum Points Without Fulcrum Groups** (Common) and **Move points without FG** (Physics corrector, default on): these let fulcrum points and the CoM move, for example when sliding or landing. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings); [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] **Fulcrum Smoothness Frames** default 5 (frames used to interpolate fulcrum positions). **Bezier Interpolation for Points** pulls points to fulcrum positions with Bezier instead of Linear. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] The confusingly named shortcuts:
  - **Change fulcrum (Alt+R)**, in the Interpolation menu: "Disables and enables physics affecting the Point Controllers". With it off, stretched and fixed controllers are not squeezed during interpolation. — [Interpolation Menu help](https://cascadeur.com/help/interface/main_menu/interpolation_menu)
  - **Change to fulcrum key (Shift+R)**: "Converts the selected keyframe into a fulcrum key".
  - **Change to fulcrum key on interval (Alt+Shift+R)**: does the same for every key on the interval, and toggles them back if all are already fulcrum keys. "Physical simulation is not applied to Fulcrum keys", so their controllers can be stretched and squeezed. They affect all points on the track. — [Timeline Menu help](https://cascadeur.com/help/category/154); [Default Hot Keys](https://cascadeur.com/help/interface/hotkey_editor/default_hot_keys)
- [Install] The script API's layer "Fixation" enum is `Free = 0, Fulcrum = 2`. This per-key fixation flag is what Shift+R sets. — [stubs/csc/layers/layer.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/layers/layer.pyi)
- [Install] Quick Rigging Tool biped defaults: **Fulcrum State = 2** on pelvis, stomach, chest, neck, head, clavicles, arms, forearms, thighs and calves. **Hands, feet and toes keep the default.** Fulcrum groups: [hand_l], [hand_r], [foot_l, toe_l], [foot_r, toe_r], [toe_l], [toe_r]. — [qrt/biped/constants.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/rigs/qrt/biped/constants.py)
- [Single, secondary] A summary of a Cascadeur guide says the frames where the feet leave or return to the ground are the ones to key, "especially important for autophysics". — [lilys.ai note](https://lilys.ai/notes/293431)

### Inferences
- [Inference, medium-high] Fulcrum State 2 is most likely **NotFulcrum**, given the order Fulcrum / Enforce / NotFulcrum on the help page and the fact that QRT applies it to every body part that should never be a ground contact. On a QRT rig, only the hands, feet and toes can become contacts.
- [Inference, high] For walking and running, every stance phase must show as green or yellow on the AutoPhysics strip, and only the true flight phases of a run may be orange. A walk has no flight phase, so any orange on a walk means a missed contact and a jump will follow.
- [Inference] Alt+R and Shift+R do not set AutoPhysics contacts. The Interpolation > Change Fulcrum and Timeline > Change To Fulcrum Key items named in the brief therefore do not affect what AutoPhysics treats as ground contact. Use Fulcrum State instead.

### Gaps
- No official mapping of the Fulcrum State enum integers (0, 1, 2) to names.
- No official locomotion-specific guide to fulcrum setup was found as text. The "All You Need to Know about Fulcrum Points" video (5:42, needs 2024.3+, tagged "locomotion") exists, but its landing page has no transcript. — [tutor/fulcrum1](https://cascadeur.com/tutor/fulcrum1)

---

## Q4. The physics ghost: colours, position, how long to wait, how to know it has finished

### Takeaway
The ghost is the Physics Assistant's proposed motion. Green means a fine or near-fine solution, red means no physically valid solution exists, and light blue means frozen or stale. A separate "calculating" colour shows while it is still solving. **Ghost offset** in the Physics settings panel can draw the ghost away from the character, and dragging the ghost with the Translate manipulator changes that offset. The offset is display only. Recalculation starts 0.5 s after each edit and the solver can run for up to 20 s. Wait until the ghost leaves the calculating colour before you snap.

### Cited Findings
- [Docs] Ghost colours: **Green**: the original is fine apart from minor deviations. **Red**: no physically accurate solution is possible, so fix poses or timing by hand. **Blue (light blue)**: changes were made that the simulation does not reflect (frozen); turn off **Switch Frozen AutoPhysics** to recalculate. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Install] The 2026.2 colour settings are: **Physics Ghost Calculation Color, Physics Ghost Error Color, Physics Ghost Frozen Color, Physics Ghost Active Finished Color, Physics Ghost Passive Finished Color**. — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm). The docs list "Calculation", "Error", "Frozen" and "Finished" colours but give no RGB defaults. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Ghost offset**: three coordinates that place the Physics Assistant ghost relative to the character, where all zeros puts it on the character. It can also be changed by selecting the ghost and using the Translate manipulator. — [Physics Settings panel](https://cascadeur.com/help/interface/physics_settings); [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Recalculation Delay Milliseconds** = 500 (the delay between an edit and the recalculation). **Max Solver Time Seconds** = 20. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings)
- [Docs] **Freeze** stops real-time updates. A frozen assistant is light blue and ignores edits until unfrozen. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] The Visualization settings can show the ghost's CoM trajectory, force arrows, angular momentum and angular velocity arrows, and friction pyramids. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings). [Install] There are viewport menu toggles **AutoPhysics Ghosts**, **AutoPhysics Fulcrum Points** and **AutoPhysics Trajectories Center Mass**. — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)
- [Docs] Recognised fulcrum points get green borders on the character model, not on the Physics Assistant. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] The character mesh must be connected to the CoM, or the ghost has no mesh. Fix: Mesh Mode > select mesh > AutoPosing mode > add CoM > **Commands > Center of Mass > Snap mesh to the center of mass**. — [AutoPhysics help](https://cascadeur.com/help/autophysics)

### Inferences
- [Inference, high] Observation (b), a ghost about 1 m to the side with its trajectory starting there while the snap moved the character at most 9 cm, is explained by a non-zero **Ghost offset**. That offset may have been set earlier or dragged by accident. The trajectory is drawn with the ghost, so it is offset too. Snapping applies the solved motion, not the display offset. Check Physics settings > Physics > Ghost offset and set it to 0, 0, 0 to compare directly.
- [Inference, high] Observation (d), where snapping too early put the stop into the floor, means the snap took an unfinished or intermediate solve. A safe rule: after the last edit, wait until the ghost shows its "finished" colour (green), not the calculation colour, for at least ~20 s on a 159-frame take. Never snap while it is red. Turning on **Freeze Physics** after it finishes locks the result so nothing restarts it before the snap.

### Gaps
- The default RGB values of the calculation, active-finished and passive-finished colours are not documented. I could not tell from text what "active" vs "passive" finished means. It may be the selected vs unselected character.
- I found no official statement of what a typical solve time is for a ~150-frame clip.

---

## Q5. "Snap to Physics" (All Frames vs Only keys), the settings, and when AutoPhysics makes motion worse

### Takeaway
In 2026.2, **Snap to Physics** opens the dialog **"Apply AutoPhysics: Which frames should AutoPhysics results be applied to? All Frames / Only keys"**. "All Frames" writes the result onto every frame. "Only keys" writes it only onto existing keyframes and lets interpolation fill in between. On a take keyed on every frame, the two give the same result. AutoPhysics makes motion worse when contacts are missed (orange intervals become leaps), when the solve was not finished, when the end blends cut through a stop, or when the corrector's per-frame CoM correction adds high-frequency changes. Lower **Physics Alpha** or the corrector slider, fix the contacts, add smoothing, and use priority frames sparingly.

### Cited Findings
- [Install] Exact 2026.2 toolbar (embedded QML in tool_auto_physics.dll). A switch group with a hidden main toggle **"Physics Assistant"** (icon auto_physics_ghosts, action "AutoPhysicsTool.Switch Auto Physics"). Its dropdown holds **"Snap to Physics"** (action "AutoPhysicsTool.Snap to Auto Physics"), **"Freeze Physics"** (action "AutoPhysicsTool.Switch Frozen Auto Physics") and **"Set priority frame"** (action "AutoPhysicsTool.Set priority frame"). — [tool_auto_physics.dll](file:///C:/Program%20Files/Cascadeur/tool_auto_physics.dll)
- [Install] Dialog strings in tools.dll, adjacent to "snap_autophysics": **"Apply AutoPhysics"**, **"Which frames should AutoPhysics results be applied to?"**, **"All Frames"**, **"Only keys"**. A related prompt reads: **"The layer is missing a keyframe for AutoPhysics on frame {}. Would you like to add the necessary keyframe automatically?"** Errors: "Unable to select automatic center of mass. Select it manually", "Wrong cm. Select it manually", "No working Autophysics", "Unknown problem in AutoPhysics Fulcrum Points", "Unknown Error in AutoPhysics". — [tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)
- [Docs, older wording] After snapping, the program asks whether to turn off the additional features (Secondary Motion, smoothness), "meant to be used once". **Fixing interpolation on change interval** on: interpolation becomes Fixed during the snap. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] **Set Priority Frame** keeps the pose on that frame intact while the other frames adjust. Each one adds to the processing cost. **Weight of Priority Frames** defaults to 200. — [AutoPhysics help](https://cascadeur.com/help/autophysics); [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings). Too many priority frames lower accuracy, can make a correct trajectory impossible, and slow the program. — [Physics help](https://cascadeur.com/help/animation/physics)
- [Docs] 2024.3 simplified the workflow: "All the AutoPhysics settings are controlled with only 4 sliders." (Tutorial "AutoPhysics Sliders | Simplified Workflow", 4:36, needs 2024.3.) — [tutor page](https://cascadeur.com/tutor/autophysics-sliders-simplified-workflow)
- [Docs] Physics settings panel groups: Physics (Gravity, Work on interval, Ghost offset), Ragdoll, AutoPhysics, Physics Corrector, Physics Corrector Surface (Friction coefficient, Normal / Tangent weight, With rotation), Physics Corrector Pin, Trajectory Smoothness, Compensation Motion, Separation of Motion, Secondary Motion. — [Physics Settings panel](https://cascadeur.com/help/interface/physics_settings); [Physics Corrector help](https://www.cascadeur.com/help/category/200)
- [Docs] Main Settings Window groups: **AutoPhysics Common, Geometrical Constraint, Nonlinear Solver, Secondary Motion, Rotation Smoothness (Rotation Damping), Compensation Motion, Visualization**. — [AutoPhysics Settings](https://cascadeur.com/help/autophysics_settings). [Install] There are also groups **AutoPhysics Corrector** and **AutoPhysics Ballistics**, with settings such as Allow Ballistic Overlapping Intervals and Enable Nonlinear Optimization In Ballistics. — [app_ja_JP.qm](file:///C:/Program%20Files/Cascadeur/resources/translations/app_ja_JP.qm)
- [Docs] Physics in the rig: by default, the physics simulations (and therefore the Physics Tools) do not work with Forward Kinematics. — reported in the search results for [Kinematics in Cascadeur](https://cascadeur.com/help/kinematics_in_cascadeur) (not fetched in full; Single).
- [Single, user report] A 2022 forum post describes a standard walk where "the physics character wants to bounce", with no clear answer. — [Cascadeur forum thread 2453](https://cascadeur.com/forum/lend-hand/2453-walk-animation-physics-character) (the page returned 403; known only from the search snippet)

### Inferences
- [Inference, high] "Only keys" vs "All Frames" only matters for sparse keyframe animation. With "Only keys", frames between keys follow your interpolation, not the physics result, so a fast event between keys (a heel strike, a stop) can come out softer or different from the ghost. For dense mocap-style takes keyed on every frame, the two are the same. "All Frames" turns a sparse animation into a baked, every-frame animation.
- [Inference] When AutoPhysics raised the head jerk from 653 to 2347 m/s³, the cause is that the corrector moves the CoM and root rotation frame by frame and does not hold the head steady. Smooth trajectory and Smooth rotation are off by default and the head is not protected. Things to try, one at a time:
  1. Lower **Physics Alpha** or the Physics Corrector slider.
  2. Turn on **Smooth trajectory** and **Smooth rotation**.
  3. Raise **Jerk Constraint Weight**.
  4. Fix the contacts first (Q3).
- [Inference] A leap with both feet off for 23 frames means the AI-filled gap had no detected fulcrums. Its feet slid or skimmed, so the strip went orange, and the corrector then fits a ballistic arc. It is the same failure as the official squat and in-place examples. Fix the contacts before applying: use Enforce on stance keys and NotFulcrum on swing keys, or clean foot sliding first with Fulcrum Motion Cleaning.
- [Inference] AutoPhysics is better kept as a checker on locomotion. Run it, read the strip colours and the ghost, and snap only when the ghost is green and the improvement is visible. Compare measured jerk before and after, and undo if it got worse.

### Gaps
- No official text in the help explains "All Frames" vs "Only keys". The meaning above is from the dialog wording.
- The "4 sliders" of 2024.3 are not named in text. 2026.2 shows six alpha sliders (Physics, Compensation, Secondary, Rotation, Trajectory, Separation), and 2025.1 added a corrector slider. Which ones the panel shows by default is unconfirmed.

---

## Q6. Official recommended workflow for AutoPhysics on locomotion and on imported mocap / Mixamo animation

### Takeaway
The official guidance comes down to five points. AutoPhysics needs **real ground travel and still, planted feet**, so do not use it on in-place cycles. Make sure there is a floor collider. Check the fulcrums (Show fulcrum points, the strip colours) before trusting the ghost. Snap only a green ghost. Use priority frames sparingly. There is no official page dedicated to AutoPhysics on imported mocap or Mixamo takes. Cascadeur's mocap clean-up path is Fulcrum Motion Cleaning and the video-mocap foot-slide removal, not AutoPhysics.

### Cited Findings
- [Docs] Enable it: with a character that has one CoM, click the toggle (2026.2: **Physics Assistant**) on the Toolbar. With several CoMs (for example a character plus a sword), the program looks for the "main" one or asks you to select it. — [AutoPhysics help](https://cascadeur.com/help/autophysics)
- [Docs] Not suited to in-place cycles. Animate with real travel, apply, then convert to in-place. — [Cascadeur FAQ](https://teletype.in/@cascadeur/sHa-pJUR3-H); [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] Make sure collision objects exist, because mesh objects have no collisions by default. — [Fulcrum Points help](https://cascadeur.com/help/tools/physics_tools/fulcrum_points)
- [Docs] The official beginner pipeline video "Physics Pipeline | Everything You Need to Know about AutoPhysics in Cascadeur" (25:54) covers, in order: Physics 14:44, Main Physics corrector 15:55, Rotation 18:03, Smooth trajectory 19:44, Smooth rotation 20:20, Compensation motion 21:15, Separation motion 22:09, Secondary motion 23:13, "Snap the animation" 23:49. — [tutor/physicspipeline2025](https://cascadeur.com/tutor/physicspipeline2025)
- [Docs] Ballistic phases (jumps, the flight of a run) can also be shaped with **Ballistic Trajectory** (select the CoM, select the interval from last ground frame to first landing frame, click Ballistic Trajectory, then **Snap centers of mass to selected trajectory**) and **Ballistic ghosts** / **Snap to ballistic ghosts**. — [Physics help](https://cascadeur.com/help/animation/physics)
- [Docs] Mocap-related features: 2025.2 lists "automatic fulcrum detection", "knee pop suppression", "a more precise Motion Cleaning mode", video mocap that "removes foot sliding", and "cleaner mocap imports". — [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades). Fulcrum Motion Cleaning "can now limit its work to just keyframes". — [Digital Production on 2025.2](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/)

### Inferences
- [Inference] A workable order for an imported Mixamo or QRT locomotion take:
  1. Set the timeline's **Last frame** to the true last frame (Q2).
  2. Make sure a floor collider exists and the feet touch it.
  3. Turn on **Show fulcrum points**. Decide on **Using only key frames** before switching the Physics Assistant on, because it is locked while AutoPhysics is on.
  4. Switch on the **Physics Assistant**, wait for the finished colour, and read the strip: green or yellow on every stance phase, orange only on run flight phases.
  5. Fix any missed contacts with Fulcrum State (Enforce / NotFulcrum), or run Fulcrum Motion Cleaning on sliding feet. Wait again.
  6. Set Ghost offset to 0 to compare the ghost to the character.
  7. **Freeze Physics**, then **Snap to Physics > All Frames**.
  8. Measure (foot plant, floor penetration, jerk), and undo if it is worse.
- [Inference] Pad the take with extra frames before the first and after the last motion, because of the 15-frame start and end blends.

### Gaps
- No official text guide was found for AutoPhysics on mocap or Mixamo imports.
- I could not read the video transcripts, and r/Cascadeur gave no usable threads in these searches.

---

## Q7. Version changes 2024.x to 2026.x for AutoPhysics / the Physics Assistant

### Takeaway
2024.3 cut the settings down to a few sliders. 2025.1 added geometrical-constraint pose keeping and a corrector-strength slider. 2025.1.2 locked "only keys" fulcrum detection while AutoPhysics is on. 2025.2 brought a new automatic fulcrum detector. 2026.1 added point constraints in AutoPhysics. 2026.2 made penetration cleaning respect fulcrums. The 2026.2 UI uses the names Physics Assistant, Snap to Physics and Freeze Physics, plus the All Frames / Only keys apply dialog. I could not find which release introduced those names.

### Cited Findings
- [Several] 2021.1 first added AutoPhysics. — [CG Channel 2021.1](https://www.cgchannel.com/2021/04/nekki-ships-cascadeur-2021-1)
- [Docs] 2024.3: the four-slider simplified workflow (the tutorial needs 2024.3, dated 19.03.2024). The fulcrum tutorial needs 2024.3 and later. — [sliders tutorial](https://cascadeur.com/tutor/autophysics-sliders-simplified-workflow); [fulcrum tutorial](https://cascadeur.com/tutor/fulcrum1). The 2024.3 release also added ragdoll physics. — [2024.3 blog](https://cascadeur.com/blog/general/cascadeur-20243-released-ragdoll-physics-ue-livelink-much-more)
- [Docs] 2025.1: "Improved AutoPhysics" (better pose preservation with Geometrical Constraints logic) and a new Physics Corrector slider. — [2025.1 blog](https://cascadeur.com/blog/view/cascadeur-20251-released-faster-animation-workflows-with-ai-inbetweening)
- [Single, search snippet of the release notes] 2025.1.2: the "use only keys" fulcrum detection button is locked while AutoPhysics is on (before, toggling it changed the result), and the fulcrum visualization tool was fixed in key-only mode. I did not fetch the original note page.
- [Docs] 2025.2: the Custom Logic Fulcrum Point algorithm ("introduced in 2025.2"). — [Custom Logic Fulcrum Point](https://cascadeur.com/help/category/291). Also automatic fulcrum detection, knee pop suppression and a more precise motion cleaning mode. — [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)
- [Single, secondary] Digital Production says that in 2025.2 "AutoPhysics ... is now always enabled" and "supports character interactions during ballistic motion". — [Digital Production](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/). This conflicts with the 2026.2 install, which still has an on/off Physics Assistant toggle. It probably refers to one sub-feature, so treat it as doubtful.
- [Docs] 2026.1: "Constraints in AutoPhysics": point constraints are integrated into the physics engine, so props stay attached during AutoPhysics and Ragdoll. — [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)
- [Docs] 2026.2: "Collision Penetration Cleaning now takes fulcrums into account". Penetration cleaning is on by default in AutoPhysics. The release also brought Animation Layers (Alpha) and a simple MCP server in the Scripts menu. — [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages); [CG Channel 2026.2](https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/)
- [Install] In 2026.2 the apply step can ask about a layer missing a key ("The layer is missing a keyframe for AutoPhysics on frame {}"). This ties AutoPhysics to the new layer system. — [tools.dll](file:///C:/Program%20Files/Cascadeur/tools.dll)

### Inferences
- [Inference] The help pages (help/autophysics) predate the rename. The UI labels in the install override them.
- [Inference] With 2026.2 Animation Layers, AutoPhysics writes into a layer, and a layer without a key on the needed frame triggers the "missing keyframe" prompt. Answer yes, or work on a single base layer.

### Gaps
- I did not find the release that renamed the toggle to "Physics Assistant" and added the All Frames / Only keys dialog.
- The full 2026.2 changelog was not fetched in full.

---

## Q8. Applying the above to the five observed problems (a) to (e), and scripting

### Takeaway
Each observation has a likely cause found in the docs or the install:
- (a) the timeline was shorter than the take
- (b) a non-zero Ghost offset
- (c) missed fulcrums in the AI gap and per-frame CoM correction
- (d) a snap taken before the solve finished, near the 15-frame end blend
- (e) "AutoPhysics.Using" is a UI translation key, not a script command

The only AutoPhysics scripting surface in 2026.2 is `csc.tools.AutoPhysicTool` (turn_off, turn_off_all_fulcrum_points), plus generic action IDs.

### Cited Findings
- [Install] "AutoPhysics.Using only key frames" is the tooltip key of the **Using only key frames** fulcrum-detection toolbar button (`LanguageManager.translate("AutoPhysics.Using only key frames")`). It is not an API call. — [tool_auto_physics.dll](file:///C:/Program%20Files/Cascadeur/tool_auto_physics.dll)
- [Install] Script API: `csc.tools.AutoPhysicTool` exposes only `turn_off()` and `turn_off_all_fulcrum_points()`. Cascadeur's own code reaches it with `csc.app.get_application().get_tools_manager().get_tool('AutoPhysicsTool').editor(application.current_scene())`. — [stubs/csc/tools/__init__.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/tools/__init__.pyi); [python/rig_mode/on.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/on.py); [samples/api_document.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/samples/api_document.py)
- [Install] `csc.app.ActionManager.call_action(str)` exists (the stub's example is `call_action("Scene.Undo")`). The AutoPhysics action IDs from the QML are "AutoPhysicsTool.Switch Auto Physics", "AutoPhysicsTool.Snap to Auto Physics", "AutoPhysicsTool.Switch Frozen Auto Physics", "AutoPhysicsTool.Set priority frame" and "AutoPhysicsTool.Show all fucrum points" [sic]. — [stubs/csc/app/__init__.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/app/__init__.pyi); [tool_auto_physics.dll](file:///C:/Program%20Files/Cascadeur/tool_auto_physics.dll)
- [Install] `csc.tools.FulcrumCollisionInfo(first, last, scene, static_points)` and `AnimationPointsTypes` return the detected fulcrum points per frame (`get_fulcrum_points()`, `get_fulcrum_points_with_group()`, `get_touch_points()`). Cascadeur's own ML script uses them to read the fulcrums "from physics". — [stubs/csc/tools/__init__.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/tools/__init__.pyi); [python/ml/editable_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/ml/editable_animation.py)
- [Install] AutoPhysics data on the CoM object: the "AutoPhysics" behaviour has animated fields `frame_weight`, `rotation_blending`, `vertical_jerk`, `horizontal_jerk`, `priority_frame`. — [center_of_mass.partscasc](file:///C:/Program%20Files/Cascadeur/resources/scripts/parts/final_rig/centers_of_mass/center_of_mass.partscasc)

### Inferences
- [Inference, high] (a): see Q2. Set Last frame to cover the take, and check that no grey shows on the strip.
- [Inference, high] (b): see Q4. Ghost offset is display only.
- [Inference, medium-high] (c): see Q3 and Q5. Check the strip over the AI gap for orange, enforce the stance contacts, and lower Physics Alpha or turn on smoothing if jerk rises.
- [Inference, medium-high] (d): see Q4 and Q2. Wait for the finished colour, freeze, then snap. A stop inside the last 15 frames is end-blended, so pad the end.
- [Inference, medium] Driving these steps by script: in principle `call_action("AutoPhysicsTool.Switch Auto Physics")` and `call_action("AutoPhysicsTool.Snap to Auto Physics")` would press the buttons. The snap opens a modal "Apply AutoPhysics" dialog that a script cannot answer, there is no script way to wait for "finished", and `vertical_jerk` / `horizontal_jerk` on the CoM behaviour are unexplained. None of this was tested, per the brief.
- [Inference] The `vertical_jerk` and `horizontal_jerk` animated fields on the CoM's AutoPhysics behaviour suggest per-frame jerk controls for the corrector. They may be what the Rotation alpha and Trajectory alpha sliders write, but this is unconfirmed.

### Gaps
- No official documentation of the `vertical_jerk`, `horizontal_jerk` or `rotation_blending` fields.
- No official way, in the API stubs, to set Work on interval, Ghost offset or the alpha sliders by script.
- The Cascadeur forum thread on a bouncing walk (403) and the official video transcripts could not be read.
