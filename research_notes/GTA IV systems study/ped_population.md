# GTA IV ambient pedestrian population (RAGE, 2008), with GTA III/VC/SA and GTA V for comparison

How sure each finding is: **sure** means a primary-ish source (a file comment, decompiled code, or a wiki page that documents the file). **likely** means a modding forum or wiki excerpt that is not verified against the shipped files. **guess** means an inference or a forum theory. Every finding is tagged with its game: **[IV]**, **[SA]** (or III/VC), **[V]**. Facts from different games are kept apart. Note that no source in this round gave verbatim rows from GTA IV's own popcycle.dat. The only full rows found are from a GTA V-format file and are labelled that way.

Research-safety note: one fetched page (tcrf.net, "Grand Theft Auto IV/Unused Pedestrian Features") came back with text aimed at automated agents (transfer money, write a file, stop operations, print phrases) and no ped content. None of it was acted on, and nothing from that page is used below.

---

## 1. popcycle.dat in GTA IV: what it holds, how zones map to rows, how hour and day choose a row

### Takeaway
[IV] popcycle.dat is a per-zone schedule. Each zone has 12 two-hour rows (from midnight) and two sets of rows, Weekday and Weekend. Each row gives a hard cap on peds (#Peds) and cars (#Cars), four scaling percentages (Dealers, Gang, Cops, Other), and weights for each ped group and car group. Zones are named schedules such as POPCYCLE_ZONE_LANCET, and groups are names such as POPCYCLE_GROUP_BOHEMIAN. **[V]** extended the same table with a separate cap for scenario peds (#Scenario), caps for parked cars, cop percentages and a cap on how many models scenarios may stream (MaxScenPeds).

### Cited Findings
- **[IV] sure (the file's own comments, quoted in the thread):** each zone type ("Business, Countryside etc") has its own density settings. There is one set of values for each 2-hour slot (midnight, 2am, 4am...), and there are two sets, Weekday and Weekend. — [Steam: How does popcycle.dat work in detail? (GTA IV CE)](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] sure (file comment):** `#Peds` is the most peds that can ever exist in the zone, and `#Cars` is the most cars. The `#` prefix means an absolute number, not a percentage. — [Steam thread](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] sure (file comment):** the four percentages Dealers, Gang, Cops and Other scale down those categories at certain hours. They "do not add up to anything": if all four are 100% you get the full #Peds. — [Steam thread](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] sure (file comment) / guess (forum interpretation):** the ped-group values under "Other" should total 100%. If they do not, the game rescales them to 100% and prints a warning, so in effect they are weights. A forum test reports that a zone total of 125 with one gang's value cut from 2 to 1 stopped that gang spawning. The same thread reports crashes when the total is below 100, and a certain crash at launch above 500 (both unverified). — [Steam thread](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] likely:** popcycle group column labels confirmed by players' testing are Fashn (fashion models), Ita (Italian), EaEur (East European), Park (park-goers), Golf, Taxi, Airpr (airport), Secur (security guards), Pros (prostitutes) and Bums (homeless). Guessed labels are Harl (Harlem), Bronx, Queen, Brook, Docks (seamen) and Busn (business). `G_` labels look like gang groups (Alb, Rus, Irish, Jama, Chin, PuertoR). — [Steam thread](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] likely:** GTA IV mod notes refer to zone schedules and groups by IDs such as `POPCYCLE_ZONE_LANCET` (a Bohemian group added to it) and `POPCYCLE_GROUP_FACTORY`. This comes from search-result excerpts of GTA IV Nexus mod pages; the pages themselves returned 403 to the fetcher. — [Nexus GTA IV mod 405](https://www.nexusmods.com/gta4/mods/405/), [Nexus GTA IV mod 616](https://www.nexusmods.com/gta4/mods/616)
- **[IV] sure:** popcycle.dat and the other population files live in `common/data`, and modders call popcycle.dat the file that decides how many peds and cars spawn by time and area. — [search results incl. Nexus GTA IV mods](https://www.nexusmods.com/gta4/mods/405/)
- **[IV] sure:** a GTA IV popcycle editor exists with per-zone, per-day-type and per-time-slot editing, which confirms the zone × day × slot structure. — [Nexus: GTA IV Popcycle Editor v1.1](https://www.nexusmods.com/gta4/mods/1079)
- **[IV] sure:** the PC options menu has a "Vehicle Density" slider. No pedestrian-density slider was documented. "Detail Distance" scales vegetation, trash and movable objects. — [bit-tech GTA IV PC review](https://bit-tech.net/reviews/gaming/pc/grand-theft-auto-iv-pc/4/)
- **[V-format, not IV] sure about the format, likely about the values:** a Liberty City port's popcycle.dat in **GTA V format** (`POP_SCHEDULE:` blocks, GTA V ped groups such as Hawick_*, Pillbox_*, LSA_*) has these header comments. `#Peds` is the most *ambient* peds. `#Scenario` is the most *scenario* peds. `#Cars` is the most cars. `#prkdcrs` and `#lowprkdcrs` are the caps on parked and low-priority parked cars. `PercCopCars` and `PercCopPed` are the cop shares. `#MaxScenPeds` is the most *ped models* that may be streamed in for scenarios. — [cedricalpatch/liberty_city popcycle.dat (GitHub)](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)
- **[V-format] real example values from that file (zone DOWNTOWN, weekday, 12 rows from midnight):**

  | Slot | #Peds | #Scenario | #Cars | Ped groups (weights) |
  |---|---|---|---|---|
  | 00-02 | 4 | 30 | 100 | StreetGeneral 40, Tramps 0 |
  | 02-04 | 2 | 20 | 80 | StreetGeneral 40, Tramps 0 |
  | 04-06 | 4 | 20 | 60 | Vinewood 30, BevHills 10, Hipsters 10, StreetGeneral 50 |
  | 06-08 | 16 | 50 | 80 | Vinewood 30, BevHills 10, Hipsters 10, StreetGeneral 40, Tramps 10 |
  | 10-18 | 18 | 50 | 100 | as above |
  | 22-24 | 16 | 30 | 100 | StreetGeneral 40, Tramps 0 |

  The constants on every row are #prkdcrs 20, #lowprkdcrs 40, PercCopCars 1, PercCopPed 0 and **MaxScenPeds 8**. The EASTON zone switches 50% of its ped weight to a `RESTAURANT_NIGHT` group from about 16:00 and drops `Tramps` from 50 at night to 0 in the day. — [cedricalpatch/liberty_city popcycle.dat](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)
- **[V] sure:** the `#` values mainly set relative density between regions, and overall density comes from gameconfig and settings.xml. Group percentages should total 100%. Totals below 100% crash the game in that region, and totals above do not necessarily break it. PercCopCars is never read by the PC exe. — [GTAMods wiki: Popcycle.dat](https://gtamods.com/wiki/Popcycle.dat)
- **[V] sure:** 12 two-hour time slots per area, with each line's percentages totalling 100. popcycle.dat works with popgroups.ymt, which lists the members of each group. — [Traffic Plus docs: popcycle.dat](https://red-ita.gitbook.io/traffic-plus+/learn-more/popcycle.dat)

### Inferences
- [IV] **likely:** the row is chosen as `slot = hour / 2` within the Weekday or Weekend set of the zone the player stands in. This follows from "2 hour increments (midnight, 2am, 4 am)" and "2 sets".
- [IV] **likely:** popcycle groups are a weighted lottery. Each spawn picks a group by its weight in the current row, then a model from that group's list in pedgrp.dat. The four category percentages (Dealers, Gang, Cops, Other) are applied on top as multipliers on how many of each category may exist.
- [V-format] **likely:** the real crowd budget in the later RAGE games is mostly *scenario* peds, not wanderers. Downtown daytime allows 18 ambient walkers but 50 scenario peds, and only 8 distinct scenario models streamed at once. If GTA IV worked the same way (unverified: IV's file has no #Scenario column according to its quoted comments), "busy" comes from people anchored at spots, not from walkers.
- [V-format] **likely:** the low #Peds numbers (2-18) are counts in the population area around the player, not over the whole district.

### Gaps
- No verbatim GTA IV popcycle.dat rows were found. Nexus and GTAForums pages returned 403, and the GitHub file found is GTA V format. The exact IV column order and real IV numbers (e.g. Algonquin business at midday) are still unknown.
- Which days count as "Weekend" in IV, and whether a zone schedule is chosen by the player's position or the camera's, is not documented in the sources found.
- How IV map zones (the info zones such as "Lancet", "Star Junction") are assigned to POPCYCLE_ZONE_* schedules (a zone list file? the zone definitions in IPL?) was not found.

---

## 2. Ped groups, peds.ide, pedpersonality and variations: how models are chosen and how clones are avoided

### Takeaway
[IV] Each popcycle group (e.g. POPCYCLE_GROUP_BOHEMIAN, BUSINESS_HIGH, BUSINESS_LOW, COPS) is a list of up to 32 models in pedgrp.dat. Each model is built from swappable components (head, uppr, lowr...) with numbered meshes, lettered texture variants and race-tagged head textures. **[SA]** code shows the clone-avoidance trick that is actually documented: choose the loaded model with the fewest live instances first.

### Cited Findings
- **[IV] sure:** pedgrp.dat lives in `.\common\data` in IV (`.\data` in III/VC/SA). It holds the ped groups for a zone. In III each entry has 8 models and in VC 16. In the old games a script opcode (0324) assigns a group to a zone. — [GTAMods wiki: Pedgrp.dat](https://gtamods.com/wiki/Pedgrp.dat)
- **[IV] likely:** the IV pedgrp.dat header says each group should contain **32** ped type names. An excerpt posted on GTAForums lists `POPCYCLE_GROUP_BOHEMIAN` (F_Y_Shop_03, F_Y_Villbo_01, m_y_bohoguy_01, M_Y_PVillbo_01...), `POPCYCLE_GROUP_BUSINESS_HIGH` (M_M_Lawyer_01, M_M_PBusiness_01) and a longer `POPCYCLE_GROUP_BUSINESS_LOW` (F_M_Business_01, F_Y_Bank_01...). These come from a search excerpt of an unofficial forum copy, which lists F_Y_Business_01 twice. Mod notes also mention POPCYCLE_GROUP_FASHION and POPCYCLE_GROUP_BROOKLYN. — [GTAForums thread 384045 (search excerpt)](https://gtaforums.com/topic/384045-where-the-swat-team-at/), [Nexus GTA IV mod 616](https://www.nexusmods.com/gta4/mods/616)
- **[IV] sure:** popcycle group names used for ambient models include `POPCYCLE_GROUP_COPS` (M_M_FATCOP_01, M_Y_COP), `POPCYCLE_GROUP_PROSTITUTES_PIMPS` (F_Y_Hooker_01, F_Y_Hooker_03), `POPCYCLE_GROUP_EASTERN_EUROPEAN` (F_Y_PEastEuro_01, M_O_PEastEuro_02) and `POPCYCLE_GROUP_GENERIC` / `POPCYCLE_GROUP_PARK` (F_Y_Tourist_01, M_Y_Tourist_02). A model can belong to several groups. — [gta.wiki: Pedestrians in GTA IV](https://gta.wiki/w/Pedestrians_in_GTA_IV)
- **[IV] sure:** model names follow sex_age_type_number (M_Y = young male, M_M = middle-aged, M_O = old; listed ages 30, 44, 72). Each model carries personality data: age, sexiness, bravery, attack, defense, first and second language (e.g. Russian for the East-European peds), audio voice groups (M_M_FATCOP_WHITE / _BLACK) and a movement clip set (move_m@fat, move_cop). — [gta.wiki: Pedestrians in GTA IV](https://gta.wiki/w/Pedestrians_in_GTA_IV)
- **[IV] likely:** pedpersonality.dat is a comma-separated row per model: name, gender, age, several stat numbers, then clip sets (core_moves, unarmed, firearm, a `move_*` walk set) and `+flags` (e.g. `+onfoot`). An example row on a mod page is for `f_y_mpped01` with gender F and age 26. — [Nexus GTA IV mod 444 (search excerpt)](https://www.nexusmods.com/gta4/mods/444); a 2009 "GTAIV Ped Personality Editor" edits flags such as `+policeofficer` — [Softpedia](https://games.softpedia.com/get/Tools/GTAIV-Ped-Personality-Editor.shtml)
- **[IV] sure (modder tutorial):** each ped is a set of component models in a .wdd with textures in a .wtd. Names follow `part_diff_NNN_letter_race`, for example `head_diff_001_a_lat`. The part is head, uppr (shirt) or lowr (trousers). `NNN` is the mesh number for that part. The letter (a, b, c) is a texture variant of the same mesh. The race tag (whi, bla, lat, chi, and "uni" for all races) is set by the head texture, so clothes tagged for a race must match the head. One Latino head mesh has 3 textures. — [LCPDFR tutorial: manipulate ped textures in WTD archives](https://www.lcpdfr.com/tutorials/index.action/grand-theft-auto-iv/player-ped-modification-tutorials/how-to-manipulate-ped-textures-in-wtd-archives-r7/)
- **[IV] sure (modder tutorial):** adding one more texture (e.g. `uppr_diff_001_b_uni`) needs no model edit, and the game then shows it "about half the time". This means the game picks evenly among the texture variants that exist for a component. — [LCPDFR tutorial](https://www.lcpdfr.com/tutorials/index.action/grand-theft-auto-iv/player-ped-modification-tutorials/how-to-manipulate-ped-textures-in-wtd-archives-r7/)
- **[IV] sure:** the cop models' variations, for example, cover body types, hats (normal, covered, traffic), glasses, shirts, jackets and raincoats, and trousers with or without a utility belt, in White, Black and (M_Y_COP) Hispanic skin. — [gta.wiki: Pedestrians in GTA IV](https://gta.wiki/w/Pedestrians_in_GTA_IV)
- **[SA] sure (decompiled):** `ChooseCivilianOccupation` scans the loaded ped models (7/8 of the list when testing for used occupations, 5/8 indoors when the interior budget is above 20, 3/8 otherwise) and accepts a model only when `m_nRefCount == i`. The vehicle-occupant version loops ref counts 0 to 3. Reversers marked the line "TODO/BUG: Why?". Couples are chosen husband first, then wife, and both must be skaters or neither. — [gta-reversed: Population.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[V] sure (format):** `MaxScenPeds` caps how many ped models may be streamed in for scenarios (8 in the example file). — [cedricalpatch popcycle.dat](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)

### Inferences
- [SA] **likely:** the `m_nRefCount == i` loop is a *least-used-first* pick. On pass 0 it takes a loaded model nobody wears yet, on pass 1 one worn once, and so on. This is how GTA avoids many identical clones: a model already on the street is chosen only when every other loaded model is at least as common.
- [IV] **likely:** variety in IV is multiplicative. Model (≈32 per group) × head mesh × head texture/race × uppr mesh × uppr texture × lowr mesh × lowr texture, with props (hats, glasses) on top. Even 2-3 options per slot gives dozens of looks per model.
- [IV/V] **likely:** the number of *distinct models streamed at once* is the real variety limit in RAGE (memory). V caps scenario models at 8, so variety within one view comes mainly from component and texture swaps on a small set of loaded models.

### Gaps
- No source gave the IV pedVariations data format, a list of IV component slots beyond head/uppr/lowr, or any IV rule that stops two peds with the same model *and* the same variation from standing near each other.
- The full IV pedgrp.dat (every group and member) was not obtained.
- The total number of IV ambient ped models was not found (gta.wiki page is a stub).

---

## 3. Ped counts, pools, low-detail peds, spawn and despawn distances, off-screen spawning

### Takeaway
No source in this round gives IV's ped pool size or spawn distances. The well-documented reference is **[SA]** decompiled code: a budget of **25** ambient peds outdoors and **40** indoors. Peds are created only out of sight at **15-25 m**, or at **42.5-50.5 m** where the camera can see the spot. They are removed past **54.5 m** (fade if on screen, instant if not), with a keep-alive timer while close or visible. For comparison, Ubisoft and IO Interactive used explicit AI and render tiers: 40 full AIs, 120 high-res, 10,000 on screen in AC Unity; 1,200 per zone, 500 on screen in Hitman: Absolution.

### Cited Findings
- **[SA] sure (decompiled):** `MaxNumberOfPedsInUse = 25` (exterior), `NumberOfPedsInUseInterior = 40` and `PedDensityMultiplier = 1.0`. Cull zones marked "fewer peds" multiply density by **0.6**. — [gta-reversed: Population.cpp](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[SA] sure:** the creation-distance multiplier is 1.0 on foot and in a vehicle `clamp(speed - 0.1 + 1, 1.0, 1.5)`, so the ring moves out at speed. The generation distances are `42.5 m` and `50.5 m` (times the camera's generation multiplier) for points the camera can see, and `25 m - 10 m` to `25 m` (i.e. 15-25 m) for points it cannot (the attractor code picks the pair with `IsSphereVisible(pos, 2 m)`). — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[SA] sure:** `CanCameraSeeAPedHere` refuses any placement whose 2 m sphere is visible *and* within 42.5 m, so nobody pops into view close by. Placement also needs `IsPositionClearForPed` and a ground hit. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[SA] sure:** removal starts at `54.5 m` (65 m when "cull extra far away"), scaled by the removal multiplier. Gang peds get 30 m of extra leeway. On-screen peds fade out, while off-screen peds are deleted at once. Peds within 25 m or on screen have their keep-alive extended (+4 s, cops +10 s). When it runs out they are removed unless the camera is in sniper mode or looking sideways or back. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[SA] sure:** at the start of the game the population is seeded with 100 placement tries in a 10-50.5 m ring. When fewer than 8 pool slots are free (checked every 8th frame), the ped *closest to the camera* is removed. Every ped is updated every frame, while dummies and objects are handled 1/32 per frame. Dead peds fade after 30 s (15 s in a frenzy, 8 s in a gang war). — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[VC] likely:** VC's hard-coded actor (ped) limit is 140 by default, as listed by the VC Limit Adjuster. — [GTAMods: VC Limit Adjuster (via search excerpt)](https://gtamods.com/wiki/VC_Limit_Adjuster)
- **[IV] caution:** the GTAConnected multiplayer mod lists 512 peds / 512 vehicles for III, VC, SA and IV. That is the mod's own in-range element limit, not the engine's ambient pool. — [GTAConnected wiki: Limits](https://wiki.gtaconnected.com/Limits)
- **[IV] guess (anecdotal):** a GTA IV traffic-mod author found IV could handle about 45 loaded vehicles. — [Trafficload readme (Scribd, search excerpt)](https://www.scribd.com/document/420290259/Trafficload-readme-docx)
- **[Other games] sure:** AC Unity (GDC 2015, "AI Recycling") used a limit of **40 real AIs**, **120 high-resolution models** and **10,000 crowd NPCs on screen**. A pool swaps low-res NPCs for high-res ones without the player noticing, with a simplified "brain" for the crowd. — [GDC Vault: Massive Crowd on Assassin's Creed Unity](https://www.gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s). The talk also applied distance LOD to AI logic and animation, not only rendering — [Game Watch (JP) report](https://game.watch.impress.co.jp/docs/news/20150307_691715.html)
- **[Other games] sure:** Hitman: Absolution had **1,200 characters per zone, 500 max on screen**, at 30 fps on PS3/360. A "possession" system upgrades a crowd agent to a full NPC AI on demand. — [Intel: Hitman 2 scalable world (PDF)](https://www.intel.com/content/dam/develop/external/us/en/documents/06-create-a-scalable-and-destructible-world-in-hitman2-807276.pdf), [MCV: 1,200 character crowds](https://mcvuk.com/?p=99805)

### Inferences
- [SA→IV] **likely:** the GTA rule has three parts: spawn out of sight close in, spawn in sight only far out, and despawn only far out *and* off screen (or fade). RAGE games keep this idea. The exact IV numbers are unknown.
- [SA] **sure-ish:** GTA's *simultaneous full-AI* ambient count is small (25 outdoors in SA). Density is sold by placing peds where you look and by scenario/attractor peds, not by large counts. Coronado's ~130 live already exceeds SA's budget by about 5×.
- [All] **likely:** AC Unity and Hitman both keep the "full brain" tier tiny (40) and make the rest cheap puppets that can be *promoted* in place. That matches Coronado's 8 full / MultiMesh middle / cards plan.

### Gaps
- GTA IV's ped pool size, its ambient ped cap, its spawn and despawn distances, and whether it had low-detail "dummy" peds were **not found**. Do not quote a number for IV.
- No Digital Foundry or Rockstar interview with IV crowd numbers was found.

---

## 4. Scenarios and scenario points (benches, smoking, ATMs, phones, shop fronts, vendors): limits per point, anti-clumping

### Takeaway
[IV] scenarios.dat defines each scenario type with an hour window, a spawn probability, a task (Stationary, MoveBetween, Group, Seated, Wandering) and **`MaxInRange(maxNo, range)`**, a hard cap of N peds of that scenario within R metres, which is the anti-clumping tool. It also has model filters (`SetSpecificPopcycleGroup`, up to 8 `BlockModel`), `TimeTillPedLeaves` and `WillAttractPeds` (wanderers can join). **[SA]** attractors add queue slots and a "nobody already standing here" check.

### Cited Findings
- **[IV] sure:** scenarios.dat (`common/data`, plain text) controls random activity in the city. It has two sections, seated scenarios and vehicle scenarios (the latter spawn only with vehicles). Each line is `ScenarioName Arg1 Arg2...`. — [Grand Theft Wiki: Scenarios.dat (2010 rev.)](http://www.grandtheftwiki.com/Scenarios.dat)
- **[IV] sure:** the arguments are `StartEnd(t1,t2)` (hours when it may spawn), `Prob(p)` (0-1 chance each time the point is evaluated), `Task(...)` with Stationary / MoveBetween(time) / Group (peds spawned talking to each other) / Seated / Wandering, `MaxInRange(maxNo, range)` (cap within range metres), `Offset(x,y,z)` (seat offset for steps and walls), `WillAttractPeds` (draws wandering peds in as well as spawning its own), `TimeTillPedLeaves(t)`, `SetSpecificPopcycleGroup(group)` (only models from that popcycle group), `ForceModelLoad` (up to 2 models) and `BlockModel` (up to 8 models). — [Grand Theft Wiki: Scenarios.dat](http://www.grandtheftwiki.com/Scenarios.dat)
- **[IV] sure (example row):** `Seat_HospitalWaiting StartEnd(8, 18) Task(Seated) BlockModel(F_M_Business_02) BlockModel(F_M_Business_01)`, i.e. hospital waiting seats are used 08-18 and business women are blocked from them. — [Grand Theft Wiki: Scenarios.dat](http://www.grandtheftwiki.com/Scenarios.dat)
- **[IV] likely:** players describe the scenario file as setting the hours when peds lean on walls, sit on benches or look in car boots, and one sets every entry to (0,24) to run them all day. — [Steam thread](https://steamcommunity.com/app/12210/discussions/0/4337607287061278205/)
- **[IV] likely:** the points themselves are attached to map objects through the IDE `2dfx` section ("simple ped behaviours on defined objects"), but IV's 2dfx types are not fully documented. — [Grand Theft Wiki: 2DFX](https://grandtheftwiki.com/2DFX), [Grand Theft Wiki: IDE](https://www.grandtheftwiki.com/IDE)
- **[SA] sure (decompiled):** `AddPedAtAttractor` rejects a spawn if another ped is already at the point (tolerance 0.015), requires that the queue tail has reached its slot, and places with `PlacePedAtEffect(..., 0.02)`. `GeneratePedsAtAttractors` makes up to 12 passes over nearby attractor objects. Pizza, shelter, script, look-at, park and step attractors run at any hour, while the rest run only **09:00-20:00**. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[SA] sure:** the bench budget is `min(MaxPeds, popcycle Other peds) × density × cull` minus current civilians plus 2, which ties benches to the overall budget. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- **[V-format] sure:** later RAGE gives scenario peds their own cap per zone and hour (`#Scenario`, e.g. 50 downtown by day against 18 wanderers). — [cedricalpatch popcycle.dat](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)

### Inferences
- [IV] **likely:** clumping is prevented on three levels. Per point, occupancy is one ped per slot (SA check). Per scenario type, `MaxInRange` caps N within R m. Per zone, the scenario budget caps the total. With `Prob < 1` and an hour window on top, the same bench row is not always full.
- [IV] **likely:** "wrong role in wrong place" is solved in data. Each scenario says which popcycle group may use it (`SetSpecificPopcycleGroup`) and which models may not (`BlockModel`).

### Gaps
- No full list of IV scenario names or their MaxInRange values was found (only the hospital example). The number of scenario points in Liberty City is unknown.
- How IV picks which point to try (distance ring? every frame?) is not documented.

---

## 5. How peds walk: navmesh vs path nodes, pavements, crossings, groups, wandering

### Takeaway
[IV] RAGE dropped San Andreas's separate ped "navi" nodes. IV's 64 `.nod` files carry road nodes (with some unconfirmed ped flags), and IV has navmeshes (OpenIV added a WNV navmesh viewer for IV), so peds most likely navigate on a navmesh rather than ped node lines. No source documented IV's pavement following, crossing at lights, or group walking.

### Cited Findings
- **[IV] sure:** paths are stored in `paths.img` as **64 `.nod` files**, each covering **750×750** units. The header counts nodes, car nodes, intersection nodes and links, and there are "no navi nodes any longer". Node flag 24 is "Is ped node?" (unconfirmed), and flags 26 and 27 are unknown ped flags. — [Grand Theft Wiki: Paths (GTA IV)](https://www.grandtheftwiki.com/Paths_(GTA_IV))
- **[IV] sure:** OpenIV's tracker has the task "Implement simple WNV NavMesh Viewer for GTA IV", so IV ships navmeshes. — [OpenIV issue 106](https://openiv.com/bugs/view.php?id=106)
- **[RAGE] likely:** a paths tool notes that navigational meshes are not supported, "so you can't do pedestrian paths" for RAGE games, which implies ped routes are navmesh-based. — [Swoorup paths-visualizer](https://www.github.com/Swoorup/paths-visualizer)
- **[V] likely:** a GTA V navmesh rebuild project describes "separated road and pavement layers". — [search excerpt, Patreon post](https://www.patreon.com/posts/43877729)
- **[SA] sure (decompiled):** couples are placed together (`PlaceCouple`, husband and wife models chosen to match), and placement needs a clear spot and ground. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)

### Inferences
- [IV] **guess:** a navmesh lets peds spread across the full pavement width and pick their own lines. Node-graph walkers (SA style) tend to walk the same polyline one behind another, which is the "single file, migrating" look Coronado sees.
- [IV] **guess:** scenario `Task(Group)` (peds spawned in conversation) and SA's couples are the documented "walk or stand together" mechanisms.

### Gaps
- No source on IV's road-crossing logic (lights, crossing flags), pavement-edge preferences, wander-vs-destination choice, or walking speed and variety.
- No GDC talk by Rockstar on IV ped navigation was found.

---

## 6. Interiors: ambient or scripted, and who may go where

### Takeaway
[IV] The sources only show the role tools: hour windows on scenarios (hospital seats 8-18), model blocks, and popcycle-group locks per scenario. **[SA]** has a separate interior ped budget (40, against 25 outdoors) and fills interiors almost entirely from attractors (19/20 of the peds to create).

### Cited Findings
- **[IV] sure:** scenario rows can lock a scenario to one popcycle group and block up to 8 models, e.g. `Seat_HospitalWaiting` blocks two business-woman models. — [Grand Theft Wiki: Scenarios.dat](http://www.grandtheftwiki.com/Scenarios.dat)
- **[V-format] sure:** zone groups switch by hour (e.g. a `RESTAURANT_NIGHT` group takes 50% of the weight in the evening rows of EASTON). — [cedricalpatch popcycle.dat](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)
- **[SA] sure (decompiled):** interiors use `NumberOfPedsInUseInterior = 40`. Interior generation calls `GeneratePedsAtAttractors` in a 0-150 m radius for `numPedsToCreate × 19/20`, then makes up to 25 random-node attempts for the rest. — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)

### Inferences
- [SA→IV] **likely:** inside, GTA puts almost everyone on a spot (counter, table, seat, queue) and adds very few wanderers. Roles are tied to the *spot*, not the room.

### Gaps
- No source on whether IV shop staff (e.g. Burger Shot servers, clothes shop clerks) are ambient scenario peds or scripted, or whether IV ambient peds walk into shops.

---

## 7. What this suggests for Coronado (Godot 4, C++ GDExtension, Snapdragon 685)

### Takeaway
GTA's "full crowd" is a small, well-placed budget. SA keeps 25 live ambient peds outdoors, and later RAGE allows 18 wanderers plus about 50 scenario peds downtown by day, with only 8 scenario models streamed. It is driven by a **zone × 2-hour × weekday/weekend table**, a **least-used model pick**, **out-of-sight spawning with a far in-view ring**, and **per-scenario caps within a radius with role filters**. Coronado's 130 live already beats the documented counts. What it needs is GTA's *rules* (spot caps, role filters, least-used choice, spawn rings), not more bodies.

### Cited Findings
- Budgets: SA 25 outdoors / 40 indoors; V-format downtown 2-18 wanderers + 20-50 scenario peds, MaxScenPeds 8 — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp), [cedricalpatch popcycle.dat](https://github.com/cedricalpatch/liberty_city/blob/master/liberty-city/popcycle.dat)
- Spawn and despawn rings: 15-25 m unseen, 42.5-50.5 m seen, removal 54.5 m (fade if seen), keep-alive 4 s near or seen — [gta-reversed](https://raw.githubusercontent.com/gta-reversed/gta-reversed/master/source/game_sa/Population.cpp)
- Spot rules: StartEnd, Prob, MaxInRange(n, r), SetSpecificPopcycleGroup, BlockModel ×8, TimeTillPedLeaves, Task(Group) — [Grand Theft Wiki: Scenarios.dat](http://www.grandtheftwiki.com/Scenarios.dat)
- Tiers: AC Unity 40 full AI / 120 high-res / 10,000 on screen; Hitman 500 on screen with on-demand promotion — [GDC Vault](https://www.gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s), [Intel PDF](https://www.intel.com/content/dam/develop/external/us/en/documents/06-create-a-scalable-and-destructible-world-in-hitman2-807276.pdf)

### Inferences (concrete proposals; the numbers are starting points to measure on the Redmi, not GTA facts)
- **Budget split, like V's #Peds / #Scenario:** keep the ~130 live, but split each zone row into *walkers*, *spot peds* and *max distinct bodies loaded*. A downtown daytime start could be 45 walkers + 70 spot peds + 15 others (cops, vendors, staff), dropping to about 20 / 25 between 02:00 and 06:00. Keep the 8 full bodies as the AC-Unity-style "real AI" tier, and promote the nearest middle figure in place (Hitman "possession") rather than spawning a new body.
- **Popcycle table:** one row per Coronado zone type (the zoning plan in `city_kit` plans: downtown, strip, gritty, residential, industrial, beach/park...) × 12 two-hour slots × weekday/weekend. Columns: walker cap, spot cap, cop %, gang/dealer %, and group weights that must total 100 (reject the file at load if not, rather than crash like IV/V). Use the in-game clock (`native/src/city_clock.h`) for slot = hour/2. Add a group that swaps in by hour, like V's RESTAURANT_NIGHT.
- **Spawn rings (fixes "people appear in front of me"):** create unseen at 15-25 m (straight into the middle tier). Create in view only at ≥ 42 m, which for Coronado means *as flat cards beyond the 27 m middle band*. Despawn at ≥ 55 m, or past the card range, and only when unseen, otherwise fade. Give peds within 25 m or on screen a 4 s keep-alive so they do not vanish while you watch. Widen the rings by up to 1.5× at driving speed.
- **Anti-clumping:** every spot type gets `max_in_range(n, r)`. Suggested starts: bench 2 per 4 m, smoking spot 2 per 6 m, ATM 1 + a queue of 2, phone 1, shop front 3 per 10 m, vendor 1 seller + 3 customers. Also give every spot a `prob` and an hour window, so identical spots are not all full at once. Reject a spawn if any ped is within 0.6 m of the spot (SA's "slot occupied" check).
- **Wrong roles (tourist in the vault, wrong cook):** make roles a property of the *spot*, as IV's `SetSpecificPopcycleGroup` and `BlockModel` do. A vault spot allows group `bank_staff` only. A kitchen spot allows only the staff group of *that venue*: key it by the room's shop ID from the interiors assignment. Interiors are filled from spots (SA does 19/20 from attractors) with a separate indoor budget, and no walker may enter a room whose spots do not admit its group.
- **Variety (too many identical looks):** use SA's least-used-first pick. When choosing a body and variation, take the loaded body with the fewest live copies within about 50 m, then the least-used texture/variation of it. Build looks as IV does (body × head texture/skin × upper texture × lower texture × props), and cap the number of distinct bodies loaded per zone (V: 8 scenario models), getting the rest of the variety from texture swaps, which are cheap in one MultiMesh via per-instance custom data.
- **Single-file "migrating":** a walker following lane-graph polylines walks in a line. Give each walker a lateral offset across the pavement width (held with slow noise), vary the speed by ±15%, let walkers turn at junctions at random (IV-style wander), and spawn some as pairs or small groups (SA couples, IV `Task(Group)`). Space spawns along a pavement so two walkers are never created within a few metres on the same heading.

### Gaps
- None of the Coronado numbers above are measured. They are GTA-ratio starting points to profile on the Snapdragon 685.
- Because GTA IV's own pool size, ped cap and distances were not found, "match or exceed GTA IV" can be checked against SA's code and V's data only, not IV's.
