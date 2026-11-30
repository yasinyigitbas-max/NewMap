# The story

## Current: *Alien Status* (working title): `alien_status/`
**Approved for production by Yasin on 30 Nov** ("Sounds fine so far. I think we can start the production."), then
reviewed before any money was spent (Yasin: "can you request an independent check on the story work you did before
i commit to spending 100 more dollars on meshy and elevenlabs?").

**Read in this order:**
1. `alien_status/DECISIONS.md`: the answers to the review. **It wins over every other file.**
2. `alien_status/REVIEW_30NOV.md`: the independent review (30 Nov) and its gaps.
3. `alien_status/BIBLE.md`, then the four `MISSIONS_*.md` files, then `OPEN_WORLD.md`, `ROMANCE.md`,
   `PLACES.md` and `CUTSCENES.md` (the cutscenes mapped to the clips that exist, and the 42 Kimodo takes).
4. `alien_status/LOOKS.md` (a look sheet for every new body, and who wears which generic body) and
   `alien_status/STATE.md` (the event log, the flags, checkpoints and saving).
5. `alien_status/PRODUCTION.md`: the plan and its order (record 1.1 only, play it, then lock the script).
6. `alien_status/script/`: the prologue and chapter 1 beat by beat, every line with its ElevenLabs tags.

Yasin, 28 Nov: "check coronado source and its story first, then adapt it to work with the map ... make it much more
game like. this is an english learning game, but it shouldn't make it that obvious and play like a real and great game
first", and: "disregard the new map drafts".

This is the old game's own story (the camp, the gate, the flatmate, the job, the aliens, Goo, fired, the argument,
the hospital drive) kept in its order, set in the new map's real places, and rebuilt as missions:
- **Kept:** the old people, events and jokes; about 290 of the old lines word for word (checked against
  `i18n/strings.csv`, the camp playthrough and the dream data); the old job minigames and the old alien dream
  with its past-tense scramble (now the nightly Report: short, skippable, and not the save).
- **Changed:** no lesson screens, quizzes, grammar names or "let me check my phone" on the story path. English is how
  you act: you say a thing and it happens.
- **Version 2 (28 Nov, Yasin: "i want it to play much more like gta"):** 39 missions and about 115 cutscenes; five
  wanted stars, busted and wasted; taking cars; races; eleven hobby clubs; strangers in every neighbourhood; the birds
  (the cameras of a show called ALIEN STATUS, unkillable, six horror games) and the bird watcher; sharks nine times in
  ten past the buoys and the crew's barge with its painted sky the tenth.
- **29-30 Nov (Yasin: "remove the alien weapons and only use the weapons existing in the game" and "one male and
  female character premade"):** the game's own weapons come in one by one (fists, bat, crowbar, pistols from Big Bang
  Firearms, sawn-off, SMG, shotgun, molotovs, rifle; golf club and knife in the open world), and shouting an order at
  gunpoint works (*Drop it! Get down!*). Orla pays in wet dollars from the sea that only the pawn shop takes. Goo's
  words stay. No character creator: two premade heroes, and Sal misreads ALIEN on the file as Alan or Ellen.
- **Love (30 Nov, Yasin: "Add at least 3 love interests into the story for both genders", then "keep them at 3 at
  most flatmate included"):** three love interests, the housemate one of them, each as a woman and a man ({H} the
  housemate, Lt. Kate / Nate Hale, Gina / Gino Marlow). Mia ({F}, the same for both heroes) and Ivan are friends.
  Dates both ways, yes and no, eating out, the cinema, billiards, gifts both ways. `alien_status/ROMANCE.md`.
- **The places** (30 Nov, Yasin: "rewire the story to the new indoor places and map"): indoors, only the 53
  hand-made rooms and home, each named by its room id; everything else outdoors, checked on the map. What is still
  to build is listed for Yasin: `alien_status/PLACES.md` section 4. The release is at the Ferry Landing; there is no
  base gate.
- **The fix pass (30 Nov, after the review):** the alien rules (a TV crew, 413 bird cameras, the barge and its
  screen), one calendar, the money (Vince is the landlord), the cast (Dani merged into Ivan; Harbor Systems in place
  of "Navy men" in every fight), no faces, look sheets, state and saving. `alien_status/DECISIONS.md`.
