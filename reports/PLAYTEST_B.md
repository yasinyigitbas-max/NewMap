# Play test R11, package B: the crowd's decisions (30 Nov 2026)

Branch `claude/gifted-feynman-zyciac` (from `claude/perf-2x` 25a200d2). Yasin's problems 1, 2, 4, 9, 12 (where), 17, 19,
20, 28 and 32 of `reports/PLAYTEST_R11.md`. His words are the spec; GTA IV / V is the standard he means.

Part 1 is the rules, written before anything was built. Part 2 (below, filled in as each step lands) is what was
built, the checks (each failing before and passing after), the cost, and what was not checked.

## What was found in the code (why each problem happens)

| # | Yasin | Cause found |
|---|---|---|
| 1 | "kept turning s w n e without ever moving forward or trying to evade eachother" | A walker held by somebody shuffles: every half second a 6 cm side step to the other side (`free_move`), and on the pavement his place across it swings between both edges and the middle (`walk_line`, side places tried in turn). The full body faces the way its walker's point moves (`city_crowd_trav.cpp`), so each shuffle turns the body round on the spot. Nobody gives way; after 9-20 s one turns back and the next one is held by him. |
| 2 | "carbon copy npcs everywhere ... that tourist and guy in different color variants" | A body is picked from the cast by the walker's hash only, with no look at who is near. A round with one body per sex gives every one of them the same body: the tourist (only `npc_47`), the missionaries (two by two, the office men: only `npc_16`, the two white shirts of shot 02). A group's companions take the leader's round, so a tourist couple is two `npc_47`s. |
| 4 | "these didnt even turn around, no speaking either, just standing still" | When a group's leader stops for anything but a chat (a call, a window, a wait), his people stand round him with nothing to do (`follow`: act none). Nobody ever looks at the player. Only the one group nearest the player speaks, and only after a 20-40 s pause. |
| 9 | "tourist behind the counter" | Browse spots of `room_people.json` include shelves and fridges on the staff's side of the counter; a customer is sent to them. |
| 12 | "beggar in the cinema ... maybe outside" | A beggar's spot (and a guard's, a smoker's, a window cleaner's, a goer's) is the building's door point itself, 5 m off the pavement: the door's threshold, which the room's interior begins at. |
| 17 | "5 people are waiting in front of the door ... doing nothing" | Everybody going into one door walks to the same point. The first stands 1.2 s in it; the others are held by him and by each other, shuffle (problem 1), give up after 14 s, walk back to the pavement, choose the same door again. Smokers and people out of the rain stand ON the door point too. |
| 19 | "shop keepers dont interact with shoppers at all" | The clerk only moves while a customer pays (four 1.4 s moves). He never looks at anybody who comes in, never greets, never turns to the one at his counter; a customer who is not at the till spot never gets served. |
| 20 | "there isnt any logic behind which npc spawns where" | The body is picked by hash among all of a zone's roles; who comes out of which door has no link to what the building is. |
| 28 | "people still snap in and out of existance in front of us" | People are taken away when their 200 m cell unloads or when they pass the despawn ring, wherever the camera looks; a walker going in at a door vanishes a metre before it; some appear at the view's edge or behind a group in view. |
| 32 | "crowds dont react to jet sounds ... only when i run over someone" | The jet's hook reaches only people walking on a pavement's line within 60 m of the camera's point, and only 45 % of those; anybody standing, sitting, at work or in a group ignores it. Nothing at all hears a horn, a crash it did not see, a shot far off, or the player running at them. |

## Part 1: the rules

### 1. Who may appear at which kind of place, at which hour

| Place | Who | Hours |
|---|---|---|
| quiet streets (homes) | residents of every age; parents; elderly; gardeners at hose reels; couriers and postmen | 6-23, most at 7-9 and 16-19 |
| ordinary streets | shoppers, workers on their way, couples, families | 6-24 |
| busy streets, the centre, the strip | shoppers, office people, tourists, performers, missionaries, flyer handers, police on foot, smokers at bar and shop doors | all day; office people 7:30-9, 12-13, 17-18:30 |
| the promenade | tourists, joggers, families, beach goers, performers, vendors | 7-23 |
| the gritty and industrial streets (J-G Ave, 3rd-5th St) | workers, mechanics, hobos, the rough; never tourists, performers, missionaries or office people | workers on their shifts, hobos 7-22 |
| landmarks and churches | tourists (in twos and threes), guards, beggars beside the door, churchgoers on Sunday | landmark 9-19, church Sun 8:30-12 |
| beach | beach goers, lifeguards | 8-19, dry |
| parks | walkers, the elderly, parents, grounds workers | 7-21 |
| night corners | night workers | 21-5 |
| a door | only whoever goes in or comes out of it, and out of a shop: someone who went in (the shop keeps who) | the building's hours |
| inside a shop | its clerk behind the counter, its customers in front of it, its sitters at its seats; nobody else | the shop's hours |

