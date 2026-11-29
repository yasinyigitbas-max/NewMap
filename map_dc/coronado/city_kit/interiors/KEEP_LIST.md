# Indoor places to keep (draft, 29 Nov 2026, agreed with Yasin in chat; NOT built yet)

## Why
- On main there are 194 enterable places (`interiors/builtin/indoors_spec.json`), all furnished by the template generator
  (`tools/city/rooms/builtin/indoors/layouts.py`, 129 templates for 96 kinds): mostly empty, copies, and props facing
  the wrong way (the facing check reads the slot marker, never the prop model's real front).
- Yasin, 29 Nov: "there are still too many indoor rooms". GTA SA had about 150 interior entries, with chains openly reusing
  1-5 designs (24/7: 3, Ammu-Nation: 5, Cluckin' Bell: 1); GTA IV had fewer, but each one was hand-dressed and dense.
- The plan: about 45 places in about 28 hand-made designs. Chains reuse their one design across branches.

## Yasin's decisions (29 Nov)
- Kept shops are parody chains with their full dressing: signs, logo, menu boards, cups / bags, uniforms, posters.
- "Burger Kong", not McTrump. "6 Seven", not 6-Twelve.
- A gun shop is needed: there are guns in the game, and it is a learning game for adults.
- "Forget about the story locations. Story will change entirely." Nothing here is kept for the story.
- It is an English-learning game: a few places where learning takes place.

## The closed shops' land: unchanged
A closed room changes no piece, land, layout or lock: the building, its shopfront and its sign stay, and the bake simply
does not open that bay. Option (not decided): a cheap painted "fake room" in closed shop windows, or "For Lease" signs.

## A. Learning places (4, one of a kind)
| # | Place | What is learned there |
|---|---|---|
| 1 | English school classroom | lessons, picture cards, the practice tests, the word book |
| 2 | Coronado Public Library | reading, the lesson pages, a word wall |
| 3 | Community centre "English Club" | drop-in conversation practice with NPCs, repeats the lessons already met |
| 4 | Driving school office | road rules as imperatives, the theory test as a quiz |

## B. Services (7, one of a kind)
| # | Place | Use |
|---|---|---|
| 5 | Hospital emergency department | healing / waking up after a fall |
| 6 | Police station front desk | arrest / bail / reporting |
| 7 | Pawn shop | selling things |
| 8 | Tattoo parlour | the look |
| 9 | Pub | drinks, karaoke, people |
| 10 | Dive bar | the rough side |
| 11 | Hotel lobby | a room for the night |

## C. Parody chains (one design each, reused)
| Kind | Name | Parody of | Branches |
|---|---|---|---|
| Coffee | Starducks | Starbucks | 3 |
| Burgers | Burger Kong | Burger King / McDonald's | 3 |
| Chicken | KFP: Kentucky Fried Pigeon | KFC | 2 |
| Pizza | Pizza Hurt | Pizza Hut | 2 |
| Tacos | Taco Hell | Taco Bell | 1 |
| Donuts | Drunkin' Donuts | Dunkin' | 1 |
| Convenience, 24h | 6 Seven | 7-Eleven | 4 |
| Gas station shop | Shoal | Shell | every gas station (only 1 kiosk room today) |
| Pharmacy | Wallgreed's | Walgreens | 2 |
| Bank | Wells Cargo | Wells Fargo | 2 |
| Supermarket | Trader Jose's | Trader Joe's | 1 |
| Clothes | Old Gravy | Old Navy | 2 |
| Barber | Grate Clips | Great Clips | 2 |
| Gym | Planet Fitless | Planet Fitness | 1 |
| Car repair / respray | Iffy Lube | Jiffy Lube | 1 |
| Motel | Motel 5½ | Motel 6 | 1 |
| Gun shop | name to choose (drafts: Lock, Stock & Barrel; Bang & Sons; Big Bang Firearms) | (not Ammu-Nation: that is Rockstar's) | 2 |

Total: 11 one-of-a-kind + about 30 chain branches = about 41 places, 28 designs (plus gas stations).

## Order of work (proposed)
1. Prop facing fixed at the source: one front-direction table for the 165 props, plus a check against the model itself.
2. Yasin approves this list and the names; pick the buildings for each branch.
3. Pilot: 3 designs by hand (Starducks, 6 Seven, the classroom), shown to Yasin, then the rest.
4. The other ~150 rooms closed in the bake (no piece changes).