- **New:** chapters 3 and 4, made from what the old story left open (the officer's tests, the rent, Grace, Ivan, the
  locked room, the aliens' return), and new people: Commander Rhodes, Vince Marlow, Walter Finch, Lt. Hale and Gina /
  Gino Marlow.

## Dead drafts: do not use
Everything below this line is **dead**. It was set aside on 28 Nov, was not used for *Alien Status*, and must not be
used for anything now: not for scenes, places, lines, names or levels. It is kept only as history.
- `STORY_BIBLE.md`, `CEFR_MAP.md`, `SCRIPT_0_PROLOGUE_ACT1.md` to `SCRIPT_5_ACT5_EPILOGUE.md`, `MUSIC.md`,
  `NEW_LOCATIONS.md` (version A, *The Long Way Round*)
- `long_way_round_a1/`, `wish_you_were_here/`, `version_b/`, `version_c/`, `first_gear/`

## (Dead) Set aside: *The Long Way Round*, A1 edition: `long_way_round_a1/`
Yasin, 20 Nov: "fit the A1 syllabus to your first draft with my scenario … use as few non-existing places and props as
possible, our game has many locations now".

This is Version A (Yasin's own beats in Yasin's order) rebuilt for A1:
- **Shape:** four acts, 23 missions.
- **Lines:** every player line is A1.
- **The climax:** the mayday is all A1 ("There is a fire. There are twelve people. We need help.").
- **Places:** every scene is set in a place already in the city: the Harbor Office, the Navy Gatehouse, Shoal, Hillcrest
  Terraces, Hilltop Market, the library, The Fish House, Island Legal Aid, Island Laundry, Ocean Travel, the Villager
  Theatre, The Crown & Anchor, the Ferry Landing, the courthouse, and more.
- **Still to build:** the flat interior, one interview room, three motel rooms, a burned state for The Fish House and a
  few small props (BIBLE.md section 8).

Start with `long_way_round_a1/BIBLE.md`, then `A1_MAP.md`.

## (Dead) Also A1: *Wish You Were Here*: `wish_you_were_here/`
Yasin, after reading A, B and C: "we aim language starters, and no one can reach B2 in 25 hours from zero." The game
now covers **A1 only** (A2 is the sequel or the post-game), and Yasin asked for an entirely new story designed for
that.

The new story:
- The hero comes to Coronado to find their missing sibling, Ari, and becomes a delivery rider in Ari's jacket.
- Ari's postcards, written in A1 English, are a trail across the island.
- The rider job is an A1 job: names, numbers, addresses, *Here you are*, repeated at every door.
- The finale is a night of twelve deliveries.
- The confrontation is won by a hundred riders each saying one small true sentence.

Start with `wish_you_were_here/BIBLE.md`, then `A1_MAP.md` (the rules for every player line).

## (Dead) Earlier: three versions that climb to B2 (kept for their scenes and ideas, not for their level)
Yasin asked (20 Nov 2026) for the old game's story rewritten as a real game that also teaches English, plus two more
versions of the designer's own. All three:
- follow the same rules: voice is the verb, the Word Fog with the word > sentence > syntax translation tiers, optional
  phone lessons, needs tied to the plot, any hero;
- follow the same CEFR path (`CEFR_MAP.md`, Pre-A1 to B2, mission by mission);
- use the same island.

(Dead: none of these is to be picked or mixed now.)

| | **A: The Long Way Round** | **B: Lost Signal** | **C: The Grand** |
|---|---|---|---|
| Built from | Yasin's outline (camp interview, taxi, flatmate, first job, hospital drive) | The designer's idea | The designer's idea |
| Genre | Crime drama with comedy | Noir mystery | Ensemble heist comedy with heart |
| The hero | Pulled out of the sea, owes the smuggler who brought them | A ship's cook's mate, the only witness to a man going overboard | A newcomer at the bottom of a 100-year-old hotel's laundry |
| Why English is the story | The villain is the only one who speaks your language; English is the way out | A 76-second recording on your phone; each act's English unlocks new words, then a new clue | English is the crew's only shared language; the plan is written in it; the pay slip's small print is the crime |
| Climax | A mayday radio call in English on a sinking boat, then the testimony in court | A confrontation on the same deck at 2 a.m., heard live by the Coast Guard; the last clean layer of the tape | A gala-night vault heist in front of 600 guests, run by your voice from inside a locked vault |
| Tone | Darker; the most emotional | Tense, clever, a puzzle | Warmest and funniest |
| Best feature | The mediation mechanic (you translate between two people and choose how) | Grammar twists: a structure you learn changes the meaning of a line you heard hours ago | A team of thirteen, recruited across the whole island |
| Files | `STORY_BIBLE.md`, `CEFR_MAP.md`, `SCRIPT_*.md`, `MUSIC.md`, `NEW_LOCATIONS.md` | `version_b/` | `version_c/` |

Notes:
- B repeats two of A's character shapes: the warm villain who speaks your language, and the retired radio expert. If B
  is chosen, it may be worth changing them so it doesn't feel like A.
- B fixes the hero's job as a cook, so the job perks of A and C don't apply.
- B and C were written by two writers in parallel from the designer's brief. Nobody has read them end to end yet.
- Music cue ids: A uses `MUS-xx`, C uses `MUS-Cxx`, B has its own list in `version_b/MUSIC.md`.
