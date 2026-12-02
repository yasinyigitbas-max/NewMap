# What GTA San Andreas teaches the Coronado remake (2 Dec 2026)

Yasin: "go ahead, we are gonna remake the entire game again... learn as much as you can about anything that might
help us".

**Source.** The fan project gta-reversed, downloaded on 2 Dec (commit 7beed6d) into `OUT/ref/gta-reversed`. OUT is
not in git.
- It is a reconstruction of the PC game, about 50-60 % rebuilt. The rest are stubs that call the original program.
- Four readers each went through one part of it. Their notes are in this folder, with file paths, and every finding
  is marked "read" or "inferred":
  1. `01 Player movement and animation.md`
  2. `02 World streaming and rendering.md`
  3. `03 Crowd traffic and vehicles.md`
  4. `04 Game loop and systems.md`
- **No code is copied.** Take-Two took the similar GTA III project (re3) to court. We take ideas, numbers and design;
  never code.

**What the code cannot tell us:**
- real timings (it has no profiles);
- the PS2 limits (this is the PC build);
- anything stored in the data files (handling, density tables, the missions);
- the parts that are still stubs: the core of a person's frame, the follow cameras, the car AI's driving.

## The one big lesson

San Andreas was cheap because **almost nothing was done for things that did not need it**. Most of the world asked
for nothing:
- a parked car or a still object is not on the moving list, so it costs nothing;
- a person standing still does no collision;
- a person off screen animates one bone;
- a car far away drives on rails with no physics.

Work that had to happen was spread over frames: every 4th, 8th, 17th, 32nd or 128th frame, each item on its own
offset. Every limit was a fixed number decided at the start. Our current game does the opposite: full work for every
active thing, every step.

## 1. The player and people moving (notes 01)

| | San Andreas | Coronado now |
|---|---|---|
| The body | 3 spheres, 0.35 m radius, the lowest ending 0.45 m above the soles: kerbs and stair edges never touch it | a capsule close to the ground |
| Finding the ground | one line straight down, inside the one collision check | a sphere cast, stairs rays, a rising-ground probe |
| World checks a walking step | one collision check (3 spheres + the line) | a dozen or more questions (ground, stairs, narrow, squeeze, climb) |
| A person standing still (not the player) | no collision at all | full checks (now every 6th step for the player) |
| Stairs | a surface type on the collision ("this is stairs"), not measured | measured with rays every step |
| Speed | the clip's root bone moves him (root motion); walk, run and sprint share one cycle so they stay in step | the body moves, the animation follows |
| Feet on the ground | **no foot fitting at all**: the body leans on slopes by a fixed formula (-35 to +30 degrees) | foot IK fitted with rays every step |
| Add-ons | look-at and aiming from one shared pool of 32, only on screen and near (20 / 30 / 100 m) | 11 add-ons on the skeleton every step |
| Skeleton | 32 bones, 2 per finger | 65 bones |
| Clips | kept compressed, at most 11 mixed at once | Godot AnimationTree |
| Off screen | the root bone only | full |
| Climbing | one fixed pattern of 22 spheres tested at once, only when he jumps | a search with rays while he moves |

**What this means for the new movement:**
1. **One shape check per step.**
   - The body floats above knee height, and one line down finds the ground.
   - Kerbs and stairs are smoothed by the floating body; stairs are marked as a surface in the collision when the
     city is baked, so no stairs search is needed.
   - Narrow places and squeezing come out of the same one check.
2. **The clip moves him.** He walks as far as his feet step, so the feet do not slide and need no fixing up.
3. **Feet:** SA had no foot fitting at all and looked acceptable for 2004. For a better look at low cost: fit the two
   feet only for the player and only near the camera, with one ray per foot, and only when the ground is not flat
   (stairs, kerbs, slopes). Never for far people.
4. **Look-at and hands:** from one small shared pool, only on screen and near.
5. **Climb search only when he jumps** (or presses the climb button), never while he walks.
6. **People off screen:** root bone only, no add-ons; people standing still: no collision.

