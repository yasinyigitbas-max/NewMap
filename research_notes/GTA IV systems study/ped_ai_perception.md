# GTA IV pedestrian AI, perception and reactions (with its San Andreas roots and GTA V successor)

**How to read these notes.**
- **Tags:** [IV] GTA IV (2008, RAGE). [SA] GTA San Andreas (2004), from the fully reverse-engineered source `gta-reversed`. [V] GTA V (2013, RAGE), from the public native database and event enum. [Other] other studios.
- **Confidence:** **sure** means the source says it directly (code or an official list). **likely** means a fan wiki or community source, or a strong inference. **guess** means a plausible reading with no direct source.
- **Method caveat:** no public reverse-engineered GTA IV ped-AI source exists, and no IV RTTI or CTask dump turned up in my searches. IV's internals are visible only through its script-native *names*, data-file names in mods, and fan wikis.
  - The IV native names show IV keeps SA's machinery: decision makers, sense ranges, "riot2" gunshot sense range, inform respected friends, temporary vs non-temporary events, and secondary tasks. IV also adds the "shocking events" layer that V later documents fully.
  - So most hard numbers below are SA's (the code IV grew from). Treat them as "the family's" numbers, not IV's exact values.
- **Primary code files used** (gta-reversed, master): `PedIntelligence.cpp/.h`, `EntityScanner.cpp/.h`, `Tasks/TickCounter.h`, `Tasks/TaskManager.h`, `Events/Event.h`, `Events/EventScanner.cpp/.h`, `Events/EventHandler.cpp`, `Events/EventGunShot.cpp`, `Events/EventSoundQuiet.cpp`, `Events/EventSeenPanickedPed.cpp`, `Events/EventDeadPed.cpp`, `Events/EventGunAimedAt.cpp`, `Events/EventGlobalGroup.cpp`, `Events/EventVehicleCollision.cpp`, `Entity/Ped/Ped.cpp`, `Crime.cpp`, `Wanted.cpp`.

---

## 1. The task system and the event system (tasks, decision makers, events, shocking events)

### Takeaway
- **The SA/IV lineage:** each ped runs a small fixed stack of task slots. Primary slots, highest first: physical response, temporary event response, non-temporary event response, the primary (script) task, and the default (ambient: wander or scenario) task. Secondary slots hold attack, duck, say, facial expression, partial anim and IK, all layered on top.
- **Events:** events are small objects with a type, priority, lifetime and a per-ped `AffectsPed()` filter. A per-ped decision maker turns the winning event into a response task.
- **IV's addition:** a "shocking events" layer, defined in `ShockingEvents.dat`. These are world events with priorities (a low-priority class can be ignored) that ambient peds notice and react to: watching, fleeing, phoning. GTA V's public enum shows what that layer grew into: about 48 shocking event types.

### Cited Findings
**[SA] Task tree, sure.**
- **Primary slots:** the task manager has 5 primary slots in priority order: `PHYSICAL_RESPONSE, EVENT_RESPONSE_TEMP, EVENT_RESPONSE_NONTEMP, PRIMARY, DEFAULT`.
- **Secondary slots:** it has 6 secondary slots: `ATTACK, DUCK, SAY, FACIAL_COMPLEX, PARTIAL_ANIM, IK`. A code comment notes duck comes after attack "because attack controls ducking movement".
- Source: [gta-reversed TaskManager.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Tasks/TaskManager.h)

**[SA] Per-ped AI tick order, sure.** `CPedIntelligence::Process()` runs, in order:
1. vehicle scanner
2. ped scanner
3. event scanner
4. `HandleEvents()`
5. `ManageTasks()`
6. record relationship with player
7. `LookAtInterestingEntities()`

The whole tick is wrapped in a load-monitor timer for `eLoadType::PED_AI`, so Rockstar measured ped-AI cost as its own budget line. Source: [gta-reversed PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)

**[SA] Temporary vs non-temporary events, sure.**
- **Temporary events** put their response into the `EVENT_RESPONSE_TEMP` slot. The list: vehicle / ped / player / object / building collisions, "potential walk into" vehicle / building / object / ped / fire, potential get run over, in air, stuck in air, on escalator, fire nearby, area codes.
- **Every other event** clears the temporary slot and goes into `EVENT_RESPONSE_NONTEMP`.
- **Why it matters:** bumps and avoidance are short interruptions, and the ped falls back to its wander afterwards.
- Source: [gta-reversed EventHandler.cpp (IsTemporaryEvent)](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventHandler.cpp)

**[SA] The event interface, sure.**
- **Virtual methods:** `GetEventType, GetEventPriority, GetLifeTime, AffectsPed(ped)` (the per-listener filter where all range and facing tests live), `IsCriminalEvent, ReportCriminalEvent, TakesPriorityOver` (default: `priority >=`), `GetLocalSoundLevel, DoInformVehicleOccupants`.
- **Lifetime:** an event stays valid while `m_nTimeActive <= GetLifeTime()`, and it is ticked every frame.
- Source: [gta-reversed Event.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/Event.h)

**[SA] Global events and sound summing, sure.**
- **Sound summing:** a global event group adds sound levels from all its events with a non-linear `CalcSoundLevelIncrement`, so several sounds are louder than one, but not simply additive.
- **Copying to peds:** global events are cloned into each ped's own event group.
- Source: [gta-reversed EventGlobalGroup.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventGlobalGroup.cpp)

**[SA] Decision maker and "inform friends", sure.**
- **Defaults:** each ped has a decision-maker type, a "DM radius" of 15 m, and "num peds to scan" of 3.
- **What they do:** `FindRespectedFriendInInformRange` walks only the first 3 scanned peds, the nearest ones. The "ped entered my vehicle" decision maker changes this to 5 m and 15 peds.
- Source: [gta-reversed PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)

