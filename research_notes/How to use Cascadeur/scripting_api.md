# Cascadeur Python scripting API and MCP script server (2026.2.3, Windows): what can be done by script, and how to wait for the slow steps

How sure each finding is, shown in brackets after it:
- **[official]**: Nekki's web docs or blog.
- **[local]**: read in the installed files under `C:\Program Files\Cascadeur\resources\scripts` (stubs, bundled scripts).
- **[local log]**: read in `%LOCALAPPDATA%\Nekki Limited\Cascadeur\logs\cascadeur_log.log` on this PC.
- **[binary strings]**: strings found in the installed DLLs and exe. They show that a name exists, not that a call with it works.
- **[single source]** / **[several sources]**: third-party sources.
- **[inference]**: my reasoning, not tested.

Nothing was run in Cascadeur and nothing was sent to its server. The installed build is **2026.2.3** (log line "Program version: 2026.2.3 6f839ab…"), running on an NVIDIA GeForce 840M, driver 32.0.15.8180 / 581.80, with an OpenGL 4.1 context. Source: [local log](file:///C:/Users/yasin/AppData/Local/Nekki%20Limited/Cascadeur/logs/cascadeur_log.log).

## Q1. Where the API is documented, how the `csc` module is laid out, and what the MCP script server is

### Takeaway
- **Docs:** the official reference is https://cascadeur.com/python-api/ (Sphinx, generated from the same docstrings as the local stubs), plus two help pages. The most complete reference on this PC is the stub folder `resources\scripts\stubs\csc\*.pyi` (new in 2026.2) together with Nekki's own bundled scripts.
- **What the server is:** the 2026.2.3 install ships an in-app MCP/HTTP script runner, `scripts/mcp/script_server/server.py`, VERSION "0.3.1".
  - It has one tool, `run_script`, and runs code on the next `scene_idle` event.
  - It is not covered in the 2026.2 release post.
  - The 2026.3 release post advertises it officially: "Connect external AI assistants such as Claude Code to Cascadeur through MCP".

### Cited Findings
**Official docs and the `csc` layout**
- The Python API reference is at https://cascadeur.com/python-api/. Its index lists:
  - `csc` (Guid, Version, SystemVariables …), `csc.math`, `csc.physics`, `csc.tools`, `csc.view`, `csc.app`, `csc.layers`, `csc.model`, `csc.domain`, `csc.update`, `csc.fbx`, `csc.rig`, `csc.parts`, `csc.external`.
  - The index page never mentions MCP or a script server. [official] — [Cascadeur python api documentation](https://cascadeur.com/python-api/)
- The help page "Python Scripting in Cascadeur" says:
  - "Cascadeur uses Python 3.8".
  - A command file has a name function and `run(scene)`. Edited scripts need the **Reload scripts** command.
  - Every change goes into the command history and can be undone.
  - Sample scripts are in `<Cascadeur>\resources\scripts\python\samples`. [official] — [Python Scripting in Cascadeur](https://cascadeur.com/help/category/184)
- **Conflict on the Python version:** the 2026.2.3 install ships `python311.dll` / `python311.zip`, so the "Python 3.8" line in the help is out of date. [local] — `C:\Program Files\Cascadeur\` folder listing
- The help page "Cascadeur Python API" says:
  - "there are a number of modify methods"; they differ in "whether they do or don't allow you to access the session and scene_updater".
  - "Modify methods also save the scene history (the same one used by Undo and Redo functions)".
  - Without scene_updater access, `generate_update` is called after your function. With access, you call it yourself, after any change to the topology.
  - "If scene_updater is in invalid state, the program will crash".
  - Coverage is "somewhat uneven… focus mainly on rig generation and rigging tool implementation". [official] — [Cascadeur Python API help](https://cascadeur.com/help/category/215)
- The 2026.2 release post says "New Python Stub files also provide IntelliSense support" and "Developers can now create custom interface elements using PySide/QML". It does not mention MCP. [official] — [Cascadeur 2026.2 blog](https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages)
- The 2026.3 release post (the newest release on the blog) has a section "MCP AND PYTHON API UPDATES":
  - "Connect external AI assistants such as Claude Code to Cascadeur through MCP (Model Context Protocol)."
  - "Use natural-language instructions to create or edit animation, then refine the result with Cascadeur's tools."
  - It also adds "AI Cloud tools" that use credits and are in a test phase.
  - It gives no list of new scriptable functions. [official] — [Cascadeur 2026.3 blog](https://cascadeur.com/blog/view/cascadeur-2026-3-mcp-facial-animation-creature-animation)
- **The stub modules in 2026.2.3 and their sizes in lines** [local] — `resources\scripts\stubs\csc\`:
  - `__init__`
  - `additive_layers`
  - `app` (+`topology_controller`)
  - `domain` (+`assets`)
  - `external`, `fbx`, `glb`
  - `layers` (+`index`, `layer`)
  - `math`, `model` (1286), `parts`, `physics`, `rig`, `sf3`
  - `tools` (+`attractor`, `auto_interpolation`, `auto_posing`, `ballistic_trajectory`, `inbetweening`, `mirror`, `selection`)
  - `update` (1187)
  - `view` (+`camera_utils`)
- `stubs/csc/tools/inbetweening.pyi`, `auto_interpolation.pyi`, `auto_posing.pyi` and `ballistic_trajectory.pyi` are empty: `__all__ = list()`. [local] — `stubs/csc/tools/inbetweening.pyi`
- **A higher-level wrapper, `pycsc`, is bundled** (`resources\scripts\python\pycsc`).
  - `pycsc.wrap(scene)` gives a `DomainScene` with helpers such as `select_frame_range`, `get_behaviours` and `edit(...)`.
  - Nekki's rigging code uses it. [local] — `python/pycsc/datatypes/domain/scenes.py`
- **What `server.py` (VERSION "0.3.1") does** [local] — [server.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/mcp/script_server/server.py):
  - **Address:** HOST "127.0.0.1", PORT 8765, a `ThreadingHTTPServer` in a daemon thread. No authentication.
  - **Endpoints:** `GET /health` returns ok, version, idle_subscription, message_subscription and queued. `POST /run` takes `{"code"}`. `POST /mcp` takes JSON-RPC `initialize` (protocolVersion "2024-11-05", serverInfo "cascadeur-script-runner"), `tools/list` (one tool, `run_script`), `tools/call`, `resources/list` and `resources/read` (resources `cascadeur://docs/python-api` and `cascadeur://modules`).
  - **How code runs:** it is compiled first as an expression (`eval`, which returns `repr(value)`), then as statements (`exec`, which returns value ""). The namespace holds `csc`, `scene` and `app = csc.app.get_application()`.
  - **Returned messages:** these are the event-log messages caught through `event_message_manager` while the script runs.
- **How the server is started** [local] — `python/scripts/mcp/start_server.py`, `stop_server.py`, [AGENTS.md](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/AGENTS.md), `python/.mcp.json`:
  - The commands are named "MCP.Start script server" / "MCP.Stop script server".
  - Start reloads the module, then calls `start(scene)`.
  - `.mcp.json` declares `{"cascadeur": {"type": "http", "url": "http://127.0.0.1:8765/mcp"}}`.
  - AGENTS.md says the tool then appears as `mcp__cascadeur__run_script`. It also warns that `pyscene.edit(...)` / `scene.modify*(...)` "can fail (exception logged to Cascadeur's event log) while the tool call still reports ok: true — always check the return value".
- **Three points in the script-server README** [local] — [script_server/README.md](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/mcp/script_server/README.md):
  - Modify methods "return False when the modify callback failed".
  - Look for the traceback in `%LOCALAPPDATA%\Nekki Limited\Cascadeur\logs\cascadeur_log.log`.
  - Reloading scripts tries to stop and restart a running MCP server.
- `print()` goes through `log_catcher.LogCatcher`: each line is sent to `current_scene().domain_scene().info(...)`, which is the *current tab's* event log. That is how printed text reaches the server's `messages`. The README says output comes back as "stdout", but version 0.3.1 has no stdout field; prints appear only under `messages`. [local] — `python/log_catcher.py`, `server.py`
- **Third-party report:** a press summary in search results said 2026.2 includes "a simple MCP server" in an MCP section of the Scripts menu, with no published transport or auth details. I could not tie this to a specific article. [single source, unverified] — search results that included [digitalproduction](https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/) and [cgchannel](https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/)

### Inferences
- The server first shipped quietly in 2026.2.x (here version 0.3.1). Nekki only advertised MCP in 2026.3, so 2026.3 probably changes or extends the server. Read 2026.3's `scripts/mcp/script_server/server.py` before relying on these details after an upgrade.
- MCP clients that call over `/mcp` get the same 30 s timeout as `/run`; the server has no streaming or progress notifications.

### Gaps
- No official changelog line saying which 2026.2.x build added the script server. The 2026.2 post on the blog does not mention it.
- What exactly 2026.3 adds to MCP (new tools? async jobs?) is not stated in the release post.

## Q2. What can be driven by script: AI Inbetweening, AutoPhysics / Physics Assistant, "Snap to physics", and the timeline selection that Animation Unbaking needs

### Takeaway
- **Timeline and object selection: scriptable** [local].
  - Inside a session: `session.take_layers_selector().set_full_selection_by_parts(layer_ids, first, last)` and `session.take_selector().select(ids, id)`.
- **Animation Unbaking (`ml.editable_animation.run`): can then be called directly** [local]. It reads that selection, and needs exactly one rig in the scene (or one RigInfo selected).
- **AI Inbetweening is an interpolation type** (`csc.layers.layer.Interpolation.AI = 7`, plus `Interval.description_for_ai_interpolation`). Its auto-update switch is `InbetweeningTool.set_update_parameter(bool)`.
- **AutoPhysics: the API can only turn it off** (`AutoPhysicTool.turn_off`, `turn_off_all_fulcrum_points`). Turning it on and "Snap" have no Python function.
- **The likely route to those is `app.get_action_manager().call_action(<action id>)`** with ids such as "AutoPhysicsTool.Switch Auto Physics" and "AutoPhysicsTool.Snap to Auto Physics". These ids were found in the binaries but are untested.

### Cited Findings
**Actions by name**
- `csc.app.ActionManager.call_action(key: str)` — "Call action by key", for example `call_action("Scene.Undo")`. It is reached through `csc.app.get_application().get_action_manager()`. [local] — `stubs/csc/app/__init__.pyi` lines 29-55
- An unknown id does not raise. It logs `ERROR [...action_manager.cpp:31] Action manager does not contain id: AutoPhysics.Using`, so the MCP answer still says ok. [local log] — cascadeur_log.log, 2026-12-02 02:09:37
- **Action ids that QML buttons call** (`actionId:` strings) [binary strings]:
  - "AutoPhysicsTool.Show all fucrum points" (sic) in `tool_auto_physics.dll`
  - "View.Inbetweening_RunMotionGeneration" in `tool_inbetweening.dll`
  - "View.FixFoot", "View.FixCollisions", "View.MocapTool", "TrajectoryTool.Set trajectory interval", "Scene.Edit mode.Interval"
- **Other strings in the same "Context.Name" format** (UTF-16 in the DLLs). The `*Tool.*` ones are the likely action ids; `AutoPhysics.*` without "Tool" are translation keys for tooltips. [binary strings]
  - **AutoPhysics** (`tool_auto_physics.dll`):
    - "AutoPhysicsTool.Switch Auto Physics"
    - "AutoPhysicsTool.Snap to Auto Physics"
    - "AutoPhysicsTool.Switch Frozen Auto Physics"
    - "AutoPhysicsTool.Set priority frame"
    - Translation strings "AutoPhysics.Physics Assistant", "AutoPhysics.Snap to Physics", "AutoPhysics.Freeze Physics", "AutoPhysics.Using only key frames"
  - **AutoPosing:** "AutoPosingTool.AutoPosing", "AutoPosingTool.Update", "AutoPosingTool.SwitchLock"
  - **Unbaking** (`tool_auto_interpolation.dll`): "AutoInterpolation.Animation unbaking", "AutoInterpolation.Prepare keys by fulcrums", "AutoInterpolation.Adjust keys and interpolation"
  - **Timeline:** "Timeline.AI.AI on selected interval", "Timeline.AI.AI on current frame", "Timeline.Bezier.Bezier on selected interval", "Timeline.Fixed.Fixed on selected interval"
  - **Ballistic trajectory:** "BallisticTrajectoryTool.Snap to ballistic ghosts"
  - **Commands and general:** "Commands.Rig mode.On", "Commands.Rig mode.Off", "Commands.Reload scripts", "Application.Select all", "Scene.Undo", "Scene.Redo"
  - **Foot cleanup:** "FixFootTool.Fulcrum Motion Cleaning"
  - **Inbetweening DLL:** "Inbetweening.Run Motion Generation"
- The earlier failed call "AutoPhysics.Using" was a truncated tooltip translation key ("AutoPhysics.Using only key frames"), not an action id. That explains why it did nothing. [local log] + [binary strings]

**AutoPhysics**
- **`csc.tools.AutoPhysicTool(SceneTool)` has only `turn_off()` and `turn_off_all_fulcrum_points()`.** It is reached with `get_tools_manager().get_tool('AutoPhysicsTool').editor(app.current_scene())`. Nekki's `rig_mode/on.py::turn_off_tool()` uses exactly these. [local] — `stubs/csc/tools/__init__.pyi`; `python/rig_mode/on.py` lines 323-329
- **AutoPhysics is stored as behaviours on the centre-of-mass object:**
  - `AutoPhysics` has data `frame_weight`, `rotation_blending`, `vertical_jerk`, `horizontal_jerk`, `priority_frame`.
  - `AutoPhysicsApply` has `keep_global_rotation`, `keep_global_translation`.
  - Nekki's `commands/restore_values.py` writes `rotation_blending` (100.0) through `de.set_data_value` inside `scene.modify`. [local] — `python/pycsc/datatypes/domain/behaviours/_generated.py` lines 38-53; `python/commands/restore_values.py` lines 33-40
- The log has `ERROR ... No working Autophysics` (7 times on 24 Nov). This is presumably what a snap or physics action reports when AutoPhysics is not on. [local log]
- The `ysk424/cascadeur-mcp` README says the same: `AutoPhysicsTool`'s editor "only exposes turn_off/turn_off_all_fulcrum_points", and AutoPhysics and AutoPosing are deferred as R&D. [single source] — [ysk424/cascadeur-mcp](https://github.com/ysk424/cascadeur-mcp)

**AI Inbetweening**
- **`csc.tools.InbetweeningTool(SceneTool)` has only `get_update_parameter()` and `set_update_parameter(bool)`.** It is reached with `get_tool("InbetweeningTool").editor(app.current_scene())`. [local] — `stubs/csc/tools/__init__.pyi`
- **AI is an interpolation type on the timeline:**
  - `csc.layers.layer.Interpolation` has `BEZIER=0, LOW_AMPLITUDE_BEZIER=1, LINEAR=2, STEP=3, FIXED=4, NONE=5, CLAMPED_BEZIER=6, AI=7`.
  - `csc.layers.layer.Interval` has `interpolation: Interpolation` and `description_for_ai_interpolation: str`.
  - `Section` has `.key` and `.interval`.
  - These are written with `csc.layers.Editor.set_section(section, pos, id)` / `set_sections(dict, id)`, the layers editor reached from the model editor in a modify. [local] — `stubs/csc/layers/layer.pyi` lines 127-230; `stubs/csc/layers/__init__.pyi` lines 251-335
- **Official help on starting Inbetweening:**
  - Select an interval with at least two keyframes, then click "AI" in the Interpolation mode selector or "Inbetweening Start" in the Timeline Menu (since 2025.3).
  - "The distance between 2 nearest keyframes should not be longer than 120 frames".
  - "Update Inbetweening: This setting updates the motion in the intervals with the applied 'AI' interpolation when the user makes changes".
  - Styles and AI descriptions are set from the Timeline context menu.
  - Limits: "It only works for humanoid characters", and it "can only generate motion on top of the scene's ground plane".
  - "Animation Unbaking" is suggested to turn the generated motion into keys. [official] — [Inbetweening help](https://cascadeur.com/help/category/278)
- Nekki's unbaking script switches inbetweening off with the same switch before editing ("# turn off inbetweening … set_update_parameter(False)") and restores it on every exit path. [local] — `python/ml/editable_animation.py` lines 855-862
- The log shows "Inbetweening error: please select at least 2 key frames" (5 times on 2 Dec) and "Root motion error: please select at least 2 key frames". So both tools read the timeline selection. [local log]

**Selection, timeline and objects**
- **Timeline selection:**
  - `csc.domain.Session` has `set_current_frame(frame)`, `take_layers_selector()` and `take_selector()`.
  - `csc.layers.LayersSelectionChanger` has `set_full_selection_by_parts(itms: list[Guid], first, last) -> bool`, an overload taking an `IndicesContainer`, `selectDefault()` and `refresh()`.
  - For reading: `scene.get_layers_selector()` returns a `csc.layers.Selector` with `all_included_layer_ids()`, `selection()` (an IndicesContainer with `frames_interval()` giving `.first` / `.last`), `is_selected()` and `top_layer_id()`. [local] — `stubs/csc/domain/__init__.pyi` lines 547-557; `stubs/csc/layers/__init__.pyi` lines 556-613; `stubs/csc/layers/index.pyi` line 168
- Nekki's own helper `pycsc ... DomainScene.select_frame_range((start, end))` runs inside `self.edit('Select frame range', ...)`:
  - `sess.take_layers_selector()`
  - `me.layers_selector().all_included_layer_ids()`
  - `set_full_selection_by_parts(ids, start, end)`
  - Its comment says: "An end value less than the start will crash Cascadeur". [local] — `python/pycsc/datatypes/domain/scenes.py` lines 229-260
- **Object selection** is `session.take_selector().select({obj_ids}, main_id)` (`csc.domain.SelectionChanger.select`). Nekki's `export_to_roblox.py` uses it with `session.set_current_frame(...)` inside `modify_update_with_session`. [local] — `stubs/csc/domain/__init__.pyi` lines 377-396; `python/commands/export_to_roblox.py` ~170-182

**Animation Unbaking**
- **What `ml/editable_animation.py::run(scene)` needs:**
  - **The rig:** `get_selected_obj_ids` wants exactly one selected RigInfo, or exactly one `RigInfo` behaviour in the scene. Otherwise it shows "Please select one character" and raises.
  - **Layers:** at least one layer included in the layers selector ("Select at least one character layer").
  - **Frames:** the frames come from `scene.get_layers_selector().selection().frames_interval()`.
  - **Visible range:** it is clipped by `app.get_scene_manager().current_scene().animation_boundary()` (first and last visible frame).
  - **Settings:** threshold settings come from Cascadeur's own settings (`get_parameters()`).
  - **Error dialogs:** errors open `csc.view.DialogManager.instance().show_info(...)` dialogs. [local] — `python/ml/editable_animation.py` lines 671-687, 855-1010
- `csc.tools.AnimationUnbakingTool` has only `get_interpolation_difference()`. The string "editable_animation" is in `tools.dll` and `cascadeur.exe`, so the GUI button calls this Python module. [local] + [binary strings]

**Other tools by name**
- Names seen in bundled scripts, all used as `get_tools_manager().get_tool(name).editor(app.current_scene())` (`ToolsManager.tools()` lists them all) [local]:
  - 'InbetweeningTool'
  - 'AutoPhysicsTool'
  - 'AutoPosingTool' (`add(session)`, `update(session)`)
  - 'RiggingToolWindowTool' (`RiggingWindow`: `create_from_qrt_by_content`, `create_from_qrt_by_fileName`, `generate_rig_elements`, `is_create_qrt`, `set_is_create_autoposing`, `open_quick_rigging_tool`)
  - 'RiggingModeTool'
  - 'MirrorTool'
  - 'AttractorTool'
  - 'FbxSceneLoader'
- `csc.tools.RenderToFile` has `take_image(scene_view, RenderParameters, file_name)`, `play_to_images_sequence` and `play_to_video_file`. These can produce review images without screen capture; ysk424's `capture_viewport` tool uses `take_image`. [local] + [single source] — [ysk424/cascadeur-mcp](https://github.com/ysk424/cascadeur-mcp)
- `csc.glb.ImportOptions` / `ExportOptions` have `for_selected_interval`, `for_selected_objects`, `fps`, `include_animation`, `scale_factor`, `throw_exception`, and other fields. `process_import(scene, path, opts)` / `process_export(...)` return None. [local] — `stubs/csc/glb.pyi`

### Inferences
- **Unbaking without mouse clicks** is very likely possible in two MCP calls:
  1. `scene.modify_with_session("select", lambda m, s: s.take_layers_selector().set_full_selection_by_parts(layer_ids, first, last))`, with `first <= last`, then check that it returned True.
  2. `import ml.editable_animation as ea; ea.run(scene)`.

  Making them separate calls lets the selection commit before `run` reads `scene.get_layers_selector()`. The animation boundary of the current tab must cover the interval.
- **AutoPhysics on/off and Snap:** try `call_action("AutoPhysicsTool.Switch Auto Physics")` and `call_action("AutoPhysicsTool.Snap to Auto Physics")` one at a time, then read the log for "does not contain id". These are toggles, so check the state afterwards, for example by the ERROR "No working Autophysics" or by reading the AutoPhysics behaviour. Untested.
- **AI Inbetweening, way 1:** select the interval, then `call_action("Timeline.AI.AI on selected interval")`.
- **AI Inbetweening, way 2:** write `Interval.interpolation = Interpolation.AI` (and `description_for_ai_interpolation`) through `layers_editor().set_section(...)` with `InbetweeningTool.set_update_parameter(True)`. The motion is then probably recomputed by the tool. Whether it computes in the background, and how long it takes, is unknown.
- "View.Inbetweening_RunMotionGeneration" is most likely the **Motion Generation** (former Root Motion) run button, not inbetweening, because 2026.2 renamed Root Motion to Motion Generation and it lives in `tool_inbetweening.dll`.

### Gaps
- No official or community source confirms which `call_action` ids work for AutoPhysics on/off, Snap to physics, AI inbetweening or unbaking. They have to be tried one at a time, watching the log.
- I found no Python access to the AutoPhysics computation state ("computing / done") or to the Inbetweening style presets beyond the `description_for_ai_interpolation` string.
- The exact use of `RiggingWindow.is_create_qrt()` is not documented. It is read in `rig_mode/off.py` before auto-posing is added.

## Q3. How to tell when a slow (asynchronous) operation has finished: QRT rig build, AutoPhysics, AI inbetweening

### Takeaway
- **No API sends a completion signal.** The script server runs each script on the next `scene_idle` event and waits at most 30 s.
- **Working signals:**
  - every finished command writes a `Command: <name>` line in `cascadeur_log.log` (for the QRT build: `Command: Create rig from qrt`, or `QRT tool failed`);
  - the scene's state can be polled with a cheap MCP expression (for example, does a `RigInfo` behaviour exist yet);
  - `GET /health` shows the `queued` count.
- Send the next step only after one of these says it is done. Never wait a fixed time.

### Cited Findings
- **Timeout behaviour in `server.py`** [local] — [server.py](file:///C:/Program%20Files/Cascadeur/resources/scripts/python/scripts/mcp/script_server/server.py) `_queue_script`, `_run_script_request`, `_run_queued_scripts`:
  - `_queue_script(code, timeout=30.0)` waits on a `threading.Event`. If no result comes in 30 s it sets `request.cancelled = True` and returns `{"ok": False, "error": "Timed out waiting for Cascadeur idle event"}`.
  - The cancelled flag is checked only before a script starts. A script that is already running keeps going and its result is thrown away.
  - A script still in the queue when its 30 s run out is *never run*: when its turn comes it returns "Request cancelled after timeout".
  - All queued scripts run one after another inside a single idle callback (`while not _requests.empty()`).
- The idle events are plain Python dispatchers: `events/scene_idle/scene_idle_manager.py::run(scene)` calls `IdleEventManager.run`. `IdleEventManager.execute_when_idle(callback)` runs a callback once at the next idle. [local] — `python/events/idle/idle_manager.py`; `python/samples/idle_event_test.py`
- `events/` also has managers for `application_started`, `event_message`, `scene_activated`, `scene_before_removed`, `scene_created`, `scene_opened`, `scene_removed` and `scene_saved`. A script can subscribe to `event_message_manager` to catch log lines such as "QRT tool failed". [local] — `python/events/*`
- **QRT build timing in the log.** It confirms the 6-33 s delay and that the build is logged when it finishes: [local log]
  - 14:34:51.650 "Command: _flatten_qrt_twist_data" → 14:34:58.197 "Command: Create rig from qrt" (6.5 s).
  - 15:29:41.955 "_flatten_qrt_twist_data" → 15:30:14.542 "Create rig from qrt" (32.6 s), followed by "QRT tool failed" at 15:30:15.554.
- The QRT build itself is one edit named "Create rig from qrt" (`qrt.scene.edit("Create rig from qrt", process_qrt_mod)`). On failure it calls `qrt.scene.warning('QRT tool failed')`. [local] — `python/prototypes/qrt_prototypes/create.py` lines 80-100
- **Sending a step too early shows in the log:** `rig_mode/off.py::add_autoposing` called `session.take_selector().select({None}, None)` and raised "TypeError: select(): incompatible function arguments". The call came from `<mcp script>` because the rig's main point did not exist yet. [local log] — 15:28:34; `python/rig_mode/off.py` lines 455-465
- **Signals in the scene a script can poll** [local] — `python/ml/editable_animation.py`; `python/rig_mode/off.py`:
  - `scene.model_viewer().behaviour_viewer().get_behaviours('RigInfo')`, used by Nekki's scripts to find "the character";
  - `RiggingWindow.is_create_qrt()`;
  - `RiggingModeTool.get_layers_ids()`.
- `csc.app.StatusManager.set_status` / `SimpleStatusInformer(text)` (with `is_canceled`, `set_blocking`, `set_cancelable`) exist for long jobs started *from* Python. Nothing reads the built-in tools' progress. [local] — `stubs/csc/app/__init__.pyi` lines 390-422

### Inferences
- **A robust loop for each step:**
  1. send the step;
  2. tail `cascadeur_log.log` for the matching `Command: <name>` line (or an `ERROR` / "failed" line);
  3. poll a cheap expression, for example `len(scene.model_viewer().behaviour_viewer().get_behaviours('RigInfo'))`, every 1-2 s until it changes;
  4. only then send the next step.
- **Keep scripts short.** A script that runs longer than 30 s still finishes, but its answer is lost, and anything queued behind it is dropped.
- **For AutoPhysics and AI inbetweening,** the timeline result can only be detected by polling data: the centre of mass or controller positions on frames inside the interval, compared before and after, until they stop changing between two polls. I found no "computing" flag.

### Gaps
- Whether AutoPhysics or AI inbetweening also write a `Command: ...` log line when the background computation ends (as opposed to when the button is pressed) was not confirmed. The log should be checked after one manual run.
- Whether `scene_idle` fires while Cascadeur is minimised or in the background is unknown.

## Q4. Known crashes and limits: multiple scenes, GPU driver crash, server timeouts, undo of scripted edits, trial licence

### Takeaway
- **Documented crash causes (from Nekki's own words):**
  - an invalid scene_updater (wrong call order of `generate_update` and `run_update`);
  - a layers selection with end < start.
- **Silent failures:** modify calls that fail still give `ok: true` (check the returned bool and the log), and unknown action ids only log an error.
- **Undo:** each modify call is one named undo step, and `call_action("Scene.Undo")` is Nekki's own way to roll back a scripted edit.
- **No public source found** for the multi-scene crash or the nvoglv64.dll 0xc0000409 crash in Cascadeur. That exception code in nvoglv64.dll is reported in other OpenGL apps.
- **Licence:** the Trial has the same tools as Pro, and this PC runs a trial ("Monthly Pro") that ends 8 Dec 2026.

### Cited Findings
**Crash causes and silent failures**
- "If scene_updater is in invalid state, the program will crash". Do not call `run_update` between a topology change and `generate_update`. [official] — [Cascadeur Python API help](https://cascadeur.com/help/category/215)
- "An end value less than the start will crash Cascadeur" (comment in Nekki's own selection helper). [local] — `python/pycsc/datatypes/domain/scenes.py` line ~249
- Modify calls can fail with the exception only in the event log while `/run` says `ok: true`; they return False. [local] — `scripts/mcp/script_server/README.md`, `python/AGENTS.md`
- `set_data_value` past the end of the animation raises "cannot set value on frame 10 … last frame in animation is 0". Extend the animation before writing keys. [local log] — 2026-12-02 01:39:09
- Deleting a layer that is not empty raises "Interpolation layers error: deleting non-empty layer is forbidden" (15 times). "Invariant check failed: empty storage / empty dir" also appeared. [local log] — 2026-12-02 03:37-03:45, 13:01

**Multiple scenes**
- The server passes in the `scene` given by the idle event. Tools are opened against `app.current_scene()` (the active tab), and `print` goes to the *current* tab's log.
- `csc.app.SceneManager` can `create_application_scene()`, `set_current_scene()`, `remove_application_scene()` and list `scenes()`. `DataSourceManager.close_scene(scene)` / `load_scene(file)` exist. [local] — `server.py`, `log_catcher.py`, `stubs/csc/app/__init__.pyi` lines 178-330

**GPU driver crash**
- No Cascadeur-specific report of nvoglv64.dll crashes was found. In other OpenGL programs (DaVinci Resolve, Painter, Second Life) the same module and exception 0xc0000409 are tied to NVIDIA drivers. One Painter thread says the fault offset shifts with the driver version. [several sources, other apps]:
  - [NVIDIA forum: Resolve nvoglv64 crash](https://forums.developer.nvidia.com/t/davinci-resolve-studio-crashes-caused-by-nvoglv64-dll-fatal-app-exit/330043)
  - [Second Life bug report](https://feedback.secondlife.com/bug-reports/p/opengl-issue-on-recent-nvidia-cards-50-series)
  - [Unity issue tracker](https://issuetracker.unity3d.com/issues/crash-on-nvoglv64-dot-dll-when-opening-a-project)
- This PC: GeForce 840M (a 2014 laptop GPU), driver 32.0.15.8180 (581.80), `GL_VERSION: "4.1.0 NVIDIA 581.80"`. 2026.1 brought a new renderer. [local log]; [Cascadeur 2026.1 blog](https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link)

**Timeouts**
- 30 s per request, fixed in code (`_queue_script(code, timeout=30.0)`). There is no setting for it. [local] — `server.py`
- The community server has its own `CASCADEUR_MCP_TIMEOUT` (default 60 s) for Cascadeur to connect back. [single source] — [ysk424/cascadeur-mcp](https://github.com/ysk424/cascadeur-mcp)

**Undo**
- "Every change is recorded in the command history and can be undone (using the Undo function) or restored (Redo)". [official] — [Python Scripting in Cascadeur](https://cascadeur.com/help/category/184)
- **Each modify call becomes one log/history entry named by its first argument.** The log shows "Command: Create rig from qrt", "Command: Rig mode off", "Command: Select default layer". Nekki's export scripts make a temporary `modify_update_with_session`, export, then `call_action("Scene.Undo")` to revert. [local] + [local log] — `python/commands/export_to_roblox.py` line 190; `python/commands/custom_export/export_inplace_animation.py` line 198
- `RiggingModeTool.set_undo_redo_context(session, reactor, undo_ctx, redo_ctx)` lets rig mode attach a context (for example the camera) to undo and redo. [local] — `stubs/csc/tools/__init__.pyi`

**Licence**
- **Trial:** "the same tools and features available as in the Pro license, including the export". It can be claimed once per major version (the reset comes with each major release); it "can't be used commercially"; only Free and Indie users can claim it.
- **Indie:** lacks Animation Retargeting, Scene Linking and "Environment Interaction in AutoPhysics".
- **Free:** exports .casc only. [official] — [Cascadeur help FAQ](https://cascadeur.com/help/category/57); [Plans](https://cascadeur.com/plans)
- **This PC:** the log reports "License flags: export, profeatures, trial", "License name: Monthly Pro", "License end data: 2026-12-08". Scripts can check `app.is_pro_features_available()` / `app.is_export_available()`. [local log] — 2026-12-02 15:30:15; `stubs/csc/app/__init__.pyi` lines 139-152
- I found no source saying Python scripting itself is limited by licence. [official FAQ silent]

### Inferences
- **Multiple scenes:** a likely cause of the crash or confusion is that the `scene` handed in by the idle event and `app.current_scene()` (used for tools, printing and the animation boundary) can point at different tabs. Keep exactly one tab: close others with `get_scene_manager().remove_application_scene(...)`, and clear and reuse the one scene, as already practised.
- **nvoglv64.dll after a GLB import:** the import makes the renderer upload new meshes and textures, and the crash is in the driver. Old GPU plus a new renderer makes that the probable trigger.
  - Possible mitigations, all untested: wait for idle after an import before the next call; avoid importing while the viewport is drawing heavy previews; try another NVIDIA driver in the 580 branch.
- **Trial end:** when the trial ends (8 Dec), GLB/FBX export (`process_export`) may stop working on a Free licence (.casc only). Check `app.is_export_available()` at the start of a session. A new trial is probably available with 2026.3, since claims reset per major version, but this is not confirmed.

### Gaps
- No Nekki or forum statement found about crashes with more than one scene open, or about nvoglv64.dll 0xc0000409 in Cascadeur. The Cascadeur Discord was not reachable for this research.
- No information on Cascadeur's minimum or tested GPU and OpenGL for 2026.x (the system-requirements page was not read).
- Undo of tool-driven computation (AutoPhysics snap, AI inbetweening) through `Scene.Undo` is not documented.

## Q5. Community projects (ysk424/cascadeur-mcp and others) and what they expose

### Takeaway
- **ysk424/cascadeur-mcp** is a separate MCP server that does not use Nekki's script server.
  - **How it connects:** for each call it starts `cascadeur.exe --run-script commands.externals.csc_mcp_exec`, which connects back over TCP 53151 and runs code on the main thread.
  - **Tools:** code execution, scene info, a viewport render, FBX import and FBX export.
  - **Missing:** AutoPhysics and AutoPosing are explicitly not wrapped.
- **No other Cascadeur MCP projects** were found in searches.

### Cited Findings
- **Tools:** `execute_cascadeur_code(code)` (assign `result`; stdout captured; mutations through `scene.modify_with_session`), `get_scene_info()`, `capture_viewport(width=960, height=540, samples=1)` (uses `RenderToFile.take_image`), `export_fbx(file_path, method="export_all_objects")` and `import_fbx(file_path, method="import_model")`. [single source] — [ysk424/cascadeur-mcp](https://github.com/ysk424/cascadeur-mcp)
- **`FbxSceneLoader` methods "verified on Cascadeur 2026":** `export_all_objects`, `export_joints`, `export_joints_selected`, `export_model`, `export_scene_selected`, `add_model`, `import_animation`, `import_model`, `import_scene`. [single source] — same
- **Setup and settings:**
  - Installing it copies `csc_mcp_exec.py` into `resources\scripts\python\commands\externals\`, which needs admin rights.
  - Environment variables: `CASCADEUR_EXE_PATH`, `CASCADEUR_MCP_PORT` (53151) and `CASCADEUR_MCP_TIMEOUT` (60).
  - The GUI must be running.
  - The roadmap lists a "persistent listener", which needs main-thread dispatch that the author had not yet solved. [single source] — same
- **AutoPhysics and AutoPosing:** "AutoPhysicsTool's editor only exposes turn_off/turn_off_all_fulcrum_points". `AutoPosingTool` needs a `csc.domain.Session` and an active posing setup. The author defers both as R&D. [single source] — same
- **Searches for other projects** ("Cascadeur MCP", "cascadeur-mcp github") found nothing besides MCP servers for other DCC tools (Blender, Cinema 4D). [several searches; a negative result] — the hits were unrelated servers such as [mcp-cinema4d](https://github.com/kumoproductions/mcp-cinema4d)

### Inferences
- Nekki's in-app server (a persistent listener that runs on `scene_idle`) already solves what ysk424 lists as its roadmap item. For this workflow it is the better base. ysk424's useful extras are the `RenderToFile.take_image` viewport capture and the verified `FbxSceneLoader` method names.
- The `--run-script <module>` command-line switch, as used by ysk424, starts a Cascadeur process with a script. It could start Cascadeur and turn the MCP server on without clicks: a module calling `scripts.mcp.start_server.run(scene)`. Untested.

### Gaps
- The repository's issues and commit dates were not read. Its last-tested Cascadeur build is not stated beyond "2026".
- Summaries of the Cascadeur forum and Discord about scripting and MCP were not available to the fetch tools.
