# Rigging a Mixamo-skeleton character in Cascadeur 2026.2 and round-tripping animation with Godot 4

How sure each finding is, shown in brackets after it:
- **[Official]**: Cascadeur's own help pages, blog or release notes.
- **[Local]**: a file in the local install (`C:\Program Files\Cascadeur\resources`), read only, nothing run. These show how 2026.2 itself behaves, but they are code, not documentation.
- **[Several]**: more than one independent source.
- **[Single]**: one source, or only a search-engine excerpt of a page I could not fetch in full.
- **[Inference]**: my reasoning from the findings. Not stated anywhere.

The help pages carry no version stamps. Several of them, like the Mixamo page, look older than 2024: they describe FBX/DAE only and leave out the Hinge Logic option. Where a help page and the 2026.2 install disagree, the install wins.

---

## 1. Quick Rigging Tool with a Mixamo skeleton: steps, template, rig mode, AutoPosing, rig objects, what to key

### Takeaway
The documented route has five steps. Turn on Rig mode, open the Quick Rigging Tool and let it fill the joints from a template, click **Add rig elements**, check the elbow and knee directions, then click **Generate rig** (with **Create autoposing** on). The rig is driven by its point controllers and boxes, and those are what an animator keys. The joints are outputs that the rig recomputes. That is why writing to the controls worked and writing to the joints tore the skin.

### Cited Findings

