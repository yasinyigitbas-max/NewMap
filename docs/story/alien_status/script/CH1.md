# CHAPTER 1: MAKE YOURSELF AT HOME (days 10 to 12)

Missions 1.1 to 1.6 and W1 (`../MISSIONS_1_PROLOGUE_CH1.md`). How to read it: `README.md`. Cuts and clips:
`../CUTSCENES.md`, section 8. `{H}` = EMMA (Alan) / JACK (Ellen); `{F}` = MIA (Alan) / LEO (Ellen). A line given
to `{H}` is recorded by both EMMA and JACK, with the name inside it changed.

(This part: 1.1 WELCOME HOME, 1.2 FINGERS CROSSED, W1 THEY DON'T BLINK. Home is the rebuilt house of `../PLACES.md`
section 2; what is in each room is from the home's room (`home_n1` in `map_dc/coronado/city_kit/interiors/rooms/rooms_chains.gd`,
rebuilt 30 Nov with its attic).)

---

## 1.1 WELCOME HOME

### 1.1.01  CUT 1.1-1  The Door (35 s)
**EXT. 15 TENTH STREET, THE FRONT PATH. LATE AFTERNOON.** (home, `n_hs_b6_tenth`)

Low gold sun over the hill. The street is quiet: a sprinkler ticks two gardens away, a car passes slowly at the
bottom of the hill. The house is tudor brick, dark beams in cream plaster under the gable, a red front door, two
trees on the lawn. A stucco garage with a clay roof stands beside it. The hero comes up the path slowly with a
plastic bag from the camp: everything they own. On the gutter over the door sits one pigeon, very still, its head
turned to the path.

**Camera.** Wide from the pavement, the house filling the frame, the hero small on the path. Slow push in as
they stop at the step. The door opens: over {H}'s shoulder onto the hero. Last shot low on the gutter, the pigeon
in the corner of the frame as the door shuts.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks up the path with the bag and stops at the step | lab Walking_With_Shopping_Bag, KM_Stop_Walk | HAVE |
| Hero | looks up at the house, still | lab Standing_Idle | HAVE |
| {H} | pulls the door open wide, steps out | mx/Opening_Door_Inwards | HAVE |
| {H} | big greeting, hands everywhere, then a handshake | mx/Standing_Greeting, Arm_Gesture, Shaking_Hands_2 (Jack) / Shaking_Hands_1 (Emma) | HAVE |
| Hero | takes the hand | Shaking Hands 1 / Shaking Hands 2 (the other half) | B4 |
| {H} | waves the hero in, then glances up at the gutter | mx/Hands_Forward_Gesture, Looking | HAVE |
| Front door | shuts a little too fast | door swing | CODE |
| Pigeon | perches; its head follows the hero to the door | bird: perch idle, head turn | ART |

1.1-001  ALAN / ELLEN  [quietly, amazed] So this is my new home! `(old)`
*The door opens before the hero can knock. {H} is already talking.* (mx/Opening_Door_Inwards, Standing_Greeting)
1.1-002  {H}  [fast, bubbly] Hi! You must be my new flatmate. Welcome home! Come in, come in! I'm Emma. / I'm Jack. `(old pattern)`
*{H} grabs the hero's free hand and shakes it hard.* ({H}: mx/Shaking_Hands_2 or _1; hero: Shaking Hands, B4)
1.1-003  YOU  Hi, I am Alan. / Hi, I am Ellen. `(old pattern)`
1.1-004  {H}  [warmly] Nice to meet you! Make yourself at home. `(old)`
*{H} looks up at the pigeon on the gutter, then pulls the hero inside and shuts the door a little faster than
needed.* (mx/Looking, Hands_Forward_Gesture; the door: CODE)
1.1-004a  SFX  The front door clicks shut. A deadbolt. On the gutter, nothing: no coo, no flap.

### 1.1.02  PLAY  The tour, at {H}'s speed
**INT. HOME: THE HALL, THE LIVING ROOM, THE KITCHEN-DINER, THE STUDY, THE UTILITY ROOM, THE BATHROOM, THE STAIR, THE
ATTIC LANDING. LATE AFTERNOON.** (home, `n_hs_b6_tenth`)

Warm oak floors and cream plaster. The hall: a runner, a shoe bench with a key rack over it, coat hooks, a woven
bag on the bench. The living room: a flatscreen TV on a walnut console, a sunburst clock above it, a three-seat
sofa facing it, a reading chair in the window alcove. The kitchen-diner: a four-seat table under the leaded front
window, then the kitchen at the back, the sink under the rear window, a gas range, a small breakfast table. The
study door, the desk and the west window. The utility room: a washer and a dryer side by side, an ironing board.
The bathroom: a tub, a basin and a mirror, a cold tiled floor. Then sixteen wooden steps up to the attic: a wide
landing with a railing round the stairwell, a plant and a lamp by the rail, and two doors: the bedroom to the west,
the guest room to the east. Through the front window, a pigeon on the fence.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {H} | walks fast, names rooms, hands everywhere | mx/Walking, Talking_3, Arm_Gesture, Hands_Forward_Gesture | HAVE |
| {H} | comes back for a hero who falls behind, walking backwards, still talking | mx/Walking_Backwards, Talking_3 | HAVE |
| {H} | stops dead, turns round, points at the TV | mx/Walking_Turn_180, Pointing | HAVE |
| {H} | writes on the back of a hand with a pen | KM_Write_Notebook: a small person holds one palm flat like a notebook and writes on it quickly with the other hand (pen attached) | KIM |
| {H} | up the stairs two at a time; on the landing points at each door | mx/Walking_Up_The_Stairs, Pointing, Pointing_back_thumb | HAVE |
| {H} | serious for one moment, then bright again | mx/Telling_A_Secret, Waving | HAVE |
| Hero | follows, looks round each room | lab KM_Walk, KM_Start_Walk, KM_Stop_Walk, Standing_Idle | HAVE |
| Hero | answers about the TV, nods | Acknowledging | B4 |
| Hero | up the sixteen steps | lab Ascending_Stairs | HAVE |
| Hero | puts the bag down, then each thing on the bedside table | lab KM_Put_Bag; the things: prop placed by the player | HAVE |
| Pigeon | on the fence outside the front window, head turned to the house | bird: perch idle, head turn | ART |

**Play.** The player follows {H} through the house. {H} never waits: fall behind and {H} walks back to you
backwards, talking. The quiz needs a spoken answer. The tour ends in the guest room, when the player has put down
what the hero owns, one thing at a time, on the bedside table.

1.1-005  {H}  [fast, walking] This is the hall. `(old)`
1.1-006  {H}  [fast] This is the living room. There is a sofa, and there is a TV. `(old pattern)`
1.1-007  {H}  [fast] This is the kitchen. There are some plates, and there are some cups. `(old pattern)`
*The kitchen-diner: the table at its far end. {H} waves at the study's desk and at the washer in the utility room
without stopping or naming them.* (mx/Arm_Gesture, Walking)
1.1-008  {H}  [fast, wrinkling nose] This is the bathroom. [short pause] The shower is... [sighs] a personality.
*{H} stops dead in the hall and turns round.* (mx/Walking_Turn_180)
1.1-009  {H}  [bright, testing] Quick question! Is there a TV in the living room? `(old)`
1.1-010  YOU  Yes, there is. `(old)`
1.1-011  {H}  [pleased] Good! You learn fast. `(old)`
If the player says *"No, there isn't."*:
1.1-012  {H}  [laughs] There is! It's huge! [excited] Look! It's right there!
*{H} points through the opening at the TV.* (mx/Pointing)
*{H} turns away and writes something on the back of a hand with a pen. The camera sees it; the hero does not.*
(KM_Write_Notebook, pen attached)

*Up the sixteen steps. The landing, the railing, the doors.* ({H}: mx/Walking_Up_The_Stairs; hero: lab Ascending_Stairs)
1.1-013  {H}  [proudly] And this is your room. `(old)`
*The guest room under the slope of the roof: the bed with its head on the gable wall, a nightstand and its lamp, a
chair, a plant. {H} nods across the landing at the other door, the bedroom on the west side.*
(mx/Pointing_back_thumb)
1.1-014  {H}  [lightly, too lightly] That door is my room. It's locked. `(old)`
1.1-015  {H}  [a little serious] Please don't go in, OK? `(old)`
*{H} holds the look one beat too long, then smiles and waves it away.* (mx/Telling_A_Secret, Waving)
1.1-016  YOU  OK. No problem. `(old)`
*The hero puts the plastic bag on the bed and lays out what they own on the bedside table, one by one: the book,
the bottle-top pawn, Lina's string if they kept it.* (lab KM_Put_Bag)
1.1-016a  SFX  An old floorboard on the landing, a long slow creak, as {H} goes back down.

### 1.1.03  PLAY  Dinner
**INT. HOME, THE KITCHEN-DINER. EVENING.** (home, `n_hs_b6_tenth`)

The sun is going down orange through the rear window over the sink. The kettle sits on the range. The fridge
stands by the dining opening, and {H} opens it wide: the light comes on over one lemon, alone on a shelf. The
four-seat table is bare. Outside the rear window, on the garage roof, a pigeon looks in.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {H} | opens the fridge, stares in, shuts it | mx/Using_A_Filing_Cabinet (the fridge door, a cheat), Disappointed | HAVE |
| {H} | dramatic, hands on stomach, then asks, then counts the choice on two fingers | mx/Talking_3, Asking_Question, Counting | HAVE |
| {H} | "I love tacos", then a disgusted face for fish | mx/Excited, No | HAVE |
| {H} | hands the phone over | ual/Counter_Give | HAVE |
| {H} | waves the money away | mx/No, Hands_Forward_Gesture | HAVE |
| Hero | answers, nods | Acknowledging | B4 |
| Hero | the phone call | lab Male_Talking_On_The_Cell_Phone | HAVE |
| Hero | looks in the plastic bag: one twenty | Disappointed | B4 |
| Hero | "I can pay!", a hand up | Hand Raising | B4 |
| The phone | the shop's screen, the call timer | phone screen | CODE |
| Pigeon | on the garage roof, at the window | bird: perch idle, head turn | ART |

**Play.** The player answers {H} by voice and picks pizza or tacos. Then the phone: the player orders, gives the
address, and hears the price. The pick decides who comes: a Pizza Hurt rider from `ph_wf_b2w` (the waterfront
branch, the one with the riders) or a Taco Hell rider from `th_b1_be`.

*{H} opens the fridge. One lemon.* (mx/Using_A_Filing_Cabinet)
1.1-017  {H}  [dramatic] Oh, it's dinner time. I'm hungry! Are you hungry? `(old)`
1.1-018  YOU  Yes! Me too. `(old)`
1.1-019  {H}  [curious] Do you like pizza? `(old)`
1.1-020  YOU  Yes, I do. I like pizza. / No, I don't. I don't like pizza. `(old)`
1.1-021  YOU  Do you like tacos? `(old)`
1.1-022  {H}  [excited] Yes, I do! I love tacos. [disgusted] But I don't like fish. `(old)`
1.1-023  {H}  [decisive] So, what do you want? Pizza or tacos? `(old)`
1.1-024  {H}  [cheerfully] Great! Here, call them. You order. Good practice!
*{H} puts the phone in the hero's hand.* ({H}: ual/Counter_Give; hero: lab Male_Talking_On_The_Cell_Phone)

1.1-025  PHONE  [bored, fast] Pizza Hurt, hello! What can I get you? / Taco Hell, hello! What can I get you?
1.1-026  YOU  Can I have a large pepperoni pizza, please? / Can I have four tacos and a quesadilla, please? `(old)`
1.1-027  PHONE  [bored] Sure. Anything to drink? `(old)`
1.1-028  YOU  Yes, a soda, please. `(old)`
1.1-029  PHONE  [bored, flat] Address?
1.1-030  YOU  My address is 15 Tenth Street. `(old pattern)`
1.1-031  PHONE  [bored] OK! That's 24 dollars. It's on the way.
*The hero looks into the plastic bag. One twenty-dollar note.* (Disappointed, B4)
1.1-032  ALAN / ELLEN  [worried, to themselves] Hmm. I only have twenty dollars... `(old)`
1.1-033  YOU  [to {H}] I can pay! `(old)`
*The hero holds up the twenty.* (Hand Raising, B4)
1.1-034  {H}  [waving it off] No, no. It's on me tonight! You pay next time. `(old)`

### 1.1.04  PLAY  The lost courier
**EXT. HOME, THE FRONT GATE AND TENTH STREET. DUSK.** (home, `n_hs_b6_tenth`)

The street lamps come on one by one down the hill. The sky is pink over the roofs, the gardens going dark blue.
Far down Tenth Street a small white bike light wobbles, stops, turns, stops again. The rider wears the shop's
uniform, the box strapped on the back. In the neighbour's front garden a man in slippers waters his roses. A
pigeon sits on the neighbour's mailbox.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Courier | rides slowly, stops, looks at house numbers | bike ride and stop (IK on the bike) | CODE |
| Courier | on the phone at the kerb | mx/Talking_On_A_Cell_Phone | HAVE |
| Courier | turns his bike light toward the hero's voice | bike steer | CODE |
| Courier | wrong path: walks up the neighbour's path, then backs off fast | mx/Walking, Walking_Backwards | HAVE |
| Neighbour | waters the roses; then shouts at the courier | ual/Farm_Watering, mx/Yelling_Out, Angry_Gesture | HAVE |
| Courier | waves both hands when he finds the house | mx/Waving_2 | HAVE |
| Hero | on the phone at the gate, looking down the street | lab Male_Talking_On_The_Cell_Phone | HAVE |
| Pigeon | on the neighbour's mailbox | bird: perch idle | ART |

**Play.** Ten minutes on the clock (game time, fast). The phone rings: the shop's rider. The player walks to the
gate and talks him in. Each true line about the house turns his bike light this way down the street. A false
line sends him up the neighbour's path. Gold: the courier straight to the door.

