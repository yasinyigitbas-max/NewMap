# Swimming and footprints study

30 Nov 2026. Fills the gap in the human-movement study: swimming and footprints. For two adult heroes
(man 1.81 m, woman 1.69 m), Godot 4.7, phone first (Mobile renderer).

Rule used: every number below comes from a page that was actually fetched; its URL is next to it. Short exact
phrases are in quotes. "Derived" means simple arithmetic on a sourced number (shown). Anything that was only seen
in a search snippet, or not found at all, is in "Not found / unverified" at the end, not in the body.

---

## Part A - Swimming

### A1. Surface speeds (front crawl)

Non-competitive adult swimmers, 25 m front crawl, timed between 10 m and 20 m (so no push-off), breathing every
cycle. Mazzola et al. 2009, "Cinemática do Nado Crawl de Nadadores Não-Competitivos", Table 2,
https://portalrevistas.ucb.br/index.php/rbcm/article/download/910/917/3793

| Group (mean over 3 intensities) | Speed VN (m/s) | Stroke rate FB (Hz) | Stroke rate (cycles/min, derived x60) | Stroke length (m, derived VN/FB) |
|---|---|---|---|---|
| Women | 0.94 | 0.53 | 31.8 | 1.77 |
| Men | 1.08 | 0.55 | 33.0 | 1.96 |
| Swim ~1000 m, 2x a week | 0.85 | 0.53 | 31.8 | 1.60 |
| Swim ~3000 m, 3x a week | 1.17 | 0.56 | 33.6 | 2.09 |

- Groups: "women and men who swim, approximately, 3.000 m per session, three times weekly" and "1.000 m per session, two times weekly".
- Going faster: "Significant increase in VN ... with increase in FB and reduction in CBc" (speed up = higher stroke rate, shorter stroke).

Pace benchmarks, 30 minutes of continuous freestyle (Polar), https://polar.com/en/journal/what-is-a-good-swimming-pace

| Level | Quote | Speed (derived) |
|---|---|---|
| Beginner | "1,000m in 30 minutes (3:00/100m pace)" | 0.56 m/s |
| Average | "1,500m in 30 minutes (2:00/100m pace)" | 0.83 m/s |
| Strong | "2,000m in 30 minutes (1:30/100m pace)" | 1.11 m/s |
| Elite | "2,500m in 30 minutes (1:12/100m pace)" | 1.39 m/s |

Trained reference: French national-level swimmers at 400 m pace, 288 s (men) and 308 s (women) for 400 m, so about
1.39 and 1.30 m/s (derived). Schnitzler, Seifert, Chollet 2009, https://www.jssm.org/jssm-08-203.xml-Fulltext

Treading water = 0 m/s by definition (staying in place).

### A2. Stroke rate and distance per stroke

- Recreational crawl: about 32-34 cycles/min and 1.6-2.1 m per cycle (table above). A "stroke" in that paper is one
  full arm cycle (both arms).
- Trained crawl, 400 m bouts: "39.27 ± 1.22 vs. 41.47 ± 1.22 cycles/min" and "2.20 ± 0.07 vs. 2.10 ± 0.04 m/stroke";
  critical velocity "1.46 ± 0.05 m/s". Funai et al. 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6942486
- One elite (para-triathlon) swimmer, 10 x 25 m incremental crawl: 1.1 to 1.55 m/s, 27.5 to 61.3 cycles/min,
  1.51 to 2.44 m per cycle; at 800 m pace (1.41 m/s) his own rate was 50 cycles/min. Seifert et al. 2026,
  https://www.jssm.org/jssm-25-211.xml-Fulltext
- Crawl cycle definition: "one stroke with each arm forms a stroke cycle"; breathing "one breath every third arm
  recovery or every 1.5 cycles"; kick "Ideally, there are 6 kicks per cycle" (also 8, 4 or 2).
  https://en.wikipedia.org/wiki/Front_crawl
- Breaststroke: "Breaststroke is the slowest of the four official styles"; the fastest breaststrokers reach about
  1.70 m/s; "The gliding phase is usually the longest phase in one entire cycle". https://en.wikipedia.org/wiki/Breaststroke
  (No recreational breaststroke rate or stroke length was found on a fetched page - see the last list.)

### A3. Body position

- Crawl: starts "on the stomach with both arms stretched out to the front"; the body rolls about its long axis each
  arm stroke; face in the water, head turned to the side of the recovering arm to breathe. No roll angle given.
  https://en.wikipedia.org/wiki/Front_crawl
- Breaststroke: lies "on their chest and the torso does not rotate"; "The body is often at a steep angle to the
  forward movement"; the angle is largest when the legs are ready to kick and the arms are halfway through the
  insweep. Rule: "some part of the swimmer's head must break the surface of the water" each cycle; recreational
  swimmers often keep the head above water all the time. https://en.wikipedia.org/wiki/Breaststroke
