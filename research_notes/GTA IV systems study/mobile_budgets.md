# Mobile open-world budgets and techniques (for Coronado, Godot 4 C++, Snapdragon 685 class)

Rating key, used on every line: **sure** = read on a primary page (vendor docs, engine docs, the developer's own talk or article) during this session; **likely** = a secondary report, a search snippet of a page I could not open in full, or a single source; **guess** = my own inference from the cited facts. Pages I could not open in full are marked as such.

Coronado's own measurements quoted from the brief (not re-checked here): on the Redmi (Dimensity 8100 / Mali-G610), the frame median is 17 ms with only the player and 25.6-32.6 ms with the old crowd (about 130 people, 8 full bodies). The whole app uses about 2.2 GB. Player movement alone costs 1.0-1.6 ms per physics step in a busy street.

## 1. GTA on phones and handhelds: how they scaled population, traffic, draw distance and settings

### Takeaway
No source gives hard ped and car counts for any mobile GTA. What is documented is how they did it: stream the city from disc in small pieces, keep only a few vehicle models in memory (8 at a time on PS2), spawn cars about 70 m ahead and 15 m behind with pedestrians closer still, and hide the limits with city layout, weather and camera choices. The War Drum phone ports let the player change resolution, draw distance, visual effects, shadows and reflections. Shadows were turned on per GPU family.

### Cited Findings
- **GTA III on PS2 (32 MB RAM).** The city was about 130 MB of data across three islands, far more than the console's memory. It was streamed in as the player moved [likely: 80.lv summary of a Game Maker's Toolkit video] — [80.lv](https://80.lv/articles/how-rockstar-pulled-off-gta-3-s-huge-open-world-on-ps2/)
- Obbe Vermeij (former Rockstar North technical director): "There was no way we could fit the whole map of GTA 3 in PS2 memory." Adam Fowler wrote the streaming, which Vermeij called the hardest technical problem of the project. It was partly solved by careful city planning and weather [likely: press reports of his posts] — [GamesRadar](https://gamesradar.com/games/grand-theft-auto/gta-3-dev-says-that-the-open-world-games-hardest-technical-challenge-was-partially-solved-with-careful-city-planning-and-some-extra-windy-weather); [gamedev.net](https://gamedev.net/news/3222-how-rockstar-fit-an-entire-city-into-playstation-2-memory/)
- Vermeij on traffic in the PS2 GTAs: only **8 vehicle models** were in use at once, swapped as the player moved, and the code chose models that suited the area. A similar limit existed in GTA IV. Cars spawned **70 m in front** of the player in the direction of view and only **15 m** in other directions, and despawned once far enough away. Pedestrians worked the same way "but the distances were much closer to the player" [likely: secondary reports of his X posts and his since-deleted blog] — [Sportskeeda](https://www.sportskeeda.com/gta/former-gta-3-vice-city-san-andreas-dev-explains-vehicle-limitations-ps2); [mein-mmo](https://mein-mmo.de/en/there-are-so-many-cars-in-gta-that-rockstar-needs-a-trick-to-manage-the-traffic,1191346); [GamePro](https://www.gamepro.de/artikel/ps2-32-mb-ram-gta-san-andreas-tricks,3413612.html)
- **Liberty City Stories (PSP).** Rockstar Leeds and Rockstar North dropped RenderWare and wrote a new PSP-specific engine. Gordon Hall said the new engine plus PSP-made textures kept the game at about **30 fps** [likely: French translation of an IGN interview, plus Wikipedia citing an IGN preview] — [Journal du Geek](https://www.journaldugeek.com/2005/10/16/interview-de-gordon-hall-chez-rockstar-leeds/); [Wikipedia LCS](https://en.wikipedia.com/wiki/Salvatore_Leone)
- **Vice City Stories (PSP)** upgraded the LCS engine. Wikipedia says it reduced clumping of pedestrians and vehicles and raised the density of objects, vehicles and NPCs. A Softonic article says the PSP needed reduced traffic and fewer pedestrians in general. Softonic is the weaker source [likely; the sources conflict on emphasis] — [Wikipedia VCS](https://Www.wikipedia.org/wiki/Vic_Vance); [Softonic](https://en.softonic.com/articles/gta-liberty-city-stories-and-vice-city-stories-a-legacy-of-innovation); [GameSpot review](https://www.gamespot.com/psp/action/grandtheftautovicecitystories/review.html)
- **Chinatown Wars (DS, later iOS).** It was built from scratch for the DS by Rockstar Leeds, the PSP Stories team. It uses a top-down, freely rotating camera with a view much shorter than GTA IV's, offset by auto-lock aiming and the mini-map. GamesRadar saw a busy city with "loads of cars, civilians, trains" and no obvious pop-up. Kotaku called it underpowered next to the console games [likely: reviews only, no technical source] — [GamesRadar](https://www.gamesradar.com/grand-theft-auto-chinatown-wars-2/); [Kotaku](https://kotaku.com/grand-theft-auto-chinatown-wars-review-huang-in-a-mil-5172056); [Wikipedia](https://Www.Wikipedia.org/wiki/Chinatown_Wars)
- **GTA San Andreas mobile (War Drum Studios, 2013).** Settings include resolution, frame limiter, targeting mode, visual effects, draw distance, shadows and reflections [likely: Android Authority review, seen as a snippet] — [Android Authority](https://www.androidauthority.com/grand-theft-auto-san-andreas-android-review-326766/)
- Rockstar's SA mobile update notes say a patch "enabled shadows on Adreno GPUs", so shadows were gated by GPU family. Another patch fixed a frame limiter that held the frame rate below target. That issue came back and was fixed again in Android v2.11.277 (May 2025) [likely: snippet of the official notes] — [Rockstar Support](https://support.rockstargames.com/articles/7KIOvferIKMBzwXxxnHd6Q/grand-theft-auto-san-andreas-mobile-title-update-notes-android-ios)
- Digital Foundry found the Xbox 360 SA (scaled up from the mobile port) "functionally identical" to the original apart from a notably longer draw distance [likely: secondary quote] — [Sportskeeda](https://sportskeeda.com/gta/history-porting-disasters-gta-san-andreas); [wiki.gtaboom](https://wiki.gtaboom.com/wiki/San_Andreas_Re-release_is_the_Android_Port)
- **GTA Trilogy Definitive Edition, Netflix mobile (Dec 2023).** Digital Foundry on iPhone: frame times mostly alternated between 16 and 33 ms, with dips to 50 ms and larger stutters. Setting everything to minimum did not help. Settings include a resolution slider, a frame-rate cap and Classic Lighting [likely: search summaries of the DF and TouchArcade pages] — [Digital Foundry via mirror](https://meilu.jpshuntong.com/url-68747470733a2f2f7777772e6575726f67616d65722e6e6574/digitalfoundry-2023-grand-theft-auto-the-trilogy-the-definitive-edition-tested-on-iphone); [TouchArcade](https://toucharcade.com/2023/12/18/gta-vice-city-definitive-edition-mobile-review-controller-classic-lighting-cheats-iphone-15-pro/); [iMore](https://www.imore.com/gaming/gta-san-andreas-definitive-edition-might-have-found-its-perfect-home-on-iphone-15-pro-max-and-anyone-with-a-netflix-subscription-can-try-it-right-now-for-free)

### Inferences
- [guess] GTA's main tool for density was never "more people". It was a small working set: few vehicle and ped models in memory, spawning in a short arc in front of the camera, despawning behind. Coronado should copy this, especially the asymmetric spawn radius (70 m ahead, 15 m behind).
- [guess] Because the Definitive Edition's stutter did not improve at minimum settings, it was most likely CPU- or streaming-bound rather than GPU-bound. Frame pacing on phones is mostly a CPU and streaming problem, not only a draw problem.
- [guess] Chinatown Wars shows that camera design (a short view, top-down) is itself a budget tool. Coronado's version is sightline-blocking city planning plus fog, as GTA III did.

### Gaps
- No source found with exact ped or car counts for any mobile GTA, on mobile or on console. From memory, the re3 reverse-engineered GTA III code sets about 25 peds and 12 cars "in use" by default. I could not verify this in this session; treat it as a **guess**.
- No War Drum or Grove Street interview found on how they scaled population for phones. The full Digital Foundry Definitive Edition article (with device list and settings) could not be opened directly.
- The PSP's 32 MB RAM figure for LCS and VCS was not confirmed by a source in this session.

## 2. Other mobile open worlds: NPC and car numbers, streaming, memory, talks

### Takeaway
Shipped mobile open worlds publish almost no NPC or car counts. Their published methods agree: a separate mobile rendering pipeline, streaming by small grid tiles with a memory-capped cache, impostors or billboards for distance, texture atlases and trim sheets, and 100-200k visible triangles. The best published crowd-LOD model is console-era (Assassin's Creed Unity): three tiers, split at about 12 m and 40 m.

### Cited Findings
- **Genshin Impact.** miHoYo runs two different customized pipelines, one for PC and console and one for Android and iOS. To cut draw calls they cache shadows: the first four cascades update every frame and the last four are interleaved (Zhenzhong Yi, Unite Seoul 2020, republished by Unity Japan) [likely: slide excerpts only] — [SlideShare](https://www2.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- Genshin's minimum Android spec was Snapdragon 660 / Helio G88, 4 GB RAM, Android 10. A later post says the requirements will rise, but I did not see the new numbers [likely] — [Inven Global](https://www.invenglobal.com/valorant/articles/23589/genshin-impact-announces-device-requirement-changes-following-graphics-upgrades); [HoYoLAB](https://www.hoyolab.com/article/40408846)
- **Ember (streaming open-world RPG on iOS, Ogre engine).** These are the most concrete numbers found [sure: developer article] — [Game Developer](https://gamedeveloper.com/programming/the-technology-of-ember---streaming-open-world-on-mobile)
  - 20 m x 20 m tiles, at most 4 draw calls per tile, 4 tiles visible: 16 draw calls for the world.
  - Characters and items cost one or two draw calls each.
  - Visible triangles were kept to 100,000-200,000. Tiles ranged from two-triangle ground quads to 30,000-triangle houses.
  - Streaming uses a list capped at a set memory total. The oldest entries are evicted first, visible ones are refreshed, and the list is trimmed on low-memory warnings. Loading runs on a background thread on a dedicated core.
  - Per-tile lightmaps for the whole world would have been about 5 GB compressed, so that approach was dropped.
- **A 20 km² Unreal mobile multiplayer city.** It uses a streaming-chunk grid loaded by player position with neighbour preload, multiple LOD levels, impostors and billboards for distant objects, and per-chunk caps on objects, materials and textures. Textures are typically 1024x1024, ASTC compressed, with trim sheets and atlases. The article gives no NPC or vehicle counts [sure: the developer's own interview, but without numbers] — [80.lv](https://80.lv/articles/designing-large-scale-mobile-game-cities-production-optimization-worldbuilding-expertise)
- **Assassin's Creed Unity crowd, GDC 2015 "AI Recycling" (console).** It has three tiers [likely: a Japanese report of the talk]: — [Game Watch](https://game.watch.impress.co.jp/docs/news/20150307_691715.html); [GDC Vault](https://www.gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s)
  - "Autonomous bulk", within about 12 m: full behaviour, expensive.
  - "Puppet bulk", about 12-40 m: autonomous but with very limited behaviour.
  - "Low-res bulk", beyond about 40 m: not autonomous.
  - A pooling system swaps low-res and high-res NPCs unnoticed. The older engine was limited to about 100 NPCs, with about 20 able to speak.
- Kingdom Come: Deliverance 2 (PC/console) has nearly 2,400 NPCs, about half in one city, made possible by new AI-simulation LOD (GDC 2026) [likely: session abstract] — [GDC Vault](https://gdcvault.com/play/1035718/Supporting-Thousands-of-NPCs-in)
- **Call of Duty Mobile.** When hot, it lowers shadow distance (80 to 50), foliage LOD (1 to 0.8), target frame rate (60 to 57) and raises animation LOD (0 to 2). Average fps was about 7% higher and temperature about 2 °C lower on average (3 °C at peak) [sure: Samsung developer blog] — [Samsung Developer](https://developer.samsung.com/galaxy-gamedev/gamedev-blog/cod.html)

### Inferences
- [guess] AC Unity's 12 m / 40 m tier split maps directly onto "full bodies / middle figures / far figures" and is the best-documented pattern to copy.
- [guess] Ember's "1-2 draw calls per character" and "4 draw calls per 20 m tile" show the scale of draw-call thinking that mobile open worlds need. Coronado's hand-made pieces will have to be merged per block or per cell to get near this.

### Gaps
- No public NPC or car counts, memory budgets or tech talks found for Gangstar Vegas / New Orleans, MadOut2, Payback, Tower of Fantasy, Honkai Star Rail cities, Warzone Mobile or Asphalt. Searches returned only player guides.
- The Genshin Unite talk is mostly about console. I did not find its mobile memory figures.

## 3. Mobile GPU constraints: tiling, draw calls, triangles, skinning, crowd tricks

### Takeaway
On tile-based GPUs like Adreno, bandwidth and render-pass load/store matter more than raw maths. Common low-end budgets are 100-200 draw calls (under 500 at most) and 100-200k triangles per frame. Every skinned character costs vertex work and a draw call, and skinning runs again for shadows. Baking animation into textures (vertex animation textures, VAT) and drawing instances moves the cost off the CPU. One case study went from 20 to 80 characters on low-end devices this way.

### Cited Findings
- **Draw calls.** PlayCanvas: 100-200 draw calls for low-end mobile [likely: snippet]. Unreal: about 700 on an optimized Galaxy Tab S6 scene and under 500 on lower-end hardware [sure: Epic docs] — [PlayCanvas](https://developer.playcanvas.com/user-manual/optimization/guidelines/); [Epic](https://dev.epicgames.com/documentation/unreal-engine/optimization-and-development-best-practices-for-mobile-projects-in-unreal-engine)
- **Triangles.** Azur Games: 100,000-150,000 per frame on weaker devices [likely: snippet]. Google's Armies demo: about 210,000 triangles per frame for a stable ~30 fps, with soldiers of about 360 triangles each and towers of about 3,000 [sure: Android docs] — [Azur Games](https://azurgames.com/blog/optimizing-midcore-games-balancing-high-quality-graphics-and-performance-polygon-management); [Android Developers](https://developer.android.com/games/optimize/geometry)
- Android geometry guidance [sure]: keep triangles above 10 px in area, and cut triangles by 50% per LOD level. Too much LOD costs CPU (choosing LODs) and memory. Stay under 65,535 vertices per mesh (16-bit indices). Micro-triangles waste bandwidth and add heat, which leads to throttling — [Android Developers](https://developer.android.com/games/optimize/geometry)
- **Qualcomm Adreno best practices** [sure] — [Qualcomm](https://docs.qualcomm.com/bundle/publicresource/80-78185-2/topics/mobile_best_practices.md):
  - Every rasterized triangle should ideally shade at least 4 pixels.
  - Prefer 8- or 16-bit indices and compress vertex attributes.
  - MSAA 2x is "likely to be practically free".
  - Use fewer bins: lower resolution, fewer MSAA samples, fewer render targets.
  - Clear or don't-care load ops and merged subpasses give gains "of over 10% frametime".
  - Mediump fragment shaders can be twice as fast and twice as power-efficient.
  - Adreno rejects occluded pixels at up to 4x the fill rate. Discard, depth writes in the shader and alpha-to-coverage break early-Z/LRZ.
  - Use ASTC.
  - Render below native, for example 1080p content at 720p.
  - Present with FIFO and 3 images.
  - Create pipelines at start-up to avoid hitches.
  - Indirect draws move draw overhead from CPU to GPU.
- Since A5xx, Adreno trims draws that don't touch a tile from each tile's visibility stream [likely: snippet of Qualcomm docs] — [Qualcomm GDG](https://developer.qualcomm.com/sites/default/files/docs/adreno-gpu/snapdragon-game-toolkit/gdg/gpu/gpu.html)
- Godot docs: tile-based rendering "takes a toll on vertex performance", and skinning adds vertex processing. On mobile, use LOD models for distant characters and vehicles [likely: snippet of the Godot GPU optimization page] — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/optimization/gpu_optimization.html)
- **Skinned crowds.** Unity's Animation Instancing write-up says CPU skinning stops skinned characters from being instanced. Baking poses into textures moves skinning to the GPU, costing a little GPU to save CPU, which "is usually the biggest issue in crowd simulations". Shadow passes have to skin the characters again [likely: search snippet; the page now returns 404] — [Unity blog](https://blog.unity.com/engine-platform/animation-instancing-for-skinnedmeshrenderer)
- **Case study.** CPU skinning allowed about 20 characters on low-end devices. Baking vertex data into animation textures raised this to up to 80 [likely: developer portfolio, seen as a snippet] — [George Parrish, texture-baked animations](https://sites.google.com/view/georgeparrish/lego-star-wars/texture-baked-animations)
- **VAT memory.** One example with 81 bones, 4 clips and about 8 s at 30 fps baked to a 0.5 MB texture [likely: repo readme snippet]. Some old GPUs (Mali-400) crash on RGBAHalf textures, and float textures can sample slower than RGBA8 [likely: Wildlife Studios engineering post] — [Gitee UnityGpuInstancedAnimation](https://gitee.com/wuwuhb/UnityGpuInstancedAnimation); [Wildlife Studios](https://medium.com/tech-at-wildlife-studios/texture-animation-techniques-1daecb316657)
- **Impostors and billboards** are very cheap unless many overlap, since overdraw stacks up [sure: Godot docs] — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/optimization/optimizing_3d_performance.html)

### Inferences
- [guess] A crowd of separate skinned meshes is the worst case on mobile. It costs CPU (or compute) skinning per character, a draw call per surface, and the same again in the shadow pass. VAT plus MultiMesh turns a whole tier into one draw call per mesh surface, with "skinning" done in the vertex shader.
- [guess] Middle and far figures should cast no real-time shadow (use a blob decal or nothing), because shadows double the vertex and draw cost.

### Gaps
- No published benchmark found of how many skinned characters an Adreno 610 or similar mid-range Android GPU can draw at 30 fps. Measure this on the device.

## 4. Thermal throttling, sustained performance and frame budgets

### Takeaway
Phones cannot hold peak clocks. A modern SoC can draw over 7 W while its sustainable envelope is about 3.5 W, and a test phone throttled after about 5 minutes. Shipped games plan for this by adapting quality to temperature: shadow distance, animation LOD, frame rate, resolution. No vendor publishes a per-system millisecond split, so budgets have to be set from margins.

### Cited Findings
- Average power during sustained play can exceed 7 W on a modern smartphone SoC, above a sustainable thermal envelope of 3.5 W. Throttling is therefore unavoidable, and frame-rate caps alone can add frame-rate defects [likely: academic paper, seen as a snippet] — [Univ. of Southampton](https://eprints.soton.ac.uk/439709/1/tus_accepted_paper.pdf)
- In Arm's test, a phone overheated and throttled after about 5 minutes, and the frame rate dropped [likely: snippet] — [Arm community](https://community.arm.com/arm-community-blogs/b/graphics-gaming-and-vr-blog/posts/save-battery-modern-graphics-mobile-adpf)
- Netmarble (Game of Thrones: Kingsroad): without ADPF, fps swung between 40 and 56 from throttling. Dynamic resolution and adaptive fps driven by ADPF kept thermal headroom at or below 1.0 [likely: snippet of a Google case study] — [Android Developers](https://developer.android.com/stories/games/netmarble-got-adpf)
- Kakao Games (Ares): fps stability went from 75% to 96% with adaptive performance [likely] — [Android Developers Blog](https://android-developers.googleblog.com/2023/09/kakao-games-increased-fps-stability-through-android-adapatability.html?hl=it)
- COD Mobile's thermal ladder (section 2) is the concrete example: shadow distance, foliage LOD, animation LOD and frame rate are all lowered when hot. It also advises reducing animation update rates, since full per-frame bone updates are costly [sure] — [Samsung Developer](https://developer.samsung.com/galaxy-gamedev/gamedev-blog/cod.html)
- Godot docs: reduce the animation rate for distant or occluded meshes, using VisibleOnScreenNotifier3D/Enabler3D [sure] — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/optimization/optimizing_3d_performance.html)

### Inferences
- [guess] At 30 fps the frame is 33.3 ms. Planning the worst street to about 26-27 ms on a cool phone leaves roughly 20% for throttling and spikes. Then use thermal headroom from ADPF (Android's performance framework, read through the C++ thermal API) to drop the crowd tier counts, shadow distance and render scale before the OS cuts clocks.
- [guess] Any perf claim has to be measured after a 10-15 minute soak, not from a cold start. The "5 minutes to throttle" figure shows cold numbers flatter the device.

### Gaps
- No public per-system millisecond split (AI / physics / animation / render) for a shipped mobile open world was found.

## 5. Godot 4 on mobile: renderers, MultiMesh, skinning, occlusion, visibility ranges

### Takeaway
Godot's Mobile renderer has **no automatic instancing** (that is Forward+ only). Repeated meshes must be drawn with MultiMesh, or each copy is its own draw call. On RenderingDevice renderers, skeletons are skinned by a compute shader into a separate vertex buffer per mesh, and Godot warns that compute carries a penalty on older devices. Its own renderer table says Mobile is slower than Compatibility on older or low-end hardware, so on an Adreno 610 both must be benchmarked. Occlusion culling runs on the CPU (Embree) and helps Mobile the most. Visibility-range fades force transparency, so use the no-fade mode (hysteresis) on phones. Godot 4.4-4.5 merged Arm's mobile fixes worth several milliseconds.

### Cited Findings
- "Automatic instancing ... This is only implemented in the Forward+ renderer, not Mobile or Compatibility." Alpha-blended materials are never instanced. "MultiMesh allows the drawing of many thousands of objects at very little performance cost" [sure] — [Godot docs: optimizing 3D](https://docs.godotengine.org/en/stable/tutorials/optimization/optimizing_3d_performance.html)
- Renderer table [sure] — [Godot docs: renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html):
  - Cost: Compatibility has "low base cost, but high scaling cost". Mobile has "medium base cost, and medium scaling cost". Forward+ has the "highest base cost".
  - On older or low-end hardware, Mobile is "Yes, but slower than Compatibility", and Forward+ is "poorly optimized" on mobile.
  - Compute shaders on Mobile come "with a performance penalty on older devices".
  - Mobile has no SSAO, SSR, SSIL, SDFGI, VoxelGI, volumetric fog, TAA or FSR2. It does support LightmapGI, FXAA and MSAA.
  - Since 4.4, Mobile falls back to Compatibility when there is no Vulkan.
- Mobile renderer limits [sure] — [Godot internal rendering architecture (4.5)](https://docs.godotengine.org/en/4.5/engine_details/architecture/internal_rendering_architecture.html):
  - Single-pass lighting, limited to 8 omni + 8 spot lights per mesh resource and 256 + 256 per view. The limits are hard-coded.
  - It uses subpasses. Reading the screen or depth texture forces normal passes with "a notable performance penalty".
  - Occlusion culling "works the same on all rendering drivers", rasterizing a low-resolution buffer on the CPU with Embree. It does not support dynamic occluders.
- **Skinning.** `renderer_rd/shaders/skeleton.glsl` is a compute shader (local_size_x = 64, one vertex per invocation). It applies blend shapes and bone skinning, reads the source vertices, weights and bone transforms, and writes to a separate `dst_vertices` buffer [sure, read on GitHub; that each skinned instance gets its own output buffer is my inference] — [Godot source](https://github.com/godotengine/godot/blob/master/servers/rendering/renderer_rd/shaders/skeleton.glsl)
- **Occlusion culling** [sure] — [Godot docs: occlusion culling](https://docs.godotengine.org/en/stable/tutorials/3d/occlusion_culling.html):
  - "The greatest performance benefits can be observed when using the Mobile renderer".
  - An occludee is culled only if fully hidden.
  - Large occluders like walls work best. Only MeshInstance3D with opaque materials are baked automatically, and MultiMesh needs manual occluders.
  - Moving occluders forces a rebuild.
  - In scenes with few occlusion chances it may not be worth the CPU. Tune Simplification, BVH quality and Occlusion Rays Per Thread.
- **Visibility ranges (HLOD).** They work on any GeometryInstance3D. Fade modes Self and Dependencies "force transparent rendering on the object during its fade transition, so it has a performance impact". The Disabled mode "provides the best performance" and uses hysteresis. Use them for impostors, merged distant groups and simpler distant materials (drop normal maps far away, "especially on mobile") [sure] — [Godot docs: visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html)
- Godot advises building large worlds in tiles loaded on demand, using Large World Coordinates for float error, and baked lighting ("especially for mobile") with Static bake mode [sure] — [Godot docs: optimizing 3D](https://docs.godotengine.org/en/stable/tutorials/optimization/optimizing_3d_performance.html)
- **Arm work on the Godot Mobile renderer** [sure: Arm blog parts 1 and 2] — [Arm part 1](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/optimizing-3d-scenes-in-godot-on-arm-gpus); [Arm part 2](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/optimizing-3d-scenes-in-godot-on-arm-gpus-part-2)
  - Part 1: before the fix, Godot stored every attachment (MSAA and resolve) back to memory. After automatic load/store ops (PR #98670), external write bandwidth fell about 300x and GPU use fell to 26% on a simple Pixel 8 Pro scene.
  - Part 2: on a third-person shooter demo with several animated characters, specialization constants (PRs 98825, 99978) and skipping negligible lights (PR 99136) moved it from about 33 to about 43 fps (about 30 to 23 ms) with no content change. Godot 4.5 raised fp16 use to 50% of that shader.
  - Directional and soft shadows remain a major mobile cost.
  - Before this work, Godot's Vulkan Mobile renderer lagged the older OpenGL backend.
- An older Godot issue thread says Vulkan Mobile renders simple scenes faster but complex ones slower than Compatibility. A commenter says it is outdated [likely] — [GitHub #68959](https://github.com/godotengine/godot/issues/68959)
- Google worked on Godot's Vulkan Android path: pushing constants over 16 bytes into uniform buffers improved several Android GPUs, and pre-rotation avoids an extra compositor pass [likely: snippet] — [Android Developers](https://developer.android.com/stories/games/godot-vulkan)

### Inferences
- [guess] With no auto-instancing on Mobile, the old crowd's ~130 separate MeshInstance3D (plus their shadow casts) was likely costing 130-300+ draw calls by itself, before any skinning. That alone breaks a 100-300 draw-call budget on an Adreno 610.
- [guess] Full bodies on RenderingDevice renderers pay a compute dispatch plus their own output buffer each. Keep that tier small and update distant full bodies at a lower rate.
- [guess] For the target phone, Compatibility (GLES3) may beat Mobile because Coronado can use baked light and one directional light. That avoids Compatibility's weak point, the per-light multi-pass. This must be measured on an actual SD685, not on the Redmi.

### Gaps
- No Adreno 610-specific Godot 4 benchmark or bug report found.
- I could not confirm from docs how Compatibility skins meshes (vertex shader or CPU). Check the source before choosing it.

## 6. The target hardware: Snapdragon 685 / Adreno 610 compared with the test phones

### Takeaway
The Snapdragon 685 is near the bottom of 2023 phone charts. Its Adreno 610 runs GFXBench Manhattan 3.0 at 21 fps on-screen and T-Rex at 45 fps off-screen, scores 646 in 3DMark Wild Life, and runs Diablo Immortal at about 26 fps. The Redmi's Dimensity 8100 and the S23 are far stronger, so numbers measured on them hide most of the SD685's limits.

### Cited Findings
- **Redmi Note 12 4G (Snapdragon 685: 4x A73 up to 2.8 GHz + 4x A53, 6 nm, Adreno 610, 4 GB RAM, UFS 2.2)** [sure: Notebookcheck review] — [Notebookcheck](https://www.notebookcheck.net/Xiaomi-Redmi-Note-12-review-Smartphone-with-120-Hz-AMOLED-and-1-200-nits-for-under-US-200.717052.0.html):
  - Geekbench 5: 442 single-core / 1787 multi-core. AnTuTu v9: 289,659.
  - 3DMark Wild Life: 646. Wild Life Extreme: 135. Sling Shot Extreme Vulkan: 1545 (graphics 1343).
  - GFXBench T-Rex: 39 fps on-screen / 45 fps off-screen. Manhattan 3.0 on-screen: 21 fps.
  - Graphics are "hardly any better" than its predecessor. Dimensity 700 and Helio G95 phones score much higher.
- Notebookcheck's Adreno 610 game table: Diablo Immortal about 25.6 fps (low) / 26.5 (ultra), Wild Rift about 60 fps [likely: snippet; Notebookcheck also lists the 610 under the SD665] — [Notebookcheck Adreno 610](https://www.notebookcheck.net/Adreno-610-vs-Adreno-685_9921_9954.247598.0.html)
- GSMArena puts the SD685 below nearly everything in combined tests except the SD680 [likely] — [GSMArena](https://www.gsmarena.com/xiaomi_redmi_note_12_5g-review-2557p4.php)
- No Genshin fps or throttling test found for the SD685. A Gizmochina item on an unnamed Note 12 model says under 40 fps in Genshin and recommends locking to 30 [likely, model unclear] — [Gizmochina](https://www.gizmochina.com/?p=493544)
- **Memory.** Google: games "often use between ¼ and ½ of the physical RAM". The game is killed before system processes. Use ApplicationExitInfo to detect low-memory kills. Most players have 4 or 6 GB phones [sure: Android docs] — [Android memory overview](https://developer.android.com/games/optimize/memory-overview); [Android memory allocation](https://developer.android.com/games/optimize/memory-allocation)

### Inferences
- [guess] The A73 is an older, narrower core than the Dimensity 8100's A78. Expect about 1.5-2x less work per core, so Redmi CPU times should roughly double on the SD685. The GPU gap to the Mali-G610 MC6 is likely several-fold. This was not measured here; compare the same Coronado scene on both phones.
- [guess] On a 4 GB SD685 phone the safe total for the whole app is about 1.0-1.5 GB. Coronado's 2.2 GB today is over even the ½-of-RAM ceiling (2 GB) and is very likely to be killed by the low-memory killer on 4 GB phones.

### Gaps
- No direct sustained-load (throttling) test of the SD685 was found.

## What this suggests for Coronado

### Takeaway
On a Snapdragon 685, a GTA-like city at **30 fps** should aim for about **26-27 ms of planned work**. That means about **150-300 draw calls** (shadow pass included), **100-200k triangles**, about **1.2-1.5 GB total memory**, and a crowd in three tiers: **4-6 full bodies, 20-40 middle figures, 30-80 far figures**. Traffic should be about **10-16 moving cars** drawn from about 8 resident models. Today's numbers are far from this. The old crowd added 8.6-15.6 ms on the much faster Redmi, and the app uses 2.2 GB, so the crowd and memory need a redesign, not tuning. All numbers below are **guesses** built from the cited findings above; each must be proven on an SD685 after a 10-15 minute soak.

### Cited Findings (the anchors the budgets come from)
- **Draw calls:** 100-200 low-end, under 500 at most — [PlayCanvas](https://developer.playcanvas.com/user-manual/optimization/guidelines/); [Epic](https://dev.epicgames.com/documentation/unreal-engine/optimization-and-development-best-practices-for-mobile-projects-in-unreal-engine)
- **Triangles:** 100-200k (Ember), 100-150k (Azur), 210k at ~30 fps (Armies) — [Game Developer](https://gamedeveloper.com/programming/the-technology-of-ember---streaming-open-world-on-mobile); [Android](https://developer.android.com/games/optimize/geometry)
- **Memory:** ¼-½ of physical RAM — [Android](https://developer.android.com/games/optimize/memory-overview)
- **Crowd tiers:** 12 m / 40 m — [Game Watch on AC Unity](https://game.watch.impress.co.jp/docs/news/20150307_691715.html)
- **VAT:** 20 to 80 characters on low-end — [Parrish](https://sites.google.com/view/georgeparrish/lego-star-wars/texture-baked-animations)
- **Traffic:** 8 resident vehicle models, spawn 70 m ahead / 15 m behind — [Sportskeeda on Vermeij](https://www.sportskeeda.com/gta/former-gta-3-vice-city-san-andreas-dev-explains-vehicle-limitations-ps2)
- **Thermal ladder** — [Samsung COD Mobile](https://developer.samsung.com/galaxy-gamedev/gamedev-blog/cod.html)
- **Godot Mobile** has no auto-instancing; visibility-range fades cost transparency; occlusion runs on the CPU — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/optimization/optimizing_3d_performance.html)

### Inferences (proposed budgets, all guesses to be proven on the device)

**Frame at 30 fps on the SD685 (33.3 ms; plan to about 26-27 ms):**

| Area | CPU budget on SD685 | Same work on the Redmi (about half) | Notes |
|---|---|---|---|
| Player (movement, collision, animation) | 2.0 ms per rendered frame | about 1.0 ms | Today 1.0-1.6 ms **per physics step** on the Redmi, likely 2-3 ms on an A73. With 2 steps per frame (60 Hz physics, 30 fps render) that is 4-6 ms, so the per-step cost must roughly halve, or physics must tick at 30 Hz on the low tier. |
| Crowd (AI for all tiers, animation, tier swaps) | 3.0 ms | about 1.5 ms | Today the old crowd adds 8.6-15.6 ms on the Redmi, so about 5-10x over. |
| Traffic (moving cars, lights, parked) | 2.5 ms | about 1.2 ms | Parked cars cost nothing until touched (static MultiMesh or merged per block). |
| Streaming work on the main thread | ≤ 1 ms average, ≤ 3 ms spike | | Loading and decoding on worker threads (Ember used a dedicated core). |
| Game logic, audio, UI | 2.0 ms | | |
| Engine render-side CPU (culling, occlusion, draw submission) | 8-10 ms | | Driven by draw-call count. This is why 150-300 draws matters. |
| **GPU (Adreno 610)** | **≤ 26 ms** | | 720p-class internal resolution (render scale about 0.6-0.7 on a 1080p panel). MSAA 2x or FXAA. Baked lightmaps plus one directional shadow with a short distance (about 30-50 m), cached or updated every other frame. Mediump shaders. No screen-reading effects. |

**Memory on a 4 GB phone (total app about 1.2-1.5 GB; today 2.2 GB):**

| Area | Budget |
|---|---|
| Textures (ASTC, 1024 max for the city kit, mips, streamed with the cells) | 350-450 MB |
| City meshes and collision (only the streamed cells, an LRU cache with a hard cap as in Ember) | 150-250 MB |
| Crowd (a few full-body skins; VAT textures are about 0.5 MB per character and clip set; impostor atlases) | 40-80 MB |
| Traffic (about 8 car models resident, swapped by district, as in GTA) | 40-80 MB |
| Audio (streamed music and ambience; short effects resident) | 40-80 MB |
| Engine, native code, Vulkan/driver, heap | 300-400 MB |

On 6 GB phones (and the Redmi or S23) a higher tier can raise the texture and cell cache. The 4 GB tier must stay at about 1.5 GB or below, or the low-memory killer will end sessions. Check this with ApplicationExitInfo in the rig.

**Crowd tiers on the SD685 (Redmi / S23 can about double the middle and far tiers):**

| Tier | Distance | Count | How |
|---|---|---|---|
| Full bodies | within about 12-15 m | **4-6** (8 on the Redmi) | Skinned meshes (Godot compute skinning), full AI. Animation update rate drops with distance. One LOD step at about 8 m. Real shadow only for the nearest 2-4. |
| Middle figures | about 12-40 m | **20-40** | VAT animation in the vertex shader. One MultiMesh per body mesh and atlas, so one draw call per tier batch. 300-800 triangles. "Puppet" AI: walk-line following and simple avoidance, ticked at 5-10 Hz. No real shadow; blob decal or none. |
| Far figures | beyond about 40 m to the fog line | **30-80 visible** | Lowest VAT LOD (about 100-200 triangles, Armies used 360) or billboard impostors in a MultiMesh. No AI: they slide along walk lines. Only drawn where streets are actually visible, culled by occluders. |

Swap tiers through a pool, as AC Unity did, so a person never pops. The old crowd's "about 130 people" is about right as a *total* only if roughly 120 of them are VAT or impostor instances, not separate skinned or instanced nodes.

**Traffic on the SD685:**
- 10-16 moving cars simulated: about 70 m ahead in view and about 15-30 m behind (the GTA rule).
- About 8 car models resident, chosen by district.
- Nearby cars at full LOD (6-8). Farther ones on lower LODs, merged or MultiMesh where possible.
- Headlights faked with emissive cards, not real lights (the Mobile renderer allows 8 omni + 8 spot per mesh).
- Parked cars as static batches per block.

**Techniques to use, in order of payoff:**
1. **Use the target phone as the yardstick.** Get an SD685 phone and measure there. Redmi and S23 numbers will mislead by several times on the GPU and about 2x on the CPU.
2. **Benchmark Mobile against Compatibility on the SD685** with the same city scene. Godot's own table says Mobile is slower than Compatibility on low-end hardware, and Coronado's baked lighting avoids Compatibility's weak point. Use Godot ≥ 4.5 for Arm's Mobile fixes (load/store, specialization constants, fp16).
3. **Merge for draw calls.** The Mobile renderer has no auto-instancing:
   - Merge each locked city piece or block into a few meshes per material atlas.
   - Draw repeated props, trees, parked cars and middle/far people with MultiMesh.
   - Use visibility ranges for HLOD (whole distant block becomes one mesh) with fade mode **Disabled** (hysteresis) or a dithered material, never alpha fade.
4. **VAT plus MultiMesh crowd** with three tiers, pooled swaps and distance-based animation and AI rates. Reserve real skeletons for the 4-6 nearest people.
5. **Occlusion culling** with baked occluders from building walls and simple box or quad occluders on blocks. Dense streets are the ideal case and the Mobile renderer gains most. Watch its CPU cost (rays per thread, simplification). City planning should block long sightlines, and fog should end views, as GTA III did.
6. **Lighting.** Use baked lightmaps, one directional light, short and cached shadow cascades (Genshin), no screen-space effects, and mediump.
7. **Resolution.** Render below native (720p class) with MSAA 2x, which Qualcomm calls practically free on Adreno.
8. **Thermal ladder from ADPF thermal headroom.** As in COD Mobile: first cut far and middle crowd counts and shadow distance, then render scale, then traffic count. Hold 30 fps rather than chasing 60.
9. **Streaming.** Cell-based with worker-thread loading, a memory-capped LRU cache, the asymmetric spawn rule for people and cars, and about 8 resident car models.
10. **Player.** Halve the per-step cost of the movement code (or tick it at 30 Hz on the low tier). At today's 1.0-1.6 ms per step on the Redmi it would take about 15% of the SD685 frame on its own.

### Gaps
- None of these budgets is measured. They come from vendor guidance, two shipped mobile open worlds' write-ups and console crowd tiers. The biggest unknowns are:
  - the real Mobile vs Compatibility cost of a Coronado street on an Adreno 610;
  - the per-character cost of Godot compute skinning on Adreno 610;
  - SD685 sustained clocks after 10-15 minutes.
- No mobile GTA ped or car counts were found, so the 4-6 / 20-40 / 30-80 people and 10-16 cars figures are scaled from AC Unity's tiers, the VAT case study and the Redmi measurements, not copied from a shipped phone GTA.
