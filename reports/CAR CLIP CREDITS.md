# Car-life clips: where each one comes from (28-29 Nov 2026)

The in-car, phone and hijack takes added for the car-life job. Every clip in the library that starts `CL_`, and the
two mirrored driver-side takes, is listed here with its source and licence. Raw files are NOT in git (they carry the
character's mesh or are Mixamo downloads): they are in `traversal_lab/assets_src/car_clips/` of the session that
baked them, and can be fetched again as said in each row. The bake: `traversal_lab/tools/build_clips_car.gd`, then
`tools/limit_clips_car.gd`, then `tools/build_library.gd`. The check on his body: `tests/test_car_clips.gd`.

## Licences, in short

| Source | Licence | What it allows |
|---|---|---|
| Mixamo (Adobe), downloaded by Yasin on his PC for his own rigged character `player_v4`, kept in his Drive folder `player_v4` | Adobe's Mixamo terms: "characters and animations may be used royalty-free in commercial games" (Adobe FAQ, as quoted in the study, Part 1 section 3); the raw files may not be redistributed | use in the game; raw files stay out of any public repository |
| Mixamo, X Bot downloads (Yasin's Drive folder `mixamo`) | the same | the same |
| Kimodo (NVIDIA, model `Kimodo-SOMA-RP-v1.1`, run on Replicate as `sprited/kimodo` from this session) | code Apache-2.0; model under the NVIDIA Open Model licence, which NVIDIA's project page calls "commercially-friendly" training data (study, Part 3). **The licence text itself has not been read** (the study says the same) | expected to allow a commercial game; Yasin to confirm before release |
| Made at the bake from his own takes (no new motion data) | his own Mixamo takes' licence | as Mixamo |

No CMU, Bandai-Namco or other mocap library was used. (Bandai-Namco's research set is CC BY-NC-ND: not for a
commercial game. CMU's library would have needed its own retarget onto his skeleton; Kimodo and his Mixamo takes
covered every move, so it was not needed.)

## The clips

| Library name | What it is | Source | Licence |
|---|---|---|---|
| `Entering_Car_M` | getting in by the passenger's door | his own Mixamo `Entering Car` (already in the library), mirrored at the library build | Mixamo |
| `Exiting_Car_M` | getting out by the passenger's door | his own Mixamo `Exiting Car`, mirrored | Mixamo |
| `CL_Seat` | sitting at the wheel, still | the last frame of his own `Entering Car` (every bone), held | Mixamo |
| `CL_Seat_Idle` | sitting as a passenger (hands in the lap) | upper body: his own Mixamo `Sitting Idle` (Drive `player_v4`); hips and legs: the last frame of `Entering Car` | Mixamo |
| `CL_Seat_Look_Back` | looking back over the right shoulder, reversing | made at the bake: `CL_Seat` with the spine, neck and head turned within the study's limits (lower back 8, mid-back 20 + 20, neck 40, head 30 degrees; the split is mine). Two Kimodo takes were tried ("a man sitting turns his upper body and head to look back over his right shoulder ...", seeds 1, 2) and dropped: both turned the whole body round on its feet | Mixamo (his take) |
| `CL_Seat_Hotwire` | bent under the dash, hands working on the wires | Kimodo, "a man sitting leans forward and down reaching under the dashboard with both hands twisting wires together", 4 s, seed 1; upper body over the seated legs | Kimodo |
| `CL_Seat_Brace` | bracing for a crash, arms out, pressing back | Kimodo, "a man sitting braces for a crash pushing both arms straight forward and pressing back", 3 s, seed 2; upper body | Kimodo |
| `CL_Seat_Crash` | thrown forward by a crash, slumping back | Kimodo, "a man sitting is thrown forward violently by a crash then slumps back dazed", 3 s, seed 1; upper body (seed 2 fell to the floor) | Kimodo |
| `CL_Seat_Hands_Up` | hands up in the seat (at gunpoint) | Kimodo, "a frightened man sitting raises both hands up beside his head in surrender", 3 s, seed 2; upper body | Kimodo |
| `CL_Seat_Cower` | cowering, head covered (the passenger in a hijack by hand) | Kimodo, "a frightened man sitting ducks down covering his head with both arms", 3 s, seed 2; upper body | Kimodo |
| `CL_Seat_Disbelief` | the driver as the hijacker reaches him | his own Mixamo `Sitting Disbelief` (Drive `player_v4`); upper body over the seated legs | Mixamo |
| `CL_Exit_Hands_Up` (+ `_M`) | getting out by himself with his hands up | his own `Exiting Car` with the arms of `CL_Seat_Hands_Up` at 1.5 s | Mixamo + Kimodo |
| `CL_Pull_Out` | the hijacker: reaches in, grabs the driver, pulls and throws | Kimodo, "a man reaches forward with both hands grabs someone by the clothes pulls them hard toward himself and throws them down to his side", 4 s, seed 1 (of 3; the weakest of the new takes: the reach and pull read, the drag does not) | Kimodo |
| `CL_Pulled_Out` | the victim: yanked, stumbles, falls on the ground | Kimodo, "a seated man is grabbed by the clothes and dragged out sideways then thrown to the ground falling on his back", 4 s, seed 3 (of 3; it starts standing, not seated) | Kimodo |
| `CL_Getting_Up` | the victim gets up off the ground | his own Mixamo `Getting Up` (Drive `player_v4`) | Mixamo |
| `CL_Run_Look_Back` | the victim runs off looking back | his own Mixamo `Run Look Back` (Drive `player_v4`), as a loop | Mixamo |
| `CL_Hands_Up_Back` | at gunpoint, out of the car: backing off with hands up | Kimodo, "a frightened man walks backwards slowly with both hands raised in surrender", 3 s, seed 1 | Kimodo |
| `CL_Elbow_Window` | breaking a side window with an elbow, reaching in | Kimodo, "a man standing sideways smashes a window with his elbow then reaches through it with one hand", 3 s, seed 2 | Kimodo |
| `CL_Dive_Out` | diving out sideways, a roll, up again | Kimodo, "a man throws himself sideways to his left onto the ground rolls over and gets up", 4 s, seed 1 | Kimodo |

Kimodo's target character (its rest pose): one of his own Mixamo files (`Texting While Standing`, Drive `player_v4`)
with every rotation set to zero (`traversal_lab/tools/kimodo/tpose.py`), uploaded to Replicate on 29 Nov 00:01 UTC
(the upload expires 30 Nov 00:01 UTC). Every Kimodo take went through `clean_kimodo.py` and `fix_kimodo.py` before
the bake. Their run ids are in each take's `prediction.json` in the session's scratch folder (not kept).

## Changed at the bake (all in `tools/build_clips_car.gd` and `tools/limit_clips_car.gd`)

- Seated takes (`CL_Seat_*`): Kimodo has no seat, so only their upper body is used; hips and legs are the last frame
  of `Entering Car` turned to face ahead.
- Nine takes went past the study's joint limits (the `limit.*` bars) on some frames; on those frames only, the joint
  past its bar was eased toward its rest until it was at 98 % of the bar. What moved: `tools/limit_clips_car.gd`
  prints it (the mid-back's lower bone of five takes went fully to its rest; elbows eased 4 to 23 %).

## Used but not new

The phone (texting, on a call) standing, walking and seated is the body's own phone hold (`Texting_While_Standing`,
`Male_Talking_On_The_Cell_Phone`, already in the library). The gun at the window is TravHold's pistol / smg / shotgun
hold. The fight back is `Fight_Cross` (already in the library).
