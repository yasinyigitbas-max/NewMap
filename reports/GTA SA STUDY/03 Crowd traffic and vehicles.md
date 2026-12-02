# 03 Crowd, traffic and vehicles in GTA San Andreas

2 Dec 2026. A study of the fan reconstruction "gta-reversed" (PC version of San Andreas).
Code folder: `C:\Users\yasin\NewMap\.claude\worktrees\r11\OUT\ref\gta-reversed\source\game_sa`.
All paths below are relative to that folder.

## How to read this report

- **[read]** means I read the reconstructed code myself. The numbers are in the code.
- **[inferred]** means the function is still a stub. A stub only calls the original game. It has no readable body. So I guessed what it does from its name, its arguments and the code around it.
- I describe what the code does. I do not copy it. Names of classes, functions and constants are given so a coder can find them.
- This is the **PC** code. The PS2 version may have had smaller pools. The code cannot tell us that.
- Game speed units: the game measures speed in "units per frame". Multiply by 50 to get metres per second (constant `GAME_SPEED_TO_METERS_PER_SECOND` = 50, in `CarCtrl.h`).

---

## 1. The big picture in ten lines

1. People and cars exist only in a ring around the player. Nobody lives far away.
2. A data table says how many people and cars a district should have, for each two hours of the day, weekday or weekend.
3. Each frame the game compares "how many we want" with "how many we have". It adds one or two when short.
4. New people appear just beyond what the camera sees, or close by but behind the player.
5. People out of sight for 4 seconds, and more than 25 m away, are deleted.
6. Most traffic cars do not use physics at all. They slide along the road graph "on rails". They get real physics only when something touches them.
7. Traffic lights are one clock for the whole city. No junction has its own state.
8. A person's "brain" is a stack of small tasks. Events (a gunshot, a hit) can interrupt it. Data files decide the reaction, with probabilities.
9. Expensive checks run on timers: every 17th frame, every 50 ms, every 4th frame. Many timers start at a random offset so not everyone thinks in the same frame.
10. If population work took more than 4 ms in a frame, the game simply spawns nothing new next time.

---

## 2. Pedestrians: CPopulation and CPopCycle

Files: `Population.cpp`, `Population.h`, `PopCycle.cpp`, `PopCycle.h`, `ZoneInfo.h`, `Game.cpp`, `IniFile.cpp`, `Pools.cpp`, `Streaming.cpp`.

### 2.1 How many people (the budget)

- **[read]** `CPopulation::Initialise` sets `MaxNumberOfPedsInUse` = 25 and `NumberOfPedsInUseInterior` = 40. `CIniFile::LoadIniFile` sets the same 25 again (`IniFile.cpp`). So about 25 random walking people outdoors, 40 inside a building.
- **[read]** The ped pool (all people, including the player, drivers and mission people) has 140 slots. The vehicle pool has 110 slots (`CPools::Initialise`, `Pools.cpp`). Other pools: tasks 500, events 200, ped "brains" (`CPedIntelligence`) 140, attractors 64, objects 350.
- **[read]** `PedDensityMultiplier` starts at 1.0. Cut-scenes set it to 0 and restore it after (`CutsceneMgr.cpp`).
- **[read]** `FindPedDensityMultiplierCullZone`: in zones marked "fewer peds" the density is multiplied by 0.6.

### 2.2 Density by district and time of day (the data table)

- **[read]** `CPopCycle::Initialise` reads the data file `POPCYCLE.DAT`. For each of 20 zone types (`eZonePopulationType` in `ZoneInfo.h`: business, desert, entertainment, countryside, rich / average / poor residential, gangland, beach, shopping, park, industry, busy entertainment, busy shopping, posh shopping, secluded rich, airport, golf club, out-of-town factory, runway), for weekday and weekend, for each of 12 two-hour slots, it reads one line of 24 numbers:
  - max people, max cars,
  - percent dealers, percent gang, percent cops, percent "other",
  - 18 percentages for the "other" groups: workers, business, clubbers, farmers, beach folk, park folk, casual rich / average / poor, prostitutes, criminals, golfers, servants, air crew, entertainers, factory workers, desert folk, runway crew.
- **[read]** `CPopCycle::Update`: weekend counts from Saturday 20:00 to Monday 20:00. The time slot is the hour divided by 2.
- **[read]** `CPopCycle::UpdatePercentages` mixes the table with the live zone: gang share = the zone's summed gang strengths / 100, capped at 0.5. Cop share depends on gang share (between 0.02 and 0.3), with special rules for some rich zones (at least 0.1) and some zones with no cops at all. Final targets = max people × table percent × live share. During the LA riots cars are cut to 75%.
- **[read]** Each zone can also list which ethnic groups may appear (`PopRaces` bits in `CZoneInfo`) and can forbid cops (`IsNoCops`).
- **The actual numbers (how many people a beach has at 14:00) are in the data file, not in the code.** I did not have the data file.

### 2.3 Which kind of person to add

