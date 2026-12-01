# GTA IV (RAGE, 2008): how Liberty City was built and streamed, and city layout as a performance tool

Rating key: **sure** = primary or reference source states it directly; **likely** = secondary source, a search-result
snippet I could not open in full, or a community wiki without a primary citation; **guess** = my inference.
Tags: **[IV]** GTA IV fact; **[III/VC/SA]** the older GTA engine (RenderWare era, same studio lineage);
**[V]** GTA V / later RAGE; **[other]** another game or research; **[Godot]** engine docs; **[Coronado]** this repo's own
measured numbers (local files).

Honest summary of the source situation: Rockstar never published a GDC-style talk on GTA IV's streaming. What is
public about IV is (a) the file formats, reverse-engineered by modders (GrandTheftWiki, GTAMods), (b) press
reviews/face-offs, and (c) ex-Rockstar developers' accounts, which are mostly about GTA III/VC/SA. Many numbers the brief
asks for (IV LOD distances, SLOD levels, memory pools, draw calls per frame) I could not find in a citable source; they
are listed under Gaps rather than guessed. GTAForums (where most IV format documentation lives) and the Nexus SISCO page
returned HTTP 403 to my fetcher.

---

## 1. Map structure in GTA IV: placement files, definitions, archives, LOD / SLOD chains, far city

### Takeaway
GTA IV keeps the GTA III-era split (definitions in IDE, placements in IPL/WPL, assets in IMG archives), but the
placements became binary WPL files keyed by model-name hashes, split per map area into "stream" files (inside the IMG)
plus special files for big/far objects ("strbig") and LOD culling ("lodcull"); LOD models live in drawable
dictionaries (WDD). The exact LOD/SLOD depth and distances for IV are not documented in any source I could reach.

