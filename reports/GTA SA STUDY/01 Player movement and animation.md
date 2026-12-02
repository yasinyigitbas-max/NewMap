# GTA San Andreas study, part 1: player and pedestrian movement, animation, collision with the world

Written 2 Dec 2026 from the fan reconstruction "gta-reversed" (folder
`OUT/ref/gta-reversed/source/game_sa` in the r11 worktree). Read only; nothing was built or run.
All paths below are relative to that `game_sa` folder.

## How to read these notes

- The reconstruction is about half finished. A function that is not yet rebuilt is a "stub": it only
  calls the original game's machine code at a fixed address. We cannot read what a stub does.
- Every finding carries one of three marks:
  - **[read]** = read in reversed code.
  - **[read, switched off]** = the code is written but the project has not switched it on yet
    (marked `Reversed = false`), so it may still hold mistakes.
  - **[inferred]** = the function is a stub (or the code is a draft in a comment); the finding is
    deduced from what is around it.
- No code is copied here (it is a reconstruction of a commercial game). Only names and numbers.
- Units: SA counts time in "steps" of 1/50 second (`CTimer::TIMESTEP_PER_SECOND` = 50, `Timer.h`).
  Speeds such as 0.1 mean "metres per 1/50 s" (0.1 = 5 m/s).

---

## 1. The big picture in one paragraph

A walking person in San Andreas is **three balls stacked in a column, floating about half a metre
above the ground, held up by one short line that points down.** The animation decides how far the
person moves each frame (the walk clip carries the distance in its root bone: "root motion"). The
physics only keeps the balls out of walls and finds the floor. There is **no foot fitting to the
ground**. On slopes the whole body leans and the legs are bent by a fixed formula. Far or unseen
people do far less work: their bones are not animated, standing people are not collision-tested
at all, and people out of sight are deleted quickly.

---

## 2. One frame of the world (the order of work)

File: `World.cpp`, `CWorld::Process` (0x5684A0). **[read]**

1. Events are handed to every moving person.
2. **Animation first:** `CEntity::UpdateAnim` for every moving thing (people, cars, objects).
   This also produces the root-motion step for each person (section 4).
3. **Thinking and moving:** `ProcessControl` for every moving thing (the player's on-foot task runs
   here). Things that must wait for another thing (for example a person standing on a moving car)
   are "postponed" and done in a second pass.
4. **Collision:** `ProcessCollision` for every moving thing once, then **up to 4 more passes**, but
   each extra pass only touches things that are still not in a "safe position". Anything still
   unsafe after that is marked "stuck" and tried once more.
5. **Shift (push-out):** `ProcessShift` twice, again only for things still unsafe.
6. **IK chains** (look-at, arm pointing) are updated for everybody: `g_ikChainMan.Update`.
7. Attached people (on bikes, in cars) are placed.

Lesson: the animation runs **before** the physics, and the physics passes are only repeated for
the few things that are in trouble.

---

## 3. The player on foot: stick to movement

### 3.1 The task
File: `Tasks/TaskTypes/TaskSimplePlayerOnFoot.cpp`. **[read]**

- `CTaskSimplePlayerOnFoot::ProcessPed` (0x688810) runs every frame. It resets the move state to
  "still", then picks one of three controllers: ducked (`PlayerControlDucked`), fighting
  (`PlayerControlFighter`) or normal (`PlayerControlZelda`, the name used by Rockstar). Then it
  handles the weapon.

### 3.2 Normal control (`PlayerControlZelda`, 0x6883D0) **[read]**
- The stick gives two numbers (`GetPedWalkLeftRight`, `GetPedWalkUpDown`; the pad range is about
  -128 to +128).
- **Move blend ratio** = length of the stick vector divided by **60**. So a full push gives about
  2.1 ("run"); half a push about 1 ("walk"). With the walk button held it is capped at **1.0**.
- **Wanted heading** = the stick angle minus the camera's angle (`TheCamera.m_fOrientation`). It
  is stored in `m_fAimingRotation`. The body turns toward it later (section 3.4).
- The ratio cannot change faster than **0.07 per step** (= 3.5 per second). This is the only
  acceleration smoothing on the player.
