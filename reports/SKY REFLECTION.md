# Sky reflection only where it shows (30 Nov 2026, branch `claude/inspiring-einstein-qgwsgn`, from `claude/perf-2x`)

Task (from the perf-2x session, Yasin: "make sure the art is as good as possible"): the sky reflection costs nothing
where it cannot be seen; glass, car paint, water and wet ground keep it. Every change switchable, samples before roll-out.

## In short
- **The switch: `--skylite=1`** (rig and game; `CityStream.sky_lite`, C++). **Off by default** until the phones have
  measured it (see "What to run on the phones").
- With it, the city's lit shaders (buildings near / mid / far, props, plants, ground, far ground, the kit's wear decals)
  **do not read the engine's sky reflection map** (`render_mode ambient_light_disabled` under the define `CK_SKY_LITE`,
  made at run time like `CK_TIERS`). They add the same light themselves (`shaders/rt/rt_sky_lite.gdshaderinc`):
  - the ambient light: exactly the engine's (its plain colour x energy x AO x albedo x (1 - metal));
  - the sky's sheen on rough texels: the engine's own formulas (Fresnel fit, horizon, specular occlusion), the blurred
    sky from three colours `look.gd` works out per hour (up / level / down, clouds and sun included): **no texture read**;
  - on glass and polished metal (roughness under 0.4): **one read** of a 32 x 32 soft sky (`tools/city/look/sky_soft.gdshader`,
    drawn once per time-of-day change), so clouds and the sun's glow stay in the windows.
- **Unchanged (keep the engine's reflection):** cars (traffic and the player's car paint), people, walk-in rooms, the sea
  (it already used the look's own map), the wet ground in rain (puddles: engine map + look map, as before).
- `--skysheen=0` (with `--skylite=1`): the ambient only, no sheen, no read: what the sheen itself costs.

## How close it is to the engine's look (measured in the cloud)
Calibration (`tools/city/look/sky_lite_calib.gd`, pictures `map_dc/coronado/city_kit/review/sky_lite/calib/`: top engine,
middle lite, bottom no reflection at all): balls of roughness 0.05-0.9, grey / dark / metal, linear light, no sun, no fog.
Lite minus engine, mean over each ball, % of the engine's light:

| | day | golden | night | overcast |
|---|---|---|---|---|
| grey (a wall) | -0.6 .. +0.9 | -0.9 .. +1.0 | 0.0 .. +0.1 | -0.4 .. -0.2 |
| dark (asphalt-like) | -1.8 .. +5.6 | -2.6 .. +5.1 | +0.1 .. +1.7 | -2.3 .. -1.3 |
| metal | -2.2 .. +9.1 | -3.3 .. +7.2 | 0.0 .. +10.4 | -4.2 .. -1.9 |

How much of the light the reflection is at all (day): walls 14-28 %, dark surfaces 71-86 %, metal 100 %; at night
1-26 % on non-metal. A long wall seen along a street (grazing angles): lite within 1 % of the engine at every hour
(roughness 0.6 and 0.9); a real baked building material on it: +5.5 %. The hardest case, a near-black ground seen far
down a street, comes out between +15 % (day, roughness 0.6) and -9 % (overcast): the blurred sky near the horizon is
only approximated. Night metal up to +10 % is on near-black values. Full table: `review/sky_lite/calib/calib_table.txt`.
The sun's glow is added by its direction (a street facing away from the sun gets none of it), the moon's averaged.

PICTURES_PLACEHOLDER

## What it saves (estimate; nothing measured on a phone)
- The 19 Nov census measured the whole engine reflection at **2-5 ms of GPU a frame at 1.5 x the screen** (apartments
  5.1, gritty 3.2, Redmi); at the game's own size (0.67 render scale + SGSR, about a fifth of those pixels) that is
  roughly **0.4-1 ms** on the Redmi.
- Texture reads: before, **1 filtered read of the radiance map on every lit pixel**. After, on the city's surfaces, a
  read only on texels under roughness 0.4: ~10 % of building texels (glass, from the kit's ORM maps: bld 9.7 %, city
  14.8 %), ~1/3 of prop texels, none on ground, plants or the far world. At street level that is **about 0.05-0.1 reads
  per lit pixel instead of 1** (~90-95 % fewer), and the read left is one bilinear tap of a 4 KB texture that stays
  in cache, not a trilinear read of the radiance map.
- What is kept: ~30 steps of arithmetic per lit pixel (the engine spent ~45 around its read). So the saving is most
  of the census number, not all of it: the census state `sky_sheen_off` measures what the arithmetic costs.

## What to run on the phones (PC session, "Latest game build"; one phone at a time)
Needs a new export (C++, shaders and rig changed): `bash tools/city/rig/phone_rig.sh bake` (only if the bake is old),
`export`, `install`. Then:
```
bash tools/city/rig/phone_rig.sh run skylite_census0 --plan=census --census=day --scale=1.5 --skylite=0
bash tools/city/rig/phone_rig.sh run skylite_census1 --plan=census --census=day --scale=1.5 --skylite=1
bash tools/city/rig/phone_rig.sh run skylite_auto0 --autoplay --nocap --skylite=0
bash tools/city/rig/phone_rig.sh run skylite_auto1 --autoplay --nocap --skylite=1
```
Read in the census lines:
- run with `--skylite=0`: **`sky_lite_on`** = what the switch saves, measured inside one run (the whole city's shaders
  swapped for 2 s + 2 s settle); `sky_reflection_off` = the engine's whole reflection (as on 19 Nov).
- run with `--skylite=1`: `sky_lite_off` = what going back costs; **`sky_sheen_off`** = what the lite sheen and the
  soft-sky read cost; `sky_reflection_off` = what is left in cars, people and rooms.
- check the `RIG start` line says `skylite=1 lite_materials=` (about 50) in the =1 runs.
- the autoplay pair: GPU ms walking / driving and frames over 33 ms, as in `reports/PERF 2X.md`.
Then look at the phone pictures (`phone_rig.sh shots NAME --skylite=1` and `--skylite=0`) before turning it on.

## Switches
| Switch | What | Default |
|---|---|---|
| `--skylite=0/1` (rig, also in the game's measuring runs) | the city shaders' CK_SKY_LITE | 0 (off) |
| `--skysheen=0/1` | global `ck_sky_lite`: the sheen and soft-sky read on / off (ambient stays) | 1 |
| `look.gd lite_gain` | the sheen x this | 1.0 |
| census `sky_lite_flip`, `sky_sheen_off` | see above | |

## What was not checked
- **No phone.** No GPU time, no picture from a phone. Everything above is cloud measurement or estimate.
- The cloud's **Mobile renderer on lavapipe draws rt_bldg dark** in any variant without the engine's reflection
  (`--reflect=0` as well as `--skylite=1`: buildings 100 against 154): the known lavapipe fault (coronado-city-kit skill:
  "bldg_wear 40 % too dark"). In Forward+ on the same driver engine, lite and no-reflection are all bright and lite =
  engine within 0.2 % on buildings; the city pictures are Forward+. **If the phone shows darker buildings with
  `--skylite=1`, that is this, on a real GPU: do not turn it on.**
- No sun shadows in the pictures (lavapipe: NOSHADOW=1); no city light maps (`city_light.sh` not run here).
- The cut-out plants render black in the cloud's Mobile renderer with the engine's reflection (a lavapipe fault, also
  known): plant pictures are Forward+.
- Normal maps do not tilt the lite sheen (the geometric normal is used); tested on a building: no measurable change.
- Rooms, people, the cars' own shaders: not touched, not measured.
- The game's default is not changed. `--skylite=1` must be given.
