# PROLOGUE: THEY CAUGHT US

The screenplay of P1 to P5: line ids, tags and `(old)` marks as in `README.md` (read it first); each beat has its
picture, its camera and an animation table, and the clips it needs are listed at the end.

---

## P1. INK

### P1.01  CUT  Who tells your story? (25 s)
**INK. A SHEET OF WHITE PAPER. NO TIME, NO PLACE.** (the title, before the world loads)

Black, and the sound of the sea, far off, slow, like breathing. The black lifts. It is paper, rough and warm white,
lit from one side like a page under a desk lamp. Two figures fade up on it side by side, drawn in black ink: a man
and a woman, both brunette, both in the clothes they ran in, a hoodie, a worn jacket, a small bag on a shoulder.
Their forearms are inked with tattoos; hers go up to the neck. They are not still: each one breathes, shifts its
weight, looks down at its hands. In the margin, small, a pen-drawn gull sits on the edge of the page.

**Camera.** Locked off, the page filling the frame. A very slow push in while the caption is up.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The two heroes (Alan, Ellen) | stand and breathe, shift weight, look at their hands | lab Standing_Idle under an ink shader | HAVE |
| Both | the picked one lifts its head; the other one's ink runs down the page like rain | the ink shader's run | CODE |
| Gull (ink) | sits on the margin, turns its head to the picked one | bird: perch idle, head turn | ART |

P1-001a  SFX  The sea, far off. Paper. A pen nib, scratching once.
P1-001  CAPTION  Who tells your story? `(old)`

*The player picks one. The other figure's ink runs off the page like rain, and the page is dry again.* (the ink
shader) *The pick is the hero for the whole game: the voice that speaks next is theirs.*

### P1.02  CUT  The sketches (40 s)
**INK. FOUR SKETCHES ON THE SAME PAGE.** (the old ink sketches, redrawn)

Each sketch is drawn as it is spoken: a pen line runs ahead of the voice and the picture fills in behind it, grey
wash first, then black. The hero is in every one, small, always from behind. The gull sits in the margin of every
sketch, in a different place each time, always looking at the hero.

**Camera.** One slow drift across the page from sketch 1 to sketch 4, the pen line always just in frame.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The pen line | draws each sketch a beat ahead of the voice | the ink shader's draw-on | CODE |
| Gull (ink) | in each margin, head turned to the hero | bird: perch idle, head turn | ART |

P1-002  NARRATOR  [quietly] I was cornered. [short pause] I had no other way out, so I had to do it. `(old)`
*Sketch 1: a door at the end of a narrow room, and three shadows on the far side of it, their heads close together.*

P1-003  NARRATOR  [bitter] I tried legal ways, [sighs] but I was rejected. `(old)`
*Sketch 2: a counter, a hand with a stamp coming down, and a window's shutter half shut.*
P1-003a  SFX  A stamp, far off. A shutter rattling down.

P1-004  NARRATOR  [determined] I had to take my chance, so I ran for it. `(old)`
*Sketch 3: a lorry at night with its lights off, a wire fence, the hero's hand on the wire.*

P1-005  NARRATOR  [tired, slowly] The journey was long and hard. `(old)`
*Sketch 4: a ship's hold, low and dark, people asleep against each other on sacks and on the bare steel. One
bulb. The hero awake in the middle of them, knees up.*

### P1.03  CUT  The ink runs (12 s)
**INK, BECOMING WATER. NIGHT.**

Sketch 4 does not fade. The ink starts to run down the page, slowly, then fast. It darkens. The white of the paper
goes grey, then blue-black, and the lines of the run become the moving surface of water at night. In it, far off,
the lights of a shore, yellow and white, shaking on the swell.

**Camera.** The camera tilts down with the running ink and goes into it, through the surface, and comes up on the
far side of it into the real sea of P2.01: one move, no cut.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The page | ink runs, the paper becomes water | the ink shader's run into the sea | CODE |

P1-005a  SFX  A ship's horn, very close and very low. The sea comes up loud.

---

## P2. RAN FOR IT

### P2.01  CUT P2-1  Over the Side (40 s)
**EXT. OFFSHORE, THEN THE SEA WALL ON 1ST ST BY HARBOR FREIGHT STATION. NIGHT.** (the bay edge along 1st St)

The black side of a rusty cargo ship, lying offshore with no lights on deck. A rope net hangs down it to the water.
Twenty people are climbing down it into a small open boat, slowly, carefully, bags held in their teeth. The boat
rocks; the people in it sit low and hold the sides. It runs in without lights across black water to the bay edge
along 1st St, where Harbor Freight Station's containers stand behind the sea wall like a dark city, red, blue,
rust brown. One by one they climb up the wet concrete of the sea wall and crouch in the shadow between the walls of
containers. A gull on the top of the sea wall turns its head to look at each one as they come over. The hero is
ninth. Nobody speaks.

**Camera.** 1: Wide from the water, low, the ship's side filling the top of the frame, the boat small at its foot.
2: Close on the net, a hand, a foot, a bag strap between teeth. 3: The boat seen from the sea wall as it bumps in,
the gull in the foreground, out of focus. 4: Behind the hero's shoulder as they climb over the top and crouch.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The ship | lies still, a slow roll on the swell | the ship hull (no lights) | ART |
| Runners (twenty) | climb down the net into the boat | mx/Climbing_Down_ladder | HAVE |
| Hero | climbs down the net | Climbing Down ladder | B4 |
| Runners, hero | sit low in the boat, rocking | mx/Sitting_Idle; lab Sitting_Idle | HAVE |
| The small boat | runs in on a path to the sea wall | the small open boat | ART |
| Runners, hero | climb up the sea wall | lab KM_Climb_Up (the hero); mx/Climbing_single (the others) | HAVE |
| Runners, hero | crouch between the containers | mx/Crouching_Idle; lab Crouching_Idle | HAVE |
| Gull | on the sea wall, turns its head to each one | bird: perch idle, head turn | ART |

P2-001  SFX  The net creaking. Feet landing in the boat. Water slapping the hull.
P2-001a  SFX  The boat bumping the sea wall. Wet hands on concrete.
P2-002  OMAR  [whispers] Yalla. [short pause] Yalla, yalla.
*A man near the front waves the next one up the wall with two fingers.* (mx/Kneeling_Pointing)
P2-003  LINA  [whispers, fast] Ay, Dios. Quiet, quiet...

*A torch comes on, far down 1st St. Every head turns at once.* (mx/Looking; the hero: Looking, B4)

P2-004  SFX  A whistle. Then a loudspeaker crackles on.
P2-005  GUARD  [shouting, through a loudspeaker] STOP! STAY WHERE YOU ARE!

*Everyone runs.* (mx/Turn_To_Running; the hero: lab Turn_To_Running) *The camera drops behind the hero's
shoulder. The player has it.*

### P2.02  PLAY  The lane
**EXT. HARBOR FREIGHT STATION, THE CONTAINER YARD. NIGHT.** (`i_va_w800_n1600_sw`)

A long lane between walls of containers stacked two and three high, ribbed steel, painted red, blue, green, rust
brown, the paint scraped at the corners. Orange sodium lights on tall masts; puddles on the concrete that throw the
light back. Runners ahead, their shadows running long in front of them. Torches behind. On top of a container, a
gull, watching the hero go by.

One small word comes up on screen each time a move is needed, with its Turkish under it, and goes when the move is
made: **RUN.** *(KOŞ)*

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | runs, sprints down the lane | lab Running, Sprint, Idle_To_Sprint | HAVE |
| Hero | vaults the concrete barrier at speed / slowed | lab Vault_1_Hand / Vault_2_Hands | HAVE |
| Runners | run ahead and split into the side lanes | mx/Running, Running_3, Look_Behind_Run | HAVE |
| Guards (three) | run behind with torches | mx/Running; the torch attached, its beam a light | HAVE |
| Gull | on a container, head turns to the hero | bird: perch idle, head turn | ART |

P2-006  GUARD  [shouting, far] Stop! Stop right there!
P2-007  IVAN  [panting, in Russian] Bystreye! Bystreye! *(Faster! Faster!)*

A concrete barrier across the lane. **OVER.** *(ÜSTÜNDEN)* (Vault_1_Hand at speed; Vault_2_Hands if the player
slowed.)

**Play.** The player runs. No map, no tutorial, only the word. The lane ends at the barrier; over it the lane turns
left towards the squeeze.

### P2.03  PLAY  The squeeze
**EXT. HARBOR FREIGHT STATION, BETWEEN TWO CONTAINERS. NIGHT.**