- `CGameLogic::IsPlayerAllowedToGoInThisDirection` can block a direction (used in two-player mode).
- **Sprint:** if the sprint button logic (`CPlayerPed::ControlButtonSprint`, a **stub**) returns
  1.0 or more, the move state becomes `PEDMOVE_SPRINT`. Sprint is refused on surfaces flagged
  "can't sprint on" (`g_surfaceInfos.CantSprintOn`), when sprint is disabled, with heavy weapons,
  or when the person's animation group has no separate sprint clip.
- Then `CPlayerPed::SetRealMoveAnim` (0x60A9C0, **stub**) turns the ratio into walk / run / sprint
  blend weights. **[inferred]**: from the clips it re-applies (`CPlayerPed::ReApplyMoveAnims`
  lists walk, run, sprint, idle, walk-start) it blends those clips by the ratio.
- Jump: `JumpJustDown` starts `CTaskComplexJump` (not while aiming, not with heavy weapons, not in
  first-person camera modes). Duck: `DuckJustDown` starts a duck task.
- It sets `m_pedIK.bSlopePitch` so the body leans on slopes this frame (section 7).

Scripted "go to point" for the player uses fixed ratios: walk **1.0**, run **1.8**, sprint **2.5**
(`CPlayerPed::SetPlayerMoveBlendRatio`, `Entity/Ped/PlayerPed.cpp`). **[read]**

### 3.3 Idle animations **[read]**
`CTaskSimplePlayerOnFoot::PlayIdleAnimations` (0x6872C0): after the pad has been untouched for
**10 s** the "playidles" animation block is streamed in; every **20 s** one of **4** idle clips
(stretch, look at watch, roll shoulder, stretch leg) is played, never the same twice in a row.
The block is released again as soon as the pad is touched. So even the idle clips are loaded
only when needed.

### 3.4 Turning
- Every person has a turn rate `m_fHeadingChangeRate`, default **15.0** (from ped stats,
  `PedStats.cpp`). **[read]**
- The real body angle `m_fCurrentRotation` moves toward `m_fAimingRotation` at that rate inside
  `CPed::ProcessControl` (0x5E8CD0, **stub**). **[inferred]**
- `CPed::CalculateNewOrientation` then simply sets the matrix to a pure yaw of `m_fCurrentRotation`
  (no lean, no roll). **[read]**
- Standing turns use two clips, turn-left and turn-right, blended in at delta 16
  (`CPed::SetMoveAnim`). **[read]**

### 3.5 The rest of the player frame **[read]**
`CPlayerPed::ProcessControl` (0x60EA90, `Entity/Ped/PlayerPed.cpp`) calls `CPed::ProcessControl`
(stub) and then does game things: breath, drunkenness blur, sprint energy, weapon target marker,
head looking toward the camera direction (set a look flag when the camera points more than 30
degrees away from the body), group orders. It sets `bCheckColAboveHead` every frame (see 5.3).

---

## 4. Animation drives the movement (root motion)

### 4.1 The link **[read]**
- When a person is set up, the animation system is given a pointer to the person's
  `m_vecAnimMovingShiftLocal` (a 2D vector) (`Entity/Ped/Ped.cpp`, around the end of
  `SetModelIndex`, field `CAnimBlendClumpData::m_PedPosition`).
- Every animation update writes **how far the root bone moved this frame, in x and y only**, into
  that vector, and removes that distance from the root bone so the body stays centred on the
  capsule ("velocity extraction"). See `Plugins/RpAnimBlendPlugin/RpAnimBlend.cpp`,
  `FrameUpdateCallBackSkinnedWithVelocityExtraction`. Only clips flagged
  `ANIMATION_CAN_EXTRACT_VELOCITY` give movement; sideways movement needs
  `ANIMATION_CAN_EXTRACT_X_VELOCITY`. A loop that wraps around within the frame is handled by
  adding the end-of-clip distance.
- So **the walk speed is the clip's speed**. The physics velocity follows the animation, not the
  other way round. **[inferred]** for the last step: the conversion of this shift into
  `m_vecMoveSpeed` happens in `CPed::UpdatePosition` / `CPed::CalculateNewVelocity` (both
  **stubs**, 0x5E1B10 and 0x5E4C50). Swimming, which is reversed, does exactly this: it builds the
  move speed from `m_vecAnimMovingShiftLocal` times the body's right and forward axes
  (`CTaskSimpleSwim::ProcessSwimmingResistance`). **[read]**
