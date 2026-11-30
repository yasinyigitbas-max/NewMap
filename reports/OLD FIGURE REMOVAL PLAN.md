# Removing the old characters and their animations from the game

Yasin, 30 Nov 2026: "can we remove the old characters and animations from the game entirely?" - "Plan the whole
removal". Branch `claude/perf-2x`. Written from the code as it stands at e7b53ede2; nothing has been changed for it.

## Why they cannot just be deleted today

The old figures (Rocketbox bodies, `CityPed`, `characters/rocketbox/` 93 MB, and the clips they play: Quaternius UAL
`characters/quaternius_ual/` 41 MB, the `clips_*.res` sets) are still working under the new ones. Every near person of
the crowd is an invisible old figure that the new body follows, and the player is an invisible old figure too.

| What | Today | Where |
|---|---|---|
| Crowd: walking, standing, street bench, phone, carrying | the new body's own moves | `city_crowd_trav.cpp` |
| Crowd: sitting indoors (cafes, offices, the police station), a drink or a word seated | **pose copy** of the old figure (its bones put on the new body) | `city_crowd_trav.cpp`, `trav_mirror.*`, `city_shops.cpp` |
| Crowd: sitting on the ground, begging, lying on back or front, ducking | **pose copy** | `city_crowd.cpp` `clip_of` |
| Crowd: talk gestures, wave, hug, nod, no, argue, cheer, surprise, filming, looking in a window, arms folded, waiting | **pose copy** | `city_crowd.cpp` `clip_of` |
| Crowd: fights between people, being hit | **pose copy** | `city_crowd.cpp` |
| Crowd: rounds at work (sweeper, gardener, mechanic, dancer, mime, guard, vendor, painter, sewer crew, preacher, smoker ... 20 jobs) | **pose copy** of UAL clips | `city_crowd.cpp` `clip_of` (A_WORK) |
| Shop clerks: counter idle, show, give, take, the angry one | **pose copy** | `city_crowd_trav.cpp`, `city_shops.cpp` |
| Shoved, knocked down, run over, getting up | partly the new body's ragdoll (`city_crowd_react.cpp`), partly the old figure's balancing body and the copy | `city_react.h`, `ped_body.*` |
| Cyclists in the street (the nearest three) | old figures on bicycles | `city_crowd_riders.cpp` |
| Player on a bicycle | the new character in the **old rider figure's pose** | `city_bike.cpp`, `CityPlayer::ride_pose` |
| Player getting into / driving a car | the new character's own car takes exist (TravCar); the game's door path still makes an old driver figure for the pose | `city_car_door.cpp` |
| Player himself | the new character is drawn; an old figure is still made and run hidden | `city_player.cpp` |
| Footstep sounds | read from the old figure's feet | `foot_steps.cpp` |
| Traffic drivers at the wheel | already new bodies (TravCar) | `city_traffic_drivers.cpp` |
| Far and middle crowd | already from the new bodies (`meshy_far`, `meshy_mid`, `meshy_imp`) | `city_crowd_mid.cpp` |

So deleting the old ones today would leave every person who sits indoors, kneels, lies, gestures, fights, works or
rides frozen or gone.

## What the new bodies already have (the traversal library)

Standing, walking, running, starts, stops, turns, stairs, slopes, kerbs, jumps, vaults, climbs, doors, cover, the
car in and out and seated in it (with hotwire, brace, crash, hands up, cower), sitting down / seated / getting up
(`Stand_To_Sit`, `Sitting_Idle`, `Sit_To_Stand`), typing at a desk, the phone (text, call) on any pose, carrying a
bag, a box, a case, picking up and putting down, the fist fight (cross, hooks, combo, jab, six ways of being hit),
getting up from face down, swimming.

Missing for the crowd: seated with a drink and seated talking, ground sitting and begging, lying down and getting up
from the back, most talk gestures, wave, hug, nod, shaking the head, cheering, surprise, filming, window looking,
the counter moves, every round at work, riding a bicycle.

## The plan: one act at a time

Each step is done the way #28 and #3 were: a scripted check in the baked city that shows the fault before the
change, the change by hand, pictures from the side, you look, commit and push. Nothing is deleted until the step that
needs it last is done. The new character only, never the old player (your rule).

1. **Indoor sitting** (cafes, offices, waiting rooms, the police station; it is also the rest of #3, the officer
   sunk in the chair). Room seats sat on with the new body's own sit, at the real seat's height, as the street
   benches are now; the hands on the thighs come with it. A drink or a word while seated: the phone layer's way
   (an arm layer over `Sitting_Idle`) if a take exists, else plain seated until one does.
2. **Clerks behind counters** (#10 too: "the guy who is supposed to be on foot at the counter is sitting on
   nothing"). Needs counter takes on the new skeleton: idle at a counter, show, give, take.
3. **Fights between people**: the new fist-fight set is already in the library; wire the crowd's fights to it.
4. **Ground acts**: sitting on the ground, begging, lying on the back and front, getting up from each. Needs takes
   (only getting up from face down exists).
5. **Talk and street gestures**: wave, nod, no, hug, argue, cheer, surprise, filming, window, arms folded, waiting
   idles. Many short takes; as arm layers over standing where possible (fewer takes).
6. **Rounds at work** (20 jobs). The biggest set. Some may be better dropped than replaced (your call per job).
7. **Shoved, knocked down, run over, getting up**: the new body's active ragdoll for all of it; the old balancing
   body goes.
8. **Bicycles**: a riding pose for the new body (player and the street's cyclists).
9. **The player's car path**: the game's door path on TravCar only, no old driver figure.
10. **Footsteps** from the new body's feet.
11. **Switch off the old figure**: the crowd stops making the hidden old figures, the player stops making his. The
    `--oldplayer` / `--oldpeople` switches and the tests that use them go.
12. **Delete**: `characters/rocketbox/` (93 MB), `characters/quaternius_ual/` (41 MB), the old clip sets, the old
    far poses, `people_bake.*`, `anim_retarget.*`, `city_ped*`, `ped_body.*`, `trav_mirror.*`, and their place in
    the export. The app gets smaller and the phone carries about a hundred fewer skeletons' worth of work.

## What only you can decide

- Where the missing takes come from: Mixamo downloads on the player's body (your Drive), Kimodo (credits), or both.
  Steps 2, 4, 5, 6 and 8 wait on takes; steps 1, 3, 7, 9, 10 can be done with what exists.
- Which rounds at work to keep (step 6), and whether a person may show a plainer act until his take exists (for
  example seated without the drink) rather than the old figure's copy.
- The order. Suggested: 1 (it finishes #3), 3, 7, 10, 9, then the steps that need takes as they arrive, 11 and 12
  last.

## Not checked while writing this

Read from the code only: no act above was looked at in the game for this plan. The list of acts is the crowd's
`clip_of` and `city_crowd_trav.cpp`'s copy rule; the story's cutscene list (`Alien Status v2`) may name more acts
that will need takes later.
