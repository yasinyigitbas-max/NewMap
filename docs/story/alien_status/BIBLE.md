# ALIEN STATUS (working title): story and game bible

The old Coronado story, adapted to the new map and rebuilt as an open-world action game.

- **Version 1** (28 Nov) for Yasin's brief: "check coronado source and its story first, then adapt it to work with
  the map ... make it much more game like. this is an english learning game, but it shouldn't make it that obvious
  and play like a real and great game first."
- **Version 2** (28 Nov, this one) for his notes on version 1: "i want it to play much more like gta. with lots of
  cut scenes and animations everywhere ... Birds are cameras that follow us ordered by aliens, nutjob bird watcher
  npc who warns us about them, birds are unkillable and give you horror minigames when attacked. Truman show reveal
  if someone tries to leave the island by swimming away ... once in every 10 times, in every 9 times the attempt
  should end with being eaten by sharks. Car races. Hobby clubs with mini games. random npc encounter everywhere in
  every neighborhood ... also job minigames and alien dream past tense sentence scrambles must be in it. sprinkle
  them into the story, add much more action like gta and rework it."
- **The fix pass** (30 Nov) after the independent review (`REVIEW_30NOV.md`): every answer is in `DECISIONS.md`,
  and this file follows it.

Built from the old game's own story (coronado-source: `story/`, `i18n/strings.csv`, `data/`) and the new map as it
is built. The earlier drafts in `docs/story/` are dead and were not used.

Files:
- `BIBLE.md`: this file.
- `DECISIONS.md`: the answers to the review. It wins over every other file.
- `MISSIONS_1_PROLOGUE_CH1.md` ... `MISSIONS_4_CH4_EPILOGUE.md`: every story mission, with its cutscenes.
- `OPEN_WORLD.md`: work, races, clubs, strangers, the birds, the sea, the nightly Report, things to find.
- `CUTSCENES.md`: how cutscenes are made, the clips they use, the custom takes they need.
- `ROMANCE.md`: the three love interests (the housemate one of them), dates, gifts, their missions.
- `PLACES.md`: where everything happens: the 53 rooms that open, home, the outdoors, what is still to build.
- `LOOKS.md`: a look sheet for every person who needs a new body, and who wears which generic body.
- `STATE.md`: the event log, the flags, mission checkpoints and saving.
- `PRODUCTION.md`: the build plan and its order.

---

## 1. The pitch

You crossed a border with no papers. They caught you on the docks of an island the night you landed, asked you
one question you could not answer (*"Who... are... you?"*), held you nine days in a camp across the bay and let
you off the camp's boat at the Ferry Landing with a phone, a room in a stranger's house and thirty days.

Your file says one word about you: **ALIEN.** A tired officer wrote it in the name box, and stamped it again
under STATUS.

Far away there is a television show about Earth. It has run for decades, and it is called **ALIEN STATUS**.
Coronado is one of its sets. Its cameras are the island's birds, 413 of them, set up by crews long before Orla's.
This season's crew is two tired travellers, **Orla** and **Zib**: new, on a small budget, with falling ratings.
Through the birds they read everything, the Navy's release files too. When your file came through with ALIEN in
the name box and under STATUS, it was a gift: an Earthling whose own government calls them an alien. *"We
travelled forty light years to take you. Only you."* `(old)` This season, only you. Nobody else on Earth has that
stamp.

On your third night in Coronado a green light fills your bedroom. They do not want to hurt you. Every night you
tell them your day, and it goes out as the voice of the episode. They pay in cash: wet old dollars. *"We found it.
It was in the sea."* No bank will take it. Only the pawn shop does, at forty cents on the dollar, and the pawn shop
belongs to the man who owns your house.

So you have a city to survive, bad money in your pocket and a gun shop on the gritty edge. A boss who fires you. A
housemate with a locked room. A landlord and loan shark who owns half the people you met in the camp. A Navy
commander who has seen the green light and hired his own men. A man in a van at the lookout who says the birds are
watching you.

He is right about the birds. And Orla and Zib want what you want: to stay, legally. Your case is how they learn.

## 2. The theme, in one line

**In the camp, English gave you orders. By the end, you give them.**

The first English you hear is commands (*Stop. Get down. Come here.*). The guns in your hand obey the same words:
aim at a man and say *"Drop it!"*, and he does. The last mission is the camp's morning sport flown in a spaceship.
And there are two kinds of alien on this island with the same problem: no papers, no words, a test coming.

## 3. What is kept from the old story

Same people, same order of events, same jokes. About 290 of the old lines are used word for word (marked
`(old)` in the mission files, checked against the old `strings.csv`, the camp playthrough and the dream data).

