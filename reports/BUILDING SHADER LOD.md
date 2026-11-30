# Building shader LOD (30 Nov 2026, branch `claude/beautiful-tesla-1luq60`, from `claude/perf-2x` 453887ad)

Yasin: buildings cheaper to draw beyond ~25 m, "make sure the art is as good as possible". Not merged.
**Nothing here was measured on a phone.** The pictures are from the cloud (software GPU). That means no sun shadows,
no sky reflection, and buildings drawn darker than on the phone.

## In short
1. **The census's "cheap buildings" state never worked since 28 Nov, on either phone.** Its shader failed with
   "Unknown character '#'", so it was not an Adreno problem. The `#define` was in the right place. The fault was the
   variant maker (`CityStream::shader_variant()`): it put the rt folder in front of every `#include`, so rt_bldg's
   include of `res://.../rt_city_light` became `res://.../rt/res://...`. The include failed and the raw code reached
   the tokenizer. Fixed (only relative includes get the folder). `CK_TIERS` on buildings had the same fault.
   Test: `tests/city_kit/test_shader_variants.gd`, VARIANTS PASS. **The Android library needs a rebuild on the PC.**
2. **The far path (`rt_bldg`).** Beyond 32 m a building pixel skips the normal map (an anisotropic read; the normal
   is then flat) and the grime's two reads (the film and the rain streaks). It uses their averages instead. From 24 to
   32 m every layer fades to its average: no line, no dither. Everything else stays exactly as it was: the albedo,
   the ORM (glass, AO, roughness), each building's tint and wear level, the foot line, the lit windows and their
   glow, the signs, and the city light.
3. **Switch:** the global shader value `ck_bldg_lod` (0 = off: every pixel as before; 1 = on). The band is
   `ck_bldg_lod_m` (24, 32). On the phone: `--bldglod=0|1` and `--bldglodm=24,32`, no rebuild needed. The value shows
   on the `RIG start` line. **Default OFF in `project.godot` until Yasin has seen the samples. My advice: ON.**
4. **Pictures:** I cannot see a difference by day, at golden hour or at night, at 3x zoom either. The measured
   difference on facades beyond 25 m is about 2 steps of 255 on average, with no pattern and about 1 % darker at most.
   Night is nearly identical.

## What it saves (counted from the code; the phones measure it)
Texture reads per building pixel, near tier (the kit materials have normal, ORM and emission):

| Pixel | Before | After |
|---|---|---|
| under 24 m, day | albedo (aniso), ORM, grime, grime, normal (aniso), + detail under 12 m = 5-6 | the same |
| beyond 32 m, day | 5 (2 of them anisotropic) | **2**: albedo (aniso), ORM |
| beyond 32 m, night | 6 (+ emission) | **3** |
| mid tier (60-220 m, no normal / ORM) | albedo + 2 grime | **albedo only** |
| city light (unchanged, both) | +2 reads; +5 more beyond 35 m on faces towards the sun | the same |

- Arithmetic: about 20 operations fewer beyond 32 m (the grime and streak coordinates and smoothstep). About 10 more
  under 24 m (the distance weight; the distance itself was already worked out for the detail layer). The normal-map
  transform still runs with a flat normal.
- Estimate: the 19 Nov census measured the whole building shader at 3.8 ms of 41 in the apartments (Redmi, 1.5x). This
  cuts roughly 3 of its 5 reads on the far pixels: **guess 1-1.5 ms at 1.5x, ~0.3-0.5 ms at the phone's 0.67.**
  A modest win, not a big one.
- **Not cut, on purpose:** the ORM read. It carries the glass that reflects the sky by day and the shade in recesses,
  and both still show at 40 m. Cutting it would need the glass in an RGBA copy of the near atlas, made by the bake
  (about +5 MB of video memory). That is a possible next step, not done. The city light's far-shadow march (5 reads
  beyond 35 m) is now the largest read cost on far walls. It was left as it is (Yasin: keep the city light).

## Pictures (`map_dc/coronado/city_kit/review/bldg_lod/`)
The four zone views of `look_shots.gd` (centre, apartments, gritty, waterfront), each at day, golden hour and night.
Rendered at the phone's picture: 2340 x 1080 at render scale 0.67, camera 56 degrees (on foot; it shows more than the
rig's 74). Each view has facades from ~8 m to 150 m.
- `sheet_<view>_<time>.jpg`: before | after | difference x8 (black = the same). Clouds, leaves and the flickering signs
  move between the two runs: their differences are not the change.
- `zoom_apartments_45m_*`: the brick block across the junction (~45 m) at 3x. `zoom_apartments_band_*`: the left
  building where it passes through the band (24-32 m). `zoom_apartments_12m_*`: a near wall (no change expected).
- `stats.txt`: per picture, the mean and largest difference and the share of pixels over 2 / 4 / 8 steps.
- I tried separate shots at exactly 10 / 25 / 40 / 80 m from one facade (`look_shots.gd --dists`), but the facade my
  probe found was not a building. The street views above cover those distances in one picture instead. `--dists`
  works for a facade the rig can hit within 100 m (its collision range), or with the distance given as a 5th view field.

## What to run on the phones (PC session, "Latest game build")
Rebuild the Android library first (`bash native/build.sh android`), then export and install. Then:
```bash
bash tools/city/rig/phone_rig.sh run lod_census --plan=census --census=day --scale=1.5
```
```bash
bash tools/city/rig/phone_rig.sh run lod_census_night --plan=census --census=night --scale=1.5
```
Read the `bldg_lod_on` / `bldg_lod_off` rows against the baseline. The `cheap_bldg_all` row now really is the full
shader's cost. Check there is no `SHADER ERROR` line. Then the autoplay twice, one change only:
```bash
bash tools/city/rig/phone_rig.sh run lod_off --bldglod=0
```
```bash
bash tools/city/rig/phone_rig.sh run lod_on --bldglod=1
```
Pictures on the phone (the real look, with shadows and reflection):
```bash
bash tools/city/rig/phone_rig.sh shots lod_pics0 --shots=user://lod --presets=day,golden,night --bldglod=0
```
```bash
bash tools/city/rig/phone_rig.sh shots lod_pics1 --shots=user://lod --presets=day,golden,night --bldglod=1
```
Then `python3 -I tools/city/look/compare_pairs.py <shots folder> <out folder>`.

## What this cannot see / was not checked
- No phone: no GPU numbers, no phone pictures. The cloud has no sun shadows, no sky reflection
  (`--reflect=0`) and draws buildings darker. Normal-map relief under a low sun with real shadows is where a difference
  would show first. Look at the golden-hour phone pictures before switching it on.
- Every kit building uses the same grime texture (`props_grime.png`); the averages are measured from it. A material
  with another grime texture needs its own `grime_far_*` values.
- The game repo (coronado-source) needs the two globals in its `project.godot` at integration. Without them the
  shader prints a warning and reads 0, which is off.
- Lock test, validator: not run. No piece, layout or bake changed; only the shader, the rig, the look tools and
  the native streamer.
