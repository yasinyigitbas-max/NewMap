# 04 Game loop and systems (GTA San Andreas, from the reversed code)

What this is: notes on the "skeleton" of San Andreas (SA) - the main loop, the clock, the camera, the mission
scripts, the event system, and the smaller systems around play (pickups, garages, save, stats, HUD, radar, input,
cheats, effects, audio). The source is the fan reconstruction gta-reversed. It is about 50-60% rebuilt. Where a
function is still a stub (it only jumps to the original game's address), I say so and mark the finding "inferred".

All paths are under
`C:\Users\yasin\NewMap\.claude\worktrees\r11\OUT\ref\gta-reversed\source\game_sa\`
unless they start with `app\` (then they are under `...\gta-reversed\source\`).

Markers used:
- **[read]** = read in reversed code.
- **[inferred]** = the function is a stub (unreversed), or I am reading meaning from names, data or comments.

No code is copied here. Only names and numbers.

---

## 1. The main loop

### 1.1 One thread for the game, helper threads for loading
- **[read]** The whole game (logic, physics, AI, scripts, camera) runs on one thread. Extra threads exist only for
  loading: the CD streaming thread (`CdStreamInfo.cpp`, `gStreamingThread`), the audio stream thread for radio and
  music (`Audio\AEStreamThread.cpp`, sleeps about 100 ms when idle), and a sound fade thread
  (`Audio\AESmoothFadeThread.cpp`).

### 1.2 One frame, top to bottom
`app\app_game.cpp`, function `Idle`. **[read]**
1. `CTimer::Update` - measure the time since the last frame.
2. Reset per-frame counters (sprites, fonts, `CPointLights::NumLights = 0`).
3. `CGame::Process` - all game logic (below).
4. `AudioEngine.Service` - audio after logic.
5. Set lights from the time of day.
6. Render: build the render list (`CRenderer::ConstructRenderList`), `PreRender`, ped work after pre-render,
   real-time shadows, mirrors, sky, `RenderScene`, effects, then the 2D layer last (`CHud::Draw`, on-screen timers,
   `CMessages::Display`, garage messages, `CFont::DrawFonts`).

So: logic first, then sound, then drawing. Logic and drawing are not split across threads.

### 1.3 Frame limiter
- **[read]** `app\platform\win\WinMain.cpp` (state `GAME_STATE_IDLE`): when the menu option "frame limiter"
  (`m_bPrefsFrameLimiter`) is on, a frame only runs if more than `1000 / RsGlobal.frameLimit` ms have passed.
  In this reconstruction `frameLimit` = `APP_MAX_FPS` = **30** (`app\app.h`). With the limiter on, the screen flip
  also waits for vertical sync (`app\platform\win\WinPs.cpp`).
- **[inferred]** The game was designed for 25-30 frames per second, not 60.

### 1.4 `CGame::Process` - the order of work each frame
`Game.cpp`, `CGame::Process`. **[read]** In order:
1. `CPad::UpdatePads` (input), load monitor begins.
2. `CStreaming::Update` - the time it takes is **measured** (see 1.6).
3. `CCutsceneMgr::Update`, menu (`FrontEndMenuManager.Process`) when no cutscene and no pause.
4. `CTheZones::Update`, `CCover::Update`, `CAudioZones::Update`.
5. **Everything below is skipped when paused** (`CTimer::GetIsPaused`):
6. Cheats (`CCheat::DoCheats`), `CClock::Update`, `CWeather::Update`.
7. **`CTheScripts::Process`** - all mission scripts run here, before the world moves.
8. `CCollision::Update`, path streaming, trains, helis, `CDarkel` (rampages), skidmarks, glass, wanted level,
   creeping fire, set pieces, fires.
9. `CPopulation::Update` (peds appear and leave) - see 1.6 for the budget rule.
10. Weapons, car generators (not during cutscenes), cranes, clouds, moving things, water cannons,
    `CUserDisplay::Process`, replay.
11. **`CWorld::Process`** - every moving thing: animation, AI, physics, collision (section 1.5).
12. Unless the timer says "skip this frame" (`CTimer::IsSkipProcessThisFrame`): pickups, prune "vehicles of
    interest", garages, entry/exit doors, stunt jumps, birds, special effects, ropes.
13. Post effects, `CTimeCycle::Update` (light and colour of the hour), `CPopCycle::Update` (who should be on the
    street at this hour).
14. **`TheCamera.Process`** - the camera moves **after** the world, so it sees where the player really is.
15. Cull zones, game logic (death/arrest restarts, trip skips), gang wars, conversations, bridges, sun, moon,
    coronas, permanent shadows, plants (`CPlantMgr::Update`), building renderer, stencil shadows.
16. Traffic: `CCarCtrl::GenerateRandomCars` (budget rule, see 1.6), road blocks, `RemoveDistantCars`,
    `RemoveCarsIfThePoolGetsFull`.
17. Effects `g_fx.Update`, breakable objects, procedural interiors, procedural objects, water creatures.
18. `CWaterLevel::PreRenderWater` (runs even when paused).

### 1.5 `CWorld::Process` - the moving world
`World.cpp`, `CWorld::Process`. **[read]**
- Only entities on the **moving list** (`ms_listMovingEntityPtrs`) are updated. A car that has come to rest is
  taken off the list (`RemoveFromMovingList` when `GetIsStatic`). Parked cars, still objects and buildings cost
  nothing per frame.
- Order: (a) hand this frame's world events to every moving ped and every ped group; (b) every 64 frames, clean up
  dead pointers (`CReferences::PruneAllReferencesInWorld`); (c) update animation of all movers; (d)
  `ProcessControl` of all movers (AI, driving, forces), with a second pass for entities that asked to be
  "postponed" (things attached to other things); (e) collision; (f) attached entities; (g) ped "after collision"
  intelligence; (h) messages, players, scripted ped tasks, ped groups; (i) every 8th frame, remove peds (frame 1 of
  8) or cars (frame 5 of 8) that fell through the map.
- Collision passes per frame: 1 full pass, then **4 more passes** with no extra spin (torque), then 2 "shift" passes
  that push stuck things apart. Anything still overlapping is marked "stuck". The player gets a softer push
  (speed damped by about 0.707 per ms).
- During a cutscene, `bProcessCutsceneOnly` makes the world update only cutscene objects.

### 1.6 Budget rules inside the frame
- **[read]** `Game.cpp`: if `CStreaming::Update` took **4 ms or more** this frame, `CPopulation::Update` runs with
  "do not create new peds", and `CCarCtrl::GenerateRandomCars` is **skipped**. If streaming was fast, population
  runs fully and its own time is measured; if population took 4 ms or more, random cars are skipped. Loading has
  priority; new traffic and walkers wait a frame.
- **[read]** `LoadMonitor.cpp` (`CLoadMonitor`): measures ped AI time, collision time, number of streaming requests
  and the player's speed each frame, averages over 8 seconds, and grades the load OK / MED / HIGH against peak
  values (ped AI 15 ms, collision 20 ms, 10 streaming requests). On PC the grade is not used for anything; it looks
  like a console tool. **[inferred]** On PS2 it probably cut work when the grade was high.

### 1.7 Spreading work over frames ("time slicing")
**[read]** 51 places in the code use the frame counter (`CTimer::GetFrameCounter`) to do a job only on some frames.
They pick different remainders so heavy jobs fall on different frames. Examples:

| Job | How often | File |
|---|---|---|
| Pickups: show or hide their objects | 1/32 of the 620 pickups per frame | `Pickups.cpp` |
| Pickups: test if the player collects | 1/6 of the 620 per frame | `Pickups.cpp` |
| Car generators (parked cars) | 1/4 of the 500 per frame | `TheCarGenerators.cpp` |
| Garage tidy-up | one garage every 16 frames (frame 12 of 16) | `Garages.cpp` |
| Ped "what is near me" scan | each ped rescans every 17th call | `EntityScanner.cpp` (period 16) |
| Remove fallen peds / cars | frame 1 / frame 5 of 8 | `World.cpp` |
| Dead-pointer clean-up | every 64 frames | `World.cpp` |
| Audio zones | every 16 frames, or after 20 m of movement | `Audio\AudioZones.cpp` |
| Weather | every 16 frames | `Weather.cpp` |
| Camera "how high is the roof above me" (for sound) | every 12 frames, blended over 6 | `Camera.cpp` |
| Cull zones | frames 2 and 6 of 8 | `CullZones.cpp` |
| Road blocks | 1/16 of 325 per frame | `RoadBlocks.cpp` |
| Shadows | every 4 frames | `Shadows.cpp` |
| Water level checks | every 32 frames | `WaterLevel.cpp` |
| Birds | one bird of 6 per frame | `Birds.cpp` |

---

## 2. The clock (`CTimer`)
`Timer.h`, `Timer.cpp`. **[read]**

- **Time step unit.** One "step" = 1/50 second = 20 ms (`TIMESTEP_PER_SECOND` = 50, `TIMESTEP_LEN_IN_MS` = 20).
  Physics and AI multiply speeds by `GetTimeStep()`. At 25 fps the step is 2.0; at 50 fps it is 1.0.
- **One logic update per drawn frame**, with a variable step. There is no fixed-rate physics loop.
- **Clamps.** The step is clamped to at most **3.0** (60 ms). If the game runs slower than about 17 fps, the world
  slows down instead of jumping. The game clock (`m_snTimeInMilliseconds`) advances at most **300 ms** per frame
  (so a long load does not fast-forward missions). When not paused, the step is at least 0.01.
- **Slow motion.** `ms_fTimeScale` multiplies real time; below 1.0 = slow motion (`GetIsSlowMotionActive`).
  Scripts use this.
- **Pause.** Two flags: user pause (`m_UserPause`, the menu) and code pause (`m_CodePause`). When either is set,
  the step is 0. A separate clock (`m_snTimeInMillisecondsPauseMode`) keeps running for menus.
- **History.** The times of the last 4 frames are kept (`m_snPreviousTimeInMilliseconds`, `PP...`, `PPP...`,
  `PPPP...`), used for smoothing.
- **Suspend / Resume.** Long blocking loads (loading a mission, loading cutscene data, loading mission text) wrap
  themselves in `CTimer::Suspend` and `CTimer::Resume` so the load time is not counted as game time.
- **Fast movers get extra collision sub-steps.** `Entity\Vehicle\Vehicle.cpp`,
  `CVehicle::SpecialEntityCalcCollisionSteps` **[read]**: if a vehicle moves less than 0.4 m this frame, 1 step.
  Otherwise the frame's movement is split into several collision checks: about one check per 0.2 m for the
  player's car, one per 0.15 m for the player's bike, and one per 0.3-0.4 m for other cars. Peds and objects have
  their own versions (`Entity\Ped\Ped.cpp` - stub, **[inferred]** similar; `Entity\Object\Object.cpp`). The
  sub-steps are run by `CPhysical::ProcessCollision` (`Entity\Physical.cpp`), which temporarily shrinks the time
  step.

---

## 3. Start-up and restart
`Game.cpp`. **[read]**

Start-up is split into stages, so each subsystem knows what already exists:
1. `InitialiseOnceBeforeRW` - memory manager, language, file manager, the CD streaming system
   (`CdStreamInit(5)`), pads.
2. `InitialiseRenderWare` - checks the data version (a hidden text in `models\coll\peds.col`), creates the
   camera (far clip 2000 m, near clip 0.9 m), the world box (plus/minus 10 000 m), fonts, HUD, post effects.
3. `InitialiseCoreDataAfterRW` - collision templates, vehicle handling, surface types, ped stats, time cycle,
   population cycle, vehicle recordings, audio engine, breakables, bones, IK.
4. `InitialiseEssentialsAfterRW` - the text (GXT), car/grass/building renderers, the timer.
5. `CGame::Initialise` = `Init1` (pools, maths tables, managers, world, animation, cars, model info, pickups, car
   generators, garages, audio zones, streaming image list, paths, melee data, cheats, effects) -> load the level
   files `DATA\DEFAULT.DAT` and the level `.dat` (with a collision cache, `CColAccel`) -> `Init2` (zones, entry/exit
   doors, path data, player skin, water, initial cars/peds/weapons streamed in, animations, radar, population,
   coronas, shadows, glass, **scripts** (`CTheScripts::Init`), clock, stats, ropes, ped groups, event queues,
   replay, shops) -> stencil shadows -> **start the main script and run it once, run the camera once** -> `Init3`
   (procedural interiors, procedural objects, water creatures, real-time shadows).
- **Memory accounting by category.** Init pushes a memory tag around each group (`CMemoryMgr::PushMemId` with
  `MEM_TEXTURES`, `MEM_WORLD`, `MEM_ANIMATION`, `MEM_CARS`, `MEM_PATHS`, `MEM_FX` ...). **[inferred]** This let the
  team see which system used how much of the 32 MB.
- **New game / load without reloading assets.** `ShutDownForRestart` clears the world, scripts' building swaps,
  ropes, conversations, effects; `ReInitGameObjectVariables` re-inits camera, game logic, wanted level, weather,
  HUD, radar, population, scripts, timer, clock, car generators, stats, garages, fires. Models and level data stay
  in memory. `InitialiseWhenRestarting` then calls `CGenericGameStorage::GenericLoad` if a save is being loaded.

---

## 4. The camera
Files: `Camera.cpp`, `Camera.h`, `Cam.cpp`, `Cam.h`, `Enums\eCamMode.h`, `Collision\Collision.cpp`.

**Important:** the camera's heart - `CCamera::Process`, `CCamera::CamControl`, `CCam::Process`,
`Process_FollowPed_SA` (on foot), `Process_FollowCar_SA` (in a car), `CameraColDetAndReact`, `ImproveNearClip`,
`TryToStartNewCamMode` - is **still unreversed** (stubs). What follows is what the reversed helpers show.

### 4.1 Structure
- **[read]** `CCamera` (one global, `TheCamera`) owns **3 `CCam` slots** (`m_aCams`; slot 2 is the debug camera)
  and switches between two of them with a transition. There are **66 camera modes** (`eCamMode`, from
  `MODE_NONE` = 0 to `MODE_AIMWEAPON_ATTACHED` = 65), for example `MODE_FOLLOWPED` (4), `MODE_BEHINDCAR` (3),
  `MODE_AIMWEAPON` (53), `MODE_FIXED` (15), `MODE_SNIPER` (7), the "cinematic" `MODE_DW_*` modes (56-64).
- **[read]** `CCamera::StartTransition` blends from the old mode to the new one. Default transition: **1350 ms**;
  some are faster (750 ms), the "syphon" cut-scene-like modes 1000-1800 ms. Two fractions control the blend:
  position stops moving at 25% and catches up by 75% (`m_fFractionInterToStopMoving`,
  `m_fFractionInterToStopCatchUp`), with mode-specific values (0.1/0.9, 0.05/0.95).

### 4.2 Smoothing
- **[read]** `WellBufferMe` (`Cam.cpp`) is the smoothing helper for angles and distances: the value moves towards
  its target with a top speed and an acceleration step, both scaled by the time step (time step capped at 10 here).
  Angles wrap at 180 degrees. This gives the "lagging, springy" feel instead of a hard snap.
- **[read]** `KeepTrackOfTheSpeed` stores the camera's speed for later use (blur, sound).
- **[read]** Camera shake: `CamShake`, `CamShakeNoPos`, `AddShakeSimple`, `ProcessShake` (explosions, hits).

### 4.3 Not going through walls
- **[read]** The core test is `CCamera::ConeCastCollisionResolve` -> `CCollision::CameraConeCastVsWorldCollision`
  (`Collision\Collision.cpp`). It treats the camera as a **sphere moving from the player to the wanted camera
  spot**.
  1. **One gather step** (`BuildCacheOfCameraCollision`): find every collision shape (buildings, vehicles, objects -
     each can be switched on/off) in the map sectors that the movement box touches. Up to **100 entries**
     (`COL_CACHE_SIZE`) are kept in a cache.
  2. **A binary search** along the line, against that small cache only: try half way; if the sphere hits, move the
     camera closer; if not, try further. It stops when the step is smaller than **0.001** (about 10 steps). Each
     step also shrinks the cache to the shapes that still matter.
  3. The result is the furthest safe distance; the camera is placed there.
  So: one search of the world, then about 10 cheap tests against at most 100 shapes.
- **[read]** Peds who come too close to the camera are **made invisible** for that frame rather than pushing the
  camera (`CCollision::CheckCameraCollisionPeds`, ped cylinder width 1 m). The ped in a car the player is entering
  is ignored.
- **[read]** 28 sets of 6 camera-collision numbers (`gCamColVars[28][6]`), one set per situation (on foot, each
  vehicle type and zoom level, `SetColVarsVehicle`). One of them is the minimum near clip.
- **[read]** `CCamera::CalculateGroundHeight` only re-tests the ground under the camera when the camera has moved
  more than **20 m** since the last test; otherwise it reuses the stored answer.
- **[inferred]** How the follow cameras choose their wanted spot, how fast they swing behind a car, and how they
  react to a hit are in the unreversed functions.

### 4.4 Cutscene cameras
- **[read]** Cutscene cameras are pre-made splines: up to **4 path splines** (`m_aPathArray`) loaded from the
  cutscene file (`CCamera::LoadPathSplines` - stub; `CCutsceneMgr::LoadCutsceneData_postload`), played with
  `TakeControlWithSpline` (jump cut). `SetPercentAlongCutScene` and `FinishCutscene` move along it.
- **[read]** Script cameras: `ProcessVectorMoveLinear`, `ProcessVectorTrackLinear`, `ProcessFOVLerp` move position,
  look-at point and zoom in straight lines over a set time.
- **[read]** Cutscene loading (`CutsceneMgr.cpp`): the cutscene's music is preloaded, the player is hidden and made
  safe, crimes are cleared, rubbish is hidden, car and ped density are saved (to restore later), models are
  requested with "mission required, keep in memory". Limits: 50 cutscene objects, 8 particle effects, 50 hidden
  items, 50 attachments, 20 special cutscene model slots (`MODEL_CUTOBJ01` to `MODEL_CUTOBJ20`). Loading is
  wrapped in `CTimer::Suspend/Resume`.

---

## 5. Missions and scripting

### 5.1 The script machine
Files: `Scripts\TheScripts.h/.cpp`, `Scripts\RunningScript.h/.cpp`, `Scripts\Commands\*.cpp`. **[read]**
- All game rules for missions are in one compiled file, `data\script\main.scm`, a **bytecode** for a small virtual
  machine. Each instruction is a 16-bit command number plus typed arguments. Commands are grouped in hundreds;
  27 handler tables (`s_OriginalCommandHandlerTable`).
- **Memory, fixed at start:** script space = **200 000 bytes** for the main script (code + global variables,
  `MAIN_SCRIPT_SIZE`) + **69 000 bytes** for the one mission in play (`MISSION_SCRIPT_SIZE`).
- **Up to 96 scripts** run at once (`MAX_NUM_SCRIPTS` = 96). They are kept on two linked lists: active and idle
  (`pActiveScripts`, `pIdleScripts`). Each script has 32 local variables + 2 timers (TIMERA, TIMERB), an
  8-deep call stack, a wake-up time.
- **Only one mission at a time.** The mission script uses a separate block of **1024 local variables**
  (`LocalVariablesForCurrentMission`), cleared each time a mission starts.
- **How much runs per frame.** `CTheScripts::Process` walks the active list once per frame. Each script runs
  **until it says WAIT** (or ends). There is no instruction budget: a counter (`CommandsExecuted`) only counts.
  A script that is "asleep" (its wake time is in the future) costs almost nothing. Mission writers therefore had
  to put a WAIT in every loop. **[read]** `RunningScript.cpp`, `CRunningScript::Process`.
- **Conditions** use an AND/OR counter (`m_AndOrState`, up to 8 conditions), so "if A and B and C" is several
  small commands.
- **Other fixed tables owned by scripts:** 128 script sprites, 128 rectangles, 96 text lines per frame,
  16 spheres, 8 searchlights, 64 task sequences, 20 checkpoints, 32 effect systems, 25 building swaps,
  20 invisibility settings, 20 vehicle models blocked, 40 suppressed vehicle models, 395 used objects,
  200 mission start offsets (`MultiScriptArray`). (`Scripts\TheScripts.h`)

### 5.2 Starting a mission
`Scripts\Commands\MissionCommands.cpp`, `LoadAndLaunchMissionInternal`. **[read]**
1. Pause the clock (`CTimer::Suspend`).
2. Open `main.scm`, jump to the mission's offset (from `MultiScriptArray[missionId]`), read up to 69 000 bytes
   into the mission block.
3. Wipe the 1024 mission locals, start a new script at the block, mark it `m_UsesMissionCleanup` and
   `m_ThisMustBeTheOnlyMissionRunning`, set `bAlreadyRunningAMissionScript`.
4. Resume the clock.
So a mission is **streamed from disc** when it starts; only one is in memory at a time.

- **Mission text** works the same way: `Text\Text.cpp`, `CText::LoadMissionText` - the main text table is always
  loaded; **one mission's text table** is loaded on top of it, replacing the previous one.

### 5.3 Ending a mission and cleaning up
- **[read]** `CMissionCleanup` (`MissionCleanup.h/.cpp`): a fixed list of **75 entries**. Every ped, car, object,
  particle effect, group, task sequence, decision maker, searchlight, checkpoint or texture dictionary that a
  mission creates is added (`AddEntityToList`, done by the create commands when `m_UsesMissionCleanup` is set, see
  `HandleEntityMissionCleanup` in `Scripts\Commands\CharacterCommands.cpp`).
- **[read]** `MARK_CHAR_AS_NO_LONGER_NEEDED` (and the car/object versions) hands the thing back to the open world:
  the ped becomes a normal "game" ped (`ePedCreatedBy::PED_GAME`), the mission ped count drops, and if he drives a
  heli or plane he is sent flying off to a far point (`CTheScripts::CleanUpThisPed`). The population system then
  removes him when out of sight.
- **[inferred]** `CMissionCleanup::Process` (the actual clean-up at mission end) is a stub; from the data, it walks
  the 75 entries and releases each one the same way.
- **[read]** Death or arrest during a mission: `CRunningScript::DoDeathArrestCheck` clears the on-mission flag and
  jumps the mission back to its "failed" branch.
- **[read]** `CMissionCleanup::CheckIfCollisionHasLoadedForMissionObjects` runs every frame: mission things placed
  before their ground has streamed in are frozen (`m_bIsStaticWaitingForCollision`) until it has.

### 5.4 How missions and the open world share one world
**[read]** unless noted:
- **Who made this ped:** every ped records its creator: `PED_GAME`, `PED_MISSION` (or replay) (`Entity\Ped\Ped.h`,
  `ePedCreatedBy`). Population code never deletes mission peds; it deletes game peds when they are far or out of
  view. The same rule exists for cars.
- **Turning the world down:** scripts can set ped and car density (`SET_PED_DENSITY_MULTIPLIER` in
  `Scripts\Commands\GameCommands.cpp`; the cutscene code saves and restores `CCarCtrl::CarDensityMultiplier` and
  `CPopulation::PedDensityMultiplier`), switch roads and pavements off in an area (`SWITCH_ROADS_OFF`,
  `SWITCH_PED_ROADS_OFF` in `Scripts\Commands\PathCommands.cpp`), block or suppress car models, and take control
  from the player (`SET_PLAYER_CONTROL`).
- **Pad flags** for "player is safe": `bPlayerSafe`, `bPlayerSafeForCutscene`, phone call, skip-to-destination
  (`Pad.h`); every action query checks `DisablePlayerControls`.
- **Scripts get the world's news:** each frame, after scripts run, every mission ped's highest event is recorded
  for the script (`RecordEventForScript`), so a mission can ask "was my ped shot?" without searching.
- **Mission handles, not pointers.** Scripts hold numbers: pool index shifted left by 8 bits + a small "generation"
  byte (`Core\Pool.h`, `GetRef`, `GetAtRef`). If the slot is reused, the old handle no longer matches, so a mission
  cannot touch the wrong ped by mistake.

### 5.5 Script "brains" - small scripts attached to things
- **[read]** `ScriptsForBrains.h`, `StreamedScripts.h`: 70 brain entries, 82 streamed scripts. A brain is a small
  script tied to a ped model, a ped generator or an object model (e.g. a casino table). When such a thing appears,
  its brain script is **streamed in like a model** and started; an object's brain activates within a radius
  (default 5 m, `m_ObjectBrainActivationRadius`). Up to 150 entities can wait for their brain to load
  (`MAX_NUM_ENTITIES_WAITING_FOR_SCRIPT_BRAIN`).
- This is how side activities live in the open world without a mission running.

---

## 6. Events - how the world tells peds what happened
Folder `Events\`, plus `World.cpp`, `EntityScanner.cpp`, `DecisionMakers\`. **[read]** unless noted.

- **A global notice board.** When something loud happens - a gunshot (`Weapon.cpp`), a car on fire, a stolen cop
  car, a hit-and-run, a jump landing, a panicking ped (19 places in total) - the code posts **one** event on the
  global group (`GetEventGlobalGroup()->Add`). It does not search for listeners.
- **Delivery once per frame.** At the start of `CWorld::Process`, each moving ped gets a copy of each global event
  (`CEventGlobalGroup::AddEventsToPed`), then the board is emptied (`Flush`).
- **Cheap filter first.** Each event type has `AffectsPed`. Example, gunshot (`Events\EventGunShot.cpp`): ignore
  if the shooter is in my group, if I am dead or the player, if I am a cop already chasing someone else; heard
  within **45 m** (mission peds use their own sight range); a silenced shot only counts if the shot is in front of
  me and a line-of-sight test passes. So the expensive line test runs only for the few peds who pass the cheap
  tests.
- **Small inbox per ped.** Each ped has an event group of **16 slots** (`TOTAL_EVENTS_PER_EVENTGROUP`). Extra
  events are dropped. The whole game has an event pool of **200** (`Pools.cpp`).
- **Priorities.** Each event type has a fixed priority (examples: damage 65, gunshot 35, dead ped seen 15, quiet
  sound 8). The ped handles only the **highest** one (`CEventHandler::HandleEvents`, `Events\EventHandler.cpp`),
  compared with what it is already reacting to.
- **Responses are data.** What a ped does for each event is read from decision files (`m_empty.ped`,
  `m_norm.ped`, `m_tough.ped`, `m_weak.ped`, `m_steal.ped`, `RANDOM.ped`, `MISSION.grp`) by
  `CDecisionMakerTypesFileLoader`; 20 decision-maker types. Designers tuned reactions without code.
- **Ripple effects are delayed.** "Tell my friends" and "tell my group" go into queues of **8** entries each, with
  a delay of 300-800 ms (`InformFriendsEventQueue.cpp`, `InformGroupEventQueue.cpp`). This spreads the work and
  looks natural.
- **What each ped sees.** Each ped keeps the **16 nearest** peds and 16 nearest vehicles, sorted by distance,
  found by scanning only the map sectors inside its hearing/seeing range (`CEntityScanner::ScanForEntitiesInRange`).
  The list is refreshed every 17th update (`CTickCounter`, period 16). Event scanners (`CEventScanner`: potential
  collisions with cars and objects, acquaintances, attractive peds, nearby fire) work from these lists, each on its
  own timer; the first scan starts at a random time 0-3 s after the ped is made, so peds do not all scan on the
  same frame. **[inferred]** `CEventScanner::ScanForEvents` is a stub; its timers are read, its exact intervals are
  not.
- **Sound level.** `CEventGlobalGroup::GetSoundLevel` adds up the loudness of current events at a point; used by
  stealth and reactions.

---

## 7. Pickups, garages, save, stats, HUD, radar, input, cheats

### 7.1 Pickups
`Pickups.h/.cpp`, `Pickup.h/.cpp`. **[read]**
- One fixed array of **620** pickups. Each pickup is only **32 bytes**; its position is stored as three 16-bit
  numbers with 1/8 m precision (`CompressedLargeVector`, `CompressedVector.h`).
- A pickup only has a real 3D object when the camera is within **100 m** (`CPickup::IsVisible`); otherwise it is
  just a record.
- Time-sliced: 1/32 of the list is checked for showing/hiding per frame, 1/6 for collection.
- 20 "collected" memories, 16 on-screen pickup messages. Hidden during cutscenes and widescreen.

### 7.2 Garages and stored cars
`Garages.h/.cpp`, `Garage.h/.cpp`, `StoredCar.h`. **[read]**
- **50** garages, **20** safe houses x **4** stored cars. A stored car is a **64-byte record** (model, colours,
  upgrades, etc.), not a live car. Cars are rebuilt from the record when the player comes back.
- Each frame every garage runs its state machine (`CGarage::Update` - stub, **[inferred]** door states, car
  checks). Every 16 frames one garage is tidied (more carefully if within 40 m of the camera).

### 7.3 Save game
`GenericGameStorage.h/.cpp`, `C_PcSave.h/.cpp`. **[read]**
- **8** save slots. Each save is a **fixed size of 202 748 bytes** (`SIZE_OF_ONE_GAME_IN_BYTES`), written through
  a **50 KB work buffer** with a running byte checksum at the end.
- The file is a row of **28 blocks**, each starting with the tag "BLOCK": simple variables, scripts, pools, garages,
  game logic, paths, pickups, phone info, restart points, radar, zones, gangs, car generators, ped generators, audio
  script objects, player info, stats, set pieces, streaming, ped types, tags, IPLs, shops, gang wars, stunt jumps,
  entry/exits, radio tracks, user 3D markers. Each system saves and loads its own block.
- **The scripts block** saves the whole global-variable part of script space (in parts of 51 200 bytes), the 70
  script brains, the on-mission flag, building swaps and invisibility settings. **[inferred]** Saving happens only
  at safe houses between missions (that rule is in the script, not in code), so no mission state needs saving.
- Pool saving (peds, vehicles, objects) is a stub (`Pools.cpp`, `SavePedPool` etc.). **[inferred]**

### 7.4 Stats
`Stats.h/.cpp`, `Enums\eStats.h`. **[read]** Two flat arrays: **82 float stats** and **223 integer stats**, numbered
by one enum. Plus mission attempts (100), favourite radio stations (14), peds killed by type (32), 59 "reaction"
thresholds (`StatReactionValue`) that make the world react to stats (fat, muscle, respect), and 128 stat-change
messages. `CGameLogic::Update` refreshes respect and sex appeal each frame.

### 7.5 HUD and radar
`Hud.h/.cpp`, `Radar.h/.cpp`, `Messages.h`. **[read]** unless noted.
- The HUD is drawn last in the frame, in immediate 2D (`CHud::Draw`). Many parts are still stubs (`DrawPlayerInfo`,
  `DrawWanted`, `DrawHelpText`, `DrawSubtitles`, `DrawMissionTimers`, `DrawVitalStats`, `DrawCrossHairs`).
- Messages are small fixed queues: 8 brief messages, 20 previous briefs, 7 big messages (one per style), a 128
  character big-message buffer.
- **Radar map is streamed.** The world map is **12 x 12 tiles**, each **500 m** square (covering 6 km). Only the
  **3 x 3 tiles around the player** are kept in memory (`CRadar::StreamRadarSections`); the rest are dropped.
- Blips: **175** radar traces (`MAX_RADAR_TRACES`), 64 blip sprites.

### 7.6 Input (`CPad`)
`Pad.h/.cpp`, `ControllerState.h`. **[read]**
- Every device (keyboard, mouse, joystick) is turned into **one virtual PS2-style pad state** (`CControllerState`).
  Each pad keeps `NewState` and `OldState`, so "just pressed" is "down now, up last frame".
- Game code never reads keys. It asks for **actions**: `GetJump`, `JumpJustDown`, `GetDuck`,
  `CollectPickupJustDown` ... Each action checks `DisablePlayerControls` first (cutscene, phone, script lock).
- 2 pads (2-player mode). A 10-frame steering buffer (`SteeringLeftRightBuffer`) for smoothing and for the drunk
  effect (`SetDrunkInputDelay`).

### 7.7 Cheats
`Cheat.h/.cpp`, `Enums\eCheats.h`. **[read]**
- About **92** cheats. Every key press goes into a 30-character rolling string (`m_CheatString`). After each press,
  the last 6 to 29 characters are hashed (`CKeyGen::GetKey`) and compared with a table of hashes
  (`m_aCheatHashKeys`). A match toggles the cheat and increments the stat "times cheated". No string of cheat names
  is stored, only hashes. Disabled during cutscenes.

### 7.8 Other fixed-size world systems (for scale)
**[read]** 60 fires (`FireManager.h`), 16 explosions (`Explosion.h`), 16 bullet traces, 32 skidmarks, 44 falling
glass panes, 64 coronas, 32 point lights per frame, 48 stored + 48 permanent + 48 static shadows (ped shadows only
within 15 m), 32 checkpoints, 32 projectiles, 8 ropes, 6 birds, 325 road blocks + 16 script road blocks, 500 car
generators, 10 hospital/police restart points.

---

## 8. Effects (particles) and audio

### 8.1 Effects
Folder `Fx\`. **[read]**
- Effects are **data**: each effect is a "blueprint" (`FxSystemBP_c`) read from a file, with emitters and
  primitives. Blueprints live in **one 1 MB memory block** (`FxMemoryPool_c`), filled front to back and then
  shrunk to what was used (`Optimise`). No per-effect allocation.
- **1000 particle slots in total**, made at start (`FX_MANAGER_NUM_EMITTERS` = 1000, `FxManager.cpp`). Particles
  are taken from a free list and given back; when the list is empty no new particle is born.
- **Off-screen effects are not created**: `FxManager_c::ShouldCreate` tests the effect's bounding sphere against the
  camera frustum.
- **Distance fades the rate**: each emitter has a LOD start and end distance (`LODSTART`, `LODEND` in the file,
  `Fx\FxEmitterBP.cpp`); between them its emission rate falls linearly to zero (`Fx\FxEmitter.cpp`).
- **Quality setting** multiplies every new effect's rate: low 0.5, medium 0.75, high 1.0.

### 8.2 Audio
Folder `Audio\`. **[read]**
- **Event-driven.** Game objects own small "audio entities" (ped, vehicle, weapon, door, collision, explosion,
  fire, police scanner, script, frontend...). Code tells them what happened (`AddAudioEvent`); the audio code
  decides the sound.
- **Virtual voices.** Up to **300 sounds** can "play" at once (`MAX_NUM_SOUNDS`), but only as many as the hardware
  has channels are really heard (at most **64**, `MAX_NUM_AUDIO_CHANNELS`; the game refuses to start sound with 10
  or fewer). Each frame `CAESoundManager::Service` sorts the virtual sounds by **loudness at the listener**; the
  loudest get real channels, the rest are silent but keep their play time. Some sounds are marked "uncancellable"
  and keep their channel.
- **Sound banks are streamed into fixed slots.** `AUDIO\CONFIG\BANKSLOT.DAT` defines a fixed set of slots in one
  buffer; `BANKLKUP.DAT` says where each bank is in the SFX pack files. A bank (up to 400 sounds) is read into a
  slot on request; up to **50 requests** wait in a queue (`Audio\Loaders\AEBankLoader.h`). A slot can hold a whole
  bank or just one sound.
- **Speech without repeats:** a memory of the last **150 phrases** (`s_PhraseMemory`) and a "next allowed time" per
  speech context (`AEPedSpeechAudioEntity.h`). Ped-to-ped conversation checks run every 64 frames.
- **Radio and music** are streamed from disc by the separate audio stream thread.
- Order inside `CAudioEngine::Service`: cutscene track, ambience track, radio, ambient gunfire, collisions, then
  (if not paused) all the entities, then `AESoundManager.Service` sorts and plays.

---

## 9. The overall design patterns that made it fit

1. **Everything has a fixed number.** Pools made once at start (`Pools.cpp`, `CPools::Initialise`): 140 peds,
   110 vehicles, 13 000 buildings, 350 objects, 2 500 dummies, 10 150 collision models, 500 tasks, 200 events,
   140 ped brains, 70 000 single-link list nodes, 3 200 double-link nodes. Every system above has its own fixed
   array (620 pickups, 96 scripts, 1000 particles, 300 sounds...). No memory is allocated during play; nothing
   fragments; when a pool is full the game says no (e.g. `RemoveCarsIfThePoolGetsFull`).
2. **Managers, not objects that run themselves.** Each system is a manager class with `Init`, `Update`,
   `Shutdown`, `Save`, `Load`, called from one place (`CGame`). The order of the frame is one readable list.
3. **Only what moves is updated.** The moving list; parked things drop off it. Pickups, garages and car
   generators are records until the player is near.
4. **Work is spread over frames** with the frame counter and staggered offsets (51 places).
5. **Loading comes first.** If streaming takes 4 ms, new peds and cars wait.
6. **Cheap test, then expensive test.** Events: distance and group first, line of sight last. Camera: gather 100
   shapes once, then test only those. Effects: frustum test before creating.
7. **Data, not code, for content.** Missions in bytecode, ped reactions in decision files, effects in blueprint
   files, sound bank layout in .dat files, text in tables, cutscenes in files with spline cameras.
8. **One at a time.** One mission in memory, one mission text table, 3 x 3 radar tiles, one cutscene.
9. **Small records.** Compressed 16-bit positions for pickups, 64-byte stored cars, 32-byte pickups, handles
   instead of pointers for scripts.
10. **Clean hand-over between mission and world.** Creator tags on peds, the 75-entry mission clean-up list, the
    "no longer needed" command.
11. **Measure the frame.** `CLoadMonitor` timers on AI, collision and streaming.

---

## 10. Lessons for Coronado's rebuild (concrete)

1. **Write the frame order down as one function in C++** - our own `CGame::Process`: input -> streaming (timed) ->
   scripts/missions -> world (AI, physics, collision) -> camera -> cosmetic systems -> audio -> render. Keep it a
   readable list. Camera after the world, always.
2. **Fix the budget for loading.** Time the streaming step each frame. If it is over a limit (SA used 4 ms on a
   300 MHz chip; on the Snapdragon 685 start with **3 ms**), skip spawning new walkers and cars that frame.
3. **Clock rules from SA:** one time-step unit; clamp the step (SA: max 60 ms) so a hitch slows the world
   instead of teleporting it; never let one frame advance mission time by more than 300 ms; suspend the clock
   around any blocking load; slow motion = one time-scale number. For Godot, physics runs at a fixed rate, so
   apply the same clamp to our C++ logic step and to mission timers.
4. **Sub-steps only for fast things.** SA gave extra collision checks only to fast vehicles (about one per
   0.2 m for the player's car). Do the same in our car code instead of raising the global physics rate.
5. **Moving list.** Keep a list of things that are awake. A parked car, a still prop, a sitting NPC is asleep
   and costs zero. Wake on touch, event or nearness.
6. **Time-slice by default.** Every non-urgent update (pickups, garages, car spawners, ped scans, ambient checks,
   weather, sound zones) gets a "1/N per frame" slice with its own offset. Make a small helper and use it everywhere.
   Our 4 big cores help, but the A73s are slow per frame at 30 fps; slicing is cheaper than threads.
7. **Fixed pools for everything in C++,** sized from the phone budget: decide now how many NPCs, cars, props,
   pickups, effects, sounds, events. Refuse politely when full. No allocation during play.
8. **Missions as data with one runner.** We have 39 missions. Do not hard-code each in C++. Give them a small
   script format (or a data-driven state machine) that: runs each mission until it waits; holds one mission in
   memory at a time; loads the mission's text table with it; registers every thing it creates in a **clean-up
   list**; hands things back to the open world with a "no longer needed" call; tags every NPC/car with its creator
   (world or mission) so the crowd system never deletes mission people.
9. **World controls for missions:** density multipliers, "switch roads/pavements off in this box", block car
   models, take player control, freeze mission props until their ground has loaded. These six cover most of what
   SA's missions needed from the world.
10. **Events through one notice board.** Gunshots, crashes, fires, a ped panicking: post once, deliver once per
    frame to awake NPCs, each NPC filters cheaply (distance, group) before any ray test, keeps a small inbox
    (16) and reacts only to the top priority. Delay "tell my friends" by 0.3-0.8 s. Put reactions in data files.
    This fits the NEW CROWD design directly.
11. **NPC sensing:** each NPC keeps its 16 nearest peds and cars, refreshed every ~16 frames with a random start
    offset, from our existing grid (we already have a street graph and sectors). Never let NPCs search the world
    on their own.
12. **Camera:** follow SA's wall method - one gather of nearby collision shapes into a small list (100), then a
    binary search with a sphere along the player-to-camera line against that list (about 10 tests). Hide NPCs
    who come too close to the lens instead of moving the camera. Smooth with a speed-limited approach, not a pure
    lerp. Cache the ground height under the camera and re-test only after 20 m. Cutscenes: spline cameras made in
    advance.
13. **Pickups and garages as records.** Store collectables as small records (16-bit positions are enough for our
    map size); make the real Godot node only within ~100 m. Store the player's cars as small records too.
14. **Save game: fixed blocks, one per system,** each system saves itself, with a version and a checksum. Save
    only between missions (at safe places) so we never save mission state.
15. **Input as actions,** with one "controls disabled" mask checked inside each action (cutscene, phone, script).
    Our touch controls then plug in as one more device that fills the same virtual pad.
16. **Effects:** one particle budget for the whole game (SA: 1000 on PC; for Adreno 610 start far lower and
    measure); do not create effects outside the view; fade emission rate with distance set per effect; a quality
    multiplier (0.5 / 0.75 / 1.0) for weak phones.
17. **Audio:** many virtual voices, few real ones, chosen each frame by loudness at the listener; speech memory to
    avoid repeats; sound banks loaded into fixed slots; music and radio streamed. Godot's audio buses can hold the
    real voices; the choosing should be ours.
18. **Radar/minimap:** tile it and keep only the 3 x 3 tiles around the player loaded.
19. **Init in stages and memory tags per system,** so we can see on the phone which system uses how much of the
    4 GB (most of which Android will not give us).
20. **Handles, not pointers,** in mission code and saves (index + generation), so a reused slot can never be
    mistaken for the old one.

---

## 11. What the code could not tell us

- **The real camera behaviour.** `CCamera::Process`, `CamControl`, `CCam::Process`, `Process_FollowPed_SA`,
  `Process_FollowCar_SA`, `CameraColDetAndReact`, `ImproveNearClip`, `TryToStartNewCamMode` are stubs. How the
  follow cameras pick their distance and height, how fast they swing behind the car, and how the 6 numbers in each
  `gCamColVars` set are used, is not in the reversed code.
- **Mission clean-up itself** (`CMissionCleanup::Process`) and **script shutdown** (`ShutdownThisScript`) are stubs.
- **The garage state machine** (`CGarage::Update`) and **ped/vehicle/object pool saving** are stubs.
- **The exact event-scan intervals** (`CEventScanner::ScanForEvents` is a stub); only the timers and the 16-entry
  lists are visible.
- **The ped collision sub-step rule** (`CPed::SpecialEntityCalcCollisionSteps`) is a stub.
- **Several HUD parts** (player info, wanted stars, help text, subtitles, mission timers, crosshairs) are stubs.
- **What the missions actually do** lives in `main.scm`, which is not in this repository (it is game data). The
  rules "save only at safe houses", "WAIT in every loop", and how many scripts run at once in practice come from
  the script, not the code.
- **PS2 numbers.** This code is the PC version. The PS2 version's pool sizes, frame limit, effect budgets and
  audio channel counts were different and smaller; the code does not show them. `CLoadMonitor`'s grade (OK / MED /
  HIGH) is computed but unused on PC; on PS2 it probably cut work, but that is a guess.
- **The original frame cap.** The reconstruction sets 30 fps (`APP_MAX_FPS`); whether the shipped PC game used
  25 or 30 is not settled by the code.
- **Real timings.** The code has no profiles; I cannot say how many milliseconds each system took on the PS2.