- **[read]** `CPopCycle::FindNewPedType` works by **deficit**. For each kind (civilian, cop, dealer, gang) it computes "target minus how many exist now". It picks the kind with the biggest gap. If a gap is below 2, it is shaken by a random factor so small gaps do not always win. Inside a police station, 70% of new people are cops.
- **[read]** `CPopCycle::PickGangToCreateMembersOf`: picks the gang whose real share is furthest below its strength in this zone.
- **[read]** `CPopulation::ChooseCivilianOccupation` picks a body model only from models **already loaded** (`CStreaming::ms_pedsLoaded`, 8 slots). It checks up to 7 of the 8. It skips models not suited to the zone, sunbathers when it rains, wrong sex, wrong walk style, models not allowed indoors.
- **[read]** `CStreaming::StreamZoneModels` (`Streaming.cpp`): only **8** random people models are in memory at a time. About every 300 updates (about 10 s at 30 fps, inferred) one unused model is swapped for a new one that suits the zone. So variety comes from slowly rotating a small set.

### 2.4 Where people appear

- **[read]** `CPopulation::Update` calls `AddToPopulation` with four distances:
  - in view: between 42.5 m and 50.5 m,
  - out of view: between 15 m and 25 m.
  Both are multiplied by `PedCreationDistMultiplier` and the camera's `m_fGenerationDistMultiplier`.
- **[read]** `PedCreationDistMultiplier`: 1.0 on foot. In a car it grows with speed, up to 1.5 (reached at about 30 m/s). Fast drivers get people placed further ahead.
- **[inferred]** `AddToPopulation` itself is a stub. From the arguments, and from `GeneratePedsAtAttractors` (which is readable and uses the same four distances), people seen by the camera are placed in the far band, people not seen are placed in the near band. **[inferred]** The spot comes from `CPathFind::GeneratePedCreationCoors` (not reversed) on the pedestrian path nodes.
- **[inferred]** `m_fGenerationDistMultiplier` is set in unreversed camera code (probably from the field of view, so sniper zoom spawns further).
- **[read]** `GeneratePedsAtStartOfGame`: after a load, it makes 100 attempts at once, between 10 m and 50.5 m.
- **[read]** Couples and small groups are placed together: `PlaceCouple`, `PlaceGangMembers` (uses `CPedGroupPlacer`), `PlaceMallPedsAsStationaryGroup` (1 to 4 people standing together in a mall).

### 2.5 People at "attractors" (benches, ATMs, bus shelters)

- **[read]** Attractors are points stored inside building and prop models (2D effects). Types (`ePedAttractorType`, `Plugins/TwoDEffectPlugin/2dEffect.h`): ATM, seat, stop, pizza, shelter, trigger script, look at, scripted, park (lie on grass), step (sit on steps).
- **[read]** `GeneratePedsAtAttractors` finds objects in range, takes a random attractor from each, checks the time of day (`IsCorrectTimeOfDayForEffect`: ATM, seat and stop only between 9:00 and 20:00; the others always), and creates a person already using it.
- **[read]** Attractor queues (`Attractors/*.h`): an ATM takes up to 5 people, 1 m apart. A seat takes 1. A bus shelter takes 5. Use times are random: for example stand 6 to 12 s, or 3 to 6 s, or sometimes 15 to 60 s (`TaskComplexUseAttractor.cpp`).
- **[read]** `PopulateInterior`: when the player enters a building, 95% of the wanted people are placed at attractors within 150 m; the rest on indoor path nodes. They get the "indoors" decision maker (type 7).

### 2.6 How people are removed

`CPopulation::ManagePed` **[read]**:

- Mission people, people in cars and the player are never removed here.
- Dead bodies fade out after 30 s (15 s in a killing frenzy, 8 s in a gang war).
- A fully faded person is deleted.
- Removal distance: flat 2D distance to the player, divided by `PedCreationDistMultiplier`. Gang members count as 30 m closer than they are, so they stay longer.
- Beyond 54.5 m (65 m for people flagged `bCullExtraFarAway`), times the camera multiplier: if on screen, the person fades out; if off screen, deleted at once.
- Within 25 m, or on screen: a "still needed" timer is pushed 4 s ahead (10 s for cops).
- Otherwise (off screen and more than 25 m away), when that timer runs out, the person is deleted. Not while the player looks through a sniper scope or camera, or looks left, right or behind.

Emergency rule, `RemovePedsIfThePoolGetsFull` **[read]**: on one frame in 8, if fewer than 8 ped slots are free, the ped **closest to the camera** is deleted. (The reconstruction does not check whether that ped may be deleted. I suspect the original did; I cannot prove it.)

### 2.7 Spreading the work over frames

- **[read]** `ManagePopulation` checks all people every frame, but only 1/32 of the objects and 1/32 of the "dummy" props each frame (frame number modulo 32).
- **[read]** Props start as cheap "dummies" (`CDummyObject`) and become real physics objects only within 80 m of the player (750 m for SAM sites). `FindDummyDistForModel`, `ManageDummy`, `ConvertToRealObject`.
- **[read]** `CGame::Process` (`Game.cpp`) measures time in milliseconds. If the streaming update this frame took 4 ms or more, `CPopulation::Update` runs with "do not create people". If the population update took 4 ms or more, `CCarCtrl::GenerateRandomCars` is skipped. **This is a self-throttle.** Spawning waits when the frame is busy.

---

## 3. Traffic: CCarCtrl, CCarGenerator

