# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 321,641 | 700,000 | 1,000,000 |
| Draws | 600 | 2,000 | 2,800 |
| Placed things | 127 | | |
| Models | 98 | | |
| Texture files | 29, 62.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 88 models, 43,803 triangles (0.14 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,573 / 8,750 / 10,716 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 5 / 10 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 395 / 448 / 507 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 180 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 30,34 | 29,272 | 44 | 11 | 112 |
| 30,35 | 77,667 | 148 | 32 | 311 |
| 30,36 | 31,669 | 57 | 12 | 158 |
| 31,34 | 28,591 | 62 | 16 | 143 |
| 31,35 | 104,142 | 199 | 39 | 637 |
| 31,36 | 50,300 | 90 | 17 | 216 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoQuayHouse | 10,716 | 6.9 | 10 | 396 | 1224 | 1 |
| ARGTsoMarketHomes | 10,240 | 6.9 | 10 | 336 | 1242 | 1 |
| ARGTsoFruitReturn | 10,168 | 7.9 | 10 | 408 | 1176 | 1 |
| ARGTsoTreeMindersHall | 10,084 | 6.7 | 10 | 420 | 1246 | 1 |
| ARGTsoLowerMarket | 9,878 | 5.8 | 10 | 492 | 1043 | 1 |
| ARGTsoQuarryBunks | 9,648 | 6.1 | 9 | 384 | 1396 | 1 |
| ARGTsoXanmeerNW | 9,044 | 4.7 | 10 | 228 | 1160 | 1 |
| ARGTsoCarversHomes | 8,992 | 6.5 | 8 | 312 | 1134 | 1 |
| ARGTsoXanmeerSW | 8,960 | 4.5 | 10 | 384 | 1097 | 1 |
| ARGTsoMasonWest | 8,835 | 6.7 | 9 | 372 | 1201 | 1 |
| ARGTsoForge | 8,714 | 6.2 | 9 | 444 | 1031 | 1 |
| ARGTsoHuntersHouse | 8,505 | 6.7 | 10 | 348 | 1107 | 1 |
| ARGTsoDreamLodgings | 8,114 | 7.2 | 10 | 324 | 1016 | 1 |
| ARGTsoQuarryHouse | 8,107 | 7.1 | 10 | 360 | 893 | 1 |
| ARGTsoHighWatch | 8,006 | 5.9 | 9 | 312 | 1112 | 1 |
| ARGTsoCookRow | 7,549 | 6.9 | 9 | 300 | 949 | 1 |
| ARGTsoElderEast | 7,544 | 7.0 | 10 | 360 | 1002 | 1 |
| ARGTsoSapSeller | 7,474 | 6.9 | 10 | 324 | 914 | 1 |
| ARGTsoApothecaryStores | 7,264 | 7.8 | 10 | 336 | 838 | 1 |
| ARGTsoGamMeeshHouse | 7,054 | 7.2 | 9 | 360 | 826 | 1 |
| ARGTsoElderWest | 6,972 | 7.1 | 9 | 264 | 898 | 1 |
| ARGTsoCaravanHouse | 6,789 | 6.7 | 9 | 288 | 845 | 1 |
| ARGTsoCarversYard | 6,713 | 6.2 | 9 | 336 | 825 | 1 |
| ARGTsoXanmeerSE | 6,627 | 3.2 | 10 | 276 | 1011 | 1 |
| ARGTsoRaftStore | 6,596 | 6.8 | 9 | 324 | 944 | 1 |
| ARGTsoXanmeerNE | 6,551 | 3.3 | 10 | 156 | 997 | 1 |
| ARGTsoWheelwright | 6,436 | 7.2 | 10 | 312 | 660 | 1 |
| ARGTsoListeningRoom | 5,882 | 7.5 | 10 | 228 | 767 | 1 |
| ARGTsoCartStore | 5,612 | 7.3 | 10 | 264 | 602 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoSmokeHouse | 5,482 | 6.9 | 9 | 228 | 704 | 1 |
| ARGTsoMasonEast | 5,333 | 6.9 | 7 | 240 | 709 | 1 |
| ARGTsoLowWatch | 4,047 | 5.9 | 6 | 180 | 539 | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 3 | 348 | 336 | 1 |
| ARGTsoGateThorn | 1,110 | 4.9 | 3 | 36 | 40 | 1 |
| ARGTsoGateTselan | 1,108 | 5.1 | 3 | 36 | 40 | 1 |
| ARGTsoLinkWaterStair | 1,030 | 5.4 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoLinkMasonsLane | 818 | 6.3 | 5 | 72 |  | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 3,526 | 9.1 | 9 | 204 | 479 | 1 |
| ARGTsoGround47 | 2,966 | 5.7 | 7 | 276 | 740 | 1 |
| ARGTsoGround95 | 2,567 | 6.6 | 6 | 180 | 217 | 1 |
| ARGTsoGround96 | 2,565 | 7.0 | 6 | 228 | 203 | 1 |
| ARGTsoGround94 | 2,500 | 6.5 | 7 | 300 | 599 | 1 |
| ARGTsoGround78 | 2,376 | 7.4 | 8 | 216 | 460 | 1 |
| ARGTsoGround86 | 2,369 | 5.5 | 6 | 712 | 904 | 1 |
| ARGTsoGround37 | 2,221 | 5.6 | 6 | 204 | 671 | 1 |
| ARGTsoGround73 | 2,199 | 7.9 | 7 | 204 | 391 | 1 |
| ARGTsoGround75 | 2,186 | 8.0 | 7 | 228 | 271 | 1 |
| ARGTsoGround87 | 2,077 | 5.9 | 6 | 504 | 658 | 1 |
| ARGTsoGround85 | 1,977 | 4.6 | 7 | 368 | 603 | 1 |
| ARGTsoGround48 | 1,824 | 5.1 | 6 | 280 | 619 | 1 |
| ARGTsoGround97 | 1,814 | 5.1 | 9 | 240 | 447 | 1 |
| ARGTsoGround57 | 1,719 | 10.3 | 7 | 144 | 197 | 1 |
| ARGTsoGround77 | 1,427 | 4.5 | 5 | 216 | 484 | 1 |
| ARGTsoGround24 | 1,288 | 3.8 | 5 | 48 | 362 | 1 |
| ARGTsoGround49 | 1,181 | 7.6 | 5 | 188 | 162 | 1 |
| ARGTsoGround25 | 1,151 | 3.3 | 4 | 36 | 244 | 1 |
| ARGTsoGround63 | 1,137 | 5.8 | 7 | 144 | 277 | 1 |
| ARGTsoGround67 | 1,099 | 7.3 | 7 | 108 | 148 | 1 |
| ARGTsoGround74 | 795 | 9.5 | 3 | 60 | 3 | 1 |
| ARGTsoGround72 | 750 | 8.8 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 697 | 9.2 | 2 | 96 | 4 | 1 |
| ARGTsoGround68 | 664 | 4.1 | 4 | 156 | 287 | 1 |
| ARGTsoGround64 | 647 | 6.6 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 624 | 3.6 | 5 | 84 | 218 | 1 |
| ARGTsoGround46 | 489 | 2.8 | 5 | 84 | 188 | 1 |
| ARGTsoGround76 | 441 | 4.2 | 5 | 156 | 158 | 1 |
| ARGTsoGround81 | 421 | 7.4 | 2 | 80 | 2 | 1 |
| ARGTsoGround26 | 409 | 2.2 | 5 | 36 | 60 | 1 |
| ARGTsoGround53 | 268 | 2.8 | 4 | 64 | 101 | 1 |
| ARGTsoGround43 | 249 | 2.9 | 3 | 60 | 109 | 1 |
| ARGTsoGround93 | 242 | 1.4 | 3 | 36 | 86 | 1 |
| ARGTsoGround54 | 218 | 3.6 | 3 | 84 | 80 | 1 |
| ARGTsoGround83 | 212 | 4.0 | 4 | 36 | 80 | 1 |
| ARGTsoGround56 | 184 | 0.9 | 3 | 48 | 63 | 1 |
| ARGTsoGround45 | 178 | 2.4 | 3 | 36 | 76 | 1 |
| ARGTsoGround66 | 170 | 0.9 | 3 | 48 | 57 | 1 |
| ARGTsoGround36 | 164 | 1.8 | 2 | 48 | 58 | 1 |
| ARGTsoGround33 | 159 | 6.9 | 3 | 36 | 87 | 1 |
| ARGTsoGround65 | 154 | 0.6 | 3 | 36 | 51 | 1 |
| ARGTsoGround44 | 131 | 1.0 | 3 | 48 | 39 | 1 |
| ARGTsoGround27 | 131 | 2.2 | 3 | 36 | 65 | 1 |
| ARGTsoGround82 | 126 | 15.9 | 2 | 8 |  | 1 |
| ARGTsoGround88 | 116 | 5.4 | 3 | 48 | 76 | 1 |
| ARGTsoGround71 | 99 | 12.2 | 2 | 8 |  | 1 |
| ARGTsoGround98 | 90 | 4.7 | 3 | 24 | 60 | 1 |
| ARGTsoGround23 | 76 | 9.4 | 2 | 12 |  | 1 |
| ARGTsoGround34 | 75 | 1.1 | 3 | 24 | 26 | 1 |
| ARGTsoGround69 | 63 | 4.0 | 3 | 36 |  | 1 |
| ARGTsoGround38 | 33 | 3.3 | 3 | 24 | 24 | 1 |
| ARGTsoGround59 | 33 | 3.3 | 3 | 24 |  | 1 |
| ARGTsoGround55 | 18 | 0.1 | 1 | 12 | 1 | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 204 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 204 | | 1 | 12 | | 2 |
