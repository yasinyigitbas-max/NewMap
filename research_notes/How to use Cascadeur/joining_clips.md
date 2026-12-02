# Joining or blending two animation clips into one take in Cascadeur 2026.2 (walk, run, walk, stop)

How sure each finding is, shown at the end of each line:
- **[OFFICIAL]** Cascadeur's own help pages, release notes or blog (cascadeur.com).
- **[SEVERAL]** Two or more independent sources agree.
- **[SINGLE]** One secondary source (press article or interview).
- **[LOCAL]** Read from the installed 2026.2 script files under `C:\Program Files\Cascadeur\resources\scripts` (read only; nothing was run, and the app was not touched).
- **[SNIPPET]** Search-result summary only; the page itself was not opened.
- **[INFERENCE]** My own reasoning from the cited facts. Test it before relying on it.

Pages checked: cascadeur.com help (Inbetweening, Motion Generation, Additive Layers, Copy Tools, Interval Edit Mode), release notes for 2025.2, 2025.3, 2026.1 and 2026.2, the 2025.2, 2025.3, 2026.1 and 2026.2 blog posts, press coverage (80.lv, Digital Production, CG Channel) and an 80.lv interview with the Cascadeur team. Searches of Reddit and the forums turned up no community threads on walk-to-run or chaining clips.

---

## 1. How AI Inbetweening works (inputs, styles, the "description" field, gap length, why it stalls or overshoots, tips for gait changes)

### Takeaway
AI Inbetweening fills a selected Timeline interval from the poses on its keyframes, their timing, how many keys there are, and a motion style. The keys stay exactly as they are. Neighbouring keys can be at most 120 frames apart. The only speed signal it is documented to read is spacing: distance covered over the number of frames, plus the tangents and interpolation around the interval. No source says that one interval spanning two different gaits is handled well. The official advice is the same every time: give it more and better key poses, and split long or complex motion into parts.

### Cited Findings
**What it is and how to start it**
- It "generates animation on the selected Timeline interval" from the poses in that interval's keyframes. The interval needs at least two keyframes. Two neighbouring keyframes can be no more than 120 frames apart, and the whole interval has no stated limit. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- 2025.3 onward, method 1: select an interval on the Timeline, then click the **AI** button in the Interpolation mode selector. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- 2025.3 onward, method 2: **Timeline menu > Inbetweening Start**. Release notes call this "the old way". Before 2025.3 the tool was an **Inbetweening** button on the Toolbar. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278); [2025.3 release notes](https://cascadeur.com/help/category/303)
- From 2025.3, Inbetweening "is considered to be a type of interpolation". Its button moved to the Interpolation menu on the Timeline. It can be set on some Animation Tracks only, with ordinary interpolation on the others. [OFFICIAL] — [2025.3 release notes](https://cascadeur.com/help/category/303); [2025.3 blog](https://cascadeur.com/blog/view/cascadeur-2025-3-new-inbetweening-quadrupeds)
- The output uses the "AI" interpolation type, which works like Fixed interpolation: every frame stores a full pose. "The keyframes you selected, however, are preserved with no changes." The motion is generated on your own computer. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)

