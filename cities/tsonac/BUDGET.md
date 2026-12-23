# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 285,378 | 700,000 | 1,000,000 |
| Draws | 582 | 2,000 | 2,800 |
| Placed things | 127 | | |
| Models | 98 | | |
| Texture files | 27, 59.3 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 88 models, 43,351 triangles (0.15 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,571 / 7,578 / 8,970 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 5 / 10 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 394 / 449 / 506 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 180 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 30,34 | 25,612 | 44 | 11 | 108 |
| 30,35 | 71,248 | 144 | 32 | 299 |
| 30,36 | 27,676 | 56 | 12 | 153 |
| 31,34 | 25,049 | 58 | 16 | 142 |
| 31,35 | 92,727 | 192 | 39 | 636 |
| 31,36 | 43,066 | 88 | 17 | 206 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoTreeMindersHall | 8,970 | 5.9 | 10 | 408 | 1156 | 1 |
| ARGTsoQuayHouse | 8,860 | 6.0 | 9 | 384 | 1182 | 1 |
| ARGTsoFruitReturn | 8,828 | 6.9 | 9 | 432 | 1218 | 1 |
| ARGTsoQuarryBunks | 8,506 | 5.5 | 9 | 360 | 1312 | 1 |
| ARGTsoXanmeerNW | 8,328 | 4.4 | 10 | 228 | 1153 | 1 |
| ARGTsoMarketHomes | 8,294 | 5.7 | 10 | 288 | 1158 | 1 |
| ARGTsoLowerMarket | 8,224 | 5.0 | 9 | 492 | 967 | 1 |
| ARGTsoXanmeerSW | 8,030 | 4.2 | 10 | 384 | 1090 | 1 |
| ARGTsoCarversHomes | 7,840 | 5.8 | 8 | 288 | 1164 | 1 |
| ARGTsoMasonWest | 7,639 | 5.8 | 9 | 336 | 1159 | 1 |
| ARGTsoDreamLodgings | 7,552 | 6.5 | 10 | 348 | 944 | 1 |
| ARGTsoForge | 7,480 | 5.4 | 9 | 432 | 1001 | 1 |
| ARGTsoHuntersHouse | 7,179 | 5.7 | 10 | 312 | 981 | 1 |
| ARGTsoHighWatch | 6,892 | 5.2 | 9 | 300 | 1104 | 1 |
| ARGTsoXanmeerSE | 6,797 | 3.2 | 9 | 252 | 948 | 1 |
| ARGTsoQuarryHouse | 6,791 | 6.1 | 10 | 336 | 875 | 1 |
| ARGTsoXanmeerNE | 6,738 | 3.3 | 9 | 132 | 932 | 1 |
| ARGTsoCookRow | 6,651 | 6.1 | 9 | 312 | 979 | 1 |
| ARGTsoSapSeller | 6,518 | 6.1 | 10 | 324 | 930 | 1 |
| ARGTsoElderEast | 6,448 | 6.0 | 10 | 324 | 876 | 1 |
| ARGTsoGamMeeshHouse | 6,342 | 6.4 | 9 | 348 | 784 | 1 |
| ARGTsoCarversYard | 6,009 | 5.4 | 9 | 360 | 795 | 1 |
| ARGTsoApothecaryStores | 5,876 | 6.5 | 10 | 300 | 826 | 1 |
| ARGTsoRaftStore | 5,698 | 6.0 | 9 | 312 | 894 | 1 |
| ARGTsoCaravanHouse | 5,635 | 5.7 | 9 | 264 | 791 | 1 |
| ARGTsoCrane | 5,580 | 44.6 | 3 | 12 | 104 | 1 |
| ARGTsoElderWest | 5,420 | 6.3 | 9 | 252 | 932 | 1 |
| ARGTsoWheelwright | 5,318 | 5.9 | 10 | 288 | 652 | 1 |
| ARGTsoListeningRoom | 4,928 | 6.4 | 9 | 252 | 843 | 1 |
| ARGTsoMasonEast | 4,711 | 6.0 | 6 | 216 | 701 | 1 |
| ARGTsoSmokeHouse | 4,438 | 5.6 | 8 | 204 | 726 | 1 |
| ARGTsoCartStore | 4,290 | 6.4 | 10 | 252 | 644 | 1 |
| ARGTsoLowWatch | 3,665 | 5.3 | 5 | 180 | 531 | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 2 | 348 | 336 | 1 |
| ARGTsoLinkWaterStair | 1,030 | 5.4 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 1,026 | 9.4 | 2 | 96 | 346 | 1 |
| ARGTsoGateThorn | 838 | 4.1 | 3 | 36 | 40 | 1 |
| ARGTsoGateTselan | 826 | 4.3 | 3 | 36 | 40 | 1 |
| ARGTsoLinkMasonsLane | 818 | 6.3 | 5 | 72 |  | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 3,300 | 8.4 | 8 | 204 | 479 | 1 |
| ARGTsoGround47 | 2,686 | 5.3 | 7 | 276 | 740 | 1 |
| ARGTsoGround86 | 2,393 | 5.4 | 6 | 712 | 904 | 1 |
| ARGTsoGround94 | 2,228 | 5.8 | 7 | 300 | 599 | 1 |
| ARGTsoGround78 | 2,192 | 7.1 | 8 | 216 | 460 | 1 |
| ARGTsoGround87 | 2,127 | 6.0 | 6 | 504 | 658 | 1 |
| ARGTsoGround73 | 2,119 | 7.7 | 6 | 204 | 391 | 1 |
| ARGTsoGround75 | 2,026 | 7.4 | 6 | 228 | 271 | 1 |
| ARGTsoGround95 | 2,024 | 4.9 | 6 | 180 | 309 | 1 |
| ARGTsoGround37 | 2,009 | 5.2 | 6 | 204 | 671 | 1 |
| ARGTsoGround97 | 1,884 | 5.1 | 9 | 240 | 447 | 1 |
| ARGTsoGround96 | 1,883 | 4.9 | 6 | 228 | 255 | 1 |
| ARGTsoGround85 | 1,877 | 4.4 | 7 | 368 | 603 | 1 |
| ARGTsoGround57 | 1,759 | 10.4 | 6 | 144 | 197 | 1 |
| ARGTsoGround48 | 1,730 | 5.0 | 5 | 280 | 619 | 1 |
| ARGTsoGround77 | 1,349 | 4.2 | 5 | 216 | 484 | 1 |
| ARGTsoGround24 | 1,298 | 3.7 | 5 | 48 | 362 | 1 |
| ARGTsoGround49 | 1,181 | 7.8 | 5 | 188 | 162 | 1 |
| ARGTsoGround25 | 1,120 | 3.1 | 4 | 36 | 332 | 1 |
| ARGTsoGround63 | 1,057 | 5.4 | 6 | 144 | 277 | 1 |
| ARGTsoGround67 | 1,019 | 6.8 | 6 | 108 | 148 | 1 |
| ARGTsoGround74 | 819 | 9.8 | 3 | 60 | 3 | 1 |
| ARGTsoGround72 | 750 | 8.8 | 2 | 104 | 6 | 1 |
| ARGTsoGround26 | 710 | 3.1 | 4 | 36 | 236 | 1 |
| ARGTsoGround39 | 697 | 9.2 | 2 | 96 | 4 | 1 |
| ARGTsoGround68 | 661 | 4.1 | 4 | 156 | 287 | 1 |
| ARGTsoGround64 | 647 | 6.6 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 579 | 3.4 | 5 | 84 | 218 | 1 |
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
| ARGTsoGround98 | 87 | 4.7 | 3 | 24 | 60 | 1 |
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
