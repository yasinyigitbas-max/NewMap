# The female hero, player_f1 (30 Nov 2026)

Branch `claude/female-hero` (from `claude/perf-2x`). Not merged anywhere: Yasin decides.

Yasin's words: "make a female model up to the standards of the male. make her [brunette] with tattoos, voluptuous but
thin, hourglass figure. it is imperative that player animations play just as good on her as on the male character";
then "dont order the same clothes", "she doesnt look very voluptous to me", "change the clothes again. give her some
cleavage, make her more atttractive in general", "face is fine, just the body and clothes need work"; and later "try to
work as autonomously as possible and make jusgement calls based on the human body study", "also give both male and
female heros footprints on applicable surfaces like sand and swimming animations again based on the study".

## In short

- She is made, rigged, and in the lab on the player's own 66-bone skeleton. She plays every player clip.
- Most clips already look as good on her as on him (frames below). To make her hands clear her wider hips, she got
  her own arm opening (14 degrees, his 9, your word) and a body clearance that keeps her forearms and hands out of her
  trunk and thighs (her body only).
- What is still not as good as him is her SIZE against his clips: hands land a few cm off on ledges, she walks
  slower, a door brushes her. That is fixed by her own Mixamo clips (PC steps: `reports/Mixamo rig and re-download -
  player_f1.md`).
- Footprints on sand (both heroes) and swimming (both heroes) are built in C++ and tested; not yet in the game scene.

## Her concept

Picked: `assets/people/meshy/player_f1/concept_k.png` (you picked k). Fitted burgundy scoop-neck tank top, high-waisted
black jeans, flat thin-soled black trainers; dark brown hair in a high bun (nothing on the shoulders); a tattoo sleeve
on each arm, one on the collarbone. All tries are kept in the same folder: `tries_his_clothes/` (his clothes, set
aside), `tries_arms_low/` (arms held low: unusable), `tries_jeans/`, `tries_klm_sheet.png`.

## Her against him

| | player_v4 (him) | player_f1 (her) |
|---|---|---|
| Triangles | 15,587 | 16,118 |
| Texture | 2048 (colour, normal, one more map) | 2048 (colour only: Meshy gave one map) |
| Height (head top) | 1.81 m | 1.68 m |
| Skeleton in the lab | 66 bones, Mixamo | the same 66 bones, the same names and rest turns, her own joint places |
| Leg (hip joint to ankle) | 1.00 | 0.86 of his |
| Upper arm / forearm | 0.265 / 0.200 m | 0.201 / 0.226 m |
| Fingers | full | full (Meshy gave all five, three joints each) |

Her bones (the player's standard): Hips Spine Spine1 Spine2 Neck Head HeadTop_End, and each side Shoulder Arm ForeArm
Hand, Thumb/Index/Middle/Ring/Pinky 1 to 4, UpLeg Leg Foot ToeBase Toe_End; and Root.

Meshy credits: 663 at the start, 502 now (161 used: 13 concept tries 78, two 3D bodies 60 (the first in his clothes,
stopped too late), the rig 5, six swim clips 18). They reset on 23 Dec.

## How she plays his clips

She uses the player's clips through the NPC fit (`body_fit`: her hips at the height her legs need; her stride; her pace
by the square root of her leg share), plus two things of her own, set on her body file and read only for her:
- **Arm opening 14 degrees** (his 9). At 9 her hands sank into her hips standing and walking
  (`reports/female_hero/arms_9_vs_14.png`). Your answer: "Yes, 14 for her".
- **Body clearance** (`native/traversal/src/trav_body_clear.*`): the study's bar is "each clip plays with no arm or leg
  passing through the body". It knows her trunk and thighs from her own mesh and turns the upper arm just enough when a
  forearm or hand would go in; with both hands on one thing (a rifle, the phone) both move alike. 0.1 ms a tick on the
  PC; phone cost not measured.

Measured on all 167 takes (12 moments each; the deepest forearm or hand point inside the trunk or thighs):

| Takes with a hand or forearm more than 2 cm inside | |
|---|---|
| him | 81 |
| her at 9 degrees | 68 |
| her at 14 degrees | 50 |
| her at 14 with the clearance | 34 |

Where she is still more than 1 cm worse than him (12 takes): the fight takes (guard, side step, combo, light hit:
elbows tucked onto her ribs, as a guard does), the rifle aim walking (4.0 cm) and the rifle run start, the run starts
(Turn_To_Running, Running_Jump), the car hotwire, climbing down. Not seen by you in the game yet.

### Frames (him left, her right, three moments each)

`reports/female_hero/sheet_1.png` to `sheet_6.png`: idle, walk, run, start, turn, stairs, slope, crouch walk, vault,
climb, braced hang, sitting, texting, car in, car seat, pistol, rifle idle, rifle aim walking, reload, fight idle,
cross, hit to the body, box carry, door.

These look as good on her as on him through the fit: idle, walk, run, sprint, starts, stops, turns, stairs, slopes,
crouch, vault and climb (the body), sitting, car in and out, the car seat, the door, the fist fight, carrying, cover.