- Treading (eggbeater): a "sitting position", back straight, knees bent, "the thighs are parallel to the surface of
  the water". https://en.wikipedia.org/wiki/Treading_water
- Head height while treading: "The height of the vertex of the head that could be sustained by the players ranged
  from 0.22 m to 0.42 m" (water polo players, novice to elite, eggbeater). Sanders,
  https://ojs.ub.uni-konstanz.de/cpa/article/view/3661
- Underwater glide angle (mannequin in a flume, not people): angles tested "-4, -2, 0, +2 and +4 degrees" at
  "0.00-2.55 m/sec". https://coachsci.sdsu.edu/swim/biomechs/pease.htm

### A4. Treading water

Four techniques tested on skilled water treaders, 210 s each, told to "keep their head above water".
van Duijn et al. 2021, https://pmc.ncbi.nlm.nih.gov/articles/PMC8417780/

| Technique | Legs and arms (Table 1) | VO2 (ml/kg/min) | Heart rate (bpm) |
|---|---|---|---|
| Running | "Vertical movements of hands and feet" | 29.02 | 140.39 |
| Flutter kick | "Feet flutter kicking and hands sculling" | 29.37 | 146.91 |
| Upright breaststroke | "Feet and hands sculling synchronously" | 23.47 | 129.41 |
| Eggbeater | "Feet sculling asynchronously, hands sculling" | 23.18 | 128.97 |

- Hands scull in all four. Eggbeater and breaststroke are the cheap ones (about 20% less oxygen, ~12-18 bpm lower).
- Eggbeater legs: "The left foot makes a clockwise motion while the right leg makes a counterclockwise motion";
  "The legs should never meet". Treading "expends less energy than traditional strokes", so swimmers use it to rest.
  https://en.wikipedia.org/wiki/Treading_water
- Foot speed drives height: "foot speed is the most important factor contributing to performance in the eggbeater
  kick". https://ojs.ub.uni-konstanz.de/cpa/article/view/3661
- Cycle rate in Hz: not found (see last list).

### A5. Entering and leaving water

Walking in water at chest depth (pool 120 cm, "immersed approximately at the xiphoid process level"), cadence set by
metronome (80/min on land, 50/min in water). Cadenas-Sanchez et al. 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4723164/

| | Speed (m/s) | Stride length (m) |
|---|---|---|
| Land, forward | 0.88 | 1.23 |
| Water (xiphoid), forward | 0.62 | 0.90 |
| Water (xiphoid), backward | 0.55 | 0.76 |

So at chest depth walking is about 70% of the land speed of the same test, with strides about 73% as long (derived).

Getting out at a pool edge (pool-edge push-up drill, "as if you are getting out of the pool"): hands on the edge
slightly wider than shoulder width, feet off the bottom, "Transferring your weight onto your hands and arms, push
your body up and out of the water", shoulders down, do not lock the elbows, breathe out on the push.
https://swimming.org/justswim/pool-edge-push-ups

The depth at which people switch from wading to swimming: not found.

### A6. Effort and fatigue (stamina model)

- 30-minute continuous freestyle is the Polar benchmark (table A1): an average swimmer holds 0.83 m/s for 30 min.
  https://polar.com/en/journal/what-is-a-good-swimming-pace
- Treading costs (A4) are lower than strokes per Wikipedia, and eggbeater/breaststroke treading is about 23 ml/kg/min
  vs 29 for flutter/running. https://pmc.ncbi.nlm.nih.gov/articles/PMC8417780/
- Faster = more stroke rate, shorter stroke (A1). No sourced "time to exhaustion at sprint pace" for recreational
  swimmers was found.

### A7. How open-world games do it

