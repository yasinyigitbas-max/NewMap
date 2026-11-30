# ALIEN STATUS: missions, part 1 (Prologue and Chapter 1)

Version 2 (GTA rework). How to read a mission:
- **From** = the old game's scene it adapts. **Where** = the place on the new map.
- **CUT** = a cutscene. Its number is its row in `CUTSCENES.md`, which names the clips. Every cutscene has a bird
  somewhere in the frame; it is only pointed out here when it matters.
- **PLAY** = you have the controls.
- `(old)` after a line = word for word from the old game's `strings.csv`. `(old pattern)` = an old line with its
  blank filled in. `{NAME}` (the hero: Alan or Ellen, Sal's misreading in P5), `{AGE}` (the hero's own age),
  `{H}` (the housemate, and one of the three love interests: Emma or Jack, by *who catches your eye*), `{F}` (the
  friend: Mia, for both heroes).
- **YOU:** lines are said into the microphone (or typed, or tapped).
- **Carries** = what the mission quietly practises. Never shown. **Gold** = the gold medal.
- There are no faces or lip sync: every beat is played with the body (turning away, a hand on a shoulder, a step
  back, a wide shot).
- **The order and the days** (`DECISIONS.md` 2): P1; P2 and P4 on the night of day 1 (a Wednesday); P3, days 2 to
  9; P5 and 1.1 on day 10 (Friday), with the CV that evening; 1.2, 1.3 and 1.4 on day 11 (Saturday); 1.5 and 1.6
  on day 12 (Sunday). P4 keeps its number but plays second, straight after the capture.

---

# PROLOGUE: THEY CAUGHT US

## P1. INK
**From:** the ink sketches p1–p4. **Length:** 2 min.

1. Black. *"Who tells your story?"* Female narrator / Male narrator `(old)`. This now picks the hero too: one of
   two premade people, a woman or a man, both brunette, both tattooed (she has more). There is no character
   creator. Their names come later, by mistake (P5).
   Under it, a second choice: *"Who catches your eye?"* **Women** / **Men** / **Both**. It picks which version of
   {H}, Hale and Marlow is in your game (`ROMANCE.md` 1); the default is the other sex from the hero. It can be
   changed later in Settings.
2. Four sketches, the old lines:
   *"I was cornered. I had no other way out, so I had to do it."* `(old)`
   *"I tried legal ways, but I was rejected."* `(old)`
   *"I had to take my chance, so I ran for it."* `(old)`
   *"The journey was long and hard."* `(old)`
3. The fourth sketch does not fade. Its ink runs, darkens, and becomes water at night.

## P2. RAN FOR IT
**From:** the gap between sketch 4 and sketch 5 (*"They caught us."*). **Where:** the bay edge along 1st St by Harbor
Freight Station (the sea wall), Harbor Freight Station's container yard (`i_va_w800_n1600_sw`), Bayline Logistics'
truck court (`i_nw`) and Bayline's yard fence onto Alameda Blvd (industrial docks), at night. **When:** day 1, a
Wednesday, night. **Length:** 8 min.

**You do:** run. This is the whole movement system in eight minutes, with nobody explaining it.

- **CUT P2-1 "Over the Side"** (40 s). The black side of a ship lying offshore. A rope net. Twenty people coming
  down it into a small open boat, bags held in their teeth. The boat runs in without lights to the bay edge along
  1st St by Harbor Freight Station, and they climb up the sea wall one by one, the walls of containers beyond it.
  Nobody speaks. A gull on the sea wall turns its head to watch each one come over. You are the ninth. A torch
  comes on, far down 1st St. A whistle. A
  voice through a loudspeaker, in a language you do not have: **"STOP! STAY WHERE YOU ARE!"** Everybody runs.
