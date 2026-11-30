# Play test of build R11 (Redmi, 30 Nov 2026) - 32 problems in one block

Yasin played build R11 (branch `claude/perf-2x`, the game's own start: New game) on the Redmi Note 11T Pro+ for two
sessions (12:16 - 12:28 and 12:50 - 13:20) and roamed one block. Every line below is **his words**; nobody else read the
pictures. Pictures: `map_dc/coronado/city_kit/review/playtest_r11/shot_NN.jpg` (NN = the number here). M = seen in
motion (no picture). Yasin, 30 Nov: "distribute the list to cloud sessions and get to work fix all of them, present
proof that they are fixed".

**Proof means:** for each problem, a check that reproduces it (a headless test or a scripted scene on the PC) failing
before your change and passing after it, plus before / after pictures of the same place from the same camera where it
can be seen. The final proof on the phone is made by the integrating session (perf-2x) after the merge.

## The list

| # | Pic | Yasin's words | Package |
|---|---|---|---|
| 1 | 01 | "they kept turning s w n e without ever moving forward or trying to evade eachother" | B |
| 2 | 02 | "carbon copy npcs everywhere there were more of that tourist and guy in different color variants all over that pavement" | B |
| 3 | 03, 04, 08 | "woman sunk in the bench, kept sinking further into the furniture because it was looping between sitting on the ground and sitting on furniture animations, but even sitting on furniture animation plays sunk in the bench" - "same woman shown sunk further" - "police officer sunk in the chair. its a game wide issue not one off." | A |
| 4 | 05 | "these didnt even turn around, no speaking either, just standing still" | B |
| 5 | 06, 07 | "characters feet sunk in the floor, ground collider too low" - "same issue" | D |
| 6 | 09 | "a park built inside a tennis court" | D |
| 7 | 10 | "npcs on phone, texting or speaking have another phone floating around them as they move around" | A |
| 8 | 11 | "inside of the shop isnt shown parallax, just painted over the window static" | C |
| 9 | 12 | "tourist behind the counter, they shouldnt be able to go there" | B |
| 10 | 12 | "and the guy who is supposed to be on foot at the counter is sitting on nothing" | A |
| 11 | 13 | "cars just wait endlessly at the road work, they dont attempt steering to the other lane, after a long wait, the cars just vanish in front of the player, none of them honk too." | E |
| 12 | 14 | "beggar in the cinema, he shouldnt be in the building, maybe outside and he is sunk to the floor" | B (where), A (sunk) |
| 13 | 15 | "woman trapped inside prop" | A |
| 14 | 16 | "there is an invisible wall in the cinema preventing access to ticket office" | C |
| 15 | 16 | "also night ferry poster is painted on what was supposed to be a window" | C |
| 16 | 16 | "lastly, i could never leave this place, neither door worked and i was trapped. which prevented me from playing further." **BLOCKER** | C |
| 17 | 17 | "5 people are waiting in front of the door, preventing entrance for us and doing nothing including speaking to each other." | B |
| 18 | 20, 21 | "most props are visiblle from only one side, from the other side they are completely transparent." | C |
| 19 | 20, 21 | "shop keepers dont interact with shoppers at all." | B |
| 20 | 20, 21 | "and in general there isnt any logic behind which npc spawns where." | B |
| 21 | 22 | "wall built on a window ... game wide" | C |
| 22 | 22 | "prop in front of staff door, game wide" | C |
| 23 | 23 | "none of these stairs are climbable, neither are ladders, we need them" | G |
| 24 | 24, 25 | "there are patches with no material like those connections between kerbs and zebra crossings" | D |
| 25 | 26, 27 | "there are still humongous empty spaces with nothing in it" - "another huge empty space with only one bench in" | D |
| 26 | 28 | "this is supposed to be the university, but there is neither university nor anybody in it." | C (rooms), D (the place) |
| 27 | 29 | "we cant get into our house but someone else just went in. its door is half." | C |
| 28 | M1 | "people still snap in and out of existance in front of us." | B |
| 29 | M2 | "cars stop lights arent on the models stop light, they trail behind at least half a meter as floating red dots" | E |
| 30 | M3 | "new shops arent on the minimap or extended map, they point out to the old locations" | F |
| 31 | M4 | "its impossible to get ran over even when i try to do so. traffic is hyper aware of the user, getting ran over is impossible even if i jump right in front of them at the last moment." | E |
| 32 | M5 | "crowds dont react to jet sounds, they dont meaningfully react to anything around them at all actually. only when i run over someone, they react, but it feels like a scripted event because of lack of reaction to everything else" | B |

Not described yet: shot 18 (12:53:29), shot 19 (12:54:32).
From the phone's log (not Yasin's): the far cards are off ("the far cards are of other bodies than the far table": the
far table was rebuilt with 47 bodies, the cards' list still has 24) - package F.

## The packages (each its own session; the files each one owns, so two never edit the same file)

- **A - people's bodies on things** (3, 7, 10, 12 sunk, 13): sitting, standing at counters, the floor height of people, the phone in the hand, people set down inside props. Owns: `native/src/city_crowd_trav.cpp`, `city_crowd_seat*`, `city_crowd_react.cpp`, `ped_body.cpp`, `city_shops.cpp` (the staff spot).
- **B - the crowd's decisions** (1, 2, 4, 9, 12 where, 17, 19, 20, 28, 32): who appears where and why, walking and avoiding, never standing in doorways, reacting to the world (jets, crashes, shots, the player), the clerks serving, no copies side by side, no popping in view. Owns: `native/src/ped_crowd.cpp`, `ped_goals.cpp`, `city_crowd_cast.cpp`, `city_crowd.cpp`, `city_crowd_mid.cpp`, `characters/meshy_far/npc_roles.json`.
- **C - rooms and doors** (8, 14, 15, 16, 18, 21, 22, 26 rooms, 27): the doors that trap the player, invisible walls, walls and posters on windows, props in front of doors, props seen from one side only, the fake rooms' depth, the player's home door, the university's rooms. Owns: `map_dc/coronado/city_kit/interiors/**`, `native/src/city_rooms.*`, `tools/city/rooms/**`, the bake's room part (`_room_meta`, `_rooms_load`, closed extras) in `tools/city/bake/bake_runtime.gd`.
- **D - the city's ground and places** (5, 6, 24, 25, 26 place): the ground collider under the feet, the park in the tennis court, the missing-material patches at kerbs and crossings, the empty spaces. Owns: the pieces (`tools/city/pilot/**`, `map_dc/coronado/city_kit/pieces/**`: Yasin's "fix all of them" is his word to unlock the pieces this needs; lock them again after the checks), the bake's ground / collision part.
- **E - traffic** (11, 29, 31): road works (go round in the other lane, honk, never vanish in view), brake lights on the car, cars that can hit the player. Owns: `native/src/city_traffic*`, `veh_*`, `tools/city/traffic/**` (not the crowd's files).
- **F - integration (the perf-2x session, local)** (30, far cards): the map and minimap from the hand-made places; the far cards' list for the 47 bodies; merging A - G, the phone builds and the proof on the phone.
- **G - stairs and ladders** (23): climbing stairs and ladders for the player and people. A traversal job: the study gate applies (`traversal_lab/study/README.md`).

## The gate (tools/city/run/gate.sh, 30 Nov)
Yasin: "can you make sure nothing else breaks anymore after these also go in? so far whatever we added we went on
freefall in performance and bugs exploded everywhere". Every merge into perf-2x passes `bash tools/city/run/gate.sh
--phone` first: the player's 129 movement hashes, every test of `tools/city/run/gate_tests.txt`, the export carrying every
file the app needs, and on the Redmi the game's autoplay against `tools/city/run/gate_limits.txt` (memory, median frame,
frames over 33 ms, no load or script errors, far cards on, the autoplay's own checks). **Each package adds its new
checks to gate_tests.txt in its merge.** A branch that fails the gate or makes a number worse is not merged.

First run on perf-2x itself (30 Nov afternoon): test_rounds FAIL (fixed: a body for each of the 47 kinds kept ready, a
person with a role built first) and **test_ragdoll FAIL (4)**: joints past the study's limits in bump_jog_back and
knockout (ankle_up 32.2 > 31.0 ...), the knocked-out body's feet 0.08 m under the floor, and the player running into
somebody gives no fall. The ragdoll code is package A's: to be fixed in A before its merge.
