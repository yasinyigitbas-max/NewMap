# What the people of the city do today: the full feature list

1 Dec 2026, claude/perf-2x (read in the worktree r11, branch claude/r11-fix = origin/claude/perf-2x at deca3fffd).

Yasin, 1 Dec: "i want the FEATURES identical to the old code, but with entirely new code. first make a full list of what
the npcs do". This is that list: what the crowd code does now, read from the code itself (about 14,000 lines: the crowd,
the old hidden figures, shops, talk, reactions, law), by four readers in parallel and checked where marked. It is the
checklist for the rebuild: mark each line **keep / change / drop**.

Nothing was run to make it: it says what the code asks for. Where the code and what you see on the phone may differ, it
says so (section 24).

**How the game runs the crowd** (tools/city/rig/rig.gd, checked): 200 people, density 3; the street life switch
(`local_peds`), the ragdoll reactions (`active_rag`), clothes colours (`clothes_dye`) and the new bodies (`set_trav_people`)
are all ON in the game; 8 near people get a full body; traffic cyclists are OFF with the new people.

Labels: **NEW** = the new body (traversal) moves by itself. **COPY** = the pose is copied from the hidden old Rocketbox figure
(CityPed) playing an old clip. **MID** = drawn by the middle/far figures.

---

## 1. Who exists, how many, where they appear (ped_crowd.cpp `population`)

- **Density** per 100 m of pavement at the peak hour: quiet 2.5, ordinary 4, busy 9, promenade 12, main road 5, x density
  x the hour. Capped at 1000 people, inside a 90 m ring round the camera.
- **Hour curves:** quiet streets peak 08:00 and 17:00, almost empty at night; busy streets full 12:00-18:00, empty 03:00-04:00;
  weekends x1.15 on busy streets and the promenade; rain x0.6.
- **Appearing**, 4 times a second, never in view (in front of the camera within 72 m):
  - already settled at a place (park, beach, bench), 8-90 m away, up to 35% of the target;
  - out of a door: a shop (the same person who went in comes out) or a home (homes empty in the morning); 34% of shop
    leavers carry a bag; he stands 0.9 s in the doorway first;
  - on a pavement 20-90 m away, out of view; then maybe a group (section 5), a 12% pause (phone or waiting 4-18 s), or a
    30% job offer (section 7).
- **Removed** beyond 110 m, when his map cell unloads (kept while seen), stuck 45 s unseen, or over target (the farthest
  unseen lone walker). Never someone held, in a body or scripted.
- **Thinking rate:** every step within 40 m, every 2nd within 90 m, every 4th beyond; brain at 20 Hz.

## 2. Walking (ped_crowd.cpp `walk_line`, `pick_next`, `free_move`; street_build.cpp)

- Pace 0.95-1.30 m/s (rain x1.15). Keep to the right: two files on each pavement, or his own lane on wide pavements.
- Following gap 0.30 m + 1.1 s of his pace. Passing when faster (left free, nobody coming, not near a corner).
- Oncoming people both lean right and hold it 0.8 s.
- **No overlaps:** body radius 0.21 m (0.14 sideways), the player 0.30 m, cars count. Held: side spot after 1.2 s, sidle
  after 3 s, squeeze past after 12 s, turn round after 9-20 s (never because of the player). Below 0.3 m/s he stands.
- Goes round standing people on the far side; queues behind people waiting at a kerb (35 s).
- **Corners:** straight on is favoured; never straight back; home pulls; dead ends turn him.
- **Crossings:** stops 0.4 m behind the kerb. With signals (30 s cycle, same as the traffic): goes on the cross traffic's
  red if he has time; hurries; jogs when the light runs out. Without: looks 0.7-1.4 s, waits for a gap; after 12 s takes a
  smaller gap (cars brake). A group leader waits for his group.
- **Routes:** shortest path on the walk graph (a crossing costs 12 m); through-walkers vary each street's cost so they
  spread over parallel streets.

## 3. Where they go and what they do there (ped_goals.cpp)

- **90% are locals** with a home ground (60-140 m): errands within 150 m (shop, home by hour, bench, park, beach, cafe,
  bus) or wandering 1-3 pavements; past the home ground they stop, "look round" and turn back.
