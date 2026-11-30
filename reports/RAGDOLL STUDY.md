# Ragdoll study: graded reactions and an active ragdoll for the crowd (30 Nov 2026)

Yasin, 30 Nov: "We need Ragdolls like GTA4. Our Ragdolls are terrible. Whenever we touch anyone in the map, they either
fall or their legs morph in a way that violates the body movement study badly. ... Make sure it's cheap and looks great
and very realistic, just like gta4s euphoria. Player should be able to brush shoulders against the crowd and they
shouldn't yell aww I think it's broken and just fall down and unless it's a forceful collision, they shouldn't feel that
easy, and if it is, we should be affected by it too. Right now we move like a tank dropping everyone on our way."

Branch `claude/hopeful-johnson-9es2v5` (from `claude/perf-2x`), not merged. **Behind a switch, off by default:**
`--activerag` in the rig's args (rig.gd sets the crowd meta `active_rag`), or the user arg `--activerag`. Off, nothing new
runs and the player's movement is byte for byte as before (proof below).

**Nothing here was seen running on a phone or in the real city.** Everything was measured on a cloud PC, headless or
in software rendering, on the real streets over a flat floor. See "What this cannot see" before quoting a number.

---

## 1. What was wrong (found, not guessed)

1. **The legs "morphed" because a pushed person was drawn through another skeleton.** A shove handed the person to
   the old figure's balancing body (`CityPed`, the Rocketbox bones). That body moved the OLD skeleton, and the pose copy
   (`trav_mirror.*`) put each old bone's turn on the new mixamo body. The two skeletons have other proportions and other
   bone axes: the new legs never reached the feet the balancing body stood on, so knees folded and bent sideways and
   feet slid and sank.
2. **People fell too easily far from the world origin.** The balancing body (`ped_body.cpp`) moves its parts in 8 small
   position steps a frame, in 32-bit floats, in world coordinates. 670 m from the origin a float holds about 0.06 mm:
   a replay of one take-over (the exact pose, dumped from the game) **fell from standing still** at x = -13, z = -670,
   and **stood** when moved to the origin, holding pushes up to 80 N s with steps. Most of the map is hundreds of metres
   out. This is very likely a large part of "they just fall down". (The old `CityPed` path still has it: not changed,
   see section 9.)
3. **The trigger had no grades.** Any walk into a person faster than 1.2 m/s within 0.62 m pushed him with
   35 + 18 x speed N s, whatever the angle (a graze was a shove), and the player lost nothing: a tank.
4. Found while building (each fixed): the heading handed to the balancing body was read from its previous state (0 for
   every take-over), so feet and knees faced the wrong way; the player's collision capsule for a person stood on his
   walker, up to 0.3 m ahead of the drawn body, so the player was stopped by nothing visible; a walker's own walking
   speed was handed to a standing-balance model, which then stepped forward and gave up.

## 2. Research: how others do it, and what it costs

Sources were fetched by a research agent; **[s]** marks a claim seen only in a search snippet, not on the page itself.
The full notes with every quote: the session's scratch file (not in git); the table below keeps what matters.