**[IV] SA's machinery is still in IV, sure.** IV natives include:
- **Decision makers:** `ADD_CHAR_DECISION_MAKER_EVENT_RESPONSE` / `CLEAR_..._EVENT_RESPONSE` (char, group and combat versions), `COPY_SHARED_CHAR_DECISION_MAKER`.
- **Event priority:** `SET_EVENT_PRECEDENCE` / `CLEAR_EVENT_PRECEDENCE`, `GET_CHAR_HIGHEST_PRIORITY_EVENT`, `IS_CHAR_RESPONDING_TO_EVENT`, `IS_CHAR_RESPONDING_TO_ANY_EVENT`.
- **Task control:** `SET_BLOCKING_OF_NON_TEMPORARY_EVENTS`, `SET_CHAR_KEEP_TASK`, `CLEAR_CHAR_SECONDARY_TASK`, `GET_SCRIPT_TASK_STATUS`.
- **SA tuning knobs:** `SET_SENSE_RANGE`, `SET_INFORM_RESPECTED_FRIENDS`, `SET_GUNSHOT_SENSE_RANGE_FOR_RIOT2`, `SET_MELEE_ACTION_SENSE_RANGE_FOR_RIOT2`.
- Source: [GTAMods, List of native functions (GTA IV)](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**The riot2 match, sure.** SA's `CEventGunShot` code reads `CEventGunShot::ms_fGunShotSenseRangeForRiot2`, the same knob IV exposes as `SET_GUNSHOT_SENSE_RANGE_FOR_RIOT2`. Sources: [gta-reversed EventGunShot.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventGunShot.cpp); [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[IV] Shocking-event layer, sure that the natives exist.**
- **Natives:** `SET_IGNORE_LOW_PRIORITY_SHOCKING_EVENTS`, `SET_PED_GENERATES_DEAD_BODY_EVENTS`, `CAN_CHAR_SEE_DEAD_CHAR`.
- **What this shows:** shocking events have at least a "low priority" class, and dead bodies emit events, which can be switched off per ped.
- Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[IV] `ShockingEvents.dat`.** The file existing is **sure**; that it holds per-event tuning is **likely**.
- **Evidence:** a mod edits `ShockingEvents.dat` to stop the snow mod's side effect that peds "scream and run away" when you drive off-road.
- **What this shows:** reactions to driving are data-driven per event type.
- Source: [LCPDFR, Snow mod reaction fix](https://www.lcpdfr.com/downloads/gta4mods/scripts/6919-snow-mod-reaction-fix/)

**[IV] Ambient and reaction tasks exposed to script, sure.**
- **Ambient:** `TASK_WANDER_STANDARD`, `TASK_USE_NEAREST_SCENARIO_TO_POS(_WARP)`, `TASK_CHAT_WITH_CHAR`, `TASK_USE_MOBILE_PHONE(_TIMED)`, `TASK_LOOK_AT_CHAR/COORD/VEHICLE/OBJECT`, `TASK_LOOK_ABOUT`, `TASK_STAND_STILL`, `TASK_STAND_GUARD`, `TASK_WALK_ALONGSIDE_CHAR`.
- **Reactions:** `TASK_SMART_FLEE_CHAR`, `TASK_SMART_FLEE_CHAR_PREFERRING_PAVEMENTS`, `TASK_SMART_FLEE_POINT(_PREFERRING_PAVEMENTS)`, `TASK_FLEE_CHAR_ANY_MEANS`, `TASK_COWER`, `TASK_HANDS_UP`, `PANIC_SCREAM`.
- **Reaction switches:** `SET_CHAR_WILL_COWER_INSTEAD_OF_FLEEING`, `BLOCK_COWERING_IN_COVER`, `ALLOW_REACTION_ANIMS`, `BLOCK_CHAR_AMBIENT_ANIMS`, `GIVE_PED_AMBIENT_OBJECT`.
- **Density and scenarios:** `SET_PED_DENSITY_MULTIPLIER`, `SET_SCENARIO_PED_DENSITY_MULTIPLIER`, `ADD_SCENARIO_BLOCKING_AREA`.
- Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[V] Shocking event types, the successor layer, sure.** V's enum lists about 48 `EVENT_SHOCKING_*` types:
- **Sight and sound around traffic:** broken glass, car alarm, car chase, car crash, bicycle crash, car pile-up, car on car, driving on pavement, bicycle on pavement, engine revved, horn sounded, siren, mad driver (normal, extreme, bicycle), in dangerous vehicle.
- **Danger:** dangerous animal, dead body, explosion, fire, gun fight, gunshot fired, potential blast, studio bomb.
- **Overhead:** helicopter overhead, parachuter overhead, plane fly-by.
- **Harm to people:** ped knocked into by player, injured ped, ped run over, ped shot, mugging.
- **"Seen" types:** seen car stolen, confrontation, gang fight, insult, melee action, nice car, ped killed, vehicle towed, weapon threat, weird ped, weird ped approaching.
- **Others:** non-violent weapon aimed at, property damage, running ped, running stampede, visible weapon.
- **Non-shocking events in the same enum:** `EVENT_CRIME_REPORTED`, `EVENT_DEAD_PED_FOUND`, `EVENT_INJURED_CRY_FOR_HELP`, `EVENT_CRIME_CRY_FOR_HELP`, `EVENT_HELP_AMBIENT_FRIEND`, `EVENT_EXPLOSION_HEARD`, `EVENT_POTENTIAL_BE_WALKED_INTO`, `EVENT_PED_COLLISION_WITH_PLAYER`.
- Source: [alloc8or eEventType (GTA V)](https://alloc8or.re/gta5/doc/enums/eEventType.txt)

**[V] Shocking-event natives, sure.**
- **Creating events:** `ADD_SHOCKING_EVENT_AT_POSITION` and `ADD_SHOCKING_EVENT_FOR_ENTITY` take an event type and a duration.
- **Suppressing and cleaning up:** `SUPPRESS_SHOCKING_EVENTS_NEXT_FRAME`, `SUPPRESS_SHOCKING_EVENT_TYPE_NEXT_FRAME`, `REMOVE_SHOCKING_EVENT_SPAWN_BLOCKING_AREAS`. The last one implies a shocking event can also block ped spawning around itself.
- **Reacting:** `TASK_SHOCKING_EVENT_REACT`.
- Sources: [alloc8or GTA V native DB data](https://github.com/alloc8or/gta5-nativedb-data); [LCPDFR native DB, events](https://www.lcpdfr.com/resources/nativedb/index/event/)

**[V] Blocking events, likely (community comment).**
- **What it does:** `TASK_SET_BLOCKING_OF_NON_TEMPORARY_EVENTS` "makes the ped ignore basically all shocking events". The ped may still comment or gesture.
- **What it implies:** comments and gestures are cheap secondary reactions that sit beside the main response.
- Source: [alloc8or GTA V native DB data](https://github.com/alloc8or/gta5-nativedb-data)

### Inferences
- **IV's architecture (likely):** IV = SA's task manager, event handler and decision makers, plus a shocking-event board: world events with a type, position, source, lifetime, priority and reaction ranges, tuned in `ShockingEvents.dat`.
- **Priority tiers (likely):** IV's "low priority shocking events" means at least two tiers. Peds busy with a scripted or important task can ignore minor spectacle (a horn, a nice car) but still react to gunfire.
- **Small reaction vocabulary (likely):** watch / look, hurry away, flee (preferring pavements), cower, hands up, phone, and comment ("say" secondary task). A ped reacts by swapping its non-temporary response slot, not by rebuilding its whole brain.

### Gaps
- **IV numbers:** IV's per-event priorities, lifetimes and ranges were not found online. The contents of `ShockingEvents.dat` are not published in anything I could reach. Dumping the file from a game copy would answer this.
- **IV task classes:** no public IV CTask class list or RTTI dump was found. The class names of IV's shocking-event tasks are unconfirmed.

---

## 2. Perception: sight, hearing, how often, and whether peds behind react

### Takeaway
In the SA lineage, sight is a cheap distance test plus a **front half-plane** test (dot product > 0, i.e. 180°), with a single ray for line of sight only when needed:
- **Sight:** 15 m default for ambient peds and 40 m for gang peds. The full "can see" check caps at 40 m.
- **Hearing:** omnidirectional but thresholded. An unsilenced gunshot reaches every ped within 45 m regardless of facing; a silenced one needs the ped to face it and have a clear line of sight.
- **Behind = blind:** a ped behind you cannot see you. He can only hear you (loud sounds) or feel you (contact).
- **Cheap scanning:** each ped scans at most its 16 nearest neighbours, only every 17th tick, with randomised start times.

GTA V later split sight into a central cone and a peripheral range, with elevation limits and a separate "identify" range.

### Cited Findings
**[SA] Sight.**
- **sure, ranges:** the default seeing range and hearing range are both 15 m. Gang peds get 40 m / 40 m. Source: [gta-reversed PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)
- **sure, half-plane:** `IsInSeeingRange(pos)` = within seeing range AND `Dot(toTarget, forward) > 0`, a 180° front half-plane with no ray. Source: [PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)
- **sure, full check:** `CPed::OurPedCanSeeThisEntity` returns false if the target is behind (2D dot < 0) or at 40 m or more. Otherwise it casts **one** ray from the ped's position + 1 m to the target (+1 m if the target is a ped). The "already spotted" variant skips the facing and distance test. Source: [gta-reversed Ped.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Entity/Ped/Ped.cpp)
- **sure, light:** `CanSeeEntityWithLights` scores visibility from the target's lighting, reduced with distance (terms `dist/30` and `dist/50` × light level). Darkness makes peds less likely to see. Source: [PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)
- **sure, gun aimed at:** the "gun aimed at" event affects a ped only if the aimer `IsInSeeingRange` (front half-plane plus range). Source: [gta-reversed EventGunAimedAt.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventGunAimedAt.cpp)
- **sure, likes and hates:** the acquaintance (like / hate) scanner has a static `ms_fThresholdDotProduct`, a facing gate for noticing friends and enemies. Source: [gta-reversed EventScanner.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventScanner.h)

**[SA] Hearing.**
- **sure, gunshot, who ignores it:** `CEventGunShot::AffectsPed` ignores the shooter's own group, passengers in a vehicle that has a driver, and cops already in a pursuit (unless the player fired).
- **sure, gunshot, unsilenced:** every live non-player ped within **45 m** is affected; no facing test.
- **sure, gunshot, silenced:** the ped must also face the shot origin (positive dot) and have a clear line of sight from the start point.
- **sure, gunshot, mission peds:** mission peds use the riot2 range or their own FOV range instead.
- Source: [gta-reversed EventGunShot.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventGunShot.cpp)
- **sure, quiet sounds:** `CEventSoundQuiet` is ignored if the perceived sound level is below 30. The same source re-triggers only if 2 s have passed and it moved 1 m or more, or if it is 3 or more units louder. This stops sound events from spamming a listener. Source: [gta-reversed EventSoundQuiet.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventSoundQuiet.cpp)

**[SA] Other perception events.**
- **sure, panic spread:** "seen panicked ped" affects any non-player ped within **10 m** of a ped that is reacting to an event with a source; there is no facing test in `AffectsPed`. Panic spreads by proximity. Source: [gta-reversed EventSeenPanickedPed.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventSeenPanickedPed.cpp)
- **sure, dead body:** in this reversed version, "dead ped" affects a ped only for a stealth-killed body that is in front (dot ≥ 0) and within **8 m**. It is skipped if the ped is already looking at the body, or the body is in water. Other dead-body reactions may come through other paths; not checked. Source: [gta-reversed EventDeadPed.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventDeadPed.cpp)

**[SA] How often perception runs.**
- **sure, nearest 16:** each ped keeps the **16 nearest** peds (and separately 16 vehicles) within `max(hearing, seeing)` range, sorted nearest first. The header comment says 16 is the **mobile** port's value, and a `ms_iScanPeriod = 10` is marked "Mobile, unused". Sources: [gta-reversed EntityScanner.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/EntityScanner.h), [EntityScanner.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/EntityScanner.cpp)
- **sure, every 17th tick:** the neighbour rescan runs only when a tick counter with period 16 fires. `Tick()` returns true when `Count == 0` and resets after `Count > Period`, so once every 17 calls. Sources: [gta-reversed TickCounter.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Tasks/TickCounter.h); [EntityScanner.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/EntityScanner.cpp)
- **sure, staggered start:** the event scanner's first scan time is randomised up to **3000 ms** after creation. The comment says the original stored -3000.0f. This staggers the scans. Source: [gta-reversed EventScanner.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventScanner.cpp)
- **sure, idle looking:** "look at interesting entities" runs only when the ped is **on screen**, not already looking, and a 1-in-101 random roll hits. It searches objects within **15 m** and looks for 3–5 s. Idle glances are spent only where the player can see them. Source: [PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)

**[IV] Perception natives, sure.**
- **Natives:** `SET_SENSE_RANGE`, `HAS_CHAR_SPOTTED_CHAR`, `HAS_CHAR_SPOTTED_CHAR_IN_FRONT`, `CAN_CHAR_SEE_DEAD_CHAR`.
- **What the pair shows:** "spotted" and "spotted in front" are separate tests, the same split as SA's spotted / not-spotted variants.
- Sources: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV)); [Sanny Builder opcode 0364, IV name HAS_CHAR_SPOTTED_CHAR](https://gtag.sannybuilder.com/opcode-database/opcode/0364/); [opcode 060F set_sense_range (SA example uses 100.0)](https://gtag.sannybuilder.com/opcode-database/opcode/060F/)

**[IV] Police line of sight, sure (fan wiki, matches the game's HUD).**
- **HUD:** wanted stars are white when police can see you and grey when you are out of sight.
- **Search circle:** the circle re-centres when police regain visual contact.
- Source: [Grand Theft Wiki, Wanted Level in GTA IV](https://www.grandtheftwiki.com/Wanted_Level_in_GTA_IV)

**[V] Richer perception model.**
- **sure, the natives:** per-ped `SET_PED_SEEING_RANGE`, `SET_PED_HEARING_RANGE`, `SET_PED_ID_RANGE`, `SET_PED_VISUAL_FIELD_MIN_ANGLE / MAX_ANGLE / CENTER_ANGLE / PERIPHERAL_RANGE / MIN_ELEVATION_ANGLE / MAX_ELEVATION_ANGLE`, `SET_PED_HIGHLY_PERCEPTIVE`, `SET_COP_PERCEPTION_OVERRIDES`, `SET_PLAYER_STEALTH_PERCEPTION_MODIFIER`, `IS_TARGET_PED_IN_PERCEPTION_AREA`.
- **likely, what they mean (names only):** a central cone plus a peripheral range, up and down limits, and a separate range for *identifying* someone vs merely seeing them.
- Source: [alloc8or GTA V native DB data](https://github.com/alloc8or/gta5-nativedb-data)

**[V] Line-of-sight cost, likely (community comment).** `HAS_ENTITY_CLEAR_LOS_TO_ENTITY_IN_FRONT` is described as "one of the most CPU demanding BOOL natives in the game". Line-of-sight checks are the expensive part of perception even on console and PC. Source: [alloc8or GTA V native DB data](https://github.com/alloc8or/gta5-nativedb-data)

**[V] Gunshot event, likely.** `CEventGunShot` fires for the shooter and for peds affected by the shot, such as those who hear it and get scared. Source: [cfx.re forum, game events](https://forum.cfx.re/t/some-game-events-and-how-to-use-them/4430331/3)

### Inferences
- **Behind the player (sure for SA, likely for IV):** a ped behind the player does not *see* him; it can only *hear* loud events (gunshots, explosions) or *feel* contact (bump events are temporary events and fire on collision). Coronado's "steps out of the way while facing away" is exactly what this lineage avoids.
- **Layered cost (sure for SA):** distance² → dot product → (only then) one ray. Neighbour lists are rebuilt rarely (every 17th tick), and most per-frame work reads the cached list.
- **Mobile pedigree (likely):** the 16-neighbour cap and the "mobile" comments show these exact budgets shipped on 2013-era phones (the SA mobile port). That makes them a credible starting point for a Snapdragon 685.

### Gaps
- **IV defaults:** IV's own default sense ranges, view angle and scan periods were not found.
- **IV's sight model:** whether IV already used V's central and peripheral cone model is unknown.
- **IV hearing ranges:** no IV source gives ranges for horns, sirens or footsteps.

---

## 3. Reactions to the player: bumps, insults, fleeing, witnesses and police, how many react

### Takeaway
- **Bumps (SA):** a bump is a temporary event. The ped says a bump line, looks at you for 2 s and/or takes an evasive side-step, then resumes walking.
- **Panic (SA):** it spreads to peds within 10 m, who duck or flee to 45 m.
- **Friends (SA):** only the 3 nearest scanned peds within 15 m are considered for "inform friends".
- **Witnesses (SA):** crimes are reported at once only if a cop is near: 14 m default, 30 m for wrecking a vehicle, 60 m for an explosion or downing a helicopter or plane.
- **Phones (IV):** civilians who witness crimes call the police on their phones. That is how crimes out of police sight still bring a wanted level, a feature new to IV.
- **Hitman's reaction cap:** reactions are shaped by event "zones" with a radius **and an angle**, nested by severity, which caps how much of a crowd reacts.

### Cited Findings
**[SA] Bump response, sure (`ComputePedCollisionWithPlayerResponse`).**
- **What happens:** the ped plays the `CTX_GLOBAL_BUMP` speech, IK-looks at the player for 2000 ms, and/or makes an evasive step. The step's direction is perpendicular to the *bumper's* forward vector, so it steps out of the player's path.
- **What it checks:** whether the other is in front of us, facing us, and moving.
- **Type:** it is a temporary event, so the ped resumes wandering.
- Source: [gta-reversed EventHandler.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventHandler.cpp)

**[SA] Panic contagion, sure.** "Seen panicked ped" (within 10 m, see section 2) gets one of three responses:
- duck
- flee the original source with a 45 m safe distance
- smart-flee the source, also 45 m

Source: [gta-reversed EventHandler.cpp (ComputeSeenPanickedPedResponse)](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventHandler.cpp)

**[SA] Witness rule = police presence, sure.**
- **Immediate report:** `CCrime::ReportCrime` registers a crime immediately (and sets at least 1 star) only if `WorkOutPolicePresence(pos, range)` finds a live cop ped or an active cop vehicle within range.
- **Ranges:** 14 m default, 30 m for destroying a vehicle, 60 m for an explosion or destroying a helicopter or plane.
- **Otherwise:** the crime is registered as non-immediate.
- **Special case:** hurting a ped who is being chased by police gives a "good citizen" bonus instead.
- Sources: [gta-reversed Crime.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Crime.cpp); [Wanted.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Wanted.cpp)

**[IV] Witnesses with phones.**
- **likely, phoning:** civilians can call the police on their cell phones to report crimes, so police respond to crimes out of their sight. Source: [Grand Theft Wiki, Wanted Level in GTA IV](https://www.grandtheftwiki.com/Wanted_Level_in_GTA_IV)
- **likely, witnesses required:** a features list says wanted levels come from crimes "providing there are witnesses present". A secondary source says peds calling the police is unique to the HD-universe games. These came from search-result summaries only and are weak sources. Sources: [Juventuz GTA IV features thread](https://www.juventuz.com/threads/gta-iv.21043/post-1301070); [Sportskeeda, ped features](https://sportskeeda.com/gta/5-features-associated-pedestrians-gta-series)
- **sure, natives:** `TASK_USE_MOBILE_PHONE`, `TASK_USE_MOBILE_PHONE_TIMED`, `REPORT_CRIME`, `TRIGGER_POLICE_REPORT`, `TRIGGER_VIGILANTE_CRIME`, `REPORT_POLICE_SPOTTING_SUSPECT`, `PANIC_SCREAM`. Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))
- **sure (fan wiki), one-star crimes:** attacking officers unarmed or with melee weapons, hitting civilians, firing a gun in public, hit and run, vehicle theft, drunk driving, store robbery, arson.
- **sure (fan wiki), two-star crimes:** include "shooting someone in front of a police officer".
- **sure (fan wiki), search circle:** centred where police were first alerted; it does not shrink while you are inside it. At one star it is about two city blocks.
- Source: [Grand Theft Wiki, Wanted Level in GTA IV](https://www.grandtheftwiki.com/Wanted_Level_in_GTA_IV)

**[IV] Physical bumps, sure that the native exists.** `SET_DONT_ACTIVATE_RAGDOLL_FROM_PLAYER_IMPACT` exists, so by default a player running into a ped can knock it into a ragdoll or euphoria reaction. Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[V] Graded ladder of player-caused shocking events, sure.**
- **The ladder:** `PED_KNOCKED_INTO_BY_PLAYER`, `SEEN_INSULT`, `RUNNING_PED`, `SEEN_WEIRD_PED(_APPROACHING)`, `VISIBLE_WEAPON`, `NON_VIOLENT_WEAPON_AIMED_AT`, `SEEN_WEAPON_THREAT`, `MUGGING`, `SEEN_MELEE_ACTION`, `PED_SHOT`, `SEEN_PED_KILLED`, `RUNNING_STAMPEDE`.
- **The point:** small provocations get small reactions, and only serious ones escalate.
- Source: [alloc8or eEventType](https://alloc8or.re/gta5/doc/enums/eEventType.txt)

**[Other: Hitman 2012–2018] Reaction zones, sure (secondary write-up).**
- **Zones:** a "behaviour zone" sends a pulse within a certain radius *and angle* from the event source. Each crowd member responds by its position: look at the point of interest, avoid, alerted, scared, or prone.
- **Example:** drawing a gun triggers three zones: prone for peds in the line of fire, panic for those nearest the player, and alert for everyone in range.
- **Overlaps and mood:** where zones overlap, the strongest mood wins. Moods only worsen and never calm down.
- **Cascades:** zones keep pulsing as the player moves, so reactions cascade.
- Source: [Game Developer, The AI of Hitman (2016)](https://www.gamedeveloper.com/design/the-ai-of-hitman-2016-)

### Inferences
- **How GTA keeps the whole street from reacting (likely):**
  - every event filters listeners by range and facing (`AffectsPed`)
  - informing others reads only the nearest 3 peds
  - panic spreads only 10 m per hop
  - low-priority shocking events are ignored by busy peds
  - same-source repeats are rate-limited (the 2 s / 1 m / +3 rule)
- **No public responder count (guess):** I found **no** source for an explicit "max N responders per shocking event" in IV. The cap in practice comes from these filters.
- **Car-hits-ped chain in the IV/V family (likely, assembled from the enum and natives):** collision → ragdoll or euphoria on the victim → shocking events (`PED_RUN_OVER`, `CAR_CRASH`, `INJURED_PED`) → nearby peds who perceive them watch, hurry away, or phone → a phoned report becomes a crime report → police dispatch. In SA the police part needed a cop within 14 m; IV added civilian phoning.

### Gaps
- **IV phone report:** how long a civilian phone report takes in IV, and how many witnesses are needed, were not found.
- **IV responder limits:** no source gives IV's limits on watchers per event, or the "film with phone" behaviour (that is GTA V).
- **IV's bump logic:** insults and shoves in IV are not documented beyond the bump speech context (SA) and the ragdoll-from-player-impact native (IV).

---

## 4. Euphoria / NaturalMotion in GTA IV

### Takeaway
- **What it is:** euphoria ("Dynamic Motion Synthesis") simulates a character's body, muscles and motor control on the CPU in real time.
- **In GTA IV:** peds try to keep their balance when pushed, brace with their arms, stumble, flail, grab and fall differently every time. Dead bodies switch to plain ragdoll.
- **Script control:** scripts drive it with "NM messages" and blend back to animation afterwards.
- **Limits:** no public source gives IV's limit on simultaneous euphoria agents. A GTA V mod changelog ("more ragdolls/nm euphoria agents") implies the engine has a cap.
- **For Coronado:** NaturalMotion stopped licensing it in 2017, so it is not an option.

### Cited Findings
**[IV] What euphoria is.**
- **sure, GTA IV first:** GTA IV was the first commercial game to use euphoria. Euphoria is integrated in RAGE's source and used in later RAGE games (RDR, Max Payne 3, GTA V, RDR2).
- **sure, the method:** DMS is "based on a full simulation of the 3D character, including body, muscles and motor nervous system".
- **sure, end of licensing:** NaturalMotion stopped licensing it in 2017 "to concentrate on mobile games".
- **sure, mobile:** Clumsy Ninja was the first mobile game to use it.
- Source: [Wikipedia, Euphoria (software)](https://en.wikipedia.org/wiki/Euphoria_(software))

**[IV] How it runs, sure (announcement, 29 June 2007).**
- **CPU:** euphoria runs on the CPU, using "fast simulations of the game character's actual motor control, muscles and biomechanics".
- **Real time:** the GTA IV trailer was captured in real time on console hardware.
- **No numbers:** the article gives no per-character cost or count.
- Source: [Game Developer, Grand Theft Auto IV using NaturalMotion's euphoria](https://www.gamedeveloper.com/pc/product-i-grand-theft-auto-iv-i-using-naturalmotion-s-euphoria)

**[IV] Behaviours, likely (fan wiki).**
- **Balance:** peds "attempt to stay standing" when forced against the player or an object.
- **Bracing and motion:** they thrust their arms forward when pushing against doors or peds, tilt when turning, flail and fall in varied ways, and can "land upright" and keep moving.
- **Drunk walking:** the wiki calls it a prime example of the system.
- **Live vs dead:** dead characters use plain ragdoll, which doesn't self-correct.
- Source: [Grand Theft Wiki, Euphoria](https://www.grandtheftwiki.com/Euphoria)

**[IV] Script control of euphoria, sure (natives exist).**
- **NM messages:** `CREATE_NM_MESSAGE`, `SEND_NM_MESSAGE`, `SET_NM_MESSAGE_BOOL / FLOAT / INT / STRING / VEC3 / INSTANCE_INDEX`, `CHECK_NM_FEEDBACK`, `SET_NM_ANIM_POSE`, `BLEND_FROM_NM_WITH_ANIM`.
- **Switching modes:** `SWITCH_PED_TO_RAGDOLL`, `SWITCH_PED_TO_RAGDOLL_WITH_FALL`, `SWITCH_PED_TO_ANIMATED`, `IS_PED_RAGDOLL`, `UNLOCK_RAGDOLL`, `GIVE_PLAYER_RAGDOLL_CONTROL`.
- **Triggers:** `SET_DONT_ACTIVATE_RAGDOLL_FROM_PLAYER_IMPACT`, `SET_CHAR_WILL_FLY_THROUGH_WINDSCREEN`.
- **What this shows:** behaviours are parameterised messages sent to a simulated agent, which then blends back to animation.
- Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[V] Ragdoll types and triggers.**
- **sure, ragdoll types:** `SET_PED_TO_RAGDOLL` types map to tasks `CTaskNMRelax`, `CTaskNMScriptControl` and `CTaskNMBalance`. The listed modes are: normal, stiff fall, "narrow leg stumble (may not fall)", "wide leg stumble (may not fall)".
- **sure, ragdoll triggers:** `SET_RAGDOLL_BLOCKING_FLAGS` lists them: bullet impact, vehicle impact, fire, electrocution, player impact, explosion, impact object, melee, rubber bullet, falling, water jet, drowning, player bump, player ragdoll bump, ped ragdoll bump.
- Source: [alloc8or GTA V native DB data](https://github.com/alloc8or/gta5-nativedb-data)

**[V] A cap on euphoria agents, likely.** A GTA V mod's changelog lists "More ragdolls/nm euphoria agents", which implies an engine limit on simultaneous NM agents. It gives no numbers. Source: [gta5-mods, RAGEuphoria](https://www.gta5-mods.com/misc/rageuphoria)

### Inferences
- **Euphoria is a temporary state (likely):** it is mostly a *reaction* layer (hits, bumps, falls, car impacts, drunks), not the walking crowd. Walking peds are animated; euphoria takes over on impact and hands back through a blend.
- **A cap with a fallback (guess):** RAGE probably runs a small pool of NM agents, and overflow or far peds fall back to plain ragdoll or canned animation. The fallback is my guess; only the cap itself is hinted at by the mod changelog.
- **Not available for Coronado (sure):** euphoria cannot be licensed since 2017, and its cost was justified on console CPUs for a few characters. A phone game should fake it: animation-driven stumbles, plus a tiny budget of short-lived physical ragdolls.

### Gaps
- **Numbers:** no source found for IV's max simultaneous euphoria peds, per-agent CPU cost, activation distance, or how IV chooses euphoria vs canned animation for far peds.
- **Analyses:** no Digital Foundry or GDC analysis of IV's euphoria budget was found. The GamesRadar "Walk this way" article could not be read.

---

## 5. Pathing and avoidance among peds

### Takeaway
- **SA:** wandering peds have a dedicated "avoid other ped while wandering" task, plus evasive steps, walk-round-car and "potential walk into ped / vehicle / object / fire" events. All of these are **temporary** events, so the ped returns to its route afterwards.
- **IV:** script natives expose per-ped path options: avoid dynamic objects, ladders, climb-overs, drops, and flee "preferring pavements".
- **Hitman:** crowds avoid clumping with a "pending walk" (wait) state, preferred and max speeds, a cheap 2D grid over the navmesh, and per-exit flow fields for panic.
- **IV's actual algorithm:** its local avoidance (radius, single-file handling) is not public.

### Cited Findings
**[SA] Avoidance machinery.**
- **sure, avoidance tasks:** the bump handler looks up `CTaskComplexAvoidOtherPedWhileWandering`, `CTaskSimpleGoToPoint` and `CTaskComplexSeekEntityBase`, and can create `CTaskComplexEvasiveStep`. Source: [gta-reversed EventHandler.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventHandler.cpp)
- **sure, avoidance events are temporary:** "potential walk into" vehicle / building / object / ped / fire and "potential get run over" are temporary events. Source: [EventHandler.cpp (IsTemporaryEvent)](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventHandler.cpp)
- **sure, car scanning:** the vehicle potential-collision scanner checks the ped's cached list of up to 16 vehicles. Source: [gta-reversed EventScanner.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventScanner.cpp)
- **sure, car collisions:** the vehicle-collision response uses the impact normal against the ped's facing (a `< 0.35` dot test) and the car's bounding-box planes to route around it. Source: [gta-reversed EventVehicleCollision.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventVehicleCollision.cpp)

**[IV] Path options, sure (natives exist).**
- **Per-ped options:** `SET_PED_PATH_WILL_AVOID_DYNAMIC_OBJECTS`, `SET_PED_PATH_MAY_USE_CLIMBOVERS`, `SET_PED_PATH_MAY_USE_LADDERS`, `SET_PED_PATH_MAY_DROP_FROM_HEIGHT`.
- **Path network and movement:** `SWITCH_PED_PATHS_ON / OFF`, `SWITCH_PED_ROADS_BACK_TO_ORIGINAL`, `TASK_SMART_FLEE_..._PREFERRING_PAVEMENTS`, `TASK_WALK_ALONGSIDE_CHAR`.
- Source: [GTAMods IV natives](https://gtamods.com/wiki/List_of_native_functions_(GTA_IV))

**[V] Two-sided avoidance, sure.** The enum has `EVENT_POTENTIAL_BE_WALKED_INTO` (the ped about to be walked into also gets an event, not only the walker), `EVENT_PED_COLLISION_WITH_PED` and `EVENT_POTENTIAL_WALK_INTO_VEHICLE / OBJECT / FIRE`. Source: [alloc8or eEventType](https://alloc8or.re/gta5/doc/enums/eEventType.txt)

**[Other: Hitman] Crowd movement, sure (secondary write-up).**
- **States:** each crowd agent runs a 3-state FSM: idle, walking, and "pending walk" when congestion blocks movement.
- **Speeds:** each agent has a preferred speed and a max speed.
- **Grid:** a 2D reasoning grid sits over the navmesh, so the crowd does not query the navmesh constantly.
- **Panic exits:** each exit gets a panic flow, computed per cell with a Dijkstra variant. Agents switch exits on a bottleneck.
- **Group activities:** designers can place groups doing a shared activity, such as watching a point of interest.
- Source: [Game Developer, The AI of Hitman (2016)](https://www.gamedeveloper.com/design/the-ai-of-hitman-2016-)

### Inferences
- **Avoidance as a short event (likely):** GTA treats avoidance as an event-driven *short interruption* (temporary slot) layered on route following, not as a continuous crowd simulation. A ped that never perceives a neighbour or the player never steers around them until contact.
- **Against clumping, the patterns that showed up (likely):**
  - wait ("pending walk") instead of pushing
  - per-agent speed variety
  - flee destinations that prefer pavements and come from per-exit flow fields, not one shared point

### Gaps
- **IV specifics:** no source found for IV's personal-space radius, its local-avoidance algorithm, or how IV prevents single-file "migration".
- **IV navmesh:** the IV navmesh and path-server documentation (the GTAMods ONV page) returned 404.

---

## 6. Update frequency / AI level of detail (LOD)

### Takeaway
- **SA's measured budgets:** neighbour scans every 17th tick, 16 nearest only, event scanners with random start times up to 3 s, idle look-arounds only on screen, and ped AI timed as its own load category.
- **IV:** no public numbers for IV's AI time-slicing.
- **Other games:** they use explicit AI LOD tiers: Hitman's cheap crowd FSM with a behaviour tree that "possesses" an agent when needed, and Kingdom Come: Deliverance II's (KCD2) AI LOD for about 2400 NPCs.

### Cited Findings
**[SA] Budgets.**
- **sure, scan rate:** 16 nearest neighbours per ped, rescanned every 17th tick. The comments say "Mobile" for these values. Sources: [EntityScanner.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/EntityScanner.h); [TickCounter.h](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Tasks/TickCounter.h)
- **sure, staggered start:** event-scanner start times are randomised up to 3 s. Source: [EventScanner.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/Events/EventScanner.cpp)
- **sure, own budget line:** ped AI is timed as `eLoadType::PED_AI`, and idle looking is limited to on-screen peds with a ~1% roll. Source: [PedIntelligence.cpp](https://github.com/gta-reversed/gta-reversed/blob/master/source/game_sa/PedIntelligence.cpp)

**[Other: Hitman Absolution] Crowd scale, sure.**
- **Absolution:** "up to 1200 agents in a single crowd", with up to 500 visible, built for 30 fps on PS3 / Xbox 360. Sources: [GDC Vault, Crowds in Hitman](https://gdcvault.com/play/1015315/Crowds-in-Hitman); [Game Developer, The AI of Hitman (2016)](https://www.gamedeveloper.com/design/the-ai-of-hitman-2016-)
- **Two-tier AI:** crowd agents are cheap FSMs. A full behaviour-tree AI can "possess" a crowd agent when needed.
- **LOD scope:** the write-up's LOD notes (lower update rate and animation quality with distance) apply to the behaviour-tree AI, not explicitly to crowd agents.
- Source: [Game Developer, The AI of Hitman (2016)](https://www.gamedeveloper.com/design/the-ai-of-hitman-2016-)

**[Other: KCD2, GDC 2026] AI LOD, likely (from a search summary of the talk page).**
- **Scale:** about 2400 NPCs, roughly half in one city.
- **Method:** new AI-simulation LOD techniques, with scripting kept "as oblivious to the LODs as possible".
- **Target:** 60 fps.
- Source: [gamedev.net, Supporting thousands of NPCs in Kingdom Come: Deliverance II](https://gamedev.net/news/supporting-thousands-of-npcs-in-kingdom-come-deliverance-kingdom-come-deliverance-ii-r5526/)

**[Other] AI share of the frame, guess (weak source, search summary only).** A master's thesis reports ambient-NPC framework overhead of 3.41% of the frame at 200 NPCs, against a "commonly" cited 10% AI budget. Source: [Badana thesis (PDF)](https://kodaen.github.io/Portfolio/files/Memoire%20-%20BADANA%20Tristan.pdf)

### Inferences
- **GTA spreads cost in three ways (likely):**
  - a long, staggered period for expensive scans (neighbour lists, event scans)
  - cheap per-frame reads of cached lists
  - spending "life" effects (glances, idle looks) only where the camera is

  A separate far-ped AI tier is standard elsewhere (Hitman, KCD2), but I could not confirm IV's own.

### Gaps
- **IV:** no numbers for IV's AI update rates by distance, its ped AI LOD tiers, or how many peds are fully simulated vs simplified.
- **V:** GTA V's ped AI LOD internals were not researched (only leaked-source material would give them; deliberately not used).

---

## What this suggests for Coronado (Godot 4, C++ GDExtension, Snapdragon 685)

Below, "family numbers" are SA's shipped values (the code IV grew from), and some shipped on 2013 phones. They are **starting points to measure on the Redmi, not proven values for Coronado**.

### A. Fix "hyper-aware" peds: perception gates everything
1. **The ped knows only what it perceived.** Give each ped a tiny `Awareness` record: `player_seen_at` (time and position), `player_heard_at`, `touched_at`. Avoidance of the player, glances, insults and fleeing read *only* this record, never the player's true position.
2. **Sight test, in cost order** (family numbers):
   1. distance² < 15² (ambient) or 40² (gang or cop)
   2. `dot(to_player, forward) > 0` (half-plane), or a narrower cone, e.g. cos 60° for "noticed", with the half-plane for "glimpsed"
   3. only then one line-of-sight test from head height
3. **Cheap line of sight for a city of blocks:** test against a **2D grid of building footprints** (Bresenham/DDA over the city-kit block map) instead of a physics ray. Keep a per-frame LOS budget (e.g. 8–16 queries per frame, round-robin queue) and cache each result for ~0.5 s.
4. **Hearing is omnidirectional but thresholded and rate-limited:**
   - **Ranges:** gunshot 45 m (family number); explosion 60 m (family police-witness radius); horn / siren / crash ~20–30 m (guess, to tune); running footsteps ~3–4 m; walking footsteps 0–1.5 m (guess).
   - **Repeats:** the same source re-triggers only after 2 s and 1 m moved, or if it is clearly louder (SA's rule).
   - **Silenced or quiet events:** require facing plus LOS (SA's silenced-gun rule).
5. **Touch:** contact always registers (a temporary "bump" event), even from behind. A ped bumped from behind should stumble or turn, look at the player for ~2 s, maybe say a line, step sideways *perpendicular to the player's heading*, then resume. That is SA's exact bump response, and it is why GTA peds feel physical rather than psychic.
6. **Short memory:** keep "last seen" for ~1–2 s so a ped that saw you a moment ago still yields when you pass behind it. After that it forgets, so nobody dodges a player they never saw.

### B. An event board for complete, bounded reactions
1. **One global ring buffer of world events**, e.g. 32 slots. Each holds `type, pos, source, t_start, lifetime, priority, sight_radius, sound_radius, half-plane/LOS flag` and **role quotas**.
2. **Peds poll the board on their own perception tick.** A ped keeps its current event unless a new one has higher priority, or is the same type and clearly newer or louder (SA's `TakesPriorityOver` plus the sound rule).
3. **Two response slots, as in SA/IV:**
   - **temporary:** bump, avoid, dodge car; resume the route afterwards
   - **non-temporary:** watch, help, phone, flee, cower

   Busy peds ignore low-priority events, like IV's `SET_IGNORE_LOW_PRIORITY_SHOCKING_EVENTS`.
4. **Role quotas stop the whole street reacting.** Example for "car hits pedestrian" (`PED_RUN_OVER` + `INJURED_PED`, lifetime ~20–30 s, guess):
   - 1 helper (nearest, walks over and kneels)
   - 1 caller (phone animation 5–10 s, then raises a crime report)
   - up to 3–4 watchers, placed on **ring slots** 4–6 m around the event so they do not clump
   - optionally 1–2 "filmers" (GTA V-style)
   - peds who perceive it beyond the quotas hurry away or glance and continue
   - unaware peds do nothing
5. **Panic contagion, bounded:**
   - a ped who sees a panicking ped within 10 m (family number) may flee 45 m (family number)
   - carry a hop counter and stop after 2 hops (guess) so panic does not flood the map
   - pick flee directions away from the source with per-ped angle jitter, **preferring pavements** (IV's `..._PREFERRING_PAVEMENTS`)
   - pick escape routes from a precomputed per-block flow field (Hitman), not one shared point
6. **Complete police chain:**
   - **Immediate:** a crime is reported at once if a cop (ped or car) is within 14 m (30 m for wrecking a car, 60 m for an explosion) **and** passes the sight test.
   - **Delayed:** otherwise it is reported only when a civilian witness finishes a phone call (IV).
   - **No witness, no wanted level:** if nobody perceived the crime, nothing is reported.
   - **Search area:** centre it where police were last alerted, and re-centre on sight (IV).
7. **Severity ladder for player provocations** (from GTA V's enum): bump < running ped < weird or insult < visible weapon < weapon aimed < melee < shot or killed. Each step widens the radius and the quota of the reaction, so small things stay small.

### C. Clumping and avoidance
- **Steer only around perceived neighbours.** Keep each ped's **3–4 nearest** from a spatial-hash query refreshed every ~0.25–0.5 s, the family's "16 nearest every 17 ticks" pattern scaled down for the phone.
- **Avoid single-file and clumps:**
  - per-ped lateral lane offset on the pavement, keep-right bias
  - ±10–15% speed variety (guess)
  - a **"pending walk"** state that waits instead of pushing when blocked (Hitman)
  - side-step decided once per encounter (SA's evasive step), not re-solved every frame
- **Two-sided yielding (GTA V's `POTENTIAL_BE_WALKED_INTO`):** only the ped that sees the other coming yields. This also removes the "everyone dodges the player" look.

### D. Ragdoll budget (no euphoria on a phone)
- **Animation first:** default to animated reactions. Bump → stumble clip (GTA V even has "stumble, may not fall" modes); car hit → knockdown clip, then a get-up blend.
- **A tiny physics budget:** at most ~2–3 active physics ragdolls near the camera (guess, to measure). Freeze a settled body into a static pose after ~2–3 s. Far or off-screen victims use clips only.
- **The euphoria look, faked:** blend a short physical ragdoll (0.5–1.5 s) back to an animation (IV's `BLEND_FROM_NM_WITH_ANIM` concept). Choose the clip by impact direction and speed.

### E. Update rates and AI LOD (Snapdragon 685)
| Tier | Rule | Perception and events | LOS | Glances / speech |
|---|---|---|---|---|
| Near | under ~15–20 m or on screen | every ~4–6 frames | budgeted queue | yes |
| Mid | ~20–50 m | every ~15–30 frames | none; hearing and events only | no |
| Far | beyond that | none: route following only, and only enters the event board if inside a reaction radius | none | none |

- **Stagger:** spread each ped's tick by a random phase at spawn (SA randomises up to 3 s), so 60 peds never scan on the same frame.
- **On-screen only:** do glance and idle "life" only for peds on screen (SA's look-at rule).
- **Measure it:** time ped AI as its own counter in the phone rig, as SA did with `PED_AI`.

### F. Numbers to start with (family values, SA source)
| What | Value |
|---|---|
| Sight range, ambient ped | 15 m |
| Sight range, gang / cop | 40 m |
| Full "can see" cutoff | 40 m |
| Field of view | front half-plane (dot > 0) |
| Gunshot heard | 45 m, any facing |
| Silenced or quiet sound | needs facing + LOS |
| Panic spread | 10 m, flee to 45 m |
| Friends informed | 3 nearest within 15 m |
| Police witness radius | 14 m (default) / 30 m (car wrecked) / 60 m (explosion) |
| Dead body noticed | 8 m, in front |
| Neighbour list | 16 nearest, every 17th tick |
| Scan start stagger | random up to 3 s |
| Idle look | on screen only, objects within 15 m, 3–5 s |
