# Foundation plan for the final rebuild

Draft 2, 2 Dec 2026. Written for Yasin. Nothing in the game was changed to write this.

Draft 2 replaces draft 1. It holds your four changes of 2 Dec (lights, people, the whole moveset, real shadows), the fixes from the independent check, and your three answers of the same evening: no 685 phone, the whole present cast kept, still people at posts.

**What it rests on**
- The two GTA studies (San Andreas, GTA IV) and the human body movement study, all on claude/perf-2x.
- The crowd design and NPC reports, the performance reports, the draw census, the play tests.
- Today's measurements of the present map and today's research on the target chips.
- The game's branch as it stands (commit 06e880a31), read through git only.

**What it does not rest on:** the story drafts. There is no decided story.

**Every budget number here is a starting number.** None is measured. Stage 0 measures each one on the loaded Redmi and confirms or replaces it. Nothing is built before that.

---

## 0. What changed from draft 1, and why

| Draft 1 said | Draft 2 says | Why |
|---|---|---|
| Law 4: nothing changes detail in view | Nothing appears or vanishes in view. A model may change only where a script shows the change moves no edge by more than one pixel | Draft 1 broke its own law (people only to 45 m, props gone at 60 m, on 180 m views) |
| Longest street view 180 m | 120 m | So people, cars and lamps can be carried to the end of every view |
| People exist within 45 m | Bodies within 45 m, then the same people as flat cards to the end of the view | Same |
| 26 people outdoors | 26 moving and 14 at places outdoors (40), 10 indoors, 4 for a mission | Your word, 2 Dec |
| No shadow maps | Real sun shadows from 10-triangle boxes, at 60 | Your word, 2 Dec |
| A new cheap mover, 40 bones | The whole moveset and the 65-joint skeleton stay. Only the every-step searches go | Your word, 2 Dec |
| Lights "could cost 2 to 11 ms on a 685" | A fixed cost for the grid, plus a small cost for each light that reaches a pixel | I read the engine patch. The 2 to 11 ms was my worst-case sum, not a measurement |
| 80,000 triangles, 90 draws | 104,000 in the picture and 6,000 in the shadow maps; 148 draws | An honest count of the worst view with 40 people, still people, shadows and rooms |
| Main thread 11.0 ms on a 685 | 13.2 ms | Movement was given 0.45 ms on the Redmi; the parts we keep cost 0.60 to 1.08 today. Animation had no line at all |
| "If 60 fails, run at 30 with twice the budget" | Withdrawn | At 30, two physics and movement steps fall in each frame. Only drawing gains |
| "26 people stand twice as close as before" | Withdrawn | 0.021 against 0.022 people a square metre: the same |
| Stage 0 on the Redmi with ratios | Stage 0 first proves a way to measure at all | The Redmi lowers its clocks under light load; small times cannot be read there |
| The game and English at stage 6 | A learning loop on the first block at stage 3 | A game is judged by play, not by a dressed street |
| Hardening last (stage 7) | The first district is hardened and can ship before any second district | You have one shot. A small finished game beats a large unfinished one |
| Drawn at 960 x 540 | 540 lines is 1200 x 540 on a 20:9 phone | Draft 1 counted a 16:9 screen: a quarter too few pixels |
| Parked cars 10 to 14 a block | 2 or 3 on the kerb a block; more only in closed yards | 14 parked cars cannot fill 6 blocks in view without cars appearing |
| A borrowed 685 phone at stages 2 and 7 | No such phone. The Redmi, loaded as heavily as a 685 would be, is the judge | Your word, 2 Dec |
| New people models, 8 loaded | The whole present cast, trimmed: 50 bodies and the 2 player bodies | Your word, 2 Dec |
| Nothing | Still people at posts, on top of the 40 | Your word, 2 Dec |

---

## 1. The plan in one page

**What we build.** A small, very dense, stylized city, built as a game level, for 60 frames a second on a Snapdragon 685 class phone. **The first target is one district as a complete small game.** The rest of the city is growth after that.

**The trade.**

| We give up | We get back |
|---|---|
| Triangles (978,000 a frame on the Redmi today, down to about 100,000) | A closed street wall on 85 % of every kerb (today 11 %) |
| Fine texture detail, normal maps, shine | A door every 12 m; four or five rooms to walk into on every block |
| The 4096 shadow map, reflections, FXAA | Sharp simple shadows from boxes; real lights at night |
| Island size (649 ha, down to 9 ha first, about 60 ha when full) | Something to do every 40 m; no unplanned empty ground |
| Models that swap where you can see it | Nothing appears or vanishes in view |
| A map copied from a real town | Streets drawn for the camera, the car and the player's body |

**Seven laws.**

1. **Budget before build.** A script measures each budget. A person does not wave it through.
2. **One block at eye height on the phone before the next.** Never a roll-out.
3. **The player's body sizes the world.** Every wall, step and gap comes from the movement study's height bands.
4. **Nothing appears or vanishes in view.** A thing may leave only by shrinking when it is under 6 pixels tall. A model may swap only where the gate script shows no edge moves by more than one pixel. The map ends the view before anything else.
5. **Every thing has a reason.** Each block has a card. A door, sign or bench that is not on the card does not count.
6. **One system, one owner, one session at a time.** A check is never changed to make work pass.
7. **Yasin judges pictures and play, in motion, on the phone.** Numbers come from the phone.

---

## 2. Target and budgets

### 2.1 The phones

| | Snapdragon 685 (target) | Redmi, Dimensity 8100 (stand-in) |
|---|---|---|
| Graphics chip speed | 1 | 10 to 14 times faster (public scores) |
| Processor speed, one core | 1 | 2.7 times faster (public scores) |

The Snapdragon 6s 4G Gen 2 is the same class as the 685. The 4 Gen 4 and Dimensity 6300 are a little better.

**There will be no 685 phone (your decision, 2 Dec).** The Redmi is loaded until it works as hard as a 685 would:

- **Graphics chip:** the whole picture is drawn 14 times in each screen refresh. 14 is the top of the 10 to 14 range; 10 is the floor.
- **Processor:** the work is timed with the clock held at full, and the time is multiplied by 2.7.