| Old game | Here |
|---|---|
| Ink sketches p1–p10 | Prologue. The sketch *"The journey was long and hard"* is now followed by a playable run. |
| Interrogation = character creation | P4, the night of the capture (day 1), a scene only: no creator. You have no English yet, so the name box stays empty, and the officer writes ALIEN in it. Its question comes back at the end. |
| The camp: Grace, the guard, Omar, Lina, Yusuf, Mei, the fight with Ivan | P3, days 2 to 9, one playable day; it ends with Grace's goodbye and the gate |
| *"Who tells your story?"* (narrator) | P1, and now it picks the hero (one of two premade people) and *who catches your eye* |
| Day 10 at the gate, the officer, the fast taxi driver, *"on Uncle Sam"* | P5, at the Crownado Ferry Landing (the camp's boat brings you across the bay). The officer's *"we will test you regularly"* is the clock: days 20, 30, 40. |
| The flat, the flatmate, the tour, pizza or tacos, the locked room, the strange noise | 1.1, in the brick house on 10th St. The locked room has an answer. |
| CV, bus, the interview with silly answers | 1.2 (fail it and you still start, on probation) |
| The café, QR pay, the friend (Mia) | 1.3 |
| ch1 drinks, ID under 21 | 1.4, a bar night that can turn into a brawl; the ID line is now the ALIEN ID joke |
| ch2 first work day, the boss's rules, Sam | 1.5 |
| **The job minigames** (triage, beat shift, conveyor, spot the problem, sentence stack) | Every work shift, as they were (OPEN_WORLD.md) |
| ch3 the abduction, goo in the ears, the display of power, the deal, the puddle game over | 1.6, explore and escape (no quiz) |
| **The alien dreams**: put the day in order, the past-tense sentence scramble with its trap tile, the right past form, *going to* | The Report, every night: short, skippable, and not the save |
| ch4 Goo school, *"Catch me!"* | 2.1, a rooftop chase |
| ch5 fired, the friend's call, the new job | 2.2 |
| ch6 the argument, the cut hand | 2.3 |
| ch7 the hospital drive, licence or no licence | 2.4 |
| ch8 *should*, the advice | 2.5, and the game's last choice |
| Taxi, hitchhiking, bus, delivery, ATM, shops, wardrobe, gym, cinema films, radio, library books, street talk, beggars | The open world |
| The 50 gold expressions | Things to collect and use |
| *"We put you back together. It took a long time."* | What Orla says every time you die |

**Gone from the story path:** forced lesson screens, *"Let me check my phone"*, *"Quick test!"* (it is *"So!"* now),
grammar names on any line or screen, certificates, the red flash. The lessons live in Goo School in the kitchen and
are never forced.

**New:** chapters 3 and 4, made of what the old story left open. New people: **Commander Rhodes** (Navy, and his
hired men from **Harbor Systems**), **Vince Marlow** (the landlord and loan shark), **Walter Finch** (the bird
watcher), **Lt. Kate / Nate Hale** and **Gina / Gino Marlow**. The birds. The edge of the sea.

## 4. How it plays

### 4.1 Rules of the house
1. **It is an action game.** A mission is: a cutscene, a drive, something that goes wrong, a fight or a chase, an
   escape, a cutscene. The island is open from the moment you leave the taxi.
2. **Chaos is allowed, and it does not decide the ending.** Take a car, start a fight, run from the police. The
   game does not punish you for playing it like GTA. **Arrests do not count at the hearing.** Nobody on this island
   stays dead (see 4.6).
3. **English is the controller, not the subject.** You say a word and a thing happens. Nobody stops the game to
   teach you. No lesson screen, no quiz, no grammar score, anywhere on the story path. Native speakers speak
   correct English everywhere.
4. **A wrong answer is a funny answer.** The world reacts and the scene goes on.
5. **Help is free.** Turkish under every line, always, for anyone who wants it.
6. **You are always ahead of someone.** The aliens, Ivan, the night class. What you survive by day you teach by
   night.

### 4.2 A mission
- Starts at a letter on the map. Givers: **H** housemate, **S** Sal, **F** the friend, **I** Ivan, **G** Grace,
  **O** the officer, **W** the bird watcher, **$** Vince, a green dot for the aliens.
- **Opens and closes with a cutscene**, and has one more wherever the mission turns. Cutscenes are short (20 to 60
  seconds), acted with the body clips we have, and always have something to look at besides talking: a car pulls
  up, a glass breaks, a bird lands. There are no faces: every beat is body acting (turning away, a hand on a
  shoulder, a step back, a wide shot). `CUTSCENES.md` has the rules and the clips.
- Small **in-world animations** carry the rest: getting in and out of cars, sitting, eating, phoning, paying,
  handing things over, pushing through a crowd. Nothing important happens to a character standing still.
- Ends on a card: bronze, silver, gold. Gold is style: *in time, no damage, first try, no help.* Replay from the
  phone (a replay never changes a choice: `STATE.md`).

### 4.3 Say It
- Every hero line is said into the microphone, as in the old game. Typing and tapping always work. The game asks
  for the microphone once; say no and everything still works by tapping.
- What you say matters: jobs, prices, friendships and fights turn on which line you pick, not how well you say it.
- In action, speech is a button with a timer: *"Stop!"*, *"Sorry!"*, *"Left or right?"*, *"Get in!"*
- **"Slowly, please."** works on everyone, forever (Sal teaches it in the first ten minutes: the old
  *"Heywelcomebackbuddy!"* joke). Two people in the game refuse to slow down. They are the villains.
- **The map marks what you understood.** People say where to go. If you got it, go. If you ask, or Goo translates,
  you get the pin. Getting there without asking is the gold medal, never the pass mark.

### 4.4 Goo (from chapter 2)
The green jelly teacher of old ch4 stays. Most of Goo lives in the kitchen sink. A drop lives in your ear.
- **The translator.** The Turkish under the line and the old three kinds of help (tap a word, the whole line,
  *why is it built like that*) now have a voice: *"Blub. He says: where to?"* In chapter 1 the same help comes
  from the officer's phone app.
- **The progress bar.** Goo eats words you *use*. Goo grows from a spoonful to the size of a cat. Bigger Goo
  makes bigger Goo tricks: each of Goo's words reaches further (4.5). Nothing else in the game shows your level.
- **A bad teacher.** Goo was grown from the grammar app on your phone and teaches like one: *"Class is not
  over!"* **Goo School** (the old lessons, by topic, never by grammar name) is always open and never needed.

### 4.5 Weapons and words
Yasin, 29 Nov: "remove the alien weapons and only use the weapons existing in the game, we got them now."

**The aliens do not pay in weapons.** Orla pays for your Reports in cash, wet old dollars off the sea floor
(*"We found it. It was in the sea."*), and sometimes in favours (Zib sends a bird to watch a door for you). You
buy guns and ammo at **Big Bang Firearms** (`bb_j4se`, on the gritty edge), from 2.5, with money from a bank or a
till: Big Bang will not touch Orla's wet notes. The rest you take from people who came to hurt you: Vince's men
carry pistols and sawn-offs, Rhodes's Harbor Systems men carry rifles. Taking a car at gunpoint is already in the
game.

| Weapon | In the game today | First in your hands |
|---|---|---|
| **Fists** | working: punches, blocks, being hit | P3, the fight with Ivan |
| **Baseball bat** | a prop in the city kit; **melee hold still to be built** | 1.4, from behind the bar of The Crown & Anchor |
| **Crowbar** | a prop; **melee hold still to be built**. Also opens shutters, clamps, crates and drain covers | 2.1, the construction site |
| **Service pistol** | working: hold, aim, shoot, reload | 2.5, Big Bang Firearms |
| **Polymer pistol** | a prop; **hold still to be built** (it can share the pistol's) | 2.5, Big Bang Firearms |
| **Sawn-off shotgun** | working | 3.3, taken from Vince's men at the pound |
| **SMG** | working | 3.7, Dale's, in the bank van |
| **Shotgun** | working | 3.9, taken from Dale at Iffy Lube |
| **Molotov** | a prop; **throw still to be built** | 4.2, made at Shoal (`sh_m_ne`) from soda bottles, pump fuel and rags |
| **Rifle** | working | 4.3, Finch's own, at the fuel dock |
| **Golf club** | a prop; **melee hold still to be built** | bought at Textbook Pawn & Loan `pw_j5sw` (it sells tools, bikes and guitars; there is no golf course) |
| **Knife** | a prop; **melee hold still to be built** | the kitchen job at Pizza Hurt `ph_ad5nw` (OPEN_WORLD.md) |

**Who you fight.** Criminals (Vince's men, thieves) and Rhodes's Harbor Systems men in white coveralls. Never the
police, never the real Navy. (One open question for Yasin: 1.4's bar night can still turn into a fist fight with
off-duty sailors, which `DECISIONS.md` 6 keeps and 8 rules out; it can always be talked down with *"It's on me."*)
**No friendly fire on the story path:** a shot that would hit a friend does not leave the gun.

**Say it as you aim.** Every gun fires with a button, like any game. But aim at a person and say an order, and
the order works. The words are the camp guard's:

| Say | What happens |
|---|---|
| **"Drop it!"** | they drop what they hold; you can pick it up |
| **"Get down!"** / **"Hands up!"** | they give up, on the ground or hands in the air, and are out of the fight |
| **"Stop!"** | someone running stops |
| **"Get out!"** | at a car window: the driver gets out and the car is yours |
| **"Go!"** | a hostage or a driver drives where you point |

A wrong word gets a funny answer and the scene goes on: *"Hands up!"* at a man already on the floor, and he waves;
*"Get out!"* at a man on foot, and he looks round for his car.

**Goo's words** are not weapons, and they work with anything or nothing in your hand: **"Open!"** (doors, gates,
car doors, shutters), **"Look!"** (a green blink that turns every head), **"Listen."** (hear through a wall or
across a square), **"Come here!"** (calls your car or bike). Late in the game: **"Puddle."** on yourself, to go
under a door, and **bird view**. As Goo grows, each word reaches further (OPEN_WORLD.md, section 4).

Goo's words leave a green glow. Too much green fills the **Hum meter**, and Harbor Systems comes.

### 4.6 Wanted, busted, wasted
The new game already has five stars, police cars, officers on foot and BUSTED. This adds the top end.

| Stars | Who comes | |
|---|---|---|
| ★ | an officer on foot | You can stop and talk: *"Sorry, officer." "I am going home."* Calm lines clear it. |
| ★★ | patrol cars | They chase. On foot they arrest. |
| ★★★ | more cars, blocking the road | |
| ★★★★ | Harbor Systems: white vans with no name on them, men in white coveralls with rifles | Also what a full Hum meter brings. |
| ★★★★★ | a helicopter that chases, the bridge shut, road blocks on the island ring | |

- **Lose them:** out of sight; indoors (an open room); a change of clothes (Old Gravy) or a haircut (Grate Clips);
  **a respray at Iffy Lube** (BAY 1, `il_ad5ne`: drive in, come out another colour); under a door as a puddle.
- **Busted:** you wake on the bench in the Crownado Police Front Desk, lighter by $50 a star and without your
  guns (Big Bang sells them again). **Reyes reads the number out at your next check-in.** That is all: arrests
  never count at the hearing. What Rhodes brings to the hearing is his photographs, and what wins it is what people
  say about you.
- **Wasted:** black. Then Orla's voice: *"We put you back together. It took a long time."* `(old)` You wake in
  your bed, or in the Emergency Department with a bill.
- **Nobody dies.** The knocked down and the shot get up, or an ambulance comes (it already does). **Key people
  cannot die:** {H}, Sal, Finch, Ivan, Grace, Mia, Hale, Gina / Gino and Reyes are knocked down and get up, or are
  "in WARD 3" until the next day. The aliens put you back together every time: you are this season's show.

### 4.7 Cars
- **Take any car** (the game has it: the driver fights or runs). Park it in the alley garage at home and it is
  yours.
- **Ivan's list:** a board in Iffy Lube's waiting room with what he needs this week, in words: *a red pickup, a
  white van, a blue taxi*. Bring it in one piece.
- **Races** (OPEN_WORLD.md): bikes with {F}, taxis with Sal, night races with Ivan and his crowd round the island
  ring. Your co-driver calls the road: *"Left! Hard right! Straight on!"*
- **Fix and clean:** Iffy Lube (`il_ad5ne`: repairs, a faster car for a day, the respray in BAY 1); Shoal
  (`sh_m_ne`) for fuel.
- **Driving with no licence** gets you a star if a patrol car sees you do something stupid. Sal fixes that in 3.2.

### 4.8 The birds
- There are always birds: gulls on the lamp posts, pigeons on the wires, a crow on the fence. **One to three of
  them are always where they can see you.** Their heads turn. Every cutscene in the game has a bird somewhere in
  the frame. The first hint is in P2: the gull on the fence turns its head, and for one frame its eye is green.
- **There are 413 of them**, the show's cameras, on the island since before Finch started counting thirty years
  ago.
- **Walter Finch** tells you at the start of chapter 2 (W1, day 13), the morning after the green light. Nobody
  believes Walter Finch.
- **You cannot kill a bird.** Hit one (a fist, a bat, a bullet, a car) and it does not fall. The sound cuts. Its
  head turns all the way round. Its eye is green. Then you are somewhere else, in one of six **horror games**
  (OPEN_WORLD.md): the birds that only move when you look away; the street where the lights go out behind you;
  your own voice on the phone with the words in the wrong order. Get through and you wake where you stood, with a
  feather in your pocket. Fail and you are wasted. (Hit one before you meet Finch and it happens all the same,
  with nobody to explain it.)
- In chapter 3 (W3) you find out what they are: **cameras.** That is how they *"know everything about you"* (old
  1.6). After that the birds are a tool: **bird view**, a look at the street ahead from a wire.

### 4.9 The sea, and leaving the island
- **There is no easy way off.** The bridge is closed for repairs (a police roadblock at the junction). The ferry
  wants an ID you do not have (*"Next!"*). That leaves swimming.
- There is a line of buoys round the island. People tell you not to swim past it. *"Sharks."*
- The sharks are real. They follow something big out at sea, for its rubbish. **Nine times in ten** past the
  buoys the music stops, a fin comes round behind you, and you are eaten. A short, nasty cutscene. *"We put you
  back together. It took a long time."* `(old)`
- **One time in ten** no fin comes. About a kilometre out the water goes flat as glass, and your hand touches
  the sky. It is a screen, painted sea below and sky above, standing on the side of an anchored barge: the crew's
  production barge, turned so it never shows in the island's own pictures. There is a ladder. There is a door
  marked CREW.
- **The edge is gated by the story,** three visits (OPEN_WORLD.md, section 10). Visit 1 (the screen, the ladder,
  the door, then a hand from behind) is open from chapter 1; visit 2 (backstage, the bird feeds, your own face on
  a screen) only after W3; visit 3 (Zib at the control desk, who explains, in words) only after 4.4. Until a
  visit is open, every swim past the buoys is the shark.
- You came to the island from the other side, on a smuggler's ship; nothing about the barge says otherwise.

### 4.10 The Report (the old alien dream, every night)
The Report is the show's narration: what you tell them goes out at home as the episode's voice-over. That is why
it matters to them, and why they pay.
- **When.** The first one is on the ship in 1.6 (day 12). From day 13 it is every night, in your bed: a green line
  under the door and Orla's voice through Goo's drop in your ear. The ship itself comes only on story nights (1.6,
  2.5, 3.1, 3.8, W3's night, 4.1 on).
- **What.** Zib and Orla ask about your day `(old: "Hello, Earth friend! We are Zib and Orla. Tell us about your
  day!")`. The game shows what you really did today, from its own log (`STATE.md`), and you play the old dream,
  short: today in order (three pictures at most), **one scramble** (build the sentence from word tiles and say it;
  the past form is in the tiles, and so is the trap: *"I taked a taxi"* is there to be chosen `(old: took / taked,
  bought / buyed, ate / eated ...)`), and from your second night one line of **tomorrow**, with *going to* `(old:
  "Tomorrow I am going to work.")`. Orla answers `(old: "Wow! Tell us more!" "Interesting! On our planet we don't
  do that.")`. Zib writes it down, slightly wrong. Goo eats.
- **It can be skipped.** A skipped Report pays least; a clean one (no trap tile taken) pays most and fills Goo's
  charge.
- **It is not the save.** The game saves when you go to bed, before the Report starts (`STATE.md`).
- **The pay** is wet old dollars, *"We found it. It was in the sea."*, from a smuggler's boat that sank in the
  1980s. Banks refuse it (the Wells Cargo teller: *"This is wet. And old. And... no."*). Big Bang refuses it.
  **Only Vince's pawn shop takes it,** at forty cents on the dollar. So every Report walks you into Vince's shop.

### 4.11 Work, clubs, strangers
- **Work** is the old job minigames, two a shift, voice only, as they were. Chapter 1 has one job: cashier at 6
  Seven, $80 a day. The other three first jobs (Burger Kong, Casa del Mar, the Pizza Hurt rider) are open-world
  shifts after 1.5. Late three times and you are fired, but never before 2.2.
- **Hobby clubs:** ten of them (eleven with the Lot), each a place, a minigame, three ranks and a small story.
- **Strangers:** in every neighbourhood people stop you. They want a dollar, a push, a lift, a favour, a witness.
  Some of them are lying.
All in OPEN_WORLD.md, and each one turns up inside a story mission first.

### 4.12 Love
Yasin, 30 Nov: "keep them at 3 at most flatmate included." Three people to fall for, each written as a woman and a
man: **{H}** the housemate, **Lt. Kate / Nate Hale** the Navy officer, **Gina / Gino Marlow** the loan shark's
kid. *Who catches your eye* (a choice in P1) picks the version of these three, and only these three. {H}'s is the
romance built on a lie: the warmest start in chapter 1, the reports behind the attic door in 2.3, and a choice that
night (2.5): forgive {H} and pay Vince off together, or end it and stay housemates who do not talk at dinner. Hale
is met in 2.6, lets you go in 2.7, and can be asked out from then on. You take them out and they take you out;
either side can say no; dinner, the cinema, billiards, darts, Dance Night, the beach; gifts both ways; one mission
each, and a place in the last fight and in the courtroom. Kisses are wide shots or silhouettes. {F} (Mia, for both
heroes) and Ivan are friends, not love interests. `ROMANCE.md`.

### 4.13 The clock
The calendar is fixed (`DECISIONS.md` section 2). Day 1 is a Wednesday.

| Day | What |
|---|---|
| 1 (Wed), night | P2 the run and the capture; P4 the file, the same night |
| 2 to 9 | P3 the camp (the race and the fight on day 9) |
| 10 (Fri) | P5 the release at the Ferry Landing, Sal; 1.1 the house, dinner, the chase, the tape; the CV that evening |
| 11 (Sat) | 1.2 the interview at ten; 1.3 the café and the race; 1.4 the bar that night |
| 12 (Sun) | 1.5 the first shift at 6 Seven; that night 1.6, the third night out of the camp |
| 13 (Mon) | chapter 2 opens with Finch (W1) and Goo |
| 20 (Mon), 30 (Thu), 40 | the check-ins at City Hall; day 40 the hearing (see the note below) |
| 24 (Fri) | the rent is due; 3.5's Friday rush at Pizza Hurt |

- Fridays are days 10, 17, 24, 31 and 38. (By that count day 40 is a Sunday, though `DECISIONS.md` 2 calls it a
  Friday: one of the two must change, Yasin's call.) {H} works Friday and Saturday nights at Pizza Hurt. **Dance
  Night is on Thursdays** at the English Club; Grace's class is on Tuesdays.
- Between missions the calendar moves with sleep. You cannot lose by wandering.
- **Rent:** $400 every ten days from day 24 (the old *"the rent is in two weeks"*), paid to {H}, who pays Vince.
- **The job:** $80 a day at 6 Seven.

## 5. The people

Every person who needs a new body has a look sheet in `LOOKS.md`; one-off parts wear the generic bodies
(`assets/people/meshy/cast.json`), listed there too. Voices are in `script/README.md`.

**YOU.** Yasin, 29 Nov: "there wont be a character creation anymore there will be one male and female character
premade." One of two premade heroes, picked at the start (P1): a man or a woman, both brunette, both tattooed (she
has more). On the night you were caught you had no English, and could not answer *"Who are you?"*, so the name box
on your file says **ALIEN**. Sal misreads it on day ten and calls you **Alan** (him) or **Ellen** (her), and the
whole island takes the name from him. Orla and Zib read the file and still say ALIEN (and *"human"* to your face).
`{NAME}` in the mission files is Alan or Ellen; `{AGE}` is the hero's own age (Alan 28, Ellen 26). **Each hero has
a real name** that nobody on the island asks for until the end: `{REAL}` (proposal, Yasin's call: **Nico** and
**Lena**). Only L3, 4.4 and 4.5 use it: *"My name is {REAL}. Here they call me {NAME}."* The job you had at home is
still yours to say, in Sal's taxi (P5). Starts silent; other people talk about you in front of you. Ends by
standing up in a courtroom and saying who they are.

**THE HOUSEMATE: Emma or Jack,** by *who catches your eye* (the default is the old rule: Emma with Alan, Jack
with Ellen). A cook at Pizza Hurt on the strip (`ph_ad5nw`, Adela Ave at 4th / 5th St), on Friday and Saturday
nights and some days; loves tacos (Taco Hell) and Dance Night on Thursdays; hates fish. *"Quick question!"* used to
be a tic. Now it is a clue. {H} rents 15 Tenth Street from **Vince Marlow**, who bought the house last year, and
owes him $2,000 in back rent and a loan. So when the release office offered hosts $90 a week to write a report on
their guest, {H} said yes. The forms and a tape recorder are in {H}'s locked room in the attic, and the strange
noise at night is your own voice played back. One of the three love interests: the warmest start in the game, and
2.3 is the night it is paid for.

**THE FRIEND: Mia,** for both heroes (one body, one voice). Works at the Crownado Public Library (`lb_v_ne`),
surfs, has a driving licence and an old library van; volunteers at Grace's night class. Wants nothing from you.
Bikes, the beach, the second job. A friend, not a love interest: reads your papers for you.

**GRACE.** The camp teacher; her voice is the phone lessons. *"In this world, you can talk to every person."*
Teaches by day at the Crownado English School (`es_cc_b2`) and runs a free night class on Tuesdays at the Crownado
English Club (`ec_apt_b2`) on B Ave at 6th St. *"I made the app. The app is not a teacher."*

**IVAN.** Shouts at you in Russian on camp day 9, loses the fight: *"OK, OK! Sorry. We are friends?"* `(old)` Night
mechanic at Iffy Lube (`il_ad5ne`) on the strip, with BAY 1 and its respray gun his to run. Races on the island
ring, and has fifty words of English and no licence. His own car, bought with his first pay, is in Vince's pound
(3.3); Dale is the man who cheats him (3.9). Your muscle, your co-driver, your chop shop, your friend.

**OMAR, LINA, YUSUF, MEI.** The camp four, one talk each in P3, and back early on the island: Omar cooks at KFP
(`kfp_ind_ne`, the old Shift Canteen; an open-world stop from 1.5), Lina does the laundry and the rooms at Motel
5½ (`m5_ad3se`; on 2.2's book run), Yusuf plays in Tenth Street Park, Mei cleans at the Island Hospital
(`hm_hp_main`; she is on shift in the ER in 2.4). At home Mei was a nurse; her story is getting back to it. All of
them pay Vince.

**SAL.** Fifty. *"I drive this taxi every day. I love it!"* `(old)` Too fast, kind, knows every street. Your first
friend, your driving teacher, the reason you learn *"Slowly, please."*

**OFFICER REYES.** *"Good luck. I really hope you make it."* `(old)` He means it. Runs the Release Desk at City Hall
(`ch_v_ne`).

**MR. DUNN and SAM.** The first boss (*"Welcome aboard!"* then *"You're fired."*) and the co-worker, a young man,
at 6 Seven (`ss_hs_b6`) on Ninth St. If you fail the interview, Sam talks Mr. Dunn round the same afternoon: *"Give
them a day."*

**ORLA and ZIB.** This season's crew of ALIEN STATUS. Old designs. Orla talks. Zib is silent until 4.4, waves,
writes everything down. Four-hundred-hour days, always tired, one boring continent. *"Hollywood is wrong about us.
No lasers."* (No lasers. They have one word, *"Puddle."*, and they use it once.) They pay in money they find in the
sea. They are tired of the show and of their own world, and they want to live here, legally, like you; your case
teaches them how. The show is their ticket here, and they plan to walk away from it after the season. They have
not told you any of this.

**GOO.** See 4.4. Says *"Blub."* Afraid of the plughole.

**WALTER FINCH (new).** Sixty-eight. Was a radar man on the base for thirty years. Lives in a van parked on the
ring road below the Crest Lookout, by the bridge, with a wall of photographs and string; his telescope stands on
the lookout deck. A faded red cap. He says everything twice, the second time slower, because nobody listens the
first time. He is the easiest person on the island to understand, and the only one telling you the truth. *"They
don't blink. Count them. They don't blink."*

**VINCE MARLOW, "Uncle Vince" (new).** Owner of Textbook Pawn & Loan (`pw_j5sw`: WE BUY, WE SELL, LOANS) in the
gritty edge, of the car pound near it, and since last year of **15 Tenth Street**: he is the landlord the story
never named, and the only man on the island who takes Orla's wet money. Lends to people who cannot read what they
sign. Friendly, a hand on your shoulder, a pen already out: *"Sign here, here and here."* Says {H}'s name like he
owns it. His men carry bats, then pistols and sawn-offs. Chapter 3's villain.

**LT. KATE / NATE HALE (new).** Navy Shore Patrol, now Rhodes's aide. Dry, by the book, and slowly not. In the
autumn Hale wrote a report on Rhodes's contractors (Harbor Systems men took a released man off the ferry road with
a hood over his head and kept him a night in a van); Rhodes stamped it NO FURTHER ACTION and put it in a drawer.
Met on day 20 behind Rhodes (2.6), the only one there who turns round to you; lets you go in the Tailgate Lot after
2.7, where the hood on the tarmac is the same: *"I didn't see you. Go."* A love interest.

**GINA / GINO MARLOW (new).** Vince's only child. Works the counter of Textbook Pawn & Loan and keeps his two sets
of books in its stock room. Sharp, sarcastic, scared of him, wants out. Met behind the grilles in 3.3 (if you pay)
or 3.6 (on every path). A love interest.

**COMMANDER RHODES (new).** Navy, "Special Projects". Clean, friendly, quiet. Talks in fast idioms and smiles
while you are lost. *"Slowly, please"* does not work on him. The camp is on Navy land and the Navy co-signs every
release file, so copies (and the host reports) come to the base; his office has tracked the green light for
months. He wants the ship. He offers your papers for it. He acts **outside his orders**: his men in white are not
sailors but **Harbor Systems**, a private contractor he hired with a Navy budget, in white coveralls, with rifles.
The Shore Patrol and the base stay real and stay out of the fights. Chapter 4's villain, beaten slowly and clearly,
in front of people (Hale's testimony ends him).

**Smaller parts (old):** the camp guard, the barista, the bartender, the courier (a man), the bus driver, the ER
nurse, the doctor, Ms. Bell at the library, the driving examiner. New: Dale (Vince's driver), the Big Bang clerk,
the chef at Pizza Hurt, the legal aid lawyer, the judge.

## 6. The places (all on the new map)

**The authority is `PLACES.md`** (30 Nov, Yasin: "rewire the story to the new indoor places and map"): the 53
hand-made rooms that open, who the story puts in each, home, the outdoor places, and what is still to be built.
Indoors the story uses only those 53 rooms and home; every other shop is shut (its sign and a painted room in its
window, seen from the street, never entered). Rooms are named by their room id. Some signs say Crownado, some
Coronado. In short:

| In the story | On the new map |
|---|---|
| Where you land | A small boat from the ship offshore to the bay edge along 1st St by Harbor Freight Station, up the sea wall; Harbor Freight Station's container yard `i_va_w800_n1600_sw` (the searchlight on a light tower in its yard) and Bayline Logistics' truck court `i_nw` (industrial docks), at night; the last fence is Bayline's yard fence onto Alameda Blvd |
| The interrogation room, the camp, the ship | Stage sets, ported from the old game (the camp is seen, small, across the bay) |
| The release (day 10) | The Crownado Ferry Landing `fl_ferry`: the camp's boat across the bay, the terminal (ticket windows, DEPARTURES, benches), Sal's taxi bay outside |
| **Home** | The brick house on 10th St (`player_home.json`, `n_hs_b6_tenth`; in the story 15 Tenth Street, Vince's house), rebuilt 30 Nov: downstairs the hall, the living room, the kitchen-diner, the study (the computer for the CV), the bathroom, the utility room; a 16-step stair to the attic: the landing, **your room** and **{H}'s room, locked** (a desk, a printer, the forms and the tape recorder). Garage on the alley. |
| The first job | Cashier at 6 Seven `ss_hs_b6` (Ninth St) |
| Open-world shifts (after 1.5) | Kitchen hand at Burger Kong `bk_hs_b2` (Amber Ave, the high street); room cleaner at Casa del Mar Inn `ci_wf_b1`; delivery rider for Pizza Hurt `ph_wf_b2w` (the waterfront) |
| The café, the bar | Starducks `sd_b_nw` (the flagship, downtown); The Crown & Anchor `pb_hs_b4`; the rough bar, The Alley Cat `ac_cc_b2` |
| Second job | Crownado Public Library `lb_v_ne` |
| Hospital | Island Hospital: Emergency `er_hp`; INFORMATION, the Atrium Cafe and WARD 3 `hm_hp_main`; the pharmacy, Wallgreed's `wg_hp_west` |
| Check-ins; the hearing | Officer Reyes's release desk in City Hall `ch_v_ne`; the Crownado County Courthouse `ct_cc_b1` (the jury room, courtroom 1) |
| Wake up busted | Crownado Police Front Desk `pd_v_se` |
| The licence | Crownado Driving School `ds_ad5ne` |
| Guns and ammo | Big Bang Firearms `bb_j4se` (gritty edge), `bb_ind_se` (industrial): the counter, the gun wall, the range |
| The first shoot-out | The stadium's Tailgate Lot `n_w_c8` (the lights, the grills, the parked cars) |
| Sal | The taxi bay outside the Ferry Landing `fl_ferry`; the stadium's Tailgate Lot |
| Ivan | The night shift at Iffy Lube `il_ad5ne` (BAY 1 with the respray, BAY 2, the waiting room); KFP `kfp_ad5ne` next door; the vacant lot (gritty edge) |
| Vince | Textbook Pawn & Loan `pw_j5sw` (the counter, the stock room and its safe), the car pound `g_nw` (gritty edge); Wells Cargo `wc_hs_b2` (he pays in) and `wc_c_sw` (the bank of 3.7) |
| Finch | The Crest Lookout by the bridge (the deck, `n_ea_shore`; his van on the ring road at the junction below); the old lookout tower at Amber Beach Plaza; Harbor Steel's water tower |
| Grace | Teaches at the Crownado English School `es_cc_b2`; her free night class at the Crownado English Club `ec_apt_b2` |
| The housemate's work | Pizza Hurt `ph_ad5nw` (the strip, Adela Ave at 4th / 5th St) |
| The camp four | Omar at KFP `kfp_ind_ne`; Lina at Motel 5½ `m5_ad3se`, `m5_room`; Yusuf in Tenth Street Park; Mei at the Island Hospital |
| Rhodes's table | The Crown Room of Hotel Bel `hb_hs_b4` (the beach) |
| Clothes, a new look | Old Gravy `og_hs_b3`, `og_cc_b2` (Zib's jacket); Grate Clips `gc_apt_b1`, `gc_cc_b3m` |
| Films | Village Theatre `vt_b_ne` (downtown) |
| The rooftop chase | 10th St's gardens and garages down to the construction site at Amber and 7th `c_se` (the stacked containers of its site office) |
| The beach | The town beach `f_sw` on the waterfront, Glorietta Bay (lifeguard towers, umbrellas, the boardwalk), next to the public pier `s_wf`; the buoys off it |
| Field trips | Amber Ave to Amber Beach Plaza `n_hs_b3_amber`; the stadium's fan plazas and Stadium Walk (3.8 leaves by the shuttle bus there); the Maritime Museum `mm_ferry`; the University Art Museum `am_un_nw` |
| The ship hides | Under the water of Glorietta Bay, off the marina's fuel dock (from 4.1; it flies only at night) |
| They hold Goo | Founders Hall `fh_un_ne` (LECTURE HALL A, the study room, the professors' office), the Quad, outside the campus garage (a closed shell) |
| The last flight | The marina, past the bridge and low along its ramps over Glorietta Bay, round the island ring |
| Races | The island ring (Alameda, Ocean, Glorietta, 1st St), Crown Hill, the Tailgate Lot, J Ave in the docks; fuel and race meets at Shoal `sh_m_ne` |
| Off the island | The bridge (closed for repairs: a police roadblock at the junction); the ferry (ID only); the sea |
| The edge | The crew's barge, about a kilometre past the buoys, with its painted screen facing the island |

## 7. The shape

| Part | Days | Missions | Hours | On the screen |
|---|---|---|---|---|
| Prologue: **They Caught Us** | 1–10 | P1–P5 | 0.7 | Get out |
| Chapter 1: **Make Yourself at Home** | 10–12 | 1.1–1.6 | 2.3 | A room, a job |
| Chapter 2: **Forty Light Years** | 13–20 | W1, 2.1–2.7, W2 | 2.5 | Keep the job. What is in the attic? |
| Chapter 3: **The Rent** | 21–30 | 3.1–3.11, W3 | 4.6 | Pay Vince. Then make Vince pay. |
| Chapter 4: **Make It** | 31–40 | 4.1–4.5, W4 | 2.1 | Get everyone home |
| Epilogue: **Day 41** | 41– | E1 | 0.1 | (no clock) |

39 missions and about 115 cutscenes. The times written on the missions add up to about 12 hours; with the driving,
the nights and a few shifts between them, about 15. Nothing has been played yet, so these are paper numbers. The
open world is at least as much again.

**Chapter 3's order.** It is open, but some strands need others: 3.3 needs *"Look!"* from 3.1; 3.8 and 3.10 need
bird view from W3; 3.9 needs the licence from 3.2; 3.5 opens on day 23 once two strands are done. The map only shows
a letter when its mission can be played.

### The story in one paragraph each
- **Prologue.** The old sketches. Then you are over the side of a ship at night and running through a container
  yard with twenty others and the lights coming on; on the fence a gull turns its head. A small room the same
  night, and a question you have no words for. Nine days in the camp: the morning sport, the people, the fight
  with Ivan, Grace's goodbye. The Ferry Landing. Sal's taxi, too fast, and a man who hits it.
- **Chapter 1: Make Yourself at Home.** A brick house and a housemate full of quick questions. A locked door. A
  thief on a bike with your dinner. A CV, a bus, an interview you can ruin for fun (and still start, on probation,
  because Sam asks). A coffee, a friend, a race to the beach. A bar, a sailor, a bat from behind the bar, and the
  back gardens of 10th Street at a run. A first day at work and a shoplifter tackled in a back yard. Then a green
  light at three in the morning, a round room, a glass floor over the island, a deal, and wet money.
- **Chapter 2: Forty Light Years.** The next morning a man in a van says the birds are not birds, and now it is
  frightening. A jelly in your bedroom says *school* and takes your badge across the roofs of the hill and into a
  building site, where you find a crowbar. You lose the job. You get another one with a minute to spare and a bus
  that stops for one shouted word. The attic door opens: thirty pages about you. The argument, the wine, the glass.
  A bleeding housemate, no licence and a patrol car. A doctor who says *should* nine times. Day 20, a tired
  officer, and a man in white in the corner, with an aide who turns round. Then his hired men grab you in the
  stadium's Tailgate Lot, a hood over your head, and go for Goo first, and you fight back with a pistol from a shop
  called Big Bang.
- **Chapter 3: The Rent.** Everything opens. Zib needs a jacket. Sal thinks you need a licence and a race. Ivan's
  car is in a pound that belongs to a man called Vince, who also owns your house, your housemate's debt, Lina's
  motel and Omar's trolley. The rent is due, and Vince is the landlord. You sign. You collect for him, you drive
  for him, you race for him, and he cheats, because it was in the small print. So you go in through his roof.
  Meanwhile there is something on top of the steel works that Walter wants you to see, two aliens want to see a
  game and leave by the shuttle bus on Stadium Walk, and Commander Rhodes buys you a coffee in Hotel Bel's Crown
  Room.
- **Chapter 4: Make It.** The ship is too tired to stay up. It sleeps by day under Glorietta Bay and two aliens
  move into the attic. Rhodes takes Goo. You take Goo back, out of Founders Hall, with a night class as your crew,
  and get away on the last ferry. On the last night Rhodes's contractors shut the bay, your friends hold a fuel
  dock with bats, crowbars and a taxi, and somebody has to fly a ship that obeys only the voice in its seat. Past
  the bridge, low along its ramps. Then: *should they stay or should they go*, and *who are you?*
- **Epilogue.** Day 41. Nobody is counting. Unless you swim out past the buoys.

## 8. What the game is quietly teaching

Never shown to the player: no line and no screen names the grammar. The old chapters' grammar is all still carried.

| Where | What it carries |
|---|---|
| Prologue | look / go / get down / jump; under, over; *I am*; name, age, job, address; *please speak slowly* |
| 1.1–1.3 | *there is / are*; rooms; *I like / don't like*; *Can I have, I'd like, Would you like*; *can / can't*; directions |
| 1.4–1.6 | past simple (*took, went, met*); *let's*; the time; orders; *usually / sometimes*; *it is / they are* |
| W1, 2.1–2.2 | numbers and places; *have you ever*; comparatives; *why didn't you*; *going to* |
| 2.3–2.5 | present continuous; left / right / stop; telling what happened; *should / shouldn't* |
| Chapter 3 | *don't*; clothes, colours, sizes; *turn left at, behind, in front of*; numbers and money; food and amounts; *have to*; *want to* |
| Chapter 4 | all of it, fast; *because*; *it means*; telling your own story |
| Every night | the past simple, by scramble; *going to* |
| Every shift | the job's own words, by the old minigames |
| Every chase and race | left, right, straight on, stop, faster, slower: heard at speed |
| Every weapon | the imperative, shouted |

A1 is complete by the end of chapter 2 (where the old game stopped). Chapters 3 and 4 recycle it and reach into A2
only where the old game did. Days, months and the clock (the old 1.6 quiz) are carried by the story's own times and
dates now; DAY 40 is marked on Orla's wall.

## 9. Lines: the rules
- Old lines stay word for word wherever the scene survives (already translated). Where a decision changes the
  words, the line is marked `(old pattern)`.
- **The 177 old recorded lines** (Yasin's call): proposal, re-record them with the new cast, so every voice
  matches.
- Hero lines: short A1. Never a line the hero could not build from what they have heard.
- Everyone else talks like a person, in correct English, and says it again plainly when asked. Finch always says
  it twice.
- Every speaker has a voice of their own (no doubles for named people); the voice script follows the tag rules in
  `script/README.md` (at most three tags a line; direction goes in the italics; wordless sounds are SFX ids).
- Gold expressions keep their tag and their list (`expr.*`).
- English with Turkish under it, everywhere, for every new line too.
- **The rating** (Yasin's call): an 18. It is a GTA-like game with a gun shop. The fights are with criminals and
  Harbor Systems, never with police or sailors.

## 10. What has to be built
1. **Places.** The list is `PLACES.md` section 4 (what the story needs that does not exist yet, for Yasin to
   decide): the interrogation room, the camp and the ship (ported sets), and the camp seen across the bay; a sea
   wall boarding point, a small boat and a light tower on 1st St (P2); the barge with its painted screen, ladder,
   CREW door, corridor and control room; Finch's white van and its inside; home's lock, desk, printer, forms and
   tape recorder in {H}'s room; named people in their rooms (`staff_cast`); the standard office behind 6 Seven's
   STAFF door (a change to a locked room: Yasin's unlock); a safe in the pawn shop's stock room; a lab corner in
   Founders Hall's professors' office; the bar props; the buoy line, the shark, the birds, Goo, the puddle, the
   ship. Also a way up Harbor Steel's water tower. Big Bang Firearms needs nothing: its counter, gun wall and range
   are built (`bb_j4se`, `bb_ind_se`).
2. **People** (`LOOKS.md`). The two premade heroes (Alan, `player_v4`, and Ellen, being made). New bodies for
   the named cast, prompted in plain clothes, with outfits as skins (camp grey, work clothes, uniforms, Hale off
   duty, Harbor Systems' white coveralls): {H} (Emma and Jack, needed from 1.1), Mia, Sal, Reyes, Grace, the guard,
   the officer, Ivan, the camp four, Mr. Dunn, Sam, Finch, one male sailor body (sailors and Harbor Systems men),
   Orla and Zib; later Rhodes, Vince, Hale (Kate and Nate) and Marlow (Gina and Gino). One-off parts wear the 47
   generic bodies. No children near the camera.
3. **Creatures.** Birds as real animated models that perch, turn their heads and follow (today they are sound
   only, to be confirmed). A shark (a fin, and one bite).
4. **Vehicles.** The housemate's car. Sal's taxi with a second brake. Harbor Systems' white vans (the van,
   repainted, no name). A helicopter that chases. The Navy patrol boat of 4.1 and 4.3. The book bike and Mia's
   library van. The shuttle bus on Stadium Walk. The ship, flyable once.
5. **Systems.** Cutscenes (`CUTSCENES.md`). Mission cards and medals. Say It on top of CityTalk, with the
   microphone asked for once (no means tapping). The hero picker and *who catches your eye* (P1). Goo, Goo's words
   and the Hum meter. **State and saving** (`STATE.md`). **Weapons:** the melee holds and swings still to be built
   (bat, crowbar, golf club, knife), the polymer pistol's hold, throwables and a throw (the molotov and its fire;
   what Ivan throws); buying guns and ammo at the Big Bang counter; taking a weapon off a person; **orders at
   gunpoint** (*Drop it! Get down! Hands up! Stop! Get out! Go!*) with their reactions (drop the weapon, lie down,
   hands up, freeze, leave the car, drive) and the wrong-word gags; no friendly fire. Stars four and five.
   **Love** (`ROMANCE.md`): asking and being asked, yes and no, dates (eating out with the menu and the bill, the
   cinema, billiards on the kit's pool table), gifts both ways, the hidden heart, the jealous scene, {H}'s
   forgive-or-end choice (2.5) and what it changes later. Busted / wasted with Orla's line. Races with a
   co-driver's calls. The six bird horror games. The sea's one-in-ten and the gated edge. The calendar.
6. **Old systems this needs ported** (already on `docs/GAME_PORT_BOARD.md`): money and ATMs (10), jobs and the job
   minigames (11), lessons for Goo School (12), captions and dialogue (13), the alien dream (the Report) and other
   minigames (14). The old character creator (15) is not needed: two premade heroes instead.
7. **Props already made and not used as weapons** (`assets/story/props/` on `claude/story-art`, 30 Nov; Yasin: keep
   them, "maybe we can place them in the world as props"): the pool cue is the billiards cue. As set dressing: the
   six alien gadgets on the shelves of the ship's round room, the frying pan in the kitchens (home, the
   restaurants), the wrench and the tyre iron on Iffy Lube's bench, the Navy net gun and net in the Maritime
   Museum's NAVAL AIR case (*"Never used."*), the stun rifle in a Harbor Systems van. The flare gun is a lifeguard's
   flare in 4.3: a prop that lights the sky, never a weapon.
8. **UI pages.** The host's forms (printed from your save), the CV, the release paper with three stamps, Vince's
   contract, Ivan's car list, the doctor's note, Zib's notebook, the episode board backstage.