- **10% walk through** (15% on busy streets) to a place 120-520 m away: shop, home (more at night), bench, park, beach
  (day), cafe (07-22, dry), bus stop, map edge.
- **At the place:**

| Place | Act | Stay |
|---|---|---|
| bench seat | sit | 30-120 s |
| picnic table seat | sit | 25-90 s |
| park standing spot (playground watcher, yard grill) | stand | 25-90 s |
| beach | lie on front / sit on the ground / lie on back (by look) | 25-90 s |
| cafe seat | drink | 60-200 s (**0 cafe seats in today's data: never happens**, checked) |
| bus stop | wait along the kerb | 240 s, then board the bus |
| sea spot (after a beach stay, half of people, 09-19, once) | swim | 25-70 s |
| shop front in rain | shelter | until the rain stops |
| shop or home door | goes in (1.2 s at the door) | gone |

- Getting up plays the way out (seat, ground, lying, crouch); then he walks back to where he left the pavement.
- **Doors:** nobody stands in a doorway (waits 1.4 m out, 1.3 m aside); someone in the door mouth makes the others wait.
- **Rain:** no sitting, lying or drinking; seat goals turn back ("the seat is wet").
- **Places nobody walks to** (far parks, beaches, benches, yard patios and grills): people are only ever there already.
- **Shop hours** (21 kinds, e.g. bar 16-02, office 09-17 weekdays, cafe 07-19, gas 24 h); shops let people out once a
  second; at closing everyone comes out. A knocked-over bench is left alone.
- **Buses:** people get off at the bus door (0-3), then the waiting ones board.

## 4. A lone walker's street life (ped_life.cpp)

- **Coins:** 15% of people (always the same) give to a beggar, performer or vendor they pass (1.8 s).
- **Rain shelter:** one in three walk to a shop front and wait out the rain.
- **Shows:** a dancer or mime within 10 m: 35% stop to watch 8-25 s (half cheer). Missionary or flyer within 4 m: most
  shake their head, some nod. The ranter: some argue back, some film him.
- **Every 12-32 s a roll:** stop for a call (12%), call while walking (20%), look in a shop window (20%, dry) or look
  round (14%+).
- **Meeting someone he knows** (1 pair in 10): wave, chat 8-19 s, hug then chat, or quarrel; about 1 meeting in 80 ends
  in a fist fight (section 15). Winner cheers, loser walks off hurt 45 s.
- Group leaders get no lone rolls (the code says `leader<0`; its comment says otherwise).

## 5. Groups (ped_party.cpp)

- Group chance by zone 22-50%: couples 45%, friends 2-3 25%, sailors 2-3 (12% on busy streets), families 3-4 (the rest).
  Lone joggers 4% (10% on the promenade). Tourists come in twos or threes 70%; missionaries and police patrols in twos.
- Walk at the slowest pace (families slower), on the leader's trail; single file, or abreast where there is room.
- The leader waits for stragglers; a lost member leaves; a new leader takes over.
- Standing: members gather in front of the leader and chat. **Talk circles:** stop 15-35 s to chat (at most 2 at once).
- **Group conversations** (section 13): the group nearest you within 9 m says a conversation's lines aloud in turn.
- One knocked about: his group's leader stops and stares; he rejoins afterwards.

## 6. Residents: beggars and night corners (ped_crowd.cpp `residents`)

- **Beggars:** beside 1 in 5 shop doors on busy and main streets (11 spots) and at landmark/church doors (the beggar job,
  16 places); 08-20, dry; always the same person per spot; sit on the ground with a **funny cardboard sign** (8 kinds,
  assets/people/signs/beggar_signs.png). Ask (hand out) when anyone, you included, is within 5 m; thank a giver.
- **Night corners:** 1 in 4 signalled junctions on busy/main streets (34), a person stands at the kerb 21-05.

## 7. Jobs ("rounds", ped_goals.cpp `JOBS[]`; every one can be switched off by name)

| Job | Where | Hours | What he does (clips) |
|---|---|---|---|
| hobo | bins, carts, dumpsters (mostly the gritty area); a bench at night | 07-22 | rummages: open, interact, look round, pick up |
| sweeper (street cleaner) | bins | 05-14 Mon-Sat | open, pick up, interact; walks slowly |
| dancer | stage spots | 11-21 | dance, back flip, kip up, celebrate (passers-by watch, cheer, give coins) |
| mime | stage spots | 10-19 | surprise, show, rock/paper/scissors, no |
| courier | home doors, with a box | 08-19 Mon-Sat | 5 deliveries |
| postman | mailboxes, with a bag | 09-14 Mon-Sat | 9 stops |
| lifeguard | beside a tower, facing the sea | 09-18 | rail idle, calls, looks |
| gardener | hose reels | 07-10, 17-20 | waters |
| parent | playgrounds | 09-18 | stands watching |
| mechanic | repair shop bays | 07-18 Mon-Fri | fixes kneeling, smokes |
| worker | warehouse door to a dumpster | 07-16 Mon-Fri | carries a box out |
| vendor | kiosks | 08-20 | sells, shows, gives |
| guard | landmark or warehouse | 08-20 | stands guard |
| attendant | gas stations | 06-22 | serves |
| tourist | landmark and church views | 09-19 | photos, points, looks (4 views) |
| goer | church (Sun 08:30-10:30), school (07:15-08:15), office (07:30-09:15, 12:30), warehouse shift | by hour | walks in; out again at set hours (church Sun 11-12, school 14:45, offices 12:00 and 17-18:30, hospital) |
| beggar | landmark / church doors | 08-20 | begs with a sign |
| lineman | foot of electric poles | 08-16 Mon-Fri | looks up, kneels, calls |
| sewer crew (road works) | manholes, **4 orange cones**; cars treat it as a box and go round | 08-16 Mon-Fri | kneels, picks up, crouches |
| painter | crossing kerbs | 08-15 Mon-Fri | paints kneeling |
| grounds keeper | park spots | 07-15 Mon-Fri | waters, plants, harvests, scatters seeds |
| medic | hospital doors | 06-22 | walks in |
| missionary | stage spots, in twos | 10-18 Mon-Sat | talks, asks, shows, points (passers-by nod or refuse) |
| ranter ("wants no immigrants here") | stage spots | 11-19 | angry, points, no, talks (passers-by argue or film) |
| window cleaner | shop windows | 07-11 Mon-Sat | wipes, looks |
| smoker | outside a shop or bar door | 09-23 | smokes, bored; goes back in |
| flyer | stage spots | 10-18 Mon-Sat | hands out flyers |
| patrol (police on foot) | stage spots | all day | looks round, folds arms |

Jobs hold sex by their bodies (e.g. sweeper, windows, courier, postman: women; hobo, beggar, dancer, mime, workers: men).
Shows never happen in the gritty area. Each job has a rain limit and a cap (1-6 at once).

## 8. Looks: who looks like what (city_crowd_cast.cpp, city_crowd_dye.cpp, characters/meshy_far/npc_roles.json)

- **47 bodies** (npc_05-npc_51), each with sex, hours and "where" tags (zones, beach, park, beggar, night corner, police,
  medical, navy, jobs). E.g. beach goer 08-20, femme fatale 18-04, bartender 16-03, dealer 18-05. The firefighter has no
  tags (never seen).
- **Choosing a body:** his uniform, his residence, his job, sailors, beach/park, else his street's zone; among those that
  fit, the one **least used within 50 m** (against carbon copies); fixed once he picks a goal.
- **Clothes colours:** 3 in 4 people re-dyed (24 tops, 16 bottoms; office bodies 8 suits); never uniforms, residents or
  sailors; the same colours at every distance.
- **Small things:** umbrellas in rain (2 in 5, 8 colours), beach towels (6 colours), beggar signs, the sewer crew's cones,
  phones in hand (call at the ear, text at the chest), carried bag / box / briefcase (shoppers, couriers, 1 in 8 walkers).
- Children were taken out of the game.

## 9. Weather and time

Rain over 0.5: 40% fewer people, faster pace, no sitting/lying/drinking, shelter at shop fronts, umbrellas, beggars gone,
each job stops at its own rain limit. Shows, window looking, swimming need it dry. Day 06:30-19:00; homes fill in the
evening; weekends busier; all the hours above.

## 10. Near, middle and far (city_crowd.cpp `draw`, city_crowd_mid.cpp, city_crowd_trav.cpp)

| Tier | Who | Distance | Drawn as |
|---|---|---|---|
| FULL | the 8 nearest (pool up to 18), half men half women | taken within 20 m, kept to 24 m | the new body (npc_NN), NEW or COPY |
| MIDDLE | everyone else | within 30 m; simpler mesh from 14-16 m | baked poses: walk, jog, stand, sit, ground-sit, lie back/front |
| FAR CARD | everyone | beyond 24 m, fading in 24-30 m | picture cards, 13 poses |

- **Hand-overs:** middle to full fades 0.3 s over the body; full to middle fades back (since 1 Dec also for seated people:
  they no longer get up and sit down again, and blink out).
- **Who gets a full body:** the nearest; someone 3 m nearer takes it; people out of view count double; people hurt,
  down or in a ragdoll keep theirs.
- **Each person is his own body** (his role's npc_NN) on every tier; spares of every body are made ahead; a play-time build
  at most every 2 s (0.5 s for job people).
- **Following:** the full body follows its walker with a smoothed speed; runs when 4 m behind; set down again if 6 m off.
- **Detail by distance:** hand/foot fitting off past 22 m, pose updates every 2nd/3rd/4th tick farther out or out of view,
  shadows only within 10 m.
- **Clerks** have their own body in their chain's uniform.

## 11. What each act looks like (city_crowd.cpp `clip_of`, city_ped_takes.cpp: about 120 old clip names mapped to Mixamo takes)

| Act | Old clip | On the full body today |
|---|---|---|
| walk / jog / sprint (also formal, briefcase, phone, talking, carrying, hurt walk) | Walk, Jog, Sprint variants | NEW (walk only: the talk and hurt walks are not shown) |
| stand / wait (8 kinds: idle, arms folded, look round, phone, text, smoke, bored, seller) | by look | NEW (own idle) |
| sit / drink | seat takes (6 kinds), chat with his group, seated gestures | NEW own seated takes (9 takes, phone call/text; desk: typing only at a computer) |
| sit on the ground, beg (ask, thanks) | GroundSit, Kneeling_Pointing | COPY |
| lie on back / front | IdleToLay, LayToIdle | COPY |
| phone call / text / angry call | TalkingPhone, Texting, phone_angry | NEW with a phone |
| film | Tablet + a phone | COPY (the phone is hidden under the copy) |
| window, shelter, stare | LookAround, FoldArms, Surprise | NEW |
| duck | Crouch | COPY |
| talk / chat | Idle_Talking (7 takes), the line's gesture | NEW (no gesture) |
| nod, no, argue, hug, give, wave | Yes, No, Angry, Shaking_Hands, Give, Waving | COPY |
| at a door | Interact | NEW (just stands) |
| watching a show, cheering | FoldArms / LookAround, Celebration | COPY |
| getting up from anything | the matching exit clip | COPY (from a seat: own take) |
| fight (section 15) | Punching, Hook, Fighting_Idle, Head_Hit ... | COPY |
| car dodge | Dodge_L/R | COPY |
| swimming | Swim_Fwd / Swim_Idle | not known on new bodies |
| every job (section 7) | the job's clips in turn | COPY |

## 12. Shops and rooms (city_shops.cpp, room_people.json: 191 rooms, 1,103 seats in 100 rooms, 33 chains)

- **Alive:** up to 4 rooms within 45 m of the camera (rooms wake at 120 m). A room that goes away removes its people.
- **Clerk** behind the till, in the chain's uniform or the room's own cast (police desk, clinics); greets newcomers
  (wave), talks before a sale, thanks after.
- **Customers:** at most 2 at a time, one every 8-18 s: in at the door, browse 1-2 shelves (4-9 s each), queue (or wait
  1.1 m behind), talk, pay (clerk shows, customer gives, clerk gives, customer takes), out, back to the street.
  Shelves on the clerk's side of the counter are never used.
- **Sitters:** a third of the seats (1-4) filled when the room opens, 30-120 s each; in food and drink rooms 60% of paying
  customers sit 25-75 s. Seats measured from the furniture (height, backrest, panels); typing only at a computer; desk
  chairs sat on from the side; the room's own floor height.
- **You can talk** to the clerk, customers and sitters.
- **You can buy:** stand at the queue spot of a free clerk: BUY / SATIN AL; price by shop kind (coffee $4, bread $3, meal
  $9, drink $6, shirt $20, shoes $35, else $5); not enough money: the clerk shakes his head.
- Doors open for people. A purchase screen hook exists but is off.

## 13. Talking (city_talk.cpp, talk.json)

- **Prompt** "Talk · Konuş [E]" within 2 m of anyone walking, standing or in a shop (not fleeing).
- **Refusals:** a grudge ("busy" + head shake); groups often refuse ("private"); joggers ("Sorry, I'm running!"); fewer
  accept early, late or in rain. A refusal leaves a 24-hour grudge.
- **Accepted:** he and his group stop and face you; you wave; "Hi again!" if you met recently.
- **Three choices:** ask the way to the nearest named shop, ask about your mission (or a hint: job, food, sights), or small
  talk (how are you, time, weekday, what are you doing, beach, cafe).
- **You say it** with the microphone (GodotSpeech, English) or typing; 3 misses ends it. Answers give directions relative to
  the camera with minutes; the talk ends after 6 topics, or by chance, with a "cut" grudge.
- **Memory** of who you met and who is cross with you, saved with the game.
- **Voices:** 8 cast voices (4 men, 4 women) by look; whole-line or segment clips; captions in English with a Turkish
  helper line; gestures chosen from the words (wave, yes, no, ask, thanks, point, angry, secret, unsure, sorry, joy) on
  him and on you; seated people answer from their seat.
- **19 overheard group conversations** (2-3 lines) by street zone and group kind; voiced within 25 m, captioned within 8 m.
- **Barks** (9 kinds, 6 takes per voice): greet, complain, scared, angry, hit, pain, call police, photos, run over; within
  35 m, at most 3 at once, never the same take twice running.

## 14. Noticing you, getting out of your way, touching

**No reaction uses a view cone or a line of sight** (reader C across every reaction; checked in `ped_life.cpp runner_near`:
only your speed and direction, never his facing): everything is distance, at most "ahead on my path" or "ahead on your
path". This is the "hyper aware even when we are behind them".

| Reaction | Trigger |
|---|---|
| you are in his way | you are 0-3 m ahead on his path: he slows and steps aside; after 1 s blocked he complains ("Hey") |
| you run at him | you move over 3 m/s and he is 0.5-11 m ahead **on your line**, whatever way he faces: he steps to the pavement edge and glances; 1 in 3 says "Hey" |
| noticing you | you stand within 3 m of a standing person for 1 s: he turns to look 2-4 s (not again for 15 s) |
| bump capsules | the 12 nearest within 8 m are solid to you |
| a touch (ragdoll reactions, on in the game) | within 0.55 m: a brush (he leans, looks at you, 1 in 3 complains), a stagger (his own ragdoll, steps, arms out), or a fall and get up (on his back or front); seated people only brush; at most 3 ragdolls; you feel it too (slowed, a hit take) |
| the old shove (only when the ragdoll reactions are off) | first: tells you off or stares; again within 2 min: half hit back and knock you back |

## 15. Fights and confrontation

- **You fight someone** (F, J/click, or the phone): lock onto the nearest adult within 10 m; he goes on with his day until
  hit; then he steps in, hits (55%), sidesteps (30%), dodges your punches (35%). He takes 4 blows, you 8. KO: he falls and
  walks hurt 40 s; you down: frozen until you get up. Each blow raises an alarm and a police incident; 1 in 4 lone men
  within 14 m joins in against you. Ends past 25 m.
- **Road rage:** a car you hit stops, its driver gets out and yells; if you are on foot and seen (or within 40 m) he runs at
  you (4.6 m/s) and fights; drive 60 m away for 4 s (hit and run) and he gives up; two drivers fight each other.
- **Street fights between people** (about 1 meeting in 80): 6.5 s of blows in turns, the last one a real push; onlookers
  stop, one films, one calls; alarm, police incident, helpers.
- **The ranter** (section 7) is the only "racist" person: he shouts at nobody in particular, has **no lines or voice and
  never targets you**. **Nobody confronts you unprovoked.**

## 16. Beggars, askers, givers

- Beggars ask when you are within 5 m; passers-by give coins. **You cannot give, and beggars never come to you or speak.**
- Missionaries and flyer people work only on passers-by, never on you.

## 17. Fear, sounds, filming

- **Alarm** (your blows, fast car hits, cyclists thrown, street fights, shots, muggings, car theft): within 8 m people
  duck; beyond 12 m, 45% stand and stare / film / call the police; the rest flee at 3.3 m/s, 1 in 10 scream.
- **Sounds:** crashes, shots, falls: half of walkers stop and look 3-8 s (some film, some duck); jets: most stop and look up;
  horns: a glance (**but nothing calls it: people never hear horns**).
- **Guns** (test gun only): people down the line cower or put hands up, then run; a shot calls the police and panics drivers.
- **Filming** shows on new bodies without a phone (the phone is hidden under the copy).

## 18. Cars and people

- **Dodging:** a car that will reach him within 2 s: he jumps aside and comes back. A fast car passing close sends a
  "look out" (nothing uses it).
- **Hit by a car:** the body falls (ragdoll); hits over 8 m/s keep him down. With the old body (not the game's setting): an
  alarm, a police incident, helpers, and he stays down until a medic comes. **With the ragdoll reactions (the game's
  setting) a car hit raises no alarm, no incident, no helpers, no ambulance** (a gap).
- **You run over:** over 2.5 m/s you are knocked onto the bonnet and frozen until up; slower, a hit and a push.
- **Your car rides over people lying down** (wheels lift up to 0.45 m).
- **Drivers see people:** walkers on the road, at unsignalled crossings, the road works and you on foot are handed to the
  traffic every step (120 people within 160 m); drivers yield when they can stop comfortably, react after 0.9-1.3 s,
  remember 4 people; honk at people standing in the way.
- **Buses** drop and pick up people at stops.

## 19. The hurt, helpers, ambulance, death

- **Helpers:** the 1-2 nearest lone walkers within 28 m run over; one kneels, one phones; they leave when he is up.
- **Ambulance:** a badly hurt person still down after 10 s: an ambulance comes (siren, lights), pulls over, the crew does
  CPR, he gets up and walks; they drive off.
- **Nobody dies** (the code says so). No death for anyone.

## 20. Police and the law (city_law.cpp)

- **Witnesses:** a police car within 60 m or an officer within 40 m sees it at once; otherwise more than 1 person within
  35 m reports it 7 s later (by distance only).
- **Stars** 1-5 (a blow or a car taken 1, a hard hit or a shot 2, a cop +1); lost when unseen 12+6 x stars s and 60 m away.
- **Police cars** (as many as stars, up to 4) with sirens; officers run at you and aim; **BUSTED** within 1.35 m: a fine,
  stars cleared.
- **Foot patrols** (2) walk a beat round you; while wanted they aim and follow but never arrest.
- **Muggings** every ~150 s: a man threatens a lone walker, runs; the police come, catch him, he kneels, he is taken away.
- **Car theft:** the robbed driver runs, calls the police.

## 21. Sound

- The **city's whole sound bed** (surf, gulls, birds, crickets, wind, traffic hum, rain, zone sounds, jets, helicopters)
  is made by the crowd and reads the crowd's hour, rain and sea.
- The crowd's own murmur at the 2 nearest talking groups within 22 m.
- Only the player has footsteps (no crowd body does).

## 22. Things you named that are not in the code

| You asked for | In the code |
|---|---|
| reactions | yes (sections 14-19) |
| beggars with funny signs | yes (section 6) |
| cleaners | yes: street sweepers, window cleaners (section 7) |
| road works | yes: the sewer crew with cones; also linemen and kerb painters (section 7) |
| marches | **no** (searched native/src for march, protest, parade, demonstration: nothing) |
| protests | **no** |
| racist people who confront us | **only the ranter**, who never targets you, has no lines or voice |

## 23. What else depends on the crowd (if it is deleted, these break or must be stubbed)

| System | What it takes from the crowd | Without the crowd |
|---|---|---|
| Shops (CityShops) | every person in a shop is a crowd actor | no shop life, no buying |
| The game (CityGame) | law and shops are made only if a crowd exists; the start place uses the crowd's pavements | no law, no shops, **a new game does not set you down** |
| HUD / phone map | pavements and crossings, shops and your home, BUY | the map shows roads only, no BUY |
| Talk (CityTalk) | reads the crowd's people directly; all its events | no talking, voices, captions or barks |
| Law (CityLaw) | crimes, witnesses, officers and paramedics are crowd people | no police, wanted level, ambulance or muggings |
| The player | his footsteps and the ambience are made by the crowd; fights, being run over, bench seats, bump capsules; drivers see him only through the crowd | **cars drive through you on foot**, no fights, no bench sitting, no sound bed |
| Traffic | people, crossings, road works and you are handed to drivers; hit drivers, thrown cyclists, bus passengers come back through the crowd | drivers see nobody, no road works, empty bikes, hit drivers never appear, empty buses |
| Your car | riding over bodies; hijack passengers join the crowd | no riding over bodies |
| Sky | the hour, jets ("people look up") | the hour stuck at 12 |
| Ambience | made only by the crowd | **no ambient sound at all** |
| Rooms | the crowd's bodies open doors | doors still open for you |
| The old figure (CityPed) | also **your** hidden figure, the bike rider and the old car driver | keep until those are rebuilt |
| Data and tools | places.bin, spots.bin (people_places.cpp), far/middle figures (people_bake.cpp), the walk graph (street_build.cpp), room_people.gd, make_people*.gd | crowd-only, except the map reads the walk graph |
| Tests | 37 of 64 in tests/people, 11 in tests/traffic, 6 in tests/game use the crowd | they fail |

## 24. Faults and oddities found while reading (for the rebuild: do not copy these)

1. **No view cone anywhere** (section 14): people react to you behind their backs.
2. **Car hits under the ragdoll setting raise no alarm, police, helpers or ambulance** (section 18).
3. **People never hear horns:** nothing calls it.
4. The "look out" shout from a fast car has no listener.
5. **0 cafe seats** in today's data: street cafe sitting never happens.
6. **Pose copy hides things in hands:** filming shows no phone.
7. **Many acts are only on the hidden old figure:** the fight, road rage and shove-reaction moves, the walk-and-talk, the
   hurt walk, talk gestures (reader B, inferred, not run).
8. A multi-take loop always plays its first take for most people (`set_variant` never called, e.g. every jogger alike).
9. Group leaders never get lone life rolls (code and its comment disagree).
10. Residents' bodies can fall through to ordinary street bodies (a male night worker, a female beggar), maybe the "business
    people are begging with signs" (unsure).
11. A hobo in rain at night stands at a bench for 10-20 min (he may not sit in rain).
12. Only about 53 hand-made rooms are rolled out of the 191 rooms with people data; room_people.gd writes at most 10 seats a
    room but the file has rooms with up to 100 (source unclear).
13. `service` and `staff_look` in room_people.json are read by nothing.
14. A cook can be cast as a clerk in a room with no staff cast (seen on your phone 1 Dec: the permits office); clerks of
    rooms without a chain or cast use whatever body the pool gives.
15. Shop people vanish when their room goes out of the 4 nearest (no walking out).

## 25. Not checked

- What the new body itself plays for its own acts (in native/traversal, not read for this list).
- Whether a standing new body turns to face what it reacts to (onlookers, talk, a fight).
- Swimming with new bodies; the player's own footsteps on the new body; the player's pay moves on the new body.
- The hijack fight-back passenger (in the traversal car code).
