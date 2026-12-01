# Proposed additions to the city's people (for Yasin to pick)

1 Dec 2026. Yasin: "add marches and protests, some game days for the local soccer team (the Crows) (one in weekdays one on
the weekend) racist guys who confront us ... RARE and some people who try to mug us, again rare, and add other additions
too. maybe its best you propose me additions first to the existing features then write the design."

Everything in reports/NPC FEATURE LIST.md stays (identical features, new code). These are additions on top. Pick by
number: keep, change, or drop. Items marked **[needs]** need assets that do not exist yet (animations from the catalogue,
UAL or Kimodo; props; vehicles); everything else can be made with what the game has.

The game is for beginners learning English (A1): wherever it fits, an addition gives the player a short, simple English
exchange.

---

## A. The five you asked for

**A1. Crows match days** (the local football team). Two a week: a weekday evening (kick-off 19:30) and a weekend afternoon
(Saturday or Sunday 15:00).
- From 3 hours before: fans in the Crows' colours (scarves, shirts: the clothes dye) walk to the stadium in groups of 2-6,
  more and more as kick-off nears; some chant; bars near the stadium full, people outside them.
- Scarf and snack sellers at the stadium kiosks; police at the gates; more traffic and taxis.
- During the match: streets round the stadium quiet, roars from inside on goals; bars cheer at the same moments.
- After: the crowd pours out. A win: singing groups, car horns, people hugging. A loss: grumbling, slower, fewer.
- Fans may greet you ("Go Crows!"), ask if you watched, or (rare, after a loss, at night) be rowdy.
- **[needs]** chant / cheer / scarf-wave takes; a Crows shirt and scarf look.

**A2. Marches.** A planned route along a main street, now and then (e.g. one a week, by day):
- Kinds: a Navy parade (Fleet Week, with a band), a charity run, a memorial walk.
- Police close the road with cones and cars ahead of it; traffic goes round; people line the pavements, watch, film,
  clap; the march walks the route in a block with banners and flags, then disperses.
- **[needs]** marching walk, flag and banner props, band instruments.

**A3. Protests.** A group standing with placards at city hall, the courthouse, the Navy base gate or the beach:
- Topics in simple English on the placards and in chants ("Save our beach!", "Lower the rent!", "No more noise!").
- Police watching; passers-by stop, film, nod or argue; now and then a small counter-protest across the road.
- A protester may ask you to sign or join (yes / no in English).
- **[needs]** placard props, chant takes.

**A4. Racists who confront you** (RARE: e.g. at most once in several hours of play, only on foot, never in shops).
- A lone man or two walk up to you and say they do not want immigrants here, in simple English.
- You choose: ignore and walk away, answer back (a few lines), or fight. Walking away ends it; answering may end it or
  start a shove; a fight is a crime as now (witnesses, police).
- Passers-by react: some film, some tell him to stop.

**A5. Muggers who try to rob you** (RARE: mostly at night, mostly in the gritty area, only on foot).
- A man walks up fast, threatens you ("Give me your money!").
- You choose: give (you lose some money; he runs), run (he may chase a little), or fight (he may fall or win; police if
  seen).
- The existing street muggings of other people stay.

## B. City life events (scheduled, seen by anyone passing)

1. **Weekend market** in a park or square, Saturday 08-13: stalls, sellers calling, browsing crowds, buying.
2. **Beach life:** volleyball games, surf lessons, sunbathers turning over, an ice cream van with music in summer hours.
3. **Night life:** bar crowds outside on the pavement after 21:00, smokers, groups going home late, a taxi queue, a tipsy
   man swaying home (harmless).
4. **Wedding** at the church, Saturday: guests outside, photos, cheering, a decorated car. **[needs]** throw, clap takes.
5. **Fire drill / evacuation:** office workers standing outside a building for 10 minutes, a fire truck. (The firefighter
   body npc_32 exists unused.)
6. **Navy sailors on shore leave:** more sailor groups near the base and the promenade on weekend evenings (exists as
   groups; more of them, at the right hours).
