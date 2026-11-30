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

Built from the old game's own story (coronado-source: `story/`, `i18n/strings.csv`, `data/`) and the new map as it
is built. The earlier drafts in `docs/story/` were not used.

Files:
- `BIBLE.md`: this file.
- `MISSIONS_1_PROLOGUE_CH1.md` ... `MISSIONS_4_CH4_EPILOGUE.md`: every story mission, with its cutscenes.
- `OPEN_WORLD.md`: work, races, clubs, strangers, the birds, the sea, the nightly dream, things to find.
- `CUTSCENES.md`: how cutscenes are made, the clips they use, the custom takes they need.
- `ROMANCE.md`: the three love interests (the housemate one of them), dates, gifts, their missions.
- `PLACES.md`: where everything happens: the 53 rooms that open, home, the outdoors, what is still to build.

---

## 1. The pitch

You crossed a border with no papers. They caught you on the docks of an island, held you ten days in a camp across the
bay, asked you one question you could not answer (*"Who... are... you?"*) and let you off the camp's boat at the
Ferry Landing with a phone, a room in a stranger's house and thirty days.

Your file says one word about you: **ALIEN.**

Forty light years away, two travellers called Orla and Zib read that word and believed it. On your third night in
Coronado a green light fills your bedroom. They do not want to hurt you. They want what you want: to get in. They
think you are the expert. Every night you tell them your day. They pay in cash: wet old dollars. *"We found
it. It was in the sea."*

So you have a city to survive, wet money in your pocket and a gun shop on the gritty edge. A boss who fires you. A
housemate with a locked room. A
loan shark who owns half the people you met in the camp. A Navy commander who has seen the green light. A man in a
van at the lookout who says the birds are watching you.

He is right about the birds.

## 2. The theme, in one line

**In the camp, English gave you orders. By the end, you give them.**

The first English you hear is commands (*Stop. Get down. Come here.*). The guns in your hand obey the same words:
aim at a man and say *"Drop it!"*, and he does. The
last mission is the camp's morning sport flown in a spaceship. And there are two kinds of alien on this island
with the same problem: no papers, no words, a test coming.

## 3. What is kept from the old story

Same people, same order of events, same jokes. About 290 of the old lines are used word for word (marked
`(old)` in the mission files, checked against the old `strings.csv`, the camp playthrough and the dream data).