A pass under that load is this plan's pass. It also cures the Redmi's own problem: the draw census says the phone "lowers its GPU clock whenever it can still make 60 fps", so a light scene cannot be timed there; a loaded one can.

**The risk that is left.** Your quality bar names the target class. The ratio comes from public scores of other programs, and a Mali chip is not an Adreno. Loading by 14 and not 10 is the guard against that.

### 2.2 The frame: 16.7 ms at 60 frames a second

**Main thread: 13.2 ms of work on a 685.** That leaves 3.5 ms of air. It is tight.

| System | On a 685 | Same work on the Redmi at full clock | Today |
|---|---|---|---|
| Engine and scene | 2.5 ms | 0.93 ms | PC bench only: about 0.6 ms with no crowd, 1.9 to 2.3 with the old crowd |
| Animation (the player and 15 people with skeletons) | 1.5 | 0.56 | inside the row above |
| Physics step (Jolt, 60 a second) | 1.2 | 0.44 | 0.5 to 0.6 ms waiting for the step, Redmi |
| Player movement, whole moveset | 2.4 | 0.89 | 1.9 standing, 4.05 walking, per drawn frame at 44 to 48 frames a second, Redmi |
| Camera | 0.2 | 0.07 | inside movement |
| Player's vehicle | 0.5 | 0.19 | not measured alone |
| Crowd, main-thread part | 1.0 | 0.37 | deleted; the old one raised the middle frame time by 9 to 13 ms |
| Traffic, main-thread part | 0.6 | 0.22 | 0.43 ms in all, on its own thread |
| Loading, main-thread part | 1.0 at most | 0.37 | adding a cell 1.9 ms at most, its collision 2 ms (each time, not each frame) |
| Missions, events, places, learning | 0.4 | 0.15 | none yet |
| Sound | 0.4 | 0.15 | not measured |
| HUD and phone | 0.5 | 0.19 | not measured |
| Spare | 1.0 | 0.37 | |
| **Total** | **13.2** | **4.9** | |

**Other threads:** crowd thinking 2.0 ms on a 685 on its own thread, as traffic does today. Traffic and the loaders keep their own threads.

**Draw thread:** 7 ms at most on a 685 (2.6 ms on the Redmi). Today it costs 2.4 ms at 79 draws and 2.9 ms at 128, in a debug build. It hardly moves with the number of draws, so most of it is a fixed cost. Times 2.7 that is 6.5 to 7.8 ms on a 685: already at the limit. Stage 0 measures a release build before the draw limit is believed.

**Graphics chip: 13 ms at most on a 685.** That is about 0.9 to 1.3 ms on the Redmi, against 16.4 ms today. The shares below are guesses to be measured, not knowledge.

| Part | On a 685 |
|---|---|
| Drawing the shadow maps | 1.5 ms |
| The city (one colour read, baked shade, the light grid, one shadow read) | 6.0 |
| People and cars | 1.0 |
| Sky, water, see-through things, effects | 1.0 |
| Smoothing (MSAA 2x) | 0.5 |
| The scaler, up to the screen's size | 1.5 |
| HUD, at the screen's own size | 0.5 |
| Spare | 1.0 |
| **Total** | **13.0** |

**Which number is the dangerous one.** Pixels, not triangles. The performance report found that cutting triangles by 45 % on the S23 did not move its graphics load at all; what was left was "per-pixel shading and fixed passes". So the one colour read, the low drawn size and the few passes matter most.

### 2.3 The picture

| What | Budget | Today |
|---|---|---|
| Drawn size | 1200 x 540 on a 20:9 phone, scaled up by the engine's SGSR scaler in its edge mode | 720 lines, scaled up |
| Triangles in the picture | 104,000 | 978,000 on the Redmi (S23: 678,000 to 730,000) |
| Triangles in the shadow maps | 6,000 | not counted |
| Draws a frame | 148: 118 in the picture, 30 in the shadow maps | 79 to 128 |
| Texture reads a pixel | 1 colour read, the light grid, 1 shadow read | 4 on props, 6 on buildings |
| Pixels drawn twice or more | under half the screen | not measured |
| See-through pixels | under 8 % of the screen | not measured |
| Sun shadows | 2 splits of 1024 x 1024 (section 5.2) | one 4096 map, 50 m, 2 splits |
| Smoothing | MSAA 2x; no FXAA, no glow | MSAA 2x and FXAA |
| Real lights | the nearest 32 point and 32 spot | 26 lamps and 12 room lights |
| Lights on one pixel | 3 at most, by design | not limited |
| Lights that cast shadows | none (only the sun) | none |

- **Smoothing.** The report says MSAA off gave "no gain on either GPU", so 2x stays. FXAA goes: in the scaler test the plain mode "turned FXAA's steps into wobbly lines". Stage 0 shows you three ways in motion: 540 with the scaler, 540 with MSAA and the scaler, 720 plain.
- **Lights.** The grid's own work is a fixed cost every frame. Each light then costs a little on each pixel it reaches. On the Redmi, 20 lights cost 0.2 to 1.5 ms by scene. The "3 on a pixel" rule keeps the second part small. Not measured on an Adreno 610.

**How the 104,000 triangles are shared (the worst street view: a crossing, a shop door open)**

| Kind | Triangles | How it is counted |
|---|---|---|
| Buildings on the streets in view | 21,000 | 480 m of fronts at 40 a metre, one landmark |
| Block shells and skyline strips | 3,000 | 5 strips of 600 |
| Ground, kerbs, road paint | 5,500 | 6 blocks of 600, 8 streets of 200 |
| Props | 12,500 | about 160 within 60 m; lamp posts and shelters to the end of the view |
| Trees and plants | 4,000 | 10 trees of 250, low plants |
| Vehicles | 15,500 | 14 moving, 16 parked, the player's car |
| People | 23,500 | 54 bodies, 48 cards, the player |
| Still people at posts | 4,000 | 12 in view: 3 within 20 m, 9 beyond |
| Rooms seen through doors and windows | 6,000 | 2 rooms of 3,000 |
| Water, sky, effects | 3,000 | |
| HUD | 1,000 | |
| Spare | 5,000 | |
| **Total** | **104,000** | |

