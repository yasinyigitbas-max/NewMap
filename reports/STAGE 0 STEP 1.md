# Stage 0, step 1: the way to measure is proven

3 Dec 2026. For Yasin. Step 1 of stage 0 in `reports/FOUNDATION PLAN.md`: before any budget is measured, show that the
Redmi can be made to give a steady answer.

**The answer: yes.** With the picture drawn 14 times or more in each frame, the Redmi gives the same time for one
drawing to within 3 %, and the same time for a fixed piece of processor work to within 1.5 %, over three runs.

## What was run

- The test app `tools/probe685`: a project of its own, nothing of the game in it (the built package holds no file with
  a game name). Built with the game's own engine (4.7.2, build `coronado_all7`, the debug template).
- The scene: a street of boxes made in code. 100,322 triangles in 111 draws, one colour read a pixel, one sun, no
  shadows, no smoothing, drawn at 1230 x 540 and scaled up plainly to the 2460 x 1080 screen.
- Phone: the Redmi (22041216UG, Dimensity 8100), Android 13, battery 100 %, 25 to 27 C, screen at 60 frames a second.
- Three launches of the same eight segments, 3 s measured each (`OUT/redmi_2.txt`, `redmi_3.txt`, `redmi_4.txt`).
  `redmi_1.txt` is the first try with other segments; its numbers agree.

## The numbers

| Copies drawn each frame | Helper threads | Graphics time of ONE copy, ms (three runs) | Frames a second | Fixed processor work, ms (three runs) |
|---|---|---|---|---|
| 1 | 0 | 4.298, 4.299, 4.298 | 60 | 8.02, 7.99, 7.84 |
| 1 | 1 | 4.326, 4.310, 4.305 | 60 | 5.67, 5.51, 5.69 |
| 1 | 2 | 4.317, 4.318, 4.317 | 60 | 5.66, **1.02**, 5.68 |
| 1 | 3 | 4.316, 4.317, 4.308 | 60 | 1.16, 3.97, 2.23 |
| 14 | 1 | 1.177, 1.199, 1.190 | 55 | 1.002, 1.001, 0.997 |
| 18 | 1 | 1.201, 1.169, 1.202 | 43 | 0.993, 0.996, 0.995 |
| 24 | 1 | 1.190, 1.191, 1.204 | 33 | 0.989, 0.998, 0.987 |
| 14 again | 1 | 1.187, 1.183, 1.175 | 55 | 0.999, 0.999, 0.999 |

- Under load (the last four rows, 12 readings): one copy costs 1.169 to 1.204 ms, mean **1.19 ms**; the fixed work
  costs 0.987 to 1.002 ms.
- The draw thread's own time, under load: 0.18 to 0.26 ms for one copy of 111 draws.

## What it shows

1. **A light scene alone cannot be timed on the Redmi.** Drawn once, the same picture costs 4.30 ms: 3.6 times more
   than under load. The phone lowers its graphics clock as far as 60 frames a second allows.
2. **14 copies is the top clock.** One copy costs the same at 14, 18 and 24 copies. The clock itself cannot be read on
   this phone (permission denied), so this flat line is the proof.
3. **The processor does the same thing, and worse.** The same fixed work took 8.0 ms in a light frame and 1.00 ms
   under load: 8 times. At 60 frames a second the phone runs a light main thread on a slow core at a low clock.
4. **Helper threads alone do not cure it.** With 2 or 3 helpers and a light picture, the fixed work jumped between
   1.0 and 5.7 ms from run to run. Under the graphics load it is steady with one helper.

## The method from here on

- **Every measurement is taken under the graphics load:** 14 copies or more, so the phone cannot make its 60.
- **Graphics:** read the time of one copy. The mark for a 685 is 13 ms divided by 14, about **0.93 ms**; with a ratio
  of 10 it is 1.30 ms.
- **Processor:** time the system in the same loaded run, then multiply by 2.7.
- **Error:** about 3 % for graphics and 1.5 % for the processor. A difference smaller than that means nothing.
- The plan's sentence "if the Redmi holds 60 with 14 copies" is wrong and is dropped: drawing 14 times also loads the
  draw thread 14 times, and a 685's processor is only 2.7 times slower. The time of one copy is the measure.

## A first look at the budget (one scene, not a result)

This scene is about the plan's triangle and draw budget with none of its other costs. One copy costs 1.19 ms. On a 685
that is 11.9 ms if the ratio is 10, and 16.7 ms if it is 14, against 13 ms allowed for everything. Step 2 has to find
which part costs what (triangles, pixels, the scale-up) before any budget is changed.

The copy that is also scaled up and shown on the screen costs 1.42 to 1.53 ms: 0.23 to 0.34 ms more than a plain copy.

## What was not checked

- A release build. This is the engine's debug template, and the fixed work is script code.
- Whether a Mali chip under this load behaves like an Adreno 610. The ratio of 10 to 14 is from public scores.
- Heat over minutes: each run is about 35 s.
- Anything of the game's own systems.
- On which core the main thread runs under load. The time is the lowest seen anywhere and the big cores read 2850 MHz,
  their top.