1.1-035  COURIER  [out of breath, polite] Hi! I'm on Tenth Street. Which house is it?
1.1-036  YOU  It is a brick house.
1.1-037  YOU  There is a red door.
1.1-038  YOU  There are two trees.
1.1-039  COURIER  [relieved] Brick house... red door... two trees... [brightly] I see you! I see you!
*He waves with both hands from the saddle and rolls up to the gate.* (mx/Waving_2; the bike: CODE)
False line:
1.1-040  COURIER  [far, confused] It's... a blue door? [panicked] Sorry! Sorry, sir!
*He walks up the neighbour's path. The neighbour drops his hose and steps out at him.* (courier: mx/Walking,
Walking_Backwards; neighbour: mx/Yelling_Out, Angry_Gesture)
1.1-040a  NEIGHBOUR  [angry, shouting] Hey! Hey! Wrong house! Get off my roses!
(NEIGHBOUR: doubled by the guard's actor, not in this scene.)

### 1.1.05  CUT 1.1-2  Enjoy Your Meal (20 s)
**EXT. HOME, THE FRONT GATE. DUSK.** (home, `n_hs_b6_tenth`)

The courier stands at the gate with the warm box held out in both hands. Steam rises from its corner. Behind
him the street is nearly dark; the alley mouth across the road is black. {H} is in the lit doorway, one hand on
the frame. A pigeon on the garage roof turns its head to the alley a second before anything happens.

**Camera.** Over the hero's shoulder onto the courier and the box. A fast pan as the bike cuts through the frame
from the left. Hold on the courier's empty hands, wide, the street empty behind him. Cut to {H} in the doorway.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Courier | holds the box out | ual/Counter_Give | HAVE |
| Thief | rides past fast, takes the box and the wallet in one move | traffic hook: a cyclist passes; the grab: box and wallet attached to his hand | CODE |
| Courier | spins half round, looks at his empty hands | mx/Shoved_Reaction_With_Spin, Looking | HAVE |
| {H} | steps out of the door and yells | mx/Yelling_Out | HAVE |
| Hero | reaches for the box, too late | Shove Reaction | B4 |
| Pigeon | turns its head to the alley first | bird: head turn | ART |

1.1-041  COURIER  [cheerful] Here you go! Enjoy your...
1.1-041a  SFX  A bike's freewheel, ticking, very fast, out of the dark.
*A THIEF on a bike comes out of the dark, takes the box out of the courier's hands and the wallet out of his back
pocket in one move, and is gone down the alley.* (traffic hook, a cyclist passes; the grab: CODE)
1.1-042  THIEF  [sneering, passing] Thanks, buddy!
*The courier turns, and looks down at his empty hands.* (mx/Shoved_Reaction_With_Spin, Looking)
1.1-043  COURIER  [stunned] ...Meal.
*{H} jumps out of the doorway.* (mx/Yelling_Out)
1.1-044  {H}  [outraged, shouting] MY TACOS! / MY PIZZA!

### 1.1.06  PLAY  The chase
**EXT. THE ALLEYS AND BACK GARDENS BEHIND 10TH ST. DUSK INTO NIGHT.** (the hill rows round `n_hs_b6_tenth`)

The alley runs behind the gardens, a strip of cracked concrete with bins at every gate and one light on a pole.
On either side: board fences, washing lines, lawns, low garage roofs. Kitchen windows glow yellow. A cat jumps off
a fence. The thief's small red back light weaves ahead, the box under one arm. A crow on a garage ridge watches
the whole chase and never moves.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sprints, vaults fences, climbs a garage, runs the roof, drops | lab Sprint, Vault_1_Hand, Running_Jump_Climb, KM_Beam_Walk, KM_Land_Roll, Hard_Landing | HAVE |
| Hero | or rides {H}'s beach cruiser from the garage wall | bike mount and ride | CODE |
| Hero | or the neighbour's car | lab Entering_Car; hands on the wheel by IK | HAVE / CODE |
| Hero | shoves him off the bike | lab Fight_Cross | HAVE |
| Hero | shouts "Stop!" | Yelling Out | B4 |
| Thief | rides, looks back, laughs | bike ride (IK), looking back | CODE |
| Thief | hits the bin, goes over | ragdoll | CODE |
| Thief | on the ground, groaning, then hands up | mx/Fallen_Idle, Getting_Up; KM_Hands_Up: a frightened person slowly raises both open hands above the head and stands still | HAVE / KIM |
| The box | slides ten metres on its lid | prop on the ground | PROP |
| {H} | runs far behind, slower and slower, stops with hands on knees | mx/Running, Jogging_Stumble, Wiping_Sweat | HAVE |
| Courier | back at the gate, sits on the kerb | mx/Sitting_Idle_2 | HAVE |
| Courier | gets the wallet, gives the tip | KM_Catch_Keys: a person catches a small object with one hand at chest height; then ual/Counter_Give | KIM / HAVE |
| Hero | tosses the wallet to him, takes the five | KM_Throw_Keys: a person tosses a small object underhand to someone a few steps away; then lab Standing_Idle | KIM / HAVE |
| Crow | on a garage ridge, head turning to follow | bird: perch idle, head turn | ART |

**Play.** The thief rides the alleys behind 10th St. The hero is on foot, and the back gardens of the hill rows
cut every corner he has to go round: over a fence, across a lawn, up onto a garage roof, along it, drop. Or take
{H}'s beach cruiser from the garage wall, or the neighbour's car. To end it: shove him off the bike, or shout.
Gold: the thief down in under a minute. Then take the wallet back to the courier on the kerb.

Thief barks, through the chase:
1.1-045  THIEF  [laughing, looking back] You're on foot! Ha! You're on FOOT!
1.1-046  THIEF  [surprised] Whoa, whoa, where'd you come from?!
1.1-047  THIEF  [panicked] Get away from me! Get away!
1.1-047a  SFX  A garden fence wobbling. A sprinkler hissing on, then off. A dog-less garden: no barking at all.
{H}, running behind, getting further behind:
1.1-048  {H}  [out of breath, far] Go! Go! Get him! [wheezing] I'm... I'm right behind you!
*{H} stops, hands on knees, under the alley light.* (mx/Jogging_Stumble, Wiping_Sweat)
To end it: shove him off the bike, or shout it.
1.1-049  YOU  [shouting] Stop!
*The hero steps forward and shouts.* (Yelling Out, B4)
*He looks back, and rides into a bin.* (ragdoll: CODE)
1.1-050  SFX  A metal bin, a bike, a man, all at once. The box sliding ten metres on its lid.
1.1-051  THIEF  [groaning, on the ground] Ow. [short pause] OK. OK! Take it!
*He lies on his back, then sits up with both hands in the air.* (mx/Fallen_Idle, Getting_Up, KM_Hands_Up)
*The wallet is in his jacket. Back at the gate, the courier sits on the kerb with his head down.* (mx/Sitting_Idle_2)
*The hero tosses him the wallet. He catches it against his chest.* (hero: KM_Throw_Keys; courier: KM_Catch_Keys)
1.1-052  COURIER  [amazed] You got it back? [short pause] You're crazy. [warmly] Here. Here, take this.
*He holds out a five-dollar note.* (ual/Counter_Give)

### 1.1.07  CUT 1.1-3  Delicious (25 s)
**INT. HOME, THE KITCHEN-DINER. NIGHT.** (home, `n_hs_b6_tenth`)

The table under the leaded window, the curtains drawn back. The box is open in the middle. Everything inside
has slid to one side in one flat, squashed heap, and it smells wonderful. The hero and {H} sit across from each
other, eating with their hands. One lamp is on. Outside, on the garden fence, a pigeon in the dark.

**Camera.** Wide from the kitchen end, the table in the middle, the dark window behind. Over the hero's shoulder
onto {H} for the quiz. Last shot from the hall: {H} going up the stairs out of frame.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | eats, happy, seated | lab Sitting_Idle; KM_Eat_Seated: a seated person lifts one hand to the mouth again and again as if eating hungrily | HAVE / KIM |
| {H} | eats; points with a taco or a slice; pats stomach | mx/Seated_table_Idle, ual/Consume, mx/sitting_Pointing, Sitting_talking | HAVE |
| {H} | stands and goes up the stairs | mx/Sit_To_Stand, Walking_Up_The_Stairs | HAVE |
| Hero | answers the quiz | Sitting Talking | B4 |
| {H}'s door | shuts; the lock turns from inside | door swing and lock sound | CODE |
| Pigeon | on the garden fence outside the window | bird: perch idle | ART |

1.1-053  CAPTION  Ten minutes later... `(old)`
1.1-054  ALAN / ELLEN  [mouth full, happy] This is delicious! `(old)`
*{H} points a taco at the hero, or a slice.* (mx/sitting_Pointing)
1.1-055  {H}  [suddenly, playful] Quick test! What food do I like? `(old)`
1.1-056  YOU  You like tacos! `(old)`
1.1-057  {H}  [laughs] Correct! [satisfied] I'm full! OK, I go to my room now. `(old pattern)`
*{H} gets up and goes up the sixteen steps to the attic and in at the locked door.* (mx/Sit_To_Stand,
Walking_Up_The_Stairs)
1.1-057a  SFX  Far above, a door shuts. Click: a key turns on the inside.

### 1.1.08  PLAY  The noise
**INT. HOME, THE ATTIC: THE GUEST ROOM AND THE LANDING. NIGHT.** (home, `n_hs_b6_tenth`)

The guest room is dark blue. The slope of the roof comes down over the bed. The hero's few things sit on the
bedside table. Across the landing, a thin line of yellow light under {H}'s door. The landing lamp is off; the
runner is a dark stripe on the boards; the railing throws long shadows down the stair. On the far side of the
gable glass, on the roof edge, the outline of a pigeon.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | lies on the bed; sits up at the noise | Laying Idle, Situp To Idle | B4 |
| Hero | crosses the landing slowly (quiet boards) or fast (creaks) | lab KM_Walk, KM_Crouch_Walk; lab Sprint | HAVE |
| Hero | ear to {H}'s door | KM_Ear_To_Door: a person leans sideways and presses one ear flat against a wall and holds very still | KIM |
| Hero | or goes to bed | Sleeping Idle | B4 |
| {H}'s door | the light under it goes off at the creak | light | CODE |
| Pigeon | on the roof edge outside the gable light | bird: perch idle | ART |

**Play.** Go to bed and the night ends. Or cross the landing to the locked door. Walk slowly and the old boards
stay quiet; run and they creak, and the sound behind the door stops at once. Gold: the player heard the tape.
Behind the door (never seen): the forms and the tape recorder (`../PLACES.md` section 2).

1.1-058  CAPTION  A strange noise from his room... / A strange noise from her room... `(old pattern)`
1.1-059  ALAN / ELLEN  [whispers, curious] Hmm. Strange... `(old)`
*At the door, the hero leans in, ear to the wood.* (KM_Ear_To_Door)
1.1-060  SFX  A click. The hiss of a tape. A rewind squeal.
1.1-061  ALAN / ELLEN  [tinny, from a tape] Can I have a large pepperoni pizza, please?
(The hero's own take of 1.1-026, whichever version was said, played through a small speaker. If the player spoke
it, it is their own recording, played back. This is the best scare in the chapter: keep it.)
1.1-062  {H}  [whispers, focused] ...good pronunciation... [short pause] ...a bit slow...
*The floor creaks under the hero. The light under the door goes out. Silence behind the door.* (light: CODE)
1.1-063  {H}  [through the door, too bright] Night night!

---

## 1.2 FINGERS CROSSED

### 1.2.01  PLAY  The jobs page
**INT. HOME, THE STUDY. LATE AFTERNOON.** (home, `n_hs_b6_tenth`)

The study is small and bright, at the back left of the house, with its two windows. The desk stands under the back
window with the computer on it (a prop to place: the room has the desk), a lamp and a few books. The bookcases, the
word board on the wall. {H} leans in the doorway eating cereal out of a bowl
at five in the afternoon. Through the window, a pigeon on the garage gutter.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits at the desk, types, scrolls | lab Stand_To_Sit, Typing | HAVE |
| {H} | leans in the doorway, eats cereal | ual/Consume | HAVE |
| {H} | comes in and reads over the shoulder, points at the screen | mx/Walking, Pointing | HAVE |
| The screen | the jobs page, the greyed *"Not yet."* | screen | CODE |
| Pigeon | on the garage gutter outside the west window | bird: perch idle | ART |

**Play.** The jobs page. Four places take people with no papers and no English: **cashier** at 6 Seven
(`ss_hs_b6`) on Ninth Street (Sal's tip), **kitchen hand** at Burger Kong (`bk_hs_b2`) on Amber Avenue (the high
street), **room cleaner** at Casa del Mar Inn (`ci_wf_b1`) on the waterfront, **delivery rider** for Pizza Hurt
(`ph_wf_b2w`) on the waterfront. The hero's home job is on the page too, greyed out: *"Not yet."* MR. DUNN is the
manager of whichever one the player picks; this script plays it at 6 Seven (the lines with *cashier* in them
change to the job picked).

1.2-001  {H}  [helpful] There is a computer in the study. Look for a job! `(old pattern)`
*{H} drifts in, spoon in the mouth, and leans over the hero's shoulder.* (mx/Walking, Pointing)
1.2-002  {H}  [excited] Ooh, 6 Seven! Good money. [hesitant] OK money. [deadpan] Money.

### 1.2.02  PLAY  The CV
**INT. HOME, THE STUDY, THEN THE GUEST ROOM. EVENING INTO NIGHT.** (home, `n_hs_b6_tenth`)

The sun has gone from the study window. The desk lamp makes a small warm circle. The old CV app fills the screen
in its grey boxes. Later, the guest room: the hero sits on the edge of the bed in the dark, the phone screen
lighting their face from below. On the roof edge outside, a pigeon.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | types the CV, sits back between answers | lab Typing, Type_To_Sit, Sitting_Idle | HAVE |
| Hero | gets up, climbs to the attic | lab Sit_To_Stand, Ascending_Stairs | HAVE |
| Hero | yawns and stretches by the bed, lies down | Arm Stretching, Sleeping Idle | B4 |
| The screen | the CV app: name, age, skills, Send | screen | CODE |
| Pigeon | on the roof edge outside | bird: perch idle | ART |

**Play.** The old CV app. Name: the release paper says ALIEN; the app autocorrects it to Alan / Ellen, and the
hero lets it. Age. Four skills: the player says each. Send. Then bed.

1.2-003  YOU  I can cook. / I can't cook. `(old pattern)`
1.2-004  YOU  I can use a computer. / I can't use a computer. `(old pattern)`
1.2-005  YOU  I can speak two languages. / I can't speak two languages. `(old pattern)`
1.2-006  CAPTION  Can you drive? `(old)`
1.2-007  YOU  Yes, I can. / No, I can't. `(old)`
*Send.* (screen: CODE)
1.2-008  CAPTION  Thank you for your CV! Please come to an interview. `(old)`
*Bed. The hero stretches, yawns, and lies down.* (Arm Stretching, Sleeping Idle, B4)
1.2-009  ALAN / ELLEN  [tired, hopeful] What a day! I hope something comes up. Fingers crossed! [yawns] Time for bed. `(old)`

### 1.2.03  CUT 1.2-1  Rise and Shine (35 s)
**INT. HOME, THE GUEST ROOM, THEN THE KITCHEN-DINER. MORNING.** (home, `n_hs_b6_tenth`)

Morning. Pale light comes up the stair and in through the open door and lies across the bed. Downstairs the
kettle has just boiled. {H} is already at the little breakfast table by the east wall, in a dressing gown, with a
mug, the fruit bowl and a magazine. Under the magazine, half hidden, a printed form and a pen. On the sill of the
east window, a pigeon, perfectly still.

**Camera.** Close on the bed from the door: the hero sits up. Wide in the kitchen from the dining opening, {H} at
the little table, the window and the pigeon behind. Over the hero's shoulder onto {H} and the form as the
questions come. Last shot from the kitchen: the hero running for the hall.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits up in bed, gets up | Situp To Idle | B4 |
| Hero | down the stairs into the kitchen | lab KM_Stairs_Walk_Down, KM_Walk | HAVE |
| {H} | waves the mug, talks, all hands | mx/Talking_3, Waving | HAVE |
| {H} | writes on the hidden form, faster and faster | KM_Write_Notebook: a small person holds one palm flat like a notebook and writes on it quickly with the other hand (pen and form attached) | KIM |
| {H} | counts with the pen | mx/Counting | HAVE |
| {H} | points the way, then shoos the hero out | mx/Pointing_Forward, Hands_Forward_Gesture | HAVE |
| Hero | the phone buzzes; reads it | lab Texting_While_Standing | HAVE |
| Hero | "I am in a hurry": taps the wrist | Taunt (the one that points at the wrist) | B4 |
| Hero | "Break a leg?" | Talking (Asking A Question With One Hand) | B4 |
| Hero | turns and runs out | lab Turn_To_Running | HAVE |
| Pigeon | on the east sill, still | bird: perch idle | ART |

*Morning light. The hero sits up in bed.* (Situp To Idle, B4)
*The kitchen. {H} raises a mug.* (mx/Talking_3)
1.2-010  {H}  [cheerfully] Good morning! Rise and shine! How are you? `(old)`
1.2-011  YOU  I'm fine, thanks. `(old)`
*The phone buzzes in the hero's hand.* (lab Texting_While_Standing; the screen: CODE)
1.2-012  CAPTION  Job: cashier. 6 Seven, Ninth Street. Today at 10 a.m.
*{H} slides the magazine over the form and picks up the pen.* (KM_Write_Notebook, mx/Counting)
1.2-013  {H}  [casual, too casual] Oh, hi! Sorry, what was your name again? `(old)`
1.2-014  {H}  [writing] And how old are you? `(old)`
1.2-015  {H}  [writing faster] What do you do? What is your job? `(old)`
1.2-016  YOU  [hurrying] I have a job interview today! I am in a hurry. `(old)`
*The hero taps a wrist with no watch on it.* (Taunt, B4)
1.2-017  {H}  [excited] Oh, great! Take the bus. It is fast. `(old)`
1.2-018  {H}  [fast] Go out of the house. Walk to Amber Avenue. The bus stop is on Amber Avenue. It is between 9th Street and 10th Street. `(old pattern)`
*{H} points through the wall, at Amber Avenue.* (mx/Pointing_Forward)
1.2-019  {H}  [grinning] Break a leg!
1.2-020  YOU  [confused] Break a leg? What does that mean? `(old)`
1.2-021  {H}  [laughs, shooing] It means good luck! Go, go, go! `(old)`
*{H} shoos with both hands. The hero runs for the hall.* ({H}: mx/Hands_Forward_Gesture; hero: lab Turn_To_Running)

### 1.2.04  PLAY  Get there by ten
**EXT. TENTH STREET, AMBER AVENUE AND THE BUS STOP BETWEEN 9TH AND 10TH; THE BACK GARDENS. MORNING.** (the bus stop
about (-11.9, -157.5); 6 Seven `ss_hs_b6` on Ninth St)

A clear blue morning. Sprinklers on the lawns, the street still wet in the shade. On Amber Avenue the shops are
opening: a man drags out a sign, a woman walks a dog. The bus stop has a bench and a shelter, about a hundred
metres from 6 Seven. At the corner a small brown car stands dead with the bonnet up, a woman bent under it. On
every wire and fence along the way, a bird or two, heads turning as the hero passes.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | runs, cuts through the back gardens | lab Sprint, Vault_1_Hand, Running_Jump_Climb, KM_Land_Roll | HAVE |
| Hero | or takes a bike, or a car | bike; lab Entering_Car, hands by IK | CODE / HAVE |
| Hero | pushes the dead car | Pushing (Pushing A Heavy Object), then Push Stop | MIX / B4 |
| Hero | takes the five, thanks her | KM_Catch_Keys: a person catches a small object with one hand at chest height; Thankful | KIM / B4 |
| Stranger | bent at the engine; waves for help; steers through the window as it rolls | mx/Working_On_Device_crouched, Waving_2; ual/Push_Loop | HAVE |
| Stranger | laughs, gives five dollars | mx/Excited, ual/Counter_Give | HAVE |
| Bus driver | seated at the wheel, holds out a hand | mx/Sitting_Idle; hand by IK | HAVE / CODE |
| The bus | pulls in, doors open | traffic hook: drive a car to a point | CODE |
| Owner | runs after the car, shouting into a phone | mx/Running, Angry_talking_phone | HAVE |
| Pigeons | along the route, heads following | bird: perch idle, head turn | ART |

**Play.** The clock is on screen. No pin unless the player asks. The bus, a bike, the hero's feet, or somebody's
car. 6 Seven is one street down the hill: the bus goes round by Amber, the hero's feet cut through the back
gardens. (Burger Kong, the inn and Pizza Hurt are across town.) Gold: no pin asked for, and on time.

1.2-022  YOU  Sorry? Where?
1.2-023  {H}  [from the door] Look at your map. The bus stop is on it. `(old)`
*{H} calls it from the front door, mug in hand, and goes back in.* (mx/Yelling_Out)

**The stranger** (optional, costs forty seconds). At the corner, a woman by a dead car with the bonnet up.
*She straightens up and waves both arms.* (mx/Working_On_Device_crouched, Waving_2)
1.2-024  STRANGER  [flustered] Excuse me! Can you help me? [short pause] Can you push?
*The player pushes. She steers through the open window, walking beside it. The engine catches.* (hero: Pushing,
MIX; then Push Stop, B4; stranger: ual/Push_Loop)
1.2-024a  SFX  A tired engine coughing, coughing, then catching. A cloud of blue smoke.
1.2-025  STRANGER  [relieved, laughing] Oh! You're a lifesaver! [short pause] Here, here, take this. Five dollars!
*She presses a note into the hero's hand.* (stranger: ual/Counter_Give; hero: KM_Catch_Keys, Thankful)
(A gold line: *"You're a lifesaver!"* goes into the hero's book.)

**The bus.** The bus driver, as the hero gets on:
1.2-025a  SFX  Air brakes. The doors fold open with a hiss.
1.2-026  BUS DRIVER  [bored] Two fifty. [short pause] Card or cash, come on.
(BUS DRIVER: the bartender's voice actor, lighter; or any spare man's voice not in this scene.)

**A car.** Take one and the hero is early, and the owner is on the phone, running behind:
1.2-027  OWNER  [shouting into a phone, running] Yes, police? Somebody just took my car! A... a brown-haired... [panting] ...person!
*He runs a few steps after the car and gives up in the middle of the road.* (mx/Running, Angry_talking_phone)

### 1.2.05  CUT 1.2-2  Welcome Aboard, the set-up (15 s)
**INT. 6 SEVEN, THEN THE STANDARD OFFICE BEHIND THE STAFF DOOR. JUST BEFORE TEN.** (`ss_hs_b6`, Ninth St, under the
cream stucco flats)

The shop is white and bright under its panel lights, the tiled floor shining. In at the door: the clerk behind his
counter on the right between the windows, the cigarettes behind him, the coffee and the roller grill on the right
wall, the donuts. Four aisles under their signs. The cold drinks humming along the back wall. At the back right, a
navy partition and a door marked STAFF. Behind it, the standard office: a desk with a computer and papers, the
boss's chair and one for the hero, a filing cabinet, a window with its blind down, the staff noticeboard (RULES,
the rota), a wall clock, a plant. MR. DUNN sits behind the desk, sleeves rolled, writing. Through the slats of the
blind, a pigeon on the sill outside.

**Camera.** Follow the hero in through the front door and down the aisle, the clerk turning to watch. Stop at the
STAFF door: the hero from behind, one hand on it. Through the door, wide: the office, Mr. Dunn small behind the
desk, the clock over his head.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks in and down the aisle | lab KM_Walk | HAVE |
| Hero | stops at the STAFF door, a breath, rolls the neck | Neck Stretching | B4 |
| Hero | opens the door | lab Open_Door_Outwards | HAVE |
| Clerk | behind the counter, looks up as the hero passes | ual/Counter_Idle_Loop, mx/Looking | HAVE |
| Mr. Dunn | behind the desk, writing | mx/Having_A_Meeting_Male; KM_Write_At_Desk: a seated person leans over a desk and writes quickly with one hand (pen attached) | HAVE / KIM |
| Mr. Dunn | if late: standing under the clock, taps his wrist, sits | mx/Taunt (the wrist tap, slowed), Stand_To_Sit | HAVE |
| Pigeon | on the office sill behind the blind | bird: perch idle, head turn | ART |

(At the other jobs, the same office behind their STAFF doors: Burger Kong, the inn, Pizza Hurt.)
*The hero stops at the STAFF door and breathes in.* (Neck Stretching, B4)
1.2-028  ALAN / ELLEN  [whispers, nervous] I'm a bit nervous... [deep breath] OK. I can do this! `(old)`
1.2-028a  SFX  The office wall clock: tick, tick, tick. The fridges humming through the door.
If the hero is late:
*Mr. Dunn stands under the clock and taps his wrist, then sits.* (mx/Taunt, slowed; Stand_To_Sit)
1.2-029  MR. DUNN  [flat] Ten past. [short pause] Sit.

### 1.2.06  PLAY  The interview
**INT. 6 SEVEN, THE STANDARD OFFICE. MORNING.** (`ss_hs_b6`)

A small, tidy, airless room. The blind is down; thin lines of sun lie across the desk. The papers are squared to
the edge. The rota on the noticeboard is in four colours. The clock ticks louder than it should. Mr. Dunn writes
everything down and never looks up when he writes. The pigeon on the sill is a shadow on the blind.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits in the visitor's chair | lab Stand_To_Sit, Sitting_Idle | HAVE |
| Hero | answers | Sitting Talking | B4 |
| Hero | after a silly answer, sinks a little | Sitting Disbelief | B4 |
| Mr. Dunn | asks, flat, hands on the desk | mx/Having_A_Meeting_Male, Seated_table_Idle | HAVE |
| Mr. Dunn | writes it down | KM_Write_At_Desk: a seated person leans over a desk and writes quickly with one hand (pen attached) | KIM |
| Mr. Dunn | "Very funny", no laugh | mx/Sitting_Disapproval | HAVE |
| Mr. Dunn | pass: stands, shakes hands | mx/Sit_To_Stand, Shaking_Hands_1 | HAVE |
| Hero | stands, shakes hands | lab Sit_To_Stand; Shaking Hands 2 | HAVE / B4 |
| Hero | outside the door: a silent fist pump | Fist Pump | B4 |
| Mr. Dunn | fail: stands, opens the door for the hero | mx/Sit_To_Stand, Pointing_back_thumb | HAVE |
| Hero | fail, second time: the phone | lab Male_Talking_On_The_Cell_Phone | HAVE |
| Pigeon | the shadow on the blind, its head turning | bird: head turn | ART |

**Play.** Five questions (the old `cv_interview.json`; the answers are the YOU lines in that file). Each has a
true answer, a brave one, and a silly one. The player says one, and MR. DUNN reacts to what was said. Three silly
answers and he sends the hero away; the story goes on either way. Gold: hired the first day. (Hidden medal:
*"Three silly answers."*)

1.2-030  MR. DUNN  [flat] Tell me about yourself.
1.2-031  MR. DUNN  [flat] Why do you want this job?
1.2-032  MR. DUNN  [flat] What are you good at?
1.2-033  MR. DUNN  [flat] Can you work on Saturdays?
1.2-034  MR. DUNN  [flat] Do you have any questions for me?
Reactions:
1.2-035  MR. DUNN  [slowly, writing] Hmm... that is a strange answer. I'll write that down. `(old)`
*He writes it down, slowly, all of it.* (KM_Write_At_Desk)
1.2-036  MR. DUNN  [not laughing] Ha! Very funny. But this is a job interview. `(old)`
*One finger wags once over the desk.* (mx/Sitting_Disapproval)
1.2-037  MR. DUNN  [blank] Oh. OK... I see. Next question. `(old)`
1.2-038  MR. DUNN  [nodding] Good. [short pause] Good.

**Pass:**
*Mr. Dunn stands up behind the desk.* (mx/Sit_To_Stand)
1.2-039  MR. DUNN  [almost warm] Very good! You are our new cashier. You start tomorrow at nine o'clock. The pay is 152 dollars a day. `(old pattern)`
*He holds out a hand across the desk. The hero stands and takes it.* (mx/Shaking_Hands_1; hero: lab Sit_To_Stand,
Shaking Hands 2, B4)
1.2-040  MR. DUNN  [warmly] Welcome aboard! `(old)`
1.2-041  YOU  Thank you very much! See you tomorrow. `(old)`
*Outside the STAFF door, between the drinks fridges, the hero pumps a fist without a sound.* (Fist Pump, B4)
1.2-042  ALAN / ELLEN  [whispers, excited] Yes! I have a job! `(old)`

**Three silly answers:**
*He puts the pen down, stands, and opens the door for the hero.* (mx/Sit_To_Stand, Pointing_back_thumb)
1.2-043  MR. DUNN  [firm] I'm sorry, I can't give you the job today. Come back tomorrow at ten and try again. `(old)`
A second failure: the phone, {H}.
1.2-044  {H}  [upset, fast] Again?! Are you serious? You need a job. The rent is in two weeks! Take it seriously! `(old)`
(On the phone: {H}'s take through the phone filter; the hero listens, lab Male_Talking_On_The_Cell_Phone.)
(The story goes on either way.)

---

## W1. THEY DON'T BLINK

### W1.01  CUT W1-1  Don't Look Up (40 s)
**EXT. THE BUS STOP ON AMBER AVENUE, BETWEEN 9TH AND 10TH. LATE MORNING.** (about (-11.9, -157.5), a minute's walk
from 6 Seven `ss_hs_b6`)

On the way home from the interview. The high street is busy and bright: shop awnings, a man hosing the pavement,
cars rolling slowly between the lights. At the bus stop stands a thin old man in a fishing hat and a beige vest
with too many pockets, binoculars pointed straight up at the wire over the bus stop. He does not move. People
step round him. Above, on the wire, three pigeons sit in a row, perfectly still, all three looking down.

**Camera.** Wide from across the street: the shelter, Finch with the binoculars up, the hero walking into frame.
Low from behind Finch, looking up past the binoculars: the wire, the three birds. Over Finch's shoulder onto the
hero as the card changes hands. Last shot wide again: Finch backing away down the pavement, the bus pulling in
across him.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Finch | binoculars straight up, never lowers them | KM_Binoculars: a person holds both fists up to the eyes like binoculars and slowly scans the sky (binoculars attached) | KIM |
| Finch | puts the card in the hero's hand without looking | ual/Counter_Give | HAVE |
| Finch | walks away backwards, watching the wire | KM_Walk_Backwards_Wary: a nervous person walks slowly backward while watching something above | KIM |
| Hero | walks up to the stop, stops | lab KM_Walk, KM_Stop_Walk | HAVE |
| Hero | looks up at the wire | KM_Look_Up: a person stops and slowly tilts the head back to look straight up | KIM |
| Hero | takes the card, reads it | KM_Catch_Keys: a person catches a small object with one hand at chest height; then lab Texting_While_Standing (the card attached) | KIM / HAVE |
| Three pigeons | on the wire, in a row, heads turned down to the hero | bird: perch idle, head turn | ART |
| The bus | pulls in | traffic hook: drive a car to a point | CODE |

*Finch does not lower the binoculars.* (KM_Binoculars)
W1-001  FINCH  [low, urgent] Don't look up. [slowly] Don't. Look. Up.
*The hero looks up. Three pigeons on the wire, in a row, looking down.* (KM_Look_Up)
W1-001a  SFX  The wire hums. The traffic carries on. Not one of the three birds moves a feather.
W1-001b  WALLA  Amber Avenue at midday, under the whole scene: shop doors, a hose on the pavement, two people laughing at a table outside.
W1-002  FINCH  [whispers, urgent] Three. [slowly] Three of them. Since the ferry. [slowly] Since the ferry, they follow you.
*He puts a card in the hero's hand without looking: CORONADO BIRD CLUB. W. Finch, President.* (ual/Counter_Give;
hero: KM_Catch_Keys)
W1-003  FINCH  [whispers] Crest Lookout. The white van. [short pause] Come alone. [slowly] Come. Alone.
*He walks away backwards, watching the wire, and does not look where he is going.* (KM_Walk_Backwards_Wary)
W1-004  SFX  Three pigeons, perfectly silent. A bus arrives.

### W1.02  PLAY  The lookout
**EXT. THE ISLAND, ANY ROUTE, TO THE CREST LOOKOUT. EARLY AFTERNOON.** (`n_ea_shore`, about (941, -1130))

The pin sits by the bridge. The road out east runs along the ring road with the sea on one side. Bridge Beach
spreads below the high ground: the promenade, an ice cream kiosk with tables, volleyball nets, lifeguard towers.
The Crest Lookout is a level wooden deck with rails and benches on the high ground above the beach. The bridge
fills half the sky. On the ring road at the junction below the deck, a white van with its curtains drawn. Gulls
and pigeons on every lamp along the promenade.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | on foot, a bike, a car, the bus | the player's set; lab Entering_Car / Exiting_Car | HAVE |
| Hero | climbs the path to the deck | lab KM_Slope_Up_Start, KM_Walk | HAVE |
| Beach people | sit, walk, play volleyball, queue for ice cream | mx/Sitting_Idle_2, Walking, Cheering; ual/Counter_Idle_Loop at the kiosk | HAVE |
| Birds | on the promenade lamps | bird: perch idle, hop | ART |

**Play.** A pin on the map: the Crest Lookout by the bridge (`n_ea_shore`). Get there any way. No road goes up to
the deck: cars stop on the ring road at the junction below it, beside the white van. The player walks up.

### W1.03  CUT W1-2  The Van (45 s)
**EXT. THE CREST LOOKOUT DECK, THEN INT. FINCH'S VAN ON THE RING ROAD BELOW. AFTERNOON.** (`n_ea_shore`; the van at
the ring road junction below the deck)

