# GTA IV ambient traffic (RAGE, 2008): path nodes, population, dummy cars, lights, parked cars, reactions

How to read these notes:
- Each finding is tagged with the game it describes: **[IV]** = GTA IV itself; **[III]**, **[VC]**, **[SA]** = the older
  Rockstar North lineage (GTA III 2001 / Vice City 2002 / San Andreas 2004) that IV's traffic grew out of; **[V]** = GTA V
  (RAGE, 2013); **[Other]** = another studio's game.
- Each finding has a confidence: **sure** (primary source: reverse-engineered code, file-format docs, or the
  developer's own words), **likely** (good secondary source, fan wiki observation, or one source only), **guess**
  (forum claim, search-snippet only, or my reading).
- Big caveat up front: GTA IV's traffic code has never been publicly reverse-engineered the way GTA III/VC (re3) and SA
  (gta-reversed) have. Public GTA IV facts are mostly data-file formats (paths, IDE, IPL/WPL, popcycle), fan observation
  of behaviour, and statements by Obbe Vermeij (former Rockstar North technical director). Almost every hard number on
  spawning, dummy cars and reactions below comes from the III/VC/SA code. One secondary source says IV used the same
  spawn algorithm with larger distances (see Q2). Treat the lineage numbers as "how Rockstar did it", not "IV's exact
  values".

## Q1. Path nodes: the files, what a node / link holds, how ambient cars pick routes

### Takeaway
GTA IV keeps the San Andreas idea of a streamed grid of node files (64 `.nod` files, 750 x 750 m each). Each node holds
a packed position, a width byte and a 32-bit flag word (emergency-only, boat, intersection centre, highway / not
highway, link count, ped node), and each link holds a target node, a length and 16 flag bits. Car and ped nodes sit in
the same files. Ambient cars in the lineage do not have destinations: they wander node to node at random, with the
allowed turns limited by which lane they are in.

### Cited Findings
- **[IV] sure.** Paths live in `pc\data\cdimages\paths.img`, not `gta3.img`, as 64 `.nod` files. Each file covers a
  750 x 750 unit square, `nodes0.nod` at the south-west corner (-3000, -3000), in row-major order. IV's format is an
  update of SA's: SA had 7 sections per node file, IV has 2 (nodes, links). "Linking works in a different way and there
  are no navi nodes any longer". — [Grand Theft Wiki, Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[IV] likely** (the wiki marks the layout "unconfirmed and partially incomplete"). The header is 4 x UINT32: number
  of nodes, **number of car nodes**, number of intersection nodes, number of links. Node record: MemAddress, zero,
  Area ID (UINT16, usually the file number), Node ID (UINT16; Area + Node must be unique), an unknown UINT32 ("may be
  related into interpolation"), a constant 0x7FFE, LinkID (UINT16, the first link in this file), position INT16[3]
  (X and Y stored x8, so 1/8 m steps; Z stored x128), **Path Width** (BYTE, /8; "for cars, relates to space between
  lanes"), Path Type (BYTE; boats 0x01), Flags (UINT32). — [Grand Theft Wiki, Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[IV] likely.** Node flag bits: 5 = emergency only; 6 = boats; 8 = same as 5; 9 = intersection central node;
  10 = is highway; 11 = is not highway; 12-15 = link count (so at most 15 links per node); 16 = disable linking;
  24 = "is ped node?"; 25 = rarely used, maybe police / roadblocks; 26-27 = unknown ped flags; the rest unknown.
  — [Grand Theft Wiki, Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[IV] likely.** Link record: Area ID (UINT16), Node ID (UINT16), unknown (UINT8), link length (UINT8), flags
  (UINT16). The wiki does not decode lanes, speed or traffic-light fields. It says a link "cannot point into another node
  file, but it can point to a node in another or the same area" (this reads as self-contradictory; I could not resolve
  it). — [Grand Theft Wiki, Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[IV] sure.** The vehicle flag `onlyonhighways` in `vehicles.ide` limits a model's spawning to `.nod` nodes carrying
  the Highway flag. Node flags therefore drive which cars spawn where, not only how they drive.
  — [Grand Theft Wiki, CARS (IDE Section)](https://www.grandtheftwiki.com/CARS_(IDE_Section))
- **[III] sure (code).** Route choice is a random walk: `PickNextNodeRandomly` makes up to `ATTEMPTS_TO_FIND_NEXT_NODE`
  (15) random tries, then a relaxed pass, then a pass over all links. If all fail the car turns round, and a turning car
  is switched to real physics. The lane decides the turn: the leftmost lane may go left, the rightmost may go right,
  straight on is allowed from middle lanes or on roads with fewer than 3 lanes. Lane change: 25% chance, only if the
  next node is at least 14 m away. — [re3 CarCtrl.cpp (mirror)](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[SA] sure (code).** Nodes carry a speed class read through `FindSpeedMultiplierWithSpeedFromNodes`: -1 → x0.5,
  0 → x0.65, 2 → x2.3, otherwise x1.0. `FindMaxSteerAngle` = clamp(0.9 - speed, 0.2, 0.7). `FindPercDependingOnDistToLink`
  blends from 0.5 at 5 m to 1.0 at 15 m from the link.
  — [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)
- **[III] sure (developer).** Traffic-light phases were stored in the road nodes at startup: "The traffic light's model
  orientation determines its cycle, and at startup, my code stored the cycle in the road nodes." (Obbe Vermeij, X post,
  14 Feb 2025.) — [Sportskeeda](https://opera.sportskeeda.com/gta/news-gta-3-dev-reveals-traffic-lights-worked-game)
- **[Other: Midtown Madness 2 / Midnight Club, Angel Studios] sure (developer article).** The road network is made of
  roads (polylines with boundary, centre line, lanes, pavements, lane width), intersections (2D areas listing their roads
  sorted clockwise, plus a light set) and shortcuts. Because roads are sorted clockwise, a turn is an index offset
  (+1 left, +2 straight, -1 right). Lane rules: far-left lane = left or straight, far-right = right or straight, middle
  lanes = straight only. No U-turns. Cars change lane at about 25% of a long road's length to balance lanes. Cars ride
  Hermite-spline "rails" per lane. — [Game Developer, "AI Madness" (Joe Adzima)](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- The IV header counts car nodes separately, so car nodes are probably stored first and ped nodes after them in the same
  file (bit 24 "is ped node"). That would let the car code walk only the car range. (guess, from the header layout)
- Speed limits and lane counts in IV must live in the undecoded link bytes / link flags or the unknown node word. The
  public docs simply do not have them. (guess)
- Lane-decides-turn plus random choice gives believable flow with zero path-finding cost: no A*, no destinations. Every
  Rockstar lineage source and the Angel Studios article do it this way. (likely)

### Gaps
- No public decode of IV link fields: lanes each way, speed, traffic-light ownership, no-traffic / switched-off roads.
- No source says whether IV ambient cars ever use destinations. Only mission and police cars are shown to path-find
  (`GetCarToGoToCoors` in III's code).

## Q2. Vehicle population: how many cars, zone and time groups, spawn and despawn rules, keeping up at speed

### Takeaway
The lineage spawns cars in a ring around the camera: far (about 110-130 m in III's code, about 70 m by Vermeij's
account) where the player is looking, near (15-50 m) where he is not. It removes them off-screen at about 25-50 m and
on-screen only far away, with a fade. The count is a zone density times a global multiplier, under a hard pool cap
(SA: at most 45 random cars). Per-model frequency and max-count columns control the mix. When the player drives fast,
most spawn attempts are aimed down the road ahead. IV reportedly kept the same algorithm with larger distances.

### Cited Findings
- **[III/VC/SA] sure (developer, secondhand).** Vermeij (3 Oct 2024): cars the camera would see spawn about **70 m**
  away and are removed at about **90 m**. Off-screen cars spawn about **15 m** away and are removed at **25 m**. Cars
  spawn on road nodes at the right distance with no other car near; if no node qualifies, streets can be "empty or
  unusually busy". Looking backwards counts the road ahead as off-screen, so speedrunners clear traffic that way. For SA
  he changed it so a car must be off-screen for **at least 2 s** before removal ("This fixed it").
  — [LibertyCity.net](https://libertycity.net/news/8122-how-cars-appear-and-disappear-in-the.html);
  [MeinMMO, 28 Oct 2024](https://mein-mmo.de/en/there-are-so-many-cars-in-gta-that-rockstar-needs-a-trick-to-manage-the-traffic,1191346)
- **[IV] likely (secondary).** MeinMMO says **GTA IV used the same algorithm with larger distances**, and that Vermeij
  did not say whether V or VI do. — [MeinMMO](https://mein-mmo.de/en/there-are-so-many-cars-in-gta-that-rockstar-needs-a-trick-to-manage-the-traffic,1191346)
- **[III] sure (code); the numbers differ from Vermeij's.** `GenerateOneRandomCar` in re3 (lengths in metres; speeds
  in game units per 1/50 s):
  - Count gate: stop when `NumRandomCars` >= `m_fRoadDensity * zone.carDensity * CarDensityMultiplier *
    CarNumberMultiplier`. Hard gate: firetrucks + ambulances + parked + mission + police + random >=
    `MaxNumberOfCarsInUse`. **Parked cars count against the same cap.**
  - Where to spawn (preferred distance, cone): on foot or slow, alternate frames between **120 m ahead inside a 45° cone**
    (cos 0.707) and **40 m to the side**. Above speed 0.4 (about 72 km/h), 2 of 4 frames go **120 m ahead in a narrow
    ~32° cone** (cos 0.85), 1 of 4 goes 120 m ahead in the 45° cone, 1 of 4 to the side at 40 m. Above speed 0.1
    (about 18 km/h): 1 narrow-ahead, 1 wide-ahead, 2 side. Top-down camera: 40 m all round.
  - Visibility: an on-screen spot is rejected unless it is **110-130 m** away (x `GenerationDistMultiplier`) and not
    within 90 m of the camera; an off-screen spot is rejected if farther than **50 m**.
  - Space: `FindObjectsKindaColliding` with a **10 m** radius, so no spawning on top of a car or ped.
  - Approach test: rejected when "the speed difference dotted with the target offset is >= 0", so only cars the player
    is closing on are made.
  - 1 in 64 new cars is a physics car with `DRIVINGSTYLE_AVOID_CARS` and +10 cruise speed (the occasional aggressive
    driver).
  - Cruise speed by class: default 9-14, rich 12-18, poor / special 7-10; long (over 10 m) and big vehicles x3/4.
  — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[III] sure (code).** `PossiblyRemoveVehicle`: base removal distance **50 m**, raised to **130 m** (x multiplier) when
  the car is on screen (and for police, ambulance, firetruck, car-park cars); `bExtendedRange` x1.5. A car on screen
  beyond the threshold **fades out** instead of popping. Ordinary traffic is also removed when it is off screen, more
  than **25 m** from the player, older than **5 s**, and not waiting at a light. Wrecks go 60 s after death when off
  screen and more than 7.5 m away. — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[SA] sure (code).** `GenerateRandomCars`: random cars only while **`NumRandomCars < 45`**. At game start or after a
  cutscene it calls `GenerateOneRandomCar()` **100 times** to fill the world at once and sets
  `GenerateEvenIfPlayerIsCloseCounter` = 20 for car generators. After that, **2 spawn attempts per frame**. Emergency
  vehicles about every 4 s. `RemoveCarsIfThePoolGetsFull` runs every 8th frame when fewer than 8 pool slots are free and
  deletes the nearest non-protected vehicle to the camera. Cars of interest are pruned every 64 frames after 3 min.
  — [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)
- **[IV] sure.** `vehicles.ide` (IV) has, per model, **`Frq`** ("frequency of random spawning on the streets") and
  **`MaxNum`** ("maximum number of this vehicle that can exist at once"), plus `DefDirtLevel` (traffic cars get random
  dirt from this value up to 1.0), `Swankness`, `LodMult`, and flags such as `big`, `isvan`, `sports`, `delivery`,
  `noambocc`, `onlyonhighways`, `onlyduringofficehours`, `ext_taxi`.
  — [Grand Theft Wiki, CARS (IDE Section)](https://www.grandtheftwiki.com/CARS_(IDE_Section))
- **[IV] likely.** IV's `popcycle.dat` sets, per district / zone type and time, "how many peds, scenarios, cars and
  parked cars are present" and which peds appear. An IV mod edits its `PercCopCars` / `PercCopPed` columns. (Search
  snippets of Nexus mod pages; the pages returned 403 to my fetch.) — [Nexus Mods GTA IV mod 405](https://www.nexusmods.com/gta4/mods/405/)
- **[SA] likely.** The lineage popcycle layout: a row per zone type (business, countryside ...), one set of values per
  **2-hour slot**, separate **weekday and weekend** sets, columns `#Peds` (max peds), `#Cars`, then ped-group
  percentages. (Search-snippet text that matches SA's own `popcycle.dat` header; IV's exact columns were not found.)
  — [samp-data popcycle.dat](https://huggingface.co/datasets/Opendsds/samp-data/blob/main/data/popcycle.dat)
- **[V] likely.** GTA V's popcycle splits each area into twelve 2-hour slots, with vehicle types and spawn chances that
  total 100% per slot. — [TrafficPlus docs](https://red-ita.gitbook.io/traffic-plus+/learn-more/popcycle.dat)
- **[IV] sure (script names).** IV's script command for opcode 01EB is `SET_CAR_DENSITY_MULTIPLIER` (a global runtime
  multiplier on the zone numbers, the same idea as III's `CarDensityMultiplier`).
  — [GTAG opcode 01EB](https://gtag.sannybuilder.com/opcode-database/opcode/01EB/)
- **[IV] likely.** The IV PC "Vehicle Density" setting "scales the traffic density", has "no effect on the mission
  vehicles", and "can have a significant impact on CPU performance" (community performance readme; search snippet,
  page blocked). — [GTAForums graphical performance readme](https://gtaforums.com/topic/378730-graphical-performance-readme/)
- **[IV] guess.** A traffic-mod readme says IV "could handle about 45 loaded" vehicles (the sentence is cut off; it may
  mean loaded models). — [Trafficload readme (Scribd)](https://www.scribd.com/document/420290259/Trafficload-readme-docx)
- **[Other: Midtown Madness 2] sure (developer article).** Ambient cars come from a fixed pool. When the player moves
  between cull rooms, roads that drop out give their cars back to the pool, and new roads are filled to a density of
  "total vehicle length divided by total road length". At the edge of the bubble, **two-way cars are moved to the start
  of the opposite direction** (recycled, not destroyed); one-way cars go back to the pool. The total number of ambient
  cars is a run-time parameter. — [Game Developer, "AI Madness"](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- The two sets of numbers (Vermeij's 70/90 and 15/25 m vs re3's 110-130 m on screen and 25/50 m off screen) are not
  necessarily in conflict: re3 multiplies by `GenerationDistMultiplier`, and Vermeij was speaking from memory across three
  games. Both agree on the shape: **far and on-screen OR near and off-screen, never near and visible**. (likely)
- "Keeping up at speed" is done by aiming most spawn attempts into a narrow cone ahead and by the approach test, not by a
  larger pool. (sure for III; likely for IV given "same algorithm".)
- Counting parked cars against the same cap means a street full of parked cars leaves less room for moving traffic.
  (sure for III)
- The SA "100 attempts at start" fill is the trick that hides an empty city after a load or teleport. (likely)

### Gaps
- No public figure for IV's vehicle pool size, max random cars, or its actual spawn / despawn distances.
- No decoded IV popcycle column list with vanilla numbers.
- A modder report of an IV "taxi glitch" (traffic turns ~90% taxis and 10% cop cars when too many car models are
  installed, i.e. model streaming runs out and only resident models spawn) appeared in search results, but I could not
  open the page to pin the source. A separate search summary quoted a former Rockstar developer saying IV had a similar
  model limit to the PS2 games, "maybe a bit higher" (from a Sportskeeda article that returned 405 to my fetch:
  [Sportskeeda](https://www.sportskeeda.com/gta/former-gta-3-vice-city-san-andreas-dev-explains-vehicle-limitations-ps2)). guess.

## Q3. Dummy / low-detail cars: physics LOD, on-rails cars, "superdummy", distant traffic

### Takeaway
In the lineage, almost every ambient car is a "simple" car (STATUS_SIMPLE): it slides along the path curve with no
physics and no collision. It becomes a real physics car only when something forces it to: the player comes within about
20-35 m, it must turn round, it is stuck, it must yield to a siren, or it is hit. Vermeij says it never switches back.
For GTA IV there is no public decode. What is known is that far night traffic was a light-only illusion. "Superdummy"
appears in no public source I could find.

### Cited Findings
- **[III/VC/SA] sure (developer, secondhand).** Cars more than about **20 m** away run reduced physics and do not detect
  collisions, so they "can drive through walls". When the player gets close, full physics turns on and the car "drops
  slightly until its suspension settles". **Cars do not switch back** to reduced physics once switched.
  — [LibertyCity.net](https://libertycity.net/news/8122-how-cars-appear-and-disappear-in-the.html);
  [MeinMMO](https://mein-mmo.de/en/there-are-so-many-cars-in-gta-that-rockstar-needs-a-trick-to-manage-the-traffic,1191346)
- **[III] sure (code).** Civilian cars are created `STATUS_SIMPLE`; police cars are simple only while cruising.
  `UpdateCarOnRails` moves a simple car along the path curve with `DragCarToPoint` and returns early for physics cars. A
  car switches to `STATUS_PHYSICS` when it must turn round ("can no longer be shifted without physics"), when two cars
  have stood nose to tail for more than 15 s, or (in `CarAI`) when a cruising car has been moving for over 30 s and is
  stuck (then it reverses for 400 ms), when it swerves for a siren, and when given a new route.
  — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp);
  [re3 CarAI.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarAI.cpp)
- **[III] sure (code).** Switch distances: `FindSwitchDistanceClose()` = **30 m**; `FindSwitchDistanceFarNormalVehicle()`
  = close + 5 = **35 m**; `FindSwitchDistanceFar()` = **50 m** for police. The 5 m gap is hysteresis.
  — [re3 CarAI.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarAI.cpp)
- **[SA] sure (code).** On-rails cars are time-sliced. `SlowCarOnRailsDownForTrafficAndLights` runs its traffic and light
  check only when `((frame + m_nRandomSeed) & 3) == 0`, i.e. every 4th frame, with cars spread over the 4 frames by
  their random seed. Speed ramps up 0.05 x timestep and down 0.7 x timestep. `SwitchVehicleToRealPhysics` and
  `SwitchBetweenPhysicsAndGhost` exist as functions (bodies not decoded in the file I read).
  — [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)
- **[IV] likely (article framing).** IV at night showed headlights moving along distant roads, but "there were no fully
  simulated cars attached to them". (GTAboom article built on a Vermeij interview; it is unclear whether this line is
  his or the writer's.) — [GTAboom](https://www.gtaboom.com/exclusive-if-an-npc-walks-into-a-wall-the-illusion-breaks-how-gta-really-feels-alive-aa3d)
- **[IV] sure (exists) / guess (what it is).** The IV community patch FusionFix has a "Distant Lights" toggle tied to its
  Project2DFX integration, so the far light streams are a separate render feature.
  — [GTAIV.EFLC.FusionFix](https://github.com/ThirteenAG/GTAIV.EFLC.FusionFix/)
- **[IV/V] guess (forum).** A BeamNG forum user says IV and V both use very low-poly distant traffic with no AI or
  collision that follows the AI paths and fades out as you approach. — [BeamNG forum](https://www.beamng.com/posts/1958596/)
- **[V] likely.** GTA V mods remove "very distant LOD traffic" and low-LOD cars that fill the far view, which shows a
  separate far traffic layer exists in V. — [Infinite Population](https://da.gta5-mods.com/misc/infinite-population);
  [Daytime Distant Cars Removed](https://ca.gta5-mods.com/misc/distantcar-s)
- **[V] likely.** A GTA V graphics study: "All the little lights you see in the far distance are real, you can drive
  towards them"; detail rises until the full car is drawn. (Search summary; not read in full.)
  — [Adrian Courrèges, GTA V graphics study part 2](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study-part-2/)
- **[V] sure (exists) / guess (meaning).** GTA V has a native `SET_DISABLE_PRETEND_OCCUPANTS` (hash 0x25367DE49D64CF16).
  By its name, traffic cars normally carry "pretend" occupants rather than full driver peds.
  — [LCPDFR NativeDB (GTA V vehicle natives)](https://www.lcpdfr.com/resources/nativedb/index/vehicle/)
- **[Other: Midtown Madness 2] sure (developer article).** Ambient cars use a "partially simulated" model and switch to
  full physics when they hit the player or an obstacle, **then go back to the partial model once stopped**. Ground
  following: probe the terrain at three corners; on flat roads just use the rail's height; distant cars take their
  orientation from the rail. — [Game Developer, "AI Madness"](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- Two ways to handle "physics car far from player": Rockstar never goes back (the car stays physical until it is
  removed, which off screen at 25-50 m happens soon anyway). Angel Studios goes back once the car is stopped. Both avoid
  a visible snap near the camera. (likely)
- The 4-frame stagger keyed on a per-car random seed is the cheap time-slicing pattern: spread the expensive "look ahead"
  scan over frames, while the cheap "advance along the curve" runs every frame. (sure for SA)
- GTA IV's own LOD tiers (if any beyond simple vs physics) are not public. The word "superdummy" did not appear in any
  public source I found for IV or V. (sure that it was not found)

### Gaps
- IV's switch distances, whether IV has more than two sim tiers, and IV's far-traffic implementation are not documented
  publicly. Searches for "superdummy" found nothing.

## Q4. Traffic lights and junctions; how peds cross

### Takeaway
IV's lights run one fixed cycle everywhere (about 10 s red to green, 12 s green plus amber to red), ignore traffic, have
no turn filters, and give peds a walk signal when the crossing traffic does not conflict. Cars stop on red and never get
impatient. The III design (which a search summary says IV kept) stores each junction's phase in the road nodes at load
time, so a car only reads its node.

### Cited Findings
- **[IV] likely (fan wiki observation).** "All traffic lights systems operate at the same speed and do not consider
  traffic flow or congestion." Red takes 10 s to turn green, and 12 s (with amber) to turn back to red. Amber never
  flashes. Two-lane one-way signals switch together with no turn filters. Algonquin's grid junctions usually have three
  signal poles; Broker, Dukes and Bohan usually one. — [GTA Wiki, Street Accessories](https://gta.wiki/w/Street_Accessories)
- **[IV] likely.** Cars stop on red, go on green and prepare to stop on amber. Fast AI cars meeting green-to-red usually
  stop at the last moment; some stop past the line and then go through. Long jams do not make drivers impatient, and
  they normally do not run reds. Taxis told to hurry do run reds. Emergency vehicles ignore signals (ambulances often
  crash). Some IV lights are misprogrammed ("stop at the green light and go at the red light"). A knocked-down pole is
  still obeyed by the AI. — [GTA Wiki, Street Accessories](https://gta.wiki/w/Street_Accessories)
- **[IV] likely.** Peds cross only on the white walking figure, unless distressed or pushed. The figure shows when
  crossing traffic does not cross the crosswalk. It flashes in the last 2 s of its 12 s window, and peds hurry. Because
  there are no turn filters, turning cars "nearly or fully run down pedestrians", which the wiki says happens at almost
  every intersection in Liberty City. One light model (nytraflite8) walks peds into traffic.
  — [GTA Wiki, Street Accessories](https://gta.wiki/w/Street_Accessories)
- **[III] sure (developer).** Liberty City (III) lights cycled three states: north/south, east/west, **pedestrians**. The
  cycle came from the light model's orientation and was stored in the road nodes at startup. Drivers kept obeying after
  the player knocked a pole down. A 1-star wanted level for running a red was tried and removed.
  — [Sportskeeda (Vermeij, 14 Feb 2025)](https://opera.sportskeeda.com/gta/news-gta-3-dev-reveals-traffic-lights-worked-game);
  [GamesRadar](https://www.gamesradar.com/games/grand-theft-auto/gta-3-originally-gave-players-a-wanted-level-for-running-a-red-light-but-this-was-not-popular-with-the-team-so-a-developer-quickly-removed-it)
- **[III→IV] guess.** A search summary said Vermeij stated the III light logic "still worked this way in [GTA] 4". I did
  not see it on the pages I opened. — [GamesRadar](https://www.gamesradar.com/games/grand-theft-auto/gta-3-originally-gave-players-a-wanted-level-for-running-a-red-light-but-this-was-not-popular-with-the-team-so-a-developer-quickly-removed-it)
- **[III/SA] sure (code).** Light handling for an on-rails car is a speed cap: `ShouldCarStopForLight` (or
  `ShouldCarStopForBridge`) sets the car's max speed to 0, and speed ramps toward it. A car "stopped at a light" is
  never removed by the off-screen despawn rule. — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp);
  [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)
- **[IV] likely.** The paths format marks an "intersection central node" (flag bit 9), and the header counts
  intersection nodes, so junctions are first-class in the node data.
  — [Grand Theft Wiki, Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[Other: Midtown Madness 2] sure (developer article).** Junction control types: NoStop, AllwaysStop, TrafficLight,
  StopSign. At a stop sign the longest waiter goes first. **A car may enter a junction only if** the accident manager
  allows it, **the outgoing road has room for the car's full length**, and no conflicting car is already crossing. Long
  queues are handled by stopping cars at the junctions before them. Peds: states Wander → PreCrossStreet →
  WaitToCrossStreet → CrossStreet; they wait for the light.
  — [Game Developer, "AI Madness"](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- IV's ped-hit problem at turns comes straight from the missing turn filter. III's separate all-pedestrian phase
  avoided it at the cost of throughput. (likely)
- Storing the phase per node at bake / load time means the per-car junction check is a table lookup plus the global
  clock: no junction objects ticking. (likely)
- The "room on the outgoing road for the full car length" entry rule is the standard cheap gridlock guard. (sure for
  Midtown Madness)

### Gaps
- No decode of how IV links a junction to its light heads, or of IV's per-junction phase offsets (green waves).
- No source on IV stop signs or yield rules.

## Q5. Parked cars

### Takeaway
GTA IV places parked cars as **car generators**: point records with position, orientation, model hash and unknown
fields (probably colours, flags, chance) in the streamed WPL files (and the text IPL `cars` section). Scripts can turn a
generator on or off and set how many times it fires. In the lineage, parked cars count against the same vehicle cap as
moving traffic, and generators may fire near the player only during the initial fill.

### Cited Findings
- **[IV] sure.** In IV's text IPL the `cars` section "creates car generators (parked cars)"; most IV placement is in
  binary WPL. — [Grand Theft Wiki, IPL](https://www.grandtheftwiki.com/IPL)
- **[IV] sure (layout) / guess (unknown fields).** WPL "Section 3 - Parked Cars" is used only in `*_stream*.wpl` files
  (the streamed map chunks). Each record is **56 bytes**: Position X/Y/Z (floats), 3 unknown floats, a UINT32 model-name
  hash, 7 unknown INT32. — [Grand Theft Wiki, WPL](https://www.grandtheftwiki.com/WPL)
- **[IV] sure (script name).** `SWITCH_CAR_GENERATOR` (opcode 014C) "specifies the amount of times the specified car
  generator spawns a car". — [GTAG opcode 014C](https://gtag.sannybuilder.com/opcode-database/opcode/014C/)
- **[IV] likely.** IV scripts have `CREATE_RANDOM_CAR_FOR_CAR_PARK` (page title seen only).
  — [gtaconnected wiki](https://wiki.gtaconnected.com/natives.CREATE_RANDOM_CAR_FOR_CAR_PARK)
- **[IV] likely.** IV's popcycle decides parked-car numbers per district. — [Nexus Mods GTA IV mod 405](https://www.nexusmods.com/gta4/mods/405/)
- **[III] sure (code).** `NumParkedCars` is part of the `MaxNumberOfCarsInUse` total. Car-park cars use the long
  (130 m) removal distance. — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[SA] sure (code).** After the start-up fill, `CTheCarGenerators::GenerateEvenIfPlayerIsCloseCounter` = 20: generators
  are allowed to fire near the player for a short time, then normally only out of view.
  — [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)

### Inferences
- Since generator records sit in the streamed `_stream` WPL chunks, IV's parked cars come and go with map streaming,
  each chunk bringing its own spots. (likely)
- The 3 unknown floats after the position are almost certainly the orientation, and the 7 INT32 likely hold colours,
  alarm / lock chances and spawn flags, as in SA's car generators. (guess)

### Gaps
- IV generator trigger distance, out-of-view rule, total count of generators, and how many parked cars are typically
  alive at once: none found.

## Q6. Cost: CPU per car, how many cars are fully simulated

### Takeaway
No public number exists for GTA IV's CPU cost per car or for how many cars it fully simulates at once. The design
evidence says the same thing everywhere: keep almost all cars kinematic on their lane curve, run physics for only the
handful near the player, time-slice the look-ahead scans, and let each car look at only the car ahead and a small box in
front. IV's PC traffic density setting is mainly a CPU cost.

### Cited Findings
- **[IV] likely.** IV's PC traffic density setting "can have a significant impact on CPU performance".
  — [GTAForums graphical performance readme](https://gtaforums.com/topic/378730-graphical-performance-readme/)
- **[III/VC/SA] sure (developer).** Full physics only within about 20 m; beyond it there is no collision detection.
  — [LibertyCity.net](https://libertycity.net/news/8122-how-cars-appear-and-disappear-in-the.html)
- **[SA] sure (code).** Scheduling of the cost: rail-car traffic / light checks every 4th frame per car (staggered);
  pool-full pruning every 8th frame; interest-list pruning every 64th frame; 2 spawn attempts per frame.
  — [gta-reversed CarCtrl.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/CarCtrl.cpp)
- **[III] sure (code).** Obstacle scans use the world's sector lists with a fixed box: `DISTANCE_TO_SCAN_FOR_DANGER` =
  **11 m** ahead, peds more than 4 m above or below ignored, cars more than 5 m vertically apart ignored.
  — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[Other: Midtown Madness 2] sure.** "Each car only tracks the next car ahead in its lane", matching its speed when
  too close. Obstacle checks go through a grid bucketed by road vertices, with junctions as buckets. Simulating the
  whole city at once was impossible within the AI budget, hence bubbles and LOD.
  — [Game Developer, "AI Madness"](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- Within 20-35 m of the player on a city street, the number of cars in full physics is likely single digits, while the
  rest (dozens) are curve-followers. (likely, by geometry and the switch rules)

### Gaps
- No GTA IV profiling data, no per-car millisecond figures, no count of physics cars at once.

## Q7. How cars react to peds and the player, and how peds react to cars

### Takeaway
In the lineage, a car only reacts to peds predicted to be in its path within about 4 s inside an 11 m box. It slows in
proportion to distance and waits 3 s if a ped is within 2 m. The ped steps aside or dives, and random peds flee briefly
when they see the car or hear its horn. Stuck cars reverse a little and honk. Siren cars make the traffic ahead swerve
or wait. For IV, sources only describe light and crossing behaviour; driver anger, honking and fights are not
documented.

### Cited Findings
- **[III] sure (code).** `SlowCarDownForPedsSectorList`: scan box 11 m; ignore peds more than 4 m above or below; ignore
  peds not projected to be hit within **4 s** or outside the car's width + 0.5 m. If the hit point is under 10 m, speed
  is capped at `|dist - 1| * 0.1 * curSpeed`. Under 2 m the car waits 3 s (`TEMPACT_WAIT`, 3000 ms). The ped steps or
  dives aside depending on how fast the car closes (`dotVelocity` > 0.3 or > 0.1) and which side is shorter. When the
  player drives, the ped turns to look (`SetLookTimer(1500)`). Random peds flee for 2 s when they can see the car or its
  horn is sounding (`m_nCarHornTimer`). — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[III] sure (code).** Car following: `SlowCarDownForCarsSectorList` uses the same 11 m box. `STOP_FOR_CARS` drivers
  take the lowest allowed speed; `AVOID_CARS` / `PLOUGH_THROUGH` keep cruise speed; others average the two.
  — [re3 CarCtrl.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarCtrl.cpp)
- **[III] sure (code).** Stuck rescue: if a car's flat speed stays below `SQR(0.018)` for more than 2 s, it reverses
  (750 ms for cruising traffic, 1500 ms for mission cars) **and sounds the horn**. Siren yielding: cars within
  `flatSpeed * 45 + 20` ahead of a siren car swerve left or right for 2 s (side from a cross product), oncoming ones
  wait 2 s. Siren cars have a 1-in-256 chance per update to honk (`m_nCarHornTimer = 45`).
  — [re3 CarAI.cpp](https://gitlab.eientei.org/mirrors/re3/-/raw/master/src/control/CarAI.cpp)
- **[IV] likely.** IV peds wait for the walk signal unless "distressed or pushed"; turning cars nearly run them over at
  most junctions (no turn filter). — [GTA Wiki, Street Accessories](https://gta.wiki/w/Street_Accessories)
- **[IV] likely.** IV peds carry per-type stats such as Bravery, Attack, Defense and "general social and physical
  behavior" (stub page; it does not say how these drive reactions to cars).
  — [GTA Wiki, Pedestrians in GTA IV](https://gta.wiki/w/Pedestrians_in_GTA_IV)
- **[Other: Midtown Madness 2] sure.** Peds threatened by a car first look for a wall within 10 m and hug it; if there
  is none, they dive away at the last moment. Ped-ped: the lower-ID ped stops while the other steps round.
  — [Game Developer, "AI Madness"](https://www.gamedeveloper.com/programming/ai-madness-using-ai-to-bring-open-city-racing-to-life)

### Inferences
- "Predicted hit within N seconds" is the key filter: most peds near a car are never examined further, which keeps the
  check cheap even with many peds. (sure for III)
- A horn is the shared event both sides react to (the car sets a horn timer and peds read it), which costs nothing extra.
  (sure for III)

### Gaps
- IV behaviour commonly reported by players (drivers honking at a blocking player, gesturing, getting out to fight after
  a bump, swerving round a ped) has no technical source in what I found. Nothing documents IV's car-on-ped scan
  distances or its "ped hit by car" reaction tiers (ragdoll via NaturalMotion euphoria in IV is widely known but was
  not researched here).

## Q8. What this suggests for Coronado (Godot 4, C++ GDExtension, Snapdragon 685; ~60 moving cars plus parked)

### Takeaway
Every technique here is cheap and data-driven: a few sim tiers keyed on distance and visibility, spawning in a
"far-visible / near-hidden" ring biased ahead of the player, recycling cars instead of creating and destroying them,
signal phases baked into the lane graph, a "room on the exit lane" junction entry rule, look-ahead scans time-sliced over
frames, and an unsimulated light stream for the far city. Coronado already has some of this (20 Hz sim thread, interpolated
drawing, near / light / far multimesh tiers, parked-car stalls by number). The biggest remaining wins are probably the
**simulation** tiers (not just draw tiers), the spawn ring with an ahead bias, and recycling.

### Cited Findings
- Coronado's current build (from the project's own skill file): traffic `tc::Sim` on its own thread at 20 steps/s,
  main thread interpolates the last two poses; drawn as multimesh rows (near model for the 4 nearest within 22 m, light
  model to 85 m, a 60-triangle shape beyond; parked: light model within 35 m, shape to 280 m); signals share
  `ck_signal_time` with the lamps; parked cars come from `traffic_parking.h` with a stall's first car fixed by the stall
  number; traffic cars are **steered bodies** (`traffic_body.h`) and the skill records the rule "Never bring back a
  pose made from the line (`pose_at`) for a moving car". — `C:/Users/yasin/NewMap/.claude/worktrees/r11/.claude/skills/coronado-traffic-people/SKILL.md`
  (lines 22-23, 155-163)

### Inferences (concrete techniques, ordered by likely payoff)
1. **Simulation tiers, not only draw tiers** (from III's simple/physics split and SA's 4-frame stagger).
   - Tier A, near (within ~30 m, leave at ~35 m: III's 30/35 m hysteresis): the full steered body, scanning for peds and
     the player every sim step.
   - Tier B, mid (to ~85 m, the light-model range): the same steered body, but its look-ahead scan (car ahead, peds,
     signal) runs every 2nd-4th sim step, staggered by car id (`(step + id) & 3`, as SA does). The cheap integrate-along-
     lane step still runs every step, so motion stays smooth.
   - Tier C, far or off-screen (beyond 85 m, drawn as the 60-triangle shape): lane position plus leader-following only,
     no body. **This conflicts with the project's "no pose from the line for a moving car" rule**, so it needs Yasin's
     word, and it would only be safe where the car is a 60-triangle shape or off-screen.
   - Promote on any contact or player proximity, and either never demote (Rockstar) or demote only when the car is
     stopped and out of view (Angel Studios), so nobody sees a snap.
2. **Spawn ring with visibility rules** (Vermeij + re3): spawn on screen only far away (at or beyond the light-model
   edge, e.g. 90-130 m, inside a 45° cone ahead); spawn off screen close (15-50 m, behind or to the side). Never spawn
   visible and near. Reject a lane slot with any car within ~10 m. Require the new car and the player to be closing on
   each other. When the player drives above ~70 km/h, aim 3 of 4 attempts ahead and half of them in a narrow ~30° cone.
   Limit to 1-2 attempts per sim step.
3. **Despawn rules**: off screen and more than 25-50 m away, after being off screen for at least 2 s (the SA fix against
   cars vanishing when the camera swings). Never despawn a car waiting at a red. On screen only beyond ~130 m, with a
   short fade. On load or teleport, do a burst fill (SA's 100 attempts) so the street is never empty for the first
   seconds.
4. **Recycle, do not create**: a fixed pool of 60 car slots (as now), and when a two-way car leaves the bubble, move it
   to the start of the opposite direction (Midtown Madness) or to a fresh spawn slot. No allocation, no new multimesh
   instances, the same model and colour reused.
5. **Density as data**: a small table per district x 2-hour slot x weekday / weekend giving moving cars, parked share
   and model mix (popcycle). Per-model `Frq` and `MaxNum` keep variety without loading many meshes: on a phone, fewer
   distinct car meshes means fewer multimesh rows and draws (the project budget is 150 draws). Count parked and moving
   cars against one cap, as III does, so a parked-heavy street lowers moving traffic automatically. One global density
   multiplier (IV's `SET_CAR_DENSITY_MULTIPLIER`) gives a phone-quality setting for free.
6. **Junctions**: bake each junction's phase into the lane graph's nodes (III) and read one global clock (Coronado
   already shares `ck_signal_time`). Entry rule: enter only when the exit lane has room for the full car length and no
   conflicting car is crossing (Midtown Madness). That is the cheap gridlock guard. Turning cars versus crossing people:
   IV's missing turn filter made turning cars "nearly or fully run down pedestrians"; either keep III's separate
   all-pedestrian phase, or make turners yield to occupied crossings. The project notes 13-29 m crossings and 15 s
   lights, so an all-walk phase may be the simpler choice.
7. **Car and people checks, cheap**: per car, look only at the car ahead in its lane (Midtown) and at people predicted
   to be in its path within ~4 s inside an ~11 m box (III). Stop and wait 3 s under 2 m. Use a single horn timer that
   people read to step aside or flee briefly. Run this from the per-lane or per-cell lists the sim already has, not by
   asking Godot's physics.
8. **Stuck rescue**: after ~2 s nearly still with no red light and nothing ahead, reverse briefly and honk (III). If off
   screen, simply recycle the car. This removes the "stands for good" deadlocks without special cases.
9. **Far city illusion**: beyond the 280 m parked-shape range, at night, draw headlight and tail-light points sliding
   along the baked road polylines (IV's distant lights): one multimesh or particle buffer, its positions advanced on the
   GPU from a time uniform, with no simulation. In daytime, the existing 60-triangle shapes cover it.
10. **Parked cars as generators**: keep the stall-number seeding (already done). Fire a stall's generator only when its
    cell streams in and the stall is out of view or beyond ~35 m (SA allows near-player generation only during the
    first fill). A car the player has touched is marked "interesting" and kept (III's `IsThisVehicleInteresting`).

### Gaps
- None of the distances above have been measured on the Redmi. They are the lineage's values and need a phone test
  (spawns per second, ms of the traffic thread, physics-tier car count) before they are fixed.
- Whether Yasin accepts any on-the-line tier for far moving cars is his decision; the project skill currently forbids
  it for moving cars.