**How the 118 picture draws are shared:** buildings and shells 9, ground 6, props 16, trees 3, vehicles 12, people 30, still people 8, rooms 12, sky, water and effects 5, HUD 8, spare 9.

**How the 30 shadow draws are shared:** near split 21 (building boxes 4, prop boxes 4, trees 1, cars 1, people 10, the player 1), far split 8, spare 1.

**To stay inside these, the bake joins things:** all buildings of a block that share a sheet are one draw; props of one model are one draw for the whole view, filled only with those still over 3 pixels tall, and a knocked-over prop stays a row of that same draw; far people of one body model are one draw.

### 2.4 Four worst views, each with its own measured row

Budgets are set by the worst view (the GTA IV study). Each of these gets a fixed camera and a row in the phone table:

1. **A crossing with an open shop:** the table above.
2. **A roof top:** the player's block and its neighbours in full; every other block of the district as a block shell of 600 triangles; other districts as strips.
3. **The lookout or the tram viaduct:** shells, strips and water; planned, with one fixed direction of view.
4. **The waterfront arc:** water, piers, boats, the far shore as strips.

### 2.5 Memory, storage, loading

Your own aim in the memory report is about 1 GB. The app uses 1,714 to 1,917 MB today.

| What | Budget |
|---|---|
| Engine, code, Android's share | 260 MB |
| Textures | 160 MB |
| Meshes | 70 MB |
| Collision | 30 MB |
| Animation clips | 40 MB |
| Sound in memory | 60 MB |
| Game data (streets, places, text, save) | 30 MB |
| Draw targets, shadow maps and buffers | 60 MB |
| Room for loading | 120 MB |
| Spare | 170 MB |
| **Whole app** | **1,000 MB** |