## 2. The world, loading and drawing (notes 02)

**Grids.**
- Buildings and placed props sit in 50 m cells.
- Far "big buildings" (the low-detail versions) sit in 200 m cells.
- Moving things sit in a small 16 x 16 grid that wraps round.
- Only moving things are updated each frame.

**Loading.**
- One table holds every loadable thing (26,316 entries of 20 bytes). A second thread reads the files.
- Order: what the camera faces first, then by distance.
- Collision is loaded about 0.4 s ahead of a fast car, and placement data about 1.6 s ahead.
- If there is no ground within 10 m of the player, the game stops the clock and loads it. He never falls through.

**One memory limit** (50 MB on PC). When it is full, things are freed in this order:
1. least recently used;
2. behind the camera;
3. off screen;
4. unused textures.

**Detail switch, without pops.**
- The low-detail model stays until ALL its detailed pieces are loaded and fully faded in. The fade takes about
  16 frames.
- Low-detail models are drawn slightly pushed back in depth, so the two never flicker through each other.
- Loading starts 50 m before the draw distance.
- **This is the cure for our tier pops.**

**Hiding what can't be seen.**
- Up to 1,000 hand-placed occluder boxes; only those within 250 m count, 28 at most at once.
- 1,300 cull zones; tunnels switch off the outside city.

**Small data.**
- Collision is compressed to 6 bytes a point and 8 bytes a triangle.
- An upright prop stores only a position and a heading; the whole game had only 900 full matrices.
- A building record costs 56 bytes.

**Cheap looks.**
- Grass is regrown each frame from the ground's surface type and a seed, nothing stored: 100 m around the camera,
  1/8 of it updated each frame.
- Water is 301 squares, made finer only within 48 m.
- **Buildings carry baked day and night colours, blended by one number. No real-time lights on the city.**
- Time of day and weather come from one table: 8 times x 23 weathers.

**Interiors.**
- Separate places high above the map, behind a short fade and a load.
- Inside, the city is not drawn and the load radius halves.

**Fixed pools.**

| | Pool size |
|---|---|
| People | 140 |
| Vehicles | 110 |
| Objects | 350 |
| Buildings | 13,000 |
| Collision models | 10,150 |

When a pool has fewer than 8 free places, the game removes one thing before it is full.

## 3. The crowd, traffic and cars (notes 03)

**People appear in a ring.**
- In view: 42.5-50.5 m away. Out of view: 15-25 m. The ring grows with car speed.
- They are removed when off screen and over 25 m away for 4 s, and always past 54.5 m. On screen they fade.
- At most 25 random people outdoors, 40 indoors. Only 8 people models are loaded at once, one swapped now and then.

**Density is a table, not code.**
- Max people, max cars and the mix, for 20 zone types x 12 two-hour slots x weekday / weekend.
- Each new person is whatever kind is most missing.

**It throttles itself.** If loading or the crowd took 4 ms or more in a frame, nothing new is made next frame.

**Traffic.**
- At most about 45 random cars; 2 tries a frame to make one.
- Parked cars come from 500 fixed points, a quarter checked each frame, made only 140 m or more away. Each point
  remembers its model and colour.

**Three car levels.**
1. **On rails (most traffic):** no physics.
2. **Ghost:** steers without world collision, its height taken from the road graph.
3. **Full physics:** only after a crash, a burst tyre, being stuck or touching the player.

A still car stops computing after 10 frames. Wheels are 4 lines straight down.

**Lights and roads.**
- One clock runs every light in the city (a 32.8 s cycle). Cars look at the lights only every 4th frame.
- The road graph is in 750 m areas, loaded within 350 m. Each link carries its lanes, width, light phase, crossings
  and spawn odds.
- Ordinary cars pick the next road at random; only mission cars plan a route.

