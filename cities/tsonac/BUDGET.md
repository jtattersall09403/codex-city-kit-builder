# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 230,472 | 700,000 | 1,000,000 |
| Draws | 574 | 2,000 | 2,800 |
| Placed things | 127 | | |
| Models | 98 | | |
| Texture files | 23, 50.8 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 88 models, 41,713 triangles (0.18 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,094 / 6,071 / 7,640 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 5 / 10 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 394 / 451 / 506 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 180 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 30,34 | 21,314 | 43 | 11 | 105 |
| 30,35 | 56,916 | 139 | 32 | 290 |
| 30,36 | 23,799 | 57 | 12 | 151 |
| 31,34 | 21,514 | 58 | 16 | 139 |
| 31,35 | 70,337 | 188 | 38 | 620 |
| 31,36 | 36,316 | 88 | 17 | 199 |
| 32,35 | 276 | 1 | 1 | 1 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoQuayHouse | 7,640 | 5.5 | 9 | 396 | 1098 | 1 |
| ARGTsoFruitReturn | 7,574 | 6.6 | 9 | 396 | 1104 | 1 |
| ARGTsoTreeMindersHall | 7,464 | 5.3 | 10 | 384 | 1030 | 1 |
| ARGTsoQuarryBunks | 7,140 | 4.9 | 9 | 360 | 1312 | 1 |
| ARGTsoMarketHomes | 6,710 | 5.2 | 10 | 288 | 1116 | 1 |
| ARGTsoCarversHomes | 6,476 | 5.1 | 8 | 288 | 1092 | 1 |
| ARGTsoLowerMarket | 6,460 | 4.2 | 8 | 456 | 853 | 1 |
| ARGTsoXanmeerNW | 6,389 | 3.6 | 9 | 228 | 1154 | 1 |
| ARGTsoDreamLodgings | 6,202 | 6.0 | 9 | 312 | 872 | 1 |
| ARGTsoXanmeerSW | 6,185 | 3.4 | 9 | 384 | 1092 | 1 |
| ARGTsoHuntersHouse | 6,023 | 5.2 | 10 | 300 | 1035 | 1 |
| ARGTsoMasonWest | 5,943 | 4.8 | 9 | 348 | 1117 | 1 |
| ARGTsoHighWatch | 5,758 | 4.7 | 9 | 300 | 1146 | 1 |
| ARGTsoForge | 5,744 | 4.6 | 9 | 396 | 905 | 1 |
| ARGTsoQuarryHouse | 5,575 | 5.7 | 10 | 312 | 803 | 1 |
| ARGTsoGamMeeshHouse | 5,454 | 5.9 | 9 | 348 | 784 | 1 |
| ARGTsoCookRow | 5,453 | 5.4 | 9 | 264 | 865 | 1 |
| ARGTsoXanmeerSE | 5,400 | 2.6 | 8 | 252 | 946 | 1 |
| ARGTsoElderEast | 5,298 | 5.6 | 10 | 300 | 876 | 1 |
| ARGTsoXanmeerNE | 5,271 | 2.7 | 8 | 132 | 931 | 1 |
| ARGTsoRaftStore | 5,090 | 5.6 | 9 | 324 | 894 | 1 |
| ARGTsoApothecaryStores | 5,062 | 6.3 | 10 | 300 | 796 | 1 |
| ARGTsoSapSeller | 4,910 | 5.1 | 10 | 288 | 816 | 1 |
| ARGTsoCaravanHouse | 4,833 | 5.0 | 9 | 276 | 791 | 1 |
| ARGTsoCarversYard | 4,699 | 4.6 | 8 | 324 | 723 | 1 |
| ARGTsoWheelwright | 4,558 | 5.7 | 10 | 288 | 652 | 1 |
| ARGTsoElderWest | 4,448 | 5.8 | 9 | 240 | 818 | 1 |
| ARGTsoListeningRoom | 4,162 | 5.9 | 9 | 228 | 759 | 1 |
| ARGTsoMasonEast | 3,827 | 5.2 | 6 | 216 | 701 | 1 |
| ARGTsoCartStore | 3,678 | 5.7 | 10 | 240 | 602 | 1 |
| ARGTsoSmokeHouse | 3,654 | 5.0 | 8 | 192 | 696 | 1 |
| ARGTsoLowWatch | 2,783 | 4.3 | 5 | 180 | 531 | 1 |
| ARGTsoCrane | 1,642 | 26.7 | 2 | 12 | 12 | 1 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 2 | 348 | 336 | 1 |
| ARGTsoLinkWaterStair | 814 | 4.5 | 5 | 72 |  | 1 |
| ARGTsoGateTselan | 804 | 4.3 | 3 | 36 | 40 | 1 |
| ARGTsoGateThorn | 804 | 4.2 | 3 | 36 | 40 | 1 |
| ARGTsoLinkMasonsLane | 694 | 5.6 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 546 | 8.2 | 2 | 84 | 186 | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |
| ARGTsoRaft | 276 | 2.1 | 1 | 12 | 96 | 1 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 2,338 | 6.2 | 8 | 204 | 479 | 1 |
| ARGTsoGround86 | 2,335 | 5.3 | 6 | 712 | 904 | 1 |
| ARGTsoGround47 | 2,173 | 4.4 | 7 | 276 | 740 | 1 |
| ARGTsoGround37 | 1,887 | 4.7 | 6 | 204 | 671 | 1 |
| ARGTsoGround94 | 1,850 | 5.0 | 7 | 300 | 599 | 1 |
| ARGTsoGround85 | 1,735 | 4.2 | 7 | 368 | 603 | 1 |
| ARGTsoGround73 | 1,735 | 6.3 | 6 | 204 | 391 | 1 |
| ARGTsoGround78 | 1,718 | 5.7 | 8 | 216 | 460 | 1 |
| ARGTsoGround48 | 1,700 | 4.8 | 6 | 280 | 619 | 1 |
| ARGTsoGround87 | 1,691 | 5.1 | 6 | 468 | 624 | 1 |
| ARGTsoGround75 | 1,514 | 5.6 | 6 | 228 | 271 | 1 |
| ARGTsoGround97 | 1,391 | 4.0 | 9 | 240 | 447 | 1 |
| ARGTsoGround77 | 1,157 | 3.8 | 5 | 216 | 484 | 1 |
| ARGTsoGround49 | 1,101 | 7.3 | 5 | 188 | 162 | 1 |
| ARGTsoGround24 | 1,088 | 3.1 | 5 | 48 | 362 | 1 |
| ARGTsoGround95 | 1,049 | 2.9 | 6 | 180 | 309 | 1 |
| ARGTsoGround96 | 1,035 | 3.2 | 6 | 228 | 255 | 1 |
| ARGTsoGround63 | 889 | 4.6 | 6 | 144 | 277 | 1 |
| ARGTsoGround25 | 827 | 2.5 | 3 | 36 | 332 | 1 |
| ARGTsoGround67 | 763 | 5.1 | 6 | 108 | 148 | 1 |
| ARGTsoGround72 | 750 | 8.8 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 697 | 9.2 | 2 | 96 | 4 | 1 |
| ARGTsoGround68 | 664 | 4.1 | 4 | 156 | 287 | 1 |
| ARGTsoGround64 | 647 | 6.6 | 5 | 216 | 278 | 1 |
| ARGTsoGround57 | 642 | 4.6 | 6 | 84 | 177 | 1 |
| ARGTsoGround26 | 605 | 2.7 | 4 | 36 | 236 | 1 |
| ARGTsoGround58 | 550 | 3.2 | 5 | 84 | 218 | 1 |
| ARGTsoGround46 | 489 | 2.8 | 5 | 84 | 188 | 1 |
| ARGTsoGround74 | 455 | 5.4 | 3 | 60 | 3 | 1 |
| ARGTsoGround76 | 441 | 4.2 | 5 | 156 | 158 | 1 |
| ARGTsoGround81 | 421 | 7.4 | 2 | 80 | 2 | 1 |
| ARGTsoGround53 | 268 | 2.8 | 4 | 64 | 101 | 1 |
| ARGTsoGround43 | 249 | 2.9 | 3 | 60 | 109 | 1 |
| ARGTsoGround93 | 243 | 1.4 | 3 | 36 | 86 | 1 |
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
| ARGTsoGround88 | 112 | 5.4 | 3 | 48 | 74 | 1 |
| ARGTsoGround71 | 99 | 12.2 | 2 | 8 |  | 1 |
| ARGTsoGround98 | 92 | 4.8 | 3 | 24 | 60 | 1 |
| ARGTsoGround23 | 76 | 9.2 | 2 | 12 |  | 1 |
| ARGTsoGround34 | 75 | 1.1 | 3 | 24 | 26 | 1 |
| ARGTsoGround69 | 63 | 3.9 | 3 | 36 |  | 1 |
| ARGTsoGround38 | 33 | 3.3 | 3 | 24 | 24 | 1 |
| ARGTsoGround59 | 33 | 3.3 | 3 | 24 |  | 1 |
| ARGTsoGround55 | 18 | 0.1 | 1 | 12 | 1 | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 204 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 204 | | 1 | 12 | | 2 |