A gap between two containers, a shoulder wide, black inside. A chain-link fence panel stands on a post beside it,
closing off the lane. **THROUGH.** *(ARASINDAN)* The hero turns sideways and edges in, the steel scraping both
shoulders. The big man behind (IVAN, not yet named) cannot fit: he grabs the chain-link fence panel beside the gap
and tears it off its post, throws it down, and goes round.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | turns sideways, edges through the gap | lab Left_Cover_Sneak (back to the steel), Right_Cover_Sneak | HAVE |
| Ivan | tries the gap, does not fit | mx/Shove_Reaction | HAVE |
| Ivan | grips the fence panel and rips it off | KM_Tear_Fence: a big man grips the air at chest height with both hands and wrenches it back and down with his whole body | KIM |
| The fence panel | bends off its post, is thrown down | the panel on a hinge, then thrown | PROP |

P2-008  SFX  Chain-link tearing, a post bending, a fence panel thrown down.
P2-009  IVAN  [roaring, in Russian] A-a-a! Proklyatyy zabor! *(Damn this fence!)*

**Play.** The player holds the stick into the gap and the hero edges through by itself. On the far side, through
the gap, the player sees Ivan come round the end of the lane with the panel's post still in his hand, then drop it.

### P2.04  PLAY  The stack
**EXT. HARBOR FREIGHT STATION, THE STACKS. NIGHT.**

A stack two containers high, a wall of ribbed steel. **UP.** *(YUKARI)* (Sprint_To_Wall_Climb, mantle.) The roofs
of the containers are a second street up here, dented steel with pools of rain in the dents, the sodium lights at
eye level. Along the tops. A gap of three metres to the next stack, the lane black below. **JUMP.** *(ATLA)* The
hero hangs by the hands (Jump_To_Braced_Hang). **HOLD.** *(TUTUN)* Pull up (Braced_Hang_To_Crouch).

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | runs at the wall, climbs, mantles | lab Sprint_To_Wall_Climb | HAVE |
| Hero | jumps the gap, catches the edge, pulls up | lab Running_Jump, Jump_To_Braced_Hang, Braced_Hang_To_Crouch | HAVE |
| Hero | misses: falls into the lane | lab Falling_Idle, Hard_Landing | HAVE |
| Guards (two) | in the lane below, look up, point | mx/Looking, Pointing | HAVE |

P2-010  GUARD  [shouting] Up top! On the containers! Get down! Get down from there!

**Play.** Missing the jump drops the hero into the lane below: a hard landing, a guard turning, the chase goes on at
ground level (no fail). Both ways meet again at the light.

### P2.05  PLAY  The light
**EXT. HARBOR FREIGHT STATION, THE CONTAINER ROOFS. NIGHT.**

A searchlight on the roof of the gate house swings across the container roofs, a hard white bar that turns the
rain on the steel to silver. **WAIT.** *(BEKLE)* Flat behind a roof vent, in its black shadow (Crouch_Cover_Idle).
The beam comes slowly. It goes over. In the light, for one second, a gull on the next container, turning its head
to follow the hero, not the light.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | presses into cover behind the vent, waits | lab Stand_To_Cover, Crouch_Cover_Idle | HAVE |
| Hero | crawls on along the roof in the dark | lab KM_Crouch_Walk | HAVE |
| The searchlight | sweeps the roofs on a slow path | a light on a turning mount | CODE |
| Gull | lit for one second, head turns with the hero | bird: head turn to follow a target | ART |
| Helicopter | far off over the bay, not coming | a helicopter on a path, lights only | PROP |

P2-011  SFX  The searchlight's motor turning. A helicopter, far off, not coming.
P2-012  GUARD  [on a radio, crackling] Nothing on the roofs. [short pause] Nothing. Check the trucks.

**Play.** Move only when the beam has gone by. Caught by the light: a siren whoop, two guards climb up the far end;
the hero has to drop now, the hard way.

P2-012a  SFX  (caught) A siren whoop. Boots on a steel ladder.

### P2.06  PLAY  The drop
**EXT. HARBOR FREIGHT STATION, THE EDGE OF THE STACKS. NIGHT.**

The end of the stack, the lane five metres down. Hang from the edge and **DROP.** *(BIRAK)* A woman (LINA) drops
beside the hero. Her bag splits open as she lands: a shirt, a photo in a plastic sleeve, oranges rolling away
across the wet concrete. She does not stop for it.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | hangs from the edge, drops, lands | lab Climbing_Down, then Hard_Landing or KM_Land_Roll | HAVE |
| Lina | drops beside the hero, lands hard | mx/Hard_Landing | HAVE |
| Lina | runs on without the bag, looking back once | mx/Run_Look_Back | HAVE |
| Lina's bag | splits; the oranges roll | the bag and its things | PROP |
| Hero | picks the bag up (if the player chooses) | lab KM_Pick_Bag | HAVE |

P2-012b  SFX  Cloth tearing. Oranges rolling on concrete.
P2-013  LINA  [panting] Leave it! Leave it, go!

**Play.** The player can pick the bag up (KM_Pick_Bag, two seconds) or not. It is carried for the rest of the run,
slung across the back.

### P2.07  PLAY  The truck court
**EXT. BAYLINE LOGISTICS, THE TRUCK COURT. NIGHT.** (`i_nw`)

A wide court of cracked concrete, oil stains under every trailer, white trailers parked in a row with their
noses to a long warehouse. Guards with torches walking between the trailers, the beams cutting under the axles.
**UNDER.** *(ALTINDAN)* The hero goes flat and crawls under a trailer. A man (OMAR) is already under there, on his
stomach, holding his breath. A pair of boots walks up and stops right beside them, a torch beam on the concrete.
Omar gives the hero his hand and pulls them through to the far side. A pigeon on the trailer's mudguard watches.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | drops flat, crawls under the trailer | KM_Get_Down, then KM_Crawl_Belly: a person lies flat on the stomach and crawls forward using the elbows and knees | KIM |
| Omar | lies flat, holding still, then crawls | KM_Crawl_Belly | KIM |
| Omar | takes the hero's hand and pulls | the two hands joined by IK | CODE |
| Guards | walk between the trailers with torches | mx/Pistol_Idle with a torch in place of the pistol, mx/Walking | HAVE |
| Guard (the boots) | stops beside the trailer, looks round | mx/Stop_Walking, Looking_Around_idle | HAVE |
| Pigeon | on the mudguard, head turned to the hero | bird: perch idle, head turn | ART |

P2-014  GUARD  [bored, close] Come out, come out. [sighs] I know you're here.
P2-015  OMAR  [whispers, urgent] Up! Up! (the only English he has)

**Play.** Stay out of the torch beams; under the trailers is safe. A torch on the hero sends them running (the
chase goes on). Omar's hand is the way out of the court.