Wind on the deck, the bridge enormous across the sky, the sea glittering under it. Finch stands at a telescope
on the deck rail, his hat tied under his chin. A gull sits on the rail three metres from him; he does not look at
it. Then down the path to the van. Inside, it is dim and close, the curtains drawn, a smell of coffee and old
paper. One whole side is a wall of bird photographs, hundreds, joined with red string. An old round radar screen
on a shelf still turns, its green line sweeping. A folding stool, a thermos, a camp bed.

**Camera.** Wide on the deck from behind the telescope: Finch, the hero arriving, the bridge behind both. Follow
them down the path to the van, wide, the van small at the road. Inside, low and close: the photo wall over
Finch's shoulder, the radar's green sweep on his face. Last shot on the betting slip changing hands.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Finch | at the telescope on the rail, then turns | mx/Looking (bent to the eyepiece), Left_Turn_90 | HAVE |
| Finch | walks the hero down to the van, opens the side door | mx/Walking, Opening_slide_door | HAVE |
| Finch | proud, then quiet; leans in; taps a photo; counts | mx/Telling_A_Secret, Counting, Pointing | HAVE |
| Finch | gives the list on a betting slip | ual/Counter_Give | HAVE |
| Finch | scared on "Never" | mx/Terrified | HAVE |
| Hero | follows; sits on the folding stool | lab KM_Walk, Stand_To_Sit, Sitting_Idle | HAVE |
| Hero | takes the slip | KM_Catch_Keys: a person catches a small object with one hand at chest height | KIM |
| Radar screen | the green line goes round and round | screen | PROP |
| Gull | on the deck rail, head turning with them | bird: perch idle, head turn | ART |

W1-005  FINCH  [proudly, then slowly] Thirty years on the base. Radar. [slowly] Thirty years. Radar.
*He leads the hero down the path and slides the van door open.* (mx/Walking, Opening_slide_door)
W1-005a  SFX  The van's side door rolling open. Inside, a soft electronic ping, once every four seconds.
W1-006  FINCH  [quiet] I watched the sky. [short pause] Now I watch birds.
W1-007  FINCH  [leaning in, whispers] Some birds are birds. [slowly] Some are not.
*He taps one photograph on the wall: a pigeon, staring straight into the lens.* (mx/Pointing)
W1-008  FINCH  [intense] The ones that are not: they don't blink. [slowly] Count them. [very slowly] They don't blink.
*He counts on his fingers, slowly, to five.* (mx/Counting)
*He gives the hero a list of five places, written on the back of a betting slip.* (ual/Counter_Give; hero:
KM_Catch_Keys)
W1-009  FINCH  [firm] Take a picture. Don't touch them. [slowly, scared] Never touch them. [whispers] Never.
*On the last word his hands come up in front of his chest.* (mx/Terrified)

### W1.04  PLAY  Five photographs
**EXT. BRIDGE MEADOW, THE BANDSTAND, BRIDGE BEACH, ITS LIFEGUARD TOWERS, THE LOOKOUT RAIL. AFTERNOON.** (Bridge
Meadow `n_ea_lens`; Bridge Beach and the Crest Lookout `n_ea_shore`)

Bright, windy, ordinary. Bridge Meadow: an open lawn under the bridge approach, lamps and bench pairs along the
meadow walk, a fenced playground with parents on the benches, a picnic grove. The bandstand on its pad, benches
facing it, empty in the afternoon. Down on Bridge Beach: the promenade, the ice cream kiosk's tables, volleyball
on the north sand, umbrellas, the fenced dog beach at the south end, and three lifeguard towers facing the water.
Everywhere: gulls, pigeons, crows. Most of them are busy being birds.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | raises the phone and frames each bird | KM_Phone_Photo: a person raises both hands in front of the face as if holding up a phone and holds still (phone attached) | KIM |
| Hero | walks, crouches for a low bird | lab KM_Walk, Crouching_Idle, KM_Crouch_Walk | HAVE |
| Hero | frightens a real bird (runs at it, shouts) | lab Sprint; Yelling Out | HAVE / B4 |
| Hero | at the fifth: backs off, scared | Terrified | B4 |
| Real birds | peck, shake, blink, hop, fly off when frightened | bird: perch idle with a blink, hop, take off | ART |
| Camera birds | sit perfectly still; turn to face the lens | bird: head turn | ART |
| The fifth | on the lookout rail: the head turns right round, stops upside down, the eye goes green, no blink | bird: the full turn, green eye | ART |
| The viewfinder | zoom, focus, the shutter | phone camera screen | CODE |
| Park people | parents on benches, a child on the swings (far from camera), a man feeding gulls | mx/Sitting_Idle, Looking_Around_idle; ual/Interact | HAVE |

**Play.** The phone camera, zoomed. The five places on Finch's slip: Bridge Meadow, the bandstand, Bridge Beach,
a lifeguard tower on Bridge Beach, the lookout rail. Through the lens, most birds are birds: they peck, they
shake, they blink. Some sit perfectly still. When the lens finds one of those, it turns to face it. Frighten a
real bird instead (run at it, shout): it flies; the camera birds do not. Gold: all five without frightening a
real bird.

W1-010  SFX  (each real bird) A coo, a flap, a peck. (each camera bird) Nothing at all. Then, very faint, a mechanical whirr, like a lens focusing.
*The fifth is on the lookout rail, an arm's length away. In the viewfinder its head goes on turning, all the way
round, and stops, upside down, looking into the camera. Its eye goes green. No blink.* (bird: the full turn, ART)
W1-011  ALAN / ELLEN  [whispers, scared] What... [short pause] What are you?
W1-011a  SFX  The phone's shutter click. The whirr stops at the same moment.
*The hero lowers the phone and takes one step back from the rail.* (Terrified, B4)

### W1.05  CUT W1-3  Now You Know (25 s)
**INT. FINCH'S VAN, ON THE RING ROAD BELOW THE CREST LOOKOUT. LATE AFTERNOON.** (`n_ea_shore`)

The light outside has gone gold. Inside the van it is dim, the radar's green sweep going round. Finch pins the
five new prints to the wall one by one, pushing each pin in hard with his thumb. In the middle of the wall is one
photograph the hero has not seen: the hero, at the Ferry Landing, on day ten, small in a crowd, with a pigeon on
a lamp post over their head. Outside the open door, on the van's wing mirror, a pigeon. The sea beyond.

**Camera.** Over the hero's shoulder onto the wall as the pins go in. Slow push into the middle photograph as the
red string goes to it. At the door, wide from outside the van: Finch in the doorway, the hero on the road, the
sea behind them both.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Finch | pins the five photographs | mx/Using_A_Filing_Cabinet (the top-drawer reach, for the pinning) | HAVE |
| Finch | runs the red string from each to the middle | mx/Pointing | HAVE |
| Red string | goes taut from five pins to one | prop on a path | PROP |
| Finch | at the van door, casual, then not | mx/Telling_A_Secret | HAVE |
| Finch | looks at the sea | mx/Looking | HAVE |
| Hero | sits watching, then stands and steps out | lab Sitting_Idle, Sit_To_Stand, KM_Walk | HAVE |
| Hero | turns back at the door | lab Left_Turn_90 | HAVE |
| Pigeon | on the van's wing mirror | bird: perch idle, head turn | ART |

*The five pictures go up on the wall. A pin through each.* (mx/Using_A_Filing_Cabinet)
*He runs a red string from all five to the photograph in the middle: the hero, at the Ferry Landing, on day ten.*
(mx/Pointing; the string: PROP)
W1-011b  SFX  Five pins, one by one, into cork. The radar pings.
W1-012  FINCH  [grim, almost gentle] Now you know. [slowly] Now you know.
At the van door, as the hero leaves:
W1-013  FINCH  [casually] One more thing. Don't swim past the buoys. [slowly, serious] Sharks. That's what they say. [slowly] Sharks.
*He looks out at the sea for a moment, a hand over his eyes.* (mx/Looking)
W1-014  FINCH  [quietly] Nobody comes back to tell me.

---

### Clips this part needs

**B4** (Batch 4, on the Drive for the hero, needs the bake): Acknowledging; Arm Stretching; Disappointed; Fist
Pump; Hand Raising; Laying Idle; Neck Stretching; Push Stop; Shaking Hands 1; Shaking Hands 2; Shove Reaction;
Sitting Disbelief; Sitting Talking; Situp To Idle; Sleeping Idle; Talking (Asking A Question With One Hand);
Taunt (Taunting Pointing At Wrist, for "I am in a hurry"); Terrified; Thankful; Yelling Out.