Files: `CarCtrl.cpp`, `CarCtrl.h`, `CarGenerator.cpp`, `CarGenerator.h`, `TheCarGenerators.cpp`, `TheCarGenerators.h`, `LoadedCarGroup.h`.

### 3.1 How many cars

- **[read]** `CCarCtrl::GenerateRandomCars`: if there are fewer than **45** random cars (`NumRandomCars`), it makes **2** attempts per frame (`GenerateOneRandomCar` twice). After a load or cut-scene it makes 100 attempts at once. No cars indoors, none during some gang-war moments.
- **[read]** `MaxNumberOfCarsInUse` = 12 (`IniFile.cpp`). `CarDensityMultiplier` starts at 1.0.
- **[read]** On motorways, if the "more cars, fewer people" flag is on, cars are multiplied by 1.7 (`FindCarMultiplierMotorway`).
- **[read]** The real target per zone and time comes from the same `POPCYCLE.DAT` table ("max cars" column), split into cops, gangs, dealers and other (`CPopCycle::UpdatePercentages`).
- **[read]** Emergency services (ambulance, fire truck) are considered about every 4 s (when the clock crosses a 4096 ms boundary).
- **[read]** Car models: `CStreaming::desiredNumVehiclesLoaded` = 22 car models in memory. Car groups per population group (`m_CarGroups`, up to 23 models each). `ChooseCarModelToLoad` tries 16 random picks from the group to find one not yet loaded.

### 3.2 Where new cars appear

- **[inferred]** `GenerateOneRandomCar`, `GenerateCarCreationCoors2` and `ChooseModel` are stubs. From their arguments: the game picks a point on the car path graph at a radius around the player, at a chosen distance, and favours points off screen. I cannot give the distances.

### 3.3 How cars are removed

- **[inferred]** `PossiblyRemoveVehicle` (called for every car each frame by `RemoveDistantCars`) is a stub. So the removal distance for traffic is not readable.
- **[read]** `RemoveDistantCars` also creates roadblock cops for a roadblock car when the player is within 54.5 m.
- **[read]** `RemoveCarsIfThePoolGetsFull`: one frame in 8; if fewer than 8 vehicle slots are free, the deletable car closest to the camera is removed (skipping locked cars, "interesting" cars, cars held by cranes).
- **[read]** "Interesting" cars: 2 slots (`apCarsToKeep`), kept for 3 minutes (`PruneVehiclesOfInterest`, checked one frame in 64).

### 3.4 Parked cars: CCarGenerator

- **[read]** 500 parked-car generator points (`NUM_CAR_GENERATORS`). Each point has a position, angle, model (or "random"), colours, alarm chance, lock chance, and how many times to spawn (0, a count, or always).
- **[read]** `CTheCarGenerators::Process` checks only **1/4 of the points per frame**.
- **[read]** `CCarGenerator::CheckIfWithinRangeOfAnyPlayers`: a point is live within 160 m (times the camera multiplier) and 50 m in height. Boats: 240 m if visible. It spawns only if it is at least 140 m away (or marked high priority) **and the player is moving away from it** (direction of player speed points away). So parked cars appear behind you, far away.
- **[read]** `DoInternalProcessing`: at most **5 parked cars by day, 10 at night** (21:00 to 7:00) unless the point ignores the limit. It checks for blocking objects first (retries a few ms later). It finds the ground with one vertical line test. The car starts fully transparent and fades in. A random point picks a model from the loaded cars that suit the zone (no boats, not longer than 8 m), then **remembers** that model and its colours, so the same car comes back next time.
- **[read]** When the player takes the car, the point waits 60 s and then waits until the player is far.
- **[read]** By day, a parked tractor or combine near a road gets a driver and drives off at cruise speed 7.
- **[read]** Parked cars are "abandoned" status, engine off. A car that has not moved for more than 10 frames stops computing physics (see 5.4).

---

## 4. The path graph: CPathFind

Files: `PathFind.cpp`, `PathFind.h`, `NodeAddress.h`, `NodeRoute.h`, `Route.hpp`.

### 4.1 How the graph is stored

- **[read]** The map (6000 × 6000 m) is cut into 8 × 8 = 64 path areas of 750 m. There are 8 more slots for interiors. Each area is a separate streamed file.
- **[read]** Each area holds: car nodes first, then pedestrian nodes; "navi links" for cars; the list of links; one byte of length per link; one byte of flags per link.
- **[read]** A node (`CPathNode`, 28 bytes): compressed position; number of links (up to 15); flags: dead end, switched off, roadblock, water, "don't wander", highway, not highway; a spawn probability (4 bits); a behaviour type (1 = roadblock, 2 = parking); the path width; and a **flood-fill number**. Nodes with different flood-fill numbers are not connected, so a search between them is refused at once.
- **[read]** A car link (`CCarPathLink`, 14 bytes): compressed 2D position (1/8 m steps), direction, width (1/16 m steps), **number of lanes each way (0 to 7 each)**, which traffic-light direction controls it (north-south or west-east), and a bridge-light flag. `OneWayLaneOffset` places lanes from these numbers.
- **[read]** Per-link flags (`CPathIntersectionInfo`): "this crosses a road" and "this crossing has a pedestrian light".
- **[read]** Each area keeps 12 × 16 = 192 spare link slots for links added at run time (`NUM_DYNAMIC_LINKS_PER_AREA` = 16).
- **[read]** Roads can be switched off in a box (`SwitchRoadsOffInArea`), for missions.