| Old game | Here |
|---|---|
| Ink sketches p1–p10 | Prologue. The sketch *"The journey was long and hard"* is now followed by a playable run. |
| The camp: Grace, the guard, Omar, Lina, Yusuf, Mei, the fight with Ivan | One playable day (P3) |
| *"Who tells your story?"* (narrator) | P1, and now it picks the hero: one of two premade people |
| Interrogation = character creation | P4, a scene only: no creator. The name box on the file says ALIEN. Its question comes back at the end. |
| Day 10 at the gate, the officer, the fast taxi driver, *"on Uncle Sam"* | P5, at the Crownado Ferry Landing (the camp's boat brings you across the bay). The officer's *"we will test you regularly"* is the clock: days 20, 30, 40. |
| The flat, the flatmate, the tour, pizza or tacos, the locked room, the strange noise | 1.1, in the brick house on 10th St. The locked room has an answer. |
| CV, bus, the interview with silly answers | 1.2 |
| The café, QR pay, the friend (Mia / Leo) | 1.3 |
| ch1 drinks, ID under 21 | 1.4, now a bar brawl |
| ch2 first work day, the boss's rules, Sam | 1.5 |
| **The job minigames** (triage, beat shift, conveyor, spot the problem, sentence stack) | Every work shift, as they were (OPEN_WORLD.md) |
| ch3 the abduction, goo in the ears, the display of power, the deal, the puddle game over | 1.6 |
| **The alien dreams**: put the day in order, the past-tense sentence scramble with its trap tile, the right past form, *going to* | Every night, as they were. It is the save. |
| ch4 Goo school, *"Catch me!"* | 2.1, a rooftop chase |
| ch5 fired, the friend's call, the new job | 2.2 |
| ch6 the argument, the cut hand | 2.3 |
| ch7 the hospital drive, licence or no licence | 2.4 |
| ch8 *should*, the advice | 2.5, and the game's last choice |
| Taxi, hitchhiking, bus, delivery, ATM, shops, wardrobe, gym, cinema films, radio, library books, street talk, beggars | The open world |
| The 50 gold expressions | Things to collect and use |
| *"We put you back together. It took a long time."* | What Orla says every time you die |

**Gone from the story path:** forced lesson screens, *"Let me check my phone"*, *"Quick test!"* as a test, the red
flash. The lessons live in Goo School in the kitchen and are never forced.

**New:** chapters 3 and 4, made of what the old story left open. Three new people: **Commander Rhodes** (Navy),
**Vince Marlow** (the loan shark) and **Walter Finch** (the bird watcher). The birds. The edge of the sea.

## 4. How it plays

### 4.1 Rules of the house
1. **It is an action game.** A mission is: a cutscene, a drive, something that goes wrong, a fight or a chase, an
   escape, a cutscene. The island is open from the moment you leave the taxi.
2. **Chaos is allowed.** Take a car, start a fight, run from the police. The game does not punish you for playing
   it like GTA. Nobody on this island stays dead (see 4.6).
3. **English is the controller, not the subject.** You say a word and a thing happens. Nobody stops the game to
   teach you. No lesson screen, no quiz, no grammar score, anywhere on the story path.
4. **A wrong answer is a funny answer.** The world reacts and the scene goes on.
5. **Help is free.** Turkish under every line, always, for anyone who wants it.
6. **You are always ahead of someone.** The aliens, Ivan, the night class. What you survive by day you teach by
   night.

### 4.2 A mission
- Starts at a letter on the map. Givers: **H** housemate, **S** Sal, **F** the friend, **I** Ivan, **G** Grace,
  **O** the officer, **W** the bird watcher, **$** Vince, a green dot for the aliens.
- **Opens and closes with a cutscene**, and has one more wherever the mission turns. Cutscenes are short (20 to 60
  seconds), acted with the body clips we have, and always have something to look at besides talking: a car pulls
  up, a glass breaks, a bird lands. `CUTSCENES.md` has the rules and the clips.
- Small **in-world animations** carry the rest: getting in and out of cars, sitting, eating, phoning, paying,
  handing things over, pushing through a crowd. Nothing important happens to a character standing still.
- Ends on a card: bronze, silver, gold. Gold is style: *in time, no damage, first try, no help.* Replay from the
  phone.

### 4.3 Say It
- Every hero line is said into the microphone, as in the old game. Typing and tapping always work.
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
  over!"* **Goo School** (the old lessons) is always open and never needed.

### 4.5 Weapons and words
Yasin, 29 Nov: "remove the alien weapons and only use the weapons existing in the game, we got them now."

**The aliens do not pay in weapons.** Orla pays for your Reports in cash, wet old dollars off the sea floor
(*"We found it. It was in the sea."*), and sometimes in favours (Zib sends a bird to watch a door for you). You
buy guns and ammo at **Big Bang Firearms** (`bb_j4se`, on the gritty edge), from 2.5. The rest you take from people
who came to hurt you: Vince's men carry pistols and sawn-offs, the Navy carries rifles. Taking a car at gunpoint
is already in the game.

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

Goo's words leave a green glow. Too much green fills the **Hum meter**, and the Navy comes.

### 4.6 Wanted, busted, wasted
The new game already has five stars, police cars, officers on foot and BUSTED. This adds the top end.

| Stars | Who comes | |
|---|---|---|
| ★ | an officer on foot | You can stop and talk: *"Sorry, officer." "I am going home."* Calm lines clear it. |
| ★★ | patrol cars | They chase. On foot they arrest. |
| ★★★ | more cars, blocking the road | |
| ★★★★ | the Navy: white vans, men in white with rifles | Also what a full Hum meter brings. |
| ★★★★★ | helicopters, the bridge shut, road blocks on the island ring | |

- **Lose them:** out of sight; indoors (an open room); a change of clothes (Old Gravy) or a haircut (Grate Clips);
  **a respray at Iffy Lube** (BAY 1, `il_ad5ne`: drive in, come out another colour); under a door as a puddle.
- **Busted:** you wake on the bench in the Crownado Police Front Desk, lighter by $50 a star and without your
  guns (Big Bang sells them again). **Reyes reads the number out at your next check-in.** That is all.
- **Wasted:** black. Then Orla's voice: *"We put you back together. It took a long time."* `(old)` You wake in
  your bed, or in the Emergency Department with a bill.
- **Nobody dies.** The knocked down and the shot get up, or an ambulance comes (it already does). The aliens
  put you back together every time. There is a reason they take such care of you (4.9).

### 4.7 Cars
- **Take any car** (the game has it: the driver fights or runs). Park it in the alley garage at home and it is
  yours.
- **Ivan's list:** a board in Iffy Lube's waiting room with what he needs this week, in words: *a red pickup, a white van,
  a blue taxi*. Bring it in one piece.
- **Races** (OPEN_WORLD.md): bikes with the friend, taxis with Sal, night races with Ivan's crowd round the
  island ring. Your co-driver calls the road: *"Left! Hard right! Straight on!"*
- **Fix and clean:** Iffy Lube (`il_ad5ne`: repairs, a faster car for a day, the respray); Shoal (`sh_m_ne`) for fuel.
- **Driving with no licence** gets you a star if a patrol car sees you do something stupid. Sal fixes that in 3.2.

### 4.8 The birds
- There are always birds: gulls on the lamp posts, pigeons on the wires, a crow on the fence. **One to three of
  them are always where they can see you.** Their heads turn. Every cutscene in the game has a bird somewhere in
  the frame.
- **Walter Finch** tells you in chapter 1. Nobody believes Walter Finch.
- **You cannot kill a bird.** Hit one (a fist, a bat, a bullet, a car) and it does not fall. The sound cuts. Its head
  turns all the way round. Its eye is green. Then you are somewhere else, in one of six **horror games**
  (OPEN_WORLD.md): the birds that only move when you look away; the street where the lights go out behind you;
  your own voice on the phone with the words in the wrong order.
  Get through and you wake where you stood, with a feather in your pocket. Fail and you are wasted.
- In chapter 3 you find out what they are: **the aliens' cameras.** That is how they *"know everything about
  you"* (old 1.6). After that the birds are a tool: **bird view**, a look at the street ahead from a wire.

### 4.9 The sea
- There is a line of buoys round the island. People tell you not to swim past it. *"Sharks."*
- Swim past it anyway. **Nine times in ten** the music stops, a fin comes round behind you, and you are eaten. A
  short, nasty cutscene. *"We put you back together. It took a long time."* `(old)`
- **One time in ten** no fin comes. You swim on. The water goes flat as glass. And your hand touches the sky.
  It is a wall, painted like a horizon. There is a ladder. There is a door.
- What is behind the door is in OPEN_WORLD.md, and it comes in three visits. In short: the island is real, the sky
  round it is not, the sharks are theirs, the birds are their cameras, and the nightly Report is a programme that
  goes out forty light years away. They are paying for the trip by showing you. Back home, a great many of them
  are learning English from it.
- You always wake in your bed afterwards. *"Huh? It's morning... Was it a dream?"* `(old)` Your clothes are wet.

### 4.10 The Report (the old alien dream, every night)
You sleep in your bed. The green light comes. Zib and Orla ask about your day `(old: "Hello, Earth friend! We are
Zib and Orla. Tell us about your day!")`. The game shows what you really did today, from its own log, and you play
the old dream:
1. **Put today in order** (the old event-ordering puzzle).
2. **The scramble:** build each sentence from word tiles and say it. The past form is in the tiles, and so is
   the trap: *"I taked a taxi"* is there to be chosen `(old: took / taked, bought / buyed, ate / eated ...)`.
3. **Pick the right past form** for one more.
4. From your second night: **tomorrow**, with *going to* `(old: "Tomorrow I am going to work.")`.
Orla answers `(old: "Wow! Tell us more!" "Interesting! On our planet we don't do that.")`. Zib writes it down,
slightly wrong. Goo eats. The game saves. A clean Report fills Goo's charge, and Orla pays: wet old dollars,
*"We found it. It was in the sea."*
**Every third night is a ship night:** a story mission.

### 4.11 Work, clubs, strangers
- **Work** is the old job minigames, two a shift, voice only, as they were. Late three times and you are fired.
- **Hobby clubs:** ten of them (eleven with the Lot), each a place, a minigame, three ranks and a small story.
- **Strangers:** in every neighbourhood people stop you. They want a dollar, a push, a lift, a favour, a witness.
  Some of them are lying.
All in OPEN_WORLD.md, and each one turns up inside a story mission first.

### 4.12 Love
Yasin, 30 Nov: "keep them at 3 at most flatmate included." Three people to fall for, each written as a woman and a
man (who catches your eye is a choice at the start; the housemate follows it too): **{H}** the housemate,
**Lt. Kate / Nate Hale** the Navy officer, **Gina / Gino Marlow** the loan shark's kid. {H}'s is the romance built
on a lie: the warmest start in chapter 1, the reports behind the attic door in 2.3, and a choice that night
(2.5): forgive {H} and pay Vince off together, or end it and stay housemates who do not talk at dinner. Hale is
met in 2.6 and lets you go in 2.7. You take them out and they take you out; either side can say no; dinner, the
cinema, billiards, darts, Dance Night, the beach; gifts both ways; one mission each, and a place in the last fight
and in the courtroom. {F} and Dani / Danny Cruz are friends, not love interests. `ROMANCE.md`.

### 4.13 The clock
- The release is **Day 10** (the old title card, now at the Ferry Landing). Check-ins on days **20, 30, 40**. The calendar moves with the story and
  with sleep. You cannot lose by wandering.
- **Rent** is $400 every ten days from day 24 (the old *"the rent is in two weeks"*).

## 5. The people

Names, looks and voices follow the old game's table (`story/PHASE4_PLAN.md` section 5).

**YOU.** Yasin, 29 Nov: "there wont be a character creation anymore there will be one male and female character
premade." One of two premade heroes, picked at the start (P1): a man or a woman, both brunette; she is tattooed.
In the camp you could not answer *"Who are you?"*, so the name box on your file says **ALIEN**. Sal misreads it on
day ten and calls you **Alan** (him) or **Ellen** (her), and the whole island takes the name from him. Orla and
Zib read the file and still say ALIEN (and *"human"* to your face). `{NAME}` in the mission files is Alan or
Ellen; `{AGE}` is the hero's own age. The job you had at home is still yours to say, in Sal's taxi (P5). Starts
silent; other people talk about you in front of you. Ends by standing up in a courtroom and saying who they are.

**THE HOUSEMATE: Emma or Jack,** by *who catches your eye* (the default is the old rule: Emma with Alan, Jack
with Ellen). A cook at Pizza Hurt on the strip
(`ph_ad5nw`, Adela Ave at 4th / 5th St), loves tacos (Taco Hell) and dancing, hates fish. *"Quick question!"* used to be a tic. Now it is a
clue: the release office pays hosts $90 a week to write a report on you, and the forms and a tape recorder are in
{H}'s locked room in the attic. The
strange noise at night is your own voice played back. {H} does it because {H} owes Vince Marlow. One of the three
love interests: the warmest start in the game, and 2.3 is the night it is paid for.

**THE FRIEND: Mia (with Alan) or Leo (with Ellen).** Old rule. Works at the Crownado Public Library (`lb_v_ne`),
surfs; volunteers at Grace's night class. Wants nothing from you. Bikes, the beach, the second job. A friend, not a
love interest: reads your papers for you.

**GRACE.** The camp teacher; her voice is the phone lessons. *"In this world, you can talk to every person."*
Teaches by day at the Crownado English School (`es_cc_b2`) and runs a free night class at the Crownado English
Club (`ec_apt_b2`) on B Ave at 6th St. *"I made the app. The app is not a teacher."*

**IVAN.** Shouts at you in Russian on camp day 9, loses the fight: *"OK, OK! Sorry. We are friends?"* Night shift
at Iffy Lube (`il_ad5ne`) on the strip, with Dani / Danny. Fifty words of English. Your muscle, your co-driver,
your chop shop.

**OMAR, LINA, YUSUF, MEI.** The camp four. Omar cooks at KFP (`kfp_ind_ne`, the old Shift Canteen), Lina does the
laundry and the rooms at Motel 5½ (`m5_ad3se`), Yusuf plays in Tenth Street Park, Mei cleans at the Island
Hospital (`hm_hp_main`). All of them pay Vince.

**SAL.** Fifty. *"I drive this taxi every day. I love it!"* Too fast, kind, knows every street. Your first friend,
your driving teacher, the reason you learn *"Slowly, please."*

**OFFICER REYES.** *"Good luck. I really hope you make it."* He means it. Runs the Release Desk at City Hall
(`ch_v_ne`).

**MR. DUNN and SAM.** The first boss (*"Welcome aboard!"* then *"You're fired."*) and the co-worker, at 6 Seven
(`ss_hs_b6`) on Ninth St.

**ORLA and ZIB.** Old designs. Orla talks. Zib is silent, waves, writes everything down. Four-hundred-hour days,
always tired, one boring continent. *"Hollywood is wrong about us. No lasers."* (No lasers. They have one word,
*"Puddle."*, and they use it once.) They pay in money they find in the sea. They want to live here, legally.
They have not told you how they are paying for the trip.

**GOO.** See 4.4. Says *"Blub."* Afraid of the plughole.

**WALTER FINCH (new).** Sixties. Was a radar man on the base for thirty years. Lives in a van parked on the ring road
below the Crest Lookout, by the bridge, with a wall of photographs and string; his telescope stands on the
lookout deck. He says everything twice, the second
time slower, because nobody listens the first time. He is the easiest person on the island to understand, and the
only one telling you the truth. *"They don't blink. Count them. They don't blink."*

**VINCE MARLOW, "Uncle Vince" (new).** Owner of Textbook Pawn & Loan (`pw_j5sw`: WE BUY, WE SELL, LOANS) in the
gritty edge, and of the car pound near it. Lends to people who cannot read what they sign. Friendly, a hand on your shoulder, a pen already out: *"Sign
here, here and here."* His men carry bats, then pistols and sawn-offs. Chapter 3's villain.

**DANI / DANNY CRUZ (new).** Night mechanic at Iffy Lube on the strip (BAY 1 is theirs). Wins the Crown & Anchor's darts
every Friday, races on Sundays. Loud, fearless, funny. Dale wrecked their last car. A friend and a rival at the
darts, not a love interest: the respray, the races, a co-driver.

**LT. KATE / NATE HALE (new).** Navy Shore Patrol, now Rhodes's aide. Dry, by the book, and slowly not. Met on
day 20 behind Rhodes (2.6), the only one there who looks at you as a person; lets you go in the Tailgate Lot after
the shoot-out (2.7): *"I didn't see you. Go."* A love interest.

**GINA / GINO MARLOW (new).** Vince's only child. Works the counter of Textbook Pawn & Loan and keeps his two sets of books in its
stock room. Sharp, sarcastic, scared of him,
wants out. A love interest.

**COMMANDER RHODES (new).** Navy, "Special Projects". Clean, friendly, quiet. Talks in fast idioms and smiles
while you are lost. *"Slowly, please"* does not work on him. He wants the ship. He offers your papers for it. His
men in white carry rifles.
Chapter 4's villain, beaten slowly and clearly, in front of people.

**Smaller parts (old):** the camp guard, the barista, the bartender, the courier, the bus driver, the ER
receptionist, the doctor, Ms. Bell at the library, the driving examiner.

## 6. The places (all on the new map)

**The authority is `PLACES.md`** (30 Nov, Yasin: "rewire the story to the new indoor places and map"): the 53
hand-made rooms that open, who the story puts in each, home, the outdoor places, and what is still to be built.
Indoors the story uses only those 53 rooms and home; every other shop is shut (its sign and a painted room in its
window, seen from the street, never entered). Rooms are named by their room id. Some signs say Crownado, some
Coronado. In short:

| In the story | On the new map |
|---|---|
| Where you land | A small boat from the ship offshore to the bay edge along 1st St by Harbor Freight Station, up the sea wall; Harbor Freight Station's container yard `i_va_w800_n1600_sw` and Bayline Logistics' truck court `i_nw` (industrial docks), at night; the last fence is Bayline's yard fence onto Alameda Blvd |
| The camp, the interrogation room, the ship | Stage sets, ported from the old game |
| The release (day 10) | The Crownado Ferry Landing `fl_ferry`: the camp's boat across the bay, the terminal (ticket windows, DEPARTURES, benches), Sal's taxi bay outside |
| **Home** | The brick house on 10th St (`player_home.json`, `n_hs_b6_tenth`; in the story 15 Tenth Street), rebuilt 30 Nov: downstairs the hall, the living room, the kitchen-diner, the study (the computer for the CV), the bathroom, the utility room; a 16-step stair to the attic: the landing, **your room** and **{H}'s room, locked** (the forms and the tape recorder). Garage on the alley. |
| First job (your pick) | Cashier at 6 Seven `ss_hs_b6` (Ninth St); kitchen hand at Burger Kong `bk_hs_b2` (Amber Ave, the high street); room cleaner at Casa del Mar Inn `ci_wf_b1`; delivery rider for Pizza Hurt `ph_wf_b2w` (the waterfront) |
| The café, the bar | Starducks `sd_b_nw` (the flagship, downtown); The Crown & Anchor `pb_hs_b4`; the rough bar, The Alley Cat `ac_cc_b2` |
| Second job | Crownado Public Library `lb_v_ne` |
| Hospital | Island Hospital: Emergency `er_hp`; INFORMATION, the Atrium Cafe and WARD 3 `hm_hp_main`; the pharmacy, Wallgreed's `wg_hp_west` |
| Check-ins; the hearing | Officer Reyes's release desk in City Hall `ch_v_ne`; the Crownado County Courthouse `ct_cc_b1` (the jury room, courtroom 1) |
| Wake up busted | Crownado Police Front Desk `pd_v_se` |
| The licence | Crownado Driving School `ds_ad5ne` |
| Guns and ammo | Big Bang Firearms `bb_j4se` (gritty edge), `bb_ind_se` (industrial): the counter, the gun wall, the range |
| The first shoot-out | The stadium's Tailgate Lot `n_w_c8` (the lights, the grills, the parked cars) |
| Sal | The taxi bay outside the Ferry Landing `fl_ferry`; the stadium's Tailgate Lot |
| Ivan | The night shift at Iffy Lube `il_ad5ne` (BAY 1, BAY 2, the waiting room; the respray that clears stars); KFP `kfp_ad5ne` next door; the vacant lot (gritty edge) |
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
| Field trips | Amber Ave to Amber Beach Plaza `n_hs_b3_amber`; the stadium's fan plazas and Stadium Walk; the Maritime Museum `mm_ferry`; the University Art Museum `am_un_nw` |
| The ship hides | Glorietta Bay, off the marina's fuel dock |
| They hold Goo | Founders Hall `fh_un_ne` (LECTURE HALL A, the study room, the professors' office), the Quad, outside the campus garage (a closed shell) |
| The last flight | The marina, past the bridge and low along its ramps over Glorietta Bay, round the island ring |
| Races | The island ring (Alameda, Ocean, Glorietta, 1st St), Crown Hill, the Tailgate Lot, J Ave in the docks; fuel and race meets at Shoal `sh_m_ne` |
| The edge | Past the buoys, anywhere |

## 7. The shape

| Part | Days | Missions | Hours | On the screen |
|---|---|---|---|---|
| Prologue: **They Caught Us** | 1–10 | P1–P5 | 0.7 | Get out |
| Chapter 1: **Make Yourself at Home** | 10–12 | 1.1–1.6, W1 | 2.5 | A room, a job |
| Chapter 2: **Forty Light Years** | 13–20 | 2.1–2.7, W2 | 2.3 | Keep the job. What is in the attic? |
| Chapter 3: **The Rent** | 21–30 | 3.1–3.11, W3 | 4.6 | Pay Vince. Then make Vince pay. |
| Chapter 4: **Make It** | 31–40 | 4.1–4.5, W4 | 2.1 | Get everyone home |
| Epilogue: **Day 41** | 41– | E1 | 0.1 | — |

39 missions and 115 cutscenes. The times written on the missions add up to about 12 hours; with the driving,
the nights and a few shifts between them, about 15. Nothing has been played yet, so these are paper numbers. The
open world is at least as much again.

### The story in one paragraph each
- **Prologue.** The old sketches. Then you are over the side of a ship at night and running through a container
  yard with twenty others and the lights coming on. One day in the camp: the morning sport, the people, the fight
  with Ivan. A small room and a question. The Ferry Landing. Sal's taxi, too fast, and a man who hits it.
- **Chapter 1: Make Yourself at Home.** A brick house and a housemate full of quick questions. A locked door. A
  thief on a bike with your dinner. A CV, a bus, an interview you can ruin for fun. A coffee, a friend, a race to
  the beach. A bar, a sailor, a bat from behind the bar, and the back gardens of 10th Street at a run. A first day
  at work, and a
  man in a van who says the birds are not birds. Then a green light at three in the morning.
- **Chapter 2: Forty Light Years.** A jelly in your bedroom says *school* and takes your badge across the roofs of
  the hill and into a building site, where you find a crowbar. You lose the job. You get another one with a minute
  to spare and a bus that stops for one shouted word. The attic door opens: thirty pages about you. The argument,
  the wine, the glass. A bleeding
  housemate, no licence and a patrol car. A doctor who says *should* nine times. Day 20, a tired officer, and a
  man in white in the corner. He has you followed. You meet his men in the stadium's Tailgate Lot, with a pistol from a shop
  called Big Bang.
- **Chapter 3: The Rent.** Everything opens. Zib needs a jacket. Sal thinks you need a licence and a race. Ivan's
  car is in a pound that belongs to a man called Vince, who also owns your housemate's debt, Lina's motel and
  Omar's trolley. The rent is short. You sign. You collect for him, you drive for him, you race for him, and he
  cheats, because it was in the small print. So you go in through his roof. Meanwhile there is something on top
  of the steel works that Walter wants you to see, and Commander Rhodes buys you a coffee in Hotel Bel's Crown Room.
- **Chapter 4: Make It.** The ship is too tired to stay up. It comes down in Glorietta Bay and two aliens move
  into the attic. Rhodes takes Goo. You take Goo back, out of Founders Hall, with a night class as your crew.
  On the last night the Navy shuts the bay, your friends hold a fuel dock with bats, crowbars and a taxi, and
  somebody has to fly a ship that only obeys English. Past the bridge, low along its ramps. Then: *should they stay or should they
  go*, and *who are you?*
- **Epilogue.** Day 41. Nobody is counting. Unless you swim out past the buoys.

## 8. What the game is quietly teaching

Never shown to the player. The old chapters' grammar is all still carried.

| Where | What it carries |
|---|---|
| Prologue | look / go / get down / jump; under, over; *I am*; name, age, job, address; *please speak slowly* |
| 1.1–1.3 | *there is / are*; rooms; *I like / don't like*; *Can I have, I'd like, Would you like*; *can / can't*; directions |
| 1.4–1.6 | past simple (*took, went, met*); *let's*; the time; orders; *usually / sometimes*; *it is / they are*; days, months |
| 2.1–2.2 | *have you ever*; comparatives; *why didn't you*; *going to* |
| 2.3–2.5 | present continuous; left / right / stop; telling what happened; *should / shouldn't* |
| Chapter 3 | *don't*; clothes, colours, sizes; *turn left at, behind, in front of*; numbers and money; food and amounts; *have to*; *want to* |
| Chapter 4 | all of it, fast; *because*; *it means*; telling your own story |
| Every night | the past simple, by scramble; *going to* |
| Every shift | the job's own words, by the old minigames |
| Every chase and race | left, right, straight on, stop, faster, slower: heard at speed |
| Every weapon | the imperative, shouted |

A1 is complete by the end of chapter 2 (where the old game stopped). Chapters 3 and 4 recycle it and reach into A2
only where the old game did.

## 9. Lines: the rules
- Old lines stay word for word wherever the scene survives (already translated, 177 already recorded).
- Hero lines: short A1. Never a line the hero could not build from what they have heard.
- Everyone else talks like a person, and says it again plainly when asked. Finch always says it twice.
- Gold expressions keep their tag and their list (`expr.*`).
- English with Turkish under it, everywhere.

## 10. What has to be built
1. **Places.** The list is `PLACES.md` section 4 (what the story needs that does not exist yet, for Yasin to
   decide): the camp, the interrogation room and the ship (ported sets); a sea wall boarding point and a small boat on
   1st St (P2); the sky wall and backstage; Finch's white van and its inside; home's lock, forms and tape recorder in {H}'s
   room; named people in their rooms (`staff_cast`); the standard office (one room design behind a STAFF door in every
   workplace: the interviews, the pay, the firing); a safe in the pawn shop's stock
   room; a lab corner in Founders Hall's professors' office; the bar props; the buoy line, the shark, the birds,
   Goo, the puddle, the ship. Also a way up Harbor Steel's water tower. Big Bang Firearms needs nothing: its
   counter, gun wall and range are built (`bb_j4se`, `bb_ind_se`).
2. **People.** The two premade heroes (Alan and Ellen: both brunette, both tattooed). Orla, Zib, Goo. Rhodes and
   the men in white. Vince and his men. Finch. Grace, Ivan and the camp
   four in street clothes. The three love interests, each as a woman and a man: {H} (Emma and Jack, needed from
   1.1), Hale and Marlow (not needed until chapters 2 and 3). The two friends: {F} (Mia and Leo) and Dani / Danny.
3. **Creatures.** Birds as real animated models that perch, turn their heads and follow (today they are sound
   only, to be confirmed). A shark (a fin, and one bite).
4. **Vehicles.** The housemate's car. Sal's taxi with a second brake. White Navy vans (the van, repainted). The
   book bike. The ship, flyable once.
5. **Systems.** Cutscenes (`CUTSCENES.md`). Mission cards and medals. Say It on top of CityTalk. The hero
   picker (two premade heroes, at *"Who tells your story?"*). Goo, Goo's words and the Hum meter. **Weapons:**
   the melee holds and swings still to be built (bat, crowbar, golf club, knife), the polymer pistol's hold, the
   molotov throw and its fire; buying guns and ammo at the Big Bang counter; taking a weapon off a person;
   **orders at gunpoint** (*Drop it! Get down! Hands up! Stop! Get out! Go!*) with their reactions (drop the
   weapon, lie down, hands up, freeze, leave the car, drive) and the wrong-word gags. Stars four and five.
   **Love** (`ROMANCE.md`): asking and being asked, yes and no, dates (eating out with the menu and the bill, the cinema, billiards on the kit's pool table), gifts both ways, the hidden heart, the
   jealous scene, {H}'s forgive-or-end choice (2.5) and what it changes later.
   Busted / wasted with Orla's line. Races with a co-driver's calls. The six bird horror games. The sea's
   one-in-ten. The calendar.
6. **Old systems this needs ported** (already on `docs/GAME_PORT_BOARD.md`): money and ATMs (10), jobs and the job
   minigames (11), lessons for Goo School (12), captions and dialogue (13), the alien dream and other minigames
   (14). The old character creator (15) is not needed: two premade heroes instead.
7. **Props already made and not used as weapons** (`assets/story/props/` on `claude/story-art`, 30 Nov; Yasin: keep
   them, "maybe we can place them in the world as props"): the pool cue is the billiards cue. As set dressing: the six
   alien gadgets on the shelves of the ship's round room, the frying pan in the kitchens (home, the restaurants), the
   wrench and the tyre iron on Iffy Lube's bench, the Navy net gun and net in the Maritime Museum's NAVAL AIR case
   (*"Never used."*), the stun rifle in a white Navy van.
8. **UI pages.** The host's forms (printed from your save), the CV, the release paper with three stamps, Vince's
   contract, Ivan's car list, the doctor's note, Zib's notebook, the backstage episode board.