These need her own Mixamo clips to be as good as him: the hand places on ledges (vault, climb, hang: her arms are 4 cm
shorter than the clips' arms), the phone grip (her hands meet a few mm wide), the rifle aim (her forearm close to her
waist), and her pace (below).

## Tests

The player's 18 tests and the audit, on him and on her (her: `-- --npc=player_f1`):

| | him | her | npc_04 (the NPC woman, 1.61 m, for comparison) |
|---|---|---|---|
| tests passed | 18 of 18 | 10 of 18 | (of the 8 she fails: fails 5) |
| audit, study lines failed | 26 of 114 (the same 26 lines as before: diffed by name) | 38 of 114 | 35 of 114 |

Her 8 failing tests are size failures, the same kind as the NPC woman's: stage 1 (walks 1.34 m/s against the test's
1.45: her pace), stage 10, 12, 13 (wrist 4 to 9 cm off its place on a wall top: shorter arms), stage 15 (a knee or foot
2 to 3 cm into the wall hanging), stage 16 (a 4 m gap jump: she falls short), stage 22 (the door's leaf touches her), the
phone grip. The 16 extra audit lines are her stride and joint angles (walk.stride 1.30 m against the study's 1.5 to 1.7,
cadence 124 against 115 to 120, and so on): his clips on shorter legs.

**One choice for you:** by the NPC rule she walks slower than him (pace 0.93: 1.34 against 1.45 m/s). That follows
human scaling. As a playable hero you may want her at his speed: say so and I set her pace to 1 (her steps then get
quicker, not longer).

## Footprints (both heroes)

`native/traversal/src/trav_footprints.*`, test `traversal_lab/tests/test_footprints.gd` (both pass). Numbers from
`reports/Swimming and footprints study.md` (sourced; the human-movement study is silent on both):
- a print where a foot comes down on a collider marked soft (meta `surface`: sand, sand_wet, sand_loose, snow, mud);
- size from height: 0.150 of it long, 0.39 of that wide (him 0.27 x 0.11 m, her 0.25 x 0.10 m);
- darker at the toe than the heel, darker in loose sand than wet (measured sinking depths);
- one draw call per body (not Godot decals: the Mobile renderer shows only 8 per mesh);
- measured step between prints walking: him 0.77 m, her 0.66 m (the note: 79 cm men, 66 cm women); running 1.2 to
  1.5 m (the note: 1.20 m at 3.5 m/s).
- Mine (not sourced): the 90 s fade, 64 prints a body, mud and snow treated as sand.
Picture: `reports/female_hero/footprints.png`.

## Swimming (both heroes)

Clips from Meshy's animation library, on Meshy's rig of each body, baked onto the player's skeleton
(`traversal_lab/tools/build_clips_swim.gd`): SW_Tread (treading water), SW_Breast (a head-up breaststroke; Meshy calls
it "Swim_Forward"), SW_To_Edge (swimming to an edge; baked, not used yet). The library's 168 older clips are the same
key for key.

`native/traversal/src/trav_swim.*` (C++ only), test `traversal_lab/tests/test_swim.gd` (both pass):
- water is an Area3D with meta `water` and `water_top`;
- wading: the walk slows with depth to 0.70 at chest depth (the note: 0.62 against 0.88 m/s);
- over the chest she floats: treading with the top of the head 0.32 m out (the note: 0.22 to 0.42 m), swimming
  0.56 m/s, 0.83 m/s with the run key (the note's beginner and average pace; breaststroke is the slowest stroke);
- she stands up and walks out where the bottom lets her chest out of the water.
- Mine: speed-up, turn rate, the swim head height (0.15 m), when she stands.
Picture: `reports/female_hero/swimming.png`.

Not built: diving and swimming under water, a breath meter, climbing out at a pool edge (SW_To_Edge is ready for it),
a crawl (Meshy's library has none; Mixamo may: PC).

## What could not be checked

- Nothing was seen in a running game: the lab course has no water and no sand (the tests build their own); the city's
  beach colliders need the `surface` and water meta, and CityPlayer needs the footprint and swim nodes (as main.gd has).
- No phone measurement. No Windows build.
- Mixamo pages were not reachable here: the PC steps are untested.
- Her frames were looked at in the clip viewer (no foot IK there) and in the lab; you have not played her yet.

## How to see her

    godot --path traversal_lab -- --npc=player_f1

## Files

- `assets/people/meshy/player_f1/` (concepts, the 3D body, the rig, `tasks.json`, `anim_tasks.json`, `player_f1_for_mixamo.zip`)
- `traversal_lab/traversal/npc/player_f1.scn` (her lab body), `tools/traversal/make_hero.py`, `meshy_anim.py`,
  `view_hero.gd`, `arm_body_export.gd`, `arm_body_check.py`
- `reports/Mixamo rig and re-download - player_f1.md`, `reports/mixamo_download_player_f1.js`
- `reports/Swimming and footprints study.md`
