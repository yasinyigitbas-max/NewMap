# ALIEN STATUS: cutscenes and animation

Yasin, 28 Nov: "lots of cut scenes and animations everywhere based on the animations we have (both used and
unused ones yet and with custom takes from kimodo if need be)."

This file says how the 115 cutscenes in the mission files are made from the clips that exist, which unused clips
they bring into use, and which new takes they need. Brought in line with `DECISIONS.md` and the review's clip
list on 30 Nov (P4 moved to the night of the capture, W1 to day 13, Harbor Systems, Ivan in Dani's place, the
Kimodo list fixed). Clip names are exactly as in the libraries (surveyed 28 Nov):
- **mx/** = the Mixamo set fitted to the crowd figures, 310 clips (`characters/mixamo/_index.json`). Many are
  fitted but not called by any code yet: those are marked *(unused)* the first time they appear.
- **ual/** = Quaternius UAL, 159 fitted (`OUT/make_anims_pro.log`).
- **lab** = the new player body's own 130 clips (`traversal_lab/traversal/character/clips/`), with the Kimodo
  takes `KM_*`.
- **batch 4** = the same Mixamo catalogue downloaded for the new body (`reports/Mixamo clip list by name.md`,
  rows 86–369): 272 arrived, most not baked yet.

## 1. What exists today, and what that means
| Fact (from the code and the boards) | So the cutscenes... |
|---|---|
| **No cutscene or camera-direction system.** Only the player's, the car's and the bike's cameras. | need a small director built first (section 2). |
| **No faces, no lip sync, no eye look.** Talk is a voice clip, a body gesture and a caption. | are acted with the whole body, staged wide or over a shoulder, and never held on a talking face. |
| The new player body has few acting clips baked (sit, type, phone, doors, car, carry, the fight set). The acting catalogue for it is **batch 4, downloaded and unbaked.** | need a batch-4 bake for the hero: the clips in section 4 marked **H**. |
| Near NPCs on the new bodies show the old figures' acts by pose copy. | can use any mx/ clip on any NPC now. |
| The crowd already has acts that are scenes in themselves: sit, phone, film, duck, beg, wave, chat, argue, fight, give, stare, call, cheer, nod, no. And hooks: place an actor, walk or run them to a point, start a fight between two people, make onlookers stare and film, pull a car over, drive a car to a point, hold a car. | are mostly these hooks, in order, with a camera. |
| **No hug** (a handshake plays), no hands-up (ual/Surprise is held), no real driving clip (hands are placed by IK), no swim stroke (canoe paddling plays), no eating or sleeping in use, no floor sit (kneeling plays), no melee-weapon swing, no throw. | avoid them, cheat them, or order them (section 5). |
| **Birds are sound only. No shark. No boat moves.** | need a bird model with five poses and a fin (section 6). |
| No children's bodies among the new NPCs (the crowd scales adults down). | have no child near the camera: the paper boy of 4.1 is a man, the class at the school gate is seen from across the road. |
| **No faces** (decided 30 Nov, `DECISIONS.md` 9). | play every beat written on a face with the body: turning away, a hand on a shoulder, a step back, a wide shot. Kisses are wide shots or silhouettes. |

## 2. The director (to build; small)
A cutscene is a list of steps, like the old game's `StoryDirector` list, with seven step kinds:
1. **shot**: put the camera on a named mark; static, slow push, pan, or follow an actor. Over-shoulder marks hang
   off an actor.
2. **place**: put an actor on a mark (the crowd's actor hook), with a body and an outfit.
3. **move**: walk, jog or run an actor to a mark (the crowd hook).
4. **clip**: play a clip on an actor, once or looped, with a blend in.
5. **say**: a voice clip and its caption (English, Turkish under it), with a talk gesture underneath.
6. **prop**: show, hide or attach a thing (a glass, a paper, a stamp, a gun, a bird).
7. **world**: a traffic or crowd hook (drive a car to a point, pull one over, start a fight, make onlookers film,
   set the hour, start the rain).
Hold to skip, as in the old intro (*"Hold to skip"* `(old)`). A cutscene always starts and ends in the same
camera the player has, so there is no cut to black between play and scene.

## 3. House style
- **20 to 60 seconds.** Three to six shots. The long ones (the offer, the hearing) are broken by a choice.
- **Something moves in every shot**, and it is not a mouth: a car arrives, a glass breaks, a paper is stamped,
  somebody sits down hard.
- **Wide and over the shoulder.** We have bodies and no faces, so the camera reads posture: Vince's hand on a
  shoulder, Rhodes sitting perfectly still, Finch never lowering the binoculars, Ivan filling a door.
- **Every speaker has a body of their own:**
  - {H}: quick, hands everywhere (mx/Talking_3, Arm_Gesture, Hands_Forward_Gesture), then mx/Drunk_Idle_Variation.
  - Sal: turns right round in his seat (mx/Sitting_talking, sitting_Pointing, Sitting_Thumbs_Up).
  - Reyes: hardly moves (mx/Seated_table_Idle, Acknowledging); takes his glasses off (a new take).
  - Rhodes: still. mx/Standing_W_Briefcase_Idle, Cocky_Head_Turn *(unused)*, and nothing else. The stillness is
    the character.
  - Vince: big and warm (mx/Standing_Greeting, Patting *(unused)*, Counting, Pointing_back_thumb).
  - Finch: mx/Looking (hand shading eyes) with binoculars attached, Telling_A_Secret, Counting, Terrified.
  - Ivan: mx/Fighting_Idle as his normal standing pose, Taunt, Fist_Pump, Shaking_Hands_1.
  - Grace: mx/Talking_At_Watercooler *(unused)*, Hand_Raising *(unused)*, Thankful.
  - Orla: slow, tall, mx/Old_Man_Walk *(unused)* slowed for the long tired walk, Quick_Formal_Bow, Arm_Gesture.
  - Zib: mx/Waving at everything, Excited, Sitting_Clap, and writing (a new take). Silent until 4.4: its chirps
    and clicks are SFX ids, not voice lines.
  - Goo: no skeleton. A blob with a squash, a stretch and a split.
- **A bird in every frame.** One prop bird on a wire, a post, a sill or a roof in every cutscene, never at the
  centre, its head turned to the hero. Nobody mentions it until W1. It is in the old ink sketches' margins too.
- **Voices:** every speaker has a voice of their own (`script/README.md`); no named person's voice is used for
  anyone else, and never two alike in a scene.

## 4. The clips, by what the scenes need
**H** = the hero needs it, so it must be baked from batch 4 for the new body. *(unused)* = fitted today and not
called by any code: these scenes are what bring it into use.

| Need | Clips we have |
|---|---|
| Stand and talk | mx/Talking, Talking_2, Talking_3, Talking_4, Talking_5, Telling_A_Secret **H**; mx/Talking_At_Watercooler *(unused)*; for the hero's standing question, batch 4's Talking (Asking A Question With One Hand). (mx/Asking_Question is a seated clip: see Sitting.) |
| Small reactions | mx/Agreeing, Acknowledging, No, Sarcastic_Head_Nod, Disappointed, Disappointed_2, Thankful **H**; mx/Thankful_2, Cocky_Head_Turn, Hand_Raising *(unused)* |
| Greeting | mx/Waving, Waving_2, Waving_4, Standing_Greeting, Shaking_Hands_1, Shaking_Hands_2 **H**; mx/Waving_3, Salute, Quick_Formal_Bow, Patting, Kiss *(unused)* |
| Pointing and showing | mx/Pointing, Pointing_Forward, Pointing_back_thumb, Hands_Forward_Gesture, Arm_Gesture, Counting **H** |
| Anger | mx/Angry_Gesture, Insult, Threatening, Yelling, Yelling_Out, Standing_Arguing; mx/Standing_Arguing_2, Angry, Stomping *(unused)* |
| Joy | mx/Cheering, Standing_Cheering, Fist_Pump, Victory, Excited **H**; mx/Rallying *(unused)* |
| Fear and shock | mx/Terrified, Looking; ual/Surprise; mx/Running_Away_Scared, Look_Behind_Run, Run_Look_Back, Stumble_Backwards *(unused)* |
| Sitting | mx/Asking_Question (seated), Stand_To_Sit, Sit_To_Stand, Sitting_Idle, Seated_table_Idle, Sitting_talking, sitting_Pointing, Sitting_Thumbs_Up, Sitting_Disapproval, Sitting_Disbelief, Sitting_Yell, Sitting_Clap, Cheering_While_Sitting, Angry_Gesture_sitting; mx/Having_A_Meeting_Male, Having_A_Meeting_Female, Dice_Idle, Cards *(unused)*; lab Stand_To_Sit, Sitting_Idle, Sit_To_Stand |
| On the floor | mx/Kneeling, Kneeling_Pointing, Laying_Idle, Getting_Up, Situp_To_Idle; mx/Sitting_Idle_2 (a real floor sit), Fallen_Idle, Sleeping_Idle, Praying, Praying_2 *(unused)* |
| Desk and paper | mx/Typing, Sit_To_Type, Type_To_Sit, Opening_A_Filing_Cabinet, Using_A_Filing_Cabinet, Closing_A_Lid *(unused)*; lab Typing, Type_To_Sit |
| Phone | mx/Talking_On_Phone, Talking_On_A_Cell_Phone, Talking_Phone_Pacing, Talking_on_phone_arguing, Angry_talking_phone, Texting_While_Standing, Standing_Using_Touchscreen_Tablet; mx/Start_Talking_On_A_Cell_Phone, Pacing_And_Talking_On_A_Phone *(unused)*; lab Male_Talking_On_The_Cell_Phone, Texting_While_Standing |
| Doors | lab Open_Door_Outwards, Opening_Door_Inwards; mx/Opening_locked, Opening_slide_door *(unused)* |
| Giving and taking | ual/Counter_Give, Counter_Show, Interact; mx/Tender_Placement, Bartending |
| Carrying | lab KM_Pick_Box, KM_Put_Box, KM_Pick_Bag, KM_Put_Bag, Walking_With_Shopping_Bag, Jogging_With_Box; mx/Walking_Carry, Box_Idle, Walk_With_Briefcase |
| Carrying a person | mx/Carrying_Turn, Being_Carried_pick_up, Being_Carried_walking, Being_Carried_out_down *(unused)* |
| Drunk, hurt, tired | mx/Drunk_Idle_Variation, Injured_Walking_arm, Injured_walking_leg, Wiping_Sweat, Neck_Stretching; mx/Walking_Drunk, Drunk_Turn, Drunk_Walking_Turn, Injured_Turn_Left *(unused)*; ual/Bandage_Loop, Idle_Tired_Loop |
| Fights | lab Fight_Idle, Fight_Cross, Fight_Hook_Lead, Fight_Hook_Rear, Fight_Combo, Fight_Jab_Elbow and the six Fight_Hit clips; mx/Fistfight_Taunt, Taunt, Punching, Hook, Head_Hit, Big_Hit_To_Head, Hit_To_Body |
| Going down, getting up | mx/Knocked_Out, Knocked_Out_2, Fall_Flat, Falling_Down_on_ass, Shoulder_Hit_And_Fall, Hit_On_The_Back, Shove_Reaction, Shoved_Reaction_With_Spin, Tripping, Stunned, Spat_In_Face, Standing_Up, Standing_Up_2 *(mostly unused)*; mx/Hit_By_Car *(unused)* |
| Caught | mx/Restrain, Kneeling, Hostage_Situation_Idle_Hostage; mx/Hostage_Situation_Idle_Villain, Being_Strangled *(unused)* |
| Guns | mx/Pistol_Idle, Aiming_Gun, Shooting_Gun, Reloading, Walk_With_Rifle; lab Pistol_Idle, Rifle_Standing_Idle, Walking_While_Aiming_Rifle, Gun_Reload_While_Walking, Reloading_Rifle_While_Standing (aim and shot are solved in code). Pistol holds for the service and polymer pistols; the long-gun holds for the sawn-off, shotgun, SMG and rifle. |
| Giving up at gunpoint | KM_Hands_Up (*"Hands up!"*, and *"Drop it!"* with the prop let go on the first frame), KM_Get_Down (*"Get down!"*), KM_Hands_On_Head_Kneel; mx/Stunned (*"Stop!"*), lab Exiting_Car (*"Get out!"*) |
| Melee (holds still to be built) | the bat, crowbar, golf club and knife are props in the kit with no hold yet; lab Fight_Idle is the stance until they have one |
| Sneaking and cover | lab Cover_Idle, Crouch_Cover_Idle, Stand_To_Cover, Crouch_Look_Around_Corner, KM_Crouch_Walk; mx/Sneaking_Forward |
| Climbing and falling | everything in the lab's traversal set (Running_Jump_Climb, Jump_To_Braced_Hang, Braced_Hang_To_Crouch, Sprint_To_Wall_Climb, KM_Climb_Up, KM_Beam_Walk, KM_Ledge_Sidle_Left, Vault_1_Hand, Vault_2_Hands, KM_Land_Roll, Hard_Landing, Climbing_Down); mx ladder set *(unused)*: Start_Climbing_Ladder, Climbing_ladder_slow, Climbing_Ladder_fast, Climbing_To_Top_ladder, Climbing_Down_ladder |
| Cars | lab Entering_Car, Exiting_Car; hands on the wheel by IK |
| Medical | mx/Administering_Cpr, Receiving_Cpr; ual/Bandage_Loop, Fixing_Kneeling |
| Work | mx/Bartending, Working_On_Device_crouched; mx/Wheelbarrow_Walk, Push_Stop *(unused)*; ual/Push_Loop, Farm_Watering, Fish_Cast, Fish_Reel *(unused)* |
| Dance and show | mx/Dancing, Dancing_2, Northern_Soul_Dance, Shuffling, Silly_Dancing, Step_Hip_Hop_Dance, Shopping_Cart_Dance, Rapping, Singing, Moonwalk *(all unused)*; ual/Dance_Loop |
| Waiting | mx/Idle_Transition, Looking_Around_idle, Arm_Stretching, Smoking; mx/Swatting_Bugs, Jumping_Rope, Drinking_Fountain, Finding *(unused)* |

That is about ninety clips that are fitted today and never played, brought into use by the scenes below.

## 5. New takes to order
Kept short on purpose (Yasin: be frugal; check the Drive first; one plain sentence, no full stop inside it, no
decimals; Kimodo is weak at anything held in the hands, so every take below is empty-handed, and props are
attached afterwards).

**First, from batch 4, already on the Drive:** bake the **H** clips of section 4 for the new body. No new
downloads.

**Then, Kimodo: 42 takes in all** (the 16 new ones for the prologue and chapter 1 in `script/CLIPS_P_CH1.md`
section 3, and the 26 below; name and the prompt, as one sentence). Fixed after the review (30 Nov):
- **No take holds a prop.** Every prompt is empty-handed; the glasses, the notes, the dart and the keys are
  attached afterwards by the director's **prop** step.
- **No take needs two people.** A hug is one person's half (KM_Hug), mirrored for the other and placed by the
  director; Ivan's lift in 3.3-1 is Mixamo's own matched pair (mx/Carrying_Turn on Ivan, Being_Carried_pick_up on
  you), so KM_Lifted_Hug is gone.
- **Darts are overhand:** a new KM_Dart_Throw. KM_Throw_Keys stays for keys and the shirt (underhand).
- **Kimodo makes bodies on a flat floor.** Takes that need no floor or a piece of furniture are flagged ⚑ in the
  last column, with how they are made.

| Take | Prompt | ⚑ |
|---|---|---|
| KM_Hands_Up | a frightened person slowly raises both open hands above the head and stands still | |
| KM_Hands_On_Head_Kneel | a person drops to both knees and puts both hands on top of the head | |
| KM_Caught_Ankle_Fall | a person climbing a fence is pulled backward and falls onto the ground on the chest | made from standing, arms up; the fence is placed |
| KM_Hug | a person steps forward and wraps both arms around the air at chest height and holds still | one half; mirrored for the other person |
| KM_Cant_Move_Bed | a person lying on the back strains to lift the head and shoulders but cannot move the arms | made on the floor; the bed is placed under it |
| KM_Float_Up | a person lying on the back on the floor goes stiff with the arms and legs hanging loose | ⚑ no floor: the rise is moved by code (and reversed for coming down) |
| KM_Melt | a standing person sags at the knees and sinks straight down to the floor as if melting | |
| KM_Reform | a person lying curled on the floor uncurls and sits up slowly looking at both hands in confusion | |
| KM_Stamp_Paper | a seated person lifts one fist and brings it down hard on a desk like stamping a paper | made on a chair-height box; the desk is placed |
| KM_Glasses_Off | a seated person lifts one hand to the face and lowers it slowly then rubs both eyes with the other hand | made on a chair-height box; the glasses are attached |
| KM_Write_Notebook | a small person holds one palm flat like a notebook and writes on it quickly with the other hand | |
| KM_Throw_Keys | a person tosses a small object underhand to someone a few steps away | |
| KM_Catch_Keys | a person catches a small object with one hand at chest height | |
| KM_Dart_Throw | a person stands side on and lifts one hand beside the ear then flicks the forearm forward in a short overhand throw | new: darts (1.4, the league, dates) |
| KM_Glass_Smash | a drunk angry person swings one arm wide and hits a wall then pulls the hand back in pain | |
| KM_Hold_Hurt_Hand | a person hunches over holding one wrist tightly against the stomach in pain | |
| KM_Sign_Here | a big friendly man leans over a table and taps it three times with one finger | made over a waist-height box; the table is placed |
| KM_Count_Money | a person holds both hands together at chest height and flicks one thumb quickly again and again | empty-handed; the notes are attached |
| KM_Binoculars | a person holds both fists up to the eyes like binoculars and slowly scans the sky | |
| KM_Walk_Backwards_Wary | a nervous person walks slowly backward while watching something above | |
| KM_Get_Down | a frightened person slowly lies face down on the ground with both arms spread wide | |
| KM_Swim_Crawl | a person lying face down on the floor sweeps the arms over in a front crawl and kicks the legs | ⚑ no water: made lying down, the body lifted to the surface by code; first try Mixamo's own swim clip on the PC, and Batch 4's Paddling until either exists |
| KM_Pulled_Under | a person standing upright jerks down suddenly with both arms flung up above the head | ⚑ made standing; the sinking is moved by code under the water line |
| KM_Touch_Wall | a person stops and reaches out one hand to touch a flat wall in front in disbelief | made standing; floated at the water line by code |
| KM_Hold_Hands_Walk | a person walks slowly with one arm held out low to the side as if holding someone's hand | paired by mirroring (`ROMANCE.md`) |
| KM_Pool_Shot | a person leans low over a table and pushes one arm forward sharply | made over a waist-height box; the cue is attached (`ROMANCE.md`) |

In the chapter 1 list (`script/CLIPS_P_CH1.md`) two more need the same care: **KM_Fall_Onto_Bed** ⚑ (furniture:
made as a fall onto the knees and then face down on the floor, the bed placed under it and the fall shortened) and
**KM_Swing_Wide** ⚑ (on a table: made on the floor, the body raised onto the table by code).

Anything with a thing in the hand (a pistol, a long gun, the bat, the crowbar, the golf club, the knife, a
molotov) is done the way the lab already does guns: the prop is placed and the arms are solved to it. Kimodo
fails on held props, so no take here holds one. The **melee swings** (bat, crowbar, golf club, knife) come from
Mixamo's own bat and sword swings, with the prop attached. **Throwables** (the molotov; the tyres, wheels and bins
Ivan throws) need a throw in code (release point, arc, landing, the fire) and a clip: a Mixamo throw from the PC
(search *Throw*), with KM_Dart_Throw as the fallback for the arm; the bottle is attached afterwards.

## 6. Things that are not people
| Thing | Needs |
|---|---|
| **Bird** (gull, pigeon, crow: one rig, three skins) | perch idle with a blink; head turn to follow a target; hop; take off and land; and the one that matters: **head turns right round, eye goes green, no blink.** Also a one-frame green flick of the eye (P2-2). |
| **The boats** | the small boat of P2-1 (runs in without lights to the sea wall on 1st St), the camp's boat of P3-5 and P5-1 (from the camp's jetty to the Ferry Landing) and the Navy patrol boat of 4.1 and 4.3 (a searchlight, a loudspeaker): hulls that move on a path, with people seated or standing in them |
| **The barge** | the crew's production barge about a kilometre out: the painted screen of sea and sky facing the island, a ladder, the CREW door, a corridor, a control room with the bird feeds (`PLACES.md` section 4) |
| **Helicopter** | one that chases (five stars; 2.7, 3.7, 4.2, 4.3): a flyer on a path with a searchlight cone; never landed, never shot down |
| **Shark** | a fin that circles and goes under; one lunge from below. Never seen whole. |
| **Orla, Zib** | on the same skeleton as the NPCs, so every clip above works (`LOOKS.md`). Zib scaled to one metre twenty, with five rigged fingers and a sixth that copies the little finger's bones; Orla scaled to two metres ten, all her clips slowed a fifth. |
| **Goo** | a soft body: idle wobble, squash and stretch, split into five, flow under a door, fill a tank. |
| **Puddle** | you become one (Orla's word in 1.6, your own *"Puddle."* from 4.2) and come back: KM_Melt into a flat green mesh that keeps the hat; KM_Reform out of it. |
| **The ship** | hover, a beam, a glass floor showing the baked city far below, water rising off the hull; sinks under the bay to sleep by day (from 4.1). |

## 7. Animations everywhere (not cutscenes)
The world between scenes is never a still picture. All of this exists already and is switched on wherever it
fits:
- every **stranger** is doing something when you find them: mx/Looking_Around_idle with a map, Yelling_Out,
  Working_On_Device_crouched at a dead car, Kneeling_Pointing by a drain, Texting_While_Standing;
- every **open room with a counter** (the 53 of `PLACES.md`) has the clerk's ual/Counter_Idle_Loop, Counter_Show
  and Counter_Give, and people browsing; the shut shops have nobody inside (a sign and a painted window);
- every **club** has its own loop: mx/Dancing set at Dance Night (the English Club `ec_apt_b2`, Thursdays),
  ual/Fish_Cast and Fish_Reel at the end of the pier, mx/Dice_Idle and Cards at Yusuf's table in Tenth Street
  Park, Jumping_Rope and Push_Up_To_Idle at the gym club in Planet Fitless (`pf_un_se`), mx/Bartending at
  Omar's fryers for the Community Kitchen (KFP `kfp_ind_ne`), Singing and Rapping for the busker, KM_Dart_Throw at
  the darts league;
- every **race** has a start line: somebody with a flag (mx/Rallying), a crowd (Cheering, Fist_Pump), drivers
  leaning on doors (Idle_Transition, Smoking);
- **busted:** mx/Restrain on you, then you wake on a bench (Sitting_Idle to Sit_To_Stand);
- **wasted:** mx/Knocked_Out; then your bed (Sleeping_Idle, Situp_To_Idle) or the hospital (Laying_Idle);
- people **at gunpoint**: the right word and they give up (KM_Hands_Up, KM_Get_Down, KM_Hands_On_Head_Kneel), the
  wrong one and they do something silly (mx/Waving from the floor, Looking_Around_idle for a car that is not
  there); the knocked down and the shot: mx/Knocked_Out, then Getting_Up and Disappointed (key people always get
  up);
- the crowd's own life goes on behind everything: phone calls, quarrels, people filming you.

## 8. The cutscenes
One row each, in the order of the mission files (30 Nov). Clips are the main ones; talk gestures (section 4,
first row) are under every spoken line. **New** = a take from section 5. Every beat that used to be written on a
face is played by the body or by a wide shot.

### Prologue
| Cut | Who | Clips | New |
|---|---|---|---|
| P2-1 Over the Side | twenty runners, a gull (the ship offshore; the small boat to the sea wall on 1st St by Harbor Freight Station) | mx/Climbing_Down_ladder (the net, into the boat), Sitting_Idle (in the boat), Crouching_Idle, Looking, Turn_To_Running; lab KM_Climb_Up (up the sea wall) | bird, the small boat |
| P2-2 They Caught Us | you, guards, the line (Bayline's yard fence onto Alameda Blvd), the gull; the guard takes you out of the line (*"You. Come with me."*) | lab Sprint_To_Wall_Climb, Jump_To_Braced_Hang; mx/Fall_Flat, Restrain, Kneeling; guard: Pointing_back_thumb, then a walk with a hand on your shoulder | KM_Caught_Ankle_Fall, KM_Hands_On_Head_Kneel, bird (the green flick) |
| P4-1 Another One | officer, you (day 1, the same night, still wet) | mx/Seated_table_Idle, Having_A_Meeting_Male, Asking_Question (seated) | |
| P4-2 Status | officer | mx/Closing_A_Lid | KM_Stamp_Paper |
| P3-1 Welcome to the Camp | guard, the line | mx/Standing_W_Briefcase_Idle (clipboard), Pointing, Idle_Transition | |
| P3-2 Waiting | the line, Grace | mx/Idle_Transition, Looking_Around_idle, Hand_Raising, Talking_At_Watercooler | |
| P3-3 Your Shoes | Ivan, you, a ring of people | mx/Insult, Pointing, Threatening, Shove_Reaction; crowd A_STARE | |
| P3-4 We Are Friends? | Ivan, you, guard | mx/Falling_Down_on_ass, Standing_Up, Shaking_Hands_1, Yelling | |
| P3-5 Goodbye | Grace, you (day 10, the gate; the boat at the jetty) | mx/Thankful, Waving; a hand on your shoulder (mx/Patting), then a step back; you: Walking to the boat | the camp's boat |
| P5-1 Thirty Days | Reyes, you (the camp's boat; the Ferry Landing terminal `fl_ferry`) | mx/Hands_Forward_Gesture (phone, paper), Pointing, Quick_Formal_Bow, Acknowledging | |
| P5-2 Too Fast | Sal, you | lab Entering_Car; mx/Sitting_talking, sitting_Pointing, Sitting_Disbelief, Sitting_Thumbs_Up | |
| P5-3 Good People | the other driver, Sal | traffic hook (a car hits the taxi); lab Exiting_Car; mx/Yelling, Angry_Gesture | KM_Hands_Up |
| P5-4 Not You | Sal | traffic hook (drive to you); mx/sitting_Pointing | |
| P5-5 Next Time You Pay | Sal, you | lab Exiting_Car; mx/Sitting_talking, Waving_2 | |

### Chapter 1
| Cut | Who | Clips | New |
|---|---|---|---|
| 1.1-1 The Door | {H}, you | lab Opening_Door_Inwards; mx/Standing_Greeting, Shaking_Hands_2, Arm_Gesture | |
| 1.1-2 Enjoy Your Meal | the courier (a man), thief on a bike, {H} | ual/Counter_Give; traffic hook (a cyclist passes); mx/Looking, Yelling_Out | |
| 1.1-3 Delicious | {H}, you | mx/Seated_table_Idle, Sitting_talking, Sit_To_Stand; ual/Consume | KM_Eat_Seated |
| 1.2-1 Rise and Shine | {H}, you | mx/Situp_To_Idle, Standing_Up; mx/Talking_3, Counting (the pen), Pointing_Forward | KM_Write_Notebook |
| 1.2-2 Welcome Aboard | Mr. Dunn (the standard office) | mx/Having_A_Meeting_Male, Seated_table_Idle | KM_Write_At_Desk |
| 1.3-1 Over Here | {H} | mx/Sitting_Idle, Waving_3 (seated: the arm only) | |
| 1.3-2 Nice to Meet You | Mia, {H}, you | mx/Sitting_talking, Sitting_Thumbs_Up, Sitting_Clap, Sit_To_Stand | |
| 1.3-3 Race You | Mia | mx/Pointing, Turn_To_Running; bike mount (IK) | |
| 1.3-4 The Buoys | Mia, a gull | mx/Pointing_Forward, Looking, No | bird |
| 1.4-1 Tell Me Everything | {H} | mx/Sitting_talking, Sitting_Disbelief, Cheering_While_Sitting | |
| 1.4-2 Not in That | {H} | mx/Sarcastic_Head_Nod, Arm_Gesture | KM_Throw_Keys (a shirt) |
| 1.4-3 My Uniform | three sailors (`LOOKS.md`: three different bodies in the whites skin), bartender | mx/Shoulder_Hit_And_Fall (onto your table), Looking, Standing_Up_2, Threatening, Bartending; if talked down, two city police officers walk them out (mx/Walking, a hand on an elbow) | |
| 1.4-4 Back Door | {H} | lab Open_Door_Outwards; mx/Yelling_Out, Pointing | |
| 1.4-5 Good Night | {H}, you | mx/Neck_Stretching, Waving | KM_Shy_Look_Away ({H}: *"I'm glad it's you."*) |
| 1.5-1 Beep | you, {H} | mx/Sleeping_Idle, Situp_To_Idle; mx/Talking_2 | |
| 1.5-2 The Rules | Mr. Dunn, Sam | mx/Counting (four rules on four fingers), Standing_Greeting, Pointing | |
| 1.5-3 Hey! | Sam, a shoplifter | mx/Yelling_Out, Pointing_Forward, Running_Away_Scared (the chase ends in a tackle: you, the fight set's shove; him, mx/Shoulder_Hit_And_Fall) | |
| 1.5-4 See You Tomorrow | Mr. Dunn, Sam (the standard office) | ual/Counter_Give (the $80, across the desk), mx/Waving_2 | |
| 1.6-1 Green | you, three pigeons | mx/Sleeping_Idle | KM_Cant_Move_Bed, KM_Float_Up, bird |
| 1.6-2 An Abduction | Orla, Zib | mx/Old_Man_Walk, Arm_Gesture, Waving, Excited | |
| 1.6-3 The File | Orla, Zib (DAY 40 marked on Orla's wall beside the file) | mx/Pointing, Sitting_Clap (standing: the hands), No | |
| 1.6-4 The Deal | Orla | mx/Hands_Forward_Gesture, Opening_slide_door | |
| 1.6-5 Rebel | Orla, you | mx/Pointing (one finger: *"Puddle."*) | KM_Melt, KM_Reform |
| 1.6-6 Was It a Dream? | you, Goo | mx/Sleeping_Idle, Situp_To_Idle, Looking_Around_idle | Goo |

If you fail the interview, Sam talks Mr. Dunn round that afternoon in the same office (Sam in the doorway:
mx/Talking_2, Pointing_back_thumb; Mr. Dunn: Sitting_Disapproval, then Agreeing); the mission file says whether it
is a cut. 1.6's glass floor is a walk (lab walking on the glass), not a quiz; there is no clock scene.

### Chapter 2
| Cut | Who | Clips | New |
|---|---|---|---|
| W1-1 Don't Look Up | Finch, three pigeons (day 13, the morning after the green light) | mx/Looking | KM_Binoculars, KM_Walk_Backwards_Wary, bird |
| W1-2 The Van | Finch (the Crest Lookout deck, then his van on the ring road below) | mx/Telling_A_Secret, Counting, Pointing | |
| W1-3 Now You Know | Finch | mx/Using_A_Filing_Cabinet (pinning), Pointing, Looking | |
| 2.1-1 Hello, Student | Goo, you | mx/Situp_To_Idle, Stumble_Backwards | Goo |
| 2.1-2 Catch Me | Goo, a neighbour | ual/Farm_Watering; mx/Looking | Goo split |
| 2.1-3 Where Are You?! | you | mx/Sitting_Idle_2 (on the kerb), Talking_On_A_Cell_Phone, Disappointed | |
| 2.1-4 A Present | Goo, you | mx/Stand_To_Sit, Looking (a hand to the ear: the drop goes in) | Goo climbs |
| 2.1-5 A Key in the Door | Goo, {H} | lab Opening_Door_Inwards; mx/Talking_3, Sarcastic_Head_Nod | Goo flow |
| 2.2-1 You're Fired | Mr. Dunn, you (the standard office); Sam at the till | mx/Stand_To_Sit, Having_A_Meeting_Male, Sitting_Disapproval, Sit_To_Stand; ual/Counter_Give | |
| 2.2-2 Come Now | you | mx/Disappointed_2, Start_Talking_On_A_Cell_Phone, Turn_To_Running | |
| 2.2-3 You're Hired | Ms. Bell, Mia | mx/Asking_Question (Ms. Bell, seated at the desk), Agreeing, Shaking_Hands_1, Fist_Pump | |
| W2-1 How Many | you | mx/Talking_On_Phone, Looking_Around_idle | bird |
| W2-2 Thirty Seconds | you, a pigeon | mx/Idle_Transition | bird (lands) |
| 2.3-1 Host Weekly Report | you ({H}'s room: the desk, the printer, the tape recorder) | lab Opening_Door_Inwards; mx/Looking_Around_idle, Opening_A_Filing_Cabinet | |
| 2.3-2 After Two Days? | {H} | mx/Drunk_Idle_Variation, Arm_Gesture, Standing_Arguing | |
| 2.3-3 The Glass | {H}, you | mx/Drunk_Turn, Yelling | KM_Glass_Smash, KM_Hold_Hurt_Hand |
| 2.4-1 Here Are the Keys | {H}, you | mx/Injured_Walking_arm | KM_Hold_Hurt_Hand, KM_Throw_Keys, KM_Catch_Keys |
| 2.4-2 What Happened? | the ER nurse, {H}, you; Mei with a mop in the background | mx/Seated_table_Idle, Typing, Stand_To_Sit, Sitting_Idle; Mei: ual/Push_Loop | |
| 2.5-1 She Should | doctor, {H} | mx/Counting (six orders), Pointing; ual/Bandage_Loop | KM_Write_Notebook |
| 2.5-2 What Should I Do? | {H}, you | mx/Sitting_talking, Sitting_Disbelief, Sitting_Disapproval, Thankful; {H} turns away to the window at *"I owe a man called Vince"* | |
| 2.5-3 Not a Laser | Orla, Zib, you | ual/Counter_Give (the wet dollars); mx/Hands_Forward_Gesture; Zib: Pointing (a six-finger gun), Quick_Formal_Bow | KM_Count_Money (Orla, the bundle attached) |
| 2.6-1 The Number | the waiting room, Lina, Rhodes | mx/Sitting_Idle, Sitting_Thumbs_Up (Lina), Seated_table_Idle (Rhodes, still) | |
| 2.6-2 Keep an Eye Out | Reyes, Rhodes, Hale (behind him: turns round to you when Rhodes does not) | mx/Standing_W_Briefcase_Idle, Cocky_Head_Turn, Hands_Forward_Gesture (the card) | KM_Stamp_Paper, KM_Glasses_Off |
| 2.7-1 Just a Word | four Harbor Systems men in white coveralls, you (the stadium's Tailgate Lot): the grab, the hood, the jar for Goo | traffic hook (two vans block); lab Exiting_Car; mx/Walk_With_Rifle (slung), Hands_Forward_Gesture, Restrain (the grab from behind); the hood by the prop step | |
| 2.7-2 I Didn't See You | Hale, you (between two parked cars), a Harbor Systems man on the tarmac | lab Crouch_Cover_Idle; Hale: crowd walk, mx/Looking, Acknowledging, the torch by IK, turned from you to the name on his back and then down | |
| 2.7-3 No Hard Feelings | eight Harbor Systems men | mx/Sitting_Idle_2, Getting_Up, Looking_Around_idle, Disappointed; traffic hook (an ambulance backs into the Tailgate Lot) | |

### Chapter 3
| Cut | Who | Clips | New |
|---|---|---|---|
| 3.1-1 One Day | Orla, Zib | mx/Counting (the list), Excited | |
| 3.1-2 Tourist | Zib, you | mx/Looking_Around_idle, Waving | KM_Float_Up (reversed: coming down), KM_Write_Notebook |
| 3.1-3 The Sea | Zib, six gulls | mx/Walking, Stop_Walking, Looking | bird |
| 3.1-4 Earth Is Very Good | Zib, Orla, Harbor Systems men | mx/Waving_2; men: Sitting_Idle_2 | KM_Float_Up, KM_Hands_On_Head_Kneel |
| 3.2-1 No Licence? | Sal (voice) | mx/Talking_On_Phone | |
| 3.2-2 Island Cab | the young driver, Sal | mx/Insult, Cocky_Head_Turn, Taunt; Sal: Disappointed | KM_Throw_Keys, KM_Catch_Keys |
| 3.2-3 This One Is on Me | Sal, you, a sailor | lab Entering_Car; ual/Counter_Give; mx/Fist_Pump | bird |
| 3.3-1 Friend? | Ivan, you | mx/Fighting_Idle, Standing_Greeting, Pointing; the lift: Ivan mx/Carrying_Turn, you mx/Being_Carried_pick_up *(unused)* | |
| 3.3-2 Up | Ivan, you | Ivan: mx/Wheelbarrow_Walk held at its lift (the car's corner); you: Kneeling, Working_On_Device_crouched (the crowbar in the clamp) | |
| 3.3-3 Friends | Ivan | mx/Shaking_Hands_2, Pointing, Counting | |
| 3.4-1 Bring a Friend | Grace, Yusuf | mx/Talking_At_Watercooler, Hand_Raising, Sitting_Idle (asleep: head forward) | |
| 3.4-2 Insurance | two of Vince's men, Lina | mx/Sitting_Idle (on a linen machine in the Motel 5½ back office, `m5_ad3se`), Counting, Threatening, Terrified | KM_Count_Money |
| 3.4-3 Now You Teach | the class | mx/Sitting_Clap, Cheering_While_Sitting, Sitting_Thumbs_Up, Rallying | |
| W3-1 Where They Sleep | Finch | mx/Pointing, Telling_A_Secret, Disappointed | |
| W3-2 They Don't Sleep | the 413 birds | ual/PickUp_Kneeling | bird (the turn) |
| W3-3 They Are Ours | Finch, Orla, Zib | mx/Stand_To_Sit, Sitting_Disbelief; Zib: Waving with a bird in hand | bird |
| 3.5-1 Can You Cook? | {H} | mx/Asking_Question (seated), Seated_table_Idle | KM_Hold_Hurt_Hand |
| 3.5-2 Uncle Vince | Vince, two men, {H} | lab Opening_Door_Inwards; mx/Standing_Greeting, Patting, Pointing_back_thumb; {H} goes stiff in the hug (mx/Idle_Transition held) | KM_Hug (Vince's half), KM_Count_Money, KM_Sign_Here |
| 3.6-1 A Little Driving | Vince, Dale | mx/Using_A_Filing_Cabinet (the safe dial), Seated_table_Idle | KM_Throw_Keys |
| 3.6-2 She's Not Here | Dale, Lina, you | lab Exiting_Car; mx/Threatening, Cocky_Head_Turn, Terrified | |
| 3.6-3 Clause Four | Vince (voice) | mx/Talking_On_A_Cell_Phone | |
| 3.7-1 A Delivery | Dale, one more, you | mx/Seated_table_Idle (at the wheel, IK), lab Exiting_Car | |
| 3.7-2 Your Share | Vince | mx/Patting, Sarcastic_Head_Nod | KM_Count_Money |
| 3.8-1 A Big Hat | Orla, Zib | mx/Arm_Gesture, Pointing | KM_Write_Notebook |
| 3.8-2 Look! | the crowd, Orla, you (the Tailgate Lot's vans seen, not entered) | crowd A_STARE, A_FILM, mx/Looking, Cheering; you take Orla's sleeve: mx/Walking, Look_Behind_Run | |
| 3.8-3 No Papers | Orla, Zib, you (the shuttle bus off Stadium Walk) | mx/Sitting_Idle, Sitting_talking, Sitting_Disbelief | KM_Write_Notebook |
| 3.9-1 Double or Nothing | Vince; then the crowd on Iffy Lube's forecourt (`il_ad5ne`) | mx/Hands_Forward_Gesture, Shaking_Hands_1; Rallying, Dancing_2, Shuffling, Smoking | |
| 3.9-2 Clause Nine | Vince, Ivan (or Mia), Dale, the crowd | Dale: Sitting_Idle_2; the crowd: Cheering; Vince: Sitting_Clap (standing, slow), Patting; Ivan: Fighting_Idle, Looking (at the sky); with Mia: Hands_Forward_Gesture (the licence), Vince: Disappointed, then the paper torn | KM_Hands_On_Head_Kneel (Dale, seated) |
| 3.10-1 All Paper | Ivan, Sal | mx/Kneeling_Pointing (drawing in the dirt), Sitting_talking | |
| 3.10-2 Sign Here | Vince, you | Vince: mx/Walk_With_Rifle (the shotgun), then Laying_Idle (talking into the carpet); you: lab Pistol_Idle or Rifle_Standing_Idle, for the gun in your hand | KM_Hands_Up (the drop), KM_Get_Down |
| 3.10-3 Slowly, Sir | lawyer, Vince, a police officer, {H} | mx/Opening_A_Filing_Cabinet, Sitting_Disbelief; Vince: Standing_Arguing_2, Arm_Gesture; officer: Hand_Raising | |
| 3.11-1 A Judge | Reyes | mx/Seated_table_Idle, Hands_Forward_Gesture (the card) | KM_Stamp_Paper |
| 3.11-2 The Offer | Rhodes, you, seven gulls | mx/Seated_table_Idle, Cards (the photographs, dealt), Having_A_Meeting_Male; then nothing: he sits still | bird |

### Chapter 4 and the epilogue
| Cut | Who | Clips | New |
|---|---|---|---|
| 4.1-1 It Must Sleep | Orla, Zib | mx/Stumble_Backwards (the floor leans), Old_Man_Walk | |
| 4.1-2 Splash | you, Zib, Orla | mx/Laying_Idle (Zib floating), Walking (Orla, under water), Wiping_Sweat | KM_Swim_Crawl, bird |
| 4.1-3 New Flatmates | {H}, Orla, Zib | mx/Idle_Transition (a very long one), Standing_Greeting, Waving, Stunned | |
| W4-1 Thirty Years | Finch | mx/Using_A_Filing_Cabinet (taking pictures down), Disappointed_2 | |
| W4-2 Members | Finch, Zib, Orla | mx/Falling_Down_on_ass (slow), Sitting_Idle_2, Waving; Quick_Formal_Bow | bird (waves) |
| 4.2-1 The Drains | two Harbor Systems men in plumbers' overalls | mx/Walk_With_Briefcase, Walking_Carry, Standing_Greeting | |
| 4.2-2 The Plan | the class, Grace, Zib | mx/Hand_Raising, Sitting_talking, sitting_Pointing, Sitting_Thumbs_Up, Talking_At_Watercooler; Ivan: Sit_To_Stand | KM_Write_Notebook |
| 4.2-3 Class Is Not Over | the expert, Goo | mx/Seated_table_Idle, Sitting_Disbelief, Sit_To_Stand, Thankful_2 | Goo fills a tank |
| 4.2-4 Tomorrow: School | Goo (home, after the last ferry) | | Goo flow |
| 4.3-1 Tonight | Finch (voice), {H} | mx/Looking, Ascending_Stairs | KM_Throw_Keys ({H}, to themselves: a jingle) |
| 4.3-2 It Knows the Seat | everybody | traffic hooks (four vehicles arrive, Ivan in a car from his list); lab Exiting_Car; Ivan: Fighting_Idle; {H}: Taunt; Finch: Looking, Kneeling (opening the case), ual/Counter_Give (the rifle down); Mia: the flare (a prop) held up; you: lab Rifle_Standing_Idle, Reloading_Rifle_While_Standing | KM_Binoculars |
| 4.3-3 Up | Orla, you | mx/Disappointed, Pointing, Stand_To_Sit | |
| 4.3-4 You Speak Too Fast | Rhodes (voice), Orla, you | mx/Sitting_talking, Seated_table_Idle | |
| 4.4-1 A Word on a Paper | Orla, Zib, you | mx/Pointing, Talking_4, Agreeing; Zib: Excited, then the laugh (Zib's first sound: an SFX id) | |
| 4.4-2 Good Human | Orla, you | mx/Quick_Formal_Bow, Waving_4 | KM_Float_Up (reversed), bird |
| 4.5-1 Slowly, Please | judge, Rhodes, Reyes, the benches | mx/Seated_table_Idle, Hand_Raising; Rhodes: Talking_4, then Disappointed; benches: Sitting_Clap, Cheering_While_Sitting | |
| 4.5-2 The Last Report | {H}, Sal, Grace, Ivan, Finch, Mr. Dunn (and Hale, if together) | mx/Sit_To_Stand, Thankful, Sitting_Thumbs_Up; Ivan: Standing_Up_2; Hale: Hands_Forward_Gesture (the buried report) | |
| 4.5-3 You Made It | judge, Reyes, Sal, every bird | mx/Shaking_Hands_1, Salute (Reyes: his only one), lab Entering_Car | KM_Stamp_Paper, bird (rows of them) |
| E1-1 Pizza or Tacos | {H}, Goo | mx/Bartending (at the cooker), Talking_3, Talking_4 | Goo |

### The sea and the birds
| Cut | Clips | New |
|---|---|---|
| Shark | | KM_Swim_Crawl, KM_Pulled_Under, the fin |
| The edge, visit 1 (from chapter 1): the screen, the ladder, the CREW door, a hand from behind | lab Jump_To_Braced_Hang, mx ladder set (the ladder); then you wake on the beach (mx/Laying_Idle, Situp_To_Idle) | KM_Touch_Wall, bird, the barge |
| The edge, visit 2 (after W3): backstage, the bird feeds, your own face on a screen | mx/Sneaking_Forward, lab Crouch_Look_Around_Corner | |
| The edge, visit 3 (after 4.4): Zib at the control desk | Zib: mx/Typing, Type_To_Sit, Sitting_Disbelief, Sitting_talking | |
| A bird is hit | | bird (the turn) |
| Six horror games | mx/Old_Man_Walk and Walking_Backwards for the bird-headed line; mx/Sleeping_Idle | KM_Cant_Move_Bed |

### Love (`ROMANCE.md`)
| Cut | Who | Clips | New |
|---|---|---|---|
| L1-1 Two Tickets | {H} (Pizza Hurt at closing) | mx/Bartending (wiping down), Talking_3, Talking_4 | |
| L1-2 The Last Tape | {H}, you (the attic landing) | ual/Counter_Give (the shoebox, the tape), mx/Telling_A_Secret, Thankful | KM_Shy_Look_Away, KM_Hug (mirrored pair) |
| L2-1 Civilian Clothes | Hale | mx/Seated_table_Idle, Looking (at the door), Sitting_talking | |
| L2-2 Special Projects | Hale, you | mx/Telling_A_Secret, Hands_Forward_Gesture (the photo, the report), Disappointed, a turn to the window; Kiss (wide, in silhouette against the NAVAL AIR case) | |
| L3-1 Read It Back | Gina / Gino | mx/Seated_table_Idle, Tender_Placement (the ledger), Sitting_Disapproval | |
| L3-2 The Last Ferry | Gina / Gino, you | mx/Walk_With_Briefcase (the bag), Standing_Greeting, Hands_Forward_Gesture (the ID card), Disappointed | KM_Hug (mirrored pair) |
| (dates, any) | the three | eat out: the seated talk set; cinema: Sitting_Idle; billiards: the pool take; darts: KM_Dart_Throw; Dance Night: mx/Dancing, Dancing_2, Shuffling; gifts: ual/Counter_Give, mx/Thankful, Excited, Disappointed; the door: mx/Kiss, shot wide | KM_Hold_Hands_Walk, KM_Pool_Shot, KM_Dart_Throw |

### Friends (`OPEN_WORLD.md`, People)
| Cut | Who | Clips | New |
|---|---|---|---|
| F1-1 After Hours | Mia | lab Opening_Door_Inwards (locking it), mx/Telling_A_Secret, Pointing_back_thumb | |
| F1-2 Where You Come From | Mia, you, a gull | mx/Sitting_Idle_2 (both, side by side), Sitting_talking; Mia turns her head from the gull | bird |
| I1-1 Lights Off | Ivan (was Dani's) | mx/Pointing, Cocky_Head_Turn; the cover pulled off the car (mx/Tender_Placement, reversed) | |
| I1-2 Mine | Ivan, you | the KFP booth: mx/Seated_table_Idle, Sitting_talking, Fist_Pump (the fist bump) | |
