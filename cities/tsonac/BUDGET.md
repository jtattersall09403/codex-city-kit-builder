# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 323,405 | 700,000 | 1,000,000 |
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
| Triangles a model: middle / nine in ten under / most | 1,582 / 8,789 / 10,784 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 5 / 10 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 418 / 460 / 507 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 180 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 30,34 | 29,452 | 44 | 11 | 112 |
| 30,35 | 78,089 | 148 | 32 | 311 |
| 30,36 | 31,857 | 57 | 12 | 158 |
| 31,34 | 28,749 | 62 | 16 | 143 |
| 31,35 | 104,662 | 199 | 39 | 637 |
| 31,36 | 50,596 | 90 | 17 | 216 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoQuayHouse | 10,784 | 6.6 | 10 | 396 | 1224 | 1 |
| ARGTsoMarketHomes | 10,298 | 6.6 | 10 | 336 | 1242 | 1 |
| ARGTsoFruitReturn | 10,206 | 7.6 | 10 | 408 | 1176 | 1 |
| ARGTsoTreeMindersHall | 10,148 | 6.4 | 10 | 420 | 1246 | 1 |
| ARGTsoLowerMarket | 9,902 | 5.6 | 10 | 492 | 1043 | 1 |
| ARGTsoQuarryBunks | 9,724 | 5.8 | 9 | 384 | 1396 | 1 |
| ARGTsoXanmeerNW | 9,078 | 4.3 | 10 | 228 | 1160 | 1 |
| ARGTsoCarversHomes | 9,072 | 6.2 | 8 | 312 | 1134 | 1 |
| ARGTsoXanmeerSW | 8,994 | 4.2 | 10 | 384 | 1097 | 1 |
| ARGTsoMasonWest | 8,883 | 6.3 | 9 | 372 | 1201 | 1 |
| ARGTsoForge | 8,750 | 6.0 | 9 | 444 | 1031 | 1 |
| ARGTsoHuntersHouse | 8,563 | 6.3 | 10 | 348 | 1107 | 1 |
| ARGTsoDreamLodgings | 8,144 | 6.9 | 10 | 324 | 1016 | 1 |
| ARGTsoQuarryHouse | 8,137 | 6.9 | 10 | 360 | 893 | 1 |
| ARGTsoHighWatch | 8,064 | 5.7 | 9 | 312 | 1112 | 1 |
| ARGTsoElderEast | 7,606 | 6.6 | 10 | 360 | 1002 | 1 |
| ARGTsoCookRow | 7,577 | 6.6 | 9 | 300 | 949 | 1 |
| ARGTsoSapSeller | 7,506 | 6.6 | 10 | 324 | 914 | 1 |
| ARGTsoApothecaryStores | 7,292 | 7.5 | 10 | 336 | 838 | 1 |
| ARGTsoGamMeeshHouse | 7,108 | 6.8 | 9 | 360 | 826 | 1 |
| ARGTsoElderWest | 7,008 | 6.7 | 9 | 264 | 898 | 1 |
| ARGTsoCaravanHouse | 6,853 | 6.2 | 9 | 288 | 845 | 1 |
| ARGTsoCarversYard | 6,729 | 6.0 | 9 | 336 | 825 | 1 |
| ARGTsoXanmeerSE | 6,663 | 3.1 | 10 | 276 | 1011 | 1 |
| ARGTsoRaftStore | 6,652 | 6.5 | 9 | 324 | 944 | 1 |
| ARGTsoXanmeerNE | 6,583 | 3.1 | 10 | 156 | 997 | 1 |
| ARGTsoWheelwright | 6,462 | 6.9 | 10 | 312 | 660 | 1 |
| ARGTsoListeningRoom | 5,920 | 7.1 | 10 | 228 | 767 | 1 |
| ARGTsoCartStore | 5,636 | 7.0 | 10 | 264 | 602 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoSmokeHouse | 5,510 | 6.5 | 9 | 228 | 704 | 1 |
| ARGTsoMasonEast | 5,389 | 6.4 | 7 | 240 | 709 | 1 |
| ARGTsoLowWatch | 4,099 | 5.5 | 6 | 180 | 539 | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 3 | 348 | 336 | 1 |
| ARGTsoGateThorn | 1,110 | 4.9 | 3 | 36 | 40 | 1 |
| ARGTsoGateTselan | 1,108 | 5.1 | 3 | 36 | 40 | 1 |
| ARGTsoLinkWaterStair | 1,062 | 4.8 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoLinkMasonsLane | 850 | 5.6 | 5 | 72 |  | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 3,530 | 8.9 | 9 | 204 | 479 | 1 |
| ARGTsoGround47 | 2,986 | 5.5 | 7 | 276 | 740 | 1 |
| ARGTsoGround96 | 2,577 | 6.8 | 6 | 228 | 203 | 1 |
| ARGTsoGround95 | 2,573 | 6.5 | 6 | 180 | 217 | 1 |
| ARGTsoGround94 | 2,520 | 6.3 | 7 | 300 | 599 | 1 |
| ARGTsoGround78 | 2,396 | 7.1 | 8 | 216 | 460 | 1 |
| ARGTsoGround86 | 2,379 | 5.4 | 6 | 712 | 904 | 1 |
| ARGTsoGround37 | 2,243 | 5.3 | 6 | 204 | 671 | 1 |
| ARGTsoGround73 | 2,207 | 7.7 | 7 | 204 | 391 | 1 |
| ARGTsoGround75 | 2,190 | 7.8 | 7 | 228 | 271 | 1 |
| ARGTsoGround87 | 2,093 | 5.6 | 6 | 504 | 658 | 1 |
| ARGTsoGround85 | 1,991 | 4.5 | 7 | 368 | 603 | 1 |
| ARGTsoGround48 | 1,832 | 5.0 | 6 | 280 | 619 | 1 |
| ARGTsoGround97 | 1,832 | 4.9 | 9 | 240 | 447 | 1 |
| ARGTsoGround57 | 1,729 | 10.1 | 7 | 144 | 197 | 1 |
| ARGTsoGround77 | 1,435 | 4.3 | 5 | 216 | 484 | 1 |
| ARGTsoGround24 | 1,292 | 3.8 | 5 | 48 | 362 | 1 |
| ARGTsoGround49 | 1,189 | 7.3 | 5 | 188 | 162 | 1 |
| ARGTsoGround25 | 1,155 | 3.1 | 4 | 36 | 244 | 1 |
| ARGTsoGround63 | 1,149 | 5.6 | 7 | 144 | 277 | 1 |
| ARGTsoGround67 | 1,105 | 7.2 | 7 | 108 | 148 | 1 |
| ARGTsoGround74 | 795 | 9.5 | 3 | 60 | 3 | 1 |
| ARGTsoGround72 | 750 | 8.8 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 697 | 9.2 | 2 | 96 | 4 | 1 |
| ARGTsoGround68 | 666 | 4.1 | 4 | 156 | 287 | 1 |
| ARGTsoGround64 | 647 | 6.6 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 630 | 3.6 | 5 | 84 | 218 | 1 |
| ARGTsoGround46 | 493 | 2.8 | 5 | 84 | 188 | 1 |
| ARGTsoGround76 | 445 | 4.2 | 5 | 156 | 158 | 1 |
| ARGTsoGround81 | 421 | 7.4 | 2 | 80 | 2 | 1 |
| ARGTsoGround26 | 413 | 2.1 | 5 | 36 | 60 | 1 |
| ARGTsoGround53 | 272 | 2.8 | 4 | 64 | 101 | 1 |
| ARGTsoGround43 | 257 | 2.6 | 3 | 60 | 109 | 1 |
| ARGTsoGround93 | 254 | 1.4 | 3 | 36 | 86 | 1 |
| ARGTsoGround83 | 220 | 3.9 | 4 | 36 | 80 | 1 |
| ARGTsoGround54 | 218 | 3.6 | 3 | 84 | 80 | 1 |
| ARGTsoGround56 | 184 | 0.9 | 3 | 48 | 63 | 1 |
| ARGTsoGround45 | 178 | 2.4 | 3 | 36 | 76 | 1 |
| ARGTsoGround66 | 170 | 0.9 | 3 | 48 | 57 | 1 |
| ARGTsoGround36 | 164 | 1.8 | 2 | 48 | 58 | 1 |
| ARGTsoGround33 | 159 | 6.9 | 3 | 36 | 87 | 1 |
| ARGTsoGround65 | 154 | 0.6 | 3 | 36 | 51 | 1 |
| ARGTsoGround27 | 139 | 2.0 | 3 | 36 | 65 | 1 |
| ARGTsoGround44 | 131 | 1.0 | 3 | 48 | 39 | 1 |
| ARGTsoGround82 | 126 | 15.9 | 2 | 8 |  | 1 |
| ARGTsoGround88 | 116 | 5.4 | 3 | 48 | 76 | 1 |
| ARGTsoGround71 | 99 | 12.2 | 2 | 8 |  | 1 |
| ARGTsoGround98 | 90 | 4.7 | 3 | 24 | 60 | 1 |
| ARGTsoGround23 | 76 | 9.4 | 2 | 12 |  | 1 |
| ARGTsoGround34 | 75 | 1.1 | 3 | 24 | 26 | 1 |
| ARGTsoGround69 | 63 | 4.0 | 3 | 36 |  | 1 |
| ARGTsoGround38 | 35 | 3.2 | 3 | 24 | 24 | 1 |
| ARGTsoGround59 | 33 | 3.3 | 3 | 24 |  | 1 |
| ARGTsoGround55 | 18 | 0.1 | 1 | 12 | 1 | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 204 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 204 | | 1 | 12 | | 2 |
