# Clothes of many colours (30 Nov)

Yasin: "Make sure the npcs other than who need to wear uniforms have color variations in their clothes to avoid being
repetitive".

## What it does
- 47 Meshy bodies walk the whole island, so the same white T-shirt and blue jeans came by again and again. Now 3 people
  in 4 whose body is not a uniform wear that body's **top and bottoms re-dyed in their own colours**; the 4th wears the
  body as made. The picture's own light, folds and seams stay (the dye takes the person's colour times the texel's
  brightness against the garment's mean, the old figures' way in `rb_person.gdshader`).
- **Never re-dyed (uniforms and costumes):** police (both), shop clerks (both), construction worker, nurse, paramedic,
  firefighter, courier, cook, waitress, bartender, mechanic, street sweeper, security guard, lifeguard, navy sailor,
  taxi driver, the mime, the hobo, the beggar.
- **Kept for who they are:** biker, punk, street sex worker (whole outfit); the hipster's plaid shirt and the tourist's
  flowered shirt (a print: only their trousers / shorts change); the femme fatale's tights (only her dress changes); the
  businessman's white shirt and tie (only his trousers change).
- **Office people** (businessman, businesswoman) take only the suits' colours (navy, charcoal, grey, brown, black,
  beige, bottle green, burgundy); everybody else the 24 casual tops and 16 bottoms the old figures used.
- **The same person in the same colours on every tier:** full body (near), middle figure (to ~27 m), far card and the
  old far figure. His colours come from his look (the same bits the far figures always used).
- **Switch:** off unless the crowd meta `clothes_dye` is set; rig: `--clothesdye` (also as a user arg). Off = every body
  as made, as before.

## Pictures (`reports/crowd_behaviour/`)
- `clothes_lineup.png`: 10 bodies as made and in four people's colours (front view, the dye worked out in Python the way
  the shaders do it). The nurse stays as she is.
- `clothes_street.png`, `clothes_middle_far.png`: the same moment in the game's renderer with the switch off (top) and
  on (bottom): full bodies, middle figures and far cards. Uniforms (the orange-vested sweepers, the bartender) unchanged.
- `clothes_sheet.png`: every body's picture with what was found as its top (green) and bottoms (blue).

## How it is made
- `tools/people/make_clothes_masks.py` finds in each body's picture which texels are the top and which the bottoms
  (where each texel sits on the T-posed body + its colour against the chest's, the hips', the skin's and the hair's),
  writes `characters/meshy_clothes/<id>_clothes.png` and `clothes.json` (uniform, kept, formal, the garments' light).
- Far cards: `make_people_imp.gd -- --mask` renders the same cards from the masks: `characters/meshy_imp/imp_mask.png`
  (`imp_albedo.png` untouched).
- Old far figures: each corner of `characters/meshy_far/far_poses.bin` carries its share of top and bottoms (the 4th value
  of its colour). A full rebuild of that table moved the poses by up to 0.4 m (the clip library changed since it was
  made), so only that value was grafted into the committed table (`tools/people/graft_far_clothes.py`): poses and
  colours byte-identical.
- C++: `native/src/city_crowd_dye.cpp` (codes, tables, the full body's dye material); `mid_person.gdshader`,
  `imp_person.gdshader`, `rb_person.gdshader` do the dye.

## Cost
- Off: no change (code 0 everywhere; the shaders skip the dye on a flat per-person flag).
- On: per drawn person one small integer worked out on the CPU; the middle figures and the cards read one more texture
  where a person is dyed. Memory: the middle tier's mask array 24 x 128 x 128 x 2 bytes (~1 MB with mips), the cards'
  mask 320 x 13824 compressed without alpha (~2.2 MB on the phone), a full body's mask 256 x 256 when it is shown.

## Checks
- `tests/people/clothes_shots.gd` (needs a renderer): RESULT PASS. 54 walkers round a busy pavement: 28 in a uniform body,
  none of them dyed; 19 of the other 26 re-dyed (~3 in 4), 19 different colour pairs.
- `test_crowd_tiers`, `test_crowd_game`: RESULT PASS with the switch off, on, and on with `--localpeds`.
  `test_trav_people`: PASS with `--localpeds --clothesdye`; off: the same 3 failures as before this work.
  `test_rounds`: PASS (26 of 26).
- The player: `bench_drive_cost.gd -- --nopeople --traffic=0 --hash` 129 of 129 lines identical to the library before the
  crowd work (both crash at exit in that bench, the old one too).

## Not checked
- The phones (the mask array is made at load from 24 small pictures: its time on the Redmi is not measured; the cards'
  mask import as ETC2 on the phone not seen).
- In the real city with the real light (cloud pictures: plain light over an invisible floor).
- Masks are found by a rule: a few garments are only partly found (the skater's shorts, the gang woman's crop top are
  left as made); belts, bags, logos and prints keep their own colours. Say which body looks wrong and I fix that one.