- **PLAY.** One small word on the screen each time, with its Turkish: **RUN. OVER. UNDER. UP. JUMP. HOLD. WAIT.**
  - **Run** down a lane of containers in Harbor Freight Station's yard. A concrete barrier: **over** it (vault) without slowing.
  - A gap between two containers a shoulder wide: turn sideways and go **through** (squeeze). The man behind you
    is too big, and tears a fence panel off its post to go round instead. You will know him later.
  - A stack two high: run at it and **up** (running wall climb, mantle). Along the tops. A gap of three metres
    to the next stack: **jump**. You hang by your hands (grab) and pull up.
  - A searchlight (on the light tower in Harbor Freight's yard, a prop) crosses the roofs. **Wait**, flat, in the shadow of a container, while it goes over (cover).
  - Down: hang from the edge and **drop**. A woman drops her bag as she lands, and does not stop for it. You can
    pick it up, or not.
  - Bayline's truck court. Guards with torches between the trailers. **Under** a trailer on your stomach. A man is
    already under there. He gives you his hand and pulls you through. *"Up! Up!"* It is the only English he has.
  - A warehouse wall with a ledge the width of a foot: back to the wall, **hold**, and edge along it over the
    dark court (ledge sidle). A pipe across to the next roof: walk it (beam).
  - The last fence: Bayline's yard fence. Wire, three metres, and on the other side Alameda Blvd, empty under
    its street lights, and the grass of the old base land beyond. Run at it, **up**, hands on the top.
  - The voices behind you all the way are the first English you ever hear: **"Stop!" "Get down!" "Don't move!"
    "Hands up!"**
- **CUT P2-2 "They Caught Us"** (30 s). Your hands on the top wire. Alameda Blvd, the street lights, the dark
  grass. A hand closes on your ankle. The fence going past upward. Gravel. Boots. Torch beams crossing. The others in a
  line on their knees with their hands on their heads: the big one, the woman without her bag, the man from under
  the trailer. On the fence above them, the gull. It turns its head towards you, and for one frame its eye flicks
  green. Nobody sees it but the camera. A torch in your face; the guard's hand on your shoulder, pulling you up out
  of the line. **Guard:** *"You. Come with me. They have questions for you."* `(old)` You do not understand a
  word. He walks you off towards a lit door. The picture turns to ink:
  *"They caught us."* `(old)`
- Black. One question, two buttons `(old)`: *"Do you know English?"* → **I know basic English** / **Hiç İngilizce
  bilmiyorum**. It no longer skips anything. It sets the help: Turkish under every line, or only when you ask.

**Carries:** *run, over, under, up, jump, wait*; and four orders you will give back later.
**Gold:** never caught in the light; the bag picked up; under four minutes.

## P4. WHO ARE YOU?
**From:** sketch p7, the interrogation office, p9, p10. (The old character creator is gone: the hero was picked
in P1.) **Where:** the interrogation room (a stage set ported from the old game, `PLACES.md` section 4).
**When:** the night of day 1, straight after P2's capture (it keeps its number but plays before P3). The hero has
no English yet, so the empty name box is true. **Length:** 4 min.

- **CUT P4-1 "Another One"** (20 s). A small room, a metal desk. An officer, tired, a file. *"Ahh, another one...
  Who... are... you?"* `(old)` You open your mouth. Nothing.
- **PLAY: the file.** He does it one box at a time and waits after each one: *"Name?" "Age?" "Country?" "Job?"*
  You have the buttons and none of the words. What comes out is your own language (four short lines, written out
  in the script so they can be recorded), and he cannot write it down. He looks at you, sighs, and fills in what
  he can see: an age, a height, *brown hair*. The box for the name stays empty the longest. Then he writes in it
  the only word he has for you.
- **CUT P4-2 "Status"** (20 s). He closes the file. A stamp comes down. The camera holds on it: **STATUS: ALIEN.**
  Above it, in the name box, in his tired capitals: **ALIEN.**
  *"Okay, now you wait."* `(old)` Outside the window bars, in the dark, a pigeon.

## P3. MORNING SPORT
**From:** the camp, days 1–10. **Where:** the camp yard (the old game's set, a stage set: `PLACES.md` section 4).
**When:** days 2 to 9, and the morning of day 10. **Length:** 12 min.

**You do:** a race, a breakfast, four conversations and a fist fight.

- **CUT P3-1 "Welcome to the Camp"** (30 s). Day 2. A line of people in orange shoes in a wire yard. The guard
  walks the line. *"Where am I? I don't understand anything."* `(old)` **Guard:** *"Hello. Welcome to the camp."*
  `(old)` *"Listen to me. Now: look right."* `(old)`
- **PLAY: roll call.** He points, he says it, the line looks. *Look right. Look left. Look up* (a helicopter).
  *Look down* (your shoes). *"Good! Right, left, up, down."* `(old)`
- **CUT P3-2 "Waiting"** (25 s). The sixth sketch: *"Then I waited, and waited. They gave us books. I needed to
  learn."* `(old)` The same yard at dawn, eight times, fast. Grace's board changes behind the line each day: A to
  G, H to N, O to U, V to Z, numbers, *I am, you are, he is, she is, we are, they are.* The old ten days, in
  twenty seconds.
- **PLAY: Day 9, the race.** *"Morning sport!"* `(old)` Six runners: you, Omar, Lina, Yusuf, Mei and the big man
  who tore the fence panel off. The guard calls each thing a second before it comes: *"Go forward!" "Get down!" "Go
  under!" "Jump!" "Jump over!"* `(old words)` *"Up!" "Down!" "Left!" "Right!"* (two gates, one shut). It is the
  docks again, in daylight, with a man shouting the names of what your hands already know. *"Up, down, under,
  over. Good."* `(old)`
- **PLAY: breakfast and people.** **YOU:** *"Water, please."* `(old)` *"Food, please."* `(old)`
  **Grace:** *"Hello! I am Grace. I am your teacher."* `(old)` *"Today: people. You can talk to everybody. Go to
  a person and press Use."* `(old)`
  - Omar, the hand under the trailer: **YOU:** *"Hello!"* **Omar:** *"Hello, my friend!"* `(old)` Half his bread.
  - Lina: **YOU:** *"Good morning!"* **Lina:** *"Good morning!"* `(old)` If you have her bag, this is when you
    give it back. She ties your shoe so it stays on.
  - Yusuf, with a chess board made of bottle tops: **YOU:** *"Thank you."* **Yusuf:** *"You are welcome."* `(old)`
    He gives you a white bottle top: a pawn.
  - Mei, asleep sitting up: **YOU:** *"Are you tired?"* **Mei:** *"Yes, I am. I am very tired."* `(old)`
  **Grace:** *"Good! In this world, you can talk to every person."* `(old)` She gives you the book.
  The notice board `(old)`: a list of numbers. One line is new: **RELEASE, DAY 10** and the number on your shirt.
- **CUT P3-3 "Your Shoes"** (20 s). The big man crosses the yard at you. **Ivan:** *"Ey! Ty chto, smeyoshsya?"*
  `(old)` *"Tvoi botinki smeshnye!"* `(old)` He points at your shoes. *"I don't understand him. He is angry!"*
  `(old)` He pushes you in the chest. A ring of people forms.
- **PLAY: the fight.** Hands up, punch, block, step (the new game's combat; the old *"Hit the back of your phone!
  Hard!"*). He is slow and very strong. Four good hits.
- **CUT P3-4 "We Are Friends?"** (25 s). He sits down hard in the dust, feels his jaw, and laughs. **Ivan:** *"OK,
  OK! Sorry. We are friends?"* `(old)` **YOU:** *"We are friends."* `(old)` He holds out a hand the size of a
  plate. **Guard:** *"Hey! No fighting! You are friends now."* `(old)`
- **CUT P3-5 "Goodbye"** (30 s). Day 10, early morning, the gate. **Grace:** *"Very good! You are ready. Good luck
  out there."* `(old)` **YOU:** *"Thank you, Grace. Goodbye!"* `(old)` **Grace:** *"Goodbye! Maybe we will meet
  again."* `(old)` She puts a hand on your shoulder, then steps back. The gate opens on the jetty; the boat is
  waiting. The last sketch: a boat, crossing a bay towards an island's lights. *"Now my new story starts."* `(old)`

**Carries:** look and move words; hello, thank you, please; *we are friends*.
**Gold:** win the race; talk to all four; take no more than one punch.
**The camp four come back early:** Omar at KFP `kfp_ind_ne` (an open-world stop from 1.5), Lina at Motel 5½ on
the book run (2.2), Mei in the ER (2.4).

## P5. ON UNCLE SAM
**From:** the old game's gate and taxi (Day 10). **Where:** the Crownado Ferry Landing (`fl_ferry`: the
terminal, and the taxi bay outside it); 4th St over Crown Hill; down Amber Ave; 10th St. **When:** day 10, Friday,
the morning. **Length:** 12 min.

**You do:** take your thirty days, learn *"slowly, please"*, ride across the island, and meet road rage and the
police in the first five minutes.

- Title: **Day 10. Crownado Ferry Landing.** `(old card, new place)`
- **CUT P5-1 "Thirty Days"** (50 s). The camp's boat across the bay, the released on its benches in orange shoes.
  It ties up at the Ferry Landing. In the terminal, past the ticket windows, the DEPARTURES board and the benches,
  a release officer with a list. **Reyes:** *"Hey, you! Wait a moment, please."* `(old)`
  He gives you a phone and a folded paper. *"We put the grammar and vocabulary apps on your phone."* `(old)`
  *"Study them, and find a job as soon as possible."* `(old)` *"We will test you regularly."* `(old)` He opens
  the paper: three empty boxes, **DAY 20, DAY 30, DAY 40.** *"You have to learn the language if you want to live
  in the US."* `(old)` *"Good luck. I really hope you make it."* `(old)` **YOU:** *"Thank you, sir."* `(old)`
  **Reyes:** *"You're welcome. Take care."* `(old)` On the paper, an address: **15 Tenth Street.**
- **PLAY: the terminal doors.** A man sitting by the terminal doors holds out a cup. *"Spare a dollar, friend?"*
  You have twenty. Give one, or not. (The first stranger. He remembers.) Outside, in the taxi bay, a taxi.
  `(old: "Get in the taxi.")`
- **CUT P5-2 "Too Fast"** (40 s). You get in the back. **Sal**, turning round, one breath: *"Hey, welcome back,
  buddy! Long deployment, huh? Where to, what's the address?"* `(old)` On the screen it is one word, as the old
  game wrote it: *Heywelcomebackbuddy! Longdeploymenthuh? Whereto, whatstheaddress?* A new line appears among
  your choices and never leaves: **YOU:** *"Sorry, I am new here. Please speak slowly."* `(old)`
  **Sal:** *"Oh! You are new here. Not a sailor. No problem."* `(old)` *"ADDRESSSSS?"* `(old)`
  **YOU:** *"To 15 Tenth Street."* `(old pattern)` A gull lands on the roof sign as he pulls out.
- **PLAY: the ride** (you look, you answer). *"Your... NAME?"* `(old)` You have no answer, so you hold out the
  release paper. He reads it at forty miles an hour, one eye on the road: NAME: ALIEN. **Sal:** *"Alan! Nice to
  meet you, Alan."* (or *"Ellen!"*) You do not correct him. By day twelve the whole island says it.
  *"So... can I ask? How old are you?"* `(old)`
  **YOU:** *"I am {AGE} years old."* `(old)` **Sal:** *"{AGE}? Nice! Age is just a number, my friend."* `(old)`
  *"Me? I am fifty. I drive this taxi every day. I love it!"* `(old)` *"And what do you do? What is your job?"*
  `(old)` You say the job you had at home (the old vocations, a choice of line, not a creator). Sal is
  impressed. It is the last time anyone is.
  Up 4th St. At the top of Crown Hill he slows for the view. *"Welcome to Coronado, my friend. You will like it here. Sun,
  sea, and good people."* `(old)` *"Look left: the stadium. Look right: the hospital. Straight on: the beach."*
  Each thing you look at as he says it drops a pin on your map.
  *"Is this your first time in America?"* `(old)` **YOU:** *"Yes, it is."* `(old)` *"Don't worry. People here are
  friendly. Have fun!"* `(old)`
- **CUT P5-3 "Good People"** (25 s). Down Amber Ave, at Amber and 7th. A car hits the back of the taxi. Its driver is out before
  it stops, shouting. Sal's hands go up. *"Stay in the car, buddy."*
- **PLAY: your call.**
  - Stay: Sal does it with open hands: *"Sorry! My fault! No problem!"* The man calms down.
  - Get out and say it: **YOU:** *"Sorry!"* The same.
  - Get out and hit him. He hits back. People film. One star.
  - Get in **his** car while he is shouting at Sal, and drive away in it. Two stars, and you learn what a patrol
    car does.
- **CUT P5-4 "Not You"** (20 s). Sal's taxi pulls alongside wherever you ended up, back door open. He looks at
  the paper in your hand. *"No police for you, my friend. Not you. Get in."* He goes down an alley with his
  lights off until the stars blink out.
- **CUT P5-5 "Next Time You Pay"** (30 s). The brick house on the hill. **Sal:** *"Listen. 6 Seven, on
  Ninth Street. They need a cashier. Go and ask them. Say: I want a job."* `(old pattern)` (6 Seven (`ss_hs_b6`),
  the old Hilltop Market, one street down the hill.) *"It's on Uncle Sam this time,
  but next time you pay."* `(old)` **YOU:** *"Thank you! Have a nice day!"* `(old)` **Sal:** *"You too, buddy! See
  you around!"* `(old)` His card: **S**.
- **The island is open.** From here you can go anywhere and take anything. The letter **H** is on the front door.

**Carries:** *I am ...*, name, age, job, address; *please speak slowly*; first gold lines.
**Gold:** three pins on the hill; no star.

---

# CHAPTER 1: MAKE YOURSELF AT HOME (days 10 to 12)

Day 10 (Friday): P5, 1.1, and the CV that evening (1.2's first beat). Day 11 (Saturday): the interview at ten
(1.2), Starducks and the race (1.3), the Crown & Anchor that night (1.4). Day 12 (Sunday): the first shift (1.5);
that night, the third out of the camp, the ship (1.6). Finch is not in chapter 1: W1 opens chapter 2 on day 13.

## 1.1 WELCOME HOME
**From:** the flatmate scene. **Where:** home, 15 Tenth Street (`player_home.json`, `PLACES.md` section 2: the
hall, the living room, the kitchen-diner, the study, the bathroom, the utility room; the attic up sixteen steps),
and the alleys behind it. **When:** day 10, Friday, afternoon to night. **Giver:** H.
**Length:** 18 min.

**You do:** learn the house, order dinner, chase the man who steals it, and creep up the stairs.

- **CUT 1.1-1 "The Door"** (35 s). *"So this is my new home!"* `(old)` The door opens before you knock.
  **{H}:** *"Hi! You must be my new flatmate. Welcome home! Come in, come in! I'm {H}."* `(old)`
  **YOU:** *"Hi, I am {NAME}."* `(old)` **{H}:** *"Nice to meet you! Make yourself at home."* `(old)`
- **PLAY: the tour, at {H}'s speed.** The hall, the living room, the kitchen, the bathroom `(old: "This is the
  hall." ...)`. {H} names things without stopping `(old: "There is a ...", "There are some ...")`, then turns
  round: *"Quick question! Is there a TV in the living room?"* `(old)` **YOU:** *"Yes, there is."* `(old)`
  **{H}:** *"Good! You learn fast."* `(old)` {H} writes something on a hand.
  Up the sixteen steps to the attic landing, with its railing and two doors: *"And this is your room."* `(old)`
  (the guest room) *"That door is my room. It's locked."* `(old)` (the bedroom under the ridge) *"Please don't go
  in, OK?"* `(old)` **YOU:** *"OK. No problem."* `(old)` You put down what you own: the book, the pawn.
- **PLAY: dinner.** *"Oh, it's dinner time. I'm hungry! Are you hungry?"* `(old)` **YOU:** *"Yes! Me too."* `(old)`
  *"Do you like pizza?"* `(old)` → *"Yes, I do. I like pizza."* / *"No, I don't. I don't like pizza."* `(old)`
  **YOU:** *"Do you like tacos?"* `(old)` **{H}:** *"Yes, I do! I love tacos. But I don't like fish."* `(old)`
  *"So, what do you want? Pizza or tacos?"* `(old)` *"Great! Here, call them. You order. Good practice!"*
  `(old pattern)` On the phone, the shop you picked (pizza from Pizza Hurt (`ph_wf_b2w`, the waterfront
  branch, the one with the riders), tacos from Taco Hell (`th_b1_be`)): *"Pizza Hurt, hello! What can I get
  you?"* / *"Taco Hell, hello! What can I get you?"* `(old pattern)` **YOU:** *"Can I have a large
  pepperoni pizza, please?"* / *"Can I have four tacos and a quesadilla, please?"* `(old)` *"Sure. Anything to
  drink?"* `(old)` **YOU:** *"Yes, a soda, please."* `(old)` **YOU:** *"My address is 15 Tenth Street."*
  `(old pattern)` *"OK! That's 24 dollars. It's on the way."* `(old pattern)` The money line follows what you
  gave the cup man in P5: *"Hmm. I only have twenty dollars..."* `(old)` if you gave nothing, *"Hmm. I only have
  nineteen dollars..."* `(old pattern)` if you gave one. **YOU:** *"I can pay!"* `(old)` **{H}:** *"No, no. It's on me tonight! You pay next
  time."* `(old)`
- **PLAY: the lost courier** (the shop's own rider, a man: `npc_10` in the shop's uniform skin). The phone again: *"Hi! I'm on Tenth
  Street. Which house is it?"* From the gate you tell him what is really there: **YOU:** *"It is a brick house." "There is a red door." "There are two
  trees."* True lines turn his bike light your way. A false one sends him up the neighbour's path.
- **CUT 1.1-2 "Enjoy Your Meal"** (20 s). The courier at the gate with the box held out. **Courier:** *"Here you
  go! Enjoy your..."* A man on a bike comes out of the dark, takes the box out of his hands and his wallet out of
  his back pocket in one move, and is gone down the alley. The courier looks at his hands. **{H}**, from the door:
  *"MY TACOS!"*
- **PLAY: the chase.** He rides the alleys behind 10th. You are on foot, and the gardens of the hill rows cut
  every corner he has to go round: over a fence, across a lawn, down a garage roof, drop. Or take {H}'s beach
  cruiser from the garage wall. Or the neighbour's car. Shove him off, or shout it: **YOU:** *"Stop!"* (He
  looks back, and hits a bin.) The box slides ten metres on its lid.
- **CUT 1.1-3 "Delicious"** (25 s). The table in the kitchen-diner. The box, open. Everything inside is on one side.
  *(Ten minutes later...)* `(old)` **YOU:** *"This is delicious!"* `(old)` **{H}:** *"So! What food do I
  like?"* `(old pattern)` **YOU:** *"You like tacos!"* `(old)` **{H}:** *"I'm full! OK, I'm going to my room
  now."* `(old pattern)` From the stairs, over a shoulder: *"There is a computer in the study. Look for a job!"*
  `(old pattern)` {H} goes up to the attic and in at the locked door. Click: locked again from inside.
- **PLAY: the noise.** Your room in the attic; {H}'s is across the landing. *A strange noise from {H}'s room...*
  `(old pattern)` *"Hmm. Strange..."* `(old)` Go down to the study (1.2's first beat). Or cross the landing first:
  walk slowly and the old boards stay quiet. At the door, a click, the hiss of a tape (the tape recorder is in
  there, with the forms), and your own order from the phone, in your own voice. (If you refused the microphone,
  the tape plays the hero's recorded take of the same line.)

**Love:** {H} is the first of the three people you can fall for (`ROMANCE.md`), and the only one you live with.
Dinner here is the first date, though nobody calls it that: tacos eaten with your hands, *"So! What food do I
like?"*, and *"Night night!"* through a locked door.
**Carries:** *there is / there are*, rooms and things, *I like / I don't like*, *Can I have ...?*, your address.
**Gold:** the courier straight to the door; the thief down in under a minute; you heard the tape.

## 1.2 FINGERS CROSSED
**From:** the PC and CV, Day 2, the interview. **Where:** home, the streets, 6 Seven (`ss_hs_b6`) on Ninth Street.
**When:** the CV on the evening of day 10 (Friday); the interview at ten on day 11 (Saturday). **Giver:** H.
**Length:** 25 min.

**You do:** write a CV, cross town against a clock any way you like, and get through (or wreck) an interview.

- **PLAY: the Jobs page** (day 10, that evening, at the computer in the study; {H} sent you there from the
  stairs in 1.1). Four places take people with no papers and no English: **cashier** at 6 Seven (`ss_hs_b6`) on
  Ninth Street (Sal's tip), **kitchen hand** at Burger Kong (`bk_hs_b2`) on Amber Avenue (the high street),
  **room cleaner** at Casa del Mar Inn (`ci_wf_b1`) on the waterfront, **delivery rider** for Pizza Hurt
  (`ph_wf_b2w`) on the waterfront. Only 6 Seven is hiring today; the other three say *"Full this week."* and open
  as open-world shifts after 1.5. Your old job is on the page too. It says *"Not yet."*
- **PLAY: the CV** (old CV app). Name, age. Four skills: tap and say *"I can ..."* or *"I can't ..."* `(old)`.
  *"Can you drive?"* → *"Yes, I can."* / *"No, I can't."* `(old)` Send. *"Thank you for your CV! Please come to
  an interview."* `(old)` *"What a day! I hope something comes up. Fingers crossed! Time for bed."* `(old)`
- **CUT 1.2-1 "Rise and Shine"** (35 s). Day 11, Saturday, morning light. **{H}:** *"Good morning! Rise and shine! How are you?"*
  `(old)` **YOU:** *"I'm fine, thanks."* `(old)` Your phone: *"Job: cashier. 6 Seven, Ninth Street. Today at
  10 a.m."* `(old pattern)` {H}, with a pen and a form half hidden under a magazine: *"Oh, hi! Sorry, what
  was your name again?"* `(old)` *"And how old are you?"* `(old)` *"What do you do? What is your job?"* `(old)`
  **YOU:** *"I have a job interview today! I am in a hurry."* `(old)` **{H}:** *"Oh, great! Take the bus. It is
  fast."* `(old)` *"Go out of the house. Walk to Amber Avenue. The bus stop is on Amber Avenue. It is between
  9th Street and 10th Street."* `(old pattern)` *"Break a leg!"* **YOU:** *"Break a leg? What does that mean?"* `(old)`
  **{H}:** *"It means good luck! Go, go, go!"* `(old)`
- **PLAY: get there by ten.** No pin unless you ask for one (**YOU:** *"Sorry? Where?"* → *"Look at your map.
  The bus stop is on it."* `(old)`). The clock is on the screen. The bus, the bike, your feet, or somebody's car. (6 Seven is one street down the hill:
  the bus goes round by Amber, your feet cut through the back gardens.)
  - **A stranger.** At the corner a woman stands by a dead car. *"Excuse me! Can you help me? Can you push?"*
    Forty seconds of your clock. She gives you five dollars and a gold line: *"You're a lifesaver!"*
  - Take a car and you are early, and the owner is on the phone to the police.
- **CUT 1.2-2 "Welcome Aboard"** (set-up, 15 s). Through the STAFF door, **the standard office** (`PLACES.md`
  section 4): a desk with a computer and papers, the boss's chair and one for you, a filing cabinet, a window with
  its blind down, the staff noticeboard (RULES, the rota), a wall clock, a plant. Mr. Dunn behind the desk.
  Through the open door, Sam at the till. *"I'm a bit nervous... OK. I can do this!"* `(old)`
- **PLAY: the interview.** Five questions (old `cv_interview.json`). Each has a true answer, a brave one and a
  silly one. He answers what you said: *"Hmm... that is a strange answer. I'll write that down."* `(old)` *"Ha!
  Very funny. But this is a job interview."* `(old)` *"Oh. OK... I see. Next question."* `(old)`
  - Pass: *"Very good! You are our new cashier. You start tomorrow at nine o'clock. The pay is 80 dollars a
    day."* `(old pattern)` *"Welcome aboard!"* `(old)` **YOU:** *"Thank you very much! See you tomorrow."* `(old)`
    *"Yes! I have a job!"* `(old)`
  - Three silly answers: *"I'm sorry, I can't give you the job today. Come back tomorrow at ten and try again."*
    `(old)` The interview cannot end the story. You are on the pavement outside when Sam comes out after you and
    holds up a finger: wait. Sam goes back in. Through the window: Sam at the office door, arms wide; Mr. Dunn's
    hands up; Sam not moving. Sam comes back out. **Sam:** *"I told him. Give them a day."* Mr. Dunn in the
    doorway behind, arms folded: *"Tomorrow at nine. One day. Then we see."* You start on probation; everything
    after is the same.

**Carries:** *can / can't*; directions; talking about yourself.
**Gold:** no pin asked for; on time; hired without Sam's help. (Hidden medal: *"Three silly answers."*)

**W1 (Finch, "They Don't Blink") is not in chapter 1.** It opens chapter 2 on day 13, after the green light
(`MISSIONS_2_CH2.md`). Before that, hitting a bird starts the horror games anyway, unexplained.

## 1.3 COFFEE'S ON ME
**From:** the phone call and the café. **Where:** Starducks (`sd_b_nw`), the flagship, the brick corner café at
the main junction downtown; 10th St and down to the waterfront, the town beach (`f_sw`, Glorietta Bay). **When:**
day 11, Saturday, lunchtime, straight after the interview. **Giver:** H (phone). **Length:** 18 min.

**You do:** order in a lunch queue, carry a tray through a crowd, make a friend, and race them to the sea.

- **PLAY: the call.** *"{H} is calling..."* `(old)` **{H}:** *"Hi! How was the interview? Tell me!"* `(old)`
  **YOU:** *"I have a job!"* `(old)` **{H}:** *"Wow, well done! Let's celebrate. Meet me at Starducks!"*
  `(old pattern)` **YOU:** *"Great! See you soon. Bye!"* `(old)` (This is the only time {H} hears about the
  job. On the probation path, the same line: Sam got you a day, and it is a job.)
- **CUT 1.3-1 "Over Here"** (20 s). In at the corner door. The café, busy: the window bar full of laptops, a
  group at the long communal table under the pendants, families in the booths along the brick wall. **{H}** has
  the best seat, the lounge corner in the side window, the sofa with its back to the glass, and is waving from it:
  *"Hey! Over here! Come and sit down."* `(old)` **YOU:** *"Thanks! Let's have a coffee. Coffee's on me!"* `(old)` **{H}:** *"Really? Thank
  you! I'd like a latte, please."* `(old)`
- **PLAY: the queue.** Along the counter: the pastry case first (you decide there), ORDER HERE at the till, PICK
  UP HERE at the far end, milk and sugar at the condiment station. Four people ahead. You hear each one order: the lines you are about to need, in three
  voices. Then it is you, the barista is quick, and the man behind you has no time.
  **Barista:** *"Hi there! What can I get you?"* `(old)` **YOU:** *"Can I have two lattes, please?"* `(old)`
  *"Sure. Small or large?"* `(old)` **YOU:** *"Large, please."* `(old)` *"Anything else?"* `(old)` **YOU:** *"Yes.
  I'd like two cookies, please."* / *"No, thank you. That's all."* `(old)` *"That's 14 dollars, please."*
  `(old pattern)` *"No worries. You can pay by QR code."* `(old)` *"Thank you! Here you go."* `(old)`
  **The tray:** two full cups from PICK UP HERE across the whole room to the side window: past the end of the
  communal table, between the two-tops. Bump someone: **YOU:** *"Sorry!"*
- **CUT 1.3-2 "Nice to Meet You"** (60 s). You take an armchair across the coffee table from {H}. **{H}:** *"To
  your new job! Cheers!"* `(old)` **YOU:** *"Cheers!"* `(old)` In the other armchair, behind a stack of library
  books on the coffee table: **{F}:** *"Hello!"* `(old)` *"I'm {F}. What's your name?"* `(old)` *"Nice to meet you!"*
  `(old)` *"Are you new here? Where do you live?"* `(old)` **YOU:** *"Yes, I am. I live in Coronado."* `(old)`
  *"Cool! What do you do?"* `(old)` **YOU:** *"I am a cashier. I start tomorrow!"* `(old pattern)` **{F}:** *"Nice
  one!"* `(old)` *"I work at the library. I read a lot."* `(old)` **YOU:** *"Do you like your job?"* `(old)`
  **{F}:** *"Yes, I do. I love it! And I surf every weekend."* `(old)` *"Can you surf?"* `(old)` → *"Yes, I
  can."* / *"No, I can't."* `(old)` → *"Great! We can surf together one day."* / *"No problem. I can teach
  you!"* `(old)` **YOU:** *"Would you like a coffee?"* `(old)` **{F}:** *"Oh, thanks! But I can pay."* `(old)`
  **YOU:** *"No, no. It's on me."* `(old)` **{F}:** *"That's so nice! Thank you."* `(old)`
  **{H}:** *"A new job AND a new friend! Not bad!"* `(old)`
- **CUT 1.3-3 "Race You"** (15 s). Outside the corner door, at the crossing. {F} unlocks a beach cruiser and nods at the one next to it. **{F}:**
  *"I'm going to the beach. Can you ride a bike?"* Before you answer: *"Race you!"*
- **PLAY: the first race.** Bikes, from the junction outside Starducks along 10th Street and down to the waterfront: traffic, a bus pulling out,
  people crossing. {F} is ahead and calls the road back to you: *"Left! Go round! Watch out! Stop, stop,
  stop... go!"* Hear it and you keep your speed.
- **CUT 1.3-4 "The Buoys"** (30 s). The town beach on the waterfront (`f_sw`): the lifeguard towers, the
  umbrellas, the boardwalk, the public pier beside it. Bikes dropped in the sand. {F} points out past the swimmers
  at a line of orange floats. **{F}:** *"To the buoys and back. Not past the buoys."* **YOU:** *"Why?"*
  **{F}:** *"Sharks."* A pause. *"Everybody says sharks."* On the nearest buoy sits a gull.
- **PLAY: the swim.** To the line and back. (You can keep going. Nine times in ten, see OPEN_WORLD.md.)
  **{F}:** *"I have to go. See you soon!"* `(old)` *"What a day! A job, a flatmate and a new friend."* `(old)`

**Friends:** {F} is a friend, not a love interest (`OPEN_WORLD.md`, People). At the buoys, a bet: *"Last one to the buoys buys the next coffee."* On the sand, a number on the back of your hand: the surf next Saturday (day 18).
**Carries:** *Can I have, I'd like, Would you like*; sizes and prices; small talk; *can*; road words at speed.
**Gold:** ordered before the man behind sighed; nothing spilled; first to the sand.
**Opens:** F at the beach; bike races.

## 1.4 FIRST ROUND
**From:** ch1 drinks. **Where:** home; The Crown & Anchor (`pb_hs_b4`) on Amber Ave (the high street), south (a long narrow pub:
the pool table in the window, the dartboard on the left wall by the door, the bar and its stools down the right
wall, booths down the left, QUIZ NIGHT and KARAOKE on the back wall by the jukebox, a back door); the back gardens
of the hill rows up to 10th St. **When:** day 11, Saturday, evening and night. **Giver:** H. **Length:** 20 min.

**You do:** tell your day, play darts, order at a bar, and leave by the back in a hurry.

- **CUT 1.4-1 "Tell Me Everything"** (25 s). The living room. **{H}:** *"Hey, you're home! So... how was your
  day?"* `(old)` **YOU:** *"It was great!"* `(old pattern)` **{H}:** *"Wow! Tell me everything. What did
  you do?"* `(old)` ({H} already knows about the job from the call in 1.3; this is the rest of the day.)
- **PLAY: your day, in tiles.** Pictures of what you really did. Put them in order, then build each sentence
  from word tiles and say it. The past is in the tiles, and so is the trap (*took / taked, went / goed, met /
  meeted*): **YOU:** *"I took the bus and I went to the interview."* `(old)` *"I met the manager. He asked a lot
  of questions."* `(old)` *"I answered all the questions."* `(old pattern)` *"Then I went to the beach with
  {F}."* Pick *taked* and {H} laughs: *"Took! But I understand you."* (This is the alien dream, the night before,
  played with a human who is listening very carefully.)
- **CUT 1.4-2 "Not in That"** (20 s). **{H}:** *"We should celebrate! Let's go for a drink!"* `(old)` **YOU:**
  *"Good idea! Let's go!"* `(old)` *"Great! Let's go tonight at seven. There's a nice bar near here: The Crown &
  Anchor."* `(old pattern)` *"I'm not working tonight. I swapped my shift!"* (Saturday is one of {H}'s Pizza Hurt
  nights.) {H} looks at your camp clothes, goes out, comes back, and a shirt hits you in the face. *"I'll go
  first and get a table."* `(old)`
- **PLAY: the bar.** {H}, from a booth on the left wall: *"Hey! Over here!"* `(old)` *"This is a nice place,
  right?"* `(old)` **YOU:** *"Yes, it is! The first round is on me."* `(old)` **Bartender** (33, `npc_37`):
  *"Good evening! What can I get you?"* `(old)` **YOU:** *"Two lemonades, please."* / *"Two iced teas, please."* /
  *"Two beers, please."* `(old)` Beers: *"Can I see your ID, please?"* `(old)` → *"Sure. Here you are."* `(old)`
  You hold out the release paper. He reads it: NAME: ALIEN. STATUS: ALIEN. He looks at the paper, at you, at the
  paper, and puts two beers on the bar without a word. *"Anything to eat?"* `(old)` (The food comes from the bar
  itself.) **{H}:** *"Hey, no! It's my treat tonight. You can pay next time!"* `(old)` *"To your new job!
  Cheers!"* `(old)`
  **Darts.** The board by the door. {H} throws first. 301 down to zero: you throw, the number left comes up on
  the screen, and you say it. (The tavern's darts league starts here.)
  **{F}** comes in with wet hair: *"Hey! What a surprise! Hello again!"* `(old)` *"Good luck tomorrow! I have to
  go. Have fun!"* `(old pattern)`
- **CUT 1.4-3 "My Uniform"** (25 s). Three sailors, off duty, at the pool table in the window. One steps back for
  a long shot and sits on your table. Your drink goes down the front of his whites. He turns round slowly. He is
  loud and fast and you get one word in five. His two friends stand up. The bartender takes the good glasses off
  the shelf.
- **PLAY: your call.**
  - **Talk.** **YOU:** *"Sorry!" "My fault."* And the one that ends it at once: *"It's on me."* You buy him a
    drink; he calls you buddy. (A gold line, used.)
  - **Fight.** Three sailors, then five (two more off the bar stools). Fists first; then the bartender's baseball
    bat, from under the bar, is yours if you vault the bar for it. Chairs. {H} on a table with a tray, hitting
    anything in white. People film. Then blue light through the window: two stars.
  - Either way, two city police officers (`npc_07`, `npc_08`) come in and walk the sailors out. After a fight,
    they come for you too.
- **CUT 1.4-4 "Back Door"** (15 s, only after a fight). **{H}**, holding the pub's back door open with a foot:
  *"Not you! You can't! RUN! I'll see you at home!"*
- **PLAY: the gardens.** Three hundred metres up the hill to your own back gate with torches behind you: fence, lawn,
  a shed roof, a washing line, a drop into the alley, your garage. Wait in the dark until the stars go out.
- **CUT 1.4-5 "Good Night"** (15 s). *Two hours later...* `(old)` The hall. **{H}:** *"Wow, it's late! You start
  work tomorrow."* `(old)` **YOU:** *"OK. Good night! See you at home."* `(old)` Through the landing window, on
  the gutter, a pigeon.

**Love:** {H}'s night. {H} throws a shirt at you, buys the round, stands on a table with a tray for you if it comes
to that, and at the bottom of the stairs at midnight: *"I'm glad it's you. The new flatmate, I mean. Night night!"*
After this night, 2.3 hurts.
**Who is in it:** {H}, {F}, the bartender, the sailors and the bat. Nobody else from the cast.
**Carries:** the past (*took, went, met, answered*); *let's*; numbers (darts); calming lines.
**Gold:** either: no fight and the gold line; or five sailors down and home with no arrest.
**Opens:** the Crown & Anchor darts league; the **baseball bat** (if you fought: the bartender's, and he does not ask
for it back; if you talked: he leaves it by the back door for you, *"In case. Sailors."*).

## 1.5 RISE AND SHINE
**From:** ch2, the first work day. **Where:** home; 6 Seven (`ss_hs_b6`) on Ninth Street (the one first job: the clerk's counter between the right-hand windows, facing the door, the cigarettes behind it; the
coffee and roller grill on the right wall; four aisles; the cold drinks along the back; the stock room behind the
navy partition; the standard office behind the STAFF door), the flats over it (`apt_stucco3_cream`) and its back
yard. **When:** day 12, Sunday. **Length:** 25 min.

**You do:** get to work on time, follow the boss's orders, work a shift, and run down a thief.

- *"What a night! Tomorrow is my first day at work. Time for bed."* `(old)`
- **CUT 1.5-1 "Beep"** (25 s). *Beep! Beep! Beep!* `(old)` A hand finds the clock. *"Oh! What time is it?"* `(old)`
  **YOU:** *"It's seven o'clock! Time to get up."* `(old)` (After a bar fight it is ten past eight, and the line
  is one word.) The kitchen. **{H}:** *"Good morning! How do you feel today?"* `(old)` **YOU:** *"A bit tired,
  but I'm OK!"* `(old)` *"What time do you start work?"* `(old)` **YOU:** *"I start at nine o'clock."*
  `(old pattern)` *"How do you get there?"* `(old)` → *"I usually take the bus."* / *"I usually walk. It's good
  exercise!"* / *"I sometimes take a taxi."* `(old)` **{H}:** *"Have a great first day! Good luck!"* `(old)`
- **PLAY: the way to work.** Something is in the way today: the road by the construction site is shut, the first
  bus is full, a cyclist is down on Amber. The clock runs. Any vehicle will do.
- **CUT 1.5-2 "The Rules"** (40 s). **Mr. Dunn:** *"Good morning! Welcome to your first day!"* `(old)` **YOU:**
  *"Good morning! I'm ready."* `(old)` → *"You're early! Very good."* `(old)` or *"You're late! We start at nine
  o'clock."* `(old pattern)` **YOU:** *"I'm sorry! It won't happen again."* `(old)` He writes it down. (Late or
  not, nobody can be fired for it before 2.2.)
  *"This is Sam. Sam works here too."* `(old pattern)` **Sam** (a man, his own body): *"Hi! I'm Sam. Nice to meet
  you!"* `(old pattern)` On the probation path Sam has already met you, and says instead: *"Hi again! Good, you
  came."* Mr. Dunn, with a look at the clock: *"One day. Then we see."*
  **Mr. Dunn:** *"OK, listen. Wash your hands. Put on your name badge. Smile at the customers. And don't use your
  phone at work!"* `(old)` He walks off.
- **PLAY: do it.** The staff sink in the stock room, the badge on its hook by the STAFF door, the first customer
  at the till. Then your phone rings (Sal: did you get
  the job?). Answer it: *"No! Don't use your phone at work."* `(old)` Let it ring: *"Good. Let's start!"* `(old)`
- **PLAY: the shift.** Two of the old job minigames, on this job's own words (`data/jobs/minigames.json`), voice
  only, as they were. For the cashier, at 6 Seven's till: **conveyor** (things slide along the counter; name the one
  in the frame: *"a large cup"*) and **spot the problem** (nine things on the counter; tap the wrong one and say
  it: *"The cup is dirty."*).
- **CUT 1.5-3 "Hey!"** (10 s). A man going for the door with something under his coat (the chest freezer's
  lid is still up). Sam, from the till: *"Hey! HEY!"* He runs.
- **PLAY: the thief.** Out of 6 Seven's door onto Ninth, and up the balconies of the flats over 6 Seven, on the
  9th St side, one rail to the next; or, if you cut him off, back down and out through the flats' back yard:
  under the clothesline, over the picnic table, round the dumpster. Close the gap and tackle him: you both go
  down on the gravel, and what was under his coat rolls away. (Catching him yourself instead of calling for help is worth a day's pay from Mr. Dunn, and a line from Sam: *"You are fast."*)
- **CUT 1.5-4 "See You Tomorrow"** (20 s). The standard office, the end of the shift, an envelope on the
  desk. **Mr. Dunn:** *"Good job today! You earned 80 dollars. See you
  tomorrow at nine!"* `(old pattern)` (On the probation path this is also the end of it: the envelope means you
  stay.) **YOU:** *"Thank you! See you tomorrow!"* `(old)` **Sam:** *"Bye! See you
  tomorrow!"* `(old)` Home. *"What a long day! I'm so tired. I'm going to bed."* `(old)`

**Carries:** the time; *usually, sometimes*; orders (*wash, put on, smile, don't use*); the job's own words.
**Gold:** early; four rules with no reminder; both minigames flawless; the thief caught.
**Opens:** work shifts (OPEN_WORLD.md): 6 Seven, and now the other three first jobs (Burger Kong, Casa del Mar
Inn, the Pizza Hurt rider) as open-world shifts. Omar at KFP `kfp_ind_ne` (the camp's hand under the trailer) is an
open-world stop from here: half a box of chicken and *"My friend!"*

## 1.6 ONLY YOU
**From:** ch3, the abduction, and the alien dream. **Where:** your room in the attic (the guest room, home:
`PLACES.md` section 2); the ship, above the island (a stage set, `PLACES.md` section 4). **When:** the night of
day 12 (Sunday), your third night out of the camp. **Length:** 15 min.

**You do:** get free of the goo, walk a glass floor over the island, try a door, take a deal (or try not to), and
tell them your day. Explore and escape: nothing here is a quiz.

- **CUT 1.6-1 "Green"** (50 s). **03:00.** A green line under the door of your room. A low hum that moves the water in
  the glass by the bed. *"What's that light? ...Who's there?"* `(old)` You try to sit up. *"I can't move!"* `(old)`
  On the window sill outside, three pigeons, in a row, watching. The roof over your attic room opens like an
  eye. The bed is empty. Across the landing, behind {H}'s locked door, the tape recorder clicks on by itself.
- **PLAY: the goo.** A round room. A tall one and a small one. The tall one is talking: *"Mmmf. Mmm mmmf mmm."*
  `(old)` *"I can't hear them. There is goo in my ears!"* `(old)` Hit the side of your phone three times `(old)`.
  *"Ah! Now I can hear."* `(old)`
- **CUT 1.6-2 "An Abduction"** (60 s). **Orla:** *"Good. Now you can hear us. I am Orla. This is Zib."* `(old)`
  Zib waves. **YOU:** *"Where am I?"* `(old)` *"You are on our ship. We are above the ocean."* `(old)` *"This is
  an abduction. We took you from your bed."* `(old)` *"Forget your films. Hollywood is wrong about us. No lasers,
  no tests."* `(old)` *"We travelled forty light years to take you. Only you."* `(old)` *"We can kill you very
  easily. But we don't want to."* `(old)` *"So relax, and do what we want."* `(old)`
- **PLAY: the display of power.** *"We know everything about you."* `(old)` The wall shows your days on the island
  from above, the way a bird sees them: the Ferry Landing, Sal's taxi, the door of 15 Tenth Street, the interview,
  the bar. (No real date, no real city, no real location: only the island.) *"Put your phone on the table. Watch
  our power."* `(old)` The phone walks across the table. *"Did you see it move? That was us. Now pick it up."*
  `(old)`
- **CUT 1.6-3 "The File"** (30 s). The wall lights up: your camp photo and the stamp. **Orla:** *"Your government
  says: ALIEN. You are an alien. Like us. And they let you in!"* Zib claps. **YOU:** *"I am not an alien."* /
  *"I am a human!"* **Orla:** *"It is on the paper. Governments do not lie."* Zib writes your name in the
  notebook, from the file: ALIEN. *"How do I say it? I don't have the
  words."*
- **PLAY: the glass floor** (a walk, not a test). **Orla:** *"Now you teach us about your world."* `(old pattern)`
  The floor goes clear. Coronado is under your feet at night, the real map. Walk it at your own pace; Zib follows
  you with a green ring. Stop over a thing and say what it is: **YOU:** *"It is a bridge." "It is a hotel." "It is
  a hospital." "They are cars." "They are boats." "That is my house!"* Nothing is marked wrong; a wrong name is
  written down too. (Zib now believes the stadium is a *hat*.) On the way, Orla, at the edge where the sea
  starts: *"So much land! We have only one continent. It is very boring."* `(old pattern)` And, sitting down
  hard on a bench: *"Our day is four hundred hours. We are always tired."* `(old)`
  **The door.** On the far side of the round room, a door that opens when you walk at it: night air, the wind,
  the island's lights a long way down. Step to the edge and Zib takes your sleeve, gently, and walks you back.
  (Try it twice and Zib holds on with all six fingers.)
- **CUT 1.6-4 "The Deal"** (30 s). Orla's wall behind her: your file, and a red mark thirty days on: **DAY 40.**
  **Orla:** *"You can go home now. But first we have a deal for you."* `(old)`
  *"Every night you tell us about your day. What you did. Where you went. What you ate."* `(old)` *"You learn
  Earth in the day. You teach us at night. Then we get in too. And we pay."* She opens a wall. Inside it, wet,
  green with weed: bundles of old dollars. *"We found it. It was in the sea."* (Old notes from a smuggler's boat
  that sank in the 1980s. Banks refuse it; only Vince's pawn shop takes it, at forty cents on the dollar, from
  3.3.)
- **PLAY: the choice** `(old)`. *"Do you accept the deal?"* Two buttons, exactly as before.
  - **Green:** **YOU:** *"Yes."* `(old)` *"Good human. We listen every night. Sleep well!"* `(old pattern)`
  - **Red:** ten words in the wrong order. Put them right and say it: **YOU:** *"God damn you aliens, I'm not
    going to do it!"* `(old)` **Orla:** *"Wrong answer."* `(old)`
- **CUT 1.6-5 "Rebel"** (25 s, red only). The camera leaves your eyes. Orla lifts one long finger and says one
  word: *"Puddle."* Slow motion. A green shiver. You sink into a puddle that spreads across the floor.
  *"What was I thinking? Of course they can obliterate me in a second."* `(old)` **GAME OVER. REBEL!** `(old
  screen)` Retry. *"We put you back together. It
  took a long time. Let's try again."* `(old)` (From now on, this is what you hear every time you die.)
- **PLAY: the first Report.** **Orla:** *"Now. Your day."* Short: one scramble, three tiles at most, on today's
  real log (*"I worked as a cashier."* *"I took the bus."*, with *worken* and *taked* waiting in the tiles)
  `(old)`.
  **Orla:** *"Wow! Tell us more!"* `(old)` *"Interesting! On our planet we don't do that."* `(old)` It can be
  skipped; a clean Report pays more. It is not the save: the game saves when you go to bed, at the end of each
  mission, and from the phone. From chapter 2 the Report comes every night in your bed: a green line under the
  door and Orla's voice, and no ship.
- **CUT 1.6-6 "Was It a Dream?"** (30 s). **Orla:** *"We leave you a teacher. Its name is Goo. Learn well!"* `(old)`
  **YOU:** *"Goodbye!"* `(old)` White. **07:00.** Your bed. *"Huh? It's morning... Was it a dream?"* `(old)`
  *"I remember everything. And I have a deal with aliens."* `(old pattern)` On the pillow, something green opens
  one eye.

**Carries:** *it is / they are / that is*; the island's places; the past, by scramble.
**Gold:** twelve things named; a clean Report. (Hidden medal: *"Rebel."*)

**End of chapter 1.** On the map: H, S, F, your work, Omar's KFP, and a green dot that only shows at night.
Chapter 2 opens on day 13 with Finch (W1) and Goo.
