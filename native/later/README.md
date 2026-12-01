# Waiting for the new crowd (not built)

2 Dec 2026, the crowd's cut (reports/NEW CROWD DESIGN.md, phase 0). These three systems were built on the old crowd's
people (CityCrowd, deleted; readable at the git tag `crowd-v1-final`). They wait here, outside `native/src/`, so the
build (native/build.sh compiles `native/src/*.cpp` and `native/traversal/src/*.cpp`) leaves them out, and each comes back
in its phase, rewritten on the new crowd:

| File | What it did | Back in |
|---|---|---|
| `city_talk.*` (CityTalk) | talking to people: the lines, who remembers the player, captions, choices, recorded voices. Kept as it is (C++, light); only its link to people is to be rewritten (the design's answer to Yasin, 1 Dec) | phase 5 |
| `city_shops.*` (CityShops) | the people in the shops: cashiers, customers, buying at a counter (the HUD's buy button) | phase 6 |
| `city_law.*` (CityLaw) | the police, the ambulance, the small crimes of the street, the wanted level | phase 8 |

Meanwhile the game makes none of them (CityGame::make_law makes nothing; get_law and get_shops give nothing), and the
HUD offers no buying.