**People's thinking.**
- Each person keeps their 16 nearest people and cars, refreshed every 17th update.
- "Look for something to do" runs every 50 ms.
- A walker gets a compass direction and a fixed place on the pavement.
- Reactions come from tables (41 kinds of event x 6 responses x 4 relationships).
- Friends hear the news 0.3-0.8 s later.

## 4. The game's skeleton (notes 04)

**One thread runs the game.** Only file loading, the radio and sound fades have their own threads.

**Each frame, in order:**
1. the clock;
2. input;
3. loading (timed);
4. mission scripts;
5. the world;
6. the camera;
7. effects;
8. sound;
9. drawing, the HUD last.

**The clock.**
- One step per drawn frame, capped at 60 ms, so a hitch slows the world instead of jumping it.
- Mission timers move at most 300 ms a frame. The clock pauses during any blocking load.
- Slow motion is one number.
- Only fast vehicles get extra collision steps.

**Spreading work.**
- 51 places use the frame counter with offsets. For example: 1/32 of the 620 pickups each frame, 1/4 of the car
  points, one garage every 16 frames.

**The camera.**
- The camera is a sphere.
- To keep out of walls it gathers up to 100 nearby collision shapes once, then tests about 10 points along the line
  from player to camera.
- People too close to the lens are hidden.
- Cutscene cameras are ready-made curves.

**Missions.**
- Missions are data run by one script machine. Up to 96 small scripts run at once, each until it says "wait".
- Only one mission is in memory at a time.
- Each mission has a clean-up list of what it made, and every person and car is tagged "made by the game" or "made by
  a mission". Missions can lower the crowd and traffic and close roads.

**Events.**
- Something loud posts one notice on a board. Each nearby person checks it cheaply (distance first, the line of sight
  last).
- Each person has a 16-slot inbox and acts only on the most important.

**Small records everywhere.**
- Pickups are 32 bytes and become real objects only within 100 m.
- The save is 8 fixed slots, one block per system, with a checksum.
- The radar loads only the 3 x 3 tiles around him.

**Fixed budgets.**
- 1,000 particles. Effects out of view are never made.
- 300 sounds but 64 playing at once, picked by loudness.

## What to carry into the remake (my recommendations, for your decisions)

1. **One game loop in C++**, written as one readable list in a fixed order, the camera after the world. Every system
   is timed every frame.
2. **A frame budget for the Snapdragon 685, set before building.**
   - Loading gets about 3 ms; when it is over, nothing new spawns.
   - Each system gets a fixed share. A share is checked on the phone before the system is called done.
3. **A moving list.** Only things that move or think are updated. Parked cars, still objects and still people cost
   nothing.
4. **Spread work over frames** with one small helper (every N frames, each item on its own offset).
5. **Fixed pools**, sized from the phone's budget, with nothing allocated while playing; trimmed before they are full.
6. **The player:**
   - a floating body with one shape check a step;
   - the clip moves him;
   - stairs marked in the baked collision;
   - the climb search only on a jump;
   - feet fitted only near the camera and only on uneven ground.
7. **The crowd:**
   - a spawn ring, a density table by zone and hour;
   - root bone only off screen, no collision when still;
   - reactions from tables, one notice board with small inboxes.
8. **Traffic:**
   - rails by default, ghost and physics only when needed;
   - one light clock;
   - lanes and lights on the street graph's links;
   - parked cars from fixed points on the kit pieces.
9. **The city:**
   - hold the low-detail tile until its detailed pieces are fully faded in (no pops);
   - load what the camera faces first; never let him fall;
   - one memory budget, freed behind the camera first;
   - baked day and night colours on buildings; grass from a seed; occluder boxes downtown, tested against Godot's own
     occlusion on the phone.
10. **Missions as data**, one runner, a clean-up list each, every NPC and car tagged with who made it.

Not done here: none of this was measured on our phone. These are SA's numbers and designs from 2004 hardware. Each
one is to be checked on the Snapdragon 685 class before it is trusted.
