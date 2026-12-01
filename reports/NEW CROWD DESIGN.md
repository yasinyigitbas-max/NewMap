# The new crowd: design (for Yasin's approval)

1 Dec 2026, claude/perf-2x. Built from reports/NPC FEATURE LIST.md (what the people do today, all kept) and
reports/NPC ADDITIONS PROPOSAL.md (all kept, Yasin: "keep all").

## 0. What is already decided (Yasin's words)

- **Rebuild from scratch:** "what if we stop correcting it, erase it entirely and make them from scratch ... i want a proper
  job done"; "cant we delete it entirely after taking a full list of features, leave only the player in the world, then
  remake everything?"; "cost is irrelevant".
- **Features identical, code new:** "i want the FEATURES identical to the old code, but with entirely new code", plus every
  addition.
- **No old figures:** "getting rid of rocketbox people for good"; animations from the new catalogue first, then UAL on the
  new skeleton, then Kimodo; "we dont pay twice for one npc".
- **Smarter:** "they are hyper aware of the player now ... clumping at points and some borders, tourists shouldnt be able
  to go to the vault of a bank and those chefs shouldnt be behind the counters etc. we need much better logic for npcs."
- How the work is done stays as always: one step at a time, a plan and his go, numbers and pictures, he judges, commit
  and push each step, hand-made data (no generators), derived data baked from the branch, the target phone class
  Snapdragon 685.

## 1. Principles (each is checked automatically, section 8)

1. **One person, one identity for life:** look, body, role, home ground, routine, memory of the player. Drawn by exactly
   one tier at a time. A body is never handed to another person, and nobody changes look in view.
2. **Nobody appears or disappears in view.** People come from doors, round corners out of view, or are already at their
   places; they leave the same ways.
3. **People know only what they perceive:** they see in front of them (a view cone, not through walls) and hear sounds by
   loudness. Nothing reacts to the player behind its back unless it heard him.
4. **Every place has rules:** who may enter (public, staff only, private) and how many fit (a bench seats 2, a door mouth
   holds 1, a kerb holds a queue).
5. **Every act has a real animation on the new body.** No pose copying. An act with no take yet is not used until its
   take exists (it is not faked with another).
6. **Budgets are fixed first and measured on the phone at every step** (section 4).
7. **The same people in the same places at the same hours:** the clerk, the hobo, the lifeguard, your neighbours. A
   person who leaves and comes back soon is the same person.

## 2. Phase 0: the cut (only the player left in the world)

**Kept as reference:** a git tag `crowd-v1-final` on the last commit with the old crowd: every line stays readable.

**Deleted** (about 14,000 lines): the crowd (city_crowd*.cpp/.h), its brain (ped_crowd, ped_goals, ped_life, ped_party,
ped_inl, ped_places), the old hidden figures for the crowd (city_ped*, trav_mirror, ped_body), the crowd's reactions
(city_react, city_crowd_react), shops' people (city_shops), the law's people (city_law), the far/middle crowd drawing.

**Moved out of the crowd first, so the game still works with only the player:**

| Today the crowd does | After the cut |
|---|---|
| makes the whole sound bed (surf, gulls, wind, rain, traffic hum, jets) | the game makes it (a new owner) |
| keeps the hour, weekday and rain | a game clock (sky, traffic, shops, sound read it) |
| finds where a new game sets you down | the walk graph directly |
| lets cars knock you down on foot | the traffic gives its car boxes to you directly |
| gives you footsteps | you |
| finds the benches you can sit on | the places data directly |
| gives the phone map its pavements and shops | the walk graph and the rooms index directly |
| shows drivers that you are on the road | you, directly to the traffic |
| makes the police and shops exist at all | the game makes them; they wait empty until their phase |

**Off until their phase:** shop people, police and wanted level, talking to people, bus passengers, road works, cyclists
(already off).

**Your hidden old figure** (used today for the bike riding pose and the car door path) stays until phase 11 rebuilds
those on the new body; then all Rocketbox models and old clips are deleted.

Check: the game starts with no errors, you can walk, drive, sit on a bench, be knocked down by a car, see the map, hear
the city. Pictures and a phone run.