**What it reads**
- The generated motion is based on the key poses, the timing and number of keyframes, and the style (walking, running, jumping and so on). [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- Spacing sets speed: a longer distance over fewer frames makes the character move faster. "The motion is generated to fully coincide with keyframed poses", so editing a key changes the result. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- 2025.2: "Tangents are now taken into consideration", which gives better transitions between key poses. The algorithm "now produces much better results on the short intervals". [OFFICIAL] — [2025.2 release notes](https://cascadeur.com/help/category/286). Digital Production adds that the AI "now considers tangents and velocities". [SINGLE] — [Digital Production, 2025.2](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/)
- 2026.1 fix: "Now, Inbetweening correctly takes into account surrounding interpolation." [OFFICIAL] — [2026.1 release notes](https://cascadeur.com/help/category/312)

**Style**
- The **Style** option sits in the **Timeline menu**, directly under **Inbetweening Start**. It controls "the kind of motion (like walking or running)". It applies only to the **Inbetweening Start** button. It is a recommendation to the model, not a strict rule: for more control, use better key poses and more keyframes. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- For intervals that already use AI interpolation, motion styles are set from the **Timeline context menu** (right-click), through the **AI description** list. Each style affects generation "to a degree". [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278); [2025.3 release notes](https://cascadeur.com/help/category/303)
- In 2025.2 the Style option was on the **Scene Settings** panel, **Inbetweening** tab. [OFFICIAL] — [2025.2 release notes](https://cascadeur.com/help/category/286)
- Style names. Digital Production lists "walk, run, crawl, jump, fall, acrobatic, or combat" (seven). [SINGLE] — [Digital Production, 2025.2](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/). 80.lv says there are "9 different movement styles" but does not name them. [SINGLE] — [80.lv, 2025.2](https://80.lv/articles/cascadeur-2025-2-is-out-with-better-inbetweening). The two counts disagree. The help page shows the list only as an image. The user's own install has an "Any" option, which suggests the 2026.2 list is not the seven names above.
- 2026.2: "Inbetweening now passes styles between keys." No further explanation is given. [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319)

**The "description" field in the Python API**
- In the installed 2026.2 stubs, each interval (`csc.layers.layer.Interval`) has three fields: `interpolation` (an enum whose `AI` value is 7), `description_for_ai_interpolation: str` and `common`. Interpolation values: BEZIER 0, LOW_AMPLITUDE_BEZIER 1, LINEAR 2, STEP 3, FIXED 4, NONE 5, CLAMPED_BEZIER 6, AI 7. [LOCAL] — `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\layers\layer.pyi` (lines 160-208)
- The tool object `InbetweeningTool` (a `csc.app.SceneTool`) exposes only `get_update_parameter()` and `set_update_parameter(bool)`, which is the **Update Inbetweening** switch. The stub module `csc/tools/inbetweening.pyi` is empty. [LOCAL] — `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\tools\__init__.pyi` (lines 285-294); `...\stubs\csc\tools\inbetweening.pyi`

**Scene Settings > Inbetweening tab**
- **Update Inbetweening** is on by default. It re-generates the motion in AI intervals whenever you change poses, which keys exist, or timing in those intervals. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278); [2025.3 release notes](https://cascadeur.com/help/category/303)
- **Fulcrum Motion Cleaning** is on by default. It cleans foot sliding in the generated motion automatically, without changing keyframes. It "may overstretch limbs in some cases"; adding keyframes helps. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278); [2025.2 release notes](https://cascadeur.com/help/category/286)

**Limits and advice**
- Limits: humanoid characters only, on a standard Cascadeur rig that supports AutoPosing. It covers locomotion and some limited interaction moves, but no stairs, climbing, props and so on. It does not keep a controller's position relative to its parent. It ignores the environment and works only on the ground plane. Its output is not always physically accurate. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- When it fails, which "often happens with long/complex motions", split the animation into parts and generate each one. Iterate: add keys taken from the generated poses, then generate again. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- Recommended clean-up after generating: **Animation Unbaking** (turns the motion into keys and interpolation), then **Fulcrum Motion Cleaning**, then **AutoPhysics**. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- Training data: about five hours of Xsens mocap, mostly walking and running in different directions, "including run-ups, stops, and turns", plus animations from Nekki's games (Shadow Fight 3 and 4, Spine). It works best on locomotion. [SINGLE, interview] — [80.lv interview](https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate). The help page also names "Nekki's game-project and Cascadeur mocap data". [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- The team says the tool can be used to "smooth transitions between animations": delete a segment and generate it again. Their suggested order is broad strokes first (poses), then foot placement, timing and trajectory. [SINGLE, interview] — [80.lv interview](https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate)

### Inferences
- **Why the 24-frame gap stalled, then dashed [INFERENCE].** The model's only documented speed cues are the key poses, the distance and frame count between keys, the tangents and the surrounding interpolation. A walk pose at one end and a run pose at the other, with a gap whose length does not match a smooth speed-up, is ambiguous. The training data is full of "run-ups, stops and turns", so a plausible reading for the model is "slow down, then start a run". That matches the observed drop from 1.4 m/s to 0.47 m/s followed by a 5 m/s dash. The left foot sliding back 22 cm may come from **Fulcrum Motion Cleaning** pinning a foot the model treated as planted while the root moved. Try one generation with it off and compare.
- **How to give it less room to guess [INFERENCE, from the official tips].**
  - Keep each AI interval short. 2025.2 is "much better on short intervals", so about one step, roughly 8 to 14 frames at 30 fps, is a better length than 24 frames across two gaits.
  - Put a key on every foot contact through the change of gait.
  - Space those contact keys so the distance per frame rises steadily from walk speed to run speed. The documented rule is that distance over frames sets speed.
  - Give the transition interval's **AI description** (Style) the gait it is turning into (Run for walk-to-run, Walk for run-to-walk).
  - The 2026.2 note "passes styles between keys" suggests the model may now see the styles of the intervals on each side. That should help a walk-labelled interval meet a run-labelled one, but nothing says so explicitly.
- **There is no free-text prompt [INFERENCE].** `description_for_ai_interpolation` is a string, but every source describes the field as the "AI description list" of styles, not free text. Treat it as the style label stored per interval. Nothing documents that typing other text has any effect.
- **Stops [INFERENCE].** A stop is in the training data ("stops"). The cleanest way is to end the last interval on a standing key, with the last step's contact key one step before it and spacing that shrinks toward it. The user's approved walk already ends in a stop, so reuse that clip's own last step instead of generating a new stop.

### Gaps
- I found no official or community statement on the best gap length for a change of gait, or on why AI intervals stall. The stall explanation above is reasoning only.
- I could not read the exact 2026.2 style list (it is an image in the help page). Sources disagree: seven named styles against "9 styles". "Any" was not confirmed from any source.
- What exactly "Inbetweening now passes styles between keys" (2026.2) means is not documented.
- No tutorial was found that gives a number of keys per step for AI walk or run (contact poses only, or contact plus passing poses).

---

## 2. Does Cascadeur have layers, clip or sequence editing, copy and paste of intervals between scenes, Track Stretching, Resize Interval, merging, Tween Machine? Is there built-in blending or crossfading between two clips?

### Takeaway
Cascadeur has no clip or sequence editor (nothing like an NLA or Trax) and no documented "crossfade two clips" command. Two clips are joined with three groups of tools: the copy tools, to bring one clip's frames into another scene; Track Stretching and Resize Interval, to fit timing; and either AI interpolation or Interval Edit Mode with **Paste into interval**, for the join itself. Paste into interval with a Linear or Bezier curve is the only documented built-in weighted blend of one motion into another. The 2026.2 Animation Layers are additive or override layers with a weight that cannot be keyed, so they cannot crossfade over time yet.

### Cited Findings
**Copy tools (Edit menu)**
- All copy tools are in the **Edit** menu. 2026.1 "Moved some timeline items from Edit to Timeline menu", so some may now be in the Timeline menu. [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools); [2026.1 release notes](https://cascadeur.com/help/category/312)
- **Copy** (Ctrl+C) and **Paste** (Ctrl+V) copy the positions of the selected controllers on one frame. **Paste into interval** (Ctrl+Alt+V) pastes them over the whole interval that holds the current frame, and turns that interval's interpolation to **Fixed**. By default it works only on keyframes; for interpolated frames, enable **Fixing interpolation on change** on the Timeline. [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools)
- **Copy Interval** (Ctrl+Shift+C) copies all positions of the selected objects over the selected interval. **Paste Interval** (Ctrl+Shift+V) pastes them. [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools)
- **Copy timeline interval** saves a run of frames together with their interpolation types. **Paste timeline interval** pastes it anywhere on the Timeline; "if it doesn't fit the selected part, only the fitting frames are pasted". Pasting onto folders may give wrong results, so open the folders and select the tracks by hand. [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools)
- Shortcuts disagree between help pages: the Edit-menu and Interval Edit Mode pages list **Paste interval** as Ctrl+Shift+V. [SNIPPET] — [Edit menu](https://cascadeur.com/help/interface/main_menu/edit_menu). Check the Edit menu in 2026.2 itself.
- Between scenes: objects can be copied from one scene to another when both have the same set of objects. **Copy Tracks Hierarchy** and **Paste Tracks Hierarchy** move animation tracks between scenes with the same objects. [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools). 2026.2 "Fixed a crash when pasting animation from a closed scene", which shows that copying animation in one scene and pasting it into another is a supported path. [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319)
- **Copier settings** (Settings tab > Copier panel):
  - **Mode**: Global, Local, or Relative (to a pivot set by right-clicking a controller).
  - **Rotate**, **Position** and **Scale** axes.
  - **Factor** from 0 to 100: 100 fully overwrites, 0 leaves the motion as it was.
  - **Pivot**: Fixed or Moving. With **Relative to pivot** on, Moving shifts the whole path of the movement.
  - Example given in the help: copying the root in Moving mode and pasting it in Fixed mode on frame 0 turns a moving animation into an in-place one.
  - AutoPosing controllers can only be copied in Global; the help gives a workaround.
  
  [OFFICIAL] — [Copy Tools](https://cascadeur.com/help/tools/animation_tools/copy_tools). "Relative to pivot copy can now be used with AutoPosing" (2025.2). [OFFICIAL] — [2025.2 release notes](https://cascadeur.com/help/category/286)

**Interval Edit Mode: the built-in weighted blend**
- Turned on with its Timeline button; the Viewport gets a red border while it is on. Settings are in **Scene Settings > Interval Edit Mode** tab:
  - **Mode**: Off, Selected or Neighbors.
  - **Previous neighbors** and **Next neighbors**: how many frames before and after the current frame Neighbors mode covers.
  - **Curve**: Step (the default), Linear or Bezier. Curve can also be picked with three icons on the Timeline.
  - **Pivot**: Fixed or Moving.
  
  [OFFICIAL] — [Interval Edit Mode](https://cascadeur.com/help/tools/animation_tools/interval_edit_mode)
- **To blend a copied pose or animation into an interval** (official steps):
  1. Copy the pose or animation.
  2. Turn on Interval Edit Mode.
  3. In **Scene Settings > Interval Edit Mode**, set **Curve** to Linear or Bezier.
  4. Select the target interval.
  5. Put the Current Frame indicator on the frame that should be the "centre".
  6. Run **Edit > Paste into interval**.
  
  The centre frame gets full influence (100% by default). Influence falls off with distance and is zero at the interval's ends. Linear falls off evenly; Bezier falls slowly near the centre and faster near the ends. [OFFICIAL] — [Interval Edit Mode](https://cascadeur.com/help/tools/animation_tools/interval_edit_mode)
- With **Fixing interpolation on change** on, any change, including snapping to AutoPhysics, turns the interpolation to Fixed. Turn it off to change only keyframes. [OFFICIAL] — [Interval Edit Mode](https://cascadeur.com/help/tools/animation_tools/interval_edit_mode)
- **Tween Machine** works the same way: select an interval, set the centre frame, turn on Interval Edit Mode with a Linear or Bezier curve, then use the slider on the **Tween Machine** tab. With Step, every selected frame gets the full effect. [OFFICIAL] — [Interval Edit Mode](https://cascadeur.com/help/tools/animation_tools/interval_edit_mode). 2026.2: "Fixed the Tween Machine action in the top menu." [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319)
- 2026.1: "Fixed issues copying in Interval Edit Mode with moving pivot." [OFFICIAL] — [2026.1 release notes](https://cascadeur.com/help/category/312)

**Timing tools**
- **Track Stretching Mode**:
  - Dragging an interval's last frame changes the length of the whole interval; selected keys keep their relative positions.
  - The **Resize Interval** command in the **Timeline** menu does the same.
  - Entering the mode turns the interval's interpolation to Fixed.
  - **Save data in key frames** keeps the data on keys unchanged.
  - The + and - keys add or remove frames between a pair of keys.
  
  [SNIPPET] — [Track Stretching Mode](https://cascadeur.com/help/tools/timeline_tools/track_stretching_mode)
- 2025.3: "You can now resize animations while retaining keyframes." [OFFICIAL] — [2025.3 release notes](https://cascadeur.com/help/category/303)
- **Easing** (new in 2026.2): it "allows to adjust the spacing of the motion, making the animation faster or slower in a concrete interval" without changing the path's shape. Turn it on with the **Easing** button on the Timeline, then change the keyframe "weight". **Reset easing weights to default** resets the selected keys. [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319); [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)

**Animation Layers (2026.2, Alpha)**
- Opened from **Window > Animation Layers**. Every scene starts with a **Base Layer**. New layers are additive and store a "delta", the difference from the layer below; an override layer "replaces the animation on the layers below". [OFFICIAL] — [Additive Layers (Alpha)](https://cascadeur.com/help/category/318)
- Buttons: **Weight** slider, **Move up**/**Move down**, **Merge** ("Merges all existing layers to the base layer"), **Rename**, **New additive layer**, **New override layer**, **Remove** and **Reset**. A checkbox mutes each layer. Each Animation Track also has its own **Blend** toggle and **Weight** (0-100%) per layer. [OFFICIAL] — [Additive Layers (Alpha)](https://cascadeur.com/help/category/318)
- Limits that matter here:
  - "Animatable layer weight" is listed as missing.
  - AI interpolation (Inbetweening) "can be used only on the Base Layer".
  - Rig mode needs all layers merged first.
  - "Trajectory blending for IK-FK-GR kinematics doesn't work that well on the additive layers".
  - Layers cannot be imported, exported or duplicated.
  
  [OFFICIAL] — [Additive Layers (Alpha)](https://cascadeur.com/help/category/318)
- Python: `csc.additive_layers.Manager` has `add_stacked_layer`, `set_stacked_layer_weight(float, index)`, `set_stacked_layer_enabled(bool, index)` and `set_current_layer_index`, but no keyed weight. [LOCAL] — `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\additive_layers.pyi`

**Motion Generation (formerly Root Motion)**
- Added in 2026.1 as **Root Motion** ("A new generative tool that produces an animation based on the trajectory of the character"); renamed **Motion Generation** in 2026.2 and retrained on larger data. [OFFICIAL] — [2026.1 release notes](https://cascadeur.com/help/category/312); [2026.2 release notes](https://cascadeur.com/help/category/319)
- How to use it: set keys at the main phases (at least two, at the start and the end), select the interval, and click **Run Motion Generation** on the Toolbar. The output uses Fixed interpolation. Unlike Inbetweening, it "doesn't fully adhere to the keyframes": results vary more and are harder to control. [OFFICIAL] — [Motion Generation](https://cascadeur.com/help/category/309)
- Settings (**Scene Settings > Motion Generation** tab):
  - **Head Direction force**.
  - **Keyframes force**: at 0 only the pelvis is kept; at 100 it tries to keep the poses.
  - **Styles** (Walk, Run, Acrobatic, ...) and **Style force**.
  - **Trajectory Force**: the default 0 keeps as much of the first trajectory as it can; 100 allows any change.
  - **Reference Mode** (off by default): uses another animation as a reference, and makes Keyframes force ignored.
  - **Reference force**.
  - **Use Fulcrum Motion Cleaning**.
  
  The reference is picked beforehand with **Edit > Select Root Motion Reference**. [OFFICIAL] — [Motion Generation](https://cascadeur.com/help/category/309). The 2026.1 blog says it uses a diffusion model that reads "motion signatures from reference animation". [OFFICIAL] — [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)

**Official tutorial**
- "Combining Inbetweening with Classic Interpolation in Cascadeur 2025.3" (17 Dec 2025, 10:17) covers:
  - new tracks for body parts (02:02);
  - combining interpolation with Inbetweening (02:40);
  - adding keyframes to Inbetweening (04:20);
  - AutoPhysics with Inbetweening (05:23);
  - FK keyframes (06:15);
  - "Mixamo Animation + Inbetweening" (07:46): Inbetweening used on top of an imported clip.
  
  The page gives no click-by-click steps. [OFFICIAL] — [Cascadeur tutorial](https://cascadeur.com/tutor/combineinbetweening)

### Inferences
- **No crossfade command exists [INFERENCE, from what the docs leave out].** None of the pages read lists a clip track, a sequence editor or a crossfade between two clips. The closest built-in tools are (a) Paste into interval with a Linear or Bezier curve, and (b) the Copier **Factor** (0-100). Both blend a copied motion into the existing one in proportion.
- **The documented blend curve is a bump, not a ramp [INFERENCE].** Influence is 100% at the centre frame and 0 at both ends of the selected interval. A walk-into-run crossfade needs influence rising from 0 to 100% and then staying there. Two ways to get that, both untested:
  - Use **Neighbors** mode with **Next neighbors = 0** and **Previous neighbors = the blend length**, with the centre on the last frame of the blend. The help does not say that Paste into interval follows the Neighbors settings, so test it.
  - Or paste the run fully (Step curve) from the end of the blend stride onward. Then select a window centred on the blend stride's last frame, so that only its first half, from 0 to 100%, falls on the blend stride.
- **Copy the run into the walk scene [INFERENCE].** One way to get the approved run into the walk's scene so it continues from where the walk ends:
  1. In the run scene, select the rig's controllers over the needed frames, then **Copy Interval** (Ctrl+Shift+C).
  2. In the walk scene, put the Current Frame where the run should start, then **Paste Interval** (Ctrl+Shift+V).
  3. For the paste, set **Copier > Mode: Relative** with **Relative to pivot**, so the run starts at the walk's final position instead of the run scene's world origin.
  
  The docs warn that AutoPosing controllers copy reliably only in Global mode, so check the pasted feet.
- **Layers will not crossfade [INFERENCE].** In 2026.2, a walk on the Base Layer and a run on an override layer cannot crossfade over time, because layer weight cannot be keyed and Inbetweening runs only on the Base Layer. Per-track weights are static too.
- **Motion Generation might help [INFERENCE].** With **Reference Mode** set to the approved run (or walk), it could produce a gait change along a given trajectory. It does not keep keys exactly, though, so it suits a draft. Fix the planted contacts afterwards with keys or Fulcrum Motion Cleaning.
- **Easing might fix the slow-then-fast spacing inside a joining interval [INFERENCE].** It can retime frames inside an interval without changing the path. The release notes do not say whether Easing works on AI-interpolated intervals.

### Gaps
- No page read says how **Paste Interval** places a pasted clip in space by default (Global or Relative), or what happens when the target interval is shorter or longer than the copied one. (Copy Tools is silent; the Paste timeline interval rule is "only the fitting frames are pasted".)
- I did not open the Track Stretching Mode or Edit menu pages; those findings come from search summaries.
- Whether Easing and the Interval Edit Mode blend work on intervals with AI interpolation is not documented.
- The "Merge tracks" feature named in the request did not appear in any source found. The only "Merge" found is the Animation Layers **Merge** (all layers into the Base Layer). In the Python API, `csc.layers` has a `merged_layer(scene, ids, normalize)`, which looks like a timeline-track helper, not a clip merge. [LOCAL] — `C:\Program Files\Cascadeur\resources\scripts\stubs\csc\layers\__init__.pyi` line 759.

---

## 3. How Cascadeur animators make locomotion transitions (walk to run, run to stop): tutorials, forums, key poses

### Takeaway
I found no official or community tutorial on walk-to-run, run-to-walk or chaining clips in Cascadeur, and no Reddit or forum thread came up. The documented approach is general: set key poses (more of them for more control), generate AI intervals between them, split long or complex motion into short parts, add keys taken from generated frames and generate again, then unbake and run Fulcrum Motion Cleaning and AutoPhysics. The team itself says the tool can "smooth transitions between animations" by deleting a segment and generating it again.

### Cited Findings
- Official advice: "For better control over the results, you should produce better key poses and include as many keyframes" as needed to define the actions. If generation fails on long or complex motion, split it into parts. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- The team's workflow, from an interview:
  - broad strokes first, then foot placement, timing and trajectory;
  - animate some body parts with classic interpolation alongside the generated motion;
  - turn generated frames into keys and interpolation, then keep editing;
  - delete a segment and generate it again, or "smooth transitions between animations".
  
  [SINGLE, interview] — [80.lv interview](https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate)
- Clean-up order after generating: Animation Unbaking, then Fulcrum Motion Cleaning, then AutoPhysics. [OFFICIAL] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278)
- Official tutorials exist titled "Creating a Walk Cycle in Cascadeur", "Generate Animation Cycles in Cascadeur" and "Animating a Walk Cycle in Cascadeur with Inbetweening"; I saw titles only, not content. [SNIPPET] — [search results incl. LEARN CASCADEUR](https://cascadeur.com/tutor/combineinbetweening)
- The 2025.3 tutorial uses Inbetweening together with an imported Mixamo animation (07:46), which shows that AI intervals are meant to sit inside or next to existing clip motion. [OFFICIAL] — [Cascadeur tutorial](https://cascadeur.com/tutor/combineinbetweening)

### Inferences
**Suggested way to build walk → run → walk → stop inside Cascadeur [INFERENCE; test it].** Each step uses only documented tools.

1. **One scene, one timeline.** Keep the approved walk at the start; the timeline stays full and continuous. Bring in the approved run with **Copy Interval / Paste Interval** (Copier **Mode: Relative**, **Relative to pivot**, pivot on the root or pelvis). Paste it about one stride *after* the walk's last full stride, not after its stop. Then bring the second walk in the same way, and finally the walk's own stop. Take the stop from the approved walk clip, so it is not generated again.
2. **Delete only one stride at each join**, then key it by hand:
   - Put keys on each foot contact through the join (about two contacts for one stride).
   - Copy those contact poses from the nearest frames of the two clips (pose **Copy**/**Paste**), so the feet land where the clips put them.
   - Space the contacts so the distance between them grows (walk to run) or shrinks (run to walk) step by step. Spacing is the only documented speed control.
3. **Set the join intervals to AI**: select the interval, then the **AI** button in the Interpolation selector. Set the Style (**AI description**, Timeline right-click menu) to the gait being entered.
4. **Freeze the approved parts.** Leave the two approved clips' frames as Fixed, not AI, so **Update Inbetweening** cannot re-generate them. Consider turning **Update Inbetweening** off once the joins look right.
5. **If a join still stalls**, try these in order, one change at a time:
   - add one more contact key in the middle of the join;
   - shorten the join;
   - try **Fulcrum Motion Cleaning** off for that interval and compare;
   - on 2026.2, try **Easing** on the join interval to even out the spacing.
6. **Alternative closest to the preferred crossfade**: put the run's stride into the walk's last stride with **Interval Edit Mode** (Curve Linear or Bezier) and **Edit > Paste into interval**, as in section 2. Then do the second join (run to walk) the same way.
7. Finish with **Animation Unbaking** (if AI intervals remain), **Fulcrum Motion Cleaning**, then **AutoPhysics**, as the help recommends. AutoPhysics should run over the whole take in one go.

The suggestion of contact keys "per foot contact" is standard animation practice applied here. It is not taken from a Cascadeur source.

### Gaps
- No official tutorial, forum post, Reddit thread or video found that shows a walk-to-run or run-to-stop transition in Cascadeur, or says how many keys per step the AI needs.
- I could not watch the official videos, so any steps they show beyond their chapter titles are unknown.

---

## 4. Is AI Inbetweening deterministic? Which settings change its result?

### Takeaway
No official source says whether Inbetweening is deterministic or offers a seed or variations. An interview suggests that generating again can give "many variations", which conflicts with the user's finding that the same poses gave the same motion. Several documented inputs beyond the two end poses change the result: style, tangents, the surrounding interpolation, Fulcrum Motion Cleaning, Update Inbetweening, and the model version. Differences when re-running "the same" inputs are most likely caused by these.

### Cited Findings
- The help and release notes describe no seed, randomness or variation control for Inbetweening or Motion Generation. [OFFICIAL, by absence] — [Cascadeur help: Inbetweening](https://cascadeur.com/help/category/278); [Motion Generation](https://cascadeur.com/help/category/309)
- The interview says you can regenerate any segment and "create many variations of the same animation". The article does not say whether regenerating with identical inputs gives a different result. [SINGLE] — [80.lv interview](https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate). This conflicts with the user's own observation that identical poses gave identical motion.
- Inputs and settings documented to change the output:
  - key poses, timing and number of keys, and style [OFFICIAL] — [help](https://cascadeur.com/help/category/278);
  - tangents and velocities (2025.2) [OFFICIAL] — [2025.2 release notes](https://cascadeur.com/help/category/286);
  - surrounding interpolation (2026.1 fix) [OFFICIAL] — [2026.1 release notes](https://cascadeur.com/help/category/312);
  - styles passed between keys (2026.2) [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319);
  - Fulcrum Motion Cleaning on or off [OFFICIAL] — [help](https://cascadeur.com/help/category/278);
  - retrained models in 2026.2 ("trained on larger datasets") [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319).
- **Update Inbetweening** re-generates AI intervals automatically after edits to poses, keys or timing. [OFFICIAL] — [help](https://cascadeur.com/help/category/278). The installed unbaking script (`ml/editable_animation.py`, `run()`) turns that switch off before it works and restores it afterwards. That shows edits made while it is on would trigger re-generation. [LOCAL] — `C:\Program Files\Cascadeur\resources\scripts\python\ml\editable_animation.py` lines 857-868

### Inferences
- **Likely causes of the 27 cm difference [INFERENCE].** Generating the approved inputs a second time could differ because:
  - the neighbouring interpolation or tangents differed;
  - Update Inbetweening re-ran the interval after a later edit (an AutoPhysics snap, a fulcrum clean or a key nudge);
  - Fulcrum Motion Cleaning was in a different state;
  - the keys were not bit-for-bit identical (pasted poses, AutoPosing settling).
  
  Not shown, but the most economical reading: the model itself is deterministic for identical inputs, which matches the user's result (b).
- **To keep an approved AI result fixed [INFERENCE, from the docs].** Turn it into keys with **Animation Unbaking**, or set the interval to Fixed. Or turn **Update Inbetweening** off (Scene Settings > Inbetweening tab) before any further edits near it.

### Gaps
- No source states whether Inbetweening is deterministic, or exposes a seed or variation count. Not answerable without a controlled test.

---

## 5. Version notes: what changed for AI Inbetweening (and related tools) in 2024.x, 2025.x, 2026.x

### Takeaway
AI Inbetweening arrived in 2025.1. 2025.2 added Style, 120-frame intervals and tangent awareness. 2025.3 made it an interpolation type, set per track, with styles in the Timeline context menu and auto-update. 2026.1 made it respect the surrounding interpolation and added Root Motion. 2026.2, the version in use, retrained the models, made styles pass between keys, renamed Root Motion to Motion Generation, and added Animation Layers (Alpha) and Easing. I found nothing about AI Inbetweening in 2024.x.

### Cited Findings
- **2024.x**: no AI Inbetweening. The 2024.1 previews were about animation editing. AI Inbetweening first appears in 2025.1. [SEVERAL] — [Cascadeur 2025.1 blog](https://cascadeur.com/blog/view/cascadeur-20251-released-faster-animation-workflows-with-ai-inbetweening); [CG Channel, 3 Apr 2025](https://www.cgchannel.com/2025/04/nekki-releases-cascadeur-2025-1-with-ai-based-inbetweening/)
- **2025.1 (April 2025)**: AI Inbetweening introduced, run from an **Inbetweening** button on the Toolbar; the maximum interval was 88 frames. [SEVERAL] — [Cascadeur help](https://cascadeur.com/help/category/278); [Digital Production, 2025.2](https://digitalproduction.com/2025/07/31/cascadeur-2025-2-adds-motion-styles-tangent-editing-and-automatic-fulcrum-detection/)
- **2025.2 (July 2025)**: [OFFICIAL] — [2025.2 release notes](https://cascadeur.com/help/category/286); [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)
  - **Style** option added (Scene Settings > Inbetweening tab);
  - maximum length 120 frames;
  - "Tangents are now taken into consideration";
  - better results on short intervals;
  - Fulcrum Motion Cleaning option for Inbetweening;
  - relative-to-pivot copy works with AutoPosing.
- **2025.3 (Nov 2025)**: [OFFICIAL] — [2025.3 release notes](https://cascadeur.com/help/category/303); [2025.3 blog](https://cascadeur.com/blog/view/cascadeur-2025-3-new-inbetweening-quadrupeds)
  - Inbetweening "rebuilt from the ground up" as an interpolation type, with its button in the Timeline's Interpolation menu;
  - can be set per Animation Track;
  - Style moved to the Timeline context menu (**AI description** list);
  - **Update Inbetweening** (on by default);
  - the old way kept as **Timeline menu > Inbetweening** (Start);
  - "resize animations while retaining keyframes".
- **2026.1 (April 2026)**: [OFFICIAL] — [2026.1 release notes](https://cascadeur.com/help/category/312); [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)
  - "Inbetweening correctly takes into account surrounding interpolation";
  - new **Root Motion** tool (trajectory-based, diffusion model, reference animations);
  - some timeline items moved from the Edit menu to the Timeline menu;
  - a fix for copying in Interval Edit Mode with a moving pivot.
- **2026.2 (August 2026)**: [OFFICIAL] — [2026.2 release notes](https://cascadeur.com/help/category/319); [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages); [CG Channel, 2026.2](https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/) [SNIPPET for CG Channel]
  - Inbetweening and Motion Generation "trained on larger datasets";
  - "Inbetweening now passes styles between keys";
  - Root Motion renamed Motion Generation;
  - **Additive Animation Layers (Alpha)** (Window > Animation Layers);
  - **Easing** button on the Timeline;
  - a fix for a crash when pasting animation from a closed scene;
  - a fix for the Tween Machine action in the top menu;
  - BVH animation import (Commands menu);
  - Python stub files;
  - a simple MCP server (Scripts menu > MCP).
- Patch notes for 2026.2.1 to 2026.2.3 exist but were not read. [OFFICIAL, existence only] — [2026.2 release notes](https://cascadeur.com/help/category/319)
- The 2026.1 blog previews a 2026.3 (more MCP and Python, MetaHuman faces in Alpha, mocap clean-up). Whether it has been released was not checked. [OFFICIAL, teaser] — [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)

### Inferences
- Results generated in 2025.x will not match 2026.2 for the same keys, because of the retrained models and the new style passing between keys. [INFERENCE]
- Several help pages still describe the 2025.3 interface. Menu items may have moved in 2026.1 (Edit to Timeline menu), so check exact menu paths against the running 2026.2. [INFERENCE]

### Gaps
- No detailed 2026.2 notes on how the retrained Inbetweening model behaves at changes of gait.
- The 2026.2.x patch notes were not read.
