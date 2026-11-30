# ALIEN STATUS: production

Yasin, 30 Nov: "Sounds fine so far. I think we can start the production." The story (the bible, the four mission
files, the open world, love, the places) and the screenplay of the prologue and chapter 1 are approved as the base.

## What exists today (on `claude/perf-2x`)
The city, its 53 rooms and the home, traffic, the crowd with its acts and cast, CityTalk, CityLaw (stars, busted),
CityPhone, CityShops (clerks, buying), cars in and out, the player's traversal, the gun holds and the fist fight.
**Not there yet:** any story or mission system, cutscenes, Say It on the story path, captions with Turkish, the
voice lines, the old job minigames and the alien dream (the Report), the hero picker. (`native/src/city_game.h`
says so too: "story, economy, needs, lessons, the phone ... are left out".)

## The plan: a vertical slice first
**1.1 WELCOME HOME, played end to end** (the door, the tour, dinner on the phone, the courier, the thief chase,
the tape behind {H}'s door). It is small, it is all on existing places (home, 10th St, the alleys), and it needs
every system the rest of the game needs once: a mission, cutscenes, Say It, captions, voices, a chase, a phone
call, a scare. When 1.1 plays well on the phone, the same pieces carry the other missions.

## The work, in packages
Runtime code is C++ (house rule) in `native/src/`, each package its own branch off `claude/perf-2x`.

| # | Package | What done looks like | Where it runs | Needs |
|---|---|---|---|---|
| 1 | **Story runtime** | the day and chapter in the save; missions with start, steps, fail, end and medals; the letter markers (H, S, F, W, $, green) on the map and the HUD; giver dialogue to start one | code, cloud | - |
| 2 | **The director** (`CUTSCENES.md` section 2) | the seven step kinds (shot, place, move, clip, say, prop, world) read from a data file per cut; hold to skip; starts and ends in the player's camera | code, cloud | 1 |
| 3 | **Say It and captions** | a line said (or typed, or tapped) picks the choice; captions in English with Turkish under them; *"Slowly, please."* replays slower; the voice take plays | code, cloud (the speech recogniser on the phone: Yasin's PC) | 1 |
| 4 | **Voices** | the cast's voices made in ElevenLabs Voice Design from `script/README.md`; the prologue and chapter 1 rendered with their tags (about 520 lines, more with versions), named by line id | cloud, if the ElevenLabs key is set up there; Yasin decides where | - |
| 5 | **The hero picker and the two heroes** | "Who tells your story?" picks Alan (`player_v4`) or Ellen (`player_f1`, being made); everything the player does works on both | code + the female hero session | the female hero |
| 6 | **Clips** (`script/CLIPS_P_CH1.md`) | Batch 4's ~45 acting clips baked for both heroes; 16 new Kimodo takes ordered and baked; 4 Mixamo clips downloaded | Kimodo and bakes: cloud. Mixamo: Yasin's PC | 5 for Ellen's bake |
| 7 | **Sets and props** (`PLACES.md` section 4) | the standard office; the camp yard, the interrogation room and the inside of the ship (their build specs are in the screenplay); the computer on the study desk; the small boat at the sea wall; the buoy line; Iffy Lube's bay doors and the pawn shop's hatch opening | city-kit sessions (the interiors rules) | - |
| 8 | **Named cast in rooms** | {H} at home (Emma and Jack: the housemate is also a love interest, needed from 1.1), Mr. Dunn and Sam at 6 Seven, the bartender, Finch on his deck: people with their own bodies, voices and places (the `staff_cast` system) | code + Meshy for bodies | 1 |
| 9 | **Story art in the game** | the birds (perch, head turn, the green eye), Goo, the puddle, the ship: from `claude/story-art`, within the phone budget | code, cloud | the art session |
| 10 | **The old minigames and the Report** | the job minigames (conveyor, spot the problem first) and the alien dream with its scramble, ported from the old game | code, cloud | 1, 3 |
| 11 | **The other love interests' and the friends' bodies** | the friends {F} (Mia, Leo) and Dani / Danny: four Meshy bodies, needed for chapter 1 (1.3, 1.4); Hale (Kate, Nate) and Marlow (Gina, Gino): four more, not needed for chapter 1 (Hale from 2.6, Marlow from 3.3) | cloud (Meshy) | credits |

**For the 1.1 slice:** 1, 2, 3, 4 (only 1.1's lines), 5 (Alan is enough to start), 6 (only 1.1's clips), 8 ({H}, the
courier, the thief). 7, 9, 10 and the friends' half of 11 follow for the rest of chapter 1; Hale and Marlow wait for chapters 2 and 3.

## Rules for every package (Yasin's, and what went wrong before)
- Each session is briefed with an exact list of what to make, what is out, and to re-read the story from
  `origin/story/alien-status` before each new piece; if the story does not ask for it, list it, do not make it.
- When the story changes, every running session it touches is told at once.
- Phone first: every package is measured on the Redmi before it is called done (the budgets in the skills).
- Commit and push after every step; named paths only.