### P2.08  PLAY  The ledge
**EXT. BAYLINE LOGISTICS, THE WAREHOUSE WALL AT THE SIDE OF THE COURT. NIGHT.** (the ledge and the pipe are
placed for the mission if Bayline's building does not have them)

A warehouse wall of corrugated grey sheet, a ledge the width of a foot along it, three metres above the court.
**HOLD.** *(TUTUN)* Back to the wall, edge along it over the dark court. Halfway, a pigeon lands on the ledge ahead
and does not move. The hero has to lean past it. It turns its head to keep watching.

A pipe across to the next roof, a fat old pipe with flaking paint. Walk it. Behind, over the roofs, the bay, black
and silver; in the bay, the white wake of a fin that is gone before it is a fin.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | edges along the ledge, back to the wall | lab KM_Ledge_Sidle_Left | HAVE |
| Hero | leans out past the pigeon | a spine lean by IK on the sidle | CODE |
| Pigeon | lands on the ledge, stays, turns its head as the hero passes | bird: land, perch idle, head turn | ART |
| Hero | walks the pipe, arms out | lab KM_Beam_Walk | HAVE |
| The fin | a white wake, then nothing | shark: the fin circles and goes under | ART |

P2-016  SFX  Water slapping at the sea wall, far behind. A buoy bell.

**Play.** The player holds and pushes along the ledge; the pipe is a balance walk. Fall from either and the hero
drops to the court and runs the long way round to the fence.

### P2.09  PLAY  The fence
**EXT. BAYLINE LOGISTICS, THE YARD FENCE ONTO ALAMEDA BLVD. NIGHT.**

The last fence: Bayline's yard fence onto Alameda Blvd. Wire, three metres, galvanized, catching the light. On the
other side, Alameda Blvd, wide and empty under its street lights, and the dark grass of the old base land beyond
it, flat and open all the way to the night. Freedom looks like a road with nobody on it. **UP.** *(YUKARI)* Run at
it, hands on the top.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | sprints at the fence | lab Sprint | HAVE |
| Guards (six) | pour out of the court behind, torches | mx/Running, Fast_Run | HAVE |
| Ivan, Lina, Omar | run for the fence along it, further down | mx/Running, Look_Behind_Run | HAVE |

All the way, the voices behind are the first English the hero ever hears:

P2-017  GUARD  [shouting] Stop!
P2-018  GUARD  [shouting] Get down!
P2-019  GUARD  [shouting] Don't move!
P2-020  GUARD  [shouting] Hands up! Hands up!

**Play.** A straight run. The player cannot fail it and cannot win it: the moment the hero jumps for the wire, the
cut takes over.

### P2.10  CUT P2-2  They Caught Us (30 s)
**EXT. BAYLINE'S YARD FENCE ONTO ALAMEDA BLVD. NIGHT.**

The hero's hands on the top wire. Over it: Alameda Blvd, the street lights, the dark grass. One more pull. A hand
closes on the hero's ankle. The fence goes past upward, the street lights spin, and gravel comes up hard. Boots,
many. Torch beams crossing over the hero's back. The others in a line on their knees with their hands on their
heads: the big man, the woman without her bag, the man from under the trailer. On the fence above them, the gull.

**Camera.** 1: From the Alameda side, through the wire, the hero's hands and face coming up to the top. 2: Behind
the hero, looking over the top at the empty road: hold it one second too long. 3: The pull: the camera falls with
the hero, the fence rushing up past the lens. 4: Low on the gravel, wide: the line of kneeling people, the torches,
the gull on the top wire, sharp, its head turned to the camera.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | climbs the fence, hands on the top wire | lab Sprint_To_Wall_Climb, Jump_To_Braced_Hang | HAVE |
| Guard | grabs the ankle, pulls | mx/Restrain | HAVE |
| Hero | is pulled back, falls onto the chest | KM_Caught_Ankle_Fall | KIM |
| Guard | pins the hero | mx/Restrain, Kneeling | HAVE |
| Ivan, Lina, Omar, others | kneel, hands on heads | KM_Hands_On_Head_Kneel | KIM |
| Guards | stand over the line, torches | mx/Pistol_Idle (torch), Looking_Around_idle | HAVE |
| Gull | lands on the top wire, head turns to the hero | bird: land, head turn | ART |

P2-021  ALAN / ELLEN  [gasps]
P2-022  SFX  A body hitting gravel. Boots, many. Radios.
P2-023  GUARD  [panting, angry] Got one. [short pause] Got you. Hands where I can see them!
P2-023a  GUARD  [into a radio, out of breath] Four more at the Alameda fence. [sighs] Send the van.

*Torch beams cross. The others are pushed down into the line on their knees, hands on heads.* (KM_Hands_On_Head_Kneel,
mx/Restrain) *Ivan goes down last and slowest.*

*The picture turns to ink: the torch beams become pen strokes, the gull a few black lines.* (the ink shader)

P2-024  NARRATOR  [flat, quietly] They caught us. `(old)`

### P2.11  CUT  The question (no time limit)
**BLACK.**

Black. One question, two buttons, white on black.

P2-025  CAPTION  Do you know English? `(old)`
Buttons: **I know basic English** / **Hiç İngilizce bilmiyorum** `(old)`. It sets the help (Turkish under every
line, or only when asked). It skips nothing.

---

## P3. MORNING SPORT

**THE SET: the camp yard** (a stage set, not on the map: `../PLACES.md`, section 4). Build it from this.
A square yard about forty metres a side of packed yellow dust and loose gravel, on a dry hill across the bay from
the island. Round it: a chain-link fence four metres high with a roll of razor wire along the top, its posts
leaning a little; one gate of the same wire on wheels, with a padlocked chain. Inside:
- **The hut** on the north side: a long grey prefab building on blocks, a row of small high windows, three steps
  up to a steel door. Painted on it in black stencil: **BLOCK C**.
- **The canteen** on the east side: a lower hut with a **serving hatch** in its wall, a steel shelf under the
  hatch, a roll-down shutter above it. Beside it, a water tap on a pipe with a puddle under it.
- **Tables:** four long picnic tables with benches, bolted to a concrete pad under a sheet-metal roof on poles.
- **Grace's board:** a whiteboard on wheels, its frame dented, a marker on a string.
- **The notice board:** cork under a small tin roof, on two posts by the hut door: lists of numbers, a timetable,
  a drawing of a fire exit.
- **The obstacle course** along the south fence: pallets, a low beam on two oil drums, a cargo net pegged low
  over the dust on short posts, a ditch dug a metre wide, a low block wall, a stack of pallets two metres high,
  and two gates of scaffold pipe at the end (each with a swing bar that can be locked shut).
- **The guard's post** at the gate: a white booth with a window, a plastic chair outside it, a radio on the sill.
- Two floodlights on poles at the corners, a flagpole with no flag, a loudspeaker on a pole.
- Beyond the fence: dry brown hills and scrub one way; the other way, down the hill, the bay, and across it,
  small, the island, its bridge, and at night its lights.
People in the camp wear grey T-shirts with a number on the chest and back, grey trousers, and **orange rubber
shoes** with no laces. The hero's number is **09**.

### P3.01  CUT P3-1  Welcome to the Camp (30 s)
**EXT. THE CAMP YARD. DAY 1, EARLY MORNING.** (stage set)

Day 1. Hard white sun, long shadows, dust in the air. A line of twenty people in grey with orange shoes stand
along a yellow line painted on the concrete pad, blinking, holding their own elbows. The GUARD walks the line with
a clipboard: a heavy man in a tan uniform, a cap, sunglasses, a whistle on a cord. He stops in front of each one,
writes, moves on. A pigeon sits on the fence post behind him. The hero stands ninth, very still, eyes moving.

**Camera.** 1: High and wide from the floodlight pole: the yard, the fence, the bay beyond, the line small. 2: Down
the line at shoulder height, the guard walking towards the camera. 3: Behind the hero's shoulder as the guard stops
in front of them, the pigeon on the post over his shoulder.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Guard | walks the line with a clipboard, stops, writes | mx/Walk_With_Briefcase, Standing_W_Briefcase_Idle | HAVE |
| Guard | points at the line | mx/Pointing | HAVE |
| The line | stand, shift, look around | mx/Idle_Transition, Looking_Around_idle | HAVE |
| Hero | stands in the line, frightened | lab Standing_Idle | HAVE |
| Pigeon | on the fence post, head turned to the hero | bird: perch idle, head turn | ART |

P3-001a  SFX  Wind in the wire. A loudspeaker hum. Boots on gravel.
P3-001  ALAN / ELLEN  [whispers, scared] Where am I? [short pause] I don't understand anything. `(old)`
P3-002  GUARD  [loud, flat] Hello. Welcome to the camp. `(old)`
*He steps back to see the whole line, and points.* (mx/Pointing)
P3-003  GUARD  [slowly, loud] Listen to me. Now: look right. `(old)`

### P3.02  PLAY  Roll call
**EXT. THE CAMP YARD. DAY 1, MORNING.**

He points, he says it, the line looks. Twenty heads turn together, and the hero's turns with them, or late.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Guard | points each way as he says it | mx/Pointing, Pointing_Forward | HAVE |
| The line | heads turn right, left, up, down together | a head look by IK on mx/Idle_Transition | CODE |
| Hero | looks where the player turns the camera | a head look by IK on lab Standing_Idle | CODE |
| Helicopter | crosses the sky low | a helicopter on a path | PROP |
| Someone late (number 14) | looks down a beat after everyone | mx/Looking_Around_idle, then the head look | CODE |

**Play.** The player turns the camera (or says nothing; the line moves anyway, and the hero is one beat late).

P3-004  GUARD  [loud] Look right.
P3-005  GUARD  [loud] Look left.
P3-006  GUARD  [loud] Look up.
*A helicopter crosses the sky, low, its shadow running over the yard.*
P3-006a  SFX  The helicopter, low and loud, then gone.
P3-007  GUARD  [loud] Look down.
*Every head looks down at the orange shoes.*
P3-008  GUARD  [satisfied] Good! Right, left, up, down. `(old)`
P3-009  GUARD  [to someone late, deadpan] Down. [short pause] Down is down, buddy.

### P3.03  CUT P3-2  Waiting (25 s)
**EXT. THE CAMP YARD. DAWN, EIGHT DAWNS.** (stage set)

The sixth ink sketch over the yard at dawn: the same yard, the same line, in grey wash, and the colour comes up
under it. Then eight dawns, fast, like flipping pages: the sun climbing the same fence each morning, the shadows
swinging round, the line at the tables with books open. Grace's board changes behind the line each day: A to G,
H to N, O to U, V to Z, numbers, *I am, you are, he is, she is, we are, they are*. GRACE stands at the board, a
woman of fifty-five in a cardigan with a book bag, pointing with the marker. On the last dawn the hero is the one
with a hand up. The pigeon is on the board's frame.

**Camera.** One locked shot from the end of the tables, the board at the back, time-lapse; the people jump between
places at each dawn. Push in a little each day, so the last dawn is close behind the hero.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Grace | teaches at the board, points, asks | mx/Talking_At_Watercooler, Hand_Raising, Pointing | HAVE |
| The line | sit with books, repeat, stretch, yawn | mx/Sitting_Idle, Sitting_talking, Arm_Stretching | HAVE |
| Hero | sits with the book; the last day puts a hand up | lab Sitting_Idle; Hand Raising | B4 |
| The board | the words change each dawn | the board's picture | CODE |
| Pigeon | on the board's frame | bird: perch idle, hop | ART |

P3-010  NARRATOR  [reflective] Then I waited, and waited. [short pause] They gave us books. [short pause] I needed to learn. `(old)`
P3-011  GRACE  [warmly, slowly, under the montage] A, B, C... [short pause] one, two, three... [short pause] I am, you are...
P3-012  WALLA  The line repeating after her, out of step, in a dozen accents.

### P3.04  PLAY  Day 9: the race
**EXT. THE CAMP YARD, THE OBSTACLE COURSE. DAY 9, MORNING.** (stage set)

The obstacle course along the south fence, in dust and sun: pallets, the low beam on its oil drums, the net, the
ditch, the low wall, the pallet stack, two gates (one shut). Six runners at a chalk line: the hero, OMAR (forty, a
soft beard, thin), LINA (thirty, quick, hair tied up with string), YUSUF (seventy, white stubble, very straight),
MEI (twenty-five, small, half asleep) and IVAN (the man who tore the fence panel off: huge, shaved head, arms like
legs). The rest of the camp watch from the tables. The pigeon on the far gate.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Guard | whistle up, counts down, calls each obstacle | mx/Pointing_Forward, Yelling_Out | HAVE |
| Hero | runs | lab Running, Sprint | HAVE |
| Hero | slides under the low beam | KM_Run_Slide: a running person drops low onto one hip and slides feet first along the ground then gets up running | KIM |
| Hero | crawls under the net | KM_Crawl_Belly | KIM |
| Hero | jumps the ditch | lab Running_Jump | HAVE |
| Hero | vaults the low wall | lab Vault_1_Hand | HAVE |
| Hero | climbs the pallet stack, drops off | lab Running_Jump_Climb, KM_Ledge_Run_Off, Falling_To_Landing | HAVE |
| Runners (five) | run the course: run, crawl, vault, climb | mx/Running, Running_3, Running_Jump, Climbing_single, Vault_Over_Box_to_Cover, Jumping_Over_Into_Combat | HAVE |
| Yusuf | runs slowly, very straight | mx/Slow_Run | HAVE |
| Mei | jogs, stops, jogs | mx/Jogging_Stumble | HAVE |
| The watchers | cheer from the tables | mx/Cheering_While_Sitting, Sitting_Clap | HAVE |
| The gates | the swing bar opens one, locks the other | the gates | PROP |
| Pigeon | on the far gate | bird: perch idle, head turn | ART |

P3-013  GUARD  [shouting, cheerful] Morning sport! `(old)`
P3-014  GUARD  [shouting] On my whistle. [short pause] Three, two, one!
P3-015  SFX  Whistle.

He calls each thing a second before it comes. Hear it and the hero is already moving.

P3-016  GUARD  [shouting] Go forward!
P3-017  GUARD  [shouting] Get down! (a low beam: slide)
P3-018  GUARD  [shouting] Go under! (the net: crawl)
P3-019  GUARD  [shouting] Jump! (a ditch)
P3-020  GUARD  [shouting] Jump over! (the low wall: vault)
P3-021  GUARD  [shouting] Up! (the pallet stack: climb)
P3-022  GUARD  [shouting] Down! (drop)
P3-023  GUARD  [shouting] Left! (the left gate is open)
P3-024  GUARD  [shouting] Right! (on the second lap, the right one is)

Runner barks, as they pass or are passed:
P3-025  IVAN  [panting, in Russian] S dorogi! *(Out of the way!)*
P3-026  LINA  [laughing, out of breath] Too slow! Too slow!
P3-027  YUSUF  [panting, slowly] I am... seventy... years old...
P3-028  MEI  [tired] Is it... finished?
P3-029  OMAR  [cheerfully] Go, my friend! Go!

At the line:
P3-030  GUARD  [approving] Up, down, under, over. [short pause] Good. `(old)`
If the hero won:
P3-031  GUARD  [surprised] Huh. [short pause] Not bad, nine.
If Ivan won:
P3-032  IVAN  [laughing, booming] Ha! HA!
*Ivan, at the line, both fists up.* (mx/Fist_Pump)

**Play.** Two laps. The calls come a second early; a move made on the call keeps the speed, a late one costs it.
The wrong gate is shut and the hero bounces off its bar. It is the docks again, in daylight, with a man shouting
the names of what the hands already know.

### P3.05  PLAY  Breakfast
**EXT. THE CAMP YARD, THE CANTEEN HATCH. DAY 9, MORNING.** (stage set)

The serving hatch in the canteen wall, its shutter up, steam coming out of the dark inside. A queue in orange
shoes. A woman in a hairnet and a white apron waits behind the hatch with her arms folded, a ladle in one hand.
A pigeon walks along the steel shelf, looking for crumbs, keeping one eye on the hero.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The woman in the hairnet | waits, then pushes a tray through the hatch | ual/Counter_Idle_Loop, Counter_Give | HAVE |
| The queue | waits, shuffles forward | mx/Idle_Transition, mx/Walking | HAVE |
| Hero | asks, takes the tray, carries it | Talking (1); then Box Idle (the tray attached) | B4 |
| Pigeon | walks the shelf, hops off | bird: hop, take off | ART |

P3-033  YOU  [hesitant] Water, please. `(old)`
P3-034  YOU  [hesitant] Food, please. `(old)`
*A tray slides out: bread, an egg, an orange, a plastic cup of water.* (ual/Counter_Give)
P3-034a  SFX  A tray on steel. The shutter rattling.

**Play.** The player says the lines (or taps them). Each one fills the tray. Then the player walks the tray to the
tables.

### P3.06  PLAY  Grace
**EXT. THE CAMP YARD, THE TABLES. DAY 9, MORNING.** (stage set)

Under the sheet-metal roof, in its shade, the tables. GRACE at the end of a bench, a book bag on her shoulder, a
pencil behind her ear, a smile that has done this many times and still means it.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Grace | talks, waves the hero over, points at the people | mx/Talking_At_Watercooler, Waving_2, Pointing | HAVE |
| Hero | sits down with the tray | lab Stand_To_Sit, Sitting_Idle | HAVE |

P3-035  GRACE  [warmly] Hello! I am Grace. I am your teacher. `(old)`
P3-036  GRACE  [clearly, slowly] Today: people. You can talk to everybody. Go to a person and press Use. `(old)`

**Play.** The player gets up and walks the yard. Four people glow faintly when looked at.

### P3.07  PLAY  The four
**EXT. THE CAMP YARD. DAY 9, LATE MORNING.** (stage set)

Each is doing something when the hero comes (section 7 of `../CUTSCENES.md`). Any order.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Omar | sits splitting bread, gives half | mx/Sitting_Idle; ual/Counter_Give | HAVE |
| Lina | sits tying her shoes with string, then kneels to tie the hero's | mx/Sitting_Idle, Kneeling | HAVE |
| Hero | hands Lina her bag | lab KM_Put_Bag (onto the bench beside her) | HAVE |
| Yusuf | sits at a bottle-top chess board, moves a piece, gives one | mx/Dice_Idle, ual/Counter_Give | HAVE |
| Mei | asleep sitting up against the hut wall, yawns, goes back to sleep | KM_Sit_Yawn: a tired seated person stretches both arms up in a big yawn then slumps forward asleep | KIM |
| Hero | greets, thanks, takes a thing | Waving (3), Thankful, Acknowledging | B4 |
| Grace | gives the hero the book | ual/Counter_Give | HAVE |

**Omar**, the hand under the trailer, splitting bread.
P3-037  YOU  [warmly] Hello!
P3-038  OMAR  [delighted] Hello, my friend! `(old)`
He puts half his bread on the hero's tray (ual/Counter_Give).
P3-039  OMAR  [softly] Eat. Eat.

**Lina**, sitting on the bench, tying her own shoes with string.
P3-040  YOU  [brightly] Good morning!
P3-041  LINA  [brightly] Good morning! `(old)`
If the hero has her bag: the player hands it over.
P3-042  LINA  [gasps] My bag! [laughs] You are crazy. [warmly] Thank you.
*She opens it, finds the photo in its plastic sleeve, holds it flat against her chest for a moment.* (mx/Thankful_2)
She ties the hero's loose shoe with the same string so it stays on (mx/Kneeling).

**Yusuf**, with a chess board made of bottle tops, white tops and red, on a square of cardboard.
P3-043  YOU  Thank you.
P3-044  YUSUF  [slowly, kindly] You are welcome. `(old)`
He puts a white bottle top in the hero's hand: a pawn.
P3-045  YUSUF  [slowly] Small. [short pause] But it goes to the end. [short pause] Then, it is a queen.

**Mei**, asleep sitting up, her back against the hut wall, a broom across her knees.
P3-046  YOU  [gently] Are you tired?
P3-047  MEI  [yawns] Yes, I am. [short pause] I am very tired. `(old)`
P3-048  MEI  [mumbling, closing her eyes] Wake me... for lunch.

When all four are done:
P3-049  GRACE  [pleased] Good! In this world, you can talk to every person. `(old)`
She gives the hero the book: a thin grey school book, *ENGLISH 1*, with someone else's name crossed out on the
front. The notice board behind her: a list of numbers. One line is new: **RELEASE, DAY 10** and the number on the
hero's shirt, **09**.

**Play.** Walk up to each one and press Use, then say the line. The bread, the string, the pawn and the book go
into the hero's pocket and stay there (the pawn comes back much later).

### P3.08  CUT P3-3  Your Shoes (20 s)
**EXT. THE CAMP YARD. DAY 9, NOON.** (stage set)

Noon, no shadows, the dust white. IVAN crosses the yard straight at the hero, not fast, the way a truck comes.
People step out of his way. He stops too close and points down at the orange shoes, at the string Lina tied, and
says something that makes the men behind him laugh. The pigeon on the hut roof.

**Camera.** 1: Wide behind the hero: Ivan walking at the camera across the whole yard. 2: Low, at the shoes,
Ivan's finger coming into frame. 3: The shove, side on, wide enough for the ring to close in around them.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Ivan | crosses the yard, insults, points at the shoes | mx/Walking, Insult, Pointing | HAVE |
| Ivan | squares up, shoves | mx/Threatening, Fighting_Idle | HAVE |
| Hero | is shoved back a step | Shove Reaction (1) | B4 |
| The camp | forms a ring, stares | crowd A_STARE, mx/Cheering | HAVE |
| Pigeon | on the hut roof | bird: perch idle, head turn | ART |

P3-050  IVAN  [angry, in Russian] Ey! Ty chto, smeyoshsya? `(old)`
P3-051  IVAN  [mocking, in Russian] Tvoi botinki smeshnye! `(old)`
P3-052  ALAN / ELLEN  [nervous, to themselves] I don't understand him. [short pause] He is angry! `(old)`
He shoves the hero in the chest (Threatening, Shove_Reaction). A ring forms (crowd A_STARE).
P3-053  WALLA  [excited] Fight! Fight! Fight!

### P3.09  PLAY  The fight
**EXT. THE CAMP YARD, THE RING. DAY 9, NOON.** (stage set)

A ring of grey shirts and orange shoes, dust rising off the scuffing feet. Ivan in the middle, fists up like
hams, grinning. Hands up, punch, block, step. He is slow and very strong. Four good hits.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | guard, punches, steps | lab Fight_Idle, Fight_Cross, Fight_Hook_Lead, Fight_Hook_Rear, Fight_Combo, Fight_Side_Step, Fight_Walk_Back | HAVE |
| Hero | is hit | lab Fight_Hit_Light_L, Fight_Hit_Light_R, Fight_Hit_Medium_R, Fight_Hit_Body, Fight_Hit_Big_L, Fight_Hit_Big_R | HAVE |
| Hero | goes down, gets up | Stunned; then lab CL_Getting_Up | B4 |
| Ivan | big slow swings, takes hits | mx/Fighting_Idle, Hook, Punching, Head_Hit, Hit_To_Body | HAVE |
| The ring | cheers, flinches | crowd A_STARE, mx/Cheering, Fist_Pump | HAVE |

P3-054  IVAN  [growls] Davay! Davay! *(Come on!)*
P3-055  IVAN  [grunts, hit]
P3-056  IVAN  [laughs, surprised, hit again] Oho!
P3-057  WALLA  [cheering] Ooooh!

**Play.** The player's first fight. If the hero goes down: the screen pulses, the ring shouts, the hero gets up on
the fourth beat (lab CL_Getting_Up). No game over in a camp fight. The fourth good hit ends it.

### P3.10  CUT P3-4  We Are Friends? (25 s)
**EXT. THE CAMP YARD, THE RING. DAY 9, NOON.** (stage set)

The fourth hit lands. Ivan sits down hard in the dust, a puff of it all round him. He feels his jaw with one hand,
moves it side to side. Then he laughs, a huge laugh, his whole body shaking with it. He gets up, holds out a hand
the size of a plate. The GUARD pushes through the ring, shouting. The pigeon, which flew up at the shout, lands
again on the fence.

**Camera.** 1: Over the hero's fists, Ivan going down out of frame. 2: Wide and low, Ivan sitting in the dust,
laughing. 3: Side on for the handshake, the guard coming through the ring behind them.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Ivan | sits down hard in the dust | mx/Falling_Down_on_ass | HAVE |
| Ivan | feels his jaw, laughs | Sitting Laughing (on the ground) | MIX |
| Ivan | gets up, holds out a hand, shakes | mx/Standing_Up, Shaking_Hands_1 | HAVE |
| Hero | out of breath, then shakes his hand | lab Fight_Idle_Still; Shaking Hands 2 | B4 |
| Guard | pushes through, yells | mx/Yelling | HAVE |
| Ivan | points at himself, then at the hero | mx/Pointing, Pointing_Forward | HAVE |
| Pigeon | takes off at the shout, lands on the fence | bird: take off and land | ART |

P3-058  IVAN  [laughing, booming] OK, OK! Sorry. [short pause] We are friends? `(old)`
P3-059  ALAN / ELLEN  [out of breath, smiling] We are friends. `(old)`
He holds out a hand the size of a plate (Shaking_Hands_1). The GUARD pushes through (Yelling).
P3-060  GUARD  [shouting] Hey! No fighting! [short pause, flat] You are friends now. `(old)`
P3-061  IVAN  [proudly, pointing at himself] Ivan. [short pause, pointing at the hero] You... [short pause] fast.

### P3.11  CUT P3-5  Goodbye (30 s)
**EXT. THE CAMP YARD, THE FENCE. DAY 9, NIGHT.** (stage set)

Night. The floodlights make two white pools in the yard and everything else is blue. Across the bay, beyond the
fence, the island's lights, small and many. GRACE at the fence with her book bag, the gate open behind her: she is
going home. The hero stands on the yard side of the wire. Moths round the floodlight. A pigeon asleep on the
gate post, then not asleep.

**Camera.** 1: Wide from outside the fence: the two of them, the wire between, the island's lights behind the
hero. 2: Over Grace's shoulder onto the hero. 3: The torch beam hits the hero; the camera turns with it to the
guard in the dark.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Grace | thanks, waves, walks out of the gate | mx/Thankful, Waving, Walking | HAVE |
| Hero | thanks her, waves | Thankful, Waving | B4 |
| Guard | torch on the hero, thumb over the shoulder | mx/Pointing_back_thumb (torch attached) | HAVE |
| Pigeon | on the gate post, opens its eyes, turns its head | bird: blink, head turn | ART |

P3-062  GRACE  [proud, warm] Very good! You are ready. Good luck out there. `(old)`
P3-063  ALAN / ELLEN  [warmly] Thank you, Grace. Goodbye! `(old)`
P3-064  GRACE  [smiling] Goodbye! [short pause] Maybe we will meet again. `(old)`
P3-064a  SFX  The gate rolling shut. The chain. The padlock.
A torch beam on the hero. The GUARD (Pointing_back_thumb).
P3-065  GUARD  [flat] You. Come with me. They have questions for you. `(old)`

---

## P4. WHO ARE YOU?

**THE SET: the interrogation room** (a stage set, not a room on the map: `../PLACES.md`, section 4). Build it
from this. A small room, three metres by four, two metres seventy high. Concrete block walls, painted pale green
to shoulder height and dirty cream above; a scuffed grey lino floor. One strip light in a wire cage, buzzing, one
tube a little darker than the other. On the back wall, high up, one small window with four bars, looking out at
the sea and a strip of sky. Under it a grey filing cabinet with a desk fan on top, turning slowly side to side.
A wall clock that is four minutes slow. In the middle, a metal desk bolted to the floor; on it a stack of brown
files, one open, a pen, a rubber stamp and a red ink pad, a paper cup of cold coffee with a skin on it. The
officer's chair is padded and torn; the other is orange plastic. A steel door with a small wire-glass window and
a fire notice beside it. Night outside: the window is dark blue, and the fan's shadow crosses the wall.

### P4.01  CUT P4-1  Another One (20 s)
**INT. THE INTERROGATION ROOM. DAY 9, NIGHT.** (stage set)

A small room, a metal desk, a fan that does not help. The OFFICER, a man of fifty-five with his tie pulled loose
and his sleeves rolled up, looks at a file, then at a clock, then at the hero. A cold coffee. The hero sits on the
orange chair, the book from Grace on their knees, both hands on it. Through the barred window, a pigeon on the
sill, against the dark blue.

**Camera.** 1: From the corner by the door, high, the whole room: the desk, the two of them, the window. 2: Over
the officer's shoulder onto the hero, the pigeon in the window above the hero's head.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Officer | sits, rubs his face, opens the file | mx/Seated_table_Idle, Having_A_Meeting_Male | HAVE |
| Officer | leans forward to ask | mx/Asking_Question | HAVE |
| Hero | sits on the plastic chair, holds the book | lab Sitting_Idle | HAVE |
| The fan | turns side to side | the fan | PROP |
| Pigeon | on the sill outside the bars | bird: perch idle, head turn | ART |

P4-001a  SFX  The strip light's buzz. The fan. A clock ticking.
P4-001  OFFICER  [tired, sighs] Ahh, another one... [slowly] Who... are... you? `(old)`
The hero opens their mouth. Nothing.

### P4.02  PLAY  The file
**INT. THE INTERROGATION ROOM. NIGHT.** (stage set)

The file in front of the officer, close: a printed form with boxes, NAME, AGE, COUNTRY, JOB, HAIR, EYES, MARKS.
He does it one box at a time and waits after each, pen up.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Officer | asks, waits, writes (the pen attached) | mx/Asking_Question, Seated_table_Idle | HAVE |
| Hero | talks with the hands, earnest | Sitting talking | B4 |
| Hero | holds up fingers: two, then eight (or six) | Counting (upper body, on the chair) | B4 |
| Hero | points out of the window at the sea | sitting Pointing | B4 |
| Hero | mimes hard work | KM_Mime_Work_Seated: a seated person mimes heavy digging with both arms then wipes the forehead with the back of one hand | KIM |
| Officer | looks the hero up and down, writes | mx/Sitting_Disapproval, then Asking_Question | HAVE |

**Play.** The player has the talk button and no English words: whatever the player says comes out as the hero's
own language (a muffled, warm, made-up language take). The hero's body does the rest.

P4-002  OFFICER  [slowly] Name?
P4-003  ALAN / ELLEN  [earnest, in their own language, unintelligible] (two seconds)
P4-004  OFFICER  [sighs] Uh-huh. [slowly] Age?
P4-005  ALAN / ELLEN  [in their own language, holding up fingers] (two seconds)
He counts the fingers and writes. (Alan holds up two, then eight. Ellen two, then six.)
P4-006  OFFICER  [slowly] Country?
P4-007  ALAN / ELLEN  [in their own language, pointing out of the window at the sea] (three seconds)
P4-008  OFFICER  [deadpan] The ocean. [writing] Great.
P4-009  OFFICER  [slowly] Job?
P4-010  ALAN / ELLEN  [in their own language, miming hard work] (three seconds)
P4-011  OFFICER  [tired] Sure. [writing] Sure.
He looks at the hero and writes what he can see.
P4-012  OFFICER  [mumbling, writing] Brown hair. [short pause] Brown eyes. [short pause] Tattoos. [sighs] Of course.
The name box stays empty longest. He taps it with the pen. He looks at the stamp. He writes.
P4-012a  SFX  A pen tapping on paper, three times. Then writing, slow capitals.

### P4.03  CUT P4-2  Status (20 s)
**INT. THE INTERROGATION ROOM. NIGHT.** (stage set)

He closes the file and opens it again at the front page. He inks the stamp. The stamp comes down. The camera holds
on it: **STATUS: ALIEN.** Above it, in the name box, in his tired capitals: **ALIEN.** He pushes the file into the
stack and is already reaching for the next one.

**Camera.** 1: Top down on the desk, the file filling the frame, the stamp falling into it. 2: Hold on the page
for three full seconds. 3: Out through the bars past the pigeon, out over the dark sea, and the picture turns to
ink.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Officer | closes the file | mx/Closing_A_Lid | HAVE |
| Officer | stamps it, hard | KM_Stamp_Paper | KIM |
| The stamp | in his fist, comes down | the stamp attached | PROP |
| Officer | reaches for the next file | mx/Seated_table_Idle | HAVE |
| Pigeon | on the sill, turns its head to the hero | bird: head turn | ART |

P4-013  SFX  The stamp. Hard.
P4-014  OFFICER  [flat] Okay, now you wait. `(old)`
Outside the bars, the pigeon. The last ink sketch: a boat, crossing a bay towards an island's lights.
P4-015  NARRATOR  [hopeful] Now my new story starts. `(old)`

---

## P5. ON UNCLE SAM

### P5.01  CUT  Title (6 s)
**INK, THEN THE BAY. DAY 10.**

The ink boat from P4's last sketch keeps moving, and the colour comes into it: blue water, white wake, a hard sun.
A card over it.

Card: **Day 10. Crownado Ferry Landing.** (`fl_ferry`)
P5-001  CAPTION  Ten days later... `(old)`

### P5.02  CUT P5-1  Thirty Days (50 s)
**EXT. THE BAY, THEN INT. CROWNADO FERRY LANDING, THE TERMINAL. DAY 10, LATE MORNING.** (`fl_ferry`)

The camp's boat crosses the bay in the sun, a white launch with a blue stripe, a canvas roof over its benches. The
released sit on the benches in orange shoes, plastic bags on their knees, squinting at the island as it comes
closer: palm trees, white walls, red roofs, the bridge behind. Gulls in the wake. It ties up at the Crownado
Ferry Landing's pier. The hero walks into the terminal through the pier's door with a plastic bag: a tall, bright
hall with a terrazzo floor and wood panels, the ticket windows and the DEPARTURES board on the back wall, rows of
benches facing them, the newsstand on the right with its magazines and postcards, the timetable and the fares on
the left wall. Sun through the front doors. OFFICER REYES gets up from a bench with a list: a man of forty-five in
a pressed uniform shirt, reading glasses, very still.

**Camera.** 1: Wide from the water, the boat coming at the camera, the island behind. 2: The hero stepping off
onto the pier, from behind, the TO THE FERRY sign over the terminal door. 3: Inside, wide from the newsstand: the
hero small in the tall hall, Reyes getting up. 4: Over Reyes's shoulder onto the hero for the talk; through the
glass front doors behind the hero, the taxi bay and a gull on a taxi's roof.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The camp's boat | crosses the bay, ties up | the camp's boat on a path | ART |
| The released, hero | sit on the benches with bags | mx/Sitting_Idle; lab Sitting_Idle | HAVE |
| Hero | stands, steps off, walks in with the bag | lab Sit_To_Stand, Walking_With_Shopping_Bag | HAVE |
| Reyes | gets up from the bench | mx/Sit_To_Stand | HAVE |
| Reyes | holds out the phone, then the paper | mx/Hands_Forward_Gesture | HAVE |
| Reyes | points at the boxes on the paper | mx/Pointing | HAVE |
| Reyes | small nods, very still | mx/Acknowledging | HAVE |
| Hero | takes the phone and the paper | Acknowledging (the props attached) | B4 |
| Hero | "Thank you, sir." | Quick Formal Bow | B4 |
| Travellers | wait on benches, read the board, buy a paper | mx/Sitting_Idle, Texting_While_Standing; ual/Counter_Idle_Loop (the newsstand) | HAVE |
| Gull | on the roof of a taxi outside the glass | bird: perch idle, head turn | ART |

P5-001a  SFX  An outboard engine slowing. Gulls. A rope on a cleat. Then the terminal: footsteps on terrazzo, a departures chime.
P5-002  REYES  [calling, calm] Hey, you! Wait a moment, please. `(old)`
*He comes over without hurrying and holds out a cheap phone in a plastic case.* (mx/Hands_Forward_Gesture)
P5-003  REYES  [explaining] We put the grammar and vocabulary apps on your phone. `(old)`
P5-004  REYES  [firm] Study them, and find a job as soon as possible. `(old)`
P5-005  REYES  [serious] We will test you regularly. `(old)`
He opens the paper: three empty boxes, **DAY 20, DAY 30, DAY 40**.
P5-006  REYES  [quietly, serious] You have to learn the language if you want to live in the US. `(old)`
P5-007  REYES  [warmly] Good luck. I really hope you make it. `(old)`
P5-008  ALAN / ELLEN  [carefully] Thank you, sir. `(old)`
P5-009  REYES  [kindly] You're welcome. Take care. `(old)`
On the paper, an address: **15 Tenth Street.** Through the glass doors, a gull on the roof of a taxi.

### P5.03  PLAY  The terminal doors
**INT. / EXT. CROWNADO FERRY LANDING, THE FRONT DOORS AND THE TAXI BAY. DAY 10.** (`fl_ferry`; the taxi bay
about (343, -1668))

The player has the hero, for the first time not running. A man sits on the ground by the terminal doors with a
paper cup: sixty, a grey beard, a navy watch cap, an old army jacket, a cardboard sign face down beside him. He
lifts the cup a little when people pass. The hero has twenty dollars.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | walks through the hall, free | lab KM_Walk, Walking_With_Shopping_Bag | HAVE |
| Cup man | sits on the floor, holds up the cup | mx/Sitting_Idle_2 (the cup attached) | HAVE |
| Hero | bends and puts a dollar in the cup | lab KM_Crouch_Down, KM_Put_Bag (the note attached) | HAVE |
| Cup man | thanks / shrugs | mx/Sitting_Thumbs_Up / Sitting_Disapproval | HAVE |
| Sal's taxi | waits in the bay, back door open | a parked car, the door open | CODE |

P5-010  CUP MAN  [hoarse, friendly] Spare a dollar, friend?
Give one:
P5-011  CUP MAN  [warmly] God bless. [short pause] I remember faces, friend. I remember.
Walk past:
P5-012  CUP MAN  [shrugs] Next time, maybe.
(He is the island's first stranger. He turns up again later, and he remembers which.)

Outside, in the taxi bay, a taxi waits with its door open: a yellow cab, dented on one wing, a roof sign, a
rosary hanging from the mirror.
P5-013  CAPTION  Get in the taxi. `(old)`

**Play.** Walk out through the front doors into the sun. The player can stand in the plaza and look; the only
thing to do is the taxi.

### P5.04  CUT P5-2  Too Fast (40 s)
**INT. SAL'S TAXI, IN THE TAXI BAY AT THE FERRY LANDING. DAY 10.**

Inside, the taxi smells of pine (a paper tree on the mirror next to the rosary). Bead seat cover, a radio playing
low, a photo of three children tucked in the sun visor. SAL, fifty, round, bald on top, a gold chain, a short
sleeved shirt with parrots on it, turns right round in his seat with his arm over the back of it. He talks like he
drives.

**Camera.** 1: From outside, through the open back door: the hero getting in. 2: From the back seat, beside the
hero: Sal turned right round, the windscreen and the plaza behind him. 3: Close on the caption as it runs into one
word. 4: Out through the windscreen as the taxi pulls out; the gull lands on the roof sign above the camera.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | gets into the back | lab Entering_Car (at the back door, mirrored) | HAVE |
| Hero | sits in the back | lab CL_Seat_Idle | HAVE |
| Sal | turns right round, talks with his whole body | mx/Sitting_talking, sitting_Pointing | HAVE |
| Sal | surprised, then delighted | mx/Sitting_Disbelief, Sitting_Thumbs_Up | HAVE |
| Sal | leans in to shout the word slowly | mx/Sitting_Yell | HAVE |
| Hero | "Please speak slowly", hands open | Sitting talking (upper body, on the seat) | B4 |
| Sal | turns back, hands on the wheel, pulls out | hands on the wheel by IK | CODE |
| Gull | lands on the roof sign | bird: land, perch idle | ART |

P5-014  SAL  [very fast, cheerful, one breath] Hey, welcome back, buddy! Long deployment, huh? Where to, what's the address? `(old)`
The caption shows it as one word: *Heywelcomebackbuddy! Longdeploymenthuh? Whereto, whatstheaddress?*
A new line appears among the hero's choices. It never leaves the game.
P5-015  YOU  [carefully, a little embarrassed] Sorry, I am new here. Please speak slowly. `(old)`
P5-016  SAL  [surprised, then delighted] Oh! You are new here. Not a sailor. No problem. `(old)`
P5-017  SAL  [very slowly, very loud, leaning in] ADDRESSSSS? `(old)`
P5-018  YOU  [carefully] To 15 Tenth Street.
P5-019  SAL  [cheerfully] Fifteen Tenth! [fast] Up the hill, nice houses, you're gonna love it. Buckle up!
A gull lands on the roof sign as he pulls out.
P5-019a  SFX  The meter clicking on. Tyres squealing out of the bay. The radio turned up.

### P5.05  PLAY  The ride
**INT. / EXT. SAL'S TAXI, UP 4TH ST OVER CROWN HILL. DAY 10.**

The camera is free inside the taxi. Sal drives fast across the island, up 4th St, one hand on the wheel, the other
talking. Out of the windows: palm trees, white houses, people on the pavements, the sea in flashes between the
buildings. Sal drives fast and well and very close to everything.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Sal | drives, glances back, talks | mx/Sitting_talking, hands on the wheel by IK | HAVE |
| Sal | reads the paper, squinting, one eye on the road | mx/Sitting_Disbelief (the paper attached) | HAVE |
| Sal | points out of the windows | mx/sitting_Pointing | HAVE |
| Sal | proud of himself | mx/Sitting_Thumbs_Up | HAVE |
| Hero | sits, looks around | lab CL_Seat_Idle, CL_Seat_Look_Back | HAVE |
| Hero | holds the paper forward between the seats | an arm reach by IK | CODE |
| The street | traffic, people walking | the traffic and the crowd | CODE |

**Play.** The player looks where he says, and answers. Each look and each line is free; there is no wrong one, only
gold for the pins.

P5-020  SAL  [glancing back] Your... NAME? `(old)`
No answer. The hero holds out the release paper. He reads it at forty miles an hour, one eye on the road.
P5-021  SAL  [reading, squinting] A... L... I... [short pause, delighted] Alan! Nice to meet you, Alan!
P5-022  SAL  [reading, squinting] A... L... I... [short pause, delighted] Ellen! Nice to meet you, Ellen!
The hero does not correct him.

P5-023  SAL  [curious] So... can I ask? How old are you? `(old)`
P5-024  YOU  [carefully] I am twenty-eight years old. (Alan) / I am twenty-six years old. (Ellen)
P5-025  SAL  [laughs] Twenty-eight? Nice! Age is just a number, my friend. (Alan) `(old pattern)`
P5-026  SAL  [laughs] Twenty-six? Nice! Age is just a number, my friend. (Ellen) `(old pattern)`
P5-027  SAL  [proudly] Me? I am fifty. I drive this taxi every day. I love it! `(old)`
*He slaps the dashboard.* (mx/Sitting_Thumbs_Up)
P5-028  SAL  [curious] And what do you do? What is your job? `(old)`
The player picks the job the hero had at home (the old vocations). One line each:
P5-029  YOU  [carefully, a little proud] I am a teacher. / I am a nurse. / I am an engineer. / I am a cook. / I am a driver. / I am a student. `(old pattern)`
P5-030  SAL  [impressed] Wow! [short pause] OK! Respect, my friend. Respect.
(It is the last time anyone is impressed.)

The top of Crown Hill. He slows for the view: the bay, the bridge, the whole island laid out below in the sun.
P5-031  SAL  [proud, warm] Welcome to Coronado, my friend. You will like it here. Sun, sea, and good people. `(old)`
P5-032  SAL  [pointing] Look left: the stadium.
P5-033  SAL  [pointing] Look right: the hospital.
P5-034  SAL  [pointing] Straight on: the beach.
Each thing the player looks at as he says it drops a pin on the map (three pins = gold).
P5-035  SAL  [curious] Is this your first time in America? `(old)`
P5-036  YOU  Yes, it is. `(old)`
P5-037  SAL  [warmly] Don't worry. People here are friendly. Have fun! `(old)`

### P5.06  CUT P5-3  Good People (25 s)
**EXT. AMBER AVE AT 7TH ST. DAY 10, AFTERNOON.**

Down Amber Ave, the high street: shop fronts, awnings, people with shopping, a bus. At 7th, a red light, and Sal
stops for it like a good man. A big silver pickup does not. It hits the back of the taxi. The hero is thrown
forward against the seat belt. The DRIVER is out before his truck has stopped rolling: forty-five, red in the
face, a golf shirt, sunglasses pushed up on his head. On the traffic light's arm, a crow.

**Camera.** 1: Wide from the pavement: the taxi at the red, the pickup coming into frame. 2: Inside, beside the
hero, the hit: the world jolts. 3: Out of the back window: the driver coming at the camera, shouting. 4: Over the
hero's shoulder at Sal, hands up, calm.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| The pickup | hits the back of the taxi | traffic hook (drive a car into a car) | CODE |
| Hero | thrown forward in the seat | lab CL_Seat_Crash | HAVE |
| Driver | out of his truck, yelling, arms going | mx/Exiting_Car, Yelling, Angry_Gesture | HAVE |
| Sal | hands up, in his seat | KM_Hands_Up (the upper body, on the seat) | KIM |
| Sal | looks back over his shoulder at the hero | mx/Sitting_talking | HAVE |
| Crow | on the traffic light's arm, head turns to the taxi | bird (crow): perch idle, head turn | ART |
| Pedestrians | stop and stare | crowd A_STARE | HAVE |

P5-038  SFX  A crunch. Glass tinkling. A horn held down.
P5-039  DRIVER  [furious, fast] Are you kidding me?! You stopped! Who stops?! It's a yellow, you idiot, it's a YELLOW!
Sal's hands go up (KM_Hands_Up).
P5-040  SAL  [calm, over his shoulder] Stay in the car, buddy.

### P5.07  PLAY  Your call
**EXT. AMBER AVE AT 7TH ST. DAY 10, AFTERNOON.**

Four ways. No wrong one; each costs or pays something. The pickup's door hangs open, its engine running.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Sal | gets out with open hands | mx/Exiting_Car, Hands_Forward_Gesture | HAVE |
| Driver | calms down | mx/Disappointed, Acknowledging | HAVE |
| Hero | gets out with hands up | lab CL_Exit_Hands_Up | HAVE |
| Driver | confused, then lets it go | mx/No, then Disappointed_2 | HAVE |
| Hero | gets out and fights | lab Exiting_Car, Fight_Idle and the fight set | HAVE |
| Driver | hits back, takes hits | mx/Punching, Head_Hit, Stumble_Backwards | HAVE |
| The crowd | phones out, filming | crowd A_FILM | HAVE |
| Hero | gets into the pickup and drives off | lab Entering_Car, hands on the wheel by IK | HAVE |
| Driver | runs after it, shouting | mx/Running, Yelling_Out | HAVE |
| Sal | shouts after the hero, laughing | mx/Yelling_Out | HAVE |

**Stay in the car.** Sal gets out with open hands.
P5-041  SAL  [calm, open hands] Sorry! My fault! No problem! [short pause] No problem, my friend.
P5-042  DRIVER  [deflating, muttering] ...Yeah. [sighs] Yeah, OK. Whatever.

**Get out and say it.**
P5-043  YOU  [hands up] Sorry!
P5-044  DRIVER  [confused, calming] What? [short pause] Sorry? [sighs] ...OK. OK. Forget it.

**Get out and hit him.** He hits back. Phones come out (crowd A_FILM). One star.
P5-045  DRIVER  [shouting, hit] Hey! HEY! [to the crowd] You see that? You all see that?!
P5-046  WALLA  [excited] Oh! Oh, he hit him! Film it, film it!

**Take his car** while he is shouting at Sal: the door is open, the engine running. Two stars.
P5-047  DRIVER  [disbelief, then screaming] That's... that's MY CAR! [shouting] SOMEBODY CALL THE COPS!
P5-048  SAL  [shouting after the hero, laughing despite himself] Buddy! BUDDY! Not like that!
P5-048a  SFX  (a star) A siren starting up two streets away.

**Play.** The player chooses by doing. Staying or saying sorry goes straight on to 15 Tenth Street (P5.09). A star
starts a real police chase: the player learns what a patrol car does, until Sal comes (P5.08).

### P5.08  CUT P5-4  Not You (20 s)
**EXT. WHEREVER THE HERO ENDED UP, THEN AN ALLEY. DAY 10, AFTERNOON.**

Only after a star. Sirens two streets away, getting closer. Sal's taxi pulls alongside wherever the hero ended
up, the dented back end rattling, back door open. He sees the release paper still in the hero's hand, and for once
he is not smiling.

**Camera.** 1: Wide: the taxi swinging in beside the hero, the door flying open. 2: From the back seat: Sal turned
round, serious. 3: Through the windscreen down a narrow alley, headlights off, bins and fences flicking past, blue
light flashing across the end of it and going.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Sal's taxi | pulls alongside the hero | traffic hook (drive a car to a point) | CODE |
| Hero | gets in fast | lab Entering_Car | HAVE |
| Sal | serious, points at the seat | mx/sitting_Pointing | HAVE |
| Sal | drives the alley, points at each turn | mx/sitting_Pointing, hands on the wheel by IK | HAVE |
| Hero | ducks down in the back | lab CL_Seat_Cower | HAVE |
| The stars | blink out | the wanted level | CODE |
| Pigeon | on an alley fence, head turns as they pass | bird: perch idle, head turn | ART |

P5-049  SAL  [serious for once, low] No police for you, my friend. Not you. [short pause] Get in.
He takes an alley with his lights off until the stars blink out (sitting_Pointing at each turn).
P5-050  SAL  [quiet, fast, to himself] Left... left... and nobody saw nothing. [chuckles] Twenty years, baby.

### P5.09  CUT P5-5  Next Time You Pay (30 s)
**EXT. 15 TENTH STREET, THE FRONT PATH. DAY 10, LATE AFTERNOON.** (home, `n_hs_b6_tenth`)

The brick house on the hill, 15 Tenth Street, in warm low sun: a tudor brick house, a red front door, two trees,
a short path. The street is quiet; a sprinkler ticks on a lawn. The hero gets out with the plastic bag and the
paper. Sal leans across to the window, his arm along the back of the passenger seat. On the roof of the house, a
gull.

**Camera.** 1: Wide from across the street: the taxi at the kerb, the house behind, the gull on the roof. 2: Low
through the passenger window onto Sal, the hero standing outside. 3: The taxi goes, too fast; the camera stays on
the hero in the street, then tilts up to the gull as it turns its head back to the hero, and comes down to the
player's own camera.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | gets out of the taxi | lab Exiting_Car (the back door) | HAVE |
| Sal | leans across, talks, points down the hill | mx/Sitting_talking, sitting_Pointing | HAVE |
| Sal | hands the card out of the window | mx/sitting_Pointing (the card attached) | HAVE |
| Hero | takes the card, waves | Waving (3) | B4 |
| Sal | waves, drives off too fast | mx/Waving_2; the car by code | HAVE |
| Gull | on the roof, watches the taxi go, turns its head back to the hero | bird: perch idle, head turn | ART |

P5-051  SAL  [helpful] Listen. 6 Seven, on Ninth Street. They need a cashier. Go and ask them. Say: I want a job. `(old pattern)`
(6 Seven `ss_hs_b6`, the old Hilltop Market: one street down the hill from the house, a 24-hour shop on the ground
floor of cream stucco flats, navy signs either side of its door. It goes on the map as he says it.)
P5-052  SAL  [grinning] It's on Uncle Sam this time, but next time you pay. `(old)`
P5-053  ALAN / ELLEN  [warmly] Thank you! Have a nice day! `(old)`
P5-054  SAL  [cheerfully] You too, buddy! See you around! `(old)`
He hands over a card: **S**. The taxi goes, too fast. A gull on the roof of the house watches it go, then turns
its head back to the hero.
P5-054a  SFX  Tyres. A horn, two toots, round the corner. Then the street: the sprinkler, a dog far off.

### P5.10  PLAY  The island is open
**EXT. 15 TENTH STREET. DAY 10, LATE AFTERNOON.**

The player has the hero and the whole map. The letter **H** is on the front door.

**Animation.**
| Who | Does | Clip | From |
|---|---|---|---|
| Hero | the player's own movement | lab Batch 1 to 3 and KM_* | HAVE |
| The street | neighbours, a car going by, a dog walker | the crowd and the traffic | CODE |
| Gull | on the roof, then gone | bird: take off | ART |

**Play.** No word on the screen. The front door is the story; everything else is the island.

---

### Clips this part needs

**B4** (the hero; on the Drive, to bake for the new body): Climbing Down ladder, Looking, Hand Raising, Talking (1),
Box Idle, Waving, Waving (3), Thankful, Acknowledging, Shove Reaction (1), Stunned, Shaking Hands 2, Sitting
talking, Counting, sitting Pointing, Quick Formal Bow.

**MIX** (Mixamo, to download on Yasin's PC):
- **Sitting Laughing**: Ivan on the ground in the dust, laughing at his own jaw (P3.10).

**KIM** (Kimodo takes):
- `KM_Caught_Ankle_Fall`: a person climbing a fence is pulled backward and falls onto the ground on the chest
- `KM_Hands_On_Head_Kneel`: a person drops to both knees and puts both hands on top of the head
- `KM_Stamp_Paper`: a seated person lifts one fist and brings it down hard on a desk like stamping a paper
- `KM_Hands_Up`: a frightened person slowly raises both open hands above the head and stands still (Sal uses the
  upper body only, seated)
- `KM_Get_Down`: a frightened person slowly lies face down on the ground with both arms spread wide (the hero
  going flat for the trailer)
- `KM_Crawl_Belly` **NEW**: a person lies flat on the stomach and crawls forward using the elbows and knees (under
  the trailer, P2.07; under the net, P3.04; Omar)
- `KM_Tear_Fence` **NEW**: a big man grips the air at chest height with both hands and wrenches it back and down
  with his whole body (Ivan and the fence panel, P2.03)
- `KM_Run_Slide` **NEW**: a running person drops low onto one hip and slides feet first along the ground then gets
  up running (the low beam, P3.04)
- `KM_Sit_Yawn` **NEW**: a tired seated person stretches both arms up in a big yawn then slumps forward asleep (Mei,
  P3.07)
- `KM_Mime_Work_Seated` **NEW**: a seated person mimes heavy digging with both arms then wipes the forehead with the
  back of one hand (the job, P4.02)