### Cited Findings
- [IV] **sure** - WPL is GTA IV's binary map-placement format, "similar to Binary IPLs introduced with GTA SA"; the
  Xbox 360 uses the same structure as `.xpl`, big-endian. — [GrandTheftWiki: WPL](https://www.grandtheftwiki.com/WPL)
- [IV] **sure** - WPL header = 68 bytes (17 UINT32: version `3`, then 16 section counts). Section 0 INST records are
  48 bytes: position XYZ, quaternion XYZW, model **hash**, unknowns, then an INT32 "LOD index" (a link to the parent LOD
  instance; the wiki gives the field but not its semantics). — [GrandTheftWiki: WPL](https://www.grandtheftwiki.com/WPL)
- [IV] **sure** - WPL file families visible in the format: section 3 "Parked Cars" is "only used in `*_stream*.wpl`
  files"; section 8 "Strbig" (records with a 24-byte model name + position + rotation) only in `*_strbig*.wpl` files;
  section 9 "LODcull" (388-byte records: six floats = a box, ten hashes, ten 32-byte model names) only in
  `lodcull_*.wpl`, usually under `pc\data\maps\generic`; also CULL zones (44 bytes), garages, and "Blok". —
  [GrandTheftWiki: WPL](https://www.grandtheftwiki.com/WPL)
  - Inference from field shapes (**guess**): "strbig" = streamed *big* objects (the SA term for large map objects kept
    at long range), and each LODcull record = a box with up to ten named LOD models to cull when the camera is in that
    box (i.e. swap far models off when the detailed area around you is loaded). Not documented anywhere I could read.
- [IV] **sure** - IDE: GTA IV "doesn't use numeric IDs to index objects", it keys definitions by a hash of the model
  name. Sections: `objs`, `tobj` (time-of-day objects), `anim`, `tanm`, `mlo` (interiors, with portal information),
  `2dfx`, `amat` (audio materials), `txdp` ("virtually extends texture dictionaries" = texture-dictionary parents),
  `vnod`/`link`/`agrps`; `tree` and `lodm` are read but "not functional" in IV. — [GrandTheftWiki: IDE](https://www.grandtheftwiki.com/IDE)
- [IV] **sure** - `images.txt` (an IMGLIST in `common\data`) lists map areas; each entry "controls four files: IDE, IMG,
  WPL, XPL", with flag 1 = only definitions + archive, flag 0 = also placement data. So the map is divided into named
  areas, each with its own IDE + IMG + WPL. — [GrandTheftWiki: Images.txt](https://www.grandtheftwiki.com/Images.txt)
- [IV] **sure** - WDD "is the format used for ped models and lod models in GTA IV"; a WDD is a dictionary of several
  WDR drawables referenced by hash. So LOD models were packed many-per-file, not one file per building. —
  [GrandTheftWiki: WDD](https://www.grandtheftwiki.com/WDD)
- [IV] **sure** - GTA IV placement sections supported: `inst`, `cull`, `occl` (occlusion zones), `grge`, `cars`,
  `mlo+` (interior offsets), `2dfx`, `slow`, `vnod`, `link`, `lodm`, `mzon`; `blok` "not functional in GTA IV". —
  [GTAMods: Item Placement](https://gtamods.com/wiki/Item_Placement)
- [IV] **likely** - Map area: Liberty City + Alderney ~16.14 km^2 (6.23 sq mi), vs San Andreas 38.2 km^2, with "far less
  dead space" (no countryside). Fan-compiled, not a Rockstar figure. —
  [Insider Gaming](https://insider-gaming.com/a-list-of-every-gta-map-and-its-size/),
  [Sportskeeda](https://www.sportskeeda.com/esports/gta-series-the-map-size-every-mainline-game-series)
- [IV] **likely** - Rockstar's research team in New York shot >100,000 photographs plus hours of video; distances
  between key areas were made shorter than in real New York for play. —
  [GamesRadar](https://gamesradar.com/why-gta-iv-is-set-in-liberty-city), [Wikipedia (via search)](https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV)
- [IV] **likely (hobbyist)** - Vehicles in IV carry two LOD models per part; base model to ~10-12 m, lower model from
  ~15-20 m. — [LCPDFR conversion tutorial](https://www.lcpdfr.com/tutorials/index.action/grand-theft-auto-iv/vehicle-modification-tutorial/basics-of-converting-a-car-from-gta-sa-to-gta-iv-r3/)
- [IV] **sure** - PC version exposes "View distance, detail distance, shadow density and light distance" sliders 1-100;
  console traffic density equals "just 33 per cent" of the PC scale (Rockstar via Kikizo). From a helicopter over
  Algonquin on PC at max "you can literally see everything". —
  [Kikizo PC hands-on](https://games.kikizo.com/features/gta-iv-pc-hands-on-p1.asp)
- [V] **likely** - Later RAGE (GTA V) LOD chain names: HD, LOD, SLOD1, SLOD2, SLOD3, SLOD4 (plus ORPHANHD); each
  parent LOD entity sits in a separate placement file, at the same position, with `childLodDist` = the HD's `lodDist`
  and its own larger `lodDist`. — [FiveM docs: LODs](https://docs.fivem.net/docs/assets-manual/beginner-series/part-6/),
  tier names via [cfx.re forum (search snippet)](https://forum.cfx.re/t/lod-and-slod/2550075)
- [III/VC/SA] **sure** - In VC the engine's "big building" setup treats objects whose first LOD distance exceeds 2500
  (or with flag 0x100 IGNORE_DRAW_DISTANCE) as always-present "level 0" objects (VC reference code; the wiki says this
  does *not* document IV). — [GrandTheftWiki: IDE](https://www.grandtheftwiki.com/IDE)
- [III] **sure** - GTA III's far city: each island has low-poly horizon models of the others; Staunton has **two sets**
  of horizon models (one seen from Portland, one from Shoreside) "so the backs of skyscrapers aren't rendered"; VC
  showed low-poly skyline models only above a certain altitude. —
  [GMTK: How Rockstar fit a city into PS2 memory](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)

### Inferences
- **likely**: IV's map hierarchy is: area (images.txt entry) -> IMG archive containing per-area `_stream` WPLs + model
  drawables, texture dictionaries and collision; plus area-level WPLs for LOD/strbig instances that stay resident longer;
  plus a global `lodcull` set. LOD parents are separate instances linked by the INST "LOD index", the same scheme GTA V
  later made explicit (HD -> LOD -> SLOD1..n).
- **likely**: Hash-keyed definitions and `txdp` parent dictionaries were how IV kept memory down: many buildings point
  at a shared parent texture dictionary instead of duplicating textures.

### Gaps
- No source found for GTA IV's number of LOD levels (whether IV has SLOD tiers like V), its LOD switch distances, how
  far the far city is drawn on console in metres, or total object/instance counts. These live in GTAForums threads
  ("Documenting GTA IV data files") that returned 403.
- The meaning of `slow`, `mzon`, `lodm` in IV and of the LODcull record fields is undocumented.

---

## 2. The streaming system: what is streamed, memory, priorities, texture sharing, pop-in

### Takeaway
IV streamed everything (map drawables, textures, collision, peds/vehicles, audio) around the camera inside a
512 MB console (Xbox 360 unified; PS3 split 256 + 256). No primary source gives IV's pool sizes or priority rules;
the visible evidence is that consoles drew a short, blurry view with constant pop-in, that the PS3's mandatory HDD
install reduced pop-in, and that IV's texture streaming is notorious on PC. The core design (camera-tied sector
loading, far sectors load only the biggest structures, disc/disk locality, a defragmenting allocator, speed limits
where streaming can't keep up) is documented for GTA III and is the lineage IV grew from.

### Cited Findings
- [IV hardware] **sure** - Xbox 360: 512 MB GDDR3 shared by CPU and GPU (unified), 22.4 GB/s, plus 10 MB eDRAM.
  PS3: 256 MB XDR system + 256 MB GDDR3 video. —
  [Wikipedia: Xbox 360 technical specifications](https://en.wikipedia.org/wiki/Xbox_360_technical_specifications),
  [Wikiwand: PS3 hardware](https://www.wikiwand.com/en/articles/PlayStation_3_hardware)
- [IV] **likely** - PS3 rendered below 720p: 1120x630 per a relayed forum pixel count (N4G), "about 640p" per
  AOL/Joystiq; Xbox 360 at 720p (pixel counters, secondhand; the brief's 1152x640 figure was not confirmed). —
  [N4G](https://n4g.com/news/140310/gta-4-goes-1120and-215-630-on-ps3),
  [AOL/Joystiq "Counting pixels"](https://aol.com/2008-04-29-counting-pixels-gta-iv-runs-at-630p.html)
- [IV] **likely** - The PS3 version, "with its required HDD install, loads missions a couple seconds faster and decreases
  pop-in" (Kotaku, quoted); VideoGamer judged pop-in better on PS3, frame rate smoother on 360. —
  [AnandTech forum quoting Kotaku](https://forums.anandtech.com/threads/gtaiv-ps3-running-at-630p.171919/post-25598758),
  [VideoGamer (via search snippet)](https://www.videogamer.com/?p=123661)
- [IV] **sure** - Console draw distance was a reviewed weakness: "look off into the distance and you're met with a sea
  of blurry" (AnandTech); bit-tech: the console release was criticised for low view distance and on PC low view
  distance "meant that the pop-up was a constant pain". —
  [AnandTech review](https://anandtech.com/print/2514), [bit-tech PC review](https://bit-tech.net/reviews/gaming/pc/grand-theft-auto-iv-pc/4/)
- [IV] **likely** - A mod author calls GTA IV "notorious for its texture streaming problems": buildings arriving late or
  not at all, LODs popping, textures falling apart, crashes. — [SISCO docs, Nexus (search snippet; page 403)](https://www.nexusmods.com/gta4/mods/1453?tab=docs)
- [III] **sure** - Streaming (written by Adam Fowler) loaded "the map only around the player" and also vehicles, peds,
  sound, music, scripts; the map "involved more data than everything else combined". Models near each other in the
  world were placed near each other on the disc to limit seeks; commonly used files were duplicated on disc. A custom
  allocator moved models around to defeat fragmentation. "If we couldn't speed the streaming up any further, we had no
  option but to slow the player down": vehicle drag raised "maybe 5 or 10%" in problem zones, and a building was put
  across Portland's long straight. — [Obbe Vermeij's blog (gist)](https://gist.github.com/WillPresley/d57d48b3d5f7f7b4bde4a2a3547c7de6)
- [III] **sure** - Liberty City (III) is split into thousands of small sectors; sectors inside a square around the
  **camera** (not the player) are loaded; far sectors load only the largest structures (buildings, bridges, ships,
  cranes) so the world doesn't pop; real models fade in over the low-poly imposter. PS2: 32 MB RAM, DVD 5-6 MB/s; whole
  city ~130 MB (~77 MB models, ~45 MB textures); ~13.5 MB for city streaming (from SA's stream.ini, author's inference);
  only ~8 vehicle types resident; >500 assets exactly 2 KB and 416 exactly 4 KB (allocation-friendly sizes). The DVD
  queue served the asset nearest the current read head first. —
  [GMTK](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)
- [III] **sure** - GTA III dev: the PS2 "could only hold a few city blocks in memory", graphics loaded from disc as the
  player moved. — [TechRadar](https://www.techradar.com/news/gta-3d-how-rockstar-games-took-liberty-city-into-the-open-world)
- [IV/V] **likely** - Roadworks were placed in the middle of Algonquin's longest road ("in GTA IV or V") to slow
  players, the same trick as III's Portland building. —
  [GMTK](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)
- [other] **sure** - Marvel's Spider-Man (PS4, 2018): Manhattan ~800 tiles of 128 m square; tiles "constantly
  unloaded" behind and loaded ahead; at top swing speed ~1 new tile per second; the island did not fit in PS4 memory. —
  [PlayStation Blog interview](https://blog.playstation.com/2018/09/06/insomniac-interview-the-tech-behind-marvels-spider-man)
- [other] **likely** - Spider-Man's Fisk Tower interior is "too big to hold in memory at the same time as Manhattan", so
  a camera move hides the swap (Elan Ruskin). — [Kotaku](https://kotaku.com/insomniac-reveals-one-of-the-camera-tricks-that-makes-s-1834246823)

### Inferences
- **likely**: The PS3 install result shows IV's pop-in was I/O-bound (seek + read from optical disc), not just
  memory-bound. Pop-in is fixed by faster I/O, smaller and better-ordered files, and lead time, not only by more RAM.
- **likely**: IV inherited "slow the player where streaming can't keep up" as a design tool (Algonquin roadworks) -
  layout as a throttle, not only as an occluder.
- **guess**: With texture dictionaries shared through `txdp` parents and LOD models batched in WDD dictionaries per
  area, the number of files to seek was kept low; this matters more on a disc than on phone flash.

### Gaps
- No public figure for IV's streaming memory pool, texture budget, streaming radius, or direction/speed prioritisation.
  (PC command-line options like `-availablevidmem` exist in community lore; I found no citable source.)
- No Digital Foundry GTA IV face-off text was retrievable; Eurogamer's article would hold the console numbers.
- Obbe Vermeij discussed IV in a DF Retro video (YouTube, not fetchable as text):
  [DF Retro #028](https://www.youtube.com/watch?v=MZriPX_4NNQ).

---

## 3. Occlusion, draw distance, haze, and Algonquin's layout

### Takeaway
The GTA engine family has had hand-placed **occlusion boxes** (`occl`) since Vice City, and IV's placement format still
supports them; IV also has CULL zones and per-area LOD-cull boxes. IV's console draw distance was short and hidden by
blur/haze, and dense Algonquin hides a lot by itself. But I found no source that says Rockstar used tall buildings or
narrow streets in IV *as an occlusion strategy*; that link is an inference, supported by research on urban occlusion.

### Cited Findings
- [VC/SA/IV] **sure** - `occl` "is used to create occlusion culling zones that helps make the game run smoother";
  zones "can disable the rendering of any models that are directly behind the zones". Format (VC):
  `MidX, MidY, BottomZ, WidthX, WidthY, Height, Rotation` = an oriented box. VC had **344 entries of a max 350**;
  SA had separate files per city/interiors (`occluint`, `occluLA`, `occlusf`, `occluveg`). Removing buildings without
  removing their boxes causes things behind to pop out. — [GTAMods: OCCL](https://gtamods.com/wiki/OCCL)
- [IV] **sure** - occl is listed as supported in IV's item placement; the IV-specific format is not documented. —
  [GTAMods: Item Placement](https://gtamods.com/wiki/Item_Placement)
- [IV] **sure** - IV's WPL has CULL sections (two corner positions + model hash) and LODcull boxes naming up to ten LOD
  models. — [GrandTheftWiki: WPL](https://www.grandtheftwiki.com/WPL)
- [IV] **sure** - Console view: blurry distance, low view distance, pop-in (see section 2 sources); PC view distance up to
  the whole map from altitude. — [AnandTech](https://anandtech.com/print/2514),
  [Kikizo](https://games.kikizo.com/features/gta-iv-pc-hands-on-p1.asp)
- [III] **sure** - GTA III used per-viewpoint horizon sets so skyscraper backs facing away from the playable island are
  never built or drawn. — [GMTK](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)
- [III] **sure** - Vermeij on Manhunt: BSP trees reduced overdraw indoors but "take a long time to generate" (why open
  cities used other methods). — [Vermeij blog](https://gist.github.com/WillPresley/d57d48b3d5f7f7b4bde4a2a3547c7de6)
- [other, research] **sure** - Urban scenes are "2.5D", so building fronts can cast "occluder shadows" combined in a 2D
  bitmap; with up to 600 occluders, speed-ups of one order of magnitude (Wonka & Schmalstieg, Eurographics 1999).
  Follow-up with occluder fusion: an 8-million-polygon Vienna model on consumer hardware (2000). —
  [Occluder Shadows (TU Wien)](https://erzherzog.cg.tuwien.ac.at/research/vr/occshadow/),
  [Visibility preprocessing with occluder fusion](https://cg.tuwien.ac.at/research/publications/2000/wonka-2000-VisP)
- [other] **sure** - Assassin's Creed Unity (Paris, 2014): GPU occlusion from a depth pre-pass of the "300 best
  occluders (~600us)" downsampled to 512x256 (100 us), merged with last frame's reprojected depth (50 us), then a depth
  hierarchy (50 us), PS4 timings. Note: "mask not effective because of fog". —
  [Haar & Aaltonen, SIGGRAPH 2015](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)

### Inferences
- **likely**: In a Manhattan grid the long avenues are the exception: down a street you see far (an avenue is a
  sightline to the horizon), across a block you see nothing. So dense grids cut *average* visible content a lot but
  not the *worst case*; budgets are set by the worst view (down the longest avenue, from a bridge, from a roof or
  helicopter). IV's console answer for the worst case was short draw distance + blur, not occlusion alone.
- **likely**: Box occluders are hand-authored per block core, which suits a kit city: one box per solid block mass,
  placed by the builder of the block.
- **guess**: The AC Unity note that fog defeats depth-mask shortcuts is a reminder that haze is itself a visibility
  tool (you can shorten far LODs under heavy haze) but it does not reduce what the engine must test.

### Gaps
- No source found for whether IV's occl boxes were actually used across Algonquin, how many there are, or whether IV
  added hardware occlusion queries. No source for IV's fog/haze distances in metres.
- No Rockstar statement linking Algonquin's tall narrow blocks to performance.

---

## 4. Interiors: MLOs, portals, separate streaming

### Takeaway
IV introduced "MLO" interiors: an interior is a definition (IDE `mlo`) holding rooms/portal data and the interior's
dimensions, placed in the world by an `mlo+` offset, with its objects positioned relative to that offset - so interiors
are self-contained units that can be loaded and drawn only through their portals.

### Cited Findings
- [IV] **sure** - IDE `mlo` "creates interiors"; it holds "portal information (previously called enex connections)
  and interior dimensions", which affect things like weather; objects are placed relative to an offset set with `mlo+`
  in an IPL/WPL. — [GrandTheftWiki: IDE](https://www.grandtheftwiki.com/IDE)
- [IV] **sure** - `mlo+` "places offsets for GTA IV interiors"; the interiors themselves are defined in the IDE MLO
  section. — [GTAMods: Item Placement](https://gtamods.com/wiki/Item_Placement)
- [IV] **likely** - Ported IV interiors in GTA V/FiveM keep "proper portals so you can have nice view at city from
  interior" - i.e. the portal lets the city be seen/drawn through windows. —
  [gta5-mods MLO page (search snippet)](https://sl.gta5-mods.com/maps/mlo-michelle-karen-daniels-apartament-from-gta-4-fivem-add-on-sp)
- [SA] **sure** - SA had separate occlusion files for interiors (`occluint.ipl`). — [GTAMods: OCCL](https://gtamods.com/wiki/OCCL)
- [other] **sure** - AC Unity (2014) did "seamless interiors" as part of its "massive amounts of geometry". —
  [Haar & Aaltonen](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)
- [other] **likely** - Spider-Man swapped a large interior in behind a camera cut because it could not be resident with
  Manhattan. — [Kotaku](https://kotaku.com/insomniac-reveals-one-of-the-camera-tricks-that-makes-s-1834246823)

### Inferences
- **likely**: The MLO model = interior as its own streamable unit, culled by portal visibility, with the exterior
  shell a normal map object. Most of IV's thousands of shopfronts were not enterable; enterable interiors were a
  curated minority (general knowledge of the game; no citable count found).

### Gaps
- MLO room/portal byte layout for IV, interior counts, and the interior streaming budget: not found (GTAForums 403).

---

## 5. City design as a performance tool (sightlines, blockers, density, tall buildings)

### Takeaway
Developers do use layout to control what must be loaded and drawn (GTA III's blocking building, IV/V roadworks,
"you don't want to see from one side of the city to the other"), and research shows urban occlusion is powerful. But
density is two-sided: tall buildings are visible from far away, so a vertical city must pay for good far LODs and a
skyline, and Insomniac found hand-made distant-city LODs for Manhattan stopped scaling.

### Cited Findings
- [III] **sure** - A building was placed on Portland's long straight to stop players reaching top speed while
  buildings streamed; drag raised 5-10% in problem zones; the Dodo's wings were clipped to stop flight. —
  [Vermeij](https://gist.github.com/WillPresley/d57d48b3d5f7f7b4bde4a2a3547c7de6),
  [GMTK](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)
- [IV/V] **likely** - Roadworks in Algonquin's longest road to slow players. — [GMTK](https://gmtk.substack.com/p/how-rockstar-fit-an-entire-city-into)
- [other, practitioner] **likely** - Designer on urban streaming: blockers are the common trick; "you don't want to be
  able to see from one side of the city to the other", partly for performance, partly because it is more interesting;
  the alternative is to stream each area's LOD long before the area itself so the whole city renders, with some
  popping. — [Unreal forum: urban streaming](https://forums.unrealengine.com/t/world-composition-vs-level-streaming-for-urban-areas/70019)
- [other] **sure** - Mafia III's New Bordeaux added elevation "to give the player distant Points-of-Interest"; major
  routes "always turn back towards the center of the city"; streaming scope was set in the earliest planning. —
  [80.lv: hidden design decisions behind open-world cities](https://80.lv/articles/hidden-design-decisions-behind-believable-open-world-cities)
- [other] **likely** - Insomniac GDC 2024: the "manual distant-LOD geometry pipeline of Marvel's Spider-Man and Miles
  Morales was no longer viable" for Spider-Man 2, so distant city LODs were automated by mesh analysis. —
  [GDC 2024 session (search snippet; page 403)](https://schedule.gdconf.com/session/applied-mesh-analysis-automating-distant-city-lods-in-marvels-spider-man-2/899260)
- [other] **sure** - AC Unity's Paris: modular construction, "~10x instances compared to previous Assassin's Creed
  games", "CPU scarcest resource on consoles"; result with GPU-driven culling "1-2 orders of magnitude less drawcalls",
  CPU cost "~75% of previous AC, with ~10x objects". —
  [Haar & Aaltonen](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)
- [other] **likely** - AC Unity was reported (anonymous source) to push ">50,000 draw calls per frame" against DX11's
  "7,000 - 10,000"; Ubisoft itself said "tens of thousands of objects" visible, and blamed an "overloaded instruction
  queue". The 50k figure is unverified. —
  [PCPer](https://pcper.com/2014/11/ubisoft-responds-to-low-frame-rates-in-assassins-creed-unity/)
- [other, research] **sure** - Urban occlusion culling: an order-of-magnitude speed-up with up to 600 occluders. —
  [Wonka & Schmalstieg 1999](https://erzherzog.cg.tuwien.ac.at/research/vr/occshadow/)
- [Godot] **sure** - Godot's own docs advise adjusting level design: adding walls so the player sees less improves
  occlusion. — [Godot: Optimizing 3D performance](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html)

### Inferences
- **likely**: Density helps streaming only if it *closes sightlines from every place the camera can be*. A single hill,
  rooftop, bridge, long avenue or open waterfront re-opens the view, and then tall buildings make it worse: more mass
  above the occluder line, visible from farther away, needing far LODs with silhouettes good enough to be stared at.
- **likely**: The cheap, proven blockers are not "skyscrapers everywhere" but **terminated vistas**: T-junctions,
  offset grids, bends, a building or a plaza closing the end of a long street, overpasses, a rise in the road. These
  cut the worst-case view, which is what sets the budget.
- **likely**: AC Unity shows the other side: a dense modular city multiplies instances by ~10x and was CPU-bound on
  draw submission until GPU-driven culling; density moves cost into instance count and culling.

### Gaps
- I found no Watch Dogs, Mafia (technical), Witcher 3 or Just Cause streaming talk content in this pass; Insomniac's
  2019 talk (GDC Vault 1026496) and Sunset Overdrive streaming talk (GDC Vault 1022268) are paywalled video.

---

## 6. Instancing and draw calls: 2008 consoles, later games, mobile tile GPUs

### Takeaway
No public draw-call count exists for GTA IV. Later dense cities were CPU/draw-bound (AC Unity) and solved it with
instancing and GPU-driven culling. On phone tile-based GPUs every draw has a per-tile cost and vertices are processed
again per bin, so triangle count and draw count both matter; Godot's Mobile renderer does no automatic instancing.

### Cited Findings
- [IV] — no source found for draws per frame or batching in IV (Gap).
- [other] **sure** - AC Unity: mesh clusters of 64 triangles, GPU culling per cluster, multi-draw indirect; 20-40%
  triangles culled (backface + cluster bounds) but "only small overall gain: <10% of geometry rendering"; 30-80% of
  shadow triangles culled. — [Haar & Aaltonen](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)
- [mobile] **likely** - Adreno binning: the whole command stream goes through binning; a draw that touches only one tile
  still adds a small overhead on every tile (A5x+ trims this); a low-resolution Z (LRZ) built during binning rejects
  hidden tiles. — [Qualcomm Adreno GPU docs (search snippet)](https://developer.qualcomm.com/sites/default/files/docs/adreno-gpu/snapdragon-game-toolkit/gdg/gpu/overview.html)
- [mobile] **likely** - On tiled GPUs the vertex shader is re-run per triangle per tile at render time; Adreno counts a
  primitive for each bin it covers. — [Meta: tiled GPUs (search snippet)](https://developers.meta.com/vr/documentation/unreal/gpu-tiled/)
- [mobile] **likely** - On tile-based GPUs "the overhead is the same whether you draw a single triangle or thousands"
  (ARM, quoted). — [Mozilla wiki: Mobile GPUs](https://wiki.mozilla.org/Platform/GFX/MobileGPUs)
- [mobile] **likely** - Qualcomm: on mid-tier or older Adreno GPUs, cutting overdraw and simplifying shaders lowers power
  and heat and improves frame pacing. —
  [Qualcomm developer blog, Aug 2025](https://www.qualcomm.com/developer/blog/2025/08/optimize-performance-and-graphics-for-adreno-gpu-low-power-gaming)
- [Godot] **sure** - Automatic instancing "is only implemented in the Forward+ renderer, not Mobile or Compatibility";
  MultiMesh "allows the drawing of many thousands of objects at very little performance cost"; large worlds "may need
  to be built in tiles that can be loaded on demand". —
  [Godot: Optimizing 3D performance](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html)

### Inferences
- **likely**: On Adreno, a taller city costs mainly in **vertices** (every extra storey is geometry re-processed per
  bin) and **pixels with the full facade shader**, not in draw calls, provided kit pieces are merged/MultiMeshed.

### Gaps
- No Adreno 610-specific draw-call or triangle budget found; it must be measured on the device.

---

## 7. What this suggests for Coronado (Godot 4 C++, Snapdragon 685 / Adreno 610)

### Takeaway
GTA IV's lesson is less "build Manhattan" and more "own the worst-case view": short console draw distance hidden by
haze, per-area streaming with far sectors carrying only big masses, shared texture dictionaries, hand-placed occluder
boxes, interiors as portal units, and layout tricks (blocking building, roadworks) where streaming couldn't keep up.
Coronado's own census says its frame is not paying for distance: mid + far tiers + far ground cost about 1 ms GPU,
draws are ~80-130 per view. So a taller, denser, narrower city would **not** cut much draw cost and would add near-facade,
shadow, geometry and skyline costs. Density is worth doing for the look and for street life; do it with occlusion,
HLOD and instancing built in so it costs about the same, not expecting it to save.

### Cited Findings (Coronado's measured state)
- [Coronado] **sure** - Cells are 200 m; the whole city is ~140 cells; 12-14 cells + the far world are loaded (17-18 at
  once seen, cap 30 never hit); loaded set ~224 MB video memory; whole city 208 MB cells + 33 MB models on disk; kit
  texture memory 143 -> 38 MB after compression; the loading lead is 2 s of travel (max 200 m); the stream ring
  passes at 281 km/h. — local: `docs/RUNTIME_BAKE.md` (lines 8, 14, 52, 68, 75, 79)
- [Coronado] **sure** - Tiers: near 0-60 m, mid 60-220 m, far from 220 m; far ground is one 20k-triangle mesh, "free on
  the phone"; tier fades cost 0.1-0.4 ms GPU and 4 ms in a discard-heavy edge, so they are off. — local:
  `.claude/skills/coronado-phone-runtime/SKILL.md` section 4
- [Coronado] **sure** - Drawing census (Redmi, **Mali-G610**, 1.5x screen, apartments / gritty): plants 10.9 / 3.4 ms
  (27 % / 13 %), near buildings 7.0 / 3.3 ms (full shader 3.8 / 2.5 of it), sun shadows 4.9 / 3.4, sky reflection
  5.1 / 3.2, FXAA 3.9 / 3.6, near props 2.6 / 1.3, ground wear decals 1.9 / 1.9; **far world 0.5 / 0.7, mid buildings
  0.2 / 0.3, mid props 0.4 / 0.2**; 79-128 draws a view; 400k-1M triangles; CPU draw 1.1-2.9 ms. Halving pixels at 1.5x
  saved only 5.6 of 41 ms in the apartments ("918k triangles, the shadow pass"). The Mobile renderer has no depth
  pre-pass. — local: `docs/DRAW_CENSUS.md` (lines 77, 106-134)
- [Coronado] **sure** - The test phone is a Dimensity 8100 / Mali-G610 MC6, not an Adreno 610; an older review noted
  "Adreno is geometry-sensitive". — local: `docs/PERF_20NOV.md` line 3, `docs/OLD_GAME_SYSTEMS_REVIEW.md` line 23
- [Godot] **sure** - Occlusion culling rasterises occluders on the CPU (Embree) into a low-res buffer and tests AABBs,
  which must be fully covered; "The greatest performance benefits can be observed when using the Mobile renderer";
  "most effective in indoor scenes, preferably with many smaller rooms"; it adds CPU cost and may not pay where there
  are few occlusion opportunities; box/quad/polygon occluders exist; moving occluders forces BVH rebuilds; transparent
  materials are not baked. — [Godot: Occlusion culling](https://docs.godotengine.org/en/stable/tutorials/3d/occlusion_culling.html)
- [Godot] **sure** - Visibility ranges + `visibility_parent` give HLOD: "A single larger mesh can replace several
  smaller meshes, so that the number of draw calls can be reduced at a distance"; fade mode Disabled "provides the best
  performance"; works on MultiMeshInstance3D; can be combined with automatic mesh LOD. —
  [Godot: Visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html)

### Inferences
1. **Would denser/taller/narrower cut streaming and draw cost? Mostly no, on today's numbers.** (**likely**)
   - The part occlusion can remove (mid/far buildings, props, far world) costs ~1-1.5 ms GPU together on the test
     phone. Even perfect occlusion of everything past the first block saves little. Draws (~100) and CPU draw time
     (1-3 ms) are not the bottleneck either.
   - The costs that dominate are **near**: plants, near facades with the full shader, sun shadows, sky reflection,
     FXAA, wear decals. Taller near buildings put *more* full-shader facade pixels on screen and add shadow casters
     (sun-shadow pass already 3.4-4.9 ms); more storeys add vertices, and Adreno re-processes vertices per bin.
     Fewer trees in narrow streets would help, but because there are fewer trees, not because of density.
   - Streaming/memory is not the limit (cap 30 cells never hit; 224 MB VRAM for the loaded set). Shrinking the load
     ring from ~13 cells to ~9 saves memory you don't currently need. It may matter on a 4 GB Snapdragon 685 phone;
     measure there first.
   - Coronado is an island with a hill (residential rows on the hill) and a waterfront: those views see over the
     blocks. Tall towers would be visible from them and the sea, so the far tier would need **better** tower LODs, not
     fewer. That is the Spider-Man 2 lesson (hand-made distant city LODs stopped scaling).
2. **What a denser city would cost.** (**likely**)
   - Far LOD of tall buildings: every tower needs a far silhouette that reads from 1-2 km (roofline, setbacks, lit
     windows at night), and the far world grows from "nearly free" to a real cost. Use GTA III's trick: build far
     facades only on the sides seen from the playable area or the hill (directional skyline sets), single material,
     baked colour + window-glow atlas.
   - Memory: kit-built towers repeat modules, so texture memory barely grows (shared atlases ~ IV's `txdp` parents);
     mesh memory grows linearly with storeys if baked as merged per-cell meshes; MultiMesh of repeated floor modules
     keeps it flat.
   - Collision: tall blocks are cheap as boxes, but the streamer's limit is collision units per frame (1,200/frame,
     216k within 100 m). Keep tower collision to the ground floors + one hull.
   - Look: deep street canyons are dark; with the sky-reflection and shadow costs already high, narrow streets in
     permanent shade could allow a **shorter sun-shadow distance in the core** (guess, measure).
3. **Techniques to use in Godot 4 (C++), in priority order.** (**likely** unless marked)
   - **Terminate the long views** (cheapest, GTA-proven): T-junctions, offset grid, bends, a building closing each long
     street, a rise in the road, roadworks or a plaza where a view would run 1 km. This cuts the worst case that sets
     the budget. Keep a few deliberate long views (landmark, sea) and give those good far LODs.
   - **Hand-placed box occluders per block core** (GTA `occl` style; VC managed with 344 boxes): one `BoxOccluder3D` /
     `QuadOccluder3D` per solid block mass and per long street wall, authored with the block piece, static, never
     moved. Prefer these to baking every mesh (fewer occluder triangles = less CPU in the Embree raster). The Mobile
     renderer gains most, because it has no depth pre-pass. Main target: the **near tier in the next street** (props,
     backyard plants, room interiors behind walls), which is where the cost is, not the far tier. Measure the CPU cost
     on the Snapdragon 685's cores; turn it off where views are open (hill, waterfront).
   - **HLOD per block** via `visibility_parent`: near pieces -> one merged block mesh for mid -> the far world; fade
     Disabled (fades already measured as costly). Mirrors IV's INST LOD-index parent links and V's HD -> LOD -> SLOD.
   - **MultiMesh for repeated kit modules** (windows, balconies, AC units, floor slices): the Mobile renderer has no
     automatic instancing, so repetition must be MultiMesh or merged.
   - **Interiors as portal units** (IV's MLO): load a room's contents only when its door/window portal is within range
     and on screen; the exterior shell stays a normal piece.
   - **Speed and lead** (GTA III/IV): the stream ring already holds at 281 km/h; if a denser, heavier core misses cells,
     slow traffic there with layout (lights, roadworks, bends) before raising budgets.
   - **Measure on the real target**: the census was taken on a Mali-G610 (Dimensity 8100), much stronger than the
     Adreno 610 (my judgement, not measured here). Before any density decision, rerun the census on a Snapdragon 685
     phone and add a "tall block" test cell to see vertex and shadow cost.

### Gaps
- Not measured: Coronado on an Adreno 610; the CPU cost of Godot's occlusion culling on that SoC; whether Godot's
  occlusion culling also trims the shadow pass (not stated in the docs I read).
- No sourced guideline for street width vs. building height ratios as a visibility rule; urban-design literature was
  out of scope for this pass.