**Official procedure for Mixamo characters**
- The Mixamo help page gives these steps. Export from Mixamo as binary FBX, ASCII FBX or Collada. Import with **File → Import FBX/DAE → Scene** or **Model**. Fold the arms (next point). Build a base rig with the Quick Rigging Tool, then refine it in the regular Rigging Tool. Check the elbow direction controllers. Click **Generate rig**. Finally, add animation with **File → Import Fbx/Dae → Animation**. Animation is imported *after* the rig is built. **[Official]** — [Using Mixamo Rig in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur)
- The page warns: "Mixamo arms start as a straight line … This might lead to incorrect bending in the finalized rig." The fix it gives: switch to **Joint Mode** and select the joints after the elbow. In **Scene Settings → Manipulators**, enable **Fix rotation step** and set **Fix angle** (example value 5). Set the manipulators to **Local Mode** on the Toolbar and bend each arm with the Rotate manipulator. **[Official]** — [Using Mixamo Rig in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur)
- Elbow direction controllers should face backwards. If one faces the wrong way, select the prototype Point Controller in that elbow, open the **Hinge settings** behaviour tab in the Outliner and turn off **Direction controller is right**. **[Official]** — [Using Mixamo Rig in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur); [Hinge Connections](https://cascadeur.com/help/rig/advanced_rigging/limbs/hinge_connections) (that option "flips" the controller and is off by default)
- The joint table on the help page maps Cascadeur names to Mixamo names: pelvis = mixamorig:Hips, stomach = mixamorig:Spine, **chest = mixamorig:Spine2**, neck = Neck, head = Head, clavicle = Shoulder, arm = Arm, forearm = ForeArm, hand = Hand, thigh = UpLeg, calf = Leg, foot = Foot, toe = ToeBase. "If one Cascadeur joint has two or more Mixamo counterparts, rig them all with one prototype set" (see the "Rigging Complex Skeletons" page). **[Official]** — [Using Mixamo Rig in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur)
- **The template shipped with 2026.2 disagrees on the chest.** `Mixamo_Namespace_Template_New.qrigcasc` maps **chest = mixamorig:Spine1** and leaves Spine2 unmapped. The help page says Spine2. **[Local]** — [Mixamo_Namespace_Template_New.qrigcasc](file:///C:/Program%20Files/Cascadeur/resources/autorig_templates/Mixamo_Namespace_Template_New.qrigcasc)

**The Quick Rigging Tool (QRT) itself**
- Steps: click **Rig mode** on the Toolbar, then in the **Rigging tools** panel click **Quick Rigging Tool**. Pick **Humanoid**, which has the tabs Body, Hand Left, Hand Right and Twists. Drag joints onto the points, or onto the **Bones** list: grey means empty, blue means assigned. Then click **Add rig elements**, close the QRT, refine in the Rigging Tool if needed, and click **Generate rig**. "Joints shown in blue are required for a working rig." **[Official]** — [Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool)
- The **Additional Parameters** are:
  - **Align pelvis to thigh**: "Projects the pelvis point onto the line between the thigh points." The page says this helps when the pelvis joint sits lower than the thighs, or too close to the next spine joint; "otherwise, AutoPosing may not work properly."
  - **Create default layers**: on by default. Warning: if joints are already on tracks, this option redistributes them and overwrites that structure.
  - **Close Rigging Tool after creating rig elements**
  - **Replace existing rig elements**
  - **Spline IK** (for the spine)
  - **Hinge Logic**, set separately for **Arms** and **Legs**: Plane, World Axis, Joint Axis or Auto.

  **[Official]** — [Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool)
- Templates: a QRT setup can be exported or imported (the button near the cross sign, then **Export** / **Import**). Put an exported file in `C:\Program Files\Cascadeur\resources\autorig_templates` and the tool "will then recognize the skeleton". **[Official]** — [Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool)
- The 2026.2 install ships these templates: `Mixamo_Namespace_Template_New`, `Mixamo_No_Namespace_Template_New`, `meshy`, `standard`, `UE4_New`, `UE5`, `Metahuman`, `CC3_char`, `Daz3d_Gen8/Gen9`, `Rokoko`, `MoveAI`, `Playerme`, `Cascy`, `Chibi`, `Quadruped`, `Blender_*` and `blender_autorig_pro`. **[Local]** — [autorig_templates folder](file:///C:/Program%20Files/Cascadeur/resources/autorig_templates/)
- What the templates contain:
  - `Mixamo_Namespace_Template_New`: Body, plus Left hand and Right hand. Fingers use joints 1-3 only (for example mixamorig:LeftHandIndex1-3). No Twists section and no Settings block.
  - `Mixamo_No_Namespace_Template_New`: the same body mapping without the `mixamorig:` prefix (Hips, Spine, Spine1 …), and **no fingers**.
  - `meshy`: for Meshy's *own* auto-rig names (Hips, Spine01, Spine02, neck, Head …), not Mixamo names. It does have a Settings block: `"Is align pelvis": true, "Is create layers": true`.

  None of the templates map the Mixamo end bones (HeadTop_End, the finger-4 bones, Toe_End). **[Local]** — [autorig_templates](file:///C:/Program%20Files/Cascadeur/resources/autorig_templates/)
- How **Hinge Logic = Auto** works in the 2026.2 code. If a limb is bent, it uses **Plane**: the bend plane from the joint positions. If the limb is "near straight", it falls back to **Joint Axis** or **World Axis**. The tolerance comment says `0.999 = 2.5 degrees`. If the user forces Plane on a perfectly straight limb, the code warns "Hing[e] will be 'World'/'Joint' instead of 'Plane' because one or more limbs are completely straight." **[Local]** — [prototypes/rigs/qrt/_qrt.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/rigs/qrt/_qrt.py)

**Rig mode on and off**
- To enter: click **Rig mode** on the Toolbar. To leave: click it again, or click **Generate rig**. "If the character already has a rig, closing Rig Mode will re-generate this rig." **[Official]** — [Rig Mode](https://cascadeur.com/help/rig/rig_mode)
- Entering Rig mode deletes an existing rig and replaces it with Prototype objects. The character is reset to its default pose ("usually the T-pose"). While Rig mode is on, the **Rig Info** object is removed and an **Animation Info** object takes its place. **[Single: search excerpt of the Rig Info / Rig Mode help pages]** — [Rig Info](https://cascadeur.com/help/rig/rig_structure/rig_elements/rig_info)
- The 2026.2 code matches this. `rig_mode/on.py` has an `ensure_tpose` step. `rig_mode/off.py` builds the rig, then **writes every joint's local position, rotation and scale on every frame** (`for i in range(dv.get_animation_size())`). It runs the update frame by frame, then warns "Local position/rotation/scale of X has changed after rig generation in frame i" for any joint that moved. **[Local]** — [rig_mode/off.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/off.py), [rig_mode/on.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/on.py)

**AutoPosing**
- What it does: AutoPosing "predicts the pose that you want to make" from how you move a few controllers. It "requires the standard Cascadeur rig". The QRT creates the AutoPosing controllers, and you can turn on **Create autoposing** before clicking **Generate rig**. To use it, select the whole character and click **Enable AutoPosing tool** on the Toolbar. **[Official]** — [AutoPosing](https://cascadeur.com/help/autoposing)
- How its controllers behave:
  - Main controllers turn blue when active. Inactive ones (green) follow the active ones. Ankles are always active.
  - **Shift+Z** is "AutoPosing: Switch lock". **R** fixes or unfixes a controller. Don't fix elbows or knees.
  - **AutoPosing: Additional points** and **AutoPosing: Update** are Toolbar buttons.
  - AutoPosing's direction controllers are separate from the regular rig's Direction Controllers.

  **[Official]** — [AutoPosing](https://cascadeur.com/help/autoposing)
- Rig requirements: a hand-built rig must match the standard rig (five spine elements, four per arm, four per leg, Additional Points for the heels) and have the **Auto posing info** parameters set on each element. Those parameters are hidden until you turn on **Show hidden behaviors**. Only the Body slots are strictly required. Fingers and twists are recommended. **[Official]** — [AutoPosing](https://cascadeur.com/help/autoposing)
- In the 2026.2 code, rig-mode-off reads the Rigging Tool's `is_create_autoposing` flag and then calls `AutoPosingTool.add`. It only runs "AutoPosing update" automatically when the setting `RiggingTool/Update autoposing` is on **and the scene is exactly one frame long** (`get_animation_size() == 1`). Each rig element's AutoPosing info stores names for its `main_point`, `additional_point`, `direction_point`, `self_point` and `box`. **[Local]** — [rig_mode/off.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/off.py), [prototypes/qrt_prototypes/struct.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/qrt_prototypes/struct.py), [main_actions/proxy_factories.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/prototypes/main_actions/proxy_factories.py)

**The rig's objects**
- **Point controllers**: "Usually, a joint or a rigid body is associated with three point controllers":
  - the **Main Point Controller** at the start of the joint;
  - the **Main Direction Point Controller** where the joint meets its child (or at its end), which controls "the direction the joint is facing";
  - the **Additional Point Controller**, usually to one side, which adjusts the joint's rotation.

  Each point has an **Ik/fk behavior** setting (IK, FK or "From timeline"; the default is IK), plus Position, Twist and Swing. **[Official]** — [Point Controllers](https://cascadeur.com/help/point_controllers)
- **Hinges**: elbows, knees and toes are "Hinge Connections" that confine rotation to one plane. The two elements' Additional Points sit in the same place (**Union to hinge**). A Direction Controller is generated automatically only when the hinge is orthogonal to the edge from the Main point to the Main Direction point. **Ortho hinge** and **Straighten to hinge** fix placement. "Currently, you can only create two Hinge Connections in a row." **[Official]** — [Hinge Connections](https://cascadeur.com/help/rig/advanced_rigging/limbs/hinge_connections)
- **Box Controllers** animate parts "not affected by physics": fingers, hair, cloth and "importantly, twist bones". The QRT puts Box Controllers on twist bones. **[Official]** — [Kinematics in Cascadeur](https://cascadeur.com/help/kinematics_in_cascadeur) (search excerpt); [Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool)
- **Fulcrum groups**: points joined into a fulcrum group "behave like a single point". **[Single: search excerpt]** — [Rigging Tools](https://cascadeur.com/help/rig/rig_mode/rigging_tools)

**What to key**
- "The main rig elements used for working with characters are Point Controllers." IK and FK work on the same pose without switching. An IK keyframe fixes positions in global coordinates. An FK keyframe uses coordinates local to the parent. If you will use Inbetweening, put hand-animated parts on FK (on their own Animation Tracks). **[Official]** — [Kinematics in Cascadeur](https://cascadeur.com/help/kinematics_in_cascadeur)

### Inferences
- **Keys on controls versus joints.** The generated rig computes joint transforms from point controllers and boxes every update. A pose should therefore be written to the controllers (objects with Point or BoxView behaviour), as found. Values written directly to joints conflict with the rig's own solution and get overwritten, which shows up as tearing. This matches the official advice to animate Point Controllers. I found no official page that says "never key joints".
- **Why every frame becomes a key after rig mode off.** `rig_mode/off.py` writes each joint's local transform on every frame of the scene. The practical answer:
  1. Rig in a **one-frame scene** before any animation is imported. This is also the only case where the auto "Update autoposing" step runs.
  2. Then import the animation, as the Mixamo page says (File → Import → Animation after Generate rig).

  Alternatively, delete the extra keys afterwards.
- **The asynchronous rig build (6-33 s).** I found no documentation. The code shows rig-mode-off runs a full generate plus a per-frame update loop, so it takes longer the longer the scene is. That fits rigging in a short scene. A script should wait for the Rig Info / AutoPosing objects to exist before its next step, not use a fixed sleep.
- **"Main hinge point projection is equal to hinge additional point position".** I found no public text for this error. It is consistent with the Hinge Connections rule that the Additional Point must sit off the limb line. At metre scale, a forearm offset is a few hundredths of a unit, under a 0.1-unit tolerance. At centimetre scale (×100) the same offset is several units. Cascadeur's native unit is the centimetre (section 2). So importing at ×100 is the right fix, not a workaround.
- **Template choice for "mixamorig_" names.** The bundled Namespace template with `mixamorig:` renamed to `mixamorig_` is the right base: it keeps the finger mappings, which the No_Namespace template lacks. The `meshy` template does not fit, because it expects Meshy's own bone names, not Mixamo names.
  - **Decide the chest consciously.** The template says Spine1 and the help page says Spine2. Per "Rigging Complex Skeletons", the other spine joint can share the chest prototype set.
  - **Turn on "Align pelvis to thigh".** The Mixamo templates have no Settings block, so it is off unless you set it. The `meshy` template turns it on, and the QRT page warns that AutoPosing may misbehave without it.
- **The arm fold step may be less needed in 2026.2.** If Hinge Logic is left on Auto, a perfectly straight Mixamo arm falls back to Joint or World axis. Folding the arms a few degrees (the official step) makes Auto pick the Plane logic, which comes from the actual bend.

### Gaps
- No official 2024-2026 page or video walks through the QRT for Mixamo with the current options (Hinge Logic, Create autoposing). The Mixamo help page predates them. I did not reach the YouTube tutorials ("Mixamo to Cascadeur", "Quick rigging").
- No documentation explains what happens to unmapped Mixamo joints (Spine2 or Spine1, the end bones) after Generate rig, or whether they should get Box Controllers.
- I found no official list of which object types are safe to key from Python (Point and BoxView versus fulcrum, self points or direction points).
- I found no public source for the "Main hinge point projection …" error or its 0.1 tolerance.

---

## 2. Importing Mixamo FBX versus glTF: scale, frame rate, import options, effect on an existing scene, known issues

### Takeaway
Cascadeur works in centimetres. A glTF in metres must come in at ×100, and Cascadeur's own bundled Meshy bridge imports GLB with `scale_factor = 100.0`. FBX carries its own units, so a Mixamo FBX normally needs no factor. Model and Scene presets add new objects. The Animation presets apply data onto the existing skeleton by joint name and hierarchy.

### Cited Findings
- **FBX import** is at **File → Import → Fbx/Dae**. The presets are:
  - **Add model**
  - **Add model to selected**
  - **Animation** (onto the existing skeleton)
  - **Animation to selected frames**
  - **Animation to selected objects**
  - **Model**
  - **Scene**

  **[Official]** — [Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)
- **Import mode**: "Update" applies data to existing objects; "Add new" creates new objects. The other options:
  - **Import to selected joints** and **Import to selected interval**.
  - **Include**: Animation, Meshes and "Blenshapes" (spelled that way on the page).
  - **Settings**, with defaults: **Fbx up axis** Y; **Adjust axis system on import** Root (Off, Root or Deep; Deep ignores the root and uses the next object); **Triangulate on import** off; **Skip take time** off; **Fbx compatibility version** 2020; **Change start frame** off (import starts at frame 0); **Open first take** off (you choose a take); **Leave dialog open** off.

  **[Official]** — [Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)
- Known import problems listed by the page:
  - **Incorrect scale.** Check that the Root object's Local Scale is 1. "Cascadeur uses one unit per centimeter, while Blender uses one unit per meter."
  - **Animation import errors.** The hierarchy, joint naming, proportions and root object names must match; otherwise use the Retargeting tool.

  **[Official]** — [Import FBX/DAE](https://cascadeur.com/help/import_fbxdae)
- **glTF import** is at **File → Import → Import Glb/Gltf/Vrm(a)**. It has the same presets plus **Custom**, the **Import to selected joints/interval** options, and **Include: Animation / Objects**. The page lists no scale or fps settings. **[Official]** — [Import GLB/GLTF](https://cascadeur.com/help/category/282)
- "A model that is 1 meter in Blender will have a scale of 100 when imported into Cascadeur." **[Single: search excerpt of the Import GLB page]** — [Import GLB/GLTF](https://cascadeur.com/help/category/282)
- Cascadeur's bundled Meshy bridge (2026.2) imports GLB with `csc.glb.ImportOptions()` set to `include_animation = True`, `include_objects = True`, `throw_exception = True` and **`scale_factor = 100.0`**. **[Local]** — [scripts/meshy/meshy_cascadeur_bridge.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/meshy/meshy_cascadeur_bridge.py)
- The Python glTF import options in 2026.2 (`csc.glb.ImportOptions`) are:
  - from the common options: `fps`, `scale_factor`, `include_animation`, `for_selected_interval`, `for_selected_objects`, `throw_exception`;
  - import-only: `include_objects`, `is_update_mode`, `adjust_meshes_rotations`, `ignore_mesh_transform`, `move_meshes_to_root`.

  **[Local]** — [stubs/csc/glb.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/glb.pyi)
- The Python FBX loader has `import_scene(file, num_take=-1, is_set_offset=True)`, `import_model`, `import_animation(file, num_take)`, `import_animation_to_selected_objects`, `import_animation_to_selected_frames`, `add_model`, `add_model_to_selected` and `get_takes(file)`. It also has `FbxSettings` with `mode` (Binary/Ascii), `up_axis` (X/Y/Z), `bake_animation` and `apply_euler_filter`. **[Local]** — [stubs/csc/fbx.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/fbx.pyi)
- On FBX import, each joint gets an `FbxExport` behaviour. Its `rotation_order` and `use_namespace` are set from the file (`use_namespace = not ignore_namespace`). **[Local]** — [fbx_import/actions.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/fbx_import/actions.py)
- General advice from the engine pages: Blender and Unity use metres, Cascadeur, Maya and Unreal use centimetres. Import the character into the target engine and export it from there *before* animating in Cascadeur, for compatibility. **[Single: search excerpt]** — [Export to Unreal Engine](https://cascadeur.com/help/export_to_unreal_engine)
- Mixamo export formats accepted per the Mixamo page: binary FBX, ASCII FBX or Collada. glTF is not mentioned. **[Official]** — [Using Mixamo Rig in Cascadeur](https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur)

### Inferences
- **The current pipeline (Godot GLB → Cascadeur at ×100) matches Cascadeur's own Meshy bridge,** and it follows the engine-first advice: export the character from the engine you will animate for. It is the best-supported way to get a Godot character in.
- **Name prefixes.** The help page and the Namespace template both write `mixamorig:` with a colon. FBX import treats the prefix as a namespace (`use_namespace`). Godot's glTF export renames `:` to `_`, so the GLB arrives as `mixamorig_Hips` with no namespace. That is why the template had to be renamed.
- **Frame rate.** Pass `fps = 30` in the import options so imported keys land on whole Cascadeur frames, and keep the scene at 30. Godot's glTF importer bakes at its own import FPS setting (30 by default, from prior knowledge, not checked this session).
- **Importing an animation onto a rigged character.** Use the **Animation** preset (or `import_animation`) onto the existing skeleton. Joint names and hierarchy must match exactly, including the extra Godot "Root" bone. If it is missing, use the Retargeting tool.

### Gaps
- No official page states the glTF import defaults (default `scale_factor`, default `fps`), or whether the dialog shows a scale field.
- No official page says what "Update" mode does to existing keys (overwrite or merge).
- I found no forum or Reddit report about importing Godot-exported GLBs into Cascadeur.

---

## 3. Exporting to a game engine: FBX versus glTF/GLB options, joints only, fps, frame range, engine guidance

### Takeaway
Both exporters have the same four presets: Animation, Model, Scene and Scene-from-selected. **Animation** exports joint animation without meshes or auxiliary objects, so it is the "original skeleton only, no rig objects" choice. FBX adds Bake animation, Euler filter, up axis, units and version. glTF in Python adds `scale_factor` (0.01 back to metres), `fps` and interval or selection limits. There is no Godot-specific official guidance; the general rule is to bring the character in from the engine first.

### Cited Findings
- **FBX export** is at **File → Export → Fbx/Dae** (**Shift+F8**). Presets:
  - **Animation**: "animation only, no models or auxiliary objects";
  - **Model**: meshes only;
  - **Scene**;
  - **Scene - selected objects**.

  **[Official]** — [Export FBX/DAE](https://cascadeur.com/help/getting_started/export_fbxdae)
- FBX export options, with defaults:
  - **EXPORT**: **Export selected intervals** (off) and **Export selected objects** (off).
  - **INCLUDE**: **Animations** (on) and **Meshes** (on).
  - **Settings**:
    - **Type Fbx ascii**: Binary by default.
    - **Apply euler filter on export**: on. Turn it off only if rotation problems appear.
    - **Bake animation**: on. "Converts every frame to a keyframe."
    - **Fbx up axis**: Y by default, or Z.
    - **Fbx uint**: units. Leave it unless fixing scale.
    - **Fbx compatibility version**.
    - **Leave dialog open**.

  **[Official]** — [Export FBX/DAE](https://cascadeur.com/help/getting_started/export_fbxdae)
- Per-joint export settings are at **Object Properties → FBX Export** tab. **Is exported** must be on for a root object, or its hierarchy is not exported. Animation types can be switched off per joint. **Use namespaces** prevents duplicate-name errors. Listed problems:
  - "Multiple root bones": delete the extra roots in Joint Mode.
  - Wrong scale: fix it in the target software.

  **[Official]** — [Export FBX/DAE](https://cascadeur.com/help/getting_started/export_fbxdae)
- The exact per-joint export flag names in 2026.2 code are `Export Translate Animation` and `Export Rotate Animation`. **[Local]** — [custom_export/export_inplace_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/commands/custom_export/export_inplace_animation.py). The File menu's **Fix Scene** adds "Is exported, Export translate animation, Export rotate animation, Export scale animation and Use namespace" to objects. **[Single: search excerpt]** — [File menu](https://cascadeur.com/help/file_menu)
- **glTF export** is at **File → Export → Export Glb/Gltf**. It has the same presets (Animation, Model, Scene, Scene from selected objects), **Export selected intervals** and **Export selected objects** (both off by default) and **Include: Animations** (on). The page documents no scale, fps or joints-only option. **[Official]** — [Export GLB/GLTF](https://cascadeur.com/help/category/283)
- The Python glTF export options in 2026.2 (`csc.glb.ExportOptions`) are:
  - from the common options: `fps`, `scale_factor`, `include_animation`, `for_selected_interval`, `for_selected_objects`, `throw_exception`;
  - export-only: `remove_empty_nodes`, `weights_per_vertex_limit`, `normalize_weights`, `minimize_skins_count`, `add_stub_material_if_need`, `call_process_skinned_mesh`, `set_parents_for_meshes`, `unset_parents_of_meshes`, `translate/rotate/scale_meshes_primitive_attributes`.

  The call is `csc.glb.process_export(scene, path, options)`. **[Local]** — [stubs/csc/glb.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/glb.pyi)
- The Python FBX export calls are `export_joints` (the helper uses it for the Animation filter), `export_joints_selected`, `export_joints_selected_frames`, `export_joints_selected_objects`, `export_all_objects`, `export_model`, `export_scene_selected*` and `set_settings(FbxSettings)`. **[Local]** — [stubs/csc/fbx.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/fbx.pyi), [pycsc/general/fbx.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/pycsc/general/fbx.py)
- 2026.2 ships a **Custom Export → Export in-place animation** command. It exports the selected joints over the selected frame interval to FBX, after resetting the root joint's position (or position and rotation) to the first frame. To do this it turns off the root's `Export Translate Animation` (and `Export Rotate Animation`) and disables its Root Constraint. **[Local]** — [custom_export/export_inplace_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/commands/custom_export/export_inplace_animation.py)
- **Engine pages:**
  - Unreal: start from `UE4_SK_Mannequin.casc` for the Epic skeleton. Unreal's full rigs have extra joints, so bake them ("Bake Actor Animation: Bake All").
  - Unity: choose **Humanoid** or **Generic** under Rig → Animation Type. For clips, enable **Preserve Hierarchy**.

  There is no Godot page. **[Official]** — [Export to Unreal Engine](https://cascadeur.com/help/export_to_unreal_engine) (search excerpt); [Export to Unity](https://cascadeur.com/help/getting_started/export_fbxdae/export_to_unity)
- For Blender round trips, Cascadeur recommends Apply Scalings = **FBX Units Scale**, "useful only if you want to export the animation back to Blender and retain the length of the end bones." **[Single: search excerpt]** — [Import from Blender](https://cascadeur.com/help/import_from_blender)
- On the Godot side, glTF is Godot's recommended 3D format, and imported clips land in an AnimationPlayer. **[Single: search summary of Godot docs]** — [Godot glTF exporter article](https://godotengine.org/article/introducing-the-godot-gltf-2-0-scene-exporter/)

### Inferences
- **Recommended GLB export for Godot:**
  - `csc.glb.ExportOptions` with `scale_factor = 0.01` (the inverse of the ×100 import) and `fps = 30`;
  - `include_animation = True`;
  - `for_selected_interval = True` with the clip's frames selected, to set the frame range;
  - `for_selected_objects = True` with only the original joints selected (or the UI **Animation** preset), so no rig objects, Rig Info or controllers are exported.

  This is what already works in Godot.
- **Use an animation-only export.** It avoids re-exporting the mesh at a slightly different bind, and Godot can apply the clip to the existing skeleton by bone path, as long as the names (`mixamorig_*`, `Root`) come back unchanged.
- **30 versus 60 fps.** No official guidance. Export at the scene's fps, and keep Cascadeur scene, export and Godot import at the same rate. With "Bake animation" (FBX) or the glTF exporter, every frame is written, so 60 fps doubles the data for no visual gain if the clip was authored at 30.
- **Every frame keyed is normal.** FBX "Bake animation" (on by default) keys every frame. Engines expect baked curves.

### Gaps
- No official page says whether the glTF exporter honours the per-joint FBX Export flags ("Is exported", "Export Translate Animation"). I could not confirm whether it bakes every frame, which unit glTF export uses when `scale_factor` is not set, or whether the GLB **Animation** preset drops meshes.
- I found no official or community Cascadeur-to-Godot guide, and no Godot forum or Reddit thread specific to Cascadeur.
- There is no official statement on 30 versus 60 fps for game export.

---

## 4. Root motion: root bone versus hips travel, and how to keep or create root motion

### Takeaway
In Cascadeur the root joint is not part of the rig: if you move the rig, the root stays put. So by default all travel ends up in the hips, which is what was seen. The documented way to get root motion is the **Root Constraint**, set up in Rig mode. It binds the root joint to the pelvis rigid body, and the root then follows the pelvis on the ground plane (optionally its height and rotation). The **"Root Motion"** AI tool added in 2026.1, renamed **Motion Generation** in 2026.2, is a motion generator, not a root-motion extractor.

### Cited Findings
- "Root joints are not linked to the rig. If you move the rig, the root stays where it is." Use Root Constraint "to bind the root to one of the other Joints". Setup: switch to **Rig Mode**, select the root joint, then select the Prototype Rigid Body of the joint to follow, "usually" the pelvis rigid body (the page's example selects the root joint and `RigElement_pelvis`). The rest of the page could not be read (the fetch returned encoded content). **[Official, partly read]** — [Root Constraint](https://cascadeur.com/help/tools/animation_tools/root_constraint)
- Root Constraint options (search excerpts): following the Y axis ("the root joint would copy the Y coordinate of the joint it's constrained to") and following rotation, each on or off. **[Single: search excerpt]** — [Root Constraint](https://cascadeur.com/help/tools/animation_tools/root_constraint)
- The 2026.2 Root Constraint part defines these settings: `Constraint active`, `Follow on Y axis`, `Follow Rotation`, `Follow Rotation Off if Root is active`, `Lower_Limit` / `Upper_Limit` (with `_Apply`), `Root_Position_Offset`, `Offset_Rotation`, `Zero Armature`, `Pelvis_Proj_Position` and `Pelvis_Rot_Proj`. The names suggest the pelvis is projected onto the ground for the root. **[Local]** — [parts/final_rig/constraints/root_constraint.partscasc](file:///C:/Program%20Files/Cascadeur/resources/scripts/parts/final_rig/constraints/root_constraint.partscasc)
- An older forum answer (2020) says that a plain export leaves the "root motion" bone at (0,0,0), and that you can animate it directly in Cascadeur. A user feature request complains that the root motion constraint "always lands the root bone to the ground" and that its default axis does not suit other engines. Cascadeur listed "Root motion customization" as planned. **[Single: search excerpts, old, the thread page refused fetching (403)]** — [Root motion question (forum)](https://cascadeur.com/forum/tips/678-root-motion-question)
- The 2026.1 **Root Motion** tool is a generative tool that "creates animation from a character's trajectory". You make a draft with at least a start and an end keyframe and click **Run Root Motion** on the Toolbar. The blog calls it "a new AI-assisted approach to motion style transfer". **[Official]** — [2026.1 release notes](https://cascadeur.com/help/category/312); [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)
- In 2026.2 that tool is "now called Motion Generation, formerly called Root Motion", with a model trained on larger datasets. **[Official]** — [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)
- The bundled **Export in-place animation** command does the opposite of root motion. It zeroes the root's translation, or translation and rotation, and switches off the root's Root Constraint before export. **[Local]** — [export_inplace_animation.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/commands/custom_export/export_inplace_animation.py)
- On the Godot side:
  - `AnimationMixer.root_motion_track` is "the path to the Animation track used for root motion". A bone must be named. For position, rotation and scale tracks "the transformation will be canceled visually, and the animation will appear to stay in place".
  - `get_root_motion_position()` returns zero unless the track is a `TYPE_POSITION_3D` track, and `get_root_motion_rotation()` returns identity unless it is a `TYPE_ROTATION_3D` track.

  **[Official, Godot]** — [AnimationMixer](https://docs.godotengine.org/en/stable/classes/class_animationmixer.html)
- In Godot's retargeting, **Remove Tracks → Unimportant Positions** keeps position tracks only for the profile's `root_bone` and `scale_base_bone`. With SkeletonProfileHumanoid these are "Root" and "Hips". **Normalize Position Tracks** divides positions by the Hips height (`motion_scale`). **[Official, Godot]** — [Retargeting 3D skeletons](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html)

### Inferences
There are two workable routes for player_v4, whose "Root" bone sits above `mixamorig_Hips`.

**(a) In Cascadeur.**
1. Keep the Godot "Root" joint in the imported skeleton.
2. Make sure it is outside the rig (the QRT template does not map it).
3. In Rig mode, add a Root Constraint from Root to the pelvis rigid body, with **Follow on Y axis** off (Root stays on the floor) and **Follow Rotation** on or off depending on whether the game wants turning in the root.
4. Generate the rig and export the joints. The Root track then carries the ground-plane travel, and the hips are relative to it.

Godot's `root_motion_track` can point straight at that Root bone, and since it needs real position (and rotation) tracks, check that the GLB contains them. This route is untested here: the Root Constraint page could not be read in full, and the "lands the root to the ground" complaint means the root's height is fixed.

**(b) Outside Cascadeur.** Export with travel in the hips, as now. Then move the hips' horizontal travel (and yaw, if wanted) onto the Root track in a Godot import or bake step, so the result is identical to the game's other clips. This keeps Cascadeur's rig untouched and is fully deterministic.

**Leave the Motion Generation (Root Motion) tool out of this question.** Despite its 2026.1 name, it generates motion from a trajectory and does not set up game root motion.

### Gaps
- I could not read the full official Root Constraint page: the option names in the UI, whether it must be set before Generate rig, and how it interacts with AutoPosing.
- No official source says whether the Root Constraint's root track is written by the glTF exporter (as opposed to FBX).
- I found no current (2024-2026) official guidance on game root motion export. The forum material is from about 2020.

---

## 5. Cascadeur 2026.2 specifics and version changes 2024-2026 for rigging and export

### Takeaway
2026.2 came out in early August 2026. Its additions: animation layers (alpha), easing, BVH import, AutoPosing hands and feet that conform to scene geometry, faster Rigging Tools, PySide/QML UI, Python stub files, and the AI tool renamed from Root Motion to Motion Generation. 2026.1 (April 2026) brought the Filament renderer, a rebuilt UE Live Link, the AI Root Motion tool and better quadruped AutoPosing. No release note found mentions changes to the QRT, Mixamo templates or glTF/FBX export.

### Cited Findings
- **2026.2:**
  - Animation layers (Alpha), easing controls for interpolation, Chinese, Japanese and Korean interface.
  - BVH animation import, multiple materials on one mesh, camera exposure controls.
  - "Improved Rigging Tools performance".
  - AutoPosing: hands and feet conform to surrounding geometry; quadruped AutoPosing improved.
  - PySide/QML custom UI and Python stub files.
  - Root Motion renamed Motion Generation.

  **[Official + Several]** — [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages); [CG Channel, 6 Aug 2026](https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/); [Digital Production, 3 Aug 2026](https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/)
- **The MCP server: sources conflict.** A search summary of the 2026.2 coverage says it "adds a simple MCP server, accessible through an MCP section in the Scripts menu". The fetched official 2026.2 blog places MCP in a 2026.3 teaser instead. **[Conflicting]** — [Digital Production](https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/) versus [2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)
- **2026.1:**
  - Filament renderer.
  - Unreal Engine Live Link rebuilt (a separate download; a paid feature in Indie, Pro and Teams).
  - AI **Root Motion** tool.
  - Better quadruped AutoPosing.

  **[Official]** — [2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link); [2026.1 release notes](https://cascadeur.com/help/category/312); [Digital Production 2026.1](https://digitalproduction.com/2026/04/09/cascadeur-2026-1-adds-unreal-live-link-filament-rendering-and-ai-root-motion/)
- **2025.2** brought "Massive AI Inbetweening & Workflow Upgrades". I did not open the page for rigging or export details. **[Single: title only]** — [2025.2 blog](https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades)
- **What the 2026.2 install itself contains:**
  - 19 QRT templates, including **two Mixamo templates** (Namespace with fingers, No_Namespace body only) and a **`meshy`** template for Meshy's own skeleton.
  - A **Meshy bridge** script (local HTTP server on port 5333 that imports Meshy GLBs at ×100).
  - The **Custom Export → Export in-place animation** command.
  - **Export to Roblox** and **Import BVH animation** commands.
  - `csc.glb` import and export option classes.

  **[Local]** — [resources/autorig_templates](file:///C:/Program%20Files/Cascadeur/resources/autorig_templates/), [scripts/python/commands](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/commands/), [scripts/meshy](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/meshy/meshy_cascadeur_bridge.py), [stubs/csc/glb.pyi](file:///C:/Program%20Files/Cascadeur/resources/scripts/stubs/csc/glb.pyi)
- The current QRT page documents the **Hinge Logic** (Arms/Legs: Plane, World Axis, Joint Axis, Auto), **Spline IK** and **Align pelvis to thigh** options. The older Mixamo page does not use them. The rig code has a `use_new_generator` switch (a "new" rig generator alongside the old one). **[Official]** — [Quick Rigging Tool](https://cascadeur.com/help/rig/rig_mode/quick_rigging_tool); **[Local]** — [rig_mode/off.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/rig_mode/off.py)
- glTF/GLB import ("Import Glb/Gltf/Vrm(a)") and export ("Export Glb/Gltf") have their own help pages alongside FBX/DAE and USD. **[Official]** — [Import GLB/GLTF](https://cascadeur.com/help/category/282); [Export GLB/GLTF](https://cascadeur.com/help/category/283)

### Inferences
- **The `meshy` template and Meshy bridge are recent.** Neither is in the Mixamo help page. They probably arrived with the 2026.x Meshy integration; I found no release note dating them. Because player_v4 was re-rigged onto Mixamo names, the `meshy` template does not apply. The bridge's ×100 import setting does.
- **Treat the "Rig additional" and "Rig info" names in the brief as Rigging Tool terms,** not 2026.2 features: Rig Info is a long-standing object type, and "additional" points are standard rig elements. I found no release note introducing them in 2024-2026.

### Gaps
- I did not read the full official release notes for 2024.1-2025.3. In the 2026.1/2026.2 summaries I found nothing about changes to the QRT, Mixamo templates, glTF export options or root motion export, but the full notes could list smaller items.
- I did not establish when the Hinge Logic option, the `meshy` template or the No_Namespace Mixamo template were added.
- The MCP server version (2026.2 or 2026.3) is unresolved from public sources. The user's own notes say "2026.2+".
