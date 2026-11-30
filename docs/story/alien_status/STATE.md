# ALIEN STATUS: state and saving

Written 30 Nov for `DECISIONS.md` 12 (the review's A10: the story reads back the event log, choices, arrests and
who remembers you, and none of it was designed). This is the spec for package 1 (the story runtime,
`PRODUCTION.md`). It says what the game remembers, who reads it, where a mission restarts, and when the game saves.

Four rules first:
1. **The event log is the memory.** Everything the Report, the host sheets, the check-ins and the hearing say
   about your days is read from it, never written by hand per path.
2. **Flags are choices and facts**, set once, named here, read where listed. A replay from the phone never changes
   a flag (it can only win a better medal).
3. **Saving is never tied to the Report.** The game saves when you lie down, before the Report starts.
4. **Arrests are counted and read out, and never decide anything** (`BIBLE.md` 4.6).

## 1. The save file
| Part | What it holds |
|---|---|
| **header** | save version; the date and time saved; the slot; play time |
| **setup** | `hero` (alan, ellen); `eye` (women, men, both: picks the versions of {H}, Hale and Marlow); `help` (Turkish always, or only when asked: P2's question); `mic` (granted, refused) |
| **clock** | `day` (1 to 41, and on); `minute` of the day. The weekday is worked out: day 1 is a Wednesday, so Fridays are 10, 17, 24, 31, 38 |
| **place** | where you are (a room id or a map position), what you are driving, the car's colour (respray) |
| **money** | `cash`, `bank` (Wells Cargo), `wet` (Orla's notes not yet changed, at face value), `rent_paid_to` (the last day paid), `debts` (to Vince, on paper: yours, {H}'s) |
| **things** | weapons and ammo; the bottle-top pawn; feathers (six kinds); gifts received; the CREW jacket; cars in the garage (four places) |
| **Goo** | the words and lines you have used (a set, each with a count); Goo's size (1 to 5, worked out from the set); Goo's charge; the Hum meter |
| **counters** | `arrests`; `busted`; `wasted`; the highest star level; shifts worked per job; `late` per job (counted only from 2.2 on, except 1.5's first day); Reports played, clean, skipped; rent paid, missed |
| **missions** | each mission: locked, open, done; best medal; the hidden medals; the mission in progress and its checkpoint |
| **people** | section 4 |
| **flags** | section 3 |
| **log** | section 2 |

## 2. The event log
One entry for each thing that happened, appended by the system that did it (missions, CityLaw, CityShops, the
jobs, CityTalk, the cars, the clubs, the strangers). Forty days at about thirty entries a day is small: the log is
kept whole for the whole game.

**An entry:** `{day, minute, kind, what, where, who, line, weight, mission}`
- `kind`: one of the kinds below.
- `what`: a short id (`taxi`, `pizza`, `sailors`, `bus_33`).
- `where`: a room id (`ss_hs_b6`) or a map spot from `PLACES.md` section 3.
- `who`: the person ids involved (`H`, `sal`, `ivan`, a regular's id).
- `line`: the past-tense sentence it becomes, as tile ids with its trap (*I / took / the bus*, trap *taked*).
- `weight`: how much it matters for a picture (a story beat 5, a fight, chase, race or date 4, a shift 3, a
  stranger 3, shopping and eating 2, a ride 1).
- `mission`: the mission id, if it happened inside one.

| Kind | Example line (trap) | From |
|---|---|---|
| job | *I worked at 6 Seven.* (worken) | the old log |
| shop, fuel | *I bought a jacket.* (buyed) | the old log |
| ride, hitch, ferry | *I took the bus.* (taked) | the old log |
| home, talk, lesson | *I talked to Grace.* (talkt) | the old log |
| beach, swim | *I swam to the buoys.* (swimmed) | the old log |
| money | *I got my pay.* (getted) | the old log |
| eat | *I ate tacos.* (eated) | the old log |
| fight | *I fought three men.* (fighted) | new |
| chase | *I ran after a thief.* (runned); *I caught him.* (catched) | new |
| race | *I won a race.* (winned) | new |
| police | *The police caught me.* (catched) | new: busted |
| car | *I drove a red car.* (drived); *I stole a car.* (stealed) | new |
| bird | *I hit a bird.* (hitted); *I saw a bird.* (seed) | new |
| club | *I played darts.* | new |
| stranger | *I helped a woman.* | new |
| date | *We went to the cinema.* | new |
| gift | *I gave {H} a present.* | new |
| wasted | *I fell.* (falled) | new |
| story | a line from the mission file (*I drove to the hospital.*) | each mission's end |

### Who reads the log
1. **The Report** (every night from day 12; `OPEN_WORLD.md` section 3). Today's entries. Up to three pictures, the
   highest weight first, put back in time order for the player to sort; one of them becomes the scramble (the
   highest weight that has a trap pair). A date entry is always picked if there is one.
2. **The host sheets** (2.3, on {H}'s wall; Reyes's copy). One sheet per day from day 10, written the way {H}
   writes: no subject, short (*"Day 10. Likes pizza. Can say: there is, there are. A man took the dinner. Ran
   after him."*). Each sheet takes the day's story entries and flags (the food, the interview's answers, the bar
   night, early or late), and rings the **ENGLISH: 1 2 3 4 5** box from Goo's size that day (before Goo, from the
   number of different lines used). After 2.5, sheets are written only if `reports` is `write_good` (you choose
   what goes on them) or `jelly`; with `stop` they end.
3. **The check-ins** (2.6 day 20, 3.11 day 30). *"Tell me about your week"*: five pictures from the days since the
   last check-in, by weight. Then `arrests`, read aloud. Nothing turns on the number.
4. **The checkpoint in 4.3.** The officer reads `arrests` off the release paper; small, he lifts the tape; large, he
   whistles, and you drive through it. Either way you get to the dock.
5. **The hearing** (4.5). See section 5.
6. **The world.** Regulars and the people you robbed (section 4); the radio's *City Talk* mentions the week's
   loudest entry; the episode board backstage (the edge, visit 2) shows every mission with stars.

## 3. The flags
Named once here; the mission files use these names. Type: **b** yes or no, **c** a choice (the values listed),
**n** a number.

### Setup and the prologue
| Flag | Type | Set | Read |
|---|---|---|---|
| `hero` | c alan, ellen | P1 | everywhere (`{NAME}`, `{AGE}`, `{REAL}`) |
| `eye` | c women, men, both | P1, Settings | {H}, Hale, Marlow versions |
| `help` | c always, ask | P2 (*"Do you know English?"*) | captions |
| `mic` | c granted, refused | the first Say It | Say It; 1.1's tape plays your voice or the hero's take |
| `lina_bag` | c left, taken, returned | P2 (picked up), P3 (given back) | P3 (Lina ties your shoe), 2.2 (Lina waves at the motel desk), 3.4 |
| `camp_race_won` | b | P3 | medal; Ivan's first line in 2.7 |
| `camp_four_talked` | n 0 to 4 | P3 | 3.4 (who greets you first) |
| `pawn` | c kept, given | P3 (Yusuf gives it), 3.4 (*"This is your pawn."*) | 3.4, the attic shelf |
| `home_job` | c the old sectors | P5 (in Sal's taxi) | the quiet advantage (`OPEN_WORLD.md` 2), 4.5's tiles, E1 |
| `cup_man` | c gave, refused | P5 | 1.1's money line (*"I only have nineteen dollars..."* or twenty); the man remembers (a regular) |
| `road_rage` | c stayed, sorry, hit, took_car | P5 | stars; Sal's line in P5-4; the first host sheet if it was a fight |

### Chapter 1
| Flag | Type | Set | Read |
|---|---|---|---|
| `dinner` | c pizza, tacos | 1.1 | the host sheet (*"Likes pizza."*), 1.2's talk, L1, E1 |
| `courier_lines` | n true lines | 1.1 | medal |
| `heard_tape` | b | 1.1 | 2.3 ({H}: *"You heard it?"*) |
| `cv_can_drive` | b | 1.2 | 2.4's lines, 3.2's cones |
| `interview` | c passed, failed | 1.2 | 1.3 to 1.5 (with `failed`, Sam talks Mr. Dunn round: `job_probation`) |
| `job_probation` | b | 1.2 | Mr. Dunn's one line in 1.5; the host sheet |
| `pirate` | b (a silly answer given) | 1.2 | the host sheet (*"Told the manager he was a pirate."*) |
| `silly_answers` | n | 1.2 | the hidden medal |
| `helped_dead_car` | b | 1.2 | a regular (the woman with the dead car) |
| `can_surf` | b | 1.3 | Mia's lesson; F1 |
| `bar_drink` | c lemonade, iced_tea, beer | 1.4 | the ALIEN ID joke (beer) |
| `bar_night` | c talked, fought | 1.4 | stars; the host sheet; 1.5's alarm (ten past eight after a fight); the bat |
| `late_first_day` | b | 1.5 | 2.2 (*"And you were late on your first day too."*), 4.5 (Mr. Dunn's *"Late once. Once."* only if true) |
| `phone_at_work` | b | 1.5 | Mr. Dunn's note |
| `shoplifter_caught` | b | 1.5 | a day's pay; Sam's line; the host sheet (*"Caught a thief."*) |
| `rebel` | n tries | 1.6 | the hidden medal |
| `edge_open` | n 0 to 3 | 1 at chapter 1; 2 after W3; 3 after 4.4 | the sea's one in ten (`OPEN_WORLD.md` 10) |

### Chapter 2
| Flag | Type | Set | Read |
|---|---|---|---|
| `bird_hit_early` | b | a bird hit before W1 | Finch in W1 (*"You hit one? You hit one."*) |
| `finch_photos` | n | W1 | medal |
| `dunn_excuse` | c sick, jelly, strange_day | 2.2 | the host sheet; 2.6 (*"It says that here too."*) |
| `wrong_door` | b | 2.2 | medal |
| `sheet_taken` | b | 2.3 | the argument's last line |
| `dishes_washed` | b | 2.3, any day after | the last report (*"Washes the dishes. Now."*) |
| `close_to_h` | b (worked out: two good dates with {H} before 2.3) | 2.3 | the extra sheet; the bar starts hotter |
| `patrol` | c ran, stopped | 2.4 | stars; the host sheet |
| `nurse_answer` | c truth, kind_lie, wrong | 2.4 | {H}'s reaction; 2.5's sofa talk |
| `h_choice` | c forgive, end | 2.5 | ROMANCE; 3.5; 4.3; 4.5; E1 |
| `reports` | c stop, write_good, jelly | 2.5 | the host sheets; who reads the last one (4.5) |
| `pistol` | c service, polymer | 2.5 | the first gun |
| `told_reyes_jelly` | b | 2.6 | Reyes's file |

### Chapter 3
| Flag | Type | Set | Read |
|---|---|---|---|
| `licence` | b | 3.2 | driving with no licence (a star); 3.9 (clause nine) |
| `ivan_car` | c paid, night | 3.3 | `gina_met` with `paid`; the sawn-off |
| `gina_met` | b | 3.3 (paid) or 3.6 | Marlow can be dated; 3.5 (who reads clause nine) |
| `class_count` | n | 3.4 | the class is saved (ten or more) |
| `clause_nine_known` | c no, gina, mia | 3.5 | 3.9's passenger |
| `signed_after_fight` | b | 3.5 (refused first, then signed) | the morning after: your bags and {H}'s on the pavement, a new lock, and you sign on the doorstep |
| `lina_door` | c stood, paid, nothing | 3.6 | the fight with Dale; Lina in 3.10 and 4.3 |
| `runner_caught` | b | 3.6 | medal |
| `passenger_39` | c ivan, mia | 3.9 | clause nine: with `mia`, three sheets are torn (yours, {H}'s, Ivan's: `own_debt_gone`, `h_debt_gone`) and the Friday shifts end |
| `own_debt_gone` | b | 3.9 (Mia) or 3.10 | the rent |
| `gina_betrayed` | b | 3.10 | Marlow never speaks to you again; a week's rent ($280) off the next payment |
| `h_debt_gone` | b | 3.9 (Mia) or 3.10 | {H}'s sheet burned; the last report (*"There is no more Vince."*) |
| `rhodes_answer` | c no, think, yes | 3.11 | with `yes`, Goo is silent until 4.2 and 4.2-2 starts with Ivan's question |

### Chapter 4 and the end
| Flag | Type | Set | Read |
|---|---|---|---|
| `landing` | c bay, beach, ferry, docks | 4.1 | the way home (longer and louder off the bay) |
| `finch_member` | b | W4 | Finch on the radio (4.3); the Bird Club's last rank |
| `aliens` | c go, stay, ask | 4.4 | E1 |
| `hale_testifies` | b (worked out: Hale together and L2 done) | 4.5 | Hale on the stand with the buried report |

## 4. People
| Who | What is kept | Read |
|---|---|---|
| **{H}, Hale, Marlow** | `stage` (stranger, friend, date, together, ended); `good_dates`; the last date's day; asked too often (a cool-off); the places they liked; gifts given; their mission done (L1, L2, L3) | ROMANCE; the jealous scene; 4.3, 4.5, E1 |
| **Mia** | met (1.3); F1 done; `clause_nine_known` | races, F1, 3.9 |
| **Ivan** | friend (P3); his car back (3.3); I1 done | races, the list, 4.2 |
| **The camp four** | each story's step (Omar's permit, Lina's dress, Yusuf's post, Mei's form) | 3.4, 4.2, E1 |
| **Finch** | feathers sold; members (W4) | the Bird Club |
| **Regulars** | about twenty strangers, each `helped`, `robbed` or `lied_to`, and the step of their small story | their next lines; the bench at the hearing (helped regulars stand up) |
| **Mr. Dunn, Ms. Bell** | late days at their job; shifts | 2.2; 4.5's lines |

## 5. The hearing (4.5) reads
- **Rhodes's photographs** come from the log: the loudest public entries with green in them (*Look!* at the
  stadium, the beam on the beach, the pound gate). They are what he uses. They do not decide the day.
- **The last report**, read by {H} if `h_choice` is `forgive` and `reports` is not `stop`, otherwise by Reyes. It
  is built from milestones in the log and flags: *"Day 10. Likes pizza. Ran after a man for it."* (`dinner`, 1.1's
  chase); *"Day 11. Got a job."* (or *"Got a job. On probation."*); *"Day 14. Lost it. Got another one."*; *"Drove
  me to hospital. Had no licence."*; *"Got one."* (`licence`); *"Day 24. Paid the rent."*; *"There is no more
  Vince."* (`h_debt_gone`); *"Washes the dishes. Now."* (`dishes_washed`); *"English: five."* (Goo's size); *"This
  is my friend."*, crossed out with *"This is the person I love."* under it if {H} is together.
- **The witnesses** stand up by flags: Sal, Grace, Ivan and Finch always; Ms. Bell if you were never late at the
  library; Mr. Dunn always, and his *"Late once. Once."* only if `late_first_day`; Hale with `hale_testifies`; Mia,
  the camp four and every helped regular fill the benches. A full bench is the gold medal.
- **`arrests`** is read once, by Reyes, as a number. The day ends with **"Resident."** however large it is.

## 6. Mission checkpoints
- **Every PLAY beat in a mission file is a checkpoint** at its start (after the cut before it). Fail (wasted,
  busted, a timer, a person lost) and you start that beat again: health full, stars cleared, ammo and money as they
  were at the checkpoint. A cut you have seen can be held to skip.
- **A choice is never asked twice.** Once the beat after a choice has started, the choice is kept (2.5's sofa,
  3.11's offer, 4.4).
- **Timed runs** keep their clock at the checkpoint: 1.2's run to the interview and 2.2's nineteen minutes restart
  at the door with the time they had.
- **Long fights** have checkpoints inside them: 2.7 (after the hood, then the second wave), 3.10 (the roof, the
  shop, the safe), 4.3 (the dock is one fight of four minutes; the flight is four: off the water, the bridge, the
  helicopters, the island).
- **Quit inside a mission** and loading puts you at its last checkpoint.
- **Fail a mission outright** (give up from the phone) and it goes back to its letter on the map, with no flag set.
- **The interview cannot end the story** (1.2): failing sets `interview` to `failed`, and the story goes on.
- **Lateness** counts only from 2.2 on (1.5's first day is a flag, not a strike).

## 7. Saving
- **When the game saves by itself:** at the end of every mission (after its medal card); when you lie down in your
  bed, **before** the Report; when you get up in the morning (after the night, whether the Report was played,
  skipped or quit); when you wake from busted or wasted; at the start of each chapter (kept apart, for replays).
- **From the phone:** *Save* any time you are outside a mission, with no stars and not in a fight or a chase.
  Three slots and the automatic one.
- **The Report is not the save.** Quitting or skipping it loses only its pay; the night has already been saved.
- **Busted and wasted** never delete anything: you wake (the bench at the Police Front Desk, your bed, WARD 3) and
  the game saves there.
- **Replays** (from the phone, a finished mission) are played on a copy: medals are kept, flags and money are not.
- **The save version** is in the header; a new version of the game reads old saves and fills new flags with their
  defaults (`no`, `0`, or the first value listed).
