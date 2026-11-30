# Crowd routines: the proposal (30 Nov 2026)

Yasin, 30 Nov: people with schedules, kept cheap: hobos rummaging bins, street performers moving from spot to spot,
couriers at doors; shop clerks going to work and home; beach goers in good weather; tourists photographing
landmarks; mechanics in the industrial area; churchgoers. "Make sure they all play animations too."

This is a list to choose from. Nothing in it is built or measured yet. The first three routines are written but not
built or tested (uncommitted on `claude/compassionate-mendel-w61ifa`; see the end).

## What we have to build them from (checked in the repo, 30 Nov)

- **Bodies.** The cast (`assets/people/meshy/cast.json`) already has a body for almost every routine: hobo, beggar,
  courier, mechanic, construction worker, street sweeper, security guard, cook, waitress, bartender, shop clerk (two,
  in chain uniforms on `perf-2x`), nurse, police, lifeguard, tourist, beach goers, bodybuilder, elderly (three),
  student, skater, jogger, businessman/woman, street musician, mime, street painter, street dancer, graffiti artist,
  dealer, gang members, punk, hipster, sailor, taxi driver. A routine can choose its body; today a walker's body is
  chosen only by street and hour.
- **Clips the crowd already has** (Quaternius packs, `tools/city/traffic/make_anims.gd`; every one also shows on the
  new bodies, which copy the old figure's pose):
  - routine work: `Dance_Loop`, `BackFlip`, `KipUp`, `JogToFlip`, `Celebration`, `Fixing_Kneeling`, `PickUp_Kneeling`,
    `PickUp_Table`, `Chest_Open`, `Interact`, `Push_Loop`, `Walk_Carry_Loop`, `Fish_Cast`, `Fish_Cast_Idle_Loop`,
    `Fish_Reel`, `Fish_Reel_Failed`, `Farm_Watering`, `Farm_ScatteringSeeds`, `Farm_Harvest`, `Farm_PlantSeed`,
    `Counter_*` (the clerks)
  - standing about: `Idle_Rail_Loop`, `Idle_Rail_Call`, `Drink`, `Consume`, `Crying`, `Idle_Tired_Loop`,
    `Idle_Lantern_Loop` (phone held up: a photo), `Idle_Torch_Loop`, `Swim_*`, `IdleToLay` / `LayToIdle`, `GroundSit_*`,
    `Sitting_*`
  - Mixamo picks: `x/seller`, `x/wait_smoke`, `x/wait_bored`, `x/wait_drunk`, `x/carry_box`, `x/carry_bag`,
    `x/carry_case`, the gestures
- **Clips skipped on purpose** (37 KB a figure each): `Spell_*` (a mime's or magician's hands), `Mining_Loop` (a
  jackhammer).
- **Clips that need Mixamo** (only on Yasin's PC): playing guitar, sweeping with a broom, painting at an easel, spray
  painting, praying.
- **Places in the map** (counted from the pieces):
  - work buildings: 14 auto repair shops, 13 warehouses, 4 factories, 3 gas stations, 4 car washes, 34 kiosks
  - civic: 11 school wings, 5 churches + 1 chapel + the red spire church (landmark), 5 post offices, 1 stadium
  - landmarks: the village theatre, Hotel Bel, the ferry landing, the beach lookout
  - props: 462 litter bins, 932 trash carts, 470 dumpsters, 370 mailboxes, 63 buzzer panels, 642 grills, 56 hose
    reels, 18 lifeguard towers, 49 play structures + 180 swings, 214 road cones and barriers, 72 canal rail runs,
    29 shopping carts
  - the 53 hand-made shops with clerks behind the counter (`perf-2x`)
  - None of these buildings or props are destinations yet, except benches, bus stops, picnic tables, umbrellas and
    homes. They come out of the same places tool into a small `spots.bin` (bins and performers' spots are already
    coded that way).

## How the cost stays low (all routines)

- **CPU:** a routine person is an ordinary walker. His next stop is chosen only when one errand ends (one route plan,
  tens of microseconds), never in a step. At most a few of each routine near the camera at a time (caps). The extra
  per step is about nil: the bench measured the whole crowd's step at 0.014-0.025 ms on the PC (about 0.1-0.15 ms on
  the Redmi) and this adds decisions, not steps.
- **Memory:** clips already in the library cost nothing. Each clip unskipped or added from Mixamo costs about 37 KB a
  figure.
- **Draws:** a held prop (guitar, broom, rod, cart) is one more draw, and only on the 8 full bodies. The middle and
  far figures show no props.
- **Data:** `spots.bin`, a few tens of KB, made once by a tool.
- **Switch:** everything sits behind the street-life switch (`--localpeds`), so the phone compares on and off.

## The routines

Session work: S = about an hour, M = a few hours, L = a day or new assets.

| # | Who (body) | Day plan | Animations | Places | New assets | Work |
|---|---|---|---|---|---|---|
| 1 | **Hobo** (hobo, beggar) | 7-22, dry: bin to bin, rummages 15-40 s each; may push a shopping cart; night: sits on a bench; rain: shelters at a shop front | `Chest_Open` / `Interact`, `PickUp_Kneeling`, look round, `Push_Loop`, sitting, `x/wait_drunk` | bins (spots.bin) | none (the cart: the kit's own shopping cart as a held prop, +1 draw) | **coded**, untested |
| 2 | **Street dancer** (street dancer) | 11-21, dry: dances 4-7 min at a spot, then walks 40-300 m to another; passers-by stop and watch, some give a coin | `Dance_Loop`, `BackFlip`, `KipUp`, `Celebration`; watchers: arms folded, look on, cheer | performers' spots (wide busy pavements, promenade) | none | **coded** (as a showman with gestures: change to dance, S) |
| 3 | **Mime** (mime) | 10-19 as the dancer, promenade | `Spell_Simple_*` hands, `Surprise`, `Counter_Show`, `Idle_Rock/Paper/Scissors` | the same spots | unskip `Spell_Simple` (+37 KB a figure) | S |
| 4 | **Street musician** (street musician) | 10-23 as the dancer, plays; open guitar case for coins | guitar playing | the same spots | Mixamo clip + guitar prop (+1 draw) | M |
| 5 | **Street painter** (street painter) | 9-19 at a park or promenade spot for an hour, paints | painting (Mixamo), or `Interact` loop for now | park and promenade spots | easel prop; clip optional | M |
| 6 | **Courier** (courier) | 8-19, not Sundays: 3-6 doors in a block (homes, buzzer panels, shop back doors), box in his arms, hands it over, then walks off | `x/carry_box`, `Walk_Carry_Loop`, `Interact` at the door | home doors (have), buzzer panels | none | **coded**, untested |
| 7 | **Postman** (courier body; a uniform later) | 9-14 weekdays: along a street, a stop at every mailbox | `Interact`, walk with bag | 370 mailboxes (spots.bin) | none | S (on the courier's code) |
| 8 | **Shop clerk** (the two clerks, chain uniforms, `perf-2x`) | walks in from a bus stop or home before opening, goes in through the shop door and is the clerk behind the counter; a smoke break by the door mid-shift; at closing walks out and home | walk, `Interact` at the door, `Counter_*` (have), `x/wait_smoke` | the 53 shops' door and counter spots (room_people.json) | none | M (needs `perf-2x`'s interiors merged into this branch first) |
| 9 | **Kiosk vendor** (clerk or seller body) | 8-20 at a kiosk; passers-by stop, buy, walk on eating or drinking | `x/seller`, `Counter_Idle_Loop`, `Counter_Give`; buyers `Consume` / `Drink` | 34 kiosks | none | S-M |
| 10 | **Waitress, cook** (waitress, cook) | cafe hours: waitress between the cafe tables and the door; cook smokes at the back door twice a shift | `Interact`, `Counter_Give`, walk, `x/wait_smoke` | cafe tables (have), restaurant doors | none | M |
| 11 | **Bartender, night crowd** (bartender, femme fatale, punk) | bar opens 16: bartender comes to work; groups go in and out late; smokers outside | walk, `x/wait_smoke`, `Drink`, talk circles | bar doors | none | S |
| 12 | **Mechanic** (mechanic) | 7-18 weekdays: at a repair shop's bay, kneels at a car, carries parts, a smoke break; home at 18 | `Fixing_Kneeling`, `PickUp_Kneeling`, `Walk_Carry_Loop`, `x/wait_smoke` | 14 repair shops (the building's front, from its box) | none (a parked car on the bay: a stall, optional) | M |
| 13 | **Warehouse and factory workers** (construction worker) | shifts: a stream in at 7, out at 15 or 16; by day carrying between door and dumpster, pushing | `Walk_Carry_Loop`, `Push_Loop`, `PickUp_Table`, `x/wait_smoke` | 13 warehouses, 4 factories, their dumpsters | none | M |
| 14 | **Road works** (construction worker) | 7-16 weekdays at cone and barrier sites: kneels, carries, stands and talks | `Fixing_Kneeling`, `Walk_Carry_Loop`, talk, `Mining_Loop` | 214 cones and barriers grouped into sites | unskip `Mining` (+37 KB a figure) | M |
| 15 | **Security guard** (security guard) | shifts at Hotel Bel, the stadium, the bank, the warehouse gates: stands, walks a short beat, talks to staff | arms folded, look round, walk | landmark and warehouse doors | none | S |
| 16 | **Gas station attendant** | 6-22 at the pumps: to each car that stops, wipes, hands over | `Interact`, arms folded | 3 gas stations | none | S |
| 17 | **Churchgoers** (elderly, families, any) | Sunday 9-11: people walk to the church and go in; 11-12 they come out together and stand talking outside; weekdays a few; a wedding on a Saturday | walk, go in (`Interact`), talk circles, `x/g_wave` | 5 churches, the chapel, the red spire church (doors from the building's box) | church bells (audio, optional) | S-M |
| 18 | **Office commuters** (businessman, businesswoman, office worker) | 7:30-9 from bus stops into offices; 12-13 out for lunch to cafes and fast food; 17-18:30 back to the bus stops | walk, phone walk, `x/carry_case`, `Consume` | the 14 offices (shop doors of kind office), bus stops | none | M |
| 19 | **Students** (student, skater, punk) | 7:45 into the school wings; 15:00 out in groups; skaters to the skate shed | walk, talk circles, `Celebration` | 11 school wings, the skate shed | a skating clip later | M |
| 20 | **Tourists** (tourist; groups) | 9-19: in a group from landmark to landmark; at each they stop, one points, they take photos, a group stands for a picture; then the next | `Idle_Lantern_Loop` (phone up: the photo), `x/g_point`, `Idle_Rail_Loop` at the lookout, walk | the 4 landmarks, the fountains, the beach lookout, the ferry landing | none | M |
| 21 | **Beach goers** (beach goers, bodybuilder) | 8-19, sun and warmth: walk down from the promenade, lie down, swim, dry off, leave as the weather turns or in the evening | `IdleToLay`, lie, `Swim_*`, `GroundSit_*`, `Drink` | beach places and sea spots (have) | none | S (people are found there today; this makes them come and go) |
| 22 | **Lifeguard** (lifeguard) | 9-18 at a tower: looks out, calls, walks to the water's edge now and then | `Idle_Rail_Loop`, `Idle_Rail_Call`, walk, sitting | 18 lifeguard towers | none | S |
| 23 | **Anglers** (elderly man, any) | dawn and evening on the ferry landing, piers and canal rails: casts, waits, reels in (sometimes nothing) | `Fish_Cast`, `Fish_Cast_Idle_Loop`, `Fish_Reel`, `Fish_Reel_Failed` | ferry landing, piers, 72 canal rail runs | a rod prop (+1 draw) | M |
| 24 | **Gardeners and yard life** (residents) | mornings and evenings: water the lawn by a hose reel; weekend evenings a grill with friends | `Farm_Watering`, `Farm_Harvest`, `Drink`, `Consume`, talk circles | 56 hose reels, 642 grills (yard spots exist) | none | S-M |
| 25 | **Elderly in the park** (elderly x 3) | 8-12: a slow walk to a bench, sit and talk, feed the pigeons | `Farm_ScatteringSeeds` (feeding birds), sitting, talking | benches, park places (have) | birds later | S |
| 26 | **Street sweeper** (street sweeper) | 5-14 along a few streets, empties litter bins on the way | walk slow, `Chest_Open` at bins; a broom later | bins (spots.bin) | Mixamo sweeping + broom prop for the real look | S now, M with the broom |
| 27 | **Graffiti artist** (graffiti artist) | 22-3: to a wall, sprays, looks out, runs from police | spray (Mixamo), or `Interact` for now; look round | wall spots (from building boxes) | Mixamo spray clip | M |
| 28 | **Dealer** (dealer, gang members) | 18-5 at a corner: looks out, a client comes, a hand-off, both walk off | `Counter_Give`, look round (the lookout event exists) | night corners (have) | none | S |
| 29 | **Joggers** (have) | loops along the promenade and parks, 6-9 and 17-20, not crossing the whole city | jog (have) | promenade and park loops | none | S |
| 30 | **Parents at playgrounds** (any adult) | 9-18: stand by the swings and slides, sit on the nearest bench | arms folded, sitting, talking | 49 play structures | there are no child bodies, so parents alone | S |

Left out for now:
- dog walkers (no dog model)
- surfers (no board prop)
- car wash crews and taxi drivers (they need the traffic's cars to stop for them)
- people inside churches and offices (nobody sees them)

## Estimated total

- **CPU (phone):** about nothing per frame. A few decisions a minute, as the street-life logic already makes.
  Measure with the same phone runs as `reports/CROWD BEHAVIOUR.md`.
- **Memory:** 0 if only clips already in the library are used. +37 KB a figure for each clip unskipped (`Spell_Simple`,
  `Mining`) or added (guitar, broom, painting, spray, praying: five at most).
- **Draws:** +1 per full body that holds a prop (cart, guitar, rod, easel, broom), 8 at most.
- **Session work:**
  - routines 1, 2, 6, 7, 15, 16, 21, 22, 25, 26, 28, 29, 30: about a day together, on the code already written
  - the clerks (8, after the merge), mechanics, workers, road works, commuters, students, tourists, churchgoers, kiosks
    and the cafe staff: two to three days
  - the Mixamo ones: as the clips arrive

## Where it stands

The first three routines (hobos, performers, couriers) are written:
- `job_next`, `job_go`, `job_offer` in `native/src/ped_goals.cpp`
- the places tool's bins and performers' spots, and `tools/city/traffic/make_spots.gd`
- the clips in `CityCrowd::clip_of`

The build was stopped before it ran, so none of it is built, run or committed yet. The clerks need `perf-2x`'s
interiors merge (72133c0e) brought into this branch first.

## The queue (Yasin, 30 Nov night, by phone; and mine), in order

Done tonight (see the report's end): the 15 rounds of the table above that need no new assets, the goers (church,
school, offices, the shift), the four zeppelins and the airliner, the Navy jet.

Next, as Yasin listed them (his words first):
1. **Logic by place** ("a performer wouldn't wait for tips in industrial or gritty zones ... hobos would be more in
   gritty area and beggars would try to stay around tourist attractions"): performers only on the centre's and the
   promenade's spots (already so: their spots are on busy wide pavements only); hobos' bins weighted to the gritty and
   industrial streets; beggars' spots by the landmarks and the busy squares (the 5 beggars' spots come from the
   places tool: move them / add some by landmarks).
2. **Beggars' signs** with funny lines ("can't get it up, need viagra money", "I'll be honest I need wine money"):
   a cardboard sign held in both hands (one quad, a small atlas of hand-lettered lines), attached as the umbrellas and
   towels are (city_crowd_extra).
3. **Utility workers**: climb an electric pole (447 poles in the map; `Climb_*` clips), fix, come down, walk to the
   next pole; a van and cones optional.
4. **Sewer crews**: put cones round a manhole (500 manholes), open it, one goes down / kneels at it, then close and
   take the cones. Cones in the road need the traffic to steer round them (CityTraffic: a blocked lane piece).
5. **Kerb painters, lawn workers** (city workers on the public lawns: watering, mowing, planting: `Farm_*` clips).
6. **Nurses and doctors** going in and out of the hospitals and clinics (2 hospital buildings; the cast's nurse and
   paramedic; doctors need a body).
7. **Golfers** on the golf course (it is in the terrain: bunkers, ponds, cart paths; tees and greens to be listed
   from its ground classes; a swing clip and a club are needed from Mixamo).
8. **Concerts** (a stage: the bandstands, the stadium; a band with `Dance_Loop` and a crowd that gathers and cheers),
   **marches for causes** (a long group with signs walking a route, chanting; police alongside), **missionaries**
   (two in white shirts stopping passers-by: the meeting / talk code).
9. **Night racers** (cars racing at night on the long streets: the traffic system; people gather to watch).
10. **Variety of clothes**: more colours from the same bodies (a tint of the clothes in the bodies' shader, by the
    walker's look; also the middle and far figures), since there are not enough models.
11. **A street ranter** (Yasin: "racist encounters, telling they dont want immigrants in their lands"): a man at a
    busy corner shouting that he does not want immigrants here; passers-by argue back, film him, or walk away; now
    and then a police officer moves him on. No slurs, no real group named; his lines need recording (ElevenLabs, as
    the others).

Mine (proposed, same rules: a body, clips we have, a place in the map, cheap):
12. **Dog walkers' stand-ins**: none until a dog exists. **Window cleaners** at the shop fronts in the morning
    (`Interact` up and down), **delivery to shops** (a box from the kerb into a shop door: the courier at shops),
    **ice-cream / food vendors** on the promenade (the kiosks' code at the stage spots, summer hours).
13. **Smokers outside bars and offices** (`x/wait_smoke` by the door, a few minutes, back in), **people waiting
    for someone** at the landmarks (looking at their phone, waving when the other arrives: the meeting code).
14. **Street preacher / flyer handers** at the busy crossings (hand out: `Counter_Give`, most refuse: `Idle_No_Loop`).
15. **Joggers' loops** on the promenade mornings and evenings; **beach volleyball** (a ball is needed).
16. **Police on foot patrol** two by two through the centre (the police bodies; the meeting code for a word with
    shopkeepers).

## Done, 30 Nov night (branch `claude/compassionate-mendel-w61ifa`)

Everything below is on only with the street life (`--localpeds`). Each round can be switched off by name:
`--rounds-off=ranter,missionary` (or `all`), also the crowd meta `rounds_off`. The sky is on in the game; `--nosky`,
`--nozeppelins`, `--nojets` and `--noliners` turn it or its parts off.

| round | where | hours | what he does (clips) | body |
|---|---|---|---|---|
| hobo | bins, mostly the gritty / industrial streets; at night a bench | 7-22 dry | lid, reach in, kneel, look round; sits at night | hobo / beggar |
| beggar | by landmarks' and churches' doors | 8-20 dry | sits, hand out, thanks a giver; **a cardboard sign** | hobo / beggar |
| sweeper | litter bins along his streets | 5-14 Mon-Sat | empties them (lid, lift, reach) | street sweeper |
| dancer, mime | performers' spots (busy wide pavements, never the gritty streets) | 11-21 / 10-19 dry | dance, back flip, kip-up, celebrate / mime gestures; people stop and watch, some give coins | street dancer / mime |
| ranter | the same spots | 11-19 | angry gestures, pointing, shaking his head; some argue back or film him, most walk on | a man of the street |
| missionary, flyer | the same spots (missionaries two by two) | 10-18 Mon-Sat | talk, ask, show / hand out; most shake their head, a few nod | people of the street |
| courier | home doors, a box in his arms | 8-19 Mon-Sat | hands it over, 3-6 doors, then leaves | courier |
| postman | mailboxes, a bag | 9-14 Mon-Sat | posts at each | courier |
| lifeguard | lifeguard towers | 9-18 dry | looks out on the rail, calls | lifeguard |
| gardener | hose reels | 7-10, 17-20 dry | waters | elderly or street |
| grounds | the city's lawns | 7-15 Mon-Fri | waters, plants, weeds | construction worker |
| parent | playgrounds | 9-18 dry | stands by, arms folded, looks round | street |
| lineman | electric poles (80 by a pavement) | 8-16 Mon-Fri | looks it over, works at its foot, calls up | construction worker |
| sewer | manholes in the street (276 near a pavement) | 8-16 Mon-Fri | kneels at the open manhole inside **four cones**; the traffic stops at the coned square | construction worker |
| painter | crossings' kerbs | 8-15 Mon-Fri | kneels and paints, kerb to kerb | construction worker |
| mechanic | repair shop bays | 7-18 Mon-Fri | kneels at the bay, parts, a smoke | mechanic |
| worker | warehouse doors and dumpsters | 7-16 Mon-Fri | box from the door to the dumpster and back | construction worker |
| vendor, attendant, guard | kiosks / gas stations / landmark and warehouse doors | day | sells / serves / stands guard | clerk / mechanic / security |
| window cleaner | shop fronts | 7-11 Mon-Sat | wipes | sweeper |
| smoker | outside shops and bars | 9-23 | smokes, then back in | clerk or street |
| tourist | landmarks, in twos and threes | 9-19 dry | photos (phone up), points | tourist |
| patrol | busy spots, two officers | all day | walks, looks round | police |
| medic | hospital doors (2) | 6-22 | walks in; people come out all day | nurse / paramedic |
| goers | church (Sun 8:30-10:30), school, offices, warehouse shift | their hours | walk in; come out at the service's, school's, office's and shift's end | elderly / student / office / worker |

**Cost:**
- Nothing in a step. A round chooses only when one stop ends.
- The crowd bench gives the same step cost with the rounds on as off.
- Draws: the signs and the cones are one batch each, so one draw each. The sky costs one draw per aircraft and one for the
  jet's afterburner.

**Checks (Linux cloud build, headless unless said):**
- Console crowd test: three seeds RESULT PASS. Its old sections print line for line what they printed before.
  Section M runs seven times of the week, and every round makes its stops.
- `tests/people/test_rounds.gd`: RESULT PASS. Each of the 26 rounds played its own clips.
- `tests/game/test_sky.gd`: RESULT PASS. Four zeppelins, one on each side. A low pass pulls up, its roar plays, and 24
  people looked up. A high pass. The airliner at 576 m.
- `test_crowd_tiers`, `test_crowd_game`: RESULT PASS, with the switch off and on.
- `test_trav_people`: switch off, the same 3 lines fail as before this work; with `--localpeds` it passes.
- The player hash (`bench_drive_cost --nopeople --traffic=0 --hash`): 129 of 129 lines identical.

**Pictures:** `reports/crowd_behaviour/rounds_sheet.png` and `beggar_sign.png`, rendered with lavapipe on a plain floor,
not the city.

**What was not checked:**
- **Nothing on a phone, nothing in the city.** The pictures stand on a bare floor.
- **The drawn bodies don't match the cast in the pictures.** In the bare scene several people wear another body than
  the one the cast gave them, and that is not explained yet: whether the game swaps them to their own over time was
  not seen.
- **The sewer crews' cones with real traffic:** cars should stop at the coned square, but that was never run with
  traffic. Whether queues form behind it, or cars find a way round, is not known.
- **The ranter has no voice:** he gestures only, since no lines are recorded yet.
- **The airliner is silent:** there is no airliner sound yet.

**Phone runs for the PC session:**
1. Build and export this branch.
2. Alternate runs on the Redmi, then the S23 (`DEV=<serial>`):
   - `phone_rig.sh run R_old --autoplay`
   - `phone_rig.sh run R_local --autoplay --localpeds`
3. For Yasin: the game with `--localpeds`. The sky is on anyway.

**Still in the queue, from the list above:**
- golfers (tees and greens are needed, and a swing clip)
- concerts and marches
- night racers
- clothes in more colours
- the sewer crews in a real traffic test
- climbing up the electric pole (the traversal body would have to hang on it)
- dog walkers (no dog yet)