## 3. How the new crowd is built

Twelve parts, each small and with one job. C++ in `native/src/people/` (new folder).

1. **Clock and calendar:** time, weekday, weather; the calendar of events (Crows match days: one weekday evening and one
   weekend afternoon a week; marches; protests; the market; weddings; fire drills).
2. **What the city is** (read-only data, loaded once):
   - the walk graph: pavements, crossings, signals (streets.bin, checked before reuse);
   - places and spots: benches, doors, stops, beach, park, job spots (places.bin, spots.bin, checked; the 0 cafe seats
     fixed);
   - rooms: the rooms index, room_people.json, **and new access areas per room** (public floor, behind the counter,
     kitchen, back room, vault), written by hand in the room scripts;
   - **event places, new, written by hand:** the stadium's gates and the fans' streets, march routes, protest spots (city
     hall, the courthouse, the beach), **the ferry landing for every Navy event** (Yasin: "navy events happen on the ferry
     landing, because the base will never be added"), the market square, the church steps.
   - **The Crows** (Yasin): black and white; the crest is an angry crow's face (scarves, shirts, flags, the stadium).
   - **The stadium** (st_stadium): metal doors on both sides; the fans use the one nearer the road (Yasin).
3. **The people register:** every person's identity (id, look, body, sex, role, home ground, routine, memory of you) and
   state (where, heading, speed, what he is doing, what he perceives). Fixed size (about 400), no memory made while playing.
4. **The population director** (4 times a second): how many people should be round you (density x hour x zone x
   events), brings them in only out of view, removes them only out of view; keeps a short memory of who lives and works
   where, so the same people come back.
5. **Routines and activities** (the brain, 20 times a second near you, slower far away): each person's routine for the
   hour (errands, his job's round, going home, an event) becomes a list of activities (go there, use that place, do this
   for so long), which reactions can interrupt.
6. **Getting about:** routes on the walk graph; crossings with the traffic's own signal clock; keeping right; personal
   space; **reserving a place before going to it** (no clumping: if a bench or a shop front is full he goes elsewhere or
   waits farther off); **access areas respected** (only staff behind counters, nobody in vaults or kitchens unless they
   work there, homes private).
7. **Perception:** a view cone (about 110 degrees, about 25 m by day, 12 m at night; near people also check walls); hearing
   by loudness (your running steps 4 m, a shout 15 m, a horn 25 m, a crash 60 m, a shot 120 m, a jet 150 m). Everything
   that reacts to you goes through this.
8. **Reactions and social life:** fear (duck, flee, scream), curiosity (stare, watch, film, call the police), meeting
   people (wave, chat, hug, quarrel, a rare fight), helping the hurt, getting out of your way **when they see or hear
   you**, being touched (brush, stagger, fall: the new body's ragdoll), memory of what you did to them.
9. **Encounters** (rare things that come to you, each with its own rarity budget, hours and zones): racists who confront
   you, muggers, a pickpocket, a lost tourist asking the way, someone asking the time, a beggar asking for a coin, a
   petitioner, a survey taker, a fan on match days, a neighbour who knows you, someone dropping a wallet. Each a short
   A1 English exchange with choices.
10. **Events director:** runs the calendar's scenes: match days, marches, protests, the market, night life, the wedding,
    the fire drill, campus hours, rush hours, beach life. It brings the participants, reserves streets and spots, tells
    the traffic (closed roads, cones), brings police.
11. **Services for the rest of the game:** shops (staff and customers are people with roles inside rooms), the law
    (witnesses through perception; incidents; officers, paramedics, muggers are people), talking (who you talk to,
    holding and facing them), the traffic (people on the road, at crossings, road works, closures), your car (bodies on
    the ground), you (bump capsules, touches).
12. **How people are drawn:** far cards, middle figures, near full bodies (the new traversal bodies). One person per body;
    every body made ahead (no hitch); fades on every hand-over, seated people included; detail by distance. Each act
    maps to a take in the new catalogue.

Each frame: clock, then the director, then the brain, getting about, perception, then the drawing.

## 4. Budgets (the target is the Snapdragon 685; a frame at 30 fps is 33 ms)

**Correction (Yasin asked: "the new budgets cost more than the old ones, or am i mistaken?").** He was right to ask: the
first version set budgets for the phone next to today's numbers measured on the PC, and the phone is several times slower,
so they could not be compared and looked larger. Corrected: **the old crowd's cost is measured on the same phone first,
and the new crowd must cost less than it, never more.**

- **Phase 0, before the cut:** the old crowd measured on your Redmi in one fixed street scene (the Crown Cafe pavement, 10:00,
  200 people, 8 near bodies): its thinking, its near bodies, its drawing, its memory, its hitches. That is the baseline.
- **The new crowd's ceilings** in the same scene on the same phone:

| What | Ceiling |
|---|---|
| The crowd's thinking (brain, getting about, perception, director) | at most **half** of the old crowd's |
| Each near full body | at most the old crowd's per body (no hidden old figure under it any more) |
| Middle and far | at most the old crowd's (2 draw calls) |
| Hitches | none over 50 ms |
| Memory | less than the old (Rocketbox's 134 MB gone at the end) |

The ceilings are **per person** (the thinking per person, the cost per full body), so the larger crowd of section 5 must still
cost less per person than the old one. Then scaled to the Snapdragon 685 (confirmed on a 685 phone if one can be found). If a ceiling is missed: fewer near
bodies or a slower brain far away, never a worse look near you.

## 5. The rules in numbers (first values, tuned with your eyes)

- **Seeing you:** in the cone and not behind a wall. **Hearing you:** running within 4 m, shouting within 15 m. Someone who
  neither sees nor hears you does not move for you: you step round him or bump him (a brush, as now).
- **Personal space:** 0.45 m walking, 0.6 m standing; groups closer. **Places hold so many:** a bench 2-3 (its seats), a door
  mouth 1, a shop front 3, a kerb queue 6, a bus stop 8, a stage audience 12; full means go elsewhere or wait farther.
- **Areas:** public (pavements, shop floors, parks, beach), staff (behind counters, kitchens, back rooms, vaults, the stage),
  private (homes, offices' back). A person may enter only his kinds: a clerk his counter, a cook his kitchen, a guard the
  vault door; tourists and customers public only.
- **Staff from the trade:** each room's staff by its kind and chain (a permits office gets clerks, a cafe baristas, a
  kitchen cooks); uniforms as now.
- **How many people (Yasin: "do we match or exceed gta4? if yes, keep if not increase, if we far exceed, trim down").**
  GTA IV has no official figure; taken apart by modders (popctl, GitHub gutbash/popctl), it keeps **up to 120 people in
  full detail** (111 seen at most in play) **and up to 150 light far people**, about 270 in all. Today we have **200 people**
  (near GTA IV's total, below it) and **8 full bodies** (far below its 120; our middle figures, animated and drawn in one
  batch, stand in for GTA IV's lower-detail near people). Target, as far as the phone budget allows: **about 270 people
  round you** (GTA IV's total) and **as many full bodies near you as the budget allows, from 8 up to 16**, the middle
  figures covering the rest within 30-40 m. If the Snapdragon 685 cannot carry it, the count stays at 200 and we say so.
- **Variety:** no two people in view with the same body; sizes 0.95-1.05; clothes colours; paces 0.95-1.30 m/s.
- **Rarity (Yasin's numbers; a game day is about 4 hours of play, from the HUD clock in his 1 Dec screenshots):**
  - **a racist confrontation and a mugging: each at least once every 3 game days** ("every 3 days or less"), at a random
    moment within that, only on foot; muggers mostly at night in the gritty area;
  - **beaten, they come back:** a racist or a mugger you beat returns **a week later (7 game days) with more people**
    (Yasin: "if we beat either, they should come back a week later with more people with them"): 2-3 with him the first
    time; beaten again, one more the next time, up to 5 (the growth is my proposal);
  - **a lost tourist: at most once a game day**;
  - a pickpocket at most once a game day; people asking the time every 10-20 minutes of play in busy streets;
  - each can be turned off in the settings.

## 6. Animations

- Every act in both lists gets a take on the new body, from the new catalogue first, then UAL fitted to the new skeleton,
  then Kimodo, as you set.
- First job of phase 1: **an inventory of the library** (what takes exist today) against every act in the two lists, and
  the list of takes to make: seated gestures, ground sitting, lying, begging, each job's work, cheering, chanting, marching,
  placards, playing music, fishing, threatening, giving money, cowering, directing traffic, and the others. You order the
  missing ones; until a take exists its act is not used.
- Things held are shown (phones, signs, placards, flags, boxes, instruments, umbrellas, scarves).

## 7. Build order (each phase: plan and your go, build, checks, pictures, commit; phone runs marked P)

| Phase | What | Done when |
|---|---|---|
| 0 | The old crowd measured on the phone (the baseline, section 4), then the cut (section 2) | baseline recorded; only you in the city, everything else working, no errors (P) |
| 1 | Register, director, walking on pavements and crossings, drawn as middle and far figures; the animation inventory | density by hour right, nobody appears in view, no overlaps, crossings obeyed, under budget |
| 2 | Near full bodies, tiers, hand-overs, variety | no popping, no same look in view, feet on the ground (P) |
| 3 | Places and stays: benches, beach, bus stops, shelter, doors, swimming; seating rules from 1 Dec | nobody inside a seat, no clumping |
| 4 | Perception, personal space, reactions: fear, sounds (horns too), car dodging, touching and ragdolls | no reaction without seeing or hearing |
| 5 | Groups, meetings, conversations, talking to people again, shouts | you can talk to anyone as before |
| 6 | Shops and rooms with access areas, staff from the trade, buying | no customer behind a counter, no cook at a desk (P) |
| 7 | Residents (beggars with signs, night corners) and all jobs: the 29 of today and the 18 new | every job at its place and hours |
| 8 | Police and the law, cars and the hurt (helpers, ambulance), fights (yours, street fights, road rage) | a car hit always brings people and help |
| 9 | Events: Crows match days, marches, protests, market, night life, wedding, fire drill, campus, rush hours, beach life (P) | each event seen once in a test run |
| 10 | Encounters with you (racists, muggers, pickpocket, lost tourist, time, beggar coin, petitions, survey, fans, neighbours, dropped wallet) with their lines in A1 English and Turkish help | each encounter played once, rarity counted |
| 11 | You without the old figure (bike riding, car door on the new body); delete all Rocketbox models and old clips | nothing old in the build (P) |
| 12 | The phone pass: budgets on the Redmi and for the Snapdragon 685 (P) | every budget met |

## 8. Checks every phase runs (counted, must be 0 unless said)

People appearing or vanishing in view; bodies overlapping; bodies inside furniture, walls or the ground; feet off the ground
by more than 3 cm; stuck over 10 s; turning on the spot; the same look twice in view; a reaction to you without seeing or
hearing you; anyone in an area not his; a place over its count; errors at start; frame cost over budget.

## 9. Questions

Answered (Yasin, 1 Dec):
1. **Navy events:** on the ferry landing; the base will never be added.
2. **The Crows:** black and white, the crest an angry crow's face.
3. **Rarity:** racists and muggers at least once every 3 game days, back a week later with more people when beaten; a lost
   tourist at most once a game day.
4. **Budgets:** the new crowd must cost less than the old on the same phone (section 4, corrected).

Answered later (Yasin, 1 Dec):
5. **Talking:** "is the system written in c plus plus and efficient? if yes, keep, if not, rewrite." It is C++ (city_talk.cpp);
   each frame it makes one pass over the people with simple distance sums to find who is within 2 m, places up to 5
   sound players, and scans for shouts every 0.35 s; its text work runs only during a conversation. **Kept**; only its link
   to the people is rewritten (it reads the old crowd's arrays directly today). Its own timer goes into the phase 0 phone
   baseline.
6. **How many people:** section 5 (GTA IV's numbers; about 270 people and 8 to 16 full bodies as the budget allows).
7. **The stadium:** the metal doors nearer the road.
