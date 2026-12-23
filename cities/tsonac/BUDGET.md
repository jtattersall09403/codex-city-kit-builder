# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 306,856 | 700,000 | 1,000,000 |
| Draws | 595 | 2,000 | 2,800 |
| Placed things | 127 | | |
| Models | 98 | | |
| Texture files | 27, 59.3 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 88 models, 43,817 triangles (0.14 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,571 / 8,242 / 9,934 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 5 / 10 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 410 / 453 / 506 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 180 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 30,34 | 28,008 | 44 | 11 | 111 |
| 30,35 | 75,024 | 146 | 32 | 308 |
| 30,36 | 29,551 | 56 | 12 | 157 |
| 31,34 | 27,633 | 62 | 16 | 143 |
| 31,35 | 98,866 | 198 | 39 | 636 |
| 31,36 | 47,774 | 89 | 17 | 215 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoFruitReturn | 9,934 | 7.7 | 10 | 408 | 1176 | 1 |
| ARGTsoQuayHouse | 9,878 | 6.6 | 10 | 384 | 1140 | 1 |
| ARGTsoTreeMindersHall | 9,632 | 6.5 | 10 | 420 | 1246 | 1 |
| ARGTsoMarketHomes | 9,332 | 6.4 | 10 | 324 | 1242 | 1 |
| ARGTsoLowerMarket | 9,078 | 5.4 | 10 | 492 | 1043 | 1 |
| ARGTsoQuarryBunks | 8,932 | 5.8 | 9 | 384 | 1396 | 1 |
| ARGTsoCarversHomes | 8,662 | 6.1 | 8 | 312 | 1176 | 1 |
| ARGTsoXanmeerNW | 8,547 | 4.5 | 10 | 228 | 1153 | 1 |
| ARGTsoXanmeerSW | 8,442 | 4.4 | 10 | 384 | 1090 | 1 |
| ARGTsoMasonWest | 8,375 | 6.4 | 9 | 384 | 1117 | 1 |
| ARGTsoHuntersHouse | 8,185 | 6.2 | 10 | 348 | 1023 | 1 |
| ARGTsoForge | 8,152 | 5.7 | 9 | 432 | 1031 | 1 |
| ARGTsoDreamLodgings | 8,088 | 6.8 | 10 | 324 | 1016 | 1 |
| ARGTsoQuarryHouse | 7,587 | 6.6 | 10 | 360 | 893 | 1 |
| ARGTsoHighWatch | 7,504 | 5.5 | 9 | 300 | 1112 | 1 |
| ARGTsoElderEast | 7,206 | 6.5 | 10 | 360 | 960 | 1 |
| ARGTsoSapSeller | 7,050 | 6.5 | 10 | 324 | 914 | 1 |
| ARGTsoGamMeeshHouse | 7,010 | 6.7 | 9 | 360 | 826 | 1 |
| ARGTsoCookRow | 7,005 | 6.5 | 9 | 300 | 949 | 1 |
| ARGTsoApothecaryStores | 6,928 | 7.3 | 10 | 336 | 838 | 1 |
| ARGTsoXanmeerSE | 6,878 | 3.3 | 10 | 252 | 948 | 1 |
| ARGTsoXanmeerNE | 6,790 | 3.4 | 10 | 132 | 932 | 1 |
| ARGTsoCaravanHouse | 6,763 | 6.3 | 9 | 300 | 845 | 1 |
| ARGTsoRaftStore | 6,378 | 6.4 | 9 | 324 | 944 | 1 |
| ARGTsoCarversYard | 6,333 | 5.8 | 9 | 336 | 825 | 1 |
| ARGTsoElderWest | 6,260 | 6.5 | 9 | 264 | 898 | 1 |
| ARGTsoWheelwright | 6,048 | 6.7 | 10 | 312 | 660 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoListeningRoom | 5,492 | 7.1 | 10 | 228 | 767 | 1 |
| ARGTsoSmokeHouse | 5,274 | 6.5 | 8 | 228 | 662 | 1 |
| ARGTsoCartStore | 5,170 | 6.8 | 10 | 264 | 602 | 1 |
| ARGTsoMasonEast | 4,919 | 6.2 | 7 | 228 | 751 | 1 |
| ARGTsoLowWatch | 3,889 | 5.6 | 6 | 180 | 539 | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 2 | 348 | 336 | 1 |
| ARGTsoLinkWaterStair | 1,030 | 5.4 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoGateThorn | 880 | 4.2 | 3 | 36 | 40 | 1 |
| ARGTsoGateTselan | 864 | 4.4 | 3 | 36 | 40 | 1 |
| ARGTsoLinkMasonsLane | 818 | 6.3 | 5 | 72 |  | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 3,496 | 9.0 | 9 | 204 | 479 | 1 |
| ARGTsoGround47 | 2,667 | 5.3 | 7 | 276 | 740 | 1 |
| ARGTsoGround86 | 2,437 | 5.4 | 6 | 712 | 904 | 1 |
| ARGTsoGround94 | 2,233 | 5.8 | 7 | 300 | 599 | 1 |
| ARGTsoGround78 | 2,212 | 7.1 | 8 | 216 | 460 | 1 |
| ARGTsoGround73 | 2,199 | 8.0 | 7 | 204 | 391 | 1 |
| ARGTsoGround75 | 2,186 | 8.0 | 7 | 228 | 271 | 1 |
| ARGTsoGround87 | 2,127 | 6.0 | 6 | 504 | 658 | 1 |
| ARGTsoGround37 | 2,107 | 5.1 | 6 | 204 | 671 | 1 |
| ARGTsoGround95 | 1,979 | 4.9 | 6 | 180 | 309 | 1 |
| ARGTsoGround96 | 1,895 | 4.9 | 6 | 228 | 255 | 1 |
| ARGTsoGround97 | 1,851 | 5.1 | 9 | 240 | 447 | 1 |
| ARGTsoGround85 | 1,833 | 4.4 | 7 | 368 | 603 | 1 |
| ARGTsoGround57 | 1,762 | 10.4 | 6 | 144 | 197 | 1 |
| ARGTsoGround48 | 1,730 | 5.0 | 5 | 280 | 619 | 1 |
| ARGTsoGround77 | 1,309 | 4.1 | 5 | 216 | 484 | 1 |
| ARGTsoGround24 | 1,274 | 3.7 | 5 | 48 | 362 | 1 |
| ARGTsoGround49 | 1,181 | 7.8 | 5 | 188 | 162 | 1 |
| ARGTsoGround63 | 1,137 | 5.8 | 7 | 144 | 277 | 1 |
| ARGTsoGround67 | 1,099 | 7.3 | 7 | 108 | 148 | 1 |
| ARGTsoGround25 | 1,083 | 3.1 | 4 | 36 | 332 | 1 |
| ARGTsoGround74 | 819 | 9.8 | 3 | 60 | 3 | 1 |
| ARGTsoGround72 | 750 | 8.8 | 2 | 104 | 6 | 1 |
| ARGTsoGround26 | 705 | 3.1 | 4 | 36 | 236 | 1 |
| ARGTsoGround39 | 697 | 9.2 | 2 | 96 | 4 | 1 |
| ARGTsoGround68 | 664 | 4.1 | 4 | 156 | 287 | 1 |
| ARGTsoGround64 | 647 | 6.6 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 582 | 3.4 | 5 | 84 | 218 | 1 |
| ARGTsoGround46 | 489 | 2.8 | 5 | 84 | 188 | 1 |
| ARGTsoGround76 | 441 | 4.2 | 5 | 156 | 158 | 1 |
| ARGTsoGround81 | 421 | 7.4 | 2 | 80 | 2 | 1 |
| ARGTsoGround53 | 268 | 2.8 | 4 | 64 | 101 | 1 |
| ARGTsoGround43 | 249 | 2.9 | 3 | 60 | 109 | 1 |
| ARGTsoGround93 | 242 | 1.4 | 3 | 36 | 86 | 1 |
| ARGTsoGround54 | 218 | 3.6 | 3 | 84 | 80 | 1 |
| ARGTsoGround83 | 212 | 4.0 | 4 | 36 | 80 | 1 |
| ARGTsoGround56 | 184 | 0.9 | 3 | 48 | 63 | 1 |
| ARGTsoGround45 | 178 | 2.5 | 3 | 36 | 76 | 1 |
| ARGTsoGround66 | 170 | 0.9 | 3 | 48 | 57 | 1 |
| ARGTsoGround36 | 164 | 1.8 | 2 | 48 | 58 | 1 |
| ARGTsoGround33 | 159 | 6.9 | 3 | 36 | 87 | 1 |
| ARGTsoGround65 | 154 | 0.6 | 3 | 36 | 51 | 1 |
| ARGTsoGround44 | 131 | 1.0 | 3 | 48 | 39 | 1 |
| ARGTsoGround27 | 131 | 2.2 | 3 | 36 | 65 | 1 |
| ARGTsoGround82 | 126 | 15.9 | 2 | 8 |  | 1 |
| ARGTsoGround88 | 114 | 5.5 | 3 | 48 | 76 | 1 |
| ARGTsoGround71 | 99 | 12.2 | 2 | 8 |  | 1 |
| ARGTsoGround98 | 90 | 4.7 | 3 | 24 | 60 | 1 |
| ARGTsoGround23 | 76 | 9.3 | 2 | 12 |  | 1 |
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