GTA V (gta.wiki, https://gta.wiki/w/Skills_in_GTA_V):
- Breath: "Unranked, a character can hold their breath roughly 15 seconds before taking damage." "Every 20% milestone
  grants 5 extra seconds" - so 15 s to 40 s at 100% (derived: 15 + 5 x 5). Damage, not instant death, when it runs out.
- Training: "Every minute spent swimming underwater the Lung Capacity skill will raise by 2%."
- Stamina: "How long the player can run, swim, or cycle at full speed before losing health due to overexertion";
  maxed = unlimited.
- GTA V has an oxygen bar; sharks in the ocean. https://www.grandtheftwiki.com/Swimming

GTA San Andreas (the most detailed GTA swim), https://www.grandtheftwiki.com/Swimming and https://www.grandtheftwiki.com/Diving:
- "holding the sprinting key or button allows the player to perform a faster front crawl" (slow swim is breaststroke).
- "The player can dive underwater by using the "fire" key"; underwater, sprint gives forward movement.
- Oxygen bar empties underwater, refills at the surface, then "the player's health will be reduced instead, leading
  to eventual drowning."
- Later GTAs: Vice City Stories drains a stamina bar while in water; GTA IV loses health "after a certain amount of
  time in the water"; Chinatown Wars lets you stay "as long as they please".

RDR2: no swimming page could be fetched (fandom returned 402, GameSpot 403). See the last list.

### A8. Animation clips

- Mixamo: mixamo.com search could not be fetched (403); no page listing Mixamo swim clip names was found. Unverified.
- Meshy animation library (we already use Meshy), biped, subcategory Swimming:
  ID 568 "Swim_Idle", ID 569 "Swim_Forward", ID 570 "swimming_to_edge". No treading-in-place, dive, climb-out or
  wading clip found in the list. https://docs.meshy.ai/en/api/animation-library (read in full, both parts)

---

## Part B - Footprints

### B1. Size and spacing

Footprint length vs height. Wiseman and De Groote 2021, "One size fits all? ...", 100 people, sand at walk, fast
walk and jog, Table 5, https://researchonline.ljmu.ac.uk/id/eprint/15998/1/One%20size%20fits%20all%20Stature%20estimation%20from%20footprints%20and%20the%20effect%20of%20substrate%20and%20speed%20on%20footprint%20creation.pdf

| Ratio (print length / height) | Value |
|---|---|
| Actual foot length | 0.148 |
| Firm sand: walk / fast walk / jog | 0.150 / 0.150 / 0.152 |
| Loose sand: walk / fast walk / jog | 0.151 / 0.147 / 0.150 |

- Mean print length walking: "MF = 257.807 mm" (firm), "ML = 258.662 mm" (loose).
- Derived for our heroes (x 0.150): man 1.81 m -> 0.27 m print; woman 1.69 m -> 0.25 m print.

Foot width vs length (115 students), https://pmc.ncbi.nlm.nih.gov/articles/PMC11455646/

| | Foot length (cm) | Foot breadth (cm) | Breadth / length (derived) |
|---|---|---|---|
| Men | 24.12 | 9.28 | 0.385 |
| Women | 22.10 | 8.67 | 0.392 |

- Derived for our heroes: man print about 0.27 x 0.10 m; woman about 0.25 x 0.10 m (0.098).

Walking spacing:
- Step length / height "about 0.4 (with a range from about 0.41 to 0.45)" (informal school-science source).
  https://www.scientificamerican.com/article/bring-science-home-estimating-height-walk/
  Derived: man 0.74-0.81 m, woman 0.69-0.76 m per step.
- Mean adult walking: step 79 cm (men) / 66 cm (women), stride 158 / 132 cm, cadence 117 steps/min,
  speed 1.54 / 1.31 m/s. https://ouhsc.edu/bserdac/dthompso/web/gait/KNMATICS/stride.htm
- Step = heel of one foot to heel of the other; stride = two steps (same foot to same foot).

Running spacing: six Kenyan runners, "Gait characteristic of six Kenyan runners at five running speeds",
https://jssm.org/tablejssm-07-499.xml/table004.xml - speeds 3.5 / 4.0 / 4.5 / 5.0 / 5.4 m/s with a column labelled
"stride frequency" of 2.92 / 3.02 / 3.09 / 3.19 / 3.26 Hz. Values near 3 Hz are a per-step rate, so step length =
speed / rate = 1.20 / 1.32 / 1.46 / 1.57 / 1.66 m (derived; the label is the table's, the reading is ours).

Left-right offset of prints (track width): not found.

### B2. Depth

Grant et al. 2024, "Human walking biomechanics on sand substrates of varying foot sinking depth", 21 adults, mean
height 1.73 m, barefoot, depth measured by ruler. https://pmc.ncbi.nlm.nih.gov/articles/PMC11574363/

| Sand | Heel depth (cm) | Big toe (hallux) depth (cm) |
|---|---|---|
| Wet building sand | 2.08 ± 0.85 | 3.43 ± 0.88 |
| Dry building sand | 2.68 ± 1.0 | 4.26 ± 1.37 |
| Play sand (loosest) | 4.09 ± 0.93 | 5.23 ± 1.24 |

- The toe end is deeper than the heel in every sand. People walked slower on the deeper-sinking sands.
- Wiseman's trackways were 44 mm deep sand at 6-8% and 10-12% water (B1 source).
- Mud and snow depth: not found.

### B3. How long prints last

Not found on any fetched page (see last list).

### B4. Rendering

Godot 4 Decal (https://docs.godotengine.org/en/latest/tutorials/3d/using_decals.html and
https://docs.godotengine.org/en/latest/classes/class_decal.html):
- Mobile: "only 8 decals can be applied on each individual Mesh resource"; more than 8 on one mesh makes them
  "flicker" as the camera moves. **This is per mesh resource: a big terrain or street mesh can show only 8 prints.**
- Forward+: clustered, "As many decals as desired", but "a default limit of 512 clustered elements" in view, shared
  with omni/spot/area lights and reflection probes (Project Settings > Rendering > Limits > Cluster Builder).
- Compatibility: the tutorial says 8 per mesh and "The maximum number of decals that can be rendered in a single view
  is 64"; the class page says "Decals are only supported in the Forward+ and Mobile rendering methods, not
  Compatibility". The two pages disagree.
- Cost: "mostly determined by their screen coverage, but also their number"; a few big decals cost more than many
  small ones. normal_fade > 0 has "a small performance cost".
- Fade: distance_fade_begin default 40.0, distance_fade_length 10.0; past begin + length the decal "will be culled
  and not sent to the shader at all". Decals only hit meshes whose AABB overlaps the decal AABB; size default 2x2x2 m.

How RDR2 / GTA V draw snow and mud trails: no primary page could be fetched (US patent PDF 403, Google Patents 503,
gamedev.net thread had no text). See the last list.

---

## Not found / unverified

Seen only in search snippets (page not fetched or blocked), so NOT to be used as numbers yet:
- Breaststroke elites (Tokyo 2021): 45-75 strokes/min, 1.33-2.14 m/stroke (100 m); 33-49 /min, 1.55-2.77 m (200 m).
- Dynamic apnea (breath-hold underwater swim) about 0.74 m/s falling to 0.64 m/s, trained swimmers (PubMed 34546023).
  The fetched paper PMC8442910 has only elite race underwater kicking, 2.38-2.54 m/s, not a recreational number.
- RDR2: swimming drains stamina; Arthur can swim, John Marston (RDR1) could not; no diving underwater.
- RDR2 patent ("Method and apparatus for enhanced graphics rendering in a video game environment"): a trail map,
  adaptive tessellation for deep snow, parallax for shallow mud; trails said to be permanent.
- Footprint decal pooling: circular buffer where the oldest print fades and is reused; pools of ~20; Unreal decals
  vanishing after ~200 when not referenced.
- Pool exit: put a knee or foot on the edge after the push-up; weaker swimmers pull onto elbows and roll.
- Mixamo clip names "Swimming", "Treading Water", "Swimming To Edge": not confirmed on any fetched page.
- Not found at all: recreational breaststroke stroke rate / length; recreational sprint speed; eggbeater cycle rate
  in Hz; head/shoulder height during crawl or breaststroke; body angle in degrees for crawl; the wading depth where
  people start to swim; walking speed in water at knee or waist depth; how long a recreational swimmer can hold a
  sprint; print depth in mud and snow; how long prints last (wind, tide); track width between left and right prints;
  how GTA V draws footprints; GTA V swim speed and climb-out rules.

---

## Summary for code

Swim speeds: slow/beginner 0.56 m/s, average 0.83 m/s (holdable for 30 min), recreational crawl measured 0.85-1.17
m/s (women 0.94, men 1.08), strong 1.11 m/s, trained 1.3-1.46 m/s; breaststroke slower than crawl (top elite only
1.70 m/s). Recreational crawl runs about 32-34 arm cycles/min with 1.6-2.1 m per cycle, so a swim-cycle clip should
play at roughly speed / 1.8 m cycles per second and speed up mostly by rate, not reach; 6 kicks per cycle, a breath
every 1.5 cycles. Treading: eggbeater or upright breaststroke legs with hands sculling, head top 0.22-0.42 m above
water, about 20% cheaper than flutter treading, so a resting state for stamina. Chest-deep (xiphoid) wading: 0.62
m/s, about 70% of the land speed with strides about 73% as long. Game reference: GTA V breath 15 s rising to 40 s,
damage (not death) when it runs out, stamina limits full-speed swim. Footprints: length = 0.150 x height (man 0.27 m,
woman 0.25 m), width = 0.39 x length (about 0.10 m); walking step 0.41-0.45 x height (man ~0.79 m, woman ~0.72 m),
running step about 1.2 m at 3.5 m/s up to 1.6 m at 5 m/s; depth in sand heel 2-4 cm, toe 3.4-5.2 cm, deepest in loose
dry sand, toe deeper than heel. Godot Mobile: at most 8 decals per mesh resource, so pooled Decal nodes alone cannot
leave a trail across one large ground mesh; plan a trail render texture or a small ground-chunk mesh size, and use
distance fade (default 40 m + 10 m) to cull.