### 4.2 Streaming the graph

- **[read]** `CPathFind::UpdateStreaming`: areas within **350 m** of the player are loaded; 300 m around some mission vehicles and script requests. Others are unloaded. It runs about every 512 ms, not every frame.

### 4.3 Route search

- **[read, but the hook is switched off]** `DoPathSearch` is reconstructed but marked not reversed because the copy sometimes breaks. It is a **bucketed shortest-path search** (Dijkstra-like) with 512 buckets keyed by distance. It searches from the target back to the start. It stops after a set depth or after touching 5000 nodes. It can keep to one direction of travel, avoid one node, and allow or forbid water. A route holds at most 8 nodes (`CNodeRoute`, `notsa::Route` default size 8; the car autopilot also holds 8).
- **[inferred]** `ComputeRoute` and `FindNextNodeWandering` are stubs.

### 4.4 How cruising cars choose roads

- **[read]** A normal traffic car (`MISSION_CRUISE`) keeps only its previous, current and next link and lane in `CAutoPilot` (`AutoPilot.h`). It does not plan a whole route.
- **[inferred]** `PickNextNodeRandomly` (stub) picks the next road at each junction at random. `IsThisAnAppropriateNode` (stub) filters bad choices. Full route search is only for missions ("go to coordinates").
- **[read]** Nodes carry a speed hint. `FindSpeedMultiplierWithSpeedFromNodes`: hint −1 → ×0.5, 0 → ×0.65, 2 → ×2.3, otherwise ×1. The car eases toward that multiplier (`UpdateCarAI`).
- **[read]** `FindSpeedMultiplier`: speed is cut in bends, by how sharp the bend is.

---

## 5. Car AI and car "levels of detail"

Files: `CarAI.cpp`, `AutoPilot.h`, `CarCtrl.cpp`, `TrafficLights.cpp`, `Entity/Vehicle/Automobile.cpp`, `Entity/Physical.cpp`, `Enums/eEntityStatus.h`.

### 5.1 The autopilot (CAutoPilot)

- **[read]** Each car has: mission (cruise, follow, ram, block, park, escort and more), driving style (stop for cars, slow down for cars, avoid cars, ignore lights...), cruise speed (one byte), current lane and next lane, and a **temporary action** with an end time. Temporary actions (24 kinds): wait, reverse, handbrake turn, swerve left/right, swerve and stop, stuck in traffic, brake, and so on. This is how short manoeuvres happen without planning.

### 5.2 Three ways a car can move

`eEntityStatus` lists them. **This is the key trick.**

1. **On rails, `STATUS_SIMPLE`** **[read]** (`CAutomobile::ProcessControl`): no forces, no gravity, no friction. The car runs `UpdateCarAI` then `CCarCtrl::UpdateCarOnRails` **[inferred, stub]** which moves it along the path links. All 4 wheels are assumed on the ground. The gear is computed by a simple formula (`CalculateGearForSimpleCar`). Wheels spin for looks. Collision: only a cheap "simple car" test (`CheckCollision_SimpleCar`, `Physical.cpp`). If it touches anything, it switches to full physics. It is marked "safe" at once, so it skips the extra collision passes.
2. **Full physics, `STATUS_PHYSICS`** **[read / partly inferred]**: steering by `SteerAICarWithPhysics` **[inferred, stub]**, real suspension and tyres (see 6).
3. **Ghost, `STATUS_GHOST`** **[read]**: the car steers like a physics car but ignores other cars (zero collision points), stays upright, and its wheels sit on a fake ground height taken from the road graph (`FindGhostRoadHeight`, **[inferred, stub]**), not from world collision. **[inferred]** Used where world collision is not loaded, far from the player. `SwitchBetweenPhysicsAndGhost` is a stub.

What switches a car from rails to physics **[read]**: touching something; a burst tyre; an explosion nearby; being stuck; a siren car needing it to swerve; 30 s of no movement while cruising (one car in 8, chosen by its random seed). `SwitchVehicleToRealPhysics` itself is a stub.

### 5.3 Stopping for traffic and lights

