# GTA San Andreas study, part 02: the world, streaming, rendering and memory

Written 2 Dec 2026 for the Coronado rebuild. Source: the fan reconstruction "gta-reversed" (PC version 1.0 of the game).
All file paths below are relative to:
`C:\Users\yasin\NewMap\.claude\worktrees\r11\OUT\ref\gta-reversed\source\game_sa\`

How to read the marks:
- **[Read]** = I read this in reversed code. The function body is there and it is the real logic.
- **[Inferred]** = the function is a stub (it only calls the original game's address) or not reversed. I guess from names, data layouts and callers.

No code is copied here. Only names and numbers.

Two warnings before we start:
1. This is the **PC** game, not the PS2 game. Some PC numbers are bigger (for example the streaming memory is set to 50 MB on PC). The *methods* are the same ones that fitted the PS2. Where the code shows an older, smaller number I say so.
2. Counts of real content (how many triangles, how many models, real draw distances) live in the game's data files, not in the code. I give the *limits* the code sets, not the real totals.

---

## 1. The big picture in ten lines

- The map is a 6 km x 6 km square. It is cut into a grid of **50 m cells** for normal things and a coarser grid of **200 m cells** for far-away "LOD" models.
- Every building, prop, car and person sits in the list of every cell it touches.
- Each frame the camera's view is "painted" onto the grid. Only cells under that painted shape are looked at.
- Each thing has one draw distance. Near things fade in. Far things are replaced by a cheap stand-in model (a "LOD").
- The cheap stand-ins for the whole map are always known. The detailed versions are loaded from disc only near the player.
- Loading is driven by what the camera sees. Things straight ahead load first.
- There is one memory limit. When it is reached, the game throws away things behind the camera first.
- Collision (the invisible shapes you walk on) is loaded separately, by area, ahead of a moving car.
- If the ground under the player is not loaded in time, the game stops the clock and loads it. It never lets you fall.
- Almost everything is a fixed-size table. Nothing grows during play.

---

## 2. CStreaming: the loader

Files: `Streaming.h`, `Streaming.cpp`, `StreamingInfo.h`, `CdStreamInfo.cpp`, `constants.h`.
Almost all of `Streaming.cpp` is reversed.

### 2.1 One big table of everything that can be loaded **[Read]**

- Every loadable thing has one number. The numbers are laid out in blocks (`eResourceFirstID` in `Streaming.h`, sizes in `constants.h`):
  - models (DFF): 20,000 slots (ids 0 to 19,999)
  - texture dictionaries (TXD): 5,000
  - collision files (COL): 255
  - instance/placement files (IPL): 256
  - road-path files (DAT): 64
  - animation files (IFP): 180
  - car recordings (RRR): 475
  - streamed scripts (SCM): 82
  - Total: **26,316** entries.
- Each entry is a `CStreamingInfo` of only **20 bytes** (`StreamingInfo.h`): where it is on disc, its size, its state, a few flags, and links for two lists. So the whole table is about 514 KB.
- States (`eStreamingLoadState`): not loaded, requested, reading, finishing (second half of a big file), loaded.
- Flags (`eStreamingFlags`): game-required, mission-required, keep-in-memory, priority request, loading-scene.
- Two lists are threaded through the same table: the **requested list** and the **loaded list**. No extra memory is used for the lists.
- The disc archive is read in **2,048-byte sectors** (`STREAMING_SECTOR_SIZE`). Up to **8** archive files (`TOTAL_IMG_ARCHIVES`); the PC game opens `GTA3.IMG` and `GTA_INT.IMG` (`CStreaming::InitImageList`).

### 2.2 How a request is made **[Read]**

`CStreaming::RequestModel`:
- If you ask for a model, the game also asks for its texture dictionary, and its animation file if it has one.
- A texture dictionary can have a **parent** dictionary (shared textures). Asking for the child also asks for the parent (`CTxdStore::GetParentTxdSlot`).
- If the model is already loaded, it is moved to the **front** of the loaded list. So the loaded list is kept in "most recently wanted first" order. This is what makes the later clean-up work like "least recently used".
- A "priority request" raises a counter (`ms_numPriorityRequests`). While any priority request is waiting, normal requests are ignored by the reader.

### 2.3 How files are read from disc **[Read]**

`CStreaming::RequestModelStream`, `CStreaming::GetNextFileOnCd`, `CStreaming::LoadRequestedModels`, `CStreaming::ProcessLoadingChannel`, `CdStreamInfo.cpp`:
- Reading happens on a **second thread** (`CdStreamThread` in `CdStreamInfo.cpp`). The main thread only asks for a read and later checks if it is done.
- There are **2 channels** (two buffers). While one buffer is being filled from disc, the other one is being turned into game objects. This is double buffering.
- **Disc order matters.** `GetNextFileOnCd` does not pick the "most important" file. It picks the requested file that sits **next on the disc after where the read head is now**. This avoids seeking, which was very slow on a PS2 DVD.
- One read takes up to **16 files that sit one after another on the disc**, as long as they fit in the buffer. So the people who built the archive put things that are used together next to each other.
- To spread CPU cost, one read will not take **two people models in a row**, and will not take **a car after a car or a big file** (over 200 sectors = about 400 KB).
- The buffer size is set from the biggest single file in the archive (`CStreaming::Init2`). A file bigger than half the buffer is a "big file". It is read by channel 0 alone, and it is turned into game objects in **two halves on two different frames** (`LOADSTATE_FINISHING`, `CStreaming::FinishLoadingLargeFile`). This is time-slicing of a heavy load.
- Turning the bytes into objects (`CStreaming::ConvertBufferToObject`) happens on the **main thread**.

### 2.4 The memory limit and how it is kept **[Read]**

- One number: `ms_memoryAvailable`. The header comment gives the original static value as **25,600,000 bytes (25.6 MB)**. `CStreaming::Init2` sets it to **50 MB** on PC. A text file `stream.ini` can override it (`memory` or `devkit_memory`, in kilobytes; `CStreaming::ReadIniFile`). Whether 25.6 MB was the PS2 value I cannot prove from code. **[Inferred]**
- The same file sets how many car models to keep: `desiredNumVehiclesLoaded`, set to **22** in `Init2`.
- Before each file is turned into objects, `CStreaming::MakeSpaceFor` is called with the file's size. If the memory in use plus the new file would pass the limit, it frees memory **until it fits**. So the limit is enforced **at load time, file by file**.
- The order of freeing, in `MakeSpaceFor` then `CStreaming::DeleteRwObjectsBehindCamera`:
  1. `RemoveLeastUsedModel`: walk the loaded list from the oldest end. Remove the first model, texture dictionary, animation or script that nobody is using now.
  2. If that fails: `DeleteRwObjectsBehindCamera`. It looks at the camera direction. It walks the cells **behind** the camera, from **10 cells (500 m)** back to **2 cells (100 m)** back, across a strip 21 cells wide. It deletes the drawable copies of buildings, objects and "dummies" there and unloads their models.
  3. Then the same strip, but deleting things that are **not on screen** (outside the view).
  4. Then texture dictionaries nobody uses (`RemoveReferencedTxds`).
  5. Then `RemoveLeastUsedModel` again in a loop.
- `RemoveLeastUsedModel` also throws away **people models** (if more than 4 loaded) and **car models** (if more than 7 loaded outdoors, more than 4 indoors). When the camera is **more than 50 m above the ground**, it throws away people and cars **first**, because you cannot see them from up there.
- Things are never deleted while being drawn this frame (`m_bImBeingRendered`), or if marked "don't delete" (`m_bStreamingDontDelete`), or if the player is standing on them (`m_pContactEntity`).
- When a new car model arrives and 22 are already loaded, the game tries to drop an old one. If it cannot, it **throws the new one away** instead (`ProcessLoadingChannel`).

### 2.5 A second limit: live drawable copies **[Read]**

- Every building that currently has a drawable copy is in a list, `ms_rwObjectInstances`, sized **12,000** (`Init2`).
- When an entity is drawn, its link moves to the front (`CStreaming::RenderEntity`). So this list is in "most recently drawn" order.
- If the list is full, the oldest copy that is not being drawn is deleted (`CStreaming::AddEntity`).
- `DeleteLeastUsedEntityRwObject` deletes copies that are off screen, in another area, or more than **50 m past their draw distance**.

### 2.6 What is always kept in memory **[Read]**

- Everything loaded at boot (before streaming starts) is marked **game-required** and is never removed (`Init2`).
- Special collision shapes for car parts (door, bumper, bonnet, wheel, body parts) are marked loaded at start.
- Animation files asked for by a model are loaded with **keep-in-memory**.
- The far "LOD" buildings: once drawn, their entities are marked "don't delete" (`CEntity::SetupBigBuilding` in `Entity/Entity.cpp`). They leave memory only through `CStreaming::RemoveBigBuildings` (used by `Game.cpp` on special resets).
- IPL and COL files are requested with **priority + keep-in-memory**.

### 2.7 What is asked for each frame: `CStreaming::Update` **[Read]**

- If the camera is **less than 50 m above the ground**: ask for every model within a radius around the camera (`AddModelsToRequestList`). The radius is **80 m outdoors, 40 m indoors**. Cells fully inside the circle are taken whole; cells on the edge are checked thing by thing (inside the square, and inside the smaller of the thing's draw distance and 80 m).
- If the camera is **50 m or more above the ground** (flying): only ask for the far LOD models within the far clip distance (`AddLodsToRequestList`). No detail at all.
- People and cars for the zone are only streamed when the loader is not "very busy" (`IsVeryBusy`: more than **5** files waiting, or the renderer has flagged a "loading priority").
- Collision and placement files are then checked (section 6).
- Every **128 frames** the game checks if boats are needed (water nodes within 80 m).
- The radius prefetch is **skipped** on any frame where the renderer has found a visible thing missing (`CRenderer::m_loadingPriority`). That frame, the missing visible thing gets the disc first.

### 2.8 How it reacts to speed and to camera direction

- **Camera direction [Read]** (`CRenderer::ScanSectorList`, `CRenderer::ScanBigBuildingList`, `constants.h`):
  - A near cell gets "please load now" treatment if it is within **100 m** (`MAX_STREAMING_RADIUS_SQUARED` = 10,000) **or** within **0.36 radians (about 21 degrees)** of the camera heading (`STREAMING_ANGLE_THRESHOLD_RAD`).
  - A LOD cell gets the same if within about **283 m** (`MAX_BIGBUILDING_STREAMING_RADIUS_SQUARED` = 80,000) **or** within **0.7 radians (about 40 degrees)** of the heading.
  - If such a thing is on screen, not hidden behind an occluder, and not loaded, the renderer sets `m_loadingPriority`. That stops the radius prefetch (above) and the people/car streaming until the visible thing is in.
  - Freeing memory starts **behind** the camera (2.4).
- **Speed [Read]**:
  - Placement files: the point used is moved ahead by the car's speed x 80, capped at **40 m** (`CIplStore::LoadIpls`). GTA speeds are in "metres per 1/50 second", so x 80 is about **1.6 seconds ahead**. **[Inferred unit]** Note: the cap only works in the positive direction; a car going in the negative direction is not capped. This looks like an original bug.
  - Collision files: moved ahead by the car's speed x 20, about **0.4 seconds ahead** (`CColStore::LoadCollision`).
  - The renderer also notes when the camera moved more than 16 m or turned (dot product below 0.98) since last frame (`CRenderer::ScanWorld`), but the flag it sets is never used.
- There is **no** explicit "driving fast, lower the detail" rule in the reversed streaming code. The look-ahead and the view-direction priority do that job.

### 2.9 Blocking loads behind a fade **[Read]**

- `CStreaming::LoadScene`: drop all non-essential requests, delete all drawable copies, ask for the big LOD buildings, the placement files, then everything within 80 m, radar pieces, road paths, cop models, and **load it all now** (`LoadAllRequestedModels`). Used for teleports, interiors and restarts, always while the screen is black.
- `LoadAllRequestedModels` loads in a tight loop, at most max(10, 2 x requests) passes.

---

## 3. The world grid: CWorld, sectors, repeat sectors

Files: `World.h`, `World.cpp`, `Sector.h`, `RepeatSector.h`, `Entity/Entity.cpp`, `Core/PtrNodeSingleLink.h`, `Core/PtrNodeDoubleLink.h`.

### 3.1 Sizes **[Read]**

| Grid | Count | Cell size | Holds |
|---|---|---|---|
| Sectors (`ms_aSectors`) | 120 x 120 = 14,400 | 50 m | buildings, "dummies" (placed props that are not yet live objects) |
| Repeat sectors (`ms_aRepeatSectors`) | 16 x 16 = 256 | 50 m, **wrapping** | moving things: cars, people, live objects |
| LOD lists (`ms_aLodPtrLists`) | 30 x 30 = 900 | 200 m | "big buildings" (LODs and anything with a very long draw distance) |

- The world is 6,000 units wide (`MAX_WORLD_UNITS`), from -3,000 to +3,000 on each axis (`WORLD_BOUNDS`).
- A `CSector` is only **8 bytes**: two list heads. A `CRepeatSector` is **12 bytes**: three list heads.
- **Repeat sectors** are a memory trick. There are only 16 x 16 of them for moving things. Cell (x, y) uses repeat cell (x mod 16, y mod 16). So a car at one place and a car 800 m away share a list. Because moving things only matter near the camera, this almost never causes wasted work, and it saves 14,144 sets of lists.
- The lists are linked lists of small nodes from pools: single-link nodes are **8 bytes** (pool of **70,000**), double-link nodes **12 bytes** (pool of **3,200**). Static things use single links (cheap, rarely removed). Moving things use double links (fast to remove when they move).

### 3.2 How a thing is put into the grid **[Read]**

- `CEntity::Add` takes the thing's bounding rectangle. It is added to **every cell the rectangle touches**. So a long building is in several cells.
- "Big buildings" go only into the 200 m LOD grid. Everything else into the 50 m grid.
- Because a thing can be in many cells, each search uses a **scan code**: a 16-bit number that goes up by one for each new search (`CWorld::AdvanceCurrentScanCode`). Each thing remembers the last scan code that saw it, so it is processed **only once per search**. When the counter passes 65,535 it is reset and all things are cleared (`ClearScanCodes`).
- `CEntity::LivesInThisNonOverlapSector` says which single cell "owns" a thing (the one holding its centre), for jobs that must happen once.

### 3.3 Finding things near the player **[Read]**

- All searches (`CWorld::FindObjectsInRange`, `FindObjectsKindaColliding`, line-of-sight tests, explosions, shadows) work the same way: turn the area into a block of cells (`IterateSectorsOverlappedByRect`), walk those cells' lists, use the scan code to skip repeats.
- Only **moving** things are updated each frame. `CWorld::Process` walks only `ms_listMovingEntityPtrs`. A thing that stops moving is taken off that list. Static buildings cost nothing per frame.
- Collision for moving things is solved by up to 1 + 4 extra passes, then "shift" passes, then a thing still stuck is marked stuck (`CWorld::Process`).

---

## 4. Level of detail (LOD)

Files: `FileLoader.cpp`, `IplStore.cpp`, `Renderer.cpp`, `VisibilityPlugins.cpp`, `Models/BaseModelInfo.h`, `Models/LodAtomicModelInfo.h`, `Entity/Entity.cpp`, `constants.h`.

### 4.1 How detailed and cheap models are paired **[Read]**

- Each placed thing in a placement file (IPL) has a **LOD index** (`CFileObjectInstance::m_nLodInstanceIndex`, -1 = no LOD). It points to another placed thing: its cheap stand-in.
- One LOD can stand in for **several** detailed things. The LOD counts its children (`AddLodChildren`).
- The LODs live in the **main** text IPL files that load at boot and stay. The detailed things live in matching binary files called `<name>_stream` inside the archive (`CIplStore::SetupRelatedIpls`). These stream in and out. When they load, each detailed thing looks up its LOD in the main file's list (`IplEntityIndexArrays`, up to **40** such lists).
- So the whole city's **skeleton of LODs is always known**. Only the detail streams.
- A placed thing becomes a "big building" if it has LOD children **or** its draw distance x the LOD multiplier is over **300 m** (`CFileLoader::LoadScene`). Big buildings have **no collision**, go in the 200 m grid, and are never deleted (`CEntity::SetupBigBuilding`).
- If a LOD has exactly **one** child, the LOD borrows the child's collision shape to save memory. If a child owns its own collision, its draw distance is set to **400 m** (`CFileLoader::LoadScene`).

### 4.2 Draw distances **[Read]**

- Each model type has **one** draw distance, set in the object type file (IDE, `CFileLoader::LoadObject`). Lines with a distance under 4 m use an older format. A model with a draw distance under **2 m** is made invisible (`LoadObjectInstance`).
- The real distance used is draw distance x `TheCamera.m_fLODDistMultiplier`. How that multiplier is computed (probably from the field of view and the menu's "draw distance" slider, which goes from **0.925 to 1.8**, default **1.2**, `Frontend/MenuManager_Input.cpp`, `MenuManager.cpp`) is not in reversed code. **[Inferred]**
- Constants in `constants.h`:
  - `MAX_LOD_DISTANCE` = **300 m**: the near scan stops here.
  - `MAX_LOWLOD_DISTANCE` = **150 m**.
  - `MAX_FADING_DISTANCE` = **20 m**: the fade band.
  - `MAX_STREAMING_DISTANCE` = **50 m**: a model starts loading 50 m **before** it would be drawn.
- **Height changes the LOD distance** (`CRenderer::ConstructRenderList`): above **80 m** camera height, the big-building distance scale (`ms_lowLodDistScale`) grows from 1.0 to **2.2** at 250 m. It is also multiplied by a value from the time cycle (`m_fLodDistMult`), so a weather/area box can push LODs further.
- Outside the map edge, the LOD multiplier grows up to **x2** at 1,000 m beyond the edge (`CTimeCycle::CalcColoursForPoint`).
- People: detail switch at 60 m, fade at 70 m (x LOD multiplier). Cars: detail level 0 at 70 m, level 1 at 150 m, multi-pass effects to 45 m (x the "generation" multiplier). Small car parts culled at 20 m, big parts at 50 m (`CVisibilityPlugins::SetRenderWareCamera`). These are stored as squared distances that are then **doubled**, so in practice each is about 1.41 times the number written.

### 4.3 How the switch is hidden **[Read]**

1. **Fade-in.** When a model is drawn for the first time, its alpha (opacity) starts low and goes up by **16 per frame** until 255 (`CBaseModelInfo::IncreaseAlpha`, called from `CEntity::PreRender`). About **16 frames** (half a second at 30 fps). The alpha is stored **per model type**, not per placed thing.
2. **Fade-out at the edge.** `CVisibilityPlugins::CalculateFadingAtomicAlpha`: alpha = (draw distance + 20 m - distance) / fade band. The fade band is 20 m, or for things with no LOD and a draw distance over 150 m, (draw distance / 15) + 10 m.
3. **The LOD waits for its children.** This is the key trick (`CRenderer::SetupMapEntityVisibility`, `CRenderer::ProcessLodRenderLists`):
   - When a detailed child is drawn at full alpha, it tells its LOD "one of your children drew" (`AddLodChildrenRendered`).
   - After the scan, each LOD checks: did **all** my children draw at full alpha? If yes, the LOD is not drawn. If **any** child is missing (not loaded yet, or still fading in), the **LOD is drawn instead**, and the missing child is requested.
   - So the player never sees a hole. The cheap model stays until every detailed piece is fully in.
4. **Depth push.** LODs are drawn last, with the camera's depth shifted by **-100** (`CRenderer::RenderEverythingBarRoads`, `zShift`). While a LOD and its child overlap during a fade, the LOD loses the depth fight and does not flicker through.
5. **Fading things are sorted.** Anything with alpha below 255 goes into a distance-sorted list and is drawn after solid things (`CVisibilityPlugins::InsertEntityIntoSortedList`).
6. **Day and night models.** "Time" models (`MODEL_INFO_TIME`, up to 169 types) have an on-hour and off-hour and an "other" model (for example lit windows at night). The swap waits until the other model is loaded (`SetupEntityVisibility`).

### 4.4 How the far city is drawn **[Read]**

- The far city is just the **big buildings** (LODs) in the 200 m grid, scanned over the **full** far clip distance, while the near 50 m grid is scanned only to **300 m** (`CRenderer::ScanWorld`).
- The far clip distance and fog start come from the **time cycle** table per hour and weather, and from up to **20** time cycle boxes placed on the map (`CTimeCycle`, `m_fFarClip`, `m_fFogStart`, `m_aBoxes`). Above 200 m camera height, a far clip over 1,000 m is pulled toward **1,000 m** (fully at 500 m).
- The real far clip values are in data (`timecyc.dat`), not code.
- There is room for **50 "super LODs"** (`MAX_VISIBLE_SUPERLOD_PTRS`) but nothing fills it in the reversed code. A third, coarser tier was planned or dropped. **[Inferred]**
- Water outside the map is drawn as up to **70** extra 500 m blocks to the horizon (`CWaterLevel`).

---

## 5. CRenderer: what gets drawn

Files: `Renderer.h`, `Renderer.cpp`, `Occlusion.h/.cpp`, `Occluder.h/.cpp`, `ActiveOccluder.cpp`, `CullZones.h/.cpp`, `VisibilityPlugins.h/.cpp`, `Entity/Entity.cpp`, `../app/app_game.cpp`.

### 5.1 One frame **[Read]** (`CRenderer::ConstructRenderList`)

1. Check tunnel zones at the camera: draw tunnel things, outside things, or both (`CCullZones::FindTunnelAttributesForCoors`).
2. Work out "in the sky" (player in a vehicle more than 50 m above ground) and the height LOD scale.
3. Prepare occluders (`COcclusion::ProcessBeforeRendering`, 5.3).
4. Scan the world (`ScanWorld`):
   - Build the camera's view shape (a pyramid). Cut the near part at 300 m.
   - Project its corners onto the **50 m** grid and fill that shape (`CWorldScan::ScanWorld`; this filler is a **stub**, so how it rasterises the shape is **[Inferred]**: it calls `ScanSectorList` for each cell covered).
   - Do the same on the **200 m** grid with the full far plane, calling `ScanBigBuildingList`.
5. For each thing in a covered cell, once (scan code), decide one of four results (`eRendererVisibility`): **visible**, **culled** (in range but off screen or occluded), **invisible** (too far, wrong area, wrong time), **stream me** (should be drawn but not loaded).
6. Fix the LOD lists (4.3).

### 5.2 What is culled and how **[Read]**

- **Distance**: draw distance x multiplier, against the bounding radius + far clip (`SetupMapEntityVisibility`).
- **Area**: each thing has an area code (0 = outside world, others = interiors). Things not in the current area are skipped (`IsInCurrentArea`).
- **Frustum**: a bounding-sphere test against the view (`CEntity::GetIsOnScreen` uses `TheCamera.IsSphereVisible`). A finer box test exists (`GetIsBoundingBoxOnScreen`).
- **Occluders** (5.3).
- **Tunnels** (5.4).
- **Time of day** for time models.
- **Back faces**: on by default; models can turn it off.

### 5.3 Occluders **[Read]**

- Occluders are **hand-placed invisible boxes** (the `OCCL` section of placement files, `CFileLoader::LoadOcclusionVolume`, `COcclusion::AddOne`).
- Limits: **1,000** map occluders, **40** interior occluders, at most **28 active** per frame (`Occlusion.h`).
- Each occluder is stored in **18 bytes** (`COccluder`): positions and sizes as 16-bit numbers in quarter metres, angles as 8-bit numbers.
- Occluders are kept in two linked lists: **near** (within **250 m** of the camera, `COccluder::NearCamera`) and **far**. Each frame the far list is walked **at most 16 steps** (`NUM_OCCLUDERS_PROCESSED_PER_FRAME`). Time-slicing again: a far occluder may take a few frames to become near.
- Near ones are projected to screen. An occluder whose screen centre is nearer than -150 or further than 300 is skipped (`ProcessOneOccluder`). Its outline becomes up to a few screen lines (`CActiveOccluder`).
- An occluder that is itself hidden behind a nearer occluder is dropped (`OccluderHidesBehind`).
- A thing is occluded if its centre and then **all** sampled corners of its bounding box, on screen, are inside an occluder's outline **and** behind it (`CEntity::IsEntityOccluded`). It is conservative: if in doubt, draw.
- Occluded things that are not loaded are **not** given loading priority. So hidden things do not steal disc time.

### 5.4 Cull zones **[Read]**

- Hand-placed boxes with flags (`eZoneAttributes` in `CullZones.h`): camera close-in, stairs, no rain, no police, load collision, tunnel, tunnel transition, fewer peds, fewer cars, military zone, extra air resistance, and so on. Up to **1,300** attribute zones, **40** tunnel zones, **72** mirror zones.
- Tunnel zones split the world into "tunnel" things and "outside" things (`m_bTunnel` on each placed thing). Inside a tunnel the outside city is not drawn at all.
- The flags at the camera and at the player are re-read only every **8 frames**, on different frames (`CCullZones::Update`).
- The old "visible from this zone" lists of GTA III and Vice City are gone. The streaming header keeps an unused leftover (`ms_lastCullZone`, "RemoveModelsNotVisibleFromCullzone is gone").

### 5.5 The per-frame lists **[Read]** (`Renderer.h`, `VisibilityPlugins.h`)

| List | Size |
|---|---|
| visible things (`ms_aVisibleEntityPtrs`) | 1,000 |
| visible LODs (`ms_aVisibleLodPtrs`) | 1,000 |
| visible super LODs | 50 (unused) |
| invisible things with effects (lights, skid marks) to update | 150, within 30 m (200 m for cars leaving skid marks) |
| sorted alpha lists: things / underwater / draw-last / atomics / boat atomics | 200 / 100 / 50 / 20 / 20 |

- The LOD work lists live in a shared scratch buffer (`PC_Scratch`), not in their own memory.
- Draw order (`RenderScene` in `../app/app_game.cpp`): clouds and sky, **roads first**, then everything except roads, then LODs (pushed back in depth), then breakable glass, then underwater fading things, water, then fading things sorted far to near.
- Roads are drawn first, probably so the ground fills the depth buffer early and hides what is behind it. **[Inferred reason]**
- Alpha test value **140** outside (`RenderEverythingBarRoads`): leaves and fences use cut-outs, not blending.

---

## 6. Files and baking: what was done offline, what at load

Files: `FileLoader.cpp`, `IplStore.cpp`, `IplDef.h`, `tBinaryIplFile.h`, `FileObjectInstance.h`, `Collision/ColStore.cpp`, `Collision/ColAccel.h/.cpp`.

### 6.1 The file kinds **[Read]**

- **IDE** (item definitions, `CFileLoader::LoadObjectTypes`): one line per model type: id, model name, texture dictionary, draw distance, flags. Time objects add on/off hours.
- **IPL** (item placements, `CFileLoader::LoadScene`): sections `inst` (placed things), `cull`, `occl`, `zone`, `grge` (garages), `enex` (entrances/exits), `pick` (pickups), `cars` (car generators), `jump` (stunt jumps), `tcyc` (time cycle boxes), `auzo` (audio zones), `path`, `mult`.
- **COL** (collision, `CFileLoader::LoadCollisionFile`): many models' collision packed in one file. Four versions (`LoadCollisionModel`, `Ver2`, `Ver3`, `Ver4`).
- **gta.dat / level file** (`CFileLoader::LoadLevel`): lists `IMG`, `COLFILE`, `IDE`, `IPL`, `TEXDICTION`, `MODELFILE`, `HIERFILE`.

### 6.2 Baked offline **[Read]**

- The **streamed** IPL files (`_stream`) are **binary** (`bnry` header, `tBinaryIplFile`). Each placed thing is a fixed **40-byte** record (`CFileObjectInstance`): position, rotation (quaternion), model id, flags (area code, tunnel, underwater, "redundant stream"), LOD index. Car generators too. No text parsing during play.
- Main IPL files (the LOD skeleton, zones, occluders, cull zones) are **text**, read once at boot.
- The **archive** (IMG) has a directory with each file's sector offset and size, read once (`LoadCdDirectory`). The order of files on disc was chosen offline.
- Collision files are copied **straight into memory** in one block with the header (`LoadCollisionModelVer2`: "one alloc"); pointers are fixed up from offsets. No conversion.
- Collision **face groups** (spatial buckets of triangles with a box each) were built offline (`bHasFaceGroups`).

### 6.3 Worked out at load time **[Read]**

- At first boot the game loads **every** COL file and every streamed IPL once, just to learn their bounding boxes, then unloads them (`CColStore::LoadAllCollision`, `CIplStore::LoadAllRemainingIpls`). The PC version caches the result in `MODELS\CINFO.BIN` so later boots skip this (`CColAccel`).
- Boxes are then **grown**: COL areas by **120 m** (`BoundingBoxesPostProcess`), IPL areas by **200 m**, or **350 m** if the file holds anything with a draw distance over 150 m (`CIplStore::LoadIpl`, `isLarge`).
- Both stores put the boxes in a **quad tree** of depth 3 over the map (`IplTreeNode`, `ColTreeNode`).
- "Big building" status, LOD child counts, LOD collision sharing (4.1).
- Collision triangle **planes** (normals) are not stored on disc. They are worked out **only when needed** and kept for only the **50** most recently used collision models (`CCollision::CalculateTrianglePlanes`, `ms_colModelCache` in `Collision/Collision.cpp`).
- Placed things whose only rotation is a turn around the vertical axis get **no 4x4 matrix**: just a position and a heading (`CFileLoader::LoadObjectInstance`, threshold 0.05 on the tilt parts of the quaternion; `CSimpleTransform`, 16 bytes).

### 6.4 When placement and collision files stream **[Read]**

- IPL (`CIplStore::LoadIpls`, `SetIfIplIsRequiredReducedBB`): requested when the (speed-shifted) point is inside the grown box shrunk by 160 m. So, in practice, within about **40 m** of the file's real contents (190 m for "large" files). Unloaded when outside.
- COL (`CColStore::LoadCollision`): requested when inside the area grown by 120 m (or within 40 m when checked for other areas). Also loaded around every **mission** person and car, so a chased car does not fall through the world.
- **Guarantee** (`CIplStore::EnsureIplsAreInMemory`, `CColStore::EnsureCollisionIsInMemory`): if the player is within about **10 m** of a needed file that is not loaded, the game shows "LOADCOL", **stops the clock** (`CTimer::Suspend`) and loads it immediately.
- Road paths: the map is **8 x 8 path areas of 750 m**; areas within **350 m** of the player are loaded, checked roughly every half second (`CPathFind::UpdateStreaming` in `PathFind.cpp`).

---

## 7. Collision data

Files: `Collision/ColModel.h`, `Collision/CollisionData.h`, `Collision/ColSphere.h`, `ColBox.h`, `ColTriangle.h`, `ColTrianglePlane.h`, `ColSurface.h`, `CompressedVector.h`, `Collision/Collision.cpp`, `Collision/ColPoint.cpp`.

### 7.1 Shapes and sizes **[Read]**

| Piece | Bytes | Notes |
|---|---|---|
| `CColModel` | 48 | bounding box + bounding sphere + which COL file + flags + pointer to data |
| `CCollisionData` header | 48 | counts and pointers |
| sphere (`CColSphere`) | 20 | centre, radius, surface |
| box (`CColBox`) | 28 | min, max, surface |
| line / disk | 32 / 36 | car suspension lines |
| triangle (`CColTriangle`) | **8** | three 16-bit vertex numbers, a material byte, a light byte |
| vertex (`CompressedVector`) | **6** | three 16-bit numbers in **1/128 m** (about 8 mm steps, range about ±256 m) |
| triangle plane (`CColTrianglePlane`) | 10 | normal as 16-bit numbers in 1/4096, plus offset and orientation; worked out on demand |
| surface (`CColSurface`) | 4 | material, piece (body part / car part), lighting |

- Counts are 16-bit: at most **65,535** triangles, spheres, boxes per model; lines at most 255.
- A collision model can also carry a separate **shadow mesh** (triangles for drawing shadows on, `m_pShadowTriangles`).
- Pools: **10,150** collision model slots (`CColModelPool`), **255** COL files.

### 7.2 Cheap tricks in collision **[Read]**

- **Lighting from collision.** Each triangle carries a light byte with a day and a night value (`tColLighting`). People and cars standing on it are lit by it (`CRenderer::SetupLightingForEntity` uses `GetLightingFromCol`; `ColPoint.cpp` blends day and night with the global day/night balance). So a car under a bridge darkens without any real light.
- **Surface type** drives sounds, tyre grip, footsteps and **grass** (section 9).
- Car-part collision (door, bonnet...) uses shared temporary shapes, always loaded.

### 7.3 Triangle counts **[Inferred]**

The code does not say how many collision triangles the map has. That is in the data.

---

## 8. Interiors

Files: `EntryExit.cpp`, `EntryExitManager.cpp`, `IplStore.cpp`, `Game.cpp`, `Interior/*.h`, `Interior/*.cpp`, `Streaming.cpp`.

There are **two** interior systems.

### 8.1 Hand-made interiors in separate "areas" **[Read]**

- Every placed thing has an **area code** (8 bits in the placement record). Area 0 is the outside world. Interiors use other codes.
- Interior placement files are named and flagged as interiors (`IsIPLAnInterior`: `gen_int1` ... `gen_int5`, `gen_intb`, `savehous`, `stadint`, `int_la`, `int_sf`, `int_veg`, `int_cont`, `levelmap`). Interiors sit at a height of **900 m or more**, high in the sky, out of the way of the city. Placement loading has a special rule for that height (`CIplStore::SetIplsRequired`), and `CPopulation::PopulateInterior` treats any point below 900 m as "not in an interior". **[Read]**
- Doors are **entrance/exit markers** (`enex` section, `CEntryExit`). Walking in:
  1. Fade to black over **0.5 or 1 second**.
  2. Change the current area. Visible things in the old area are given a temporary area code (`SetAreaCodeForVisibleObjects`).
  3. Stop the clock, ask for what is in front of the exit door (`RequestObjectsInDirection` builds a view pyramid from the exit point and angle), run `LoadScene`, run the procedural interior manager, run `LoadScene` again if it added furniture.
  4. Teleport the player, set the interior's own sky colour if any (`StartExtraColour`), fade in.
- Inside, `CGame::CanSeeOutSideFromCurrArea` is false. Then: streaming radius **40 m instead of 80 m**, no LOD scanning, no map occluders (only the 40 interior ones), and a small set of interior people models (`StreamPedsForInterior`).

### 8.2 Procedural furnished interiors **[Read for the manager; Inferred for the furnishing]**

- Some building models have an "interior" effect box (a 2D effect, `C2dEffectInterior`). It marks an empty room inside: house, shop or office (`eInteriorGroupType`).
- `InteriorManager_c::Update`: each frame, find buildings within **100 m** with such boxes, but only those where the **camera or the player is inside the building's bounding box** (`IsInteriorEffectVisible`). Keep at most **8** boxes within **20 m**, nearest first (`PruneVisibleEffects`).
- Fixed pools: **8** interiors, **8** interior groups, **16** people per group, **32** interior objects (`InteriorManager_c.h`); **9** furniture groups, **128** sub-groups, **512** furniture items (`FurnitureManager_c.h`).
- Furniture comes from `data\furnitur.dat` (`FurnitureManager_c::LoadFurniture`): GROUP, SUBGROUP (min/max width and depth, "can go in front of a window", "tall", "stealable"), ITEM (model, id, min/max **wealth**, max angle).
- The interior's id is made from its position, so the **same room gets the same furniture every visit** (`m_interiorId` in `Update`). **[Read]**
- The furnishing itself (`FurnishBedroom`, `FurnishKitchen`, `FurnishLounge`, `FurnishOffice`, `Shop_FurnishAisles`, tile functions like `ResetTiles`, `GetRandomTile`, `CheckTilesEmpty`, `SetCornerTiles`) is **not reversed**. From the names: the room floor is a grid of tiles; edges, corners and centre are filled by rules; tiles are marked used. **[Inferred]**
- When the player leaves, the group is torn down and returned to the pool.

---

## 9. Plants, water, time cycle, weather, clock: the cheap tricks

### 9.1 Grass and small plants **[Read]** (`PlantMgr.h/.cpp`, `GrassRenderer.cpp`, `Plant/PlantLocTri.h`, `PlantSurfPropMgr.h`, `PPTriPlantBuffer.h`)

- **No grass is placed by hand and none is stored.** Grass grows on **collision triangles** whose surface type says "plants here" (`CPlantSurfPropMgr`, **57** surface property sets).
- Each chosen triangle becomes a `CPlantLocTri` with its corners, a **random seed** and plant counts. Each frame the blades are **re-generated from the seed** (`CGrassRenderer::GenPointInTriangle`), so they are always in the same place but use no memory.
- Limits: **256** plant triangles, **40** cached collision models, radius **100 m**, alpha fade from **3 m to 60 m**, batches of **32** plants (`MAX_PLANTS`).
- **Time-sliced**: each frame only triangles whose number mod 8 equals the frame's slot are added or removed (`_ProcessEntryCollisionDataSections_AddLocTris`, `skipMask`). Face groups let it skip far parts of a big mesh at once.
- Wind bending is one global value. Plant colour follows the time cycle's ambient colour.
- "Procedural objects" (small rocks, junk) are placed the same way out to **340 m** (`PROC_OBJECTS_MAX_DISTANCE`, `Plant/ProcObjectMan.cpp`).

### 9.2 Water **[Read for layout; wave maths are stubs]** (`WaterLevel.h/.cpp`)

- The whole state's water is **1,021 vertices, 301 quads and 6 triangles** (`m_aVertices`, `WaterQuads`, `WaterTriangles`).
- It is indexed in a **12 x 12** grid of **500 m** blocks (`WATER_BLOCK_SIZE`).
- Only near the camera (about **±48 m**, `DETAILEDWATERDIST`) is the water cut into a fine grid for waves; big polygons are split above **168 m** (`BigPolySize`).
- The wave height functions are stubs. **[Inferred]**: waves are sums of a few sine waves (the wave multiplier tables have 8 entries).

### 9.3 Time cycle **[Read]** (`TimeCycle.h/.cpp`)

- One table: **8 time points** (0, 5, 6, 7, 12, 19, 20, 22 hours) x **23 weathers**. For each: ambient colours, sky top and bottom, sun colours and size, shadow strengths, far clip, fog start, cloud colours, water colour, LOD multiplier, post effects.
- Each frame, the colours at the camera are blended between the two nearest time points and between the old and new weather, then adjusted by up to **20** local boxes (`CalcColoursForPoint`).
- Interiors can force an "extra colour" set (`StartExtraColour`).

### 9.4 Weather and clock **[Read]** (`Weather.cpp`, `Clock.cpp`, `Game.cpp`)

- Weather is always a blend of **two** states, old and new. The blend value is simply "how far through the current game hour we are" (`CWeather::Update`, `InterpolationValue`). Rain, fog, heat haze, sandstorm, wind are each just 0-to-1 numbers derived from that blend.
- Clock: **1,000 ms per game minute** (`CClock::Initialise(1000)`), so a game day lasts **24 real minutes**.
- "Under a tunnel" and "under water" are also 0-to-1 numbers that dim things.

### 9.5 Day and night lighting of buildings **[Read]** (`Pipelines/CustomBuilding/CustomBuildingDNPipeline.cpp`)

- Buildings have **two sets of baked vertex colours**, one for day and one for night. One global number, the day/night balance, blends them (`NVCPipelineProcess`, `m_fDNBalanceParam`).
- No real-time lights touch the city. Street lamps are glow sprites ("coronas") and baked colours.
- Blending is done once per model type per frame (`PreRenderUpdate` in `CEntity::PreRender`, "has been pre-rendered" flag per model).

---

## 10. Pools: fixed sizes

### 10.1 Main pools **[Read]** (`Pools.cpp`, `CPools::Initialise`)

| Pool | Size |
|---|---|
| Peds (people) | 140 |
| Ped intelligence | 140 |
| Vehicles | 110 |
| Buildings | **13,000** |
| Objects (live, movable props) | 350 |
| Dummies (placed props not yet live) | 2,500 |
| Collision models | 10,150 |
| Single-link list nodes | 70,000 |
| Double-link list nodes | 3,200 |
| Entry info nodes | 500 |
| Tasks | 500 |
| Events | 200 |
| Point routes / patrol routes / node routes | 64 / 32 / 64 |
| Task allocators | 16 |
| Ped attractors | 64 |

### 10.2 Other fixed tables **[Read]**

- Model info: **20,000** ids; stores of 14,000 plain models, 70 damageable, 169 time models, 51 weapons, 92 clumps, **212** vehicle types, **278** ped types, 100 2D effects (`Models/ModelInfo.h`).
- Texture dictionaries: 5,000 (`TxdStore.cpp`). IPL files: 256. COL files: 255.
- Full 4x4 matrices: only **900** for the whole game (`CPlaceable::NUM_MATRICES_TO_CREATE`). When they run out, the **oldest owner loses its matrix** and goes back to position + heading (`CPlaceable::AllocateMatrix`, `RemoveMatrix`).
- Live drawable copies of buildings: 12,000. Loaded people models at once: **8** (`TOTAL_LOADED_PEDS`). Car models: 22 wanted, 50 maximum (`MAX_VEHICLES_LOADED`).
- Buildings loaded in one main IPL: up to **4,096** (`gpLoadedBuildings`).
- Pools that get close to full are trimmed: every 8 frames (on different frames for peds and cars), if fewer than **8** free slots remain in the ped or vehicle pool, the game removes **one** ped or car (`CPopulation::RemovePedsIfThePoolGetsFull`, `CCarCtrl::RemoveCarsIfThePoolGetsFull`). Surprisingly, it removes the one **closest** to the camera (cars: the closest one that is deletable, not locked, not "interesting"). This is an emergency valve, not the normal clean-up.

### 10.3 Object sizes in memory **[Read]** (`VALIDATE_SIZE` lines)

- A placed building or dummy (`CBuilding`, `CDummy`, `CEntity`): **56 bytes**. The 13,000 buildings fit in about 0.7 MB.
- Its position part (`CPlaceable`): 24 bytes; position + heading only (`CSimpleTransform`): 16 bytes; a full matrix (`CMatrixLink`): 84 bytes.
- A model type (`CBaseModelInfo`, `CAtomicModelInfo`): 32 bytes.
- A live object (`CObject`): 380 bytes. A person (`CPed`): 1,948 bytes. A car (`CAutomobile`): 2,440 bytes.
- All placed copies of one model **share** its geometry; each copy only gets a small clone record and a frame (`CAtomicModelInfo::CreateInstance`, `RpAtomicClone`).

---

## 11. Time-slicing: spreading work over frames **[Read]**

The game does many jobs only on some frames. A selection (file, job, rate):

| Job | Rate | File |
|---|---|---|
| Re-read cull zone flags (camera / player) | every 8 frames each, on different frames | `CullZones.cpp` |
| Boats needed? | every 128 frames | `Streaming.cpp` |
| Load more zone cars | every 64 frames | `Streaming.cpp` |
| Prune old references | every 64 frames | `World.cpp` |
| Remove fallen peds / cars | every 8 frames, on different frames | `World.cpp` |
| Trim ped / car pools | every 8 frames | `Population.cpp`, `CarCtrl.cpp` |
| Far occluders checked | 16 per frame | `Occlusion.cpp` |
| Grass triangles | 1/8 of them per frame | `PlantMgr.cpp` |
| Pickups (620 of them) | 1/32 per frame | `Pickups.cpp` |
| Road blocks | 1/16 per frame | `RoadBlocks.cpp` |
| Path area streaming | about every 512 ms | `PathFind.cpp` |
| Audio zones | every 16 frames, or after moving 20 m | `Audio/AudioZones.cpp` |
| Weather lightning check | every 16 frames | `Weather.cpp` |
| Water flow | every 32 frames | `WaterLevel.cpp` |
| Garages | every 16 frames | `Garages.cpp` |
| Car AI route checks | every 8 frames | `CarAI.cpp` |
| Big file conversion | split across 2 frames | `Streaming.cpp` |
| Model fade-in | 16 frames | `Models/BaseModelInfo.h` |

Note the pattern: jobs with the same period use **different frame numbers** (2 and 6, 1 and 5, 3 and 5, 19, 106...). So they do not all land on the same frame and cause a spike.

---

## Lessons for Coronado's new world

These are concrete. Each one names what SA did and what we should do in our C++ runtime (GDExtension) and bake tools.

1. **Two grids, one for detail, one for far.** SA: 50 m cells for detail, 200 m cells for LODs, 4 times coarser. We should keep our detail cells small (about the size of one block or street piece) and our far-world cells about 4 times bigger. A thing goes in every cell it touches, with a per-search counter (scan code) so it is handled once.
2. **A "shared lists for moving things" grid.** SA uses only 16 x 16 wrapped cells for cars and people. Our traffic and crowd (CityTraffic, CityCrowd) can use a small wrapped grid too, instead of one list per city cell.
3. **The LOD must wait for all its children.** This is the most important rule for our tier pops. SA never hides a cheap model until every detailed piece it stands for is loaded **and** fully faded in; if one is missing, the cheap model stays and the missing one is requested. Our streamer should count "children drawn at full opacity" per far tile and only then hide it.
4. **Fade in over about half a second, and push the LOD back in depth.** SA: +16 alpha per frame, about 16 frames; LODs drawn with a depth shift so they lose any depth fight. On the Adreno 610, prefer a dithered (screen-door) fade over real blending, which costs overdraw; but keep the same timing and the same "LOD behind" rule.
5. **Start loading 50 m before the draw distance.** SA's `MAX_STREAMING_DISTANCE`. Our tier radii should have a load ring outside the show ring.
6. **Load what the camera faces first.** SA: inside about ±21 degrees of the view (±40 degrees for far tiles), or very close, loads first; if anything visible is missing, the general radius prefetch stops that frame. Our streamer should sort its queue by "visible and missing" first, then by angle to the camera heading, then by distance.
7. **Look ahead by speed, for collision and placement data separately.** SA: collision about 0.4 s ahead, placements about 1.6 s ahead, capped at 40 m. We should do the same for the car (fix SA's bug: cap the look-ahead in all directions).
8. **Never let the player fall.** SA stops the game clock and loads collision if the player is within about 10 m of missing ground, with a "loading" note. Our streamer needs the same last-resort rule: block (behind a short fade if possible) rather than drop the player.
9. **One memory budget, enforced when each file arrives, freed behind the camera first.** SA order: least recently used unused model, then things in cells behind the camera (100 to 500 m back), then off-screen things, then unused textures. Never free what is drawn this frame or what the player stands on. For the 4 GB phone we should pick one number for streamed meshes + textures + collision and keep it with this order.
10. **Keep the far skeleton always resident; stream only detail.** SA keeps all LOD placements known at boot and streams detail in group files by area. Our far world should be one small always-loaded set; our detail cells stream.
11. **Throw people and cars away first when the camera is high.** SA does this above 50 m, and stops all detail streaming above 50 m. Useful for any future high camera or flying.
12. **Bake to binary, read with no parsing.** SA's streamed placements are fixed 40-byte records; collision is copied straight into memory. Our bake (`bake_runtime.gd`) should write fixed binary records that the C++ runtime maps directly, with precomputed bounding boxes per cell (SA even caches them in `CINFO.BIN`).
13. **Order the data on disk by where it is used.** SA reads the next requested file after the read head and batches up to 16 neighbours. On phone flash, seeks are cheap, but **fewer, larger reads** still help. Pack each cell's meshes, textures and collision together in one file.
14. **Limit how much heavy conversion happens in one frame.** SA never converts two people or two cars in one batch and splits big files across two frames. In Godot, file reading can be on a worker thread, but adding nodes to the scene is main-thread work: give it a per-frame budget (for example a fixed number of instances or milliseconds per frame).
15. **Compress collision.** SA: 6-byte vertices (1/128 m) and 8-byte triangles, normals worked out only when needed, cached for 50 models. Our collision data can use 16-bit local coordinates per cell, and should not store what can be recomputed cheaply.
16. **Statics need no full matrix.** SA stores position + heading for upright things and has only 900 full matrices for the whole game. Our baked props and buildings that only turn around the vertical axis can be stored as position + one angle (and drawn through MultiMesh, which already shares the mesh).
17. **Fixed pools, and trim before full.** SA has fixed numbers for everything and, as an emergency valve, removes one ped or car whenever fewer than 8 slots are free (we should remove the farthest unseen one, not SA's closest). Our crowd and traffic should have fixed caps sized for the Snapdragon 685 and the same "trim when nearly full" rule, never growth.
18. **Hand-placed occluder boxes, few at a time.** SA: up to 1,000 boxes, near list within 250 m, at most 28 active, far list walked 16 per frame, conservative test. Our dense downtown blocks are perfect occluders. Godot has its own occlusion culling, but it costs CPU; a small hand-placed set of boxes per block, tested on the CPU against far tiles and props, may be cheaper. Measure both on the phone.
19. **Grass from the ground's surface, re-made from a seed.** SA stores no grass: it grows on collision triangles of grass surfaces, regenerated each frame from a stored seed, updated 1/8 per frame, faded 3 to 60 m. Our grass and small ground clutter in the hill district can be generated in the shader or a small C++ pass from terrain surface type, with nothing stored per blade.
20. **Bake light, blend day and night with one number.** SA has no real-time lights on the city: two baked vertex-colour sets and one global blend, plus lighting values in collision to shade cars and people under bridges. Our rt shaders could bake day and night light into the buildings and blend with one uniform. Shadow and light cost is the biggest risk on the Adreno 610.
21. **One small table for time and weather.** SA: 8 time points x 23 weathers, blended, with up to 20 local boxes. A small table read once per frame is enough for our sky, fog, far distance and ambient colour.
22. **Interiors as a separate area behind a short fade, with the outside switched off.** SA: area codes, 0.5 to 1 s fade, blocking load, outside world not drawn, streaming radius halved. For our zero-loading walk-in rooms we do not want a fade, but the other half of the lesson stands: once inside, stop drawing and streaming the city beyond what windows show.
23. **Stagger periodic jobs on different frames.** SA gives jobs with the same period different frame numbers. Our C++ systems (crowd, traffic, streamer checks) should do the same so they never all run on one frame.
24. **Water as a few big flat pieces, fine only near the camera.** SA: about 300 quads for the whole state, fine grid within about 48 m. Our sea and bay should be the same: a handful of big pieces, detail only near the camera.

---

## What the code could not tell us

- **The PS2 numbers.** This is the PC game. The PC sets 50 MB of streaming memory; the header records 25.6 MB as the original starting value, and `stream.ini` can override it. The PS2 budget, PS2 texture formats and the PS2 renderer are not in this code.
- **How the camera's view is painted onto the grid.** `CWorldScan::ScanWorld` is a stub. We only know it calls a function for each covered cell.
- **How the LOD distance multiplier is computed.** Its write is not in reversed code. Probably field of view x menu draw distance.
- **Real content counts.** How many models, triangles, LODs, occluders, cull zones and what draw distances the map really uses: these are in the data files (IDE, IPL, COL, `timecyc.dat`, `stream.ini`), which are not in this repository.
- **Real far clip and fog values.** They are in `timecyc.dat`.
- **How the interiors are furnished.** All the furnishing functions in `Interior/Interior_c.cpp` are unreversed stubs. Only the manager, the pools and the data file format are known.
- **Water wave maths and most water rendering.** Several `CWaterLevel` functions are stubs.
- **How the archive order was chosen.** The code exploits disc order but the tool that ordered the files is not part of the game.
- **How LOD models were made** (by hand or by tool), and how their textures were built. Not in code.
- **The "super LOD" tier.** Space for 50 is reserved but nothing fills it in the reversed code; we cannot tell if it was cut or is filled by an unreversed function.
- **Thread priorities and exact timing** of the disc thread, and how long a frame was allowed to spend converting files. Not visible.
