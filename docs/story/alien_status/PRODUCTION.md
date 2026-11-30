# ALIEN STATUS: production

Yasin, 30 Nov: "Sounds fine so far. I think we can start the production." The story (the bible, the four mission
files, the open world, love, the places) and the screenplay of the prologue and chapter 1 are approved as the base.
Then, the same day: "can you request an independent check on the story work you did before i commit to spending
100 more dollars on meshy and elevenlabs?" The review (`REVIEW_30NOV.md`) and its answers (`DECISIONS.md`) come
first; this plan follows them.

## What exists today (on `claude/perf-2x`)
The city, its 53 rooms and the home, traffic, the crowd with its acts and cast, CityTalk (with GodotSpeech in
`city_talk.h`), CityLaw (stars, busted), CityPhone, CityShops (clerks, buying), cars in and out, the player's
traversal, the gun holds and the fist fight.
**Not there yet:** any story or mission system, cutscenes, Say It on the story path, captions with Turkish, the
voice lines, the old job minigames and the alien dream (the Report), the hero picker, state and saving for the
story, melee holds, throws, stars four and five. (`native/src/city_game.h` says so too: "story, economy, needs,
lessons, the phone ... are left out".)

## The order (Yasin's rule after the review)
1. **Fix the story** (`DECISIONS.md` into every file), then a second review.
2. **Buy only what 1.1 needs:** the bodies on the "safe to buy" list that 1.1 uses ({H} both, the courier and the
   thief are generic), and 1.1's voices.
3. **Record 1.1 only, play it on the Redmi, then lock the script.** What the play shows wrong is fixed in the
   script before anything else is recorded.
4. **Then record the rest** of the prologue and chapter 1, then chapters 2 to 4, each locked before its recording.

## The plan: a vertical slice first
**1.1 WELCOME HOME, played end to end** (the door, the tour, dinner on the phone, the courier, the thief chase,
the tape behind {H}'s door). It is small, it is all on existing places (home, 10th St, the alleys), and it needs
every system the rest of the game needs once: a mission, cutscenes, Say It, captions, voices, a chase, a phone
call, a scare, a save. When 1.1 plays well on the phone, the same pieces carry the other missions.

## The work, in packages
Runtime code is C++ (house rule) in `native/src/`, each package its own branch off `claude/perf-2x`.

| # | Package | What done looks like | Where it runs | Needs |
|---|---|---|---|---|
| 1 | **Story runtime and state** (`STATE.md`) | the day and chapter in the save; the event log; the flags; missions with start, steps, checkpoints, fail, end and medals; saving at mission ends, at bed and from the phone; the letter markers (H, S, F, W, $, green) on the map and the HUD; giver dialogue to start one | code, cloud | - |
| 2 | **The director** (`CUTSCENES.md` section 2) | the seven step kinds (shot, place, move, clip, say, prop, world) read from a data file per cut; hold to skip; starts and ends in the player's camera | code, cloud | 1 |
| 3 | **Say It and captions** | a line said (or typed, or tapped) picks the choice; the speech recogniser's grammar per beat (GodotSpeech in `city_talk.h`: the lines on offer and their short forms); captions in English with Turkish under them; *"Slowly, please."* replays slower; the voice take plays; the microphone asked for once (no means tapping, and 1.1's tape plays the hero's take) | code, cloud (the recogniser on the phone: Yasin's PC) | 1 |
| 4 | **Voices** | the cast's voices made in ElevenLabs Voice Design from `script/README.md`, one voice per speaker (no doubles for named people); the script normalised to the README's tags first (at most three a line; direction in italics; wordless sounds as SFX ids; WALLA split by voice); **1.1 first**, then the rest of the prologue and chapter 1 once the script is locked | cloud, if the ElevenLabs key is set up there; Yasin decides where | the locked script |
| 5 | **The hero picker and the two heroes** | "Who tells your story?" picks Alan (`player_v4`) or Ellen (`player_f1`, being made) and *who catches your eye*; everything the player does works on both | code + the female hero session | the female hero |
| 6 | **Clips** (`script/CLIPS_P_CH1.md`, `CUTSCENES.md` section 5) | Batch 4's ~45 acting clips baked for both heroes; the Kimodo takes ordered and baked (42 in all, 1.1's first); the Mixamo clips downloaded | Kimodo and bakes: cloud. Mixamo: Yasin's PC | 5 for Ellen's bake |
| 7 | **Sets and props** (`PLACES.md` section 4) | the standard office (a locked room: Yasin's unlock first); the interrogation room, the camp yard and the inside of the ship (their build specs are in the screenplay); the computer on the study desk; {H}'s desk, printer, forms and tape recorder; the small boat and the light tower at the sea wall; the buoy line; Iffy Lube's bay doors and the pawn shop's hatch opening; later the barge and its screen, the patrol boat, the camp across the bay | city-kit sessions (the interiors rules) | Yasin's unlocks |
| 8 | **Bodies and the named cast in rooms** (`LOOKS.md`) | the new Meshy bodies from their look sheets, prompted in plain clothes, outfits as skins; people with their own bodies, voices and places (the `staff_cast` system): {H} at home (Emma and Jack, from 1.1), Mr. Dunn and Sam at 6 Seven, the bartender, Finch on his deck | code + Meshy for bodies | 1 |
| 9 | **Story art in the game** | the birds (perch, head turn, the green eye), Goo, the puddle, the ship: from `claude/story-art`, within the phone budget | code, cloud | the art session |
| 10 | **The old minigames and the Report** | the job minigames (conveyor, spot the problem first) and the alien dream with its scramble, ported from the old game; the Report cut down (three pictures at most, one scramble, skippable) | code, cloud | 1, 3 |
| 11 | **The later bodies** | Rhodes, Vince, Hale (Kate, Nate) and Marlow (Gina, Gino): not needed for chapter 1 (Rhodes and Hale from 2.6, Vince from 3.5, Marlow from 3.3) | cloud (Meshy) | credits |
| 12 | **Weapons and melee** | the melee holds and swings (bat, crowbar, golf club, knife) from Mixamo's swings with the prop attached; the polymer pistol's hold; buying at Big Bang; taking a weapon off a person; orders at gunpoint and their reactions; no friendly fire on the story path; key people knocked down, never killed | code | 1, 6 |
| 13 | **Throwables** | a throw (release, arc, landing), the molotov's bottle and fire, what Ivan throws; its clip | code | 6 |
| 14 | **Stars four and five, the Hum meter** | Harbor Systems' vans and men (four stars, and a full Hum meter); the chasing helicopter and the bridge shut (five); the Hum meter filling with Goo's green words where people can see and draining as you walk away | code | 1 |
| 15 | **Races** | a race track from a list of points on the real roads; the co-driver's calls a second ahead (voice takes per call); the opponents; slips (win the car, lose yours to Ivan's list) | code | 1, 4 |
| 16 | **The sea and the horror games** | the buoy line and the one-in-ten roll; the shark cut; the barge, its screen and the three gated visits; the six bird horror games and the bird that cannot die | code + sets | 1, 7, 9 |
| 17 | **Music and sound** | the music cues per mission and per state (calm, chase, fight, the Report, the sea going quiet); the SFX ids (Zib's chirps and clicks, gasps, grunts, the birds, the hum of the ship, the tape's hiss) named like the voice takes | cloud (music: Yasin's pick) | 2 |
| 18 | **Turkish captions** | a Turkish line for every new English line (about 400 for the prologue and chapter 1, more later), checked by a Turkish speaker; the 290 old lines keep their old translations | cloud + a reader | 4 |
| 19 | **Testing and QA** | every package measured on the Redmi before it is called done (the budgets in the skills); a playthrough of the slice by Yasin; a list of what was tried and what broke (`STATE.md`'s choices, every branch of 1.1) | Yasin's PC and phone | each package |

**For the 1.1 slice:** 1, 2, 3, 4 (only 1.1's lines), 5 (Alan is enough to start), 6 (only 1.1's clips), 8 ({H};
the courier and the thief wear generic bodies), 17 and 18 for 1.1's lines. 7, 9, 10 and the rest of 8 follow for
the rest of chapter 1; 11 to 16 for chapters 2 to 4.

## The data formats
- **Director steps:** one JSON file per cut, `cuts/<cut id>.json` (e.g. `cuts/1.1-2.json`): a list of steps, each
  `{kind, actor, mark, clip, line, prop, world, wait}` with only the fields its kind uses.
- **Missions:** one JSON file per mission, `missions/<id>.json`: giver, opens (flags and day), beats in order (CUT
  ids and PLAY steps), checkpoints, fail rules, medals, what it sets (`STATE.md`).
- **Lines:** one table, `lines.csv`: line id, speaker, the English as sent to ElevenLabs (tags in), the caption
  (tags out), the Turkish caption, the take file, `old` or `old pattern`.
- **Take naming:** `<line id>_<SPEAKER>.mp3` (`P2-012_GUARD.mp3`); a line with versions gets one take per version
  (`1.1-014_EMMA.mp3`, `1.1-014_JACK.mp3`; the hero's `_ALAN` and `_ELLEN`). SFX: `<line id>_SFX.ogg`. Walla:
  `WALLA_<scene>_<voice>.mp3`.
- **The speech grammar:** per PLAY beat, the lines on offer and their accepted short forms (*"Pizza."* for *"Yes, I
  do. I like pizza."*), generated from `lines.csv`.

## The counts (after the fix pass, 30 Nov)
- **Meshy bodies:** 25 new (`LOOKS.md`), 18 of them for the prologue and chapter 1; the rest of the people wear the
  47 generic bodies in their own skins. At about 41 credits a body (the review's rate) that is about 1,030 credits,
  about 1,300 with redos; the chapter 1 part about 740, about 950 with redos. Outfits are skins, not bodies.
- **Kimodo takes:** 42 (16 for chapter 1 in `script/CLIPS_P_CH1.md`, 26 in `CUTSCENES.md` section 5), all
  empty-handed and one person each; the ones that need no floor or a piece of furniture are flagged.
- **Voices:** about 39 for the prologue and chapter 1 (the two heroes and 37 others, Zib as SFX), about 60 for the
  whole game; small parts in later chapters may share a voice with a small part from another chapter, never with a
  named person.
- **The 177 old recorded lines** (Yasin's call): proposal, re-record them with the new cast.

## Rules for every package (Yasin's, and what went wrong before)
- Each session is briefed with an exact list of what to make, what is out, and to re-read the story from
  `origin/story/alien-status` before each new piece (DECISIONS.md first); if the story does not ask for it, list
  it, do not make it.
- When the story changes, every running session it touches is told at once.
- Phone first: every package is measured on the Redmi before it is called done (the budgets in the skills).
- A locked room or piece changes only with Yasin's word, then it is rebuilt, checked and relocked.
- Commit and push after every step; named paths only.