- **[read]** `SlowCarOnRailsDownForTrafficAndLights`: the check "should I stop for a light or bridge, how fast may I go in traffic" runs only **one frame in 4** per car (frame number plus the car's random seed). Between checks the car just eases speed: up by 0.05 × time step, down by 0.7 × time step.
- **[inferred]** `FindMaximumSpeedForThisCarInTraffic`, `SlowCarDownForCarsSectorList`, `SlowCarDownForPedsSectorList`, `WeaveThroughCarsSectorList` are stubs. From names: a car looks at cars, people and objects in nearby grid cells and slows or weaves.
- **[read]** `TestCollisionBetween2MovingRects` exists (stub): cars predict collisions as two moving boxes.

### 5.4 Stuck and recovery rules

**[read]** in `CCarAI::UpdateCarAI`:

- If a car with a reason to move is nearly still (speed below 0.012 units) for 1000 ms (or 40 + 500 × (seed mod 16) ms for "stop for cars" styles), it starts a reverse: 750 ms for a cruising random car; 1.5 s, 4 s, 2.5 s left or 2.5 s right in turn for mission cars. It honks. A random car then changes its style to "avoid cars". If it was on rails it switches to physics.
- Upside down (up-vector z below −0.7): reverse for 1 s.
- Every 16 frames per car (by seed), a cruising car that is allowed to park looks 10 m ahead and 3 m right with one line test. If clear, it starts parking there (`GetCarToParkAtCoors`). Taxis never park.

### 5.5 Sirens, police

- **[read]** `MakeWayForCarWithSiren`: random cars ahead of a siren car, within 45 × its speed + 40 m, wait 2 s, or swerve and stop for 2.5 s, or wait 4 s. Big vehicles and other emergency vehicles ignore it.
- **[read]** Police car speed by wanted level (`FindPoliceCarSpeedForWantedLevel`): 12 to 16 with no stars, 25, 34, then 0.9, 1.2, 1.25, 1.3 times the car's top speed. Police choose "block player" or "handbrake stop" with chances 75% / 50% / 25% by level.
- **[read]** AI cars get a hidden 20% engine bonus (`TRANSMISSION_AI_CHEAT_MULT` = 1.2, `cTransmission.h`).

### 5.6 Traffic lights

- **[read]** `CTrafficLights::LightForCars1`, `LightForCars2`, `LightForPeds`: **one clock for the whole city.** The cycle is 32.8 s (2 × 16384 ms):
  - north-south: green 0–10 s, yellow 10–12 s, red the rest,
  - west-east: red 0–12 s, green 12–22 s, yellow 22–24 s, red the rest,
  - pedestrians: walk from 24 s to about 30.8 s, then a 2 s warning.
- **[read]** Each car link stores which of the two directions controls it. `ShouldCarStopForLight`: a car stops if it is within 12 m before the stop line on its current or next link.
- **[read]** Riots or the green-light cheat make all lights green.

---

## 6. Vehicle physics and handling

Files: `Entity/Vehicle/Automobile.cpp`, `Entity/Vehicle/Vehicle.cpp`, `Entity/Vehicle/Bike.cpp`, `Entity/Physical.cpp`, `World.cpp`, `tHandlingData.h`, `cHandlingDataMgr.h`, `cTransmission.h`.

- **[read]** Wheels are **line tests**. The car's collision model gets one vertical line per wheel (4 for a car, 4 for a bike, more for the Rhino tank) from the top of the suspension travel to below the tyre (`CAutomobile::SetupSuspensionLines`). These lines are tested against the world in the normal collision pass. The hit fraction is the spring compression.
- **[read]** `CAutomobile::ProcessSuspension` turns compression into spring force per wheel, with front/rear bias, damping and anti-dive from the handling data.
- **[read]** `CVehicle::ProcessWheel` applies grip and drive per wheel.
- **[read]** Handling data (`tHandlingData.h`), one record per model: mass, turn mass, drag, centre of mass, buoyancy, traction multiplier, loss and bias, gears (up to 6 incl. reverse), drive type, engine acceleration and inertia, top speed, brake deceleration and bias, steering lock, suspension force, damping, upper and lower limits, front/rear bias, anti-dive, collision damage multiplier, model flags, value in dollars. Records: 210 cars, 13 bikes, 24 flying, 12 boats (`cHandlingDataMgr.h`).
- **[read]** Sleeping: `CAutomobile::ProcessControl` keeps a counter (`m_nFakePhysics`). If force and turning stay below small limits for more than 10 frames, the car stops computing physics (speeds set to zero). Static entities leave the "moving list" and are not processed at all (`CWorld::Process`).
- **[read]** Collision passes (`CWorld::Process`): one pass for all moving things, then up to 4 more passes and 2 "shift" passes, but only for things not yet in a safe position. Fast objects split their time step into several collision steps (`SpecialEntityCalcCollisionSteps`, `Physical.cpp`).
- **[inferred]** Cost of one car: on rails it is a few multiplies plus a cheap overlap test. In full physics it is 4 line tests against the world, a full model-against-model test with each touching entity, up to 5 passes, plus the AI steering. I cannot time it from the code.
- **[inferred]** Bikes: `CBike::ProcessControl` and `ProcessAI` are stubs.

---

## 7. Pedestrian AI

Files: `PedIntelligence.cpp`, `EntityScanner.cpp`, `PedScanner.cpp`, `VehicleScanner.cpp`, `Events/*.cpp`, `DecisionMakers/*`, `Tasks/TaskTypes/*`, `InformFriendsEventQueue.cpp`, `Attractors/*`, `Conversations/*`, `Wanted.cpp`, `RoadBlocks.cpp`, `Tasks/TickCounter.h`.

### 7.1 The brain in one frame

- **[read]** `CPedIntelligence::Process` runs, in order: scan nearby vehicles, scan nearby people, scan for events, handle the best event, manage the task stack, record the relationship with the player, look at interesting things.
- **[read]** `ProcessFirst` (before collision): a "not moving" counter, a stuck check, collision events.
- **[inferred]** `CPed::ProcessControl` is a stub, so I cannot prove the brain runs every frame for every person. The expensive parts inside it are on timers (below), so the per-frame part is small.

### 7.2 Scanners: the cheap way to "see"

- **[read]** `CEntityScanner::ScanForEntitiesInRange`: keeps the **16 nearest** people (or vehicles) sorted by distance. It re-scans only **every 17th call** (`CTickCounter` with period 16). The range is the larger of hearing and seeing range: 15 m by default, 40 m for gang members (`CPedIntelligence` constructor).
- **[read]** It looks only in the world grid cells that overlap the range. The world grid is 120 × 120 cells of 50 m (`World.h`); moving things are kept in 16 × 16 "repeat sectors" that wrap around.
- **[read]** All later decisions (who to chat with, who blocks my path, which car is nice) read this short list. Nobody searches the whole world.
- **[read]** The event scanner's first scan is delayed by a random 0 to 3000 ms (`CEventScanner` constructor). This spreads people's thinking over time.
- **[inferred]** `CEventScanner::ScanForEvents` is a stub.

### 7.3 Walking around: CTaskComplexWander

- **[read]** A walker has one of 8 compass directions. At each node it asks the graph for the next node that best fits that direction (`FindNextNodeWandering`, **[inferred]** stub).
- **[read]** At junctions with 3 or more links: about 10% turn one way, about 10% the other (from the frame number and the person's seed). A turn is kept only if it is not too sharp.
- **[read]** Each person walks at their own **sideways offset** inside the path width, fixed by their random seed (`TakeWidthIntoAccountForWandering`). So people spread across the pavement, and each one keeps a steady "lane".
- **[read]** If the next link has a pedestrian light, the person waits for it (`CTaskComplexObserveTrafficLightsAndAchieveHeading`, 2000 ms). If the link crosses a road, the person looks and crosses (`CTaskComplexCrossRoadLookAndAchieveHeading`, 2000 ms).
- **[read]** Blocked path: only within 3 m of the next node, and only against the single closest person and the single closest vehicle from the scanners. If blocked, try another node; if all blocked, scratch head.
- **[read]** Turning back: stand 500 ms, play a look-around animation, scratch head, walk back.
- **[read]** Not moving for more than 30 checks: scratch head and pick again.
- **[read]** Wander kinds by type: standard, cop, medic, criminal, prostitute, gang (`GetWanderTaskByPedType`).

### 7.4 Avoiding each other

- **[read]** `CTaskComplexAvoidOtherPedWhileWandering`: treats the other person (and anyone touching them) as a sphere of 1.05 m and walks round it. It re-checks every 200 ms. If someone walks the same way and is not slower, it just follows. Sometimes it waits 500 to 2500 ms. The head turns toward the detour (IK look-at).

### 7.5 Looking for things to do (variety)

`CTaskComplexWanderStandard::ScanForStuff` **[read]**:

- runs every 50 ms;
- after something is found, that person does not look again for **100 s** (`SetNextMinScanTime`);
- order: avoid gang groups (within 5 m, walks away), then chat partners, then admire cars.
- **Chat**: both on pavement, both walking, both on standard wander, both civilians, friends, within 10 m, facing each other, clear line of sight. Not while the player drives fast nearby, not while streaming is busy, not in riots. The chat task itself has no fixed length (`TaskComplexChat.cpp` gives it a near-endless timer; a 4 s case exists but was unreachable in the original); **[inferred]** the partner task `CTaskComplexPartnerChat` (mostly stubs) ends it.
- **Admire a car**: a vehicle worth more than 40,000, health above 500, within 5 m in front, in sight.
- **[read]** Cops (`CTaskComplexWanderCop::ScanForStuff`, every 50 ms): a car alarm within 20 m of the player's car gives 1 star; a stolen police car gives 1 star; criminals within 10 m in front and in sight are chased.

### 7.6 Events: how reactions stay cheap

- **[read]** An event (shot, hit, car crash, fire, dead body...) is an object with a type, a **priority** and a lifetime. Examples: damage 65, vehicle collision 58, gunshot 35, "about to walk into someone" 28, danger 20.
- **[read]** `CEventGroup::Add`: before storing an event, the game asks the person's decision maker what they would do. **If the answer is "nothing", the event is thrown away at once.** Each person holds at most 16 events.
- **[read]** `GetHighestPriorityEvent`: only the single most important event is handled.
- **[read]** City-wide events (`CEventGlobalGroup`) are copied to every moving person once per frame; each person's `AffectsPed` test filters them. A gunshot affects people within 45 m (`CEventGunShot::AffectsPed`); a silenced shot needs line of sight.
- **[read]** Word of mouth: `CInformFriendsEventQueue` (8 slots) passes an event to friends after a random **300 to 800 ms**. This looks natural (a ripple) and spreads the work. A person checks only the first 3 scanned people within 15 m for respected friends (`FindRespectedFriendInInformRange`).

### 7.7 Decision makers (reaction tables)

- **[read]** `CDecision`: for each of **41** event kinds, up to **6** possible response tasks, each with a probability for 4 relationships (neutral, player, friend, threat). `CDecisionMaker` holds the 41 decisions.
- **[read]** Loaded from data files (`DecisionMakerTypesFileLoader.cpp`): `RANDOM.ped`, `R_Norm.ped`, `R_Tough.ped`, `R_Weak.ped`, `Cop.ped`, `GangMbr.ped`, `Fireman.ped`, `Indoors.ped`, `m_*.ped`, `RANDOM.grp`, `MISSION.grp`. 10 built-in types plus 10 mission slots.
- **[inferred]** `CDecisionMakerTypes::MakeDecision` is a stub; from its arguments it rolls a weighted random response and can avoid up to 3 task types.
- So "tough" and "weak" people react differently to the same event only through data. The code is the same.

### 7.8 Groups, gangs, conversations

- **[read]** 8 ped groups, 8 members each (leader in slot 7) (`PedGroups.h`, `PedGroupMembership.h`).
- **[read]** Gang members see and hear 40 m, and stay 30 m longer before removal.
- **[read]** Gang wars: mostly reversed in `GangWars.cpp`; not studied in depth here.
- **[read]** Scripted conversations: 14 at most, 50 nodes (`Conversations.h`). Only one person can talk to the player at a time (`CPedToPlayerConversations`); its `Update` is a stub **[inferred]**.

### 7.9 Wanted level

`Wanted.cpp` **[read]**:

- Crimes add "chaos" points. Stars: 50 → 1, 180 → 2, 550 → 3, 1200 → 4, 2400 → 5, 4600 → 6.
- Per star level, max cops chasing: 1, 3, 4, 6, 8, 10; max cop cars: 1, 2, 2, 2, 3, 3; roadblock chance: 0, 0, 12, 18, 24, 30.
- Crime weights, for example: speeding / damaging a person ×5, red light ×10, car theft ×15, killing with a car ×18, set on fire ×20, explosion ×25, damage a car ×30, stab ×35, hurt a cop ×45, damage a cop car ×80, destroy a helicopter ×400.
- Crimes wait in a queue of 16, are reported after 500 ms, forgotten after 10 s.
- Decay: once a second, if no police are within 18 m, chaos drops by 1 (2 in some regions).
- Roadblocks: only 1/16 of the roadblock nodes are checked per frame (`CRoadBlocks::GenerateRoadBlocks`).

### 7.10 Animation off screen

- **[read]** `CEntity::UpdateAnim`: people off screen still advance their animation clock, but the skeleton is not computed (`RpAnimBlendClumpUpdateAnimations` gets "not on screen").

---

## 8. Per-frame cost tricks (summary table)

| Trick | Where | Numbers |
|---|---|---|
| Spawn only in a ring | `CPopulation::Update` | in view 42.5–50.5 m, out of view 15–25 m |
| Delete fast when unseen | `ManagePed` | off screen and over 25 m for 4 s (cops 10 s); always over 54.5 m |
| Self-throttle | `CGame::Process` | skip spawning if the work took 4 ms or more |
| Deficit picker | `FindNewPedType` | add the type with the biggest gap |
| Few models | `StreamZoneModels` | 8 people models, one swap about every 300 updates |
| Props as dummies | `ManageDummy` | real object only within 80 m |
| Batch over frames | `ManagePopulation` | 1/32 of objects and dummies per frame |
| Batch over frames | `CTheCarGenerators::Process` | 1/4 of 500 points per frame |
| Batch over frames | `GenerateRoadBlocks` | 1/16 per frame |
| Staggered checks | `SlowCarOnRailsDownForTrafficAndLights` | 1 frame in 4 per car, offset by seed |
| Staggered checks | `UpdateCarAI` parking | 1 frame in 16 per car |
| Scanner cache | `CEntityScanner` | 16 nearest, refreshed every 17 calls |
| Task timers | `ScanForStuff` | every 50 ms, 100 s cooldown after a find |
| Random start offsets | `CEventScanner` | 0–3000 ms |
| Event filter at the door | `CEventGroup::Add` | drop if no response; 16 max; one handled |
| Delayed spread | `CInformFriendsEventQueue` | 300–800 ms delay, 8 slots |
| Car on rails | `STATUS_SIMPLE` | no physics until touched |
| Ghost car | `STATUS_GHOST` | no world collision, ground from graph |
| Sleep | `m_nFakePhysics` | physics off after 10 still frames |
| One light clock | `CTrafficLights` | 32.8 s cycle, no per-junction state |
| Graph streaming | `UpdateStreaming` | 350 m around player, about every 0.5 s |
| Emergency purge | `Remove*IfThePoolGetsFull` | 1 frame in 8, if under 8 free slots |
| No bones off screen | `CEntity::UpdateAnim` | clock only |

---

## Lessons for Coronado's new crowd and traffic

Our phone (Snapdragon 685) is far stronger than a PS2, but we draw much more. These rules let us spend CPU on the few people the player actually sees.

1. **Spawn and delete in a ring, never in view.** Use two bands, like SA: a far band just beyond the visible edge (start near 40–50 m, scale down for our denser streets) and a near band behind the camera (15–25 m). Delete people off screen and beyond about 25 m after a few seconds; fade out anyone removed in view. Grow the bands with car speed, up to 1.5×.
2. **Targets, not counts.** Keep one table per zone type × 2-hour slot × weekday/weekend with "max people, max cars, and mix". Our zoning plan (`map_dc/coronado/city_kit/` plans) already names the districts; give each a zone type. Each frame add at most one or two of whatever kind has the biggest gap.
3. **A hard budget like SA's.** About 25 walking people and about 12 to 45 traffic cars around the player, plus hard pool caps and a purge rule when the pool is nearly full. Measure on the Redmi, then set the numbers.
4. **Self-throttle on time.** Time the crowd and traffic update with a real clock. If it went over a budget (SA used 4 ms of a 33 ms frame; for us perhaps 1.5–2 ms), skip spawning next frame. Never let spawning cause a hitch.
5. **Three car levels.** Most traffic should be "on rails": position = distance along a lane of our street graph, no physics body. Switch a car to real physics only when it touches something, is hit, or is close to the player. Keep a "ghost" level for cars far away. Let still cars sleep. This alone is probably our biggest saving.
6. **One traffic light clock.** Two phases (north-south, east-west) plus a walk phase, from the global time. Store on each graph link which phase controls it and how far the stop line is. No light objects need to think.
7. **Put the street knowledge in the graph, not in code.** Per link: lanes each way, width, light phase, "crosses road", "has walk light", speed hint, spawn weight, parking flag, connected-component id. Per node: dead end, no-wander. Make links small (SA: 14 and 28 bytes) and stream them by area.
8. **Cruising cars do not plan routes.** At each junction pick the next link at random (with weights). Use a real path search only for mission cars, with a depth limit, and refuse at once if the two ends are in different components.
9. **Walkers: direction plus a personal lane.** Give each walker a compass direction and a fixed sideways offset inside the pavement width from their seed. At junctions turn about 10% left and 10% right. Mark crossings on links so the "wait for the light" and "look and cross" behaviours come for free.
10. **Scan rarely, remember the nearest few.** Each person keeps the nearest 16 people and cars, refreshed about every 17 frames, using our existing grid. All decisions read that short list. Give every timer a random start offset.
11. **Variety through slow "look for something" checks.** Every 50 ms check for a chat partner, a nice car, a bench or a shop; after one success, that person stops looking for a long time (SA: 100 s). This gives a lively street at almost no cost.
12. **Attractors as data on our kit props.** Benches, bus shelters, ATMs, shop doors, steps and lawns in the locked kit pieces should carry attractor points with a queue size, spacing, use time and opening hours. Spawn some people already using them. Indoors, place most people at attractors.
13. **Reactions from data tables.** Events with a priority; drop an event at once if the person's table says "no reaction"; handle only the top one; pass news to friends with a random 300–800 ms delay. "Tough" and "timid" people are just different tables.
14. **Few body models at a time.** Keep a small set loaded (SA: 8) that suits the zone, and swap one every few seconds. Variety comes from rotation and clothing, not from many models at once.
15. **Parked cars from fixed points.** Place parked-car points on the kit pieces. Check a quarter per frame. Spawn only far away (SA: 140 m) or when the player moves away. Remember the model and colour per point, so the street looks the same when you come back. Cap parked cars by time of day.
16. **Cheap stuck rules.** A car still for one second reverses briefly, honks, and becomes more careful. A walker still too long scratches their head and picks a new node. No complex recovery planner.
17. **No skeleton off screen.** Advance the animation clock but skip the bones for people and drivers not in view.

---

## What the code could not tell us

These functions are stubs in the reconstruction, or the answer is in data files I did not have:

- **`CPopulation::AddToPopulation`** and `CPathFind::GeneratePedCreationCoors`: the exact rules for placing a new walker.
- **`CCarCtrl::GenerateOneRandomCar`, `GenerateCarCreationCoors2`, `ChooseModel`**: where and how traffic cars are created, and at what distance.
- **`CCarCtrl::PossiblyRemoveVehicle`**: the distance at which traffic cars are removed.
- **`CCarCtrl::UpdateCarOnRails`, `SteerAICarWithPhysics` and its variants, `FindMaximumSpeedForThisCarInTraffic`, `SlowCarDownFor*`, `WeaveThrough*`**: the actual lane following, following distance and overtaking.
- **`SwitchBetweenPhysicsAndGhost`, `SwitchVehicleToRealPhysics`, `FindGhostRoadHeight`**: exactly when a car becomes a ghost and back.
- **`CPathFind::FindNextNodeWandering`, `ComputeRoute`, `PickNextNodeRandomly`, `IsThisAnAppropriateNode`**: how the next node is chosen. (`DoPathSearch` is reconstructed but switched off in the project.)
- **`CPed::ProcessControl`**: whether every person thinks every frame, or some are skipped when far or off screen.
- **`CEventScanner::ScanForEvents`, `CDecisionMakerTypes::MakeDecision`**: the event scan timings and the dice roll for reactions.
- **`CPedToPlayerConversations::Update`, `CBike::ProcessControl`, `CBike::ProcessAI`**.
- **Where `m_fGenerationDistMultiplier` is set** (unreversed camera code).
- **The numbers in `POPCYCLE.DAT`, the `.ped` and `.grp` decision files, `handling.cfg`, `cargrp.dat`, `pedgrp.dat`**: the actual densities per district and hour, the reaction probabilities, the car handling values. The code only reads them.
- **PS2 figures**: this is the PC build. Pool sizes (140 people, 110 vehicles), model budgets (22 car models) and frame timings on the PS2 may differ.
- **Real cost in milliseconds** of one person or one car. The code shows what is skipped, not how long things take.