**Euphoria (NaturalMotion; GTA IV/V, Red Dead 1/2, Max Payne 3).** Not a canned ragdoll: "fast simulations of the game
character's actual motor control, muscles and biomechanics" ([Game Developer](https://www.gamedeveloper.com/pc/product-i-grand-theft-auto-iv-i-using-naturalmotion-s-euphoria));
motors on the joints act as muscles, a balancer takes "rapid, accurate stabilising steps" (our own study, Part 1 §6,
[Eurogamer](https://www.eurogamer.net/one-thing-about-gta4-has-never-been-bettered)); the return to animation is a
separate get-up stage with clips by lying direction (study, same section). On cost, only an anecdote: Rockstar once
asked NaturalMotion to "run another 10 times faster or we can't use it" ([podcast transcript](https://audioscrape.com/podcast/the-twenty-minute-vc-20vc-venture-capital--startup-funding--the-pitch/episode/20vc-the-future-of-war-are-we-ready--what-needs-to-be-done--china-russia-and-trump-what-happens-now--raising-828m-to-build-the-defence-champion-of-europe--torsten-reil-co-founder--helsing/segment/3054.141)),
and the study's: "it was more computationally expensive than traditional methods". No per-character cost or count is
public. Euphoria did ship on a phone once (Clumsy Ninja, [Wikipedia](https://en.wikipedia.org/wiki/Euphoria_(software))).

**Naughty Dog.** The Last of Us 2's hit reactions are animation: gun feel "is almost entirely hit reactions", with
per-part reactions and capsules along the spine; the talk does not mention ragdoll ([GDC 2024 notes](https://media.gdcvault.com/gdc2024/Slides/GDC+slide+presentations/Mattson_Derek_ASecondShot_Notes.pdf)).
Uncharted 4's physics-animation talk is paywalled (abstract only).

**Hitman (IO Interactive).** The crowd is about level of detail, not physics: Absolution ran "1200 Characters per zone:
500 max onscreen"; Hitman 2 time-slices animation, gives the top detail to 25 agents within 7 m, and upgrades a crowd
agent "on demand" to a full NPC from a pool of 30 to 90 ([Intel / IOI slides](https://www.intel.com/content/dam/develop/external/us/en/documents/06-create-a-scalable-and-destructible-world-in-hitman2-807276.pdf)).
How a Hitman crowd member reacts to a bump: not found. AC Unity: "40 real AIs and 120 high resolution models" for
10,000 on screen ([GDC 2015](https://www.gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s)).

**The only published per-character cost of an active ragdoll: DReCon (Ubisoft La Forge, 2019)**, motion matching
driving a 23-body ragdoll through a small learned policy: **340 microseconds a character a frame** on one thread of a
Xeon E5-1650 v3, of which physics 200; "physics simulation dominates the runtime cost" ([paper](https://theorangeduck.com/media/uploads/other_stuff/DReCon.pdf)).
**Jolt** (the engine's physics), 160 motor-driven ragdolls piled up: about 45 steps a second on one PC thread and 37 on
an ARM server core, read off a graph: about **0.14 to 0.17 ms a ragdoll a step** in the worst case, every body awake
and touching ([benchmark](https://jrouwe.nl/jolt/JoltPhysicsMulticoreScaling.pdf); the per-ragdoll figure is our
arithmetic). Unity's PuppetMaster: "1 puppet costs about 2 normal ragdolls" ([FAQ](https://rootmotion.freshdesk.com/support/solutions/articles/77000057786-faq)).
An Unreal forum report: about 30 ragdolls took a game thread from 9 to over 20 ms; the fix was to "limit how long they
ragdoll" ([forum](https://forums.unrealengine.com/t/ideal-way-to-optimize-ragdoll-deaths/832897)). CryEngine: one hit
reaction at a time per actor, force-ended after 3 s ([docs](https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1638401/pages/1933363)).
**No measured ragdoll cost on a phone was found anywhere.**

**Balance and pushes (people).** Stable while the extrapolated centre of mass (position + speed x sqrt(leg / g), about
0.3 s) stays over the feet ([Hof 2005](https://braceworks.ca/wp-content/uploads/2016/05/hof-condition-for-dynamic-stability.pdf)):
that is exactly the rule our balancing body already used ("where it is + its speed x a third of a second"). Young men
needed about 7 % of body weight of pull at the shoulder before they stepped ([Verniba, York 2017](https://yorkspace.library.yorku.ca/bitstreams/d5b4a898-e0e6-4230-b2c3-c9fc3c0032ef/download));
the largest lean caught with one step was about 32.5 degrees for young men, 23.9 for old [s]. A speed-based model
predicted stepping in 71 % of cases, a position-only one in 11 % [s]. **Clean thresholds in N s between "no step",
"step" and "fall" for young adults were not found**: our grades rest on the balancing body's own measured behaviour
(section 4).

**Shoulders in a crowd.** People turn their shoulders when a gap is under 1.3 to 1.8 shoulder widths, starting about
0.5 m before it, by 20 degrees (normal) to 35 (hurried) ([PMC10975616](https://pmc.ncbi.nlm.nih.gov/articles/PMC10975616/));
adding shoulder motion to crowd characters passing close improves both "perceived residual collisions and animation
naturalness" ([Hoyet, SIGGRAPH 2016](https://history.siggraph.org/?p=102776)).

**What everybody cheap does:** animation for small hits, physics only for a few people near the camera for a short
time, a hard cap on how many and how long, and a get-up clip chosen by which way the body lies.

## 3. The approach chosen (and where it leaves the study)

Three grades, by the impulse of the touch; the cheap one is the common one:

| Grade | When | What he does | What it costs |
|---|---|---|---|
| **Brush** | a graze, a light touch | feet and walk go on (his own clip); the upper body leans with the push and turns the touched shoulder away (springs), the head looks at who did it, maybe a word ("complain", one in three) | a few bone turns on 5 bones, no physics |
| **Stagger** | a bump | the balancing body (`ped_body.h`, unchanged), built from **his own skeleton**, catches him with 1 to 3 steps, arms out, then he walks on from where he stands | one ragdoll, ~2-3 s |
| **Fall** | a forceful hit (a run, a car, a knock-out) | the same body knocked down: arms reach for the ground, the neck holds the head, it lies a moment, and he gets up with **his own take by the way he lies** (`CL_Getting_Up` on his back, `Push_Up_To_Idle` on his face) | one ragdoll, ~4-6 s |

The balancing body stays a position-based body of 13 parts with its own muscles, its stepping rule (the extrapolated
centre of mass), its fall with protective arms: that IS the Euphoria idea (a body that tries) at a phone's price. It
was not replaced by Jolt's ragdoll: Godot exposes no motors on its ragdoll bones (the study: "`PhysicalBone3D` has **no
motors**"), and Jolt's own motorised ragdoll costs 0.14-0.17 ms a ragdoll a step on a PC core.

**Where this leaves the study.** The study (Part 2, layer 4) says: "Do not attempt a self-balancing ragdoll in this
project phase." Yasin's new request asks for exactly that ("like gta4s euphoria"). I followed his new words, kept it
behind the switch, and say it here: his word decides whether the study's line stands for this. Everything else the study
says about this layer is followed: off by default, "takes over fully on hard impacts", "partially ... for hit
reactions" (here the brush and the stagger), "hands back through a get-up clip chosen by which way the body lies".

### What makes it look right now (the legs)
- The body is built from the new skeleton's own hip, knee, ankle, shoulder heights and bone lengths
  (`ReactBody::map`), and written onto the mixamo bones directly: no other skeleton in between.
- The legs are **solved, not copied**: hip (where the pelvis puts it) to ankle (where the body has the foot), the knee a
  pure hinge of this skeleton's own bone lengths, bent 0 to 140 degrees, in the plane of the heading (standing) or of
  the thigh's front (falling). A planted foot stays exactly where it stands.
- Every joint is held to the study's limit table: spine, neck, shoulder raise, elbow 0-145, knee 0-140, hip (flex 130,
  ext 17, spread 50, cross 30), ankle. The ankle's "13 up" is the study disagreeing with itself (its own measurements
  26.8 and 31; `traversal_lab/study/README.md`): 31 is held, and said so here.
- The take-over has no pop: the clip's own spine / neck / collar turns are kept at first and let go over 0.5 s; the
  hand-backs blend the ragdoll's last pose into the animation (0.3 s standing, 0.45 s into the get-up).
- **One rule I had to choose (Yasin's word wanted):** standing on a planted foot, the hip limit and the planted foot
  can disagree (the walk clip itself has the rear hip 20-26 degrees back, the study says 17; a wide side step crosses a
  leg past 30). Held to the hip limit, the foot slid 2-11 cm a tick, which is the "morphing" he complained of. So **a
  planted foot wins**: standing on it the hip is not held; the drawn pelvis tilts, rolls and turns (up to 25 degrees,
  3 a tick) to bring the hips back inside, and the test reports those hip numbers apart. In the air, falling and lying
  the hips are held (unless holding one would put the foot into the ground).

## 4. The grades, in numbers

One impulse for both people: J = reduced mass x (1 + 0.1) x closing speed along the line between them. A graze has a
small closing speed (most of the motion goes past), so the same walk is a brush when it grazes and a bump when it meets
square on. His mass from his own height (72 kg at 1.77 m, as the square of his height; the player 80 kg).
Grades for a 72 kg person (scaled by his mass): **brush under 22 N s, stagger to 130, fall from 130**; sideways a
stagger gives at most 55 N s. Where they come from: the balancing body's own test (`native/tests/ped_test.cpp`): 15 N s
held without a step, 30 one step, 120 caught in 3 steps, 170 down; sideways 80 down. On the new skeleton (console
replay of a real take-over, at the origin): front and back held to 105 N s at 54 kg, sideways mostly to 75.
**All these numbers are mine** (NOT in the study), from those measurements; none is a sourced human threshold.

What that means for the player (a 72 kg person standing): a walk that grazes his shoulder (closing ~0.4 m/s) = brush;
a walk square into him (1.4 m/s) = stagger, ~58 N s; a jog (2.6) = a hard stagger; a run (4.5) or a sprint = fall.

**The player** takes the same impulse: his speed along the line to the person drops by J / 80 kg (a graze deflects
him, a walk-in slows him, a run-in stops most of his speed), and over 1.2 m/s lost he is staggered with his own hit
take in place (`Fight_Hit_Body` square on, `Fight_Hit_Big_L/R` from a side). Nothing of his is read or set unless he
is touched.

## 5. Proof

**The player is untouched with the switch off:** `tests/game/bench_drive_cost.gd -- --nopeople --traffic=0 --hash`
printed the same 129 BENCH_HASH lines before the work and after every step (compared with `cmp`).

**`tests/people/test_ragdoll.gd`** (headless, the real streets over a flat floor, the new character, the switch on):
**RESULT FAIL (5)**: 95 lines pass, 5 fail, all listed here; no check was loosened to pass.

| Case | Grade | Back to walking | Notes |
|---|---|---|---|
| a walk grazing his left shoulder | brush | 2.0 s | no step, leaned 6 deg, looked 69 deg at who did it |
| a walk grazing his right shoulder | brush | 2.0 s | the same, mirrored |
| a walk square into him (1.4 m/s) | stagger | 1.7 s | 1 step, on his feet |
| a walk into his side | stagger | 2.8 s | 2 steps |
| a slower push into his right side | stagger | 2.4 s | 2 steps |
| a push from in front and to his left (1.1 m/s) | stagger | 7.0 s | **FAIL: went down after 3 steps** (the body's own 3-step rule), then got up |
| a jog into his back (2.6 m/s) | stagger | 2.7 s | 2 steps |
| a run into him (4.5 m/s) | fall | 4.3 s | down, up with his take by the way he lies |
| a sprint into his side (6.5 m/s) | fall | 4.9 s | **FAIL: a foot 5 cm under the floor for 0.05 s at the start of his get-up** |
| a run into his back | fall | 4.7 s | |
| a punch (80 N s) | stagger | 2.6 s | 2 steps |
| a knock-out (120 N s, knocked down) | fall | 5.0 s | |
| **the player walks into a person** | stagger | 5.2 s | the player slowed 1.01 -> 0.69 m/s. **FAIL: after two side steps the body settled in a wide straddle (feet 0.94 m apart), crouched, and the drawn foot was pushed 8.6 cm in one tick** |
| **the player runs into a person** (4.39 m/s) | fall | 6.7 s | the player slowed 4.39 -> 1.06 m/s and was staggered by his own hit take. **FAIL: a foot 8 cm under the floor for a moment at the start of the get-up** |

Every case also checks, on the DRAWN skeleton (an independent measure written in the test, not the solver's own
numbers): the joints within the study's table with Yasin's margin rule (a range exactly, a single figure +10 %), a
planted foot's slide per tick under 2 cm, the upper body's jump at the take-over under 6 cm, nothing under the floor,
and the walker his own again. Joints are judged while the ragdoll has him, after its first 0.4 s; the first 0.4 s, his
get-up take, and the hips while he stands on a planted foot are printed apart as INFO (section 3). The fifth FAIL line is
the same 1.1 m/s case's hips while falling (hip twist 66 deg over the 44 bar).

What the walk clips themselves measure (INFO, before any touch): hip extension 26.5 deg, the knee's plane 22 deg off the
hip, toes up 25 deg: the clips are over the study's hip line before anybody touches anybody.

## 6. Cost

**PC (cloud, 4 vCPU, headless).** One ragdoll's physics tick (its ground ray, its car boxes, the balancing body, its
bones): **0.061-0.078 ms** over ~1,900 ragdoll-ticks (runs differ). Three at once (the stress case: everybody near hit
hard at once): **0.12-0.17 ms a physics tick** in all. With nobody touched, the reactions' own timer in the game bench
(`bench_drive_cost.gd -- --activerag`, the new timer `crowd_react`): **0.003-0.005 ms a frame walking, 0.011-0.012
driving**; the brush/blend modifier (`react_mod`) 0.0001. The bench's whole frame with the switch on and off was within
its own run-to-run noise (walk 2.13-2.77 ms both ways, 2 runs each).

For scale: DReCon's published active ragdoll costs 0.34 ms a character a frame on a PC core; Jolt's motorised ragdoll
about 0.14-0.17 ms a ragdoll a step (section 2). This one is 0.06-0.08: a 13-part position-based body, not a Jolt ragdoll.

**The phone budget (estimated, not measured).** reports/GAME COST.md: the PC is about 6-7 times faster than the Redmi
on these frames. So one ragdoll ~0.4-0.55 ms a physics tick on the Redmi, at 60 ticks a second and 30 fps two ticks a
frame: **~0.8-1.1 ms a frame per ragdoll while it runs (2-3 s a stagger, 4-6 s a fall)**; three at once ~2.5-3.3 ms,
against a 33 ms frame where the Redmi walks at ~18-19 ms. The brush, the common case, costs nothing measurable.
My recommendation: keep RAG_MAX 3 on the PC and try 2 on the Redmi if the first phone run shows the frame going over
(a fourth touch then gets a strong brush, not a fall). Measure before deciding: `crowd_react` is in the rig's cost lines.

## 7. Pictures

`map_dc/coronado/city_kit/review/ragdoll/` (one sheet per case, 24 frames each at 960x540, a frame every 0.25 s,
from the person's right): `brush_walk_graze`, `brush_walk_graze_right`, `bump_walk_front`, `bump_walk_side`,
`bump_slow_side_right`, `bump_slow_front_left`, `bump_jog_back`, `punch`, `hard_run_front`, `hard_run_back`,
`hard_sprint_side`, `knockout`, `player_walks_into`, `player_runs_into`.
Made with software Vulkan (lavapipe) in a window, a bare floor, no city, the test's own light. **The window run's timing
differs from the headless one, so two of its cases picked other people than the headless test**: in it the
"player_runs_into" sheet is a brush (he reached the person slowly), and its 3 FAIL lines differ from the headless run's.
Looked at by me: brush (an older woman walks on, head turned), the walk-in stagger (a woman on the phone leans back,
steps, walks on; her carried case is hidden while the ragdoll has her), the run-in fall (down on his back, lies, sits up,
stands, walks). Not looked at frame by frame: the rest. **These are not a substitute for Yasin's eyes on the PC.**

## 8. How to try it

    bash native/build.sh                     # (his PC: the module)
    rig / game with --activerag              # the switch; without it, all as before
    godot --headless --fixed-fps 60 --path . -s res://tests/people/test_ragdoll.gd [-- --only=NAME] [--trace]
    xvfb-run ... -s res://tests/people/test_ragdoll.gd -- --shots=DIR         # the frames, in a window

## 9. What this cannot see, and what is left

- **Not run on a phone, not in the real city, not in the game's own build.** The PC is about 6-7 times faster than the
  Redmi on these frames (reports/GAME COST.md).
- **Not seen moving at full speed:** the frames are a sample every 0.25 s from one side, in software rendering.
  Whether it "looks great" is Yasin's eyes.
- The old figure's balancing body (`CityPed`, used with the switch off and for people without a new body) still works in
  world coordinates and has the precision fault of section 1.2. Not changed here (it is the old path); worth fixing
  the same way (a local frame) on Yasin's word.
- Cars: a moving car within arm's length hands the person to his ragdoll (the boxes push it, as before); the "hurt,
  stays down for a medic" and CPR paths of the old figure are not joined to the new one (he lies 6 s after a car faster
  than 8 m/s, then gets up). Thrown cyclists still use the old path.
- The brush's "word" uses the street's existing "complain" bark; no new lines were recorded.
- The fight's last blow goes through the same grading (80 N s: a stagger).
- At most 3 ragdolls at once (`RAG_MAX`); a fourth touch gets a strong brush instead.
- **Left to do (the 5 FAIL lines):** (1) the balancing body's own stepping knows no hip limit: it can end a side
  stagger in a wide straddle and crouch, and one push of 1.1 m/s from the front-left went down after its 3 steps (Yasin's
  own rule of 20 Nov: "try to balance for 3 steps as hard as they can then fall"). The fix is in `ped_body.cpp`'s step
  targets (keep a step inside the hips' reach and limits), gated so the old figures are unchanged. (2) A get-up can dip
  a foot 5-8 cm into the floor for about 0.05 s at its start; the take's own ankles were measured and are not the cause;
  not found yet.
- Numbers that are mine, not the study's: every threshold of section 4, the brush's springs (1.6 Hz, damping 0.75, at
  most 9 degrees of lean and 17 of turn), the look (92 degrees a second, at most 69, held 1.3 s), RAG_MAX 3, the hand-
  back times, the pelvis correction (3 degrees a tick, 25 at most), the hips' 0.4 s easing at the take-over, the ankle
  held 4 degrees inside.