**MIX** (Mixamo, to download on Yasin's PC):
- **Pushing** (Pushing A Heavy Object, the loop that Batch 4's Push Stop ends): the hero pushes the stranger's
  dead car in 1.2.04.

**KIM** (Kimodo takes):
- KM_Write_Notebook: a small person holds one palm flat like a notebook and writes on it quickly with the other hand ({H}, on the hand and on the form)
- KM_Hands_Up: a frightened person slowly raises both open hands above the head and stands still (the thief)
- KM_Throw_Keys: a person tosses a small object underhand to someone a few steps away (the hero, the wallet)
- KM_Catch_Keys: a person catches a small object with one hand at chest height (the courier, the wallet; the hero, the five dollars, Finch's card and slip)
- KM_Binoculars: a person holds both fists up to the eyes like binoculars and slowly scans the sky (Finch)
- KM_Walk_Backwards_Wary: a nervous person walks slowly backward while watching something above (Finch)
- **NEW** KM_Eat_Seated: a seated person lifts one hand to the mouth again and again as if eating hungrily (the hero, 1.1-3)
- **NEW** KM_Ear_To_Door: a person leans sideways and presses one ear flat against a wall and holds very still (the hero at {H}'s door)
- **NEW** KM_Write_At_Desk: a seated person leans over a desk and writes quickly with one hand (Mr. Dunn; also fits 1.5, 2.2 and Reyes)
- **NEW** KM_Look_Up: a person stops and slowly tilts the head back to look straight up (the hero under the wire)
- **NEW** KM_Phone_Photo: a person raises both hands in front of the face as if holding up a phone and holds still (the five photographs)

---

## 1.3 COFFEE'S ON ME

### 1.3.01  PLAY  The call
**EXT. THE RING ROAD BELOW THE CREST LOOKOUT. MIDDAY.** (anywhere the hero is; most often here, just after W1, `n_ea_shore`)

The sun is high and white. Finch's van stands at the junction with its curtains shut. The hero walks away from it
down the ring road, the bridge far behind. The phone buzzes in a pocket. On the lookout rail above, a gull turns
its head to follow the hero.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | takes the phone out, holds it to the ear, walks on slowly | lab Male_Talking_On_The_Cell_Phone, KM_Walk | HAVE |
| Hero | a small fist pump on "I have a job!" | Fist Pump | B4 |
| Phone | the call screen, {H}'s name | phone screen | CODE |
| Gull | on the rail, head turns to follow the hero | bird: perch idle, head turn | ART |

**Play.** The phone rings: answer it. The player says the YOU lines into the microphone (or taps them). The call
ends with a pin on Starducks downtown.

1.3-001  CAPTION  Emma is calling... / Jack is calling... `(old pattern)`
1.3-002  {H}  [excited, fast] Hi! How was the interview? Tell me! `(old)`
1.3-003  YOU  I have a job! `(old)`
1.3-004  {H}  [squeals] Wow, well done! [bright] Let's celebrate. Meet me at Starducks! `(old pattern)`
1.3-005  YOU  Great! See you soon. Bye! `(old)`
(If the hero failed the interview: *"I don't have a job..."* and {H}: *"Then let's have coffee anyway!
Starducks!"* The rest is the same; {F}'s line *"I am a cashier"* becomes *"I am looking for a job."*)

### 1.3.02  CUT 1.3-1  Over Here (20 s)
**INT. STARDUCKS, THE FLAGSHIP. LUNCHTIME.** (`sd_b_nw`, the brick corner café at the main junction downtown)

Outside, the round green blade sign hangs over the corner door. A crow sits on its top edge. The hero pushes the
door and the noise hits: cups, the milk steamer, forty people talking. Warm oak floor, cream walls, the left wall
bare red brick with the Starducks mural on it between the window booths. The window bar along the front glass is a
row of backs and laptops. Strangers sit elbow to elbow at the long communal table under three green pendants.
Families squeeze into the booths. In the far right corner, in the side window, the lounge: a rug, a floor lamp, the
sofa with its back to the glass. {H} is on it, one arm high, waving.

**Camera.** Low on the pavement at the corner: the hero walks in under the blade sign, the crow above, the door
swings shut. Inside, over the hero's shoulder: the room opens out; a slow push past the two-tops toward the lounge.
Wide on the lounge corner: {H} on the sofa, the coffee table, the two empty armchairs, a stack of books.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | pushes the door, walks in, stops at the edge of the crowd | lab Opening_Door_Inwards, KM_Walk, KM_Stop_Walk | HAVE |
| Hero | a big open gesture on "Coffee's on me!" | Hands Forward Gesture | B4 |
| {H} | sits, then waves the arm only, over the heads | mx/Sitting_Idle, Waving_3 (seated: the arm only) | HAVE |
| {H} | hands together, a little bounce on "Really?" | mx/Sitting_Clap | HAVE |
| Communal table | strangers talking, one laughing | mx/Having_A_Meeting_Male, Having_A_Meeting_Female, Sitting_talking | HAVE |
| Window bar | people on the stools, typing | mx/Typing | HAVE |
| Baristas | behind the counter | ual/Counter_Idle_Loop | HAVE |
| Families in the booths | eating, talking (children kept far) | mx/Seated_table_Idle, Cheering_While_Sitting | HAVE |
| Crow | on the blade sign, head turns as the hero passes under | bird: perch idle, head turn | ART |

1.3-006  {H}  [calling over the noise, happy] Hey! Over here! Come and sit down. `(old)`
*The hero squeezes between two chairs to the edge of the rug.* (KM_Walk, KM_Stop_Walk)
1.3-007  YOU  [pleased] Thanks! Let's have a coffee. [proud] Coffee's on me! `(old)`
1.3-008  {H}  [surprised, touched] Really? Thank you! [sweetly] I'd like a latte, please. `(old)`

### 1.3.03  PLAY  The queue
**INT. STARDUCKS, THE COUNTER. LUNCHTIME.** (`sd_b_nw`)

The counter faces the door. First the pastry case, lit from inside, the big cookies at the front. Then ORDER HERE,
a green sign hanging on two rods over the till. PICK UP HERE at the far end, where the cups come out. After it the
condiment station: milk jugs, lids, sugar. The menu boards glow over the two espresso machines, steam rising.
Four people ahead: a man in a suit, a woman with sunglasses on her head, a student, an old man counting coins.
The barista is young, quick, in the green uniform. Behind the hero, a man in a tie taps his watch. Through the
open corner door, a pigeon walks up and down the step.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | shuffles forward in the queue, stops at the till | lab KM_Walk, KM_Stop_Walk | HAVE |
| Hero | pats a pocket, looks at the cash: not enough | Disappointed | B4 |
| Hero | holds the phone to the reader | lab Texting_While_Standing | HAVE |
| Phone | the QR code, the beep, PAID | phone screen | CODE |
| The four ahead | order, pay, take their cups | ual/Counter_Give, mx/Talking, Talking_2 | HAVE |
| Barista | the till, the QR reader turned to the hero, the cups at PICK UP HERE | ual/Counter_Idle_Loop, Counter_Show, Counter_Give | HAVE |
| Man in queue | taps his watch, then throws up his hands | mx/Taunt (the wrist), Disappointed | HAVE |
| Pigeon | walks on the doorstep | bird: hop | ART |

**Play.** Listen to the four orders: the player will need the same words. At the till, answer the barista out
loud. Too slow, and the man behind sighs (no gold). Then pay by QR code on the phone.

1.3-009  WALLA  [man, fast] Can I have a large latte, please? [woman] Small, please. [man] That's all, thanks.
*Then the hero. The BARISTA is quick. The man behind has no time.*
1.3-010  BARISTA  [fast, bright] Hi there! What can I get you? `(old)`
1.3-011  YOU  Can I have two lattes, please? `(old)`
1.3-012  BARISTA  [fast] Sure. Small or large? `(old)`
1.3-013  YOU  Large, please. `(old)`
1.3-014  BARISTA  [fast, cheerful] Anything else? `(old)`
1.3-015  YOU  Yes. I'd like two cookies, please. / No, thank you. That's all. `(old)`
1.3-016  BARISTA  [fast] That's 14 dollars, please. `(old pattern)`
*The hero looks at the cash in one hand. Not enough.* (Disappointed)
1.3-017  BARISTA  [kindly, slower] No worries. You can pay by QR code. `(old)`
*She turns the reader round. The phone beeps.* (ual/Counter_Show; lab Texting_While_Standing)
*The two lattes come out at PICK UP HERE.* (ual/Counter_Give)
1.3-018  BARISTA  [cheerfully] Thank you! Here you go. `(old)`
*The man behind, if the hero was slow:*
1.3-019  MAN IN QUEUE  [loud sigh, annoyed] Oh, come ON.
(MAN IN QUEUE: the courier's voice, older.)

**The tray.** Two full cups (and the cookies) from PICK UP HERE across the whole room to the side window: past
the end of the communal table, between the two-tops, round the plant at the head of the queue. People push back
chairs without looking. A child runs out of a booth, far side. A barista clearing tables swings round with a stack
of cups. The coffee rocks in the cups: a small spill meter on screen.

| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks carefully, both forearms flat in front, the tray on them | KM_Tray_Walk: a person walks carefully holding both forearms flat in front at waist height | KIM |
| Tray and cups | attached; the coffee rocks and spills | the tray prop, the spill meter | CODE |
| Hero | bumped, turns with it, keeps the tray | Shove Reaction | B4 |
| People at tables | push a chair back and stand, sit down again | mx/Sit_To_Stand, Stand_To_Sit | HAVE |
| People bumped | knocked half round | mx/Shove_Reaction, Shoved_Reaction_With_Spin | HAVE |
| Barista clearing | carries a stack of cups, swings round | mx/Walking_Carry | HAVE |
| Child | runs out of a booth (an adult body scaled down, kept far) | crowd run | HAVE |

Bump someone:
1.3-020  YOU  [quick, embarrassed] Sorry!
1.3-021  WALLA  [annoyed] Watch it! / [friendly] No problem!

### 1.3.04  CUT 1.3-2  Nice to Meet You (60 s)
**INT. STARDUCKS, THE LOUNGE CORNER IN THE SIDE WINDOW. LUNCHTIME.** (`sd_b_nw`)

The quiet corner of a loud room. A patterned rug, a reading lamp, a small side table with a plant. The hero sets
the tray on the low coffee table and drops into an armchair across it from {H}. In the other armchair, right next
to the hero, someone is hidden behind a stack of books on the table: library stickers on every spine. Bare brown
ankles, sandals, a little sand on the rug under them. A page turns. Then a head comes up over the books: {F}, hair
still stiff with salt, a pen behind one ear. {H} sits back on the sofa and watches the two of them like a tennis
match. Outside, on the green sign over the side window, a crow looks in.

**Camera.** Over {H}'s shoulder: the hero sits, the two cups go up. Low and wide across the coffee table: the book
stack fills the middle; {F}'s head rises over it. Side on, the two armchairs: the hero and {F} turned to each other,
{H} between them in the back of the frame, turning from one to the other. Last, from the pavement outside: the
green sign band over the side window, and on its edge the crow, still looking in.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits down in the armchair | lab Stand_To_Sit, Sitting_Idle | HAVE |
| Hero | lifts the cup for "Cheers!" | the cup by IK | CODE |
| Hero | talks, seated; a thumbs up at "I start tomorrow!" | Sitting talking, Sitting Thumbs Up | B4 |
| {H} | raises the cup, then sits back and watches | mx/Sitting_talking, Sitting_Idle | HAVE |
| {H} | "Not bad!": claps, delighted | mx/Cheering_While_Sitting, Sitting_Clap | HAVE |
| {F} | reading, then looks up over the books and leans across | mx/Sitting_Idle, Sitting_talking | HAVE |
| {F} | points at the window (the sea) on "I surf every weekend" | mx/sitting_Pointing | HAVE |
| {F} | a thumbs up; claps on "We can surf together" | mx/Sitting_Thumbs_Up, Sitting_Clap | HAVE |
| {F} | wags a finger on "But I can pay" | mx/Sitting_Disapproval | HAVE |
| Crow | on the sign edge, head tilted to the glass | bird: perch idle, head turn | ART |

1.3-022  {H}  [raising the cup, warmly] To your new job! Cheers! `(old)`
1.3-023  YOU  [happy] Cheers! `(old)`
*The book stack moves. {F} looks up and leans over it.* (mx/Sitting_Idle, Sitting_talking)
1.3-024  {F}  [easy, friendly] Hello! `(old)`
1.3-025  {F}  I'm Mia. What's your name? / I'm Leo. What's your name? `(old pattern)`
1.3-026  YOU  [a little shy] I am Alan. / I am Ellen.
1.3-027  {F}  [smiling] Nice to meet you! `(old)`
1.3-028  {F}  [curious] Are you new here? Where do you live? `(old)`
1.3-029  YOU  Yes, I am. I live in Coronado. `(old)`
1.3-030  {F}  [interested] Cool! What do you do? `(old)`
1.3-031  YOU  [proud] I am a cashier. I start tomorrow! `(old pattern)`
*The hero's thumb goes up before the hero can stop it.* (Sitting Thumbs Up)
1.3-032  {F}  [genuinely] Nice one! `(old)`
1.3-033  {F}  [easy] I work at the library. I read a lot. `(old)`
*{F} taps the stack of books. The top one slides.* (mx/sitting_Pointing)
1.3-034  YOU  [curious] Do you like your job? `(old)`
1.3-035  {F}  [happy] Yes, I do. I love it! [brighter] And I surf every weekend. `(old)`
*{F} points through the window, the way the sea is.* (mx/sitting_Pointing)
1.3-036  {F}  [curious] Can you surf? `(old)`
1.3-037  YOU  Yes, I can. / No, I can't. `(old)`
1.3-038  {F}  [excited] Great! We can surf together one day. / [kindly] No problem. I can teach you! `(old)`
1.3-039  YOU  [warmly] Would you like a coffee? `(old)`
1.3-040  {F}  [touched] Oh, thanks! [firmer] But I can pay. `(old)`
*A finger wags. The hero is already standing.* (mx/Sitting_Disapproval; lab Sit_To_Stand)
1.3-041  YOU  [laughing] No, no. It's on me. `(old)`
1.3-042  {F}  [warmly] That's so nice! Thank you. `(old)`
1.3-043  {H}  [teasing] A new job AND a new friend! [laughs] Not bad! `(old)`
*Outside, on the edge of the green sign over the side window, the crow. It has not moved.*

### 1.3.05  CUT 1.3-3  Race You (20 s)
**EXT. STARDUCKS, THE CORNER DOOR AT THE MAIN JUNCTION. EARLY AFTERNOON.** (`sd_b_nw`)

Bright sun on the brick. The crossing beeps; a bus groans past. At the kerb by the corner door, {F}'s old beach
cruiser, pale blue and rusty, a basket on the front. Next to it a hire bike in a stand. The crow is now on the
round blade sign over the door. {F} crouches to the lock, stands, swings a leg over, and nods at the hire bike.

**Camera.** Wide from across the crossing: the green corner, the two bikes, people going past. Over the hero's
shoulder: {F} on the saddle, one foot on the kerb, grinning back. Low behind the hero's back wheel: {F} is already
twenty metres down the road.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {F} | unlocks the bike, stands | ual/Interact | HAVE |
| {F} | points at the hire bike | mx/Pointing | HAVE |
| {F} | turns and goes, onto the saddle, pushes off | mx/Turn_To_Running, then the bike mount | HAVE, CODE |
| Hero | walks out of the door, stops | lab KM_Walk, KM_Stop_Walk | HAVE |
| Hero | a hand half up to answer, too late | Hand Raising | B4 |
| Hero | onto the hire bike | bike mount (IK) | CODE |
| Traffic | a bus pulls away from the junction | traffic hook | HAVE |
| Crow | on the blade sign, head follows the bikes | bird: head turn | ART |

1.3-044  {F}  [grinning] I'm going to the beach. [teasing] Can you ride a bike?
*The hero opens their mouth.* (Hand Raising)
1.3-045  {F}  [already pedalling, laughing] Race you!

### 1.3.06  PLAY  The first race
**EXT. 10TH STREET, DOWN TO THE WATERFRONT. EARLY AFTERNOON.** (from the junction outside `sd_b_nw` along 10th St to the town beach `f_sw`)

10th Street runs down the hill in the sun: brick and stucco houses, parked cars, palm shadows across the road. At
the bottom, a blue line: the bay. {F} is ahead on the old cruiser, standing on the pedals, shouting back over a
shoulder. A bus pulls out from a stop. People step off the kerb without looking. Pigeons lift off the road in front
of the wheels.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | rides, stands on the pedals, brakes | the bike, hands and feet by IK | CODE |
| Hero | falls off | the ragdoll | CODE |
| Hero | gets up after a fall | lab Getting_Up | HAVE |
| {F} | rides ahead, looks back | the bike by IK, head turn | CODE |
| {F} | arm out for "Left!", waves "Go round!" | mx/Pointing (upper body only) | HAVE |
| Traffic | the bus pulls out; a car stops hard and hoots | traffic hook | HAVE |
| People crossing | jump back from the bikes | mx/Stumble_Backwards | HAVE |
| Woman with a stroller | stops, shouts after the hero | mx/Angry_Gesture | HAVE |
| Stroller | pushed, then stopped | the stroller (if the kit has one) | PROP |
| Pigeons | lift off the road | bird: take off | ART |

**Play.** Ride the hire bike after {F}. Each call is a warning one or two seconds ahead: a turn, a parked van, a
bus, a red light. Hear it and act on it, and the hero keeps their speed. Miss it, and the hero brakes hard or
falls. The race ends on the sand of the town beach. First there is gold.

1.3-046  {F}  [shouting back] Left!
1.3-047  {F}  [shouting] Go round!
1.3-048  {F}  [shouting, alarmed] Watch out!
1.3-049  {F}  [shouting, fast] Stop, stop, stop... [short pause] go!
*If the hero passes {F}:*
1.3-050  {F}  [laughing] Hey! No way!
*If the hero falls:*
1.3-051  {F}  [laughing, worried] Are you OK? [short pause] You're OK! Come on!
1.3-052  SFX  A bus horn. A car horn. A woman with a stroller: [annoyed] Hey!

### 1.3.07  CUT 1.3-4  The Buoys (30 s)
**EXT. THE TOWN BEACH ON THE WATERFRONT, GLORIETTA BAY. EARLY AFTERNOON.** (`f_sw`; the public pier `s_wf` beside it)

White sand, too bright to look at. Lifeguard towers on their legs, a red flag hanging still. Striped umbrellas in
rows, the boardwalk behind them, the public pier running out on the right with fishing rods over its rail. Two bikes
crash into the sand, wheels still spinning. {F} kicks off the sandals and walks to where the waves end. Out past the
swimmers, a line of orange buoys bobs on the blue. On the nearest buoy sits a gull. The buoy rocks. The gull does
not.

**Camera.** Wide from the boardwalk: the bikes go down, {F} runs to the water. Over {F}'s shoulder, out to sea: the
arm points, the line of orange floats, the swimmers in front of it. A slow push on the nearest buoy: it rocks, the
gull stays level. Side on at the waterline, the hero and {F} in the low sun: {F} turns back, and the look lasts.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {F}, hero | jump off, the bikes fall | bike dismount and drop | CODE |
| {F} | points out to sea at the buoys | mx/Pointing_Forward | HAVE |
| {F} | looks out, a hand shading the eyes | mx/Looking | HAVE |
| {F} | shakes the head: not past them | mx/No | HAVE |
| {F} | a shrug on "Everybody says sharks" | mx/Arm_Gesture | HAVE |
| Hero | "Why?", one hand out | Talking (1) | B4 |
| Hero | "I like you": looks down, rubs the back of the neck | KM_Shy_Look_Away: a person looks down shyly and rubs the back of the neck with one hand | KIM |
| {F} | surprised, then a cocky turn of the head | ual/Surprise, mx/Cocky_Head_Turn | HAVE |
| {F} | turns and runs into the sea | mx/Turn_To_Running, crowd run | HAVE |
| Swimmers | in the shallows | KM_Swim_Crawl (until then, canoe paddling) | KIM |
| Gull | on the buoy, perfectly level while the buoy rocks; head on the hero | bird: perch idle, head turn | ART |
| Buoys | rock on the waves | the buoy line | ART |

1.3-053  {F}  [easy] To the buoys and back. [firmer] Not past the buoys.
1.3-054  YOU  [curious] Why?
1.3-055  {F}  [deadpan] Sharks.
*A pause. The waves.*
1.3-056  {F}  [shrugging, uneasy] Everybody says sharks.
*On the nearest buoy sits a gull. It does not move with the waves.*
*{F} is still looking at the hero when the hero looks back. A second too long. A choice, once, and no timer:*
1.3-056a  YOU  [shy] I like you.
*The hero looks at the sand.* (KM_Shy_Look_Away)
1.3-056b  {F}  [surprised, then smiling] Oh. [short pause, laughs softly] Yeah? [short pause] Me too. [teasing] But you have to catch me first!
*{F} turns and runs into the waves.* (mx/Turn_To_Running)
(Or say nothing; {F} only grins and runs into the sea. Either way {F} can be asked out from tonight:
`../ROMANCE.md`.)

### 1.3.08  PLAY  The swim
**EXT. THE TOWN BEACH AND THE BUOY LINE. AFTERNOON.** (`f_sw`)

Green-blue water, clear over the sand. {F} swims ahead with long easy strokes. The orange buoys get bigger. The
gull on the nearest one turns its head as the hero comes near. Beyond the line, the water is darker. Back on the
beach, the umbrellas, the towers, the pier, very small.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | swims (the canoe-paddle stroke as a stand-in) | Paddling | B4 |
| Hero | swims, when baked | KM_Swim_Crawl | KIM |
| {F} | swims to the line and back | KM_Swim_Crawl | KIM |
| {F} | on the beach, if the hero goes past: shouts, waves both arms | mx/Yelling_Out, Waving_2 | HAVE |
| {F} | on the sand, taps the wrist: the time | mx/Taunt (the wrist) | HAVE |
| Hero | holds a hand out, palm down | the arm by IK | CODE |
| {F} | writes a number on the back of the hero's hand (the pen attached) | KM_Write_Notebook | KIM |
| {F} | walks off backwards up the beach, then waves | Walking Backwards; mx/Waving | MIX, HAVE |
| Hero | falls back into the sand, arms out, and lies there | Knocked Out (1), Laying Idle | B4 |
| Gull | on the buoy, head turns to follow the hero | bird: head turn | ART |
| Fin | only past the buoys (`../OPEN_WORLD.md`) | shark: the fin | ART |

**Play.** Swim to the buoy line and back to the sand. Beat {F} back for gold. The hero can keep going past the
buoys (nine times in ten: `../OPEN_WORLD.md`, the sea).

1.3-057  {F}  [from the beach, if the hero goes past] Hey! HEY! [scared] Come back!
*On the sand. {F} wrings out salty hair and taps a wrist.* (mx/Taunt)
1.3-058  {F}  [checking the time] I have to go. See you soon! `(old)`
*{F} takes the pen from behind an ear, takes the hero's hand, and writes a number on the back of it.* (KM_Write_Notebook)
1.3-058a  {F}  [easy] Call me. [short pause] If you want. [walking off backwards] Or don't! [laughs] But call me.
*{F} walks off backwards up the beach, waves once, turns, and is gone past the lifeguard tower.* (Walking Backwards, mx/Waving)
*The hero drops back into the warm sand, arms wide, and looks at the number on the hand against the sky.* (Knocked Out (1), Laying Idle)
1.3-059  ALAN / ELLEN  [lying in the sand, happy] What a day! A job, a flatmate and a new friend. `(old)`
*Out on the buoy, the gull still has its head turned to the beach.*

---

## 1.4 FIRST ROUND

### 1.4.01  CUT 1.4-1  Tell Me Everything (25 s)
**INT. 15 TENTH STREET, THE LIVING ROOM. LATE AFTERNOON.** (home, `n_hs_b6_tenth`)

Gold light through the window. The TV is on with no sound. {H} lies along the sofa, feet up on the arm, a bag of
chips on the stomach. The hero comes in with damp hair, sand on the shoes, and a number in pen on the back of one
hand. {H} sees the sand on the floor, then the hand, and sits straight up. On the windowsill outside, a pigeon.

**Camera.** Wide from the living-room door: the hero in the doorway, {H} on the sofa. Over {H}'s shoulder: the hero
throws both arms up. Push in on {H}, who bounces on the cushions.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks in, stops by the sofa | lab KM_Walk, KM_Stop_Walk | HAVE |
| Hero | a fist pump on "I got the job!" | Fist Pump | B4 |
| {H} | feet up, talks, looks at the sand on the floor | mx/Sitting_talking, Sitting_Disbelief | HAVE |
| {H} | cheers on the sofa | mx/Cheering_While_Sitting | HAVE |
| Pigeon | on the sill, head turned to the room | bird: perch idle, head turn | ART |

1.4-001  {H}  [bright] Hey, you're home! [curious] So... how was your day? `(old)`
1.4-002  YOU  [excited] It was great! I got the job! `(old)`
*{H} cheers and bounces on the cushions.* (mx/Cheering_While_Sitting)
1.4-003  {H}  [excited] Wow! Tell me everything. What did you do? `(old)`

### 1.4.02  PLAY  Your day, in tiles
**INT. 15 TENTH STREET, THE LIVING ROOM. LATE AFTERNOON.** (home)

The hero sits at the other end of the sofa. {H} sits cross-legged, facing the hero, listening very hard. Between
them float the pictures of the hero's real day: the bus, 6 Seven, Mr. Dunn, the handshake. Sometimes {H} writes a
word on the back of a hand with a pen. The hero does not see which word.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits down, talks | lab Stand_To_Sit, Sitting_Idle; Sitting talking | HAVE, B4 |
| {H} | listens, nods, talks back | mx/Sitting_talking, Sitting_Idle | HAVE |
| {H} | writes on the back of a hand (the pen attached) | KM_Write_Notebook | KIM |
| {H} | laughs at a trap tile; a thumbs up when it is clean | mx/Sitting_Clap, Sitting_Thumbs_Up | HAVE |
| {H} | "You WHAT?" (the stolen-car tiles) | mx/Sitting_Disbelief | HAVE |
| Tiles, pictures | the order game, the word tiles | UI | CODE |

**Play.** Put the pictures in order. Build each sentence from word tiles and say it out loud. The traps are in
the tiles: *took / taked, went / goed, met / meeted*.

1.4-004  YOU  I took the bus and I went to the interview. `(old)`
1.4-005  YOU  I met the manager. He asked a lot of questions. `(old)`
1.4-006  YOU  I answered all the questions. And I got the job! `(old)`
(If the hero walked, rode or stole a car, the first tile set is that: *"I walked..." "I rode a bike..." "I took a
car..."* and {H}: *"You WHAT?"*)
Pick a trap tile:
1.4-007  {H}  [laughs kindly] Took! [short pause] But I understand you.
1.4-008  {H}  [laughs] Went! Not goed. [grinning] Goed is cute, though.
All clean:
*{H} writes a word on the back of a hand.* (KM_Write_Notebook)
1.4-009  {H}  [impressed] Wow. [short pause] Wow, your English is good.

### 1.4.03  CUT 1.4-2  Not in That (20 s)
**INT. 15 TENTH STREET, THE LIVING ROOM, THEN THE HALL. EARLY EVENING.** (home)

The light outside goes orange. {H} jumps off the sofa, all hands. Then {H} stops and looks at the hero, top to
bottom: the grey camp clothes, still sandy. {H} walks out to the utility room. The ironing board squeaks. A clean
shirt flies back through the door and lands on the hero's face. The pigeon is still on the sill.

**Camera.** Wide: {H} on the feet, the hero still on the sofa. Over {H}'s shoulder: the slow look down and up. A
fixed shot on the doorway: {H} gone, then the shirt comes through it. Wide again: the hero with a shirt on the
head, {H} going out of the front door.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {H} | jumps up, talks with the hands | mx/Sit_To_Stand, Talking_3, Arm_Gesture | HAVE |
| {H} | looks the hero up and down | mx/Sarcastic_Head_Nod | HAVE |
| {H} | walks out, comes back to the door | crowd walk | HAVE |
| {H} | throws the shirt underhand (the shirt attached, let go mid-throw) | KM_Throw_Keys | KIM |
| Shirt | flies, wraps the hero's face, slides down | the shirt | PROP |
| Hero | the shirt hits the face | Light Hit To Head | B4 |
| {H} | out of the front door | lab Open_Door_Outwards | HAVE |
| Pigeon | on the sill, head follows {H} | bird: head turn | ART |

1.4-010  {H}  [jumping up, excited] We should celebrate! Let's go for a drink! `(old)`
1.4-011  YOU  [happy] Good idea! Let's go! `(old)`
1.4-012  {H}  [planning, fast] Great! Let's go tonight at seven. There's a nice bar near here: The Crown & Anchor. `(old pattern)`
*{H} looks the hero up and down: the camp clothes.* (mx/Sarcastic_Head_Nod)
1.4-013  {H}  [deadpan] Not in that.
*{H} goes out, comes back, and a shirt hits the hero in the face.* (KM_Throw_Keys with the shirt; Light Hit To Head)
1.4-014  {H}  [heading out, cheerful] I'll go first and get a table. `(old)`

### 1.4.04  PLAY  The Crown & Anchor
**EXT. AMBER AVENUE (THE HIGH STREET), SOUTH. SEVEN IN THE EVENING. THEN INT. THE CROWN & ANCHOR.** (`pb_hs_b4`)

Walk there from 10th St, or not. Down the hill the sky is orange and pink, and the streetlights blink on. On Amber
Avenue, south, an old pub with its name in gold over the front, an anchor badge on each side, and a big warm
window with a pool table in it. The front door stands open to the warm night. A pigeon sits on the step.

Inside, it is long and narrow and dark gold. Dark wood up to the waist, deep green above. Low lamps with green
shades over every table. In the front window, the pool table under its own bright lamp: three SAILORS in dress
whites, cues, loud. A card on the wall by them: POOL $1 A GAME. On the left wall by the door, the dartboard, a
chalk score on a little board. Down the right side, the bar: three counters, nine stools, the ON TAP board over
the shelves of glasses, the kegs at the end. Down the left side, three booths, and AT THE BAR on a board between
them. Two small tables in the middle. At the back, the jukebox glows red and gold, under QUIZ NIGHT and KARAOKE.
Beside it, the back door.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks in, to the booth, to the bar | lab KM_Walk, KM_Stop_Walk | HAVE |
| {H} | in the front booth, waves over the heads | mx/Sitting_Idle, Waving_3 (seated: the arm only) | HAVE |
| Bartender | pours, wipes, serves | mx/Bartending | HAVE |
| Bartender | reads the release paper, twice | mx/Standing_W_Briefcase_Idle (the paper attached), Looking | HAVE |
| Hero | hands the paper over | the arm by IK, the paper attached | CODE |
| {H} | rushes over from the booth, a glass up | crowd run, mx/Arm_Gesture; the glass by IK | HAVE, CODE |
| Sailors | play pool, laugh | KM_Pool_Shot: a person leans low over a table and pushes one arm forward sharply; mx/Talking | KIM, HAVE |
| Regulars at the bar | on the stools, drinking, talking | mx/Seated_table_Idle, Sitting_talking | HAVE |
| Pigeon | on the front step | bird: hop | ART |

1.4-015  {H}  [waving from a booth, calling] Hey! Over here! `(old)`
1.4-016  {H}  [proud] This is a nice place, right? `(old)`
1.4-017  YOU  Yes, it is! The first round is on me. `(old)`
*At the bar.* (mx/Bartending)
1.4-018  BARTENDER  [slow, deep] Good evening! What can I get you? `(old)`
1.4-019  YOU  Two lemonades, please. / Two iced teas, please. / Two beers, please. `(old)`
Beers:
1.4-020  BARTENDER  [flat] Can I see your ID, please? `(old)`
1.4-021  YOU  Sure. Here you are. `(old)`
*He reads the release paper. He reads it again. He looks up.* (mx/Standing_W_Briefcase_Idle, Looking)
1.4-022  BARTENDER  [slowly, reading] "Alien." [long pause] Huh. [deadpan] Welcome to Earth. [short pause] First one's on the house.
*He pours.* (mx/Bartending)
1.4-023  BARTENDER  [flat] Anything to eat? `(old)`
1.4-024  {H}  [rushing over] Hey, no! It's my treat tonight. You can pay next time! `(old)`
1.4-025  {H}  [raising a glass, happy] To your new job! Cheers! `(old)`

**Darts.** The board on the left wall by the door. {H} throws first. 301 down to zero: the player throws, then
says what is left.

| Who | Does | Clip | From |
|---|---|---|---|
| Hero, {H} | throw a dart (the dart attached, let go at the top) | KM_Throw_Keys | KIM |
| Dart | flies, sticks, wobbles | the dart | CODE |
| {H} | jumps for a twenty, groans for a five | mx/Fist_Pump, Disappointed | HAVE |
| {H} | sums it on a napkin on the booth table | KM_Write_Notebook | KIM |
| Score board | the chalk sum | UI | CODE |

**Play.** Aim and throw three darts. Then say what is left out loud. Right, and {H} calls you a robot. Wrong, and
you drink (a sip of lemonade counts).

*{H} throws.* (KM_Throw_Keys)
1.4-026  {H}  [excited] Twenty! [short pause] Ugh, five. [laughs] OK, your turn. What's left?
1.4-027  YOU  Two hundred and seventy-six. (any number: the player says the real sum)
1.4-028  {H}  [checking on a napkin] ...Correct! [laughs] You're a robot.
1.4-029  {H}  [checking] ...No! [laughs] Wrong! Drink!

**Dani / Danny.** {H} lifts the next three darts. A hand comes over {H}'s shoulder from behind and takes them out
of the fingers, gently, like taking a toy from a child. DANI / DANNY CRUZ: grey Iffy Lube overalls with the top
half tied at the waist by its sleeves, a white vest, oil up to the wrists, a beer in the other hand. Nobody saw
them come in. At the bar three regulars lift their glasses without turning round: they know. Dani steps to the
line and does not look at the board. Dani looks at the hero. Three darts, three thuds, all in the top of the board.
One oily fingerprint is left on the flight of the last one.

**Camera** (a short scene inside the play, about 20 s). Close behind {H}: the oily hand comes into frame and takes
the darts. Wide from the bar: Dani at the line, the hero at the booth, the board on the wall between. Low beside
the board: three darts land one after the other; Dani's head never turns to it.

| Who | Does | Clip | From |
|---|---|---|---|
| Dani | reaches over {H}'s shoulder and takes the darts | ual/Interact | HAVE |
| {H} | turns, annoyed, laughing | mx/Shove_Reaction, Talking | HAVE |
| Dani | throws three, eyes on the hero, not the board | KM_Throw_Keys, mx/Cocky_Head_Turn | KIM, HAVE |
| Dani | stands with the beer, waits for the sum | mx/Idle_Transition | HAVE |
| Dani | after a loss: "No. No way." | mx/Stomping, Angry_Gesture (playful) | HAVE |
| Dani | after a win: laughs, points at the hero | mx/Talking (finding something funny), Pointing | HAVE |
| Dani | writes on a beer mat, taps it three times | KM_Write_Notebook, KM_Sign_Here | KIM |
| Beer mat | slides across the booth table to the hero | the beer mat | PROP |
| Dani | walks out of the front door, a thumb back over a shoulder | crowd walk, mx/Pointing_back_thumb | HAVE |
| Regulars | lift their glasses | mx/Seated_table_Idle, Acknowledging | HAVE |

*A hand takes the darts out of {H}'s hand from behind: DANI / DANNY CRUZ, in Iffy Lube overalls tied at the waist,
oil on their hands, a beer in the other.* (ual/Interact)
1.4-029a  DANI / DANNY  [amused, cocky] Wrong way, rookie. [short pause] You're holding it like a pencil.
1.4-029b  {H}  [annoyed, laughing] Hey! [to the hero] Ugh. Dani wins every Friday. / Ugh. Danny wins every Friday.
*Three darts, three thuds. Dani never looks at the board.* (KM_Throw_Keys, mx/Cocky_Head_Turn)
1.4-029c  DANI / DANNY  [smug] Every Friday. [short pause, to the hero] Your turn. What's left?
1.4-029d  YOU  (the number)
1.4-029e  DANI / DANNY  [impressed, quick] Fast. [short pause] You fast at everything? [grins]
Beat Dani at one leg (the player's real darts) and:
1.4-029f  DANI / DANNY  [mock outrage] No. No way. [laughing] Rematch. Next Friday. You and me.
Lose and:
1.4-029g  DANI / DANNY  [laughing, kind] Next Friday, rookie. Practise.
*Either way, a beer mat slides across the table with a number on it and IFFY LUBE, NIGHTS (`../ROMANCE.md`). Dani
taps it three times with one oily finger and walks to the door.* (KM_Sign_Here; the beer mat PROP)
1.4-029h  DANI / DANNY  [at the door, not turning round, easy] Friday.
*A thumb back over the shoulder. Gone. The pigeon on the step does not move for Dani either.* (mx/Pointing_back_thumb)

**{F}.** {F} comes in with wet hair, a towel round the neck, sand on the feet.

| Who | Does | Clip | From |
|---|---|---|---|
| {F} | in at the door, waves | crowd walk, mx/Waving_2 | HAVE |
| {F} | talks, then taps the wrist | mx/Talking_3, Taunt (the wrist) | HAVE |
| {F} | backs out of the door, a wave | mx/Waving | HAVE |

1.4-030  {F}  [surprised, happy] Hey! What a surprise! Hello again! `(old)`
1.4-031  {F}  [curious] So... when do you start your new job? `(old)`
1.4-032  YOU  I start tomorrow at nine o'clock. `(old pattern)`
1.4-033  {F}  [heading out, warm] Tomorrow! Good luck! I have to go. Have fun! `(old)`

### 1.4.05  CUT 1.4-3  My Uniform (25 s)
**INT. THE CROWN & ANCHOR. NIGHT.** (`pb_hs_b4`)

Darker now; the window is black and the lamps are warm. The three SAILORS are louder. SAILOR 1, red-faced, walks
round the pool table to take a long shot from the far side. He leans back, back, back, and sits down on the
hero's booth table. The drink goes over and down the front of his whites. A long wet stain. He stands up slowly.
He looks at his shirt. He looks at the hero. His two friends put their cues down on the table. Behind the bar, the
bartender quietly takes the good glasses off the shelf, one by one. On the front step, the pigeon.

**Camera.** Wide from the back wall: the pool table in the window, Sailor 1 lining up, the hero's booth behind him.
Low at the table: he sits, the glass tips, the stain spreads. Over the hero's shoulder: he rises and fills the
frame. Wide on the bar: the bartender's hands, the glasses going down under the counter.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Sailor 1 | lines up the long shot (the cue attached) | KM_Pool_Shot | KIM |
| Sailor 1 | backs into the booth table and sits on it hard | mx/Shoulder_Hit_And_Fall | HAVE |
| Glass, drink | tips, spills down his front | the glass, the stain decal | PROP, CODE |
| Sailor 1 | stands up slowly, looks at his shirt, at the hero | mx/Standing_Up_2, Looking | HAVE |
| Sailor 1 | the speech, building | mx/Threatening, Yelling | HAVE |
| Sailor 2 | gets up off the pool-table edge, laughing | mx/Talking (finding something funny) | HAVE |
| Sailor 3 | cracks the knuckles, takes a stance | mx/Fistfight_Taunt, Fighting_Idle | HAVE |
| Bartender | takes the good glasses down, sighs | mx/Bartending, Disappointed | HAVE |
| Hero | in the booth, then on the feet | lab Sitting_Idle, Sit_To_Stand | HAVE |
| Pigeon | on the front step, head to the room | bird: head turn | ART |

1.4-034  SAILOR 1  [drunk, fast, building] You... you see this? You see what you did? This is my UNIFORM, buddy, I got inspection at oh-six-hundred, you know what the Chief is gonna say to me, you know what he's gonna SAY?
*The caption shows one word in five, as the hero hears it: uniform... buddy... Chief... SAY?*
1.4-035  SAILOR 2  [laughing, standing] Oh, here we go.
1.4-036  SAILOR 3  [cracking knuckles, grinning] Here we go!
*The bartender takes the good glasses off the shelf.* (mx/Bartending)
1.4-037  BARTENDER  [sighs, to nobody] Every Friday.

### 1.4.06  PLAY  Your call
**INT. THE CROWN & ANCHOR. NIGHT.** (`pb_hs_b4`)

The whole pub has stopped to watch. The jukebox plays on. Talk your way out, or fight.

**Talk.**

| Who | Does | Clip | From |
|---|---|---|---|
| Hero | both hands up, open | KM_Hands_Up | KIM |
| Hero | "My fault": a step back, a nod | Agreeing | B4 |
| Hero | "It's on me": an arm out to the bar | Arm Gesture | B4 |
| Sailor 1 | suspicious, then softening | mx/Sarcastic_Head_Nod, Acknowledging | HAVE |
| Sailor 1 | an arm round the hero, pats the back, shouts to the bar | mx/Patting, Rallying | HAVE |
| Sailors 2, 3 | cheer, pick the cues back up | mx/Cheering | HAVE |

**Play.** Say the right lines out loud, in time. Get it wrong and the sailors move in (the fight starts).

1.4-038  YOU  [hands up] Sorry!
1.4-039  SAILOR 1  [suspicious] ...Sorry?
1.4-040  YOU  [calm] My fault.
1.4-041  SAILOR 1  [softening] ...Yeah. Yeah, it is.
And the one that ends it at once:
1.4-042  YOU  [smiling] It's on me.
1.4-043  SAILOR 1  [huge grin, arm round the hero] It's on you? [shouting to the bar] It's on my BUDDY here! [laughs] I love this guy! / I love this girl!
(A gold line, used: *"It's on me."*)

**Lt. Hale** (talk route; a short scene inside the play, about 30 s). The front door. The pigeon on the step hops
aside. Two Shore Patrol officers come in, in pressed whites with black SP armbands, and the room goes quiet one
table at a time, until only the jukebox is left. In front, LT. HALE (Kate with Alan, Nate with Ellen: the version
follows *who catches your eye*): a clipboard under one arm, the cap dead straight, the only clean thing in the
room. One slow look round: the wet sailor, the cues, the bartender's hand under the bar, the hero. Hale picks
Sailor 1's white cap up off the pool table on the way past and holds it out to him without looking at him.

**Camera.** Wide from the back wall: the door opens and the two whites stand in it, the street dark behind. Over
Sailor 1's shoulder: Hale walks the length of the pool table. Side on: Hale and the hero, the release paper between
them. From the bar: they take the sailors out; at the door, Hale stops and turns back once.

| Who | Does | Clip | From |
|---|---|---|---|
| Hale | walks in, clipboard under the arm, stops | crowd walk, mx/Standing_W_Briefcase_Idle | HAVE |
| Hale | looks round the room | mx/Looking_Around_idle | HAVE |
| Hale | holds the cap out to Sailor 1 | ual/Counter_Give | HAVE |
| Second officer | at the door, hands behind the back | mx/Idle_Transition | HAVE |
| Sailor 1 | snaps up straight, salutes, points at the hero | mx/Salute, Pointing | HAVE |
| Hero | holds out the release paper | the arm by IK, the paper attached | CODE |
| Hale | reads it, twice; hands it back | mx/Standing_W_Briefcase_Idle (the paper attached), ual/Counter_Give | HAVE |
| Hale | the smallest nod | mx/Acknowledging | HAVE |
| Officers | walk the sailors out, a hand on each back | mx/Restrain (light), crowd walk | HAVE |
| Hale | at the door, turns the head back once | mx/Cocky_Head_Turn | HAVE |
| Pigeon | hops aside on the step | bird: hop | ART |

*The door. Two Shore Patrol officers in white with armbands. In front, LT. HALE, clipboard, a look round the room
that misses nothing. The jukebox plays on into the quiet.*
1.4-043a  HALE  [dry, loud enough] Evening. [short pause] Petty Officer Brandt. [deadpan] You're wet.
*Sailor 1 snaps up straight.* (mx/Salute)
1.4-043b  SAILOR 1  [suddenly sober, standing straight] Ma'am! / Sir! [short pause, pointing at the hero] My buddy bought me a drink, ma'am! / sir!
1.4-043c  HALE  [to the hero, curious] Did they. [short pause] Thank you. [short pause] That's usually my job. Name?
*The hero holds out the release paper. Hale reads it. Reads it again.* (mx/Standing_W_Briefcase_Idle)
1.4-043d  HALE  [straight face] "Alien." [short pause] ...Right. [softer, almost amused] Welcome to Coronado, Alien. Stay out of trouble.
*They take the sailors out. At the door, Hale looks back once.* (mx/Cocky_Head_Turn)

**Fight.** Three sailors, then two more off the bar stools. Fists first. The bartender's baseball bat is under the
bar: vault the bar for it. Chairs break. {H} gets up on a middle table with a round tray and hits anything in
white. People film. The jukebox lights flash with every hit. Then blue light through the window: two stars.

| Who | Does | Clip | From |
|---|---|---|---|
| Hero | fists | lab Fight_Idle, Fight_Cross, Fight_Hook_Lead, Fight_Hook_Rear, Fight_Combo, Fight_Jab_Elbow, the Fight_Hit set | HAVE |
| Hero | vaults the bar | lab Vault_1_Hand | HAVE |
| Hero | swings the bat (the bat attached; the melee hold still to be built) | Baseball Hit | MIX |
| Sailors | fight | mx/Fighting_Idle, Punching, Hook, Taunt | HAVE |
| Sailors | hit, go down | mx/Head_Hit, Big_Hit_To_Head, Hit_To_Body, Knocked_Out, Knocked_Out_2, Fall_Flat, Stunned | HAVE |
| Sailor 2 | both hands to the face: the nose | mx/Spat_In_Face | HAVE |
| Two more | off the bar stools | mx/Sit_To_Stand, Fistfight_Taunt | HAVE |
| {H} | on a table, swings the tray in wide flat arcs | KM_Swing_Wide: a person standing on a table swings one arm in wide flat arcs at people below | KIM |
| Bartender | ducks, then shouts over the bar | ual/Surprise, mx/Yelling | HAVE |
| Crowd | films, cheers | crowd film, mx/Cheering, Fist_Pump | HAVE |
| Chairs, glasses | break | breakables | PROP |
| Blue light | through the window, on the walls | the light | CODE |

1.4-044  SAILOR 1  [roaring] Get 'em!
1.4-045  SAILOR 2  [hit, groaning] Ow! My nose! My NOSE!
1.4-046  SAILOR 3  [shouting] Somebody grab the... [hit] OOF!
1.4-047  {H}  [on the table, swinging a tray, shouting] Not! My! Friend! / Not! My! Flatmate!
1.4-048  BARTENDER  [shouting] Not the jukebox! [short pause] NOT THE JUKEBOX!
1.4-049  WALLA  [excited] Fight! Film it! Oh my God!
*Blue light through the window. Two stars.*
1.4-050  SFX  A siren whoop, outside. Car doors.

### 1.4.07  CUT 1.4-4  Back Door (20 s, only after a fight)
**INT. THE CROWN & ANCHOR, THE BACK WALL. NIGHT.** (`pb_hs_b4`; the pub has no kitchen)

Blue and red light washes over the room from the front window: broken chairs, a sailor asleep under a table, the
dartboard hanging crooked. The jukebox still glows and still plays. {H} is at the back door past it, holding it
open with one foot, a split lip, the tray still in one hand. Outside the door, the dark, a fence, and on its top a
pigeon.

**Camera.** Wide from the bar down the wrecked room to the back wall, the blue light sweeping. Over {H}'s shoulder
at the door: the hero running at the camera. Outside, low: the hero comes out past {H} into the dark, the pigeon on
the fence above.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| {H} | pushes the back door open, holds it with a foot | lab Open_Door_Outwards | HAVE |
| {H} | shouts, points out into the dark | mx/Yelling_Out, Pointing | HAVE |
| Hero | runs out of the door | lab KM_Run | HAVE |
| Sailor on the floor | out cold | mx/Fallen_Idle | HAVE |
| Blue light | sweeps the room | the light | CODE |
| Pigeon | on the fence, head turns to the hero | bird: head turn | ART |

1.4-051  {H}  [urgent, shouting] Not you! You can't! RUN! [short pause] I'll see you at home!

### 1.4.08  PLAY  The gardens
**EXT. THE BACK GARDENS OF THE HILL ROWS, FROM AMBER AVENUE UP TO 10TH STREET. NIGHT.** (to the hero's own back gate, home `n_hs_b6_tenth`)

After a fight. (After the talk, the hero just walks home up 10th St.)

Three hundred metres up the hill in the dark. Wooden fences, lawns grey in the moonlight, kitchen windows lit
yellow, the blue flicker of a TV. Sheds with tin roofs. A washing line with white sheets moving in the wind. A dog
barks two gardens over. Behind, torch beams swing over the fences and a radio crackles. Then the drop into the
back alley, and the garages, and the hero's own gate. On a shed roof ridge, a crow sits in the torchlight and does
not fly.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | runs, vaults fences | lab KM_Run, Vault_1_Hand, Vault_2_Hands, KM_Jump_Over | HAVE |
| Hero | up onto a shed roof, along a fence top | lab Running_Jump_Climb, KM_Climb_Up, KM_Beam_Walk | HAVE |
| Hero | under the washing line | lab KM_Crouch_Walk | HAVE |
| Hero | the drop into the alley | lab Hard_Landing, KM_Land_Roll | HAVE |
| Hero | hides behind the last shed, looks round it | lab Crouch_Cover_Idle, Crouch_Look_Around_Corner | HAVE |
| Police (two) | run, look round, give up | mx/Look_Behind_Run, Looking, Wiping_Sweat; ual/Idle_Tired_Loop | HAVE |
| Police | the torch, aimed like a pistol | the torch by IK | CODE |
| Police | into the radio on the shoulder | mx/Talking_On_A_Cell_Phone (the radio) | HAVE |
| Hale | walks slowly round the shed, the torch up | crowd walk, the torch by IK | HAVE, CODE |
| Hale | stands over the hero; the torch goes down | mx/Looking, Acknowledging; the torch by IK | HAVE, CODE |
| Hale | as the hero goes, turns the head | mx/Cocky_Head_Turn | HAVE |
| Sheets | move on the line | cloth in the wind | CODE |
| Crow | on the shed ridge, head follows the hero | bird: perch idle, head turn | ART |

**Play.** Free-run up the hill to the back gate: fence, lawn, a shed roof, a washing line, a drop into the alley,
the garage. Then hide in the dark until the two stars go out. Home with no arrest is gold (with five sailors down).

1.4-052  POLICE  [shouting, torch] Police! Stop! [short pause] Stop right there!
1.4-053  POLICE  [panting, giving up] ...Lost 'em. [short pause] [into a radio] Suspect on foot, heading... [sighs] ...somewhere.
*Behind the last shed, a second torch: white uniform, an armband. LT. HALE, Shore Patrol, here for the sailors,
finds the hero crouched in the dark. The torch stays on the hero's face. A long second. The crow on the shed roof
above them does not move.* (crowd walk, mx/Looking; the torch CODE)
1.4-053a  HALE  [quiet, dry] Shore Patrol. [short pause] You put three of my sailors on the floor.
1.4-053b  YOU  [whispers] Sorry.
1.4-053c  HALE  [a breath of a laugh] They had it coming. [short pause] I didn't see you. [short pause] Go.
*The torch goes down to the grass. Click: it goes off. In the dark the armband still catches the kitchen light.* (mx/Acknowledging; the torch CODE)
1.4-053d  HALE  [as the hero goes, almost to themself] ...Not bad.
(Hale's name is on the armband in the torchlight: the hero knows it, Hale does not know the hero's. Yet.)
(POLICE: the GUARD's voice actor, a different read; he is not in this scene.)

### 1.4.09  CUT 1.4-5  Good Night (20 s)
**INT. 15 TENTH STREET, THE HALL AND THE STAIRS. NEAR MIDNIGHT.** (home)

The house is dark but for the lamp in the hall. The hero is on the bottom stair. The front door opens and {H} comes
in, hair everywhere, a split lip, a huge grin, the shirt the hero borrowed now has someone else's beer on it. {H}
rolls the neck like a boxer after a fight. Up the sixteen steps, the landing window; on the gutter outside it, a
pigeon, black against the streetlight.

**Camera.** Wide from the top of the stairs down into the hall: the door opens. Over the hero's shoulder: {H} in the
lamplight. Low on the stairs: the hero goes up, {H} at the bottom calling after. Last, the landing window and the
pigeon on the gutter.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| CAPTION | Two hours later... | UI | CODE |
| {H} | in at the front door | lab Opening_Door_Inwards | HAVE |
| {H} | rolls the neck, grins, talks | mx/Neck_Stretching, Talking_3 | HAVE |
| {H} | waves good night from the bottom stair | mx/Waving | HAVE |
| {H} | "That. Was. AMAZING.": a small fist pump | mx/Fist_Pump | HAVE |
| Hero | goes up the stairs | lab Ascending Stairs | HAVE |
| Pigeon | on the gutter, head turned to the window | bird: perch idle, head turn | ART |

1.4-054  CAPTION  Two hours later... `(old)`
*The hall. {H} comes in with a split lip and a huge grin.* (mx/Neck_Stretching)
1.4-055  {H}  [laughing, then mock serious] Wow, it's late! You start work tomorrow. `(old)`
1.4-056  YOU  [tired, happy] OK. Good night! `(old pattern)`
After the talk route, {H} adds, on the stairs:
1.4-057  {H}  [impressed] "It's on me." [laughs] Where did you learn that?
After the fight route:
1.4-058  {H}  [whispering, gleeful] That. Was. AMAZING.
*Through the landing window, on the gutter, a pigeon.*

**After.** The bat (both routes): after a fight, the bartender never asks for it back. After the talk, it is
leaning by the hero's back gate in the morning with a note: *"In case. Sailors."*

---

### Clips this part needs

**B4** (Batch 4, on the Drive, to bake for the hero): Fist Pump; Hands Forward Gesture; Disappointed; Shove
Reaction; Sitting talking; Sitting Thumbs Up; Hand Raising; Talking (1); Paddling (the swim stand-in); Knocked Out
(1); Laying Idle; Light Hit To Head; Agreeing; Arm Gesture.

**MIX** (Mixamo, to download on Yasin's PC):
- *Walking Backwards*, fitted to the crowd figures: {F} walking off up the beach (1.3.08).
- *Baseball Hit*: the hero's swing with the bartender's bat in the fight (1.4.06), the bat attached.

**KIM** (Kimodo takes):
- `KM_Tray_Walk`: a person walks carefully holding both forearms flat in front at waist height. **NEW** (the tray
  in 1.3.03; also any waiter, any carried plate).
- `KM_Shy_Look_Away`: a person looks down shyly and rubs the back of the neck with one hand. **NEW** (the hero's
  *"I like you."*; reusable in every love scene).
- `KM_Swing_Wide`: a person standing on a table swings one arm in wide flat arcs at people below. **NEW** ({H} and
  the tray in the fight).
- `KM_Throw_Keys`: a person tosses a small object underhand to someone a few steps away (the shirt; every dart).
- `KM_Write_Notebook`: a small person holds one palm flat like a notebook and writes on it quickly with the other
  hand ({F} writing on the hero's hand; {H} on a hand and a napkin; Dani's beer mat).
- `KM_Sign_Here`: a big friendly man leans over a table and taps it three times with one finger (Dani taps the beer
  mat).
- `KM_Hands_Up`: a frightened person slowly raises both open hands above the head and stands still (*"Sorry!"*).
- `KM_Pool_Shot`: a person leans low over a table and pushes one arm forward sharply (the sailors at the pool table).
- `KM_Swim_Crawl`: a person swims front crawl with strong arm strokes (the hero, {F}, the swimmers).

---

## 1.5 RISE AND SHINE

(This script plays the first job at 6 Seven `ss_hs_b6`, as the cashier. At the other first jobs the same beats play
in that room, and the lines with *cashier* in them change to the job picked.)

### 1.5.01  CUT  Bed (8 s)
**INT. 15 TENTH STREET, THE ATTIC, THE HERO'S ROOM. NIGHT.** (home, `n_hs_b6_tenth`, the guest room)

The attic room after the bar. One lamp on, low and yellow. The ceiling slopes down over the bed. The hero's jacket
drops on the floor, one shoe, then the other. The house creaks and settles. Outside the small attic window the
street lamp hums, and on the gutter above it a pigeon sits with its head turned to the glass.

**Camera.** Wide from the doorway, the bed under the slope. Hold as the hero falls in.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks in, kicks off the shoes, falls face down on the bed | lab KM_Walk, KM_Stop_Walk; KM_Fall_Onto_Bed: a tired person falls forward face down onto a bed and lies still | HAVE, KIM |
| Hero | rolls onto the back, one arm over the eyes | Sleeping Idle | B4 |
| Pigeon | sits on the gutter, head turned to the window | bird: perch idle, head turn | ART |

1.5-001  ALAN / ELLEN  [tired, lying down] What a night! Tomorrow is my first day at work. Time for bed. `(old)`
*The lamp clicks off. Dark. The pigeon does not move.*

### 1.5.02  CUT 1.5-1  Beep (25 s)
**INT. THE ATTIC ROOM, THEN THE KITCHEN-DINER. MORNING.** (home, `n_hs_b6_tenth`)

Grey-blue morning light through the attic window. A cheap black clock on the floor by the bed, its red numbers
flashing. A hand comes out from under the blanket and hunts for it. Downstairs the kitchen-diner is bright and
warm: sun on the table, a coffee pot steaming, the radio low. {H} stands at the counter in socks with two mugs.
After the fight in 1.4 {H} has a black eye and is proud of it. On the fence outside the kitchen window, a pigeon.
(After the talk route of 1.4, the bartender's bat leans by the back gate with its note, *"In case. Sailors."*,
seen through the window.)

**Camera.** Close on the clock, low on the floor, the hand coming into the frame. Wide on the bed as the hero sits
up. Cut to the kitchen: wide from the hall door, {H} at the counter, the hero coming in behind. Over {H}'s
shoulder onto the hero for the answers.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | asleep; a hand finds the clock and slaps it | Sleeping Idle; the arm to the clock | B4, CODE |
| Hero | sits up fast, then stretches | Situp To Idle, Arm Stretching | B4 |
| Hero | comes down into the kitchen, sits at the table | lab KM_Stairs_Walk_Down, KM_Walk, Stand_To_Sit, Sitting_Idle | HAVE |
| {H} | talks with both hands, a mug in one | mx/Talking_2, Hands_Forward_Gesture | HAVE |
| {H} | puts a mug in front of the hero | ual/Counter_Give | HAVE |
| {H} | big thumbs up at the door, waving the hero off | mx/Waving_2 | HAVE |
| Pigeon | on the kitchen fence, head turning to follow the hero | bird: head turn | ART |
| Clock | flashing red numbers | the clock face | CODE |

1.5-002  SFX  Beep! Beep! Beep!
1.5-003  CAPTION  Beep! Beep! Beep! `(old)`
*A hand finds the clock.* (Sleeping Idle, Situp To Idle)
1.5-003a  SFX  A slap on the clock. It keeps beeping. A second slap. It stops.
1.5-004  ALAN / ELLEN  [groggy] Oh! What time is it? `(old)`
1.5-005  YOU  [alarmed] It's seven o'clock! Time to get up. `(old)`
After a bar fight it is ten past eight, and the line is one word:
1.5-006  ALAN / ELLEN  [panicking] LATE!
*The hero is out of bed in one move, one leg in the jeans.* (Situp To Idle)
*The kitchen. {H} with coffee, and a black eye if there was a fight.* (mx/Talking_2)
1.5-007  {H}  [cheerful] Good morning! How do you feel today? `(old)`
1.5-008  YOU  [yawning] A bit tired, but I'm OK! `(old)`
1.5-009  {H}  [pushing a mug across] What time do you start work? `(old)`
1.5-010  YOU  I start at nine o'clock. `(old pattern)`
1.5-011  {H}  [curious] How do you get there? `(old)`
1.5-012  YOU  I usually take the bus. / I usually walk. It's good exercise! / I sometimes take a taxi. `(old)`
*{H} walks the hero to the door, both hands on the hero's back.* (mx/Waving_2)
1.5-013  {H}  [warmly] Have a great first day! Good luck! `(old)`

### 1.5.03  PLAY  The way to work
**EXT. 10TH ST, AMBER AVE (THE HIGH STREET), AMBER AT 7TH. MORNING.** (the streets; the bus stop on Amber between
9th and 10th; the construction site `c_se`)

A bright, busy morning. School children far off, a delivery van double parked, sprinklers on the lawns of 10th St.
6 Seven is one street down the hill, but today the island is in the way. At the construction site on Amber at 7th,
the rolling gate is open, cones and k-rails block the road, and a worker in a hard hat waves a STOP sign. At the
bus stop the first bus is packed to the doors. Further along Amber a cyclist is down by the kerb, the bike's front
wheel still spinning. Gulls on the lamp posts, a crow on the site fence.

**Camera.** The player's camera. When the bus pulls in, a short look from the stop at the faces pressed to the
glass.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks, runs, takes any vehicle | the lab's movement set; lab Entering_Car, Exiting_Car | HAVE |
| Worker | waves the STOP sign, points the way round | mx/Waving_2, Pointing | HAVE |
| Bus driver | does not stop, shakes his head through the door | mx/Sitting_Idle, sitting_Pointing; the bus drives on | HAVE, CODE |
| Bus | full, does not open | traffic hook: drive past the stop | CODE |
| Cyclist | on the ground, holding a knee | mx/Fallen_Idle | HAVE |
| Hero | kneels by the cyclist, gives a hand | Kneeling; the hands joined | B4, CODE |
| Cyclist | gets up with the hero's help, thanks them | mx/Getting_Up, Thankful | HAVE |
| Crow | on the site fence, head turning | bird: head turn | ART |

**Play.** The clock is on screen, 07:00 to 09:00 (or from 08:10 after a fight). The player gets to 6 Seven any way
they like: on foot through the back gardens, round by the bus, a bike, a borrowed car. The road by the site is shut,
the first bus is full, the cyclist is down. Helping costs thirty seconds and gives a gold line. It ends at 6 Seven's
door: before nine is early, after nine is late.
1.5-014  WORKER  [waving a stop sign] Road's closed! Go round! [pointing] Go round!
1.5-015  BUS DRIVER  [through the door, not stopping] Full! Next one!
1.5-016  CYCLIST  [on the ground, groaning] I'm OK... [short pause] I'm not OK.
(Help the cyclist up: thirty seconds, a gold line: *"Take it easy."* Leave them: nothing.)
1.5-016a  CYCLIST  [on their feet, wincing, grateful] Thank you! [short pause] Take it easy!
(CYCLIST: Sam's voice actor, a different read; Sam is not in this scene.)

### 1.5.04  CUT 1.5-2  The Rules (40 s)
**INT. 6 SEVEN, NINTH STREET. 9 A.M.** (`ss_hs_b6`, the old Hilltop Market under the cream flats)

The shop is clean, bright and cold. White tiles worn grey in the paths people walk. From the door: the clerk's
counter on the right between the windows, facing in, the till on it, a PAY HERE sign over it, the cigarettes in
their cabinet behind. The coffee and the roller grill on the right wall, hot dogs turning, the donut rack beside
them. Four aisles of shelves under their signs. The cold drinks glowing along the back wall. The ice by the left
wall. The navy partition at the back right with its STAFF door. A security mirror high in the back-left corner,
showing everything small and round. The lottery stand and the ATM by the door. Outside, on the shop's blue sign,
a pigeon. MR. DUNN stands just inside the door with a clipboard, sixty, grey, his shirt tucked in hard. SAM is
behind the counter, twenty-two, the 6 Seven uniform a size too big, hands not sure where to go.

**Camera.** Wide from the door as the hero comes in, Mr. Dunn in the left of the frame. Over Mr. Dunn's shoulder
onto the hero. Wide on the counter for Sam. Low from the floor for the four rules: his four fingers going up one by
one, the aisles behind him.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | comes in through the door, stops | lab Opening_Door_Inwards, KM_Stop_Walk, Standing_Idle | HAVE |
| Mr. Dunn | greets, clipboard on his arm | mx/Standing_Greeting, Standing_W_Briefcase_Idle (the clipboard attached) | HAVE |
| Mr. Dunn | checks the time, writes it down (late) | KM_Write_Notebook (the clipboard and pen attached) | KIM |
| Mr. Dunn | points at Sam | mx/Pointing | HAVE |
| Sam | a quick nervous wave, then a handshake | mx/Waving_3, Shaking_Hands_1 | HAVE |
| Hero | shakes Sam's hand | Shaking Hands 2 | B4 |
| Mr. Dunn | four rules on four fingers | mx/Counting | HAVE |
| Mr. Dunn | walks off down the aisles | mx/Walking | HAVE |
| Sam | leans in and whispers | mx/Telling_A_Secret | HAVE |
| Hero | nods | Acknowledging | B4 |
| Pigeon | on the 6 Seven sign outside, seen through the window | bird: perch idle | ART |

1.5-017  MR. DUNN  [brisk] Good morning! Welcome to your first day! `(old)`
1.5-018  YOU  Good morning! I'm ready. `(old)`
Early:
1.5-019  MR. DUNN  [approving] You're early! Very good. `(old)`
Late:
1.5-020  MR. DUNN  [cold] You're late! We start at nine o'clock. `(old pattern)`
1.5-021  YOU  [embarrassed] I'm sorry! It won't happen again. `(old)`
*He writes it down. The pen scratches for a long time.* (KM_Write_Notebook)
1.5-022  MR. DUNN  This is Sam. Sam works here too. `(old pattern)`
1.5-023  SAM  [nervous, friendly] Hi! I'm Sam. Nice to meet you! `(old pattern)`
*Sam's hand comes out too fast. They shake.* (mx/Shaking_Hands_1; Shaking Hands 2)
1.5-024  MR. DUNN  [counting on fingers] OK, listen. Wash your hands. Put on your name badge. Smile at the customers. And don't use your phone at work! `(old)`
*He walks off down aisle two without looking back.* (mx/Walking)
1.5-025  SAM  [whispers] He means the phone one. [short pause] He really means the phone one.

### 1.5.05  PLAY  Do it
**INT. 6 SEVEN, THE STOCK ROOM AND THE COUNTER. MORNING.** (`ss_hs_b6`)

Through the STAFF door, the stock room: grey concrete floor, one cold white light, the pallet racking along the
back, a stack of boxes, one box open on the floor, a shelf of cleaning things on the wall. The staff sink in the
corner with a cracked bar of soap. By the STAFF door, on its hook, the name badge. It says ALAN / ELLEN. Somebody
has crossed out ALIEN above it in black pen. Back in the shop, the first customer at the till: a man in shorts with
a large coffee and a newspaper. Mr. Dunn at the end of aisle three, pricing cans, watching in the security mirror.

**Camera.** The player's camera. A short look at the badge when the player picks it up.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | washes the hands at the staff sink | KM_Wash_Hands: a person stands at a sink and rubs both hands together under running water then shakes them dry | KIM |
| Hero | takes the badge off the hook and pins it on | lab KM_Pick_Bag (the badge attached), the pin | HAVE, CODE |
| Hero | behind the counter, hands on the till | lab Standing_Idle; hands on the till by IK | HAVE, CODE |
| Customer | waits, then pays | mx/Idle_Transition, ual/Counter_Give | HAVE |
| Hero | answers the phone, or looks at it and puts it away | lab Male_Talking_On_The_Cell_Phone, Texting_While_Standing | HAVE |
| Mr. Dunn | pricing cans, then points sharply / nods | ual/Counter_Show, mx/Pointing, Sarcastic_Head_Nod | HAVE |

**Play.** Three orders, in any order: wash the hands, put on the badge, smile at the customer (the smile is a
button and the line *"Hello!"* to the customer). Then the phone rings in the hero's pocket. Answer it, or let it
ring. Doing all four rules with no reminder is gold.
1.5-026  CAPTION  Sal is calling...
Answer it:
1.5-027  MR. DUNN  [from across the shop, sharp] No! Don't use your phone at work. `(old)`
Let it ring:
1.5-028  MR. DUNN  [nodding] Good. Let's start! `(old)`
Sal's voicemail, heard later:
1.5-029  SAL  [voicemail, fast] Buddy! Did you get the job? Call me! [short pause] Or don't, you're working! Good! [laughs] Bye!

### 1.5.06  PLAY  The shift
**INT. 6 SEVEN, THE COUNTER. THE DAY GOES BY.** (`ss_hs_b6`)

The light through the front windows moves across the floor, white, then yellow. The roller grill turns. People come
and go: a nurse at the end of a night shift, two builders, a mother with a child on her hip, a teenager counting
coins. The bell over the door rings and rings. Sam stacks cups beside the hero and gives small thumbs up. On the
lottery stand outside the window, a gull.

**Camera.** The player's camera behind the counter, looking over the till at the queue. The minigames frame the
counter top.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | at the till | lab Standing_Idle; hands by IK | HAVE, CODE |
| Things on the counter | slide along the counter (conveyor) | the items | PROP |
| Customers | queue, wait, check phones, pay | mx/Idle_Transition, Looking_Around_idle, Texting_While_Standing; ual/Counter_Give | HAVE |
| Sam | stacks cups, a small fist pump after a good round | ual/Counter_Idle_Loop, mx/Fist_Pump | HAVE |
| Gull | on the lottery stand outside | bird: perch idle | ART |

**Play.** Two of the old job minigames on this job's own words (`data/jobs/minigames.json`), voice only, as they
were. For the cashier, at 6 Seven's till: **conveyor** (things slide along the counter; name the one in the frame:
*"a large cup"*) and **spot the problem** (nine things on the counter; tap the wrong one and say it: *"The cup is
dirty."*). Their lines are in the old data and are recorded from there. Both flawless is gold.
Customers, between the games:
1.5-030  WALLA  [customer, impatient] Is this line open? / [customer, kind] Take your time, honey. / [customer] Do you have bags?
1.5-031  SAM  [whispers, encouraging, after a good round] You're good at this!

### 1.5.07  CUT 1.5-3  Hey! (10 s)
**INT. 6 SEVEN. AFTERNOON.** (`ss_hs_b6`)

A slow moment. Sam is at the till. A man in a long brown coat on a hot day, the SHOPLIFTER, thirty-five, comes out
of the back right corner fast, both arms holding his coat closed. Behind him the lid of the chest freezer by the
right wall is still up, cold mist rolling out over the edge. In the round security mirror we see it all, small and
bent. Through the window, on a balcony rail of the flats above, a pigeon.

**Camera.** Wide from behind the counter, Sam in the foreground, the man crossing the frame to the door. A quick
shot of the security mirror: the open freezer, the man, Sam. The door bangs; the camera stays on the bell over it,
still ringing.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Shoplifter | walks fast to the door, then runs | mx/Sneaking_Forward, Look_Behind_Run, Running_Away_Scared | HAVE |
| Sam | sees it, steps out, shouts and points | mx/Yelling_Out, Pointing_Forward | HAVE |
| Hero | turns and runs | lab Turn_To_Running, Sprint | HAVE |
| Freezer lid | up, mist rolling out | the freezer | PROP |
| Pigeon | on a balcony rail above the door | bird: head turn | ART |

1.5-032  SAM  [shouting] Hey! [louder] HEY!
1.5-033  SHOPLIFTER  [scared, already running] Oh, no no no...
*He runs.* (mx/Running_Away_Scared)

### 1.5.08  PLAY  The thief
**EXT. NINTH STREET, THE FLATS OVER 6 SEVEN, THEIR BACK YARD. AFTERNOON.** (`apt_stucco3_cream`: the balconies on
the 9th St side; the back yard with its clothesline, picnic table and dumpster)

Hot, bright, the cream stucco glowing. Out of 6 Seven's door onto Ninth. Above the shop's blue sign the balconies of
the flats go up in a stack: iron rails, flower pots, a bike, a barbecue, a tomato plant in a bucket, washing on a
rail. The shoplifter jumps for the first rail and goes up, rail to rail. People come out on their balconies to
look. Cut him off up there and he comes back down and runs for the flats' back yard: sheets on the clothesline, a
picnic table with an ashtray, a green dumpster with its lid half open. Pigeons lift off the dumpster as they run
past, and settle again behind them.

**Camera.** The player's camera. When the shoplifter hangs off a rail, the camera swings out over the street to
show the drop. When he is caught, a short wide from the yard.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | the run, up the rails and along them | lab Sprint, Running_Jump_Climb, Jump_To_Braced_Hang, Braced_Hang_To_Crouch, KM_Climb_Up, KM_Ledge_Sidle_Left, Vault_1_Hand | HAVE |
| Hero | down again: over a rail and drop, land | lab Climbing_Down, Hard_Landing, KM_Land_Roll | HAVE |
| Hero | the back yard: under the line, over the table | lab KM_Crouch_Walk, Vault_2_Hands, KM_Jump_Over | HAVE |
| Hero | shoves him (both hands) | lab Fight_Cross, the hands opened by IK | HAVE, CODE |
| Hero | shouts | Yelling Out | B4 |
| Hero | calls for help instead | lab Male_Talking_On_The_Cell_Phone | HAVE |
| Shoplifter | climbs, rail to rail | mx/Jump_To_Hang, Climbing_single, Start_Climbing_Ladder, Climbing_ladder_slow, Climbing_To_Top_ladder | HAVE |
| Shoplifter | hangs off a rail, legs kicking | mx/Hanging_Idle | HAVE |
| Shoplifter | comes down, runs, looks back | mx/Climbing_Down_ladder, Jumping_soft_landing, Run_Look_Back | HAVE |
| Shoplifter | over the picnic table, round the dumpster | mx/Vault_Over_Box_to_Cover, Jogging_Stumble | HAVE |
| Shoplifter | shoved: goes down | mx/Shove_Reaction_2, Fall_Flat | HAVE |
| Shoplifter | shouted at: freezes, hands up | mx/Stunned, KM_Hands_Up (the things let go on the first frame) | HAVE, KIM |
| Neighbours | on their balconies, shouting, filming | mx/Yelling, Texting_While_Standing; crowd A_STARE | HAVE |
| Police (call route) | a patrol car pulls up; an officer takes him | traffic hook: drive to a point; mx/Restrain | CODE, HAVE |
| Wine, pizza | dropped: one bottle breaks, one rolls | the props | PROP |
| Pigeons | lift off the dumpster and settle again | bird: take off, land | ART |

**Play.** A chase. The shoplifter has a head start and two routes: up the street-side balconies, rail to rail, or
(if the hero gets above him) back down and out through the flats' back yard. Shove him, or shout. Or stop, take out
the phone and call for help: a patrol car comes, and the chase ends without the hero. Caught by the hero is gold.
1.5-034  YOU  [shouting] Stop!
*He drops it: two bottles of wine and a frozen pizza.* (mx/Stunned, KM_Hands_Up)
1.5-034a  SFX  One bottle smashes. The other rolls away and does not break. The pizza lands flat.
1.5-035  SHOPLIFTER  [panting, hands up] OK! OK! [miserable] It's just pizza, man...
Shoplifter barks during the chase:
1.5-036  SHOPLIFTER  [panting] Leave me alone!
1.5-037  SHOPLIFTER  [panting, amazed] Are you... are you serious? It's PIZZA!
1.5-038  SHOPLIFTER  [hanging off a balcony, scared] Don't! Don't! I'll fall!
Neighbours on the balconies, as the chase goes past:
1.5-038a  WALLA  [old woman, furious] My tomatoes! / [man, laughing, filming] Go, go, go! / [child, thrilled] Mom! Mom, look!
Call for help instead (the phone): a patrol car comes, and Mr. Dunn is less impressed.
Back at the shop, if the hero caught him:
*Sam is in the doorway with the broom, as if the broom would have helped.* (mx/Looking, Agreeing)
1.5-039  SAM  [amazed] You are fast. [short pause] You are SO fast.

### 1.5.09  CUT 1.5-4  See You Tomorrow (20 s)
**INT. 6 SEVEN, THE STANDARD OFFICE BEHIND THE STAFF DOOR. 5 P.M.** (`ss_hs_b6`; the standard office, `PLACES.md`
section 4)

Through the STAFF door and the stock room, the office: small and too warm. A desk with a computer and piles of
papers, the boss's chair and one for the hero, a filing cabinet with a dent in it, the window with its blind down,
the staff noticeboard (RULES, the rota with the hero's name written in at the bottom), a wall clock at five, a
plant that needs water. Late sun comes through the blind in lines. On the blind, the shadow of a bird on the sill
outside. Mr. Dunn behind the desk, an envelope in front of him. Sam in the doorway with a mop.

**Camera.** Wide from the doorway past Sam's shoulder: Mr. Dunn, the desk, the hero in the chair. Close on the
desk as the envelope slides across. Then cut to home: wide from the attic door, the bed.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sits in the chair | lab Stand_To_Sit, Sitting_Idle | HAVE |
| Mr. Dunn | at the desk; slides the envelope across | mx/Seated_table_Idle, ual/Counter_Give | HAVE |
| Mr. Dunn | writes a note and clips it to the envelope (caught route) | KM_Write_Notebook | KIM |
| Hero | takes it, stands, thanks him | lab KM_Pick_Bag (the envelope attached), Sit_To_Stand; Thankful | HAVE, B4 |
| Sam | waves from the door, the mop in the other hand | mx/Waving_2 | HAVE |
| Hero | home: falls onto the bed | KM_Fall_Onto_Bed | KIM |
| Bird | its shadow on the blind | bird: perch idle | ART |

1.5-040  MR. DUNN  [almost smiling] Good job today! You earned 152 dollars. See you tomorrow at nine! `(old pattern)`
If the hero caught the thief:
1.5-041  MR. DUNN  [gruff, adding a note to the envelope] And... [clears throat] a little extra. For the pizza.
If the hero called for help:
1.5-041a  MR. DUNN  [flat] The police were very nice. [short pause] They ate a donut.
1.5-042  YOU  Thank you! See you tomorrow! `(old)`
1.5-043  SAM  [waving] Bye! See you tomorrow! `(old)`
*Home. The hero falls onto the bed, the envelope still in one hand.* (KM_Fall_Onto_Bed)
1.5-044  ALAN / ELLEN  [exhausted] What a long day! I'm so tired. I'm going to bed. `(old)`

---

## 1.6 ONLY YOU

### 1.6.01  CUT 1.6-1  Green (50 s)
**INT. / EXT. 15 TENTH STREET: THE ATTIC ROOM, 10TH ST, THE LANDING. 03:00.** (home, `n_hs_b6_tenth`, the guest
room)

The attic room in the dark. Blue night through the small window. The envelope on the floor. A glass of water on
the chair by the bed. Then: a thin green line under the door, bright as a wire. A low hum starts, so low it is
felt more than heard. Rings move on the water in the glass. The glass starts to tick against the chair. Outside,
10th St is empty: parked cars, a cat on a wall, every street lamp flickering at the same time. Over the brick
house, very high, something round and dark covers the stars. On the window sill, three pigeons in a row, looking
in. Then the roof opens. Green light pours down. Afterwards: the bed empty, the blanket still floating down.
Across the landing, at {H}'s locked door, the little red light of a tape recorder glows in the keyhole.

**Camera.** Close on the glass of water, the rings on it, the hum. Wide on the bed from the foot, the hero asleep,
the green line under the door. Low from the street: the house, the dark shape above it, the lamps flickering. From
the ceiling straight down onto the hero, as the ceiling opens around the camera like an eye and the hero rises
towards it. Last: the landing, slow push onto {H}'s door.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | asleep, then wakes | Sleeping Idle | B4 |
| Hero | tries to sit up and cannot | KM_Cant_Move_Bed | KIM |
| Hero | rises off the bed, stiff, into the light | KM_Float_Up | KIM |
| Glass of water | rings on the water, then rattles on the chair | the glass, a water shader | PROP |
| Three pigeons | in a row on the sill; their eyes go green, all three | bird: perch idle, eye goes green, no blink | ART |
| The roof | the tiles slide back and the roof opens like an eye | the roof, opening | ART |
| The ship | a dark round shape over the house, a green beam | the ship: hover, beam | ART |
| Street lamps | flicker together | the lights | CODE |
| Blanket | floats down onto the empty bed | cloth | CODE |
| Tape recorder | clicks on behind {H}'s door, its red light on | the recorder | PROP |

1.6-001  SFX  A hum, very low, rising. The glass of water rattling.
1.6-002  ALAN / ELLEN  [waking, scared] What's that light? [short pause, whispers] ...Who's there? `(old)`
*The hero tries to sit up.* (KM_Cant_Move_Bed)
1.6-003  ALAN / ELLEN  [straining, panicking] I can't move! `(old)`
*On the window sill outside, three pigeons in a row, watching. Their eyes, all three, go green.* (bird: eye goes green)
*The roof over the hero's room opens like an eye. The hero rises off the bed, stiff, into green light.* (KM_Float_Up)
1.6-004  SFX  The roof tiles sliding. A great soft whoosh upward. Then silence.
*The bed is empty. Across the landing, behind {H}'s locked door, the tape recorder clicks on by itself.* (PROP)
1.6-004a  SFX  A click. The hiss of a tape, running. Under the hiss, very faint, the hum.

### 1.6.02  PLAY  The goo
**INT. THE SHIP. NIGHT.** (a stage set, not on the map: `../PLACES.md` section 4)

**The ship, the stage set (built from this).**
- **The room.** One round room, 14 m across, under a low dome: 3.2 m high at the wall, 7 m at the centre. No
  corners anywhere. No door you can see: where Orla walks, the wall opens in a slit like a pair of lips and closes
  behind her with no seam.
- **The walls.** Warm white, soft, a little see-through, like the inside of an eggshell held up to a lamp. Thin ribs
  run up from the floor to the top of the dome, like the inside of a sea shell. There are no lamps: the light comes
  through the walls themselves, warm and even, and it breathes, a little brighter, a little dimmer, every eight
  seconds.
- **The floor.** White, smooth, not shiny. In the middle, a circle 6 m across, flush with the floor, with a hairline
  green ring round its edge. Closed, it is white like the rest. Open, it is clear glass, and under it is the island
  at night, a thousand metres down (the baked city, its real lights; the black sea round it).
- **The slab.** Where the hero wakes: a long, low white shape grown out of the floor by the wall, like a bench made
  of soap. It is 2.4 m long, made for Orla's body, so the hero lies in a dip far too long for them.
- **The table.** A round white table, 1.4 m across, shaped like a mushroom. It rises out of the floor when Orla
  needs it and sinks back after. It is at Orla's height, 1.3 m: chest high on the hero.
- **The seat.** A white bump that swells up from the floor under Orla when she sits. She never looks to check it is
  there.
- **Zib's stool.** A small grey three-legged stool, the only thing in the room that is not white, and the only
  thing that looks made by hand. Zib carries it everywhere and stands on it to reach things.
- **The porthole.** One round window high in the wall, 60 cm across, 2.6 m up: only Orla can look out without the
  stool. Through it: stars, a slice of moon. On its inner lip sits a pigeon. It never moves and never blinks.
  Nobody mentions it.
- **The wall screen.** Any part of the curved wall can show pictures: soft, green, as if they were under the shell.
- **Zib's clock.** On the wall opposite the slab: a wheel of three rings, 2 m across, set into the wall, each ring a
  slightly different white, with marks cut in it. Outer ring: months. Middle ring: days. Inner ring: hours. Set for
  their world, the hour ring has four hundred marks, crowded together like hair.
- **The niche.** In the wall left of the clock, a round door that opens like the iris of an eye, into a wet hollow:
  sand, green weed, sea water, bundles of old dollars.
- **Zib's things.** A small grey-green notebook with slightly wet pages and a thin stick to write with; the green
  ring of light, 40 cm across, held in both hands.
- **Sound.** A deep, soft hum, like a big fridge in another room. It moves up through the feet. A drip somewhere,
  never found. Zib's clicks and chirps.
- **Colour.** White and warm cream, and one green: the light, the ring, the screens, the line round the glass.
  Below, the island in orange and white lights and the black sea. Nothing red in the room until DAY 40.
- **Orla** (the old game's design): 2.10 m, thin as a lamp post, long arms, very long fingers. Slow: every clip
  slowed by a fifth. She turns her whole body to look at something, like a crane. She is always lit from above and
  behind, so her face is never clear. She never shouts. She is tired.
- **Zib** (the old game's design): 1.20 m, quick and light, six fingers on each hand, always holding something. Zib
  has no words: chirps, clicks, a squeak, a clap, a whistle.

The hero wakes on the slab. The room is warm and white and very quiet, except it is not quiet: the hero hears it
all as if under water. A tall one (ORLA) stands at the foot of the slab, talking. A small one (ZIB) stands on its
grey stool beside her, waving. The sound is thick, slow, wrong.

**Camera.** First person from here, the hero's eyes, as the old dream was: blurred at first, swimming, Orla a
tall shape against the light. The picture clears with the wet pop.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | lies on the slab, sits up | Laying Idle, Situp To Idle | B4 |
| Hero | shakes the head, then hits the side of the head three times | No; KM_Head_Tap: a person tilts the head to one side and hits the other side of the head three times with an open palm | B4, KIM |
| Orla | talks down at the hero, slow gestures | mx/Talking_3 slowed, Arm_Gesture | HAVE |
| Zib | waves from the stool, keeps waving | mx/Waving | HAVE |
| Pigeon | on the porthole's lip, still | bird: perch idle, no blink | ART |
| Picture and sound | blurred, under water; clear on the pop | a screen effect, a low-pass on the sound | CODE |

**Play.** The hero cannot hear. The player hits the side of the phone three times (the old move: three taps on
the phone's side, or the button). Each tap is a thump in the hero's head; the third one pops.
1.6-005  ORLA  [muffled, as if through jelly] Mmmf. Mmm mmmf mmm. `(old)`
1.6-006  ALAN / ELLEN  [shaking head, alarmed] I can't hear them. There is goo in my ears! `(old)`
*The player hits the side of the phone three times (the old move: three taps on the phone's side, or the
button).* (KM_Head_Tap)
1.6-007  SFX  Three thumps. A wet pop.
1.6-008  ALAN / ELLEN  [relieved] Ah! Now I can hear. `(old)`
*Something small and green drips out of the hero's ear onto the slab, and wriggles away under it.* (Goo: ART)
1.6-008a  ZIB  [a delighted squeak, pointing at the drip]

### 1.6.03  CUT 1.6-2  An Abduction (60 s)
**INT. THE SHIP, THE ROUND ROOM. NIGHT.** (the stage set)

Out of the hero's eyes and wide. The hero sits on the edge of the long slab, feet not touching the floor. Orla
begins a slow walk round the hero, all the way round, her shadow sliding over the white floor. Zib follows her
round with its stool, sets it down, climbs on, waves, climbs down, follows again. The walls breathe. On the
porthole's lip, the pigeon. When Orla says *"We can kill you,"* the wall light dims for one breath and comes back.

**Camera.** Wide and high from the dome: the round room, the slab, Orla's slow circle round the hero, Zib's stool
going round after her. Low behind the hero's back as Orla passes in front: her legs, her long hands, never her
face. Wide from the porthole for *"Only you."*, the pigeon's head in the corner of the frame.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | walks slowly round the hero | mx/Old_Man_Walk slowed, Arm_Gesture | HAVE |
| Orla | a small formal bow at her name | mx/Quick_Formal_Bow | HAVE |
| Orla | one long hand open to the room, then to the hero | mx/Hands_Forward_Gesture | HAVE |
| Zib | carries the stool, climbs on, waves, very excited | mx/Waving_4, Excited; the stool carried by IK | HAVE, CODE |
| Zib | two quick nods | mx/Sarcastic_Head_Nod, fast | HAVE |
| Hero | on the edge of the slab, looking round | Looking Around idle | B4 |
| Hero | flinches back at *"kill you"* | Terrified (the first second) | B4 |
| Walls | dim for one breath | the set's light | CODE |
| Pigeon | on the porthole's lip | bird: perch idle, no blink | ART |

1.6-009  ORLA  [slow, precise, tired] Good. Now you can hear us. I am Orla. This is Zib. `(old)`
1.6-010  ZIB  [happy chirp, waving]
1.6-011  YOU  [scared] Where am I? `(old)`
1.6-012  ORLA  [calm] You are on our ship. We are above the ocean. `(old)`
1.6-013  ORLA  [matter-of-fact] This is an abduction. We took you from your bed. `(old)`
1.6-014  ORLA  [a little offended] Forget your films. Hollywood is wrong about us. No lasers, no tests. `(old)`
1.6-015  ORLA  [proud, slow] We travelled forty light years to take you. [short pause] Only you. `(old)`
*Orla stops in front of the hero and bends down, very slowly, until her shadow covers them.* (mx/Quick_Formal_Bow)
1.6-016  ORLA  [pleasantly] We can kill you very easily. [short pause] But we don't want to. `(old)`
*The walls dim for one breath.* (CODE)
1.6-017  ORLA  [soothing] So relax, and do what we want. `(old)`
1.6-018  ZIB  [two quick clicks, nodding hard]

### 1.6.04  PLAY  The display of power
**INT. THE SHIP. NIGHT.** (the stage set)

All of it as the old game had it. The wall beside the slab lights up green: today's real date, the player's real
city, the phone's real name, in big soft letters under the shell. In a corner of the wall, small, a picture from
today: the hero on the balconies over 6 Seven, chasing the shoplifter, seen from above, from a wire. Nobody points at
it. The white table rises out of the floor, chest high on the hero.

**Camera.** First person. The wall fills the view, then the table top.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | points one long finger at the wall, then at the table | mx/Pointing | HAVE |
| Table | rises out of the floor | the set | PROP |
| Hero | puts the phone on the table, picks it up again | lab KM_Put_Bag, KM_Pick_Bag (the phone attached) | HAVE |
| The phone | walks across the table on its own, end over end | the phone | PROP |
| Zib | claps its six-fingered hands, bouncing | mx/Excited | HAVE |
| The wall | shows the date, the city, the phone's name, the picture | the wall screen | CODE |

**Play.** As the old game had it: the real date, the real city, the real phone's name on the wall. The player puts
the phone on the table (the hero's phone goes down in the scene); the phone walks; the player picks it up.
1.6-019  ORLA  [slow, smug] We know everything about you. `(old)`
*On the wall: today's real date, the player's real city, the phone's real name.* (CODE)
1.6-020  ORLA  [gesturing] Put your phone on the table. Watch our power. `(old)`
*The phone walks across the table on its own.* (PROP)
1.6-021  ZIB  [delighted squeak]
1.6-022  ORLA  [pleased] Did you see it move? That was us. Now pick it up. `(old)`

### 1.6.05  CUT 1.6-3  The File (30 s)
**INT. THE SHIP. NIGHT.** (the stage set)

The whole wall behind Orla lights up: the hero's camp photo from P4, huge, grey, the hero holding the number board.
Across it, stamped as it was in P4, **STATUS: ALIEN**. Orla stands in front of it with her arms wide, as if
showing the hero a family photo. Zib climbs on the stool to be nearer to it, clapping. On the porthole's lip, the
pigeon.

**Camera.** Wide from behind the hero: the hero small, Orla tall, the photo enormous behind her. Over Zib's shoulder
onto the notebook as Zib writes. Close on the hero's hands in their lap for the last line.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | points at the stamp, then opens both arms to the hero | mx/Pointing, Hands_Forward_Gesture | HAVE |
| Orla | a slow, patient no to the hero's no | mx/No slowed | HAVE |
| Zib | claps, standing on the stool | mx/Sitting_Clap (the hands only, standing) | HAVE |
| Zib | writes in the notebook, from the file | KM_Write_Notebook (the notebook attached) | KIM |
| Hero | stands up, protests with both hands | lab Standing_Idle; Hands Forward Gesture, No | HAVE, B4 |
| Hero | sits back down on the slab, defeated | lab Stand_To_Sit; Disappointed | HAVE, B4 |
| Wall | the camp photo and the stamp | the wall screen | CODE |
| Pigeon | on the porthole's lip | bird: perch idle | ART |

1.6-023  ORLA  [warmly, as to family] Your government says: ALIEN. You are an alien. Like us. [amazed] And they let you in!
1.6-024  ZIB  [clapping, delighted chirps] (Sitting_Clap, standing)
1.6-025  YOU  [protesting] I am not an alien. / I am a human!
1.6-026  ORLA  [patient, certain] It is on the paper. [short pause] Governments do not lie.
*Zib writes the hero's name in a notebook, from the file: ALIEN.* (KM_Write_Notebook)
1.6-027  ALAN / ELLEN  [to themselves, frustrated] How do I say it? I don't have the words.

### 1.6.06  PLAY  The glass floor
**INT. THE SHIP, OVER THE ISLAND. NIGHT.** (the stage set; under the glass, the real map)

The white circle in the floor goes clear, from the edge to the middle, like ice melting in fast motion. Under the
hero's feet, a thousand metres down: Coronado at night. The whole island at once, for the first time. Orange street
lights in their grid, the black sea all round, white surf on the beach. The bridge's lights in a long curve over
Glorietta Bay. Hotel Bel lit up on the beach. Island Hospital with its red sign. Cars on the ring roads, tiny,
moving. Boats asleep in the marina. The stadium with its lot lights in a ring round it. And on 10th St, a brick
house with a small green glow in its roof: home. Zib holds the green ring over the glass with both hands.

**Camera.** First person, looking down. The view moves with the ring. When the hero finds home, the camera goes
still for a moment.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | kneels on the glass, points down | Kneeling, Kneeling Pointing | B4 |
| Zib | holds the green ring out over the glass | ual/Counter_Show (the ring attached) | HAVE |
| Zib | writes each thing down | KM_Write_Notebook | KIM |
| Orla | reads over Zib's shoulder, bending low | mx/Telling_A_Secret slowed | HAVE |
| Orla | a slow, cold turn away at *"Hollywood"* | mx/Cocky_Head_Turn slowed | HAVE |
| Orla | stands at the porthole, as if counting | mx/Looking | HAVE |
| The floor | goes clear from the edge in | the glass floor, the baked city below | ART |
| The ring | moves over the island where the player points | the ring | CODE |

**Play.** Zib's ring moves where the player points. Over each thing, the player says what it is. Twelve things named
is gold. Then the old questions, each with its joke.
1.6-028  ORLA  [settling] Now you teach us about your world. We ask. You answer. `(old)`
*The floor goes clear.* (ART)
1.6-028a  SFX  A long glass note, rising, like a wet finger on a wine glass. Then the wind, far below.
1.6-029  YOU  It is a bridge. / It is a hotel. / It is a hospital. / They are cars. / They are boats. / [moved, quietly] That is my house!
*Zib writes each one down, chirping. A wrong name is written down too.* (KM_Write_Notebook)
1.6-030  ZIB  [satisfied chirp, writing]
1.6-031  ORLA  [reading over Zib's shoulder] "The stadium is a hat." [short pause] Interesting.
(From now on Zib believes the stadium is a hat. It comes back in 3.8.)
Then the old questions, each with its joke:
1.6-032  ORLA  [curious] What is your planet called? `(old)`
1.6-033  YOU  It is called Earth. / It is called Mars. / It is called Hollywood.
Mars:
1.6-034  ORLA  [deadpan] No. We passed that one on the way. Try again. `(old)`
Hollywood:
1.6-035  ORLA  [long pause, cold] ...No.
1.6-036  ORLA  How many continents are there? `(old)`
1.6-037  YOU  There are seven continents.
Wrong:
*Zib climbs on its stool at the porthole and counts on six fingers.* (mx/Looking, Counting)
1.6-038  ORLA  [patient] Wrong. Zib counted from the window. Try again. `(old)`
Right:
1.6-039  ORLA  [envious, tired] Seven! We have only one. It is very boring. `(old)`
1.6-040  ORLA  [amazed] So many countries! Do they all like each other? `(old)`
1.6-041  YOU  [quickly] Next question, please. `(old)`

### 1.6.07  PLAY  Zib's clock
**INT. THE SHIP, THE CLOCK WALL. NIGHT.** (the stage set)

The glass floor goes white again. On the wall opposite the slab, Zib's clock: three white rings in the wall, the
hour ring crowded with four hundred marks. Zib stands on its stool beside it, very serious, holding the notebook.
Orla sits down; a white bump swells out of the floor to catch her. When the rings are right, the room is silent for
a moment. Then a red mark, the only red in the whole ship, lights on the day ring, thirty days on: **DAY 40.**

**Camera.** First person on the rings. When DAY 40 lights, the camera turns to Orla on her seat: wide, still, the
red mark small on the wall behind the hero.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | reaches up to the rings, turns them | Pointing; the rings turn under the hand | B4, CODE |
| The rings | turn, click, re-mark themselves for our world | the clock | PROP |
| Orla | sits; a seat grows under her | mx/Stand_To_Sit slowed, Sitting_Idle | HAVE, PROP |
| Orla | a long, tired sigh, the head going back | mx/Neck_Stretching slowed | HAVE |
| Zib | at *"cold"*: hugs itself, shivering | mx/Terrified (the first second, held: arms in, shoulders up) | HAVE |
| Zib | writes, then stops writing at DAY 40 | KM_Write_Notebook | KIM |
| Orla | looks at the red mark and says nothing | mx/Sitting_Idle, held still | HAVE |

**Play.** A wheel of rings on the wall, set for their world. The player sets it for ours, saying each fact. Put
January to December round the month ring, Monday to Sunday round the day ring. The clock with no wrong turn is
gold.
1.6-042  YOU  A day is twenty-four hours. `(old)`
1.6-043  YOU  A week is seven days. `(old)`
1.6-044  YOU  A year is twelve months. `(old)`
Put January to December round the month ring, Monday to Sunday round the day ring.
1.6-045  ORLA  [weary] Our day is four hundred hours. [sighs] We are always tired. `(old)`
1.6-046  YOU  It is cold in winter. `(old)`
1.6-047  ORLA  [alarmed] Cold! Terrible. Zib needs a jacket. `(old)`
1.6-048  ZIB  [sad little whistle, hugging itself]
*When the clock is right it shows a red mark, thirty days on: DAY 40. Orla looks at it for a long moment and says
nothing.* (mx/Sitting_Idle)
1.6-048a  SFX  The rings click home. One low note. The hum stops for a second, then comes back.

### 1.6.08  CUT 1.6-4  The Deal (30 s)
**INT. THE SHIP, THE NICHE. NIGHT.** (the stage set)

Orla stands up from her seat, and the seat sinks back into the floor. She walks to the wall left of the clock and
lays one long hand on it. The wall opens like the iris of an eye. Inside, a wet hollow: sand, green weed, sea water
running out over the clean white floor, and stacks of old dollar bundles tied with string, green with weed. A small
crab drops out and runs off sideways under the slab. Zib holds up one dripping note like a prize. The pigeon on the
porthole's lip turns its head to watch.

**Camera.** Wide from behind Orla as the wall opens, the hero small in the background. Close on the water running
over the white floor towards the hero's feet. Wide again for Zib and the note.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | stands, walks to the wall, opens it with one hand | mx/Sit_To_Stand slowed, Old_Man_Walk, Opening_slide_door | HAVE |
| Orla | one hand to the money, like a host showing a table | mx/Hands_Forward_Gesture | HAVE |
| Niche | opens like an iris; water runs out | the wall | PROP |
| Crab | drops out and runs under the slab | a kit prop on a path | PROP |
| Zib | holds up one dripping note | ual/Counter_Show (the note attached) | HAVE |
| Hero | stands, staring | lab Standing_Idle; Looking Around idle | HAVE, B4 |
| Pigeon | turns its head to the money | bird: head turn | ART |

1.6-049  ORLA  [businesslike] You can go home now. But first we have a deal for you. `(old)`
1.6-050  ORLA  [slow, clear] Every night you tell us about your day. What you did. Where you went. What you ate. `(old)`
1.6-051  ORLA  [persuasive] You learn Earth in the day. You teach us at night. Then we get in too. And we pay.
*She opens a wall. Inside, wet, green with weed: bundles of old dollars.* (mx/Opening_slide_door)
1.6-051a  SFX  A wet suck, like a boot out of mud. Water running. A small clicking scuttle.
1.6-052  ORLA  [proud] We found it. [short pause] It was in the sea.
1.6-053  ZIB  [proud chirp, holding up one dripping note]

### 1.6.09  PLAY  The choice
**INT. THE SHIP. NIGHT.** (the stage set)

The niche closes. Orla stands in the middle of the white glass circle, waiting, her hands together. Zib holds its
stick over the notebook. The walls breathe slower.

**Camera.** First person, Orla filling the top of the view. The two buttons below.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | waits, still; on *"Yes"* a slow bow | mx/Standing_W_Briefcase_Idle (empty hands), Quick_Formal_Bow | HAVE |
| Zib | on *"Yes"*: a happy jump and a wave | mx/Excited, Waving | HAVE |
| Hero | nods (green), or shouts with both fists (red) | Agreeing; Angry Gesture | B4 |

**Play.** Two buttons, exactly as before. **Green** says yes. **Red** gives ten words in the wrong order: put them
right and say it.
1.6-054  ORLA  [formal] Do you accept the deal? `(old)`
Two buttons, exactly as before.
**Green:**
1.6-055  YOU  Yes. `(old)`
1.6-056  ORLA  [pleased, almost warm] Good human. We come back every three days. Sleep well! `(old)`
**Red:** ten words in the wrong order. Put them right and say it.
1.6-057  YOU  [defiant, shouting] God damn you aliens, I'm not going to do it! `(old)`
1.6-058  ORLA  [very calm] Wrong answer. `(old)`

### 1.6.10  CUT 1.6-5  Rebel (25 s, red only)
**INT. THE SHIP. NIGHT.** (the stage set)

The camera leaves the hero's eyes. The hero stands on the glass circle with both fists up, the island glowing under
their shoes. Orla does not move. Then she lifts one long finger, slowly, as if asking for the bill. Everything goes
slow. A green shiver runs up the hero's body. The hero sags and sinks straight down, and where they stood there is a
green puddle, spreading across the glass, the island lights shining up through it. A drip. Zib looks into the
puddle, then up at Orla. On the porthole's lip, the pigeon has not moved.

**Camera.** Out of the eyes to wide, high from the dome: Orla, the hero, the glass. Low and close on Orla's hand as
the finger lifts. Slow motion wide as the hero sinks. Straight down from the dome onto the puddle on the glass, the
island under it. GAME OVER. Then the same shot, reversed, as the hero comes back.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | fists up, defiant | Angry Gesture | B4 |
| Orla | lifts one long finger | mx/Pointing (one finger) slowed | HAVE |
| Hero | sinks into a puddle | KM_Melt | KIM |
| Puddle | spreads across the glass floor | the puddle | ART |
| Zib | looks into the puddle, then at Orla | mx/Looking | HAVE |
| Hero | forms again on the floor, looks at both hands | KM_Reform | KIM |
| Orla | already turning away, bored | mx/Old_Man_Walk slowed | HAVE |
| Pigeon | on the porthole's lip | bird: perch idle | ART |

*The camera leaves the hero's eyes. Orla lifts one long finger.* (mx/Pointing)
1.6-059  ORLA  [softly] Puddle.
*Slow motion. A green shiver. The hero sinks into a puddle that spreads across the glass floor.* (KM_Melt)
1.6-060  SFX  A wet, collapsing slurp. A drip.
1.6-061  NARRATOR  [rueful] What was I thinking? Of course they can obliterate me in a second. `(old)`
Screen: **GAME OVER. REBEL!** `(old screen)`. Retry. *The hero reforms on the floor.* (KM_Reform)
1.6-062  ORLA  [patient, slightly bored] We put you back together. It took a long time. Let's try again. `(old)`
(From now on this is what the player hears every time the hero dies, anywhere: wasted, shark, a fall.)
(Retry goes back to 1.6.09. Seeing this scene is the hidden medal, *"Rebel."*)

### 1.6.11  PLAY  The first Report
**INT. THE SHIP. NIGHT.** (the stage set)

Orla sits; the seat swells up under her. She leans forward, eager for the first time, her long hands together. Zib
sits cross-legged on its stool with the notebook open on its knees. The wall shows the hero's day in pictures, from
the game's own log: the clock at seven, the bus or the street, 6 Seven, the till, the chase, the envelope.

**Camera.** First person. The tiles fill the bottom of the view; Orla and Zib above them.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | sits forward, listening, the head tilting | mx/Stand_To_Sit, Sitting_talking slowed | HAVE |
| Orla | a frown at the trap word, a finger raised | mx/Sitting_Disapproval slowed | HAVE |
| Zib | scribbling furiously, crossing out | KM_Write_Notebook, fast | KIM |
| The wall | today's real log in pictures | the wall screen | CODE |

**Play.** The old dream, complete, on today's real log: put the day in order; build the sentences from tiles and say
them (*worken* and *taked* waiting in the tiles); pick the right past form for one more. A clean Report is gold.
1.6-063  ORLA  [settling in, eager] Now. Your day. From the start.
The old dream, complete, on today's real log: put the day in order; build the sentences from tiles and say them
(*worken* and *taked* waiting in the tiles); pick the right past form for one more.
1.6-064  YOU  I worked as a cashier. `(old pattern)`
1.6-065  YOU  I took the bus. `(old pattern)`
Reactions, from the old dream data:
1.6-066  ORLA  [fascinated] Wow! Tell us more! `(old)`
1.6-067  ORLA  [puzzled] Interesting! On our planet we don't do that. `(old)`
1.6-068  ZIB  [scribbling furiously, chirping]
A trap tile picked:
1.6-069  ORLA  [frowning, slow] "Taked." [short pause] Zib, cross that out. [short pause] Humans say "took".

### 1.6.12  CUT 1.6-6  Was It a Dream? (30 s)
**INT. THE SHIP, THEN THE ATTIC ROOM AT 15 TENTH STREET. NIGHT, THEN 07:00.** (the stage set; home,
`n_hs_b6_tenth`)

Orla stands. Zib climbs down from its stool and waves with both six-fingered hands, slower and slower. The walls get
brighter and brighter until there is nothing but white. Then: the attic room, morning. Soft grey light, birds
outside. The roof is a roof. The water glass on the chair is full and still. The envelope on the floor. The hero
wakes in the bed as if nothing happened. On the pillow, next to the hero's head, a small green blob, the size of an
egg, wet and shiny. It opens one eye. On the window sill outside, one pigeon. It does not blink.

**Camera.** First person on Orla and Zib as the white comes up. Out of the white: wide on the bed from the foot,
the same shot as 1.6-1, now in morning light. Slow push onto the pillow. Hold on Goo. Last, over Goo, through the
window: the pigeon on the sill.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Orla | a last slow bow | mx/Quick_Formal_Bow slowed | HAVE |
| Zib | waves goodbye, sad, with both hands | mx/Waving_3, Waving | HAVE |
| Hero | waves back, dazed | Waving | B4 |
| Hero | asleep, wakes, sits up, looks round the room | Sleeping Idle, Situp To Idle, Looking Around idle | B4 |
| Goo | on the pillow: opens one eye, a small wobble | Goo: idle wobble, eye open | ART |
| Pigeon | on the sill outside, still, no blink | bird: perch idle, no blink | ART |
| The white | the walls burn up to white, then fade to the room | a screen fade | CODE |

1.6-070  ORLA  [gentle] We leave you a teacher. Its name is Goo. Learn well! `(old)`
1.6-071  YOU  [dazed] Goodbye! `(old)`
1.6-072  ZIB  [waving, sad chirp]
*White.* (CODE)
1.6-072a  SFX  The hum rises into one high, clean note, and stops.
**07:00.** *The hero's bed. The roof is a roof. The water glass is full.* (Sleeping Idle, Situp To Idle)
1.6-073  ALAN / ELLEN  [waking, confused] Huh? It's morning... Was it a dream? `(old)`
1.6-074  ALAN / ELLEN  [slowly, amazed] Days, months, countries... I remember everything. [short pause, worried] And I have a deal with aliens. `(old)`
*On the pillow, something small and green opens one eye.* (Goo: ART)
1.6-075  GOO  [tiny, wet, cheerful] Blub.
(GOO: a small wet voice; ElevenLabs Voice Design: *"a tiny, wet, bubbly, cheerful creature voice, high and
gurgling"*. One word in chapter 1.)
*Hold on Goo. Behind it, through the window, the pigeon on the sill. It does not blink. Cut to black.*

**End of chapter 1.** On the map: H, S, F, W, work, and a green dot that only shows at night.

---

### Clips this part needs

**B4** (for the hero; on the Drive, to bake): Sleeping Idle, Situp To Idle, Arm Stretching, Laying Idle, Shaking
Hands 2, Acknowledging, Agreeing, Kneeling, Kneeling Pointing, Yelling Out, Thankful, Waving, Terrified, No, Looking
Around idle, Hands Forward Gesture, Pointing, Disappointed, Angry Gesture.

**MIX** (Mixamo, not in our sets): none. Everything here is in the lab, batch 4, mx/ or ual/, or a Kimodo take.

**KIM**
- `KM_Fall_Onto_Bed`: a tired person falls forward face down onto a bed and lies still. **NEW** (1.5.01, 1.5.09,
  and every night after)
- `KM_Wash_Hands`: a person stands at a sink and rubs both hands together under running water then shakes them dry.
  **NEW** (1.5.05; also any kitchen job)
- `KM_Head_Tap`: a person tilts the head to one side and hits the other side of the head three times with an open
  palm. **NEW** (1.6.02, the goo in the ears)
- `KM_Write_Notebook`: a small person holds one palm flat like a notebook and writes on it quickly with the other
  hand. (listed; Zib, and Mr. Dunn with his clipboard)
- `KM_Hands_Up`: a frightened person slowly raises both open hands above the head and stands still. (listed; the
  shoplifter)
- `KM_Cant_Move_Bed`: a person lying on the back strains to lift the head and shoulders but cannot move the arms.
  (listed)
- `KM_Float_Up`: a person lying on the back rises stiffly into the air with arms and legs hanging. (listed)
- `KM_Melt`: a standing person sags at the knees and sinks straight down to the floor as if melting. (listed)
- `KM_Reform`: a person lying curled on the floor uncurls and sits up slowly looking at both hands in confusion.
  (listed)