- **Install size:** 2 GB at most.
- **Cold start to play:** 15 s on a 685.
- **Respawn or fast travel:** 3 s (the present rule).
- **Smoothness:** 95 % of frames on the 16.7 ms slot and none over 50 ms, on a fixed 30-second walk.
- **Heat:** the game steps down by settings, never by hitching. The steps: far shadows off, then fewer people at places, then 480 lines, then 30 frames a second. (Draft 1's "45" does not fit a 60 Hz screen.)
- **Better phones** get more lines, MSAA 4x and finer shadows. Never more people or cars: the game stays the same game.

### 2.6 Fixed pools

Nothing is created or freed while playing. When a pool is full, the game says no.

| Pool | Size |
|---|---|
| People outdoors, as bodies | 40: 26 moving, 14 at places |
| People indoors | 10 |
| Mission people | 4 |
| Far people, as cards | 48 |
| Still people at posts, in view | 12 |
| Loose falling bodies at once | 2 |
| Moving cars | 14 |
| Parked cars | 16 |
| Mission vehicles | 4 |
| Bikes | 6 |
| Knocked-over props awake | 16 |
| Rooms awake | 2 (today 16) |
| Doors awake | 8 |
| Real lights | 32 point, 32 spot |
| Particles | 300 |
| Sounds playing | 16, chosen from 64 asked for |
| Events on the notice board | 32, with an inbox of 8 a person |
| Pickups | 400 records, 12 as real objects |
| Missions in memory | 1 |
| Birds | 12 |
| Models loaded | 12 crowd bodies at a time, from the cast of 50; 8 cars |

---

## 3. The player's body sizes the world

These come from the movement study. They are fixed inputs of the asset tool, so every model fits the moves.

**Speeds:** walk 1.45 m/s, jog 2.5, run 5.8, sprint 6.1. A 90 m block takes 62 s to walk, 15 s to run and 5 s by car at 60 km/h.

| Thing in the city | Height | The study's band | The move |
|---|---|---|---|
| Kerb | 0.15 m | up to 0.30 | walk over |
| Planter, bench, low wall | 0.45 | 0.30 to 0.50 | high step |
| Barrier, railing, car bonnet | 0.90 to 1.00 | 0.50 to 1.10 | vault or climb on |
| Garden wall | 1.30 | 1.10 to 1.45 | mantle |
| Fence, van roof, shed | 1.80 to 2.00 | 1.45 to 2.10 | grab and climb |
| Garage roof, yard wall | 2.40 | 2.10 to 2.60 | jump and grab |
| Wall with a run-up | 2.80 | 2.60 to 3.00 | wall run |
| View wall | 3.20 and up | above 3.0 | cannot be climbed; also hides what is behind |

| Other sizes | Value |
|---|---|
| Door opening | 1.0 x 2.2 m (wider than a real door, for the camera) |
| Corridor | 1.4 m or more |
| Alley | 4 m |
| Squeeze gap, as a planned shortcut | 0.30 to 0.45 m |
| Stairs | riser 0.17, tread 0.28 |
| Ramps | 1 in 12 |
| Roof gap to jump | 1.8 m (sure), 3.0 m or more (cannot) |
| Storey height | 3.3 m |
| Building plan module | 3 m |

- **Every move has its place in the kit:** cover behind barriers and car bonnets, vaults over railings, the balance beam on wall tops and pipes, mantles on garden walls, the squeeze in planned gaps.
- **Nothing in the kit uses a height between two bands.** That removes most cases where a move looks wrong.
- **Hills:** pavements on a slope are flights of steps with level landings. Only the road slopes. So people's feet stand on level ground without any fitting.

---

## 4. The city

### 4.1 What we take from downtown San Diego

- **Short blocks.** Downtown's blocks are 200 by 300 feet (61 by 91 m). Short blocks mean many corners, and corners end views.
- **Districts with their own face:** an old quarter of 2 to 4 storey fronts (Gaslamp), a hill of cafes and small houses (Little Italy, Cortez), a ballpark among warehouses (East Village), towers and a station (the Core, Columbia), a waterfront arc with piers and a ferry (Marina, Embarcadero).
- **One wide sunlit street with palms:** the boulevard keeps what San Diego really feels like.
- **Planes low over the roofs,** and **a tram line** through the streets.

What we do not take: its 24 m streets everywhere and its long straight avenues. The alleys through the blocks are ours, not San Diego's.

### 4.2 Sizes

| What | New | Where the number comes from | Today |
|---|---|---|---|
| Block | 60 x 90 m | San Diego | 200 x 200 m lattice |
| Main street, front to front | 14 m | two 3 m pavements, two 3 m lanes, a 2 m parking strip | 30 to 32 m |
| Side street, one-way | 10 m | two 2.5 m pavements, one 3 m lane, a 2 m strip | |
| Alley through a block | 4 m | a 2 m car and 1 m each side | |
| The boulevard | 22 m | two 3.5 m pavements, four 3 m lanes, a 3 m median | |
| Block with its streets | 0.77 ha | | 4 ha |
| The first district | 12 blocks, about 9 ha, about 2.2 km of street | | |
| The city when full | about 70 blocks, about 60 ha, about 13 km of street | | 649 ha |

**These widths are not proven for the car or the camera.** Stage 1 builds the first district as grey boxes at these exact sizes, and you drive it and walk it before a single model is made.

### 4.3 Laws of the map (for loading and for hiding)

1. **No straight view over 120 m at street level.** Streets meet mostly at T-junctions. The grid turns 15 to 30 degrees where two districts meet. The waterfront road, the boulevard and the ring bend so that no straight line of sight is longer.
2. **A closed street wall.** On main streets the fronts touch and stand 3 storeys or more. Gaps are closed by 3.2 m walls or gates. Block middles are closed yards, reached only where a route is planned.
3. **A turn between districts.** Each seam is a bend plus a narrowing: an underpass, a gate street, a bridge over the rail cut. The next district loads while the player takes the turn, and the turn slows the car.
4. **One block is one loading cell.** At bake time a tool works out, for every stretch of street and every planned roof route, which blocks can be seen from it. The game draws only those: about 6 blocks' street faces at most.
5. **Three forms of a building, swapped only out of sight or under the one-pixel rule:**
   - its own model, used on every street it can be seen from;
   - its block's shell (600 triangles: the roofs and upper walls of the whole block, same texture), for views from roofs;
   - its district's skyline strip (600 triangles), for views from other districts and the water.
6. **Things reach to the end of the view.**
   - *People:* bodies within 45 m; beyond, the same person as a flat card of 2 triangles, to 120 m. The card keeps the body's look and its walk. A person is about 18 pixels tall at 45 m and 7 at 120 m.
   - *Parked cars:* the same car is always at the same place. It is a still model until the player is near, then it wakes as a real car with no change of look.
   - *Lamps:* the nearest 64 are real lights. Farther lamps are a glow card and a pool of light painted on the ground. A real light comes up from zero strength as it enters the nearest 64.
   - *Shadows:* to the end of the view (section 5.2).
   - *Small props:* each shrinks to nothing only while it is between 6 and 3 pixels tall. A 0.8 m bin does that at about 60 to 120 m; a 0.4 m crate at 30 to 60 m.
7. **Open views are set pieces.** The waterfront, a plaza, a park, the lookout: each is planned, has its own card and its own measured row (section 2.4).
8. **People arrive from doors and round corners,** never out of thin air.

*(Pixel sizes assume an upright view angle of 60 degrees at 540 lines. The game's real angle is read at stage 0.)*

### 4.4 Density targets

The same measurement I ran on the present map checks each new block.

| Measure | Target | Today |
|---|---|---|
| Building share of a block | 65 % or more | 5.9 % of the island, 30 % in the best zone |
| Kerb with a wall within 4 m | 85 % or more | 10.7 % within 6 m |
| Largest empty circle on ground you can walk | 12 m radius, outside planned set pieces | 82 m |
| Doors along 100 m of street | 8 or more | not counted |
| Rooms to walk into | 4 or 5 a block (about 6 a hectare) | 604 on 649 ha (0.9 a hectare) |
| Places where a person stands, sits or works | 16 or more a block | not counted |
| Still people at posts | 2 or 3 a block | none |
| Parked cars on the kerb | 2 or 3 a block | |
| Lamp places | 10 to 14 a block | |
| Signs with English to read | 20 or more a block | |
| Something to do | every 40 m of walking | |
| Blocks with a planned roof route | 30 % or more | none |

**A count is not a reason.** A door, sign or person place counts only if the block card says who uses it or what the player does with it. This stops the numbers being met with filler.

### 4.5 The districts (a sketch, names open)

| District | Face | What it gives the game |
|---|---|---|
| 1. Old Quarter | 2 to 4 storey fronts, arcades, neon, bars, a theatre | **The first district and the first game** |
| 2. Market Hill | Streets that climb, steps, cafes, small houses, a lookout | Roof and garden runs; the hill ends views |
| 3. Ballpark and Yards | Warehouses, a stadium, a rail yard, garages | Car life, a crowd stage, wide lots |
| 4. Towers | Offices, a plaza, the station, a court, a bank | Chases, a parking garage, tower shells |
| 5. Marina and Piers | A boardwalk arc, piers, a ferry, a fish market, a beach strip | Water edge, boats, the open-view set piece |
| 6. Port edge | A long fenced wall, gates, cranes behind | Cheap to draw; room for missions |

Only district 1 is fixed by this plan. Each district has its own colour sheet, sound bed, light colour, people mix and car mix.

**Since there is no story yet,** the city offers kinds of places as free slots: a home, three or four workplaces, a police desk, a hospital, shops, a rival's yard, a hideout, a crowd stage, a race loop, a roof run, a water edge. A story fills the slots later.

### 4.6 The block card

Every block has one page before it is built. I draft it; you approve it.

- who lives and works there, and at what hours;
- the 3 or more things the player can do there;
- **the English it teaches:** about 12 words on its signs and 2 or 3 short exchanges, in the order of the A1 contract;
- its doors (which open), its people places, its parked cars, its lamps;
- its routes: street, alley, roof, yard;
- what ends each of its views;
- its landmark, its sound, its colour at night;
- its budget lines, filled in by the measuring script.

---

## 5. The look

### 5.1 Style

**Stylized, not real.** Flat, readable colour with shade baked into the model's corners. One texture read. A colour sheet for each district. Big signs.

- **Night is the showpiece:** street lamps, shop windows, neon, headlights, from the light grid.
- **Day** uses the baked shade, the sun's shadows and a table of sky and light colours: 8 times of day by 3 weathers.
- **Haze** by distance, worked out at the model's corners, softens the end of a view at no cost per pixel.
- **People and cars** are in the same style, so nothing looks borrowed.
- **Signs must be readable.** A letter needs about 8 pixels. So a learning sign's letters are 0.30 m tall or more, to be read from about 17 m, and signs have their own sharp sheet. The HUD and subtitles are drawn at the screen's own size. Stage 0 tests this with a board of signs on the phone.

**How the look is chosen:** at stage 2 the same block is in the build in three looks, on a button. You walk it on the phone and choose. Stills alone hide shimmer and swaps.

### 5.2 Shadows

Your decision: real sun shadows at 60, lower in detail, from simple boxes.

- **What casts:**
  - a building: a box of 10 triangles (your 8 for the walls, plus a top), set 5 cm inside the walls so it does not fight them;
  - arcades, awnings, bridges and the viaduct: a thin box of their own, or they would cast nothing;
  - a prop: its box; a tree: two crossed cards;
  - people near the camera: the 220-triangle body;
  - a moving car: a box; a parked car: a dark patch under it, no map.
- **Near split, 0 to 20 m, 1024 x 1024, every frame.** It holds every caster that can shade that ground. So the buildings beside the street are in it too, even from 40 m off towards the sun.
- **Far split, 20 to 120 m, 1024 x 1024, every second frame.** Buildings, trees and moving cars only. The project already has this setting (`far_cascade_interval=2`).
- **Props' and people's shadows** end at the near split, fading over its last 4 m. At 20 m a bin's shadow is a few pixels.
- **What is not known:** how sharp this looks. You saw stair steps with the present map. The near split is about as fine as that; the far split is about 12 cm a dot, on long straight building edges. You judge it in motion at stage 2. A second way is kept ready: one still shadow picture for each district, redrawn only when the sun moves a step.

---

## 6. Budgets for every asset (the brief for the asset tool)

| Asset | Triangles | Texture | Collision | Other rules |
|---|---|---|---|---|
| Building, usual (a 12 m front) | 500 | the district's sheet, 2048 x 2048, one material | 24 | windows above the ground floor are in the texture; no faces on hidden sides |
| Building, corner or large | 1,000 | same | 40 | |
| Landmark | 2,500 | same or its own 1024 | 60 | one in view at most |
| Block shell | 600 a block | same | none | made by the bake from the block's buildings |
| District skyline strip | 600 a district | same | none | made by the bake |
| Shadow box | 10 | none | none | on every building and prop |
| Room to walk into, with its props | 3,000 | one 1024 sheet | 150 | 6 draws, 4 lights |
| Prop, small | 40 | the district's prop sheet, 1024 | a box | |
| Prop, medium | 120 | same | a box | |
| Prop, large | 300 | same | 12 | |
| Tree | 250 | shared | a post | 10 in view at most |
| Wall or fence, a 3 m run | 8 | the district's sheet | a box | joined into runs at bake |
| Ground of a block | 600 | ground sheet | as drawn | |
| Street between two corners | 200 | ground sheet | as drawn | |
| Car | 1,200 near, 300 far | 8 cars share one 1024 | 6 boxes | the player's car 2,000 |
| Person | 1,500 near, 600 middle, 220 far, a card beyond 45 m | 512 each | a capsule | the player's skeleton without fingers near; fewer joints farther off |
| Still person at a post | 600 within 20 m, 220 beyond, a card beyond 45 m | the body's own | a capsule | a fixed pose, no skeleton; a dark patch for a shadow |
| The player | 3,000 | 512 | a capsule | the present body trimmed, on its 65-joint skeleton, so no clip is re-fitted (today 15,587 triangles) |

**Every model also carries its marks:** doors, sign places, lamp places, people places, and each edge that can be climbed with its height band. The game reads the marks; it never searches for them.

**The gate.** A script checks every asset before it enters the repo and refuses what fails:

- triangles, texture size, collision count against this table;
- every height on a band of section 3;
- the marks are there and sit on real edges;
- the shadow box is there and inside the walls;
- for anything with two forms (car, person): both are drawn at the swap distance and no edge moves by more than one pixel.

**The look is not the gate's job.** For each kit you get one sheet of pictures of all its models before any is placed, and you say yes or no.

**The cast (your word, 2 Dec): the whole present cast is kept and trimmed.** On the branch today: 50 bodies and 2 player bodies, all made with Meshy on the Mixamo skeleton (the cast list names 47 of them).

- A trimming tool makes each body's three forms from its present mesh, on the same skeleton and with the same texture. Each form must pass the one-pixel rule.
- Main characters are trimmed the same way. For scenes where the camera is close they also get a 3,000-triangle form, like the player.
- 12 crowd bodies are loaded at a time, chosen by district and hour and changed only out of sight. The limit is draws, not memory.
- With 40 people in view from 12 bodies, one body can show three or four times in a view. Your earlier aim was "no two people in view with the same body". A second colour set for each body would help; that is extra work on each texture (decision I).

**Animation:** one skeleton for everybody. The player's clips stay as they are. About 40 clips shared by the crowd. All inside 40 MB.

---

## 7. The systems

### 7.1 The loop
- **What:** one C++ conductor runs everything in one written order: clock, input, loading, missions, the world (traffic, crowd, player, vehicles, physics), camera, effects, sound, HUD.
- **Rules:** every system is timed every frame. Work that is not urgent runs on every Nth frame, each item on its own turn. A system over its budget gives up its optional work first. Loading comes first.
- **Kept:** the shell (`city_game`), the clock.

### 7.2 World and loading
- **What:** block cells, the baked view lists, loader threads.
- **Rules from San Andreas:** load what the camera faces first; collision 0.4 s ahead of a fast car; if there is no ground within 10 m of the player, stop the clock and load; one memory limit, freed in order.
- **Budget:** 1.0 ms on the main thread in any frame; two blocks loading at once; a block ready within 150 ms on a loader thread.
- **Why it can fit:** today adding a 4 ha cell costs up to 1.9 ms on the Redmi and its collision 2 ms. A new cell is a fifth of that land, already joined into few meshes. Even so, each add must be cut into slices. San Andreas allowed itself 3 ms; this is harder.
- **Kept:** the streamer's threads and health rules. **Rebuilt:** the bake, to block cells and view lists.

### 7.3 Drawing
- **What:** five small shaders (city, people, cars, water, sky). The city shader is the baked shade times one colour read, plus the light grid and one shadow read.
- **Kept:** the engine build with its light grid and scaler patches; the project's far-split setting.
- **To test at stage 0, because the GTA IV study asks for it:** the same test scenes on the Compatibility renderer. It would lose the light grid, so it is a comparison, not a plan.

### 7.4 The player's movement
- **What stays:** the whole moveset (cover, vault, balance beam, mantle, climbs, wall run, squeeze), the 65-joint skeleton, the clips, the move code, the study's numbers and its build order.
- **What changes:** only the cost. Climbing no longer searches the world every step; on the button, the game picks the nearest marked edge from the block's list. Add-ons that run all the time run only when their move is live.
- **Budget:** 2.4 ms on a 685 (0.89 ms on the Redmi at full clock). Today's rows that stay add up to 0.60 ms on the Redmi (animation driver 0.26, player physics 0.26, hold and interact 0.09); the search that goes is 0.48.
- **The checks:** every locked check of the study is run, all of them. If one cannot apply because marks replace a search, that is your call, written down. The builder never chooses.
- **Your floor holds:** the tape stays at 0.00 cm and no cut may make the movement look worse.
- **Needs your word:** this touches `native/traversal/`. Nothing there changes until your message says "traversal OK".

### 7.5 Camera
- A sphere on a line from the player; one shape test, the answer kept while nothing moves. People too close to the lens are hidden. Budget 0.2 ms.
- **Narrow places** (the 4 m alley, the squeeze gap, a 1.4 m corridor, a small room) are tested in the grey yard at stage 1, with touch controls, before any are built.

### 7.6 Vehicles and traffic
- **Kept:** the car and bike physics and the traffic system on its own thread (0.43 ms on the Redmi).
- **Rules:** 14 moving cars; 16 parked at fixed places that keep their car; one light clock for the city; a look-ahead check every 4th step; 8 car models loaded, chosen by district.
- **Rebuilt:** the car meshes, to the budget; the street data, for the new map.
- **To measure:** the player's car runs 6 small steps inside each physics step. Its cost alone is not known.

### 7.7 The crowd
- **What:** built new in C++, as already planned. Thinking runs on its own thread.
- **Counts outdoors:** 40 bodies (26 moving, 14 at places). By nearness: 3 near with the full body, 12 middle, the rest far. Beyond 45 m the same people are cards, up to 48.
- **Still people at posts, on top of the 40:** beggars, people at motel doors, guards at entrances, a man asleep on a bench. 2 or 3 a block, 12 in view.
  - A still person is a body in a fixed pose with a small breathing sway made in the shader. No skeleton, no thinking: no processor cost. The cost is 4,000 triangles and 8 draws in the worst view.
  - When the player comes close, speaks or bumps, or something happens beside them, the still person wakes into a real body from the pool, in the same pose. Left alone, they go back to still.
  - They never walk off their post, and they are always there, so nothing appears.
- **Rules:**
  - People are made round corners and behind doors, and removed there.
  - A table for each district gives how many, by two-hour slot, weekday or weekend. It is sized so that bodies within 45 m never pass 40.
  - A person keeps one look from card to body and back.
  - Senses as in the crowd design: a view cone of about 110 degrees, 25 m by day and 12 m at night; hearing by loudness.
  - Each person keeps their 16 nearest, refreshed every 17th frame.
  - Reactions come from tables, with a limit on how many people take each part.
- **Budget:** 1.0 ms on the main thread and 2.0 ms on its own thread, on a 685. Their skeletons are in the animation row (1.5 ms with the player).
- **How a near body fits:** it walks on baked walk lines and takes its height from the line. No collision while it stands.
- **Against your earlier aims:** the design asked for about 270 people and 8 to 16 full bodies. You have since said you never saw more than about 40 on screen. 40 bodies and 3 full ones is what this plan can pay for. The behaviours can all stay.

### 7.8 Rooms
- **What:** small rooms behind real doors, no fade. A room wakes when the player is within 12 m of its door. Two awake at most.
- **Budget:** each room 3,000 triangles, 6 draws, 4 lights, and its people come from the indoor pool of 10. All of it is inside the worst-view table.
- **Rules:** a room is drawn only while its door or window is in view. From inside, the street is drawn only through the door and window.
- **Fallback:** if two real rooms cannot hold the budget, the big interiors (the theatre, the station) go behind a door fade as in San Andreas. Small shops stay real.
- **Kept:** the idea and the door code of `CityRooms`. **Rebuilt:** the rooms.

### 7.9 Places and street life
- The marks on the models (benches, counters, queues, doorways) are the places people use.
- Birds as one draw, 12 at most. Planes overhead. The tram as a moving landmark.

### 7.10 Events and law
- One notice board. Whoever causes something posts it once; nearby people check it cheaply and act only on the most important.
- Police and a wanted level come on top of it, after the first district is a game.

### 7.11 Learning English (needs no story)
- **The contract is already written:** the A1 rules in `docs/story/first_gear/A1_SYLLABUS.md` (lines of 7 words at most, about 700 words, fixed chunks, never fail on grammar) and its order of what is taught. Those need no story. Its missions and places belong to a story draft and are not used.
- **The loop, on every block:**
  1. *Meet:* the words are on the block's signs and in its people's lines, with captions.
  2. *Do:* a small job given in A1 English ("Take the box to the bakery").
  3. *Check:* the game knows if you went to the right place or said the right chunk. A wrong but clear answer still works, and the person says the right form back.
  4. *Keep:* the word goes into the phone's word book after three right uses, and money or a new door follows.
- **The first block teaches** the syllabus's first steps: hello and goodbye, numbers to 10, "Can I have ..., please?", food and drink, prices.
- **Proof:** at stage 3 the first block has this loop with about 20 words. At stage 4 a real beginner plays the district.

### 7.12 Missions
- Build the runner, not the missions. Missions are data. One is in memory at a time. Each has a clean-up list, and every person and car is marked as made by the world or by a mission. Six controls let a mission shape the world: fewer people, fewer cars, close a street, block a car model, take the controls, hold a prop until its ground has loaded.
- **Proof:** a three-step sample on the first block at stage 3.

### 7.13 Time, weather, sky, sea
- One table of colours and light by time and weather. The sun moves in steps. The sky is one draw. The sea is one sheet with waves made at its corners.

### 7.14 Sound
- 16 real voices picked each frame by loudness from up to 64 asked for. One sound bed for each district.
- **Kept:** the sound code and the files.

### 7.15 HUD, phone, map, save
- **Kept:** the HUD, the phone and its working apps, four save slots and the autosave. Each system saves its own block with a version number.

### 7.16 Systems draft 1 left out

Each gets a one-page design and a budget line before its stage. None is designed here.

| System | First needed | Note |
|---|---|---|
| Touch controls and the camera in narrow places | Stage 1 | |
| Health, failing, respawn | Stage 3 | a hospital slot exists |
| Money, one job, the word book | Stage 3 | port board items 10 to 12 |
| Talking to people, captions, the narrator | Stage 3 | port board item 13; `CityTalk` is unbuilt code in `native/later` |
| Tutorial | Stage 4 | the first block is the tutorial |
| Fighting, weapons, what the player carries | after the first game | needs the story's tone |
| Car damage | after the first game | |
| Boats, the ferry, the tram ride, fast travel | with the Marina district | |
| Radio, wardrobe, minigames | after the first game | port board items 14 and 15 |
| Settings for hearing, sight and one-hand play | Stage 5 | |
| Crash reports from players' phones | Stage 5 | |

### 7.17 Tools and gates
- **Kept:** the phone rig. It measures frame times, graphics time, draws, triangles, memory and heat, and can hide one kind of thing at a time.
- **Added:**
  - the 685 load (section 2.1 and stage 0);
  - the asset gate (section 6);
  - the cast trimmer (the present bodies to their three forms);
  - the block measurer (section 4.4);
  - the bake of view lists, block shells and skyline strips;
  - 8 fixed cameras a block at eye height. The camera is put on each spot at once; no walking run.

### 7.18 Where it lives
- On claude/perf-2x, in new folders of its own. The present game stays as it is and stays playable. A start option picks the new city, as `--citykit` did.
- Nothing from the old map is carried over without being checked on that branch first.

---

## 8. The stages

- A stage is made of steps. **Each step has its own five-line plan and your go.**
- Runs are short and direct: the camera on the subject from the first frame, 30 seconds at most. Long heat runs happen only at stage 5, on your word.
- A pass means a pass on the Redmi under the 685 load (section 2.1).

| Stage | What is made | It is done when | What you see |
|---|---|---|---|
| **0. Probe and freeze** | No game. First the way to measure, then the test scenes (below) | Every number in section 2 is replaced by a measured one, or marked "cannot be measured on the stand-in" | One table, and an answer: 60 is real, 60 needs these cuts, or 30 |
| **1. Grey** | A grey yard with every height band and every move once; the first district as grey boxes at the real street sizes, with a car | Movement is inside its budget with all the study's checks; you have walked and driven the grey district | You play it and judge feel, street widths, view lengths, how small it feels |
| **2. One block, dressed** | The brief and gate; the first models; one block to its card; three looks; the shadows | Budgets hold at the block's worst view; density targets met; each swap passes the one-pixel rule | The block on your phone in three looks, day and night; you pick the look and judge the shadows |
| **3. A game on the block** | 40 people, cars, two rooms, the sound bed, the learning loop with 20 words, money and one job, health and respawn, the sample mission | Your quality bars hold on a 30-second walk; budgets hold | You play it. Is it fun for ten minutes? |
| **4. The first district as a small game** | 12 blocks, loading at car speed, a race loop, a roof route, the tutorial, save | No late block; nothing appears in view; budgets hold at the four worst views; a beginner has played it | You play it; the learner's result; **the stop or shrink decision** |
| **5. Hardening the small game** | Heat, memory, install size and crash reports, on the Redmi under the 685 load and on the S23 | The budgets hold under the full load in a long run | A table from the phones. The small game can ship |
| **6. Growth** | One district at a time, each through the gates of stages 2 to 5; the waterfront first | Each district passes before the next starts | You play each |
| **7. The deeper game** | The story when it is decided; missions, law, fighting, the systems of 7.16 | Set when the story is | |

### Stage 0 in steps

1. **Prove the way to measure.**
   - *Processor:* a helper thread keeps the big cores busy so their clock stays up; the clock is read from the phone during the run; the time is then multiplied by 2.7.
   - *Graphics chip:* the test scene is drawn 14 times in each screen refresh. If the Redmi holds 60, one drawing costs a fourteenth of its frame.
   - *The proof:* the same scene, three runs, in a release build, gives the same answer within a stated error. If it does not, stop and say so.
2. **Graphics scenes:** empty; boxes at 60, 100 and 140 thousand triangles; 60, 120 and 180 draws; 0, 16 and 64 lights with 3 on a pixel; shadows (near split alone, both splits, the still picture); 540 with the scaler against 720; a 20:9 screen.
3. **Processor scenes:** the present player with the whole moveset in a grey yard, measured only, nothing changed; 15 skeleton bodies; the physics step; adding one block cell; a cold start.
4. **For your eyes:** the sign board and the three smoothing ways, as 10-second clips from the phone.
5. **The Compatibility renderer row.**

**What the load cannot prove:** the 10 to 14 times ratio comes from public scores of other programs, and a Mali chip is not an Adreno. That is why the load is 14 and not 10.

### The stop or shrink rule (end of stage 4)

Stage 2 measures the hours one block really takes. That number times the blocks left is the cost of each size:

| Size | What it is |
|---|---|
| Small | District 1: 12 blocks, about 9 ha. **The committed target** |
| Middle | Three districts, about 36 blocks |
| Full | Six districts, about 70 blocks |

At the end of stage 4 you decide with three facts in hand: the phone table, the learner's result, and the hours a block. If the district does not hold its budget, is not fun, or does not teach, the plan stops or changes there, with nothing else built.

---

## 9. The size of the work

Draft 1 never said this. The targets of section 4.4 mean:

| | Small (district 1) | Full (about 70 blocks) |
|---|---|---|
| Block cards | 12 | 70 |
| Building fronts placed | about 300 | about 1,750 |
| Building models to make | about 24, and 2 landmarks | about 150, and 12 landmarks |
| Rooms | about 54, from about 12 plans | about 300, from about 40 plans |
| Signs with English | 240 or more | 1,400 or more |
| People places | 190 or more | 1,100 or more |
| Things to do | about 55 | about 450 |
| Pictures for you to judge | about 250 | about 1,400 |

- In the Small game each building model stands about 12 times, in different colours and signs. Whether that reads as repetition is yours to judge at stage 2.
- 54 rooms is about what the present game already has by hand (53 places).
- I cannot give hours yet. Stage 2 measures them on the first block.

---

## 10. Kept, rebuilt, dropped

| Kept | Rebuilt | Dropped |
|---|---|---|
| The engine build (Godot 4.7.2 with the light grid and scaler patches) | The map | The 1,216 placed pieces and the 200 m lattice |
| The C++ module and its build | The bake, to block cells, view lists, shells and strips | Swaps of detail that can be seen |
| Traffic (6,933 lines) | The shaders | Normal and ORM textures |
| Car and bike physics | The crowd | The 4096 shadow map and FXAA |
| The player's moveset, skeleton, clips and move code | The cost of climbing: marks in place of searches | The cast's present heavy meshes (the lighter forms are made from them) |
| The whole cast: 50 bodies and the 2 player bodies | The cast's lighter forms, by the trimmer | |
| The streamer's threads and health rules | All models, through the asset tool | The old island's size |
| The rooms' door code | Car meshes | |
| HUD, phone, save, sound code | The street data | |
| The phone rig | | |
| The clip library and the sound files | | |
| The text table (1,820 rows, English and Turkish) | | |
| The A1 contract | | |

---

## 11. Risks and what is not proven

1. **60 frames on a 685, graphics side.** The chip must do 13 to 18 times less than today. Not measured. A known game on the same chip class (PUBG Mobile on a Snapdragon 680) measured 36 to 60.
2. **60 frames on a 685, processor side.** The main-thread table needs 13.2 of 16.7 ms on paper. Today's game does not hold 60 on the Redmi itself. What the engine's own work costs on a 685 is not known at all: the only figure is from the PC.
3. **No 685 phone, by your decision.** The load method is new and must first be shown to give the same answer three times. The ratio is from public scores, so the load is set at its top, 14.
4. **The whole moveset inside 2.4 ms.** It rests on marks replacing searches without changing how a move looks. Your floor forbids any loss of look.
5. **Shadows from boxes at 1024.** May show stair steps. You judge.
6. **Swaps under the one-pixel rule.** The rule is strict; some models may need more triangles in their far form to pass, and the table would grow.
7. **Rooms through real doors, and 1 ms of loading.** Both harder than San Andreas chose. Each has a fallback.
8. **Signs at 540 lines.** May not be readable enough for a learning game. Tested at stage 0.
9. **The asset tool.** Its quality is unknown to me. The brief and the gate limit the damage; the look is judged by you.
10. **A small city.** 9 ha is a short drive. Rooms, roofs, alleys and density are the answer; the grey district at stage 1 tells early.
11. **Repeated buildings and bodies.** 24 building models in the Small game; 12 bodies loaded at a time from the cast of 50.
12. **Trimming the cast.** A body cut from about 5,000 triangles to 1,500, 600 and 220 must keep its outline and its skin weights. Not tried yet. The one-pixel rule judges it.
13. **A seventh rebuild.** The guards are law 2, the grey district before any model, a game on one block before a district, and the stop or shrink rule.

---

## 12. Decisions that are yours

| | Decision | Where it stands |
|---|---|---|
| A | 60 frames with real shadows from boxes | **Decided by you, 2 Dec** |
| B | Keep the whole moveset; marks replace the searches | You asked to keep it. The work needs "traversal OK" at stage 1 |
| C | 40 bodies outdoors (26 moving, 14 at places), 10 indoors, 4 mission, cards beyond; 12 still people in view on top | From your words, 2 Dec |
| D | A city free of the old island's layout | Assumed yes, since there is no story |
| E | Drawn at 540 lines and scaled up | Open; you choose from clips at stage 0 |
| F | Assets made by a tool to the brief; layout by hand, block by block | Open. Your rule says "no generators"; this changes it for assets only |
| G | The stylized look | Open; you pick it on the phone at stage 2 |
| H | The first target is district 1 as a complete small game | **New in draft 2** |
| I | The whole cast kept, 12 loaded at a time. A second colour set for each body, or live with a body showing three or four times in a view | The cast: **decided by you, 2 Dec**. The colour sets: open, judged when you see a crowd at stage 3 |
| J | Who makes the asset tool: the other session's, or one built in this session to this brief | Open. Whoever makes it, the gate of section 6 judges what it makes |
| K | No 685 phone; the Redmi under the 685 load is the judge | **Decided by you, 2 Dec** |