7. **Campus life:** students between classes on the university grounds by hour, sitting on lawns, carrying books.
8. **School-out and office rush hours** made visible: streams of people from those doors at the set hours (exists for
   some doors; extend).
9. **Weather crowds:** after rain, people come back out; on hot afternoons more at the beach and ice cream.

## C. New street jobs (like the road workers, kerb painters and missionaries)

1. **Busker** (guitar or violin) on the promenade; tips; passers-by stop. **[needs]** playing takes, instrument props.
2. **Living statue** (silver-painted, frozen, moves when tipped). Cheap: a held pose.
3. **Street artist** with an easel, painting the sea or caricatures.
4. **Fishermen** on the pier and the harbour wall, casting, waiting. **[needs]** rod prop and casting take.
5. **Parking warden** writing tickets on parked cars, your car too (a fine if you parked badly).
6. **Garbage collectors** with their truck, emptying the bins the hobos rummage in (morning).
7. **Tour guide** with a flag and a group of tourists following, stopping at landmarks.
8. **Charity collector** with a bucket; **petition signer** with a clipboard (both may ask you).
9. **Survey taker** asking passers-by short questions, and you (an English exchange).
10. **Construction crew** at a building site: hard hats, carrying, a lunch break sitting in a row.
11. **Tree trimmers / park gardeners** with a ladder (exists partly as grounds keepers).
12. **Taxi drivers** waiting at a rank, leaning on their cars, smoking.
13. **Traffic police** at a junction during the match and marches, waving cars on. **[needs]** directing takes.
14. **Delivery riders** on bikes or scooters, stopping at doors. **[needs]** riding (the bikes are off now).
15. **Dog walkers.** **[needs]** dogs (models and animations).
16. **Joggers' club**: a running group on the promenade at 07:00 and 18:00.
17. **Chess or card players** at park tables, with watchers.
18. **Photographer / influencer** filming herself on the promenade.

## D. People who come to you (short English exchanges; rare enough not to annoy)

1. **A lost tourist asks you the way** to a landmark; you answer (left / right / straight), as the talk system already does
   in reverse.
2. **Someone asks you the time** or for the nearest shop.
3. **A beggar asks you for a coin**; you can give ($1) or say no. (Today you cannot give.)
4. **A neighbour who knows you** (met before: the talk memory exists) waves and says hello by name of the place.
5. **A seller calls out** an offer as you pass a kiosk or market stall.
6. **A pickpocket** bumps into you; your money is gone; you can chase him. (Rare; a cousin of A5.)
7. **Someone drops something** (a wallet, keys); you can call after them and give it back.
8. **A Crows fan** asks if you saw the match (match days).

## E. Smarter people (rules for everyone; from the faults found)

1. **They notice you only if they can see you** (in front, within a distance, nothing in between) **or hear you** (running
   close behind, a horn, a shout); otherwise they go on and you step round them or bump them.
2. **Personal space and spot limits:** no clumping; a bench, a shop front, a kerb or a door holds only so many; others go
   on or wait farther off.
3. **Who may go where:** public (pavements, shop floors), staff only (behind counters, kitchens, back rooms, vaults),
   private (homes). Tourists never in vaults; cooks only in kitchens; clerks behind their counters.
4. **Who works where:** each place's staff from its own trade and uniform (no cook as a permits clerk).
5. **Variety:** no two people in view with the same look; sizes, ages, walks and paces vary.
6. **Reactions that are complete:** horns heard, a car hit always brings onlookers, helpers, police and an ambulance; things
   in hands shown (the filming phone).
7. **A memory of you** across the city: people you fought or insulted remember; people you helped greet you.
8. **Daily routines** that make sense: the same people in the same places at the same hours (the clerk, the hobo, the
   lifeguard), so the city feels known.

## F. Not proposed (say if you want them)

- Children (taken out of the game earlier at your word).
- Death of people (today nobody dies).
- Animals (dogs, the birds of the story) as crowd members: they belong to their own system.