- Many tasks change the shift directly: sliding to a spot (`CTaskSimpleSlideToCoord`), stealth
  kill (caps the step to 0.05 per step), carrying (`CTaskSimpleHoldEntity`), jumping out of a car
  (adds the car's speed). **[read]**
- A draft (commented out) of `CPed::PlayFootSteps` scales the shift down on sand (to 0.2), on wet
  ground (0.3) and on loose ground (0.5) for one special skating ped type. **[inferred, draft]**

### 4.2 Speed variety for the crowd **[read]**
`CPed::SetMoveAnimSpeed` (`Entity/Ped/Ped.cpp`): the playback speed of the walk / run clip is
- **1.0** for mission characters,
- **between 0.8 and 1.2** for random people (a fixed random number per person), so a crowd does
  not march in step,
- **plus the slope pitch, clamped to +-0.3**, so people slow down uphill and speed up downhill.
Because of root motion, a faster clip is also a faster walker. One number gives both.

### 4.3 Walk styles **[read]**
Each person has an animation group `m_nAnimGroup` (man, woman, fat, old, gang, etc.). There are
**118** groups (`NUM_ANIM_ASSOC_GROUPS`, `Animation/AnimManager.h`). The same task code works for
every style; only the clip set changes.

---

## 5. Collision with the world

### 5.1 The body shape **[read]**
File: `Collision/TempColModels.cpp`, `ms_colModelPed1`. Every person uses this one shared model
(`FileLoader.cpp` gives it to every ped model).
- **3 spheres, radius 0.35 m**, centred straight above each other at heights **-0.20, +0.20 and
  +0.60 m** from the person's origin.
- Box from -1.00 m to +0.95 m in height, 0.35 m to each side; bounding sphere radius 1.0 m.
- **2 lines** are reserved: one from the origin **1 m straight down**, one **1 m straight up**.
  Their count is set to **0** when the model is made, so they are switched on only by code that
  needs them.
- The person's origin is **1.0 m above the feet**: new people are placed at ground height + 1.0
  (`CPedPlacement::FindZCoorForPed`, `PedPlacement.cpp`).

So the lowest ball ends **0.55 m below the origin, i.e. 0.45 m above the soles**. The balls never
touch the ground. Kerbs, single steps and stair edges lower than about 0.45 m do not hit the balls
at all.

A second model, `ms_colModelPed2`, has **9 spheres** and is stretched 0.9 m forward (body, arms,
leg, seat). **[inferred]** it is the shape for a person lying down: `CPed::UseGroundColModel`
returns true in the states fall, evasive dive, dying and dead. **[read]** for the states.

A separate **12-sphere hit model** follows the bones (`CPedModelInfo::CreateHitColModelSkinned`,
`AnimatePedColModelSkinned`, `Models/PedModelInfo.cpp`). It is posed only when asked for
(bullets, camera clipping), not every frame. **[read]**

### 5.2 How a person stays on the ground
- **[read]** `CPhysical::CheckCollision` (`Entity/Physical.cpp`, 0x54D920): at the start of each
  collision check a person is set to "not standing" (`bIsStanding` false, `bWasStanding` true) and
  "not standing on anything". The collision itself must then set "standing" again.
- **[read]** The general collision test `CCollision::ProcessColModels` (`Collision/Collision.cpp`)
  tests the moving model's **lines** against the other model's spheres, boxes and triangles and
  returns the nearest hit for each line. So the "ground ray" is not a separate world query: it is
  part of the same collision pass that tests the 3 balls.
- **[inferred]** `CPed::ProcessEntityCollision` (0x5E2530, **stub**) switches the down-line on,
  reads its hit, puts the person 1 m above the hit point, sets `bIsStanding`, the standing-on
  entity, the contact surface `m_nContactSurface` and the ground normal (field `field_578`, which
  the jump code uses as the slope direction). This is also the same scheme as GTA III and Vice City.
- **[read]** While being pushed out (`ProcessShift`) and while climbing, the line is skipped
  (`bSkipLineCol`).
- **[inferred]** The up-line goes with `bCheckColAboveHead`, which the player sets every frame, and
  with `bHeadStuckInCollision`.

### 5.3 How many world tests per person per frame
Counted from the reversed code (`Entity/Physical.cpp`, `World.cpp`):
- **A person who stands still and is not the player: zero.** `CPhysical::ProcessCollision` skips
  the whole check when move speed and turn speed are zero and the person is already standing, and
  simply keeps `bIsStanding` true. **[read]**
- **A walking person:** one collision check (`CheckCollision`). It visits the world sectors
  (50 x 50 m squares; 120 x 120 of them) under the person's footprint. For every building,
  car, object or person whose bounding sphere touches, it runs one `ProcessColModels`: the
  3 balls and the down-line against that thing's shapes. Extra passes happen only if the
  person ends inside something. **[read]**
- The number of sub-steps per frame comes from `CPed::SpecialEntityCalcCollisionSteps`
  (0x5E3E90, **stub**). **[inferred]**: 1 for slow walkers, more for fast falls.
- **No separate ray** for stairs, no sphere-cast, no "can I squeeze" overlap test in normal walking.
  **[read]** for what is visible; **[inferred]** for the stub.
- Extra rays appear only in special moments (section 8): jumping, falling, swimming, stuck.

### 5.4 Push-out **[read]**
`CPhysical::ProcessShiftSectorList`: all contact normals are added up (capped to length 1) and the
person is moved out by the deepest contact times 1.5. For people there are small limits: a very
shallow overlap is ignored, and a person is not pushed upward by soft objects. When a person keeps
hitting a wall, its speed is damped (`PHYSICAL_SHIFT_SPEED_DAMP` per step).

### 5.5 Stairs and slopes
- There is **no step-up code** anywhere in the reversed parts. **[read]** (nothing found)
- Surfaces carry flags from a data file: "stairs" (`SURFACE_STAIRSWOOD`, `SURFACE_STAIRSSTONE`),
  "steep slope", "can't sprint on", "can climb", "skateable" (`SurfaceInfos_c.cpp`). **[read]**
- **Steep slopes are decided by the surface type, not by measuring the angle.** The only reversed
  user is the jump: a jump uphill on a "steep slope" surface is refused
  (`CTaskSimpleJump::StartLaunchAnim`). **[read]** The flag is called `bHitSteepSlope` and is
  described as "surface type" (`Entity/Ped/Ped.h`). **[read]**
- **[inferred]** Stairs work because (a) the balls float 0.45 m above the floor so steps never block
  them, and (b) the down-line simply snaps the person to the new height. The "stairs" surface flag
  is read only by stub code; the camera has its own "stairs" zones (`CCullZones::CamStairsForPlayer`).

### 5.6 Stuck people **[read]**
`CPedStuckChecker::TestPedStuck` (`PedStuckChecker.cpp`): if a person has been "in the air" for
long but has not moved, it tries to put them on the ground with one vertical line, but **only every
8th frame** (offset by the person's random seed). If leaning on a building, it looks for ground
1 m to the left and right with two vertical lines and pushes the person there.

---

## 6. Animation system

Files: `Animation/*`, `Plugins/RpAnimBlendPlugin/RpAnimBlend.cpp`.

### 6.1 Building blocks **[read]**
- `CAnimBlendHierarchy` = one clip. `CAnimBlendSequence` = the keys of one bone in that clip.
  `CAnimBlendAssociation` = one clip playing on one person, with a blend amount, a blend delta
  (fade speed per second), a speed and flags. `CAnimBlendAssocGroup` = a set of clips (a walk style).
- **Clips are kept compressed in memory:** rotation as four 16-bit numbers (scale 4096), time as a
  16-bit number (scale 60), root position as three 16-bit numbers (scale 1024). A compressed key is
  **10 bytes** (16 with position); an uncompressed key is 20 bytes (32 with position)
  (`Animation/AnimSequenceFrames.h`).
- Only bones that move have keys; the root bone is the only one with position keys.
- **Uncompress cache:** clips are unpacked when first played into a cache of **50** clips; the
  least recently used is packed away again (`CAnimManager::UncompressAnimation`, `ms_AnimCache.Init(50)`).
  Some clips can even be played straight from the packed form (`FrameUpdateCallBackCompressedSkinned`).
- Animation files are streamed in blocks (**180** blocks, `NUM_ANIM_BLOCKS`) like models.

### 6.2 Blending **[read]**
- `CAnimManager::BlendAnimation` starts a clip with a fade-in speed and fades out every other clip
  of the same kind (full-body or partial) at the matching speed. Fades are linear per second.
  When a clip reaches zero weight with "auto remove", it is deleted.
- Typical fade speeds: idle 4, walk 1, run 1 (3 when fleeing), turn 16, jump 8, land 100
  (`CPed::SetMoveAnim`, `CTaskSimpleJump`, `CTaskSimpleLand`).
- Partial clips (flag `ANIMATION_IS_PARTIAL`) play on top: gestures, smoking, aiming, the
  stealth-kill "ready" pose.
- **Limit: at most 11 clips are mixed per person per frame** (the work array has 12 slots, one is
  the end mark; `AnimBlendUpdateData::BlendNodeArrays[12]`). In practice 1 to 4.

### 6.3 Walk and run stay in step **[read]**
Clips flagged `ANIMATION_IS_SYNCRONISED` (walk, run, sprint) share one cycle. Each frame the code
works out a blended cycle length (each clip's length divided by its speed, weighted by its blend
amount), and every synced clip moves forward by the same **fraction of its own cycle**
(`RpAnimBlendClumpUpdateAnimations`, `CAnimBlendAssociation::UpdateTimeStep`). A new synced clip
starts at the same fraction as the one already playing (`CAnimBlendAssociation::SyncAnimation`).
So the left foot of the walk and the left foot of the run land together and blending never
"double-steps". The jump uses this phase too: it picks the left-foot or right-foot take-off clip
from the walk phase plus **0.367** (`CTaskSimpleJump::StartLaunchAnim`).

### 6.4 Level of detail for animation **[read]**
`CEntity::UpdateAnim` (`Entity/Entity.cpp`) passes "on screen or not" to the update:
- **Off screen:** only the root bone is worked out (so the person still moves the right distance);
  no other bone is touched, and even the key search is put off until the person is seen again
  (`FrameUpdateCallBackOffscreen`, flag `NeedsKeyFrameUpdate`).
- On screen: full update of all bones.
- IK only runs for people on screen (section 7.2).
- There is **no distance-based animation skipping** in the reversed code (no "every second frame"
  for far people). Far people simply do not exist (section 9).

### 6.5 Skeleton size **[read]**
The bone list has **32** bone IDs (`MAX_BONE_NUM` = 32, `Enums/eBoneTag.h`): root, pelvis, 2 spine,
neck, head, 2 brows, jaw, per arm clavicle / upper arm / forearm / hand / **2 finger bones**, per leg
thigh / calf / foot / toe, belly and 2 "breast" helper bones. The game also keeps **18 named nodes**
for quick access (`ePedNode`, `Entity/Ped/Ped.h`). Fingers are one block of two bones per hand,
not five fingers.

The player model alone gets a small fix every frame: the two "breast" helper bones are set halfway
between the clavicle and the upper arm so the shoulder does not crease
(`CPed::ShoulderBoneRotation`). **[read]**

---

## 7. IK (bending bones by code)

### 7.1 Feet: no foot IK **[read]**
There is **no foot placement on the ground** in SA. What exists is `CPedIK::PitchForSlope`
(`PedIK.cpp`, 0x5FE0E0), run in `CPed::PreRenderAfterTest` when a task asked for it
(`bSlopePitch`):
- The body is tilted by half the slope pitch and shifted forward by 0.75 x sin(pitch); the spine
  is bent by 0.75 of the pitch.
- Each thigh, calf and foot is rotated by a fixed formula (about 30 x pitch, scaled by how bent
  the bone already is in the clip). It is a lean, not a fit: it never measures where the foot is.
- The pitch is clamped to between **-35 and +30 degrees** (eased in, factor 0.9 per frame), the
  roll to **+-45 degrees**; on a sideways slope only the two feet are rolled.
- It is off while swimming, on the jetpack and in the air. For random people it keeps running while
  the stored pitch is not zero.
- **[inferred]** The pitch itself is measured from the ground normal in the stub `CPed::ProcessControl`.

### 7.2 Look-at and arm pointing **[read]**
Folder `Ragdoll/` (the name is misleading, see 7.3) and `Tasks/TaskTypes/TaskSimpleIK*.cpp`.
- One global manager `IKChainManager_c` with a fixed pool of **32 chains for the whole world** and
  **128 bone nodes** (`BoneNodeManager_c`). If the pool is empty, no IK.
- Four slots per person: look-at, right arm, left arm, custom (`Enums/eIKChainSlot.h`).
- A chain is accepted only if the person is **alive and on screen** and within range: **20 m** for
  look-at, **30 m** for arm pointing in couples / passing objects, **100 m** for gun aiming
  (`IKChainManager_c::CanAccept`, `CanAcceptLookAt`). Look-at is refused while a drink or smoke
  partial clip plays.
- Look-at: effector = head, pivot = neck (`CTaskSimpleIKLookAt`). Arm: effector = hand, pivot =
  neck (`CTaskSimpleIKPointArm`).
- The solver (`IKChain_c::MoveBonesToTarget`) does **one pass per frame**: each bone turns a part of
  the way toward the target (its own speed times the chain speed), then joint limits are applied
  (`BoneNode_c::Limit`). It reaches the target over several frames instead of solving exactly.
  The result is faded in and out (`BlendKeyframe`).
- Older, simpler code also exists for guns: `CPedIK::PointGunInDirection` / `RotateTorso` turn
  the torso and arm by yaw and pitch with fixed limits (`ms_torsoInfo`).

### 7.3 Ragdoll folder **[read]**
It holds only `BoneNode_c`, `BoneNodeManager_c`, `IKChain_c`, `IKChainManager_c`, `BoneInfo`.
**There is no physics ragdoll in SA.** Falls and deaths are clips (`CTaskSimpleFall`,
`ANIM_ID_KO_SKID_BACK`, `ANIM_ID_FALL_COLLAPSE`) with the lying-down sphere model.

---

## 8. Jumping, falling, landing, climbing, swimming

### 8.1 Jump (`Tasks/TaskTypes/TaskSimpleJump.cpp`) **[read]**
- Play the take-off clip (left or right foot, by walk phase). When it ends:
- Climb test once (player only, section 8.4). If nothing to climb, a "jump blocked" test:
  **one sphere test** against the world (radius 0.25 m, 0.25 m in front, just above the head) and
  **one collision test** of the body lifted 0.75 m with the balls shrunk to 0.3 m.
- Launch: upward push **8.5** for the player (**4.5** for others), times a fat/muscle factor.
  Forward speed **0.1** walking, **0.10 to 0.17** running, **0.17 to 0.22** sprinting (blended by the
  run / sprint clip weights), plus the speed of whatever the person stood on.

### 8.2 In the air (`TaskSimpleInAir.cpp`) **[read]**
- While going up: nothing but the clip. The player's jump gets a small forward push while slower
  than 0.05.
- While going down: **one vertical line, 4 m down**, per frame (`CWorld::ProcessVerticalLine`),
  unless already standing. If the ground is within **1.3 m**, the person lands.
- A slow fall (between -0.05 and 0) for **10 frames** counts as standing (stops being stuck on
  edges).
- Falling faster than -0.1 switches to the falling clip.
- While gliding up in a jump, the player runs the climb test **every frame** until a ledge is found
  or the climb is marked invalid.

### 8.3 Landing (`TaskComplexInAirAndLand.cpp`, `TaskSimpleLand.cpp`) **[read]**
- Fell fast (lowest vertical speed below **-0.4**): fall over (`KO_SKID_BACK`, 700 ms) and get up.
- Otherwise falling clip: collapse landing. Otherwise: running land if the player is still pushing
  the stick with a ratio above 1.5, else normal land; tired land if the tired idle was playing.
- The land clip starts at fade speed 100 (almost a cut). When it ends, the walk, run and sprint
  clips are reset to time 0 so the next step starts clean.
- Foot contacts in the land clip are fixed times: right foot at **0.1 s**, left at **0.2 s**
  (`LeftFootLanded`, `RightFootLanded`). Footstep sounds come from clip times, not from ground tests.

### 8.4 Climbing and vaulting (`TaskSimpleClimb.cpp`, `TaskSimpleClimb_models.h`) **[read]**
This is the cleverest trick in this study.
- There is **no ray search for ledges.** Instead there are four **fixed sphere patterns**, each a
  little collision model placed at the person:
  - **Climb model: 22 spheres** of radius 0.4 m in a grid in front of the person: 4 at the body
    (heights 1.2 to 2.5 m) and 3 columns at 0.5, 1.0 and 1.5 m ahead, each with 6 heights from 0.4 to
    2.9 m.
  - **Stand-up model: 7 spheres** (radius 0.35) to check there is room to stand on top.
  - **Vault model: 6 spheres** (radius 0.3) to check there is a drop on the far side.
  - **Find-edge model: 16 spheres** (radius 0.3, a 4 x 4 grid) to find the exact edge.
- Each sphere's "surface" field is used as its **index number**. One collision test of the pattern
  against the nearby buildings, objects and cars (`ScanToGrab`, one sweep over the sectors) tells
  which sphere hit first, and the index says where the obstacle is: a hit in the body column or
  the top-near spheres means "too close / blocked", a hit lower down means "a ledge at that height".
  Heavier (fat or muscular) characters reject the highest rows. The hit point and its normal give
  the hand position and the facing; the edge model refines it.
- Total per climb attempt: **2 pattern tests** (climb, then stand-up check), sometimes a third
  (find edge). During the climb, the stand-up and vault tests are run at the stage changes only.
- Hanging and standing positions are fixed offsets from the edge point: hang **0.40 m back, 1.10 m
  down**; at edge 0.40 m back; stand up 0.15 m forward, 1.00 m up; vault 0.50 m forward
  (`ms_fHangingOffsetHorz` and friends). Grab or pull up is chosen by height: if the
  edge is less than **1.4 - 0.3 = 1.1 m** above the person's origin (about 2.1 m above the feet), the
  person pulls up directly; higher edges are grabbed and hung from first
  (`ms_fMinForStretchGrab` = 1.40, `CTaskComplexInAirAndLand::ControlSubTask`).
- Climbing starts **only from a jump** (or jumping out of water). There is no automatic vault while
  running.

### 8.5 Swimming (`TaskSimpleSwim.cpp`) **[read]**
- Water is not collision; it is a height lookup (`CWaterLevel::GetWaterLevel`).
- Swimming movement is also root motion (the stroke clips carry the distance).
- Climbing out uses the same climb test. For computer-controlled swimmers it is tried only
  **once every 128 frames**, spread by each person's random seed.

### 8.6 Ladders **[read]**
There is no ladder system in SA (no ladder code at all).

---

## 9. Cost-saving tricks found

| Trick | Where | Mark |
|---|---|---|
| A standing, non-player person is not collision-tested at all | `CPhysical::ProcessCollision` | read |
| Off-screen people: only the root bone is animated | `RpAnimBlendClumpUpdateAnimations`, `FrameUpdateCallBackOffscreen` | read |
| IK only for people on screen, alive, within 20 / 30 / 100 m; 32 chains for the whole world | `IKChainManager_c::CanAccept` | read |
| Hit model (12 bone spheres) built only on demand | `CPedModelInfo::AnimatePedColModelSkinned` | read |
| Ground found by a line inside the normal collision pass, not by a separate world query | `ms_colModelPed1`, `CCollision::ProcessColModels` | read / inferred |
| Extra collision passes only for things still inside something | `CWorld::Process` | read |
| Nearby-people and nearby-cars lists refreshed every 17th frame, not every frame (16 entries max) | `CEntityScanner::ScanForEntitiesInRange`, period `MAX_NUM_ENTITIES` = 16 | read |
| Stuck repair every 8th frame, climb-out test for AI swimmers every 128th frame, both offset by a per-person random seed | `PedStuckChecker.cpp`, `TaskSimpleSwim.cpp` | read |
| Population housekeeping for objects split over 32 frames | `CPopulation::ManagePopulation` | read |
| Small crowd: at most **25** random people (`MaxNumberOfPedsInUse`); pool of 140 | `Population.cpp`, `Pools.cpp` | read |
| People are removed beyond about **54.5 m** (scaled by settings and when driving); off-screen people beyond **25 m** are removed once they have not been needed for **4 s** (10 s for police) | `CPopulation::ManagePed` | read |
| Clips stored compressed; 50-clip unpack cache; idle clips streamed in only after 10 s of no input | `CAnimManager`, `PlayIdleAnimations` | read |
| Speed variety by clip playback speed (0.8 to 1.2), no extra code | `CPed::SetMoveAnimSpeed` | read |
| AI walkers use few rays: line-of-sight checks only on events (e.g. before chatting or stealing), not every frame | `TaskComplexWanderStandard.cpp`, `PedGeometryAnalyser.cpp` | read |

---

## 10. Lessons for Coronado's new movement

Our current movement costs about 2.2 ms a frame on a Dimensity-8100-class phone (about 5 ms on the
Snapdragon 685) and still looks poor. SA did more with far less. Concrete points:

1. **One collision query per step for walking.** SA's walking person makes one collision check:
   three balls plus one down-line, against whatever its bounding sphere touches. No ground
   sphere-cast, no stairs rays, no squeeze overlaps, no climb search while walking. Our current
   body asks several questions per step. Target: **one shape query (or one down-ray plus one
   body overlap) per step**, nothing else unless the player presses a button.
2. **Float the body, ray the floor.** SA's balls end 0.45 m above the soles. Steps, kerbs and stair
   edges never touch the body; a single down-line snaps the person to the new floor height. That
   is why SA needs no step-up code at all. We can do the same with a short capsule (or 2 to 3
   spheres) above knee height and one down-ray, which also removes our separate stairs rays.
3. **Make stairs ramps in collision.** SA marks stairs and steep slopes as surface types instead of
   measuring them. In our city kit, stair collision can be a smooth ramp with a "stairs" tag; the
   visible steps stay in the mesh.
4. **Let the clip move the body (root motion).** In SA the walk clip's root bone gives the distance
   each frame, and the physics only corrects it. Feet do not slide because speed and clip agree by
   construction. Speed variety for the crowd is just the clip speed (0.8 to 1.2). Slope changes
   speed by up to +-0.3.
5. **Keep walk, run and sprint in one cycle.** Sync the clips by phase (fraction of cycle), as SA
   does, so blending never makes a double step; choose the jump take-off foot from that phase.
6. **No foot IK.** SA never fitted feet to the ground. It leaned the body and bent the legs by a
   fixed slope formula, only when a task asked for it. We have 11 skeleton add-ons, including foot
   IK fitted to the ground and finger work. SA had look-at and arm pointing only, both on screen
   only, within 20 to 100 m, from a shared pool of 32 chains, solved by **one cheap pass per frame**
   that converges over a few frames. Proposal: drop ground foot IK and finger IK for NPCs entirely;
   keep at most a slope lean and a look-at for the player and a few nearby NPCs.
7. **Small skeleton.** 32 bones, two finger bones per hand. Fewer bones means cheaper skinning and
   blending on the Adreno 610.
8. **Off screen = root only.** Do not pose bones of people who are not seen; keep only their movement.
   Do not run IK for them. Do not collision-test people who stand still.
9. **Ledges by a sphere pattern, only on demand.** Climb detection is one test of a fixed pattern of
   spheres (22 of them), each sphere's index telling the height of the ledge, run only when the
   player jumps (and every frame of the jump's rise). Our climb / vault search should run only on
   the jump button (or a short window before a wall), never every frame of walking.
10. **Simple falling.** In the air: one vertical ray down per frame (4 m), land when within 1.3 m.
    Landing and footstep moments are clip times, not ground tests.
11. **Stagger rare work across frames with a per-person seed** (every 8th, 17th, 128th frame), as SA
    does for stuck checks, neighbour lists and swim exits.
12. **Small, close crowd.** SA kept at most 25 random people, removed them beyond about 55 m, and
    removed unseen ones beyond 25 m after 4 s. Our crowd budget can follow the same idea: full
    people only near the camera.

---

## 11. What the code could not tell us

- **`CPed::ProcessControl` (0x5E8CD0) is a stub.** This is the heart of the person's frame. We cannot
  read: how the turn toward `m_fAimingRotation` is done, how the slope pitch is measured, any
  distance- or frame-based skipping of whole people, how `bIsStanding` and the ground are used.
- **`CPed::ProcessEntityCollision` (0x5E2530) is a stub.** The exact ground-line length, the snap
  height, the steep-slope response and the step / stairs handling are inferred, not read.
- **`CPed::UpdatePosition` and `CPed::CalculateNewVelocity` are stubs.** The exact way root motion
  becomes physics speed, and any blending between the two, are inferred.
- **`CPed::SpecialEntityCalcCollisionSteps` and `SpecialEntityPreCollisionStuff` are stubs**: how many
  collision sub-steps a person gets, and how people are let through each other.
- **`CPlayerPed::SetRealMoveAnim` and `ControlButtonSprint` are stubs**: the exact walk / run / sprint
  blend weights from the move ratio, and the sprint tapping rule.
- **`CPed::PlayFootSteps` and `DoFootLanded` are stubs** (a draft exists in a comment).
- The **numbers inside the animation files** (clip lengths, how many keys per second, how many clips in
  total) are data, not code; they are not in this repository.
- **Joint limits for IK** (`BoneNodeManager_c::ms_boneInfos`) are a data table in the original program,
  not shown in the code.
- Real **timings** (how many milliseconds each part took on a PS2) cannot be known from code. The
  code also shows the PC version; the PS2 version may have cut more.
