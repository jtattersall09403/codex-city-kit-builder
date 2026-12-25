# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 588,464 | 700,000 | 1,000,000 |
| Draws | 1013 | 2,000 | 2,800 |
| Placed things | 371 | | |
| Models | 136 | | |
| Texture files | 34, 70.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 91 models, 47,519 triangles (0.08 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,257 / 11,558 / 14,497 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 4 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 442 / 476 / 525 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 1092 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,500 | 1 | 1 | 4 |
| 29,35 | 8,999 | 16 | 16 | 37 |
| 29,36 | 479 | 1 | 1 | 2 |
| 30,34 | 50,690 | 74 | 25 | 138 |
| 30,35 | 123,575 | 232 | 66 | 523 |
| 30,36 | 58,337 | 92 | 42 | 227 |
| 31,34 | 48,573 | 93 | 36 | 181 |
| 31,35 | 188,477 | 329 | 100 | 745 |
| 31,36 | 94,488 | 148 | 57 | 302 |
| 32,34 | 3,383 | 9 | 9 | 20 |
| 32,35 | 9,963 | 18 | 18 | 38 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoQuayHouse | 14,497 | 7.9 | 11 | 396 | 1308 | 1 |
| ARGTsoTreeMindersHall | 14,418 | 8.0 | 11 | 432 | 1402 | 1 |
| ARGTsoQuarryHouse | 13,956 | 11.2 | 11 | 360 | 1003 | 1 |
| ARGTsoLowerMarket | 13,854 | 7.4 | 11 | 492 | 1075 | 1 |
| ARGTsoMarketHomes | 13,578 | 8.2 | 11 | 324 | 1318 | 1 |
| ARGTsoSapSeller | 13,574 | 10.9 | 11 | 336 | 992 | 1 |
| ARGTsoElderEast | 13,515 | 10.1 | 11 | 348 | 904 | 1 |
| ARGTsoMasonWest | 12,317 | 8.0 | 11 | 372 | 1325 | 1 |
| ARGTsoForge | 12,174 | 7.8 | 10 | 420 | 1079 | 1 |
| ARGTsoFruitReturn | 12,043 | 8.5 | 11 | 408 | 1316 | 1 |
| ARGTsoDreamLodgings | 12,018 | 9.2 | 11 | 336 | 1072 | 1 |
| ARGTsoCarversHomes | 11,860 | 7.5 | 9 | 324 | 1240 | 1 |
| ARGTsoApothecaryStores | 11,813 | 10.9 | 11 | 336 | 898 | 1 |
| ARGTsoHuntersHouse | 11,668 | 7.7 | 11 | 348 | 1091 | 1 |
| ARGTsoQuarryBunks | 11,449 | 6.3 | 10 | 384 | 1540 | 1 |
| ARGTsoCaravanHouse | 11,003 | 8.3 | 10 | 300 | 889 | 1 |
| ARGTsoCarversYard | 10,880 | 8.8 | 10 | 336 | 861 | 1 |
| ARGTsoElderWest | 10,516 | 9.6 | 11 | 264 | 966 | 1 |
| ARGTsoGamMeeshHouse | 10,249 | 8.7 | 10 | 360 | 854 | 1 |
| ARGTsoHighWatch | 9,865 | 6.5 | 10 | 300 | 1224 | 1 |
| ARGTsoCookRow | 9,636 | 8.1 | 10 | 300 | 1009 | 1 |
| ARGTsoListeningRoom | 9,534 | 10.6 | 11 | 228 | 819 | 1 |
| ARGTsoMasonEast | 9,354 | 9.0 | 8 | 228 | 749 | 1 |
| ARGTsoRaftStore | 8,875 | 7.9 | 10 | 324 | 1032 | 1 |
| ARGTsoWheelwright | 8,781 | 9.2 | 11 | 312 | 718 | 1 |
| ARGTsoSmokeHouse | 8,618 | 10.0 | 10 | 216 | 758 | 1 |
| ARGTsoXanmeerNW | 8,364 | 3.5 | 10 | 876 | 1316 | 1 |
| ARGTsoCartStore | 7,743 | 9.5 | 11 | 264 | 618 | 1 |
| ARGTsoXanmeerNE | 7,559 | 2.9 | 10 | 420 | 1698 | 1 |
| ARGTsoXanmeerSE | 7,518 | 2.8 | 10 | 552 | 1719 | 1 |
| ARGTsoXanmeerSW | 7,360 | 3.1 | 10 | 1092 | 1246 | 1 |
| ARGTsoLowWatch | 5,293 | 6.3 | 7 | 180 | 575 | 1 |
| ARGTsoCrane | 4,774 | 36.9 | 3 | 12 | 104 | 1 |
| ARGTsoRockFaceA | 1,500 | 9.7 | 1 | 216 | 240 | 6 |
| ARGTsoYardDryingRack | 1,479 | | 3 | 36 | | 5 |
| ARGTsoYardClothRack | 1,476 | | 3 | 36 | | 2 |
| ARGTsoYardWashStone | 1,475 | | 2 | 12 | | 3 |
| ARGTsoGateTselan | 1,454 | 6.4 | 3 | 36 | 40 | 1 |
| ARGTsoHistRing | 1,441 | 3.1 | 3 | 348 | 336 | 1 |
| ARGTsoRockQuarryA | 1,400 | 15.1 | 1 | 106 |  | 1 |
| ARGTsoYardCanopyOchre | 1,393 | | 3 | 48 | | 1 |
| ARGTsoYardCanopy | 1,392 | | 3 | 48 | | 1 |
| ARGTsoYardTradeTable | 1,348 | | 2 | 12 | | 6 |
| ARGTsoYardScaffold | 1,338 | | 2 | 48 | | 1 |
| ARGTsoYardRolledMats | 1,335 | | 1 | 12 | | 4 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 4 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 5 |
| ARGTsoYardReedSheaves | 1,285 | | 1 | 12 | | 3 |
| ARGTsoRaft | 1,277 | 8.9 | 1 | 12 | 88 | 1 |
| ARGTsoYardLoadedSledge | 1,237 | | 2 | 24 | | 1 |
| ARGTsoMudRing | 1,230 | 4.9 | 2 | 356 | 262 | 1 |
| ARGTsoYardGoodsStepsOchre | 1,168 | | 3 | 36 | | 1 |
| ARGTsoYardBankerCap | 1,061 | | 2 | 24 | | 1 |
| ARGTsoYardOffcuts | 1,046 | | 1 | 12 | | 3 |
| ARGTsoYardStoneSeat | 1,030 | | 3 | 12 | | 11 |
| ARGTsoYardStoneSeatOchre | 1,030 | | 3 | 12 | | 4 |
| ARGTsoYardStoneSeatRed | 1,030 | | 3 | 12 | | 4 |
| ARGTsoYardBlockPile | 1,024 | | 2 | 36 | | 2 |
| ARGTsoYardOfferingStone | 1,024 | | 2 | 24 | | 3 |
| ARGTsoYardBanker | 925 | | 3 | 24 | | 1 |
| ARGTsoYardCookStone | 914 | | 2 | 60 | | 1 |
| ARGTsoRockLedgeA | 900 | 17.4 | 1 | 112 |  | 7 |
| ARGTsoYardLowStoneTable | 848 | | 1 | 12 | | 4 |
| ARGTsoYardHerbTrough | 845 | | 3 | 12 | | 12 |
| ARGTsoYardTimberStack | 783 | | 2 | 24 | | 2 |
| ARGTsoYardHandCart | 758 | | 1 | 36 | | 2 |
| ARGTsoYardSledge | 750 | | 1 | 12 | | 2 |
| ARGTsoLinkWaterStair | 676 | 2.6 | 5 | 72 |  | 1 |
| ARGTsoCarversStone | 603 | 4.9 | 2 | 96 | 346 | 1 |
| ARGTsoYardJarLedge | 584 | | 1 | 12 | | 5 |
| ARGTsoRockSplitA | 556 | 16.3 | 1 | 110 |  | 27 |
| ARGTsoLinkMasonsLane | 536 | 2.7 | 5 | 72 |  | 1 |
| ARGTsoRockBoulderB | 479 | 25.1 | 1 | 112 |  | 20 |
| ARGTsoRockBoulderC | 479 | 19.9 | 1 | 106 |  | 10 |
| ARGTsoYardGreatBlock | 478 | | 2 | 12 | | 2 |
| ARGTsoGateThorn | 477 | 2.3 | 2 | 36 | 40 | 1 |
| ARGTsoYardSlabRack | 467 | | 3 | 12 | | 3 |
| ARGTsoRockBoulderA | 380 | 21.1 | 1 | 56 |  | 32 |
| ARGTsoSisterRing | 266 | 3.7 | 2 | 168 |  | 1 |
| ARGTsoRockCobbleA | 258 | 43.0 | 1 | 166 |  | 42 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 4,359 | 10.1 | 9 | 204 | 414 | 1 |
| ARGTsoGround97 | 3,263 | 7.2 | 9 | 240 | 339 | 1 |
| ARGTsoGround57 | 3,144 | 12.7 | 7 | 156 | 213 | 1 |
| ARGTsoGround75 | 3,074 | 9.0 | 8 | 324 | 259 | 1 |
| ARGTsoGround83 | 2,697 | 20.4 | 7 | 36 | 30 | 1 |
| ARGTsoGround86 | 2,637 | 5.4 | 6 | 712 | 745 | 1 |
| ARGTsoGround37 | 2,551 | 5.8 | 6 | 204 | 545 | 1 |
| ARGTsoGround73 | 2,485 | 7.8 | 8 | 204 | 347 | 1 |
| ARGTsoGround67 | 2,314 | 11.0 | 8 | 108 | 115 | 1 |
| ARGTsoGround85 | 1,977 | 4.3 | 7 | 368 | 476 | 1 |
| ARGTsoGround47 | 1,805 | 3.2 | 7 | 276 | 563 | 1 |
| ARGTsoGround95 | 1,716 | 4.1 | 5 | 180 | 217 | 1 |
| ARGTsoGround77 | 1,662 | 3.6 | 5 | 216 | 358 | 1 |
| ARGTsoGround96 | 1,594 | 4.0 | 5 | 228 | 167 | 1 |
| ARGTsoGround58 | 1,573 | 7.9 | 5 | 84 | 151 | 1 |
| ARGTsoGround78 | 1,564 | 4.4 | 8 | 216 | 357 | 1 |
| ARGTsoGround87 | 1,558 | 3.9 | 7 | 504 | 533 | 1 |
| ARGTsoGround94 | 1,405 | 3.4 | 6 | 300 | 473 | 1 |
| ARGTsoGround27 | 1,333 | 10.3 | 5 | 36 | 20 | 1 |
| ARGTsoGround63 | 1,126 | 5.2 | 8 | 144 | 199 | 1 |
| ARGTsoGround48 | 1,031 | 2.6 | 6 | 280 | 446 | 1 |
| ARGTsoGround64 | 971 | 6.1 | 6 | 216 | 190 | 1 |
| ARGTsoGround68 | 966 | 4.6 | 6 | 156 | 207 | 1 |
| ARGTsoGround74 | 937 | 7.8 | 5 | 60 | 3 | 1 |
| ARGTsoGround24 | 734 | 2.2 | 5 | 48 | 344 | 1 |
| ARGTsoGround49 | 670 | 3.0 | 5 | 188 | 162 | 1 |
| ARGTsoGround25 | 615 | 1.9 | 5 | 36 | 244 | 1 |
| ARGTsoGround76 | 507 | 4.3 | 6 | 156 | 121 | 1 |
| ARGTsoGround36 | 497 | 4.6 | 3 | 48 | 48 | 1 |
| ARGTsoGround54 | 480 | 4.1 | 4 | 84 | 80 | 1 |
| ARGTsoGround46 | 448 | 2.3 | 6 | 84 | 160 | 1 |
| ARGTsoGround26 | 431 | 2.1 | 5 | 36 | 60 | 1 |
| ARGTsoGround66 | 341 | 1.7 | 4 | 48 | 57 | 1 |
| ARGTsoGround65 | 335 | 1.4 | 5 | 48 | 59 | 1 |
| ARGTsoGround56 | 316 | 1.6 | 4 | 48 | 58 | 1 |
| ARGTsoGround72 | 305 | 2.6 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 301 | 2.6 | 2 | 96 | 4 | 1 |
| ARGTsoGround53 | 256 | 2.9 | 5 | 64 | 77 | 1 |
| ARGTsoGround43 | 236 | 1.8 | 4 | 60 | 59 | 1 |
| ARGTsoGround81 | 224 | 2.7 | 2 | 80 | 2 | 1 |
| ARGTsoGround93 | 211 | 1.0 | 4 | 36 | 30 | 1 |
| ARGTsoGround44 | 204 | 1.6 | 4 | 48 | 39 | 1 |
| ARGTsoGround55 | 200 | 0.9 | 1 | 12 | 1 | 1 |
| ARGTsoGround45 | 182 | 2.1 | 3 | 36 | 76 | 1 |
| ARGTsoGround33 | 112 | 2.6 | 5 | 36 | 47 | 1 |
| ARGTsoGround34 | 110 | 1.8 | 4 | 24 | 26 | 1 |
| ARGTsoGround82 | 75 | 4.3 | 2 | 8 |  | 1 |
| ARGTsoGround23 | 58 | 3.1 | 4 | 12 | 24 | 1 |
| ARGTsoGround88 | 39 | 1.7 | 3 | 48 | 28 | 1 |
| ARGTsoGround71 | 38 | 3.3 | 2 | 8 |  | 1 |
| ARGTsoGround69 | 33 | 2.3 | 2 | 36 |  | 1 |
| ARGTsoGround98 | 31 | 1.6 | 3 | 24 | 24 | 1 |
| ARGTsoGround38 | 17 | 0.7 | 3 | 24 | 6 | 1 |
| ARGTsoGround59 | 16 | 1.7 | 2 | 24 |  | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 84 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 84 | | 1 | 12 | | 2 |