- **Body by role.** A round's body is its own (the cast's `job_*` tags). A round's COMPANIONS (the tourist's partner, the
  missionary's partner) are bodies of that street, never the same body as their leader.
- **A uniform only on duty.** Police only as patrol or at the police desk; clerks only behind their counter or walking to
  or from work.

### 2. Who may go where

- **Never behind a counter.** A customer's spots are on the customer's side of the till or counter (more than 0.2 m
  past the line through the middle of the counter on the clerk's side, within 1.6 m of the till across); a shelf behind the counter is
  the clerk's.
- **Never into a building that is not his place.** Only doors of shops (open), homes (their people), offices, schools,
  churches, warehouses, hospitals, each by its own people at its hours. A round that stops at a building waits OUTSIDE it.
- **Never in a doorway.** Anybody who stops at a door that he is not going through stands beside it: 1.4 m out from the
  door point toward the street and 1.3 m to its side, against the wall (a beggar, a guard, a smoker, a window cleaner,
  somebody out of the rain).
- **Going in at a door is one at a time, without a queue in the door.** When somebody is in the doorway, the next one
  waits beside it (a step to the side, not in front), then goes. Nobody stands in a doorway longer than the moment it
  takes to open the door (1.2 s).
- **Never in the player's path.** Nobody stops to stand (a call, a window, a chat, a meeting) within 2 m in front of the
  player or across a door or a crossing's mouth. Somebody walking at him steps aside in good time (from 4 m, not 3).

### 3. What each person does when nothing happens

- **Walks somewhere for a reason**: an errand (a shop, a bench, a bus stop, a cafe, home), his round's next stop, or a
  block or two of wandering round his home ground. Never stands without a reason.
- **Talks to his company.** A group that stands (the leader stopped for anything) faces inward and talks: everyone's act
  is a chat, the leader turns to face his people. The group nearest the player says its lines aloud (already so); while a
  line is said, the speaker shows the talk.
- **Looks round.** Somebody standing alone looks round now and then (look-round clip), and turns to look at the player
  when the player comes within 3 m and stays there more than a second (GTA: people look at you), for 2-4 s, then back.
- **Never shuffles.** Somebody held by another body stays where he is facing his way, or makes ONE deliberate side step
  to the side that has room and keeps it; he does not step left and right in turn. If he is held for 6 s he gives way:
  steps to the edge he is on and lets the other pass, or turns back.

### 4. What they notice and how each kind of person reacts

| What | Within | Reaction (by who he is: fixed by his own hash, so the same person always reacts the same way) |
|---|---|---|
| a low jet (`CitySky`) | 150 m of its path | almost everybody looks up and after it (2.5-5 s): walkers stop, people standing turn to it, groups too; a few (one in eight) flinch first (duck, a second); one in ten films it; a few say something ("Whoa!") |
| a horn | 25 m | those in front of the car look at it a moment; somebody on the road steps back |
| a crash | 60 m | as the jet, longer; near ones (< 15 m) flinch, some run a few steps, some film, one in four calls for help |
| a shot | 80 m | near ones (< 15 m) duck, then run away from it; farther ones run; a few watch from far (> 30 m) and film; screams |
| the player running at them | 8 m ahead of him | they step aside early, turn to look after him; one in three complains ("Hey!") |
| the player shoving / hitting / running somebody over | (already so) | as now |
| somebody falling | 20 m | the nearest two or three stop and look (some film), one may go and help (already so for falls in a fight; now for every fall) |
| rain | everywhere | they hurry (x 1.15), umbrellas, a third shelter BESIDE a shop's door; nobody sits; groups too |

Every reaction ends: after it they go on with what they were doing (their goal is kept), so a reaction never leaves a
person standing for good.

### 5. How copies are kept apart

- A walker's body is chosen once, when he is first drawn, from the bodies that fit his role, place and hour, as now. Of
  those, he takes the one LEAST USED within 50 m of him (people already cast), ties broken by his own hash (so the same
  crowd still comes out the same).
- Nobody takes the body of anybody in his own group.
- If every fitting body is already within 50 m, the street's other bodies of his sex that fit the place are tried
  before a copy is accepted.
- Check: two people with the same body within 25 m of each other, both in view within 50 m of the camera: 0 where the
  cast has bodies enough (it has 23-24 of each sex).

### 6. How nobody appears or vanishes in view

- Nobody is set down (on a pavement, at a place, at work, out of a door of a building nobody watches) where the camera
  sees within 70 m, with a margin of a few degrees outside the screen's edge.
- Nobody is taken away where the camera sees within 70 m: not when he passes the far ring, not when his cell unloads (he
  stays until unseen or until 130 m), not when he is "too many".
- Going in at a door: he vanishes only once he is IN the door (on the door point), never a metre before it.
- Coming out of a door in view is allowed (he steps out of it); a bus too.
- Check: spawns and despawns that are not a door or a bus, in view within 70 m of the camera: 0.

## Part 2: what was built and the checks

(filled in as each step lands)
