# The prologue and chapter 1: every clip they need

Yasin, 30 Nov: "Also everything animated. Either from what we have, or mixamo library, or ordered from kimodo."
Every action in `P_PROLOGUE.md` and `CH1.md` names its clip and where it comes from (the **From** column):
**HAVE** plays today; **B4** is on the Drive and needs the bake for the hero; **MIX** is a Mixamo download on Yasin's
PC; **KIM** is a Kimodo take to order; **CODE**, **ART** and **PROP** are not body clips. This file gathers the last
three body kinds so they can be done in one go.

## 1. Bake for the hero from Batch 4 (on the Drive, no download)
Acknowledging, Agreeing, Angry Gesture, Arm Gesture, Arm Stretching, Box Idle, Climbing Down ladder, Counting,
Disappointed, Fist Pump, Hand Raising, Hands Forward Gesture, Kneeling, Kneeling Pointing, Knocked Out (1), Laying
Idle, Light Hit To Head, Looking, Looking Around idle, Neck Stretching, No, Paddling (the swim until KM_Swim_Crawl
exists), Pointing, Push Stop, Quick Formal Bow, Shaking Hands 1, Shaking Hands 2, Shove Reaction, Shove Reaction (1),
Sitting Disbelief, Sitting Talking, sitting Pointing, Sitting Thumbs Up, Situp To Idle, Sleeping Idle, Stunned,
Talking (1), Talking (Asking A Question With One Hand), Taunt, Terrified, Thankful, Waving, Waving (3), Yelling Out.
(About 45 clips. NPCs already show the same moves through the old figures' mx/ clips.)

## 2. Download from Mixamo on the PC (4)
Search the name, check it is the move described, save it under the same name. If a name is not on Mixamo, the
Kimodo prompt beside it is the fallback.
| Mixamo search | For | Fallback (Kimodo) |
|---|---|---|
| Sitting Laughing | Ivan in the dust, laughing at his own jaw (P3.10) | KM_Sit_Laugh: a person sitting on the ground leans back on both hands and laughs hard |
| Pushing | the hero pushes the stranger's dead car (1.2.04); Batch 4's Push Stop ends this loop | KM_Push_Car: a person leans forward with both arms straight out and pushes hard while walking slowly |
| Baseball Hit | the hero swings the bartender's bat in the fight (1.4.06), the bat attached | KM_Swing_Two_Hands: a person swings both fists together in a wide flat arc from the right shoulder |
| Walking Backwards (on a crowd figure) | {F} walking backwards up the beach (1.3.08) | the player's own Walking Backwards (Batch 1) on {F}'s body |

## 3. Order from Kimodo
**New (16).** One plain sentence each, no full stop inside, no decimals, empty-handed (props are attached after).
| Take | Prompt | For |
|---|---|---|
| KM_Crawl_Belly | a person lies flat on the stomach and crawls forward using the elbows and knees | under the trailer (P2.07), under the net (P3.04) |
| KM_Tear_Fence | a big man grips the air at chest height with both hands and wrenches it back and down with his whole body | Ivan and the fence panel (P2.03) |
| KM_Run_Slide | a running person drops low onto one hip and slides feet first along the ground then gets up running | the low beam (P3.04) |
| KM_Sit_Yawn | a tired seated person stretches both arms up in a big yawn then slumps forward asleep | Mei (P3.07) |
| KM_Mime_Work_Seated | a seated person mimes heavy digging with both arms then wipes the forehead with the back of one hand | the job box (P4.02) |
| KM_Eat_Seated | a seated person lifts one hand to the mouth again and again as if eating hungrily | dinner (1.1-3), every meal after |
| KM_Ear_To_Door | a person leans sideways and presses one ear flat against a wall and holds very still | {H}'s door (1.1.08) |
| KM_Write_At_Desk | a seated person leans over a desk and writes quickly with one hand | Mr. Dunn (1.2, 1.5, 2.2), Reyes |
| KM_Look_Up | a person stops and slowly tilts the head back to look straight up | the wire (W1-1) |
| KM_Phone_Photo | a person raises both hands in front of the face as if holding up a phone and holds still | the five photographs (W1.04) |
| KM_Tray_Walk | a person walks carefully holding both forearms flat in front at waist height | the tray (1.3.03), every waiter |
| KM_Shy_Look_Away | a person looks down shyly and rubs the back of the neck with one hand | {H}'s *"I'm glad it's you."* on the stairs (1.4.09), every love scene |
| KM_Swing_Wide | a person standing on a table swings one arm in wide flat arcs at people below | {H} with the tray in the fight (1.4.06) |
| KM_Fall_Onto_Bed | a tired person falls forward face down onto a bed and lies still | every night's end (1.5) |
| KM_Wash_Hands | a person stands at a sink and rubs both hands together under running water then shakes them dry | 1.5's rules, every kitchen job |
| KM_Head_Tap | a person tilts the head to one side and hits the other side of the head three times with an open palm | the goo in the ears (1.6.02) |

**Already on the lists** (`../CUTSCENES.md` section 5, `../ROMANCE.md` section 7) and used here: KM_Caught_Ankle_Fall,
KM_Hands_On_Head_Kneel, KM_Stamp_Paper, KM_Hands_Up, KM_Get_Down, KM_Write_Notebook, KM_Throw_Keys,
KM_Catch_Keys, KM_Binoculars, KM_Walk_Backwards_Wary, KM_Sign_Here, KM_Pool_Shot, KM_Swim_Crawl,
KM_Cant_Move_Bed, KM_Float_Up, KM_Melt, KM_Reform.

## 4. Not body clips
- **ART** (`claude/story-art`): the birds (perch idle, head turn, the eye going green, take off and land), Goo, the
  puddle, the ship's outside.
- **CODE**: hands on a wheel, aiming, the ragdoll, phone screens, door swings, the minigames.
- **PROP and sets to build**: the camp yard, the interrogation room and the inside of the ship are written out in
  full in the screenplay as build specs; the standard office; a computer on the study desk at home; the buoy line;
  the small boat at the sea wall; darts, a beer mat, a tray, the cue (made), the bat's hold.
