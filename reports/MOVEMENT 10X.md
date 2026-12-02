# Making the player's movement cheaper (2 Dec 2026)

Yasin: "is there a way to make our traversal system MUCH MUCH CHEAPER? im talking about 10 times or more. while traffic
costs .40 ms, traversal cant take as mcuh as it does now", then "traversal okay, plan the work from start to finish then
present after all the savings are done and movement is as close to what it is as possible".

Branch claude/perf-2x. The code change is commit ce13e9a55. The phone runs used the same commit, built here: the
Android library by `native/build.sh android`, the rig by `phone_rig.sh export` and `install`. The baked city is the
one already in this worktree, the same one the "before" runs used.

## The result in one line

When he stands still, the movement now costs about half what it did on the phone (3.7 to 1.9 ms a frame). When he
walks, nothing changed that the phone can measure (3.7 ms before, 4.1 ms after, on a warmer phone). This is not
10 times, and it is not near traffic's 0.43 ms. The movement itself is unchanged: on the PC course every bone was in the
same place on every step, 0.00 cm apart.

## On the phone (Redmi, the player alone, 150 s, ms a frame)

| | standing before | standing after | walking before | walking after |
|---|---|---|---|---|
| body and its probes (trav_body) | 1.008 | 0.676 | 1.510 | 1.789 |
| - ground under him (tb_ground) | 0.379 | 0.496 | 0.236 | 0.285 |
| - stairs (tb_stairs) | 0.182 | 0.034 | 0.431 | 0.510 |
| - narrow passage (tb_narrow) | 0.246 | 0.047 | 0.203 | 0.239 |
| - squeeze (tb_squeeze) | 0.140 | 0.027 | 0.119 | 0.137 |
| feet, hands and other skeleton add-ons (trav_mods) | 1.972 | 0.452 | 1.249 | 1.186 |
| climb and vault search (trav_traverse) | 0.081 | 0.043 | 0.450 | 0.475 |
| animation driver (trav_char) | 0.273 | 0.323 | 0.226 | 0.260 |
| player physics (player_phys) | 0.273 | 0.310 | 0.226 | 0.256 |
| hold, interact, car | 0.063 | 0.075 | 0.074 | 0.087 |
| **the movement in all** | **3.67** | **1.88** | **3.74** | **4.05** |
| traffic, for comparison | 0.445 | 0.430 | 0.427 | 0.447 |
| battery temperature (C) | 21.5 to 24.4 | 23.7 to 25.5 | 24.4 to 26.6 | 25.5 to 27.7 |

The "after" runs came later on a warmer phone. Parts I did not touch (player physics, breakables, the animation driver
when he stands) took 10 to 20 % longer in them, so a few percent either way means nothing. The standing frame's
median was 22.7 ms after against 17.4 ms before. The movement cannot cause that, because it fell by 1.8 ms. It is the
phone changing its own speed (CROWD BASELINE.md, section 3). Not checked: the standing run again on a cool phone.

Files: `map_dc/coronado/city_kit/review/phone/x10_before_stand.txt`, `x10_before_walk.txt`, `x10_after_stand.txt`,
`x10_after_walk.txt`. Both walk runs went 193 m. No errors in any run. The rig's stream-health line says FAIL on all
four ("no drive in the file"): these are on-foot runs with no drive, and the before runs say the same.

## What was changed (commit ce13e9a55)

1. **Clip timing read once.** On stairs, the animation driver loaded each clip's file 2 to 4 times a step just to read
   one number. Now it reads the number once and keeps it. On the PC stairs course that is the animation driver's cost
   cut to a tenth. The city walk has no stairs, so the phone does not show it.
2. **The climb search reads the body's values directly**, not by name. These are the same values.
3. **One ground ray per foot was cast twice** on the same step, the same query both times. It is now cast once.
4. **When he stands still**, the stairs, narrow-passage and squeeze checks, the check for rising ground and his feet's
   ground rays look again every 6th step (0.1 s), not every step. "Still" means:
   - no stick, no speed, on the ground, off the stairs;
   - nothing narrow, no crouch or jump asked;
   - within 1 mm of where the last full look was taken.

   Anything changing makes him look again on that very step. The ground under him is still probed every step,
   because the study says so: "Find the ground with your own downward probe every tick and do not trust `is_on_floor`
   or `is_on_wall`." The 6 steps and the 1 mm are my numbers, not the study's. Only the game's player uses this: the
   lab and the crowd keep the old way.

The proof: `tests/game/bench_player_cost.gd` (new) walks the player over a short course:
- a pavement;
- six stairs up and six down;
- a 10 degree ramp;
- a wall beside him.

It stands, walks, turns, runs and stops, with the same input every run, and tapes every bone on every step. The
taped course had 3,304 steps. Against the code before, it came out 0.00 cm apart for every bone, every step, every
phase.

## Why walking did not get cheaper, and what would

Walking on the phone is about 4 ms. Almost all of it is work the study asks for on every step, at 60 steps a second:
- the ground probe;
- the stairs check ahead;
- the feet's ground rays and their fitting;
- the narrow and squeeze checks;
- the climb search;
- the collision move.

I found no other work that was repeated or wasted. What is left would change how he moves, or go against the study.
These are your calls:

| idea | about what it saves (phone, walking) | what it costs |
|---|---|---|
| Step his body once per drawn frame (30 a second), not 60 | about half of everything: roughly 2 ms | against the study: "Stay at 60." Movement changes a little everywhere |
| Stairs, narrow and squeeze checks every 2nd step on flat ground (the crowd already does this) | about 0.4 ms | he finds stairs one step (1/60 s) later; a small change near stairs |
| Ground probe every 6th step when he stands still | about 0.4 ms standing | against the study's "every tick" sentence above |

Even all three together leave him near 1.5 ms walking. That is about 2.5 times cheaper, not 10. Getting to 0.4 ms
would need a simpler player: fewer probes and no foot fitting. He would then move visibly differently.

## Not checked

- The lab's own checks (parity, stage tests, the audit) on the native build. The lab keeps the old standing behaviour.
  The other three changes give the same numbers, as the PC tape shows, but the lab tests were not run.
- Standing still while something moves into him (a car, a falling breakable). Between looks his checks keep what they
  last found, for at most 0.1 s. The ground is still probed every step.
- The target phone class (Snapdragon 685). These runs are on the Redmi.
- No picture or film. The PC tape says the bones are where they were, to the hundredth of a centimetre.
