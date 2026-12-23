# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 452,347 | 700,000 | 1,000,000 |
| Draws | 971 | 2,000 | 2,800 |
| Placed things | 375 | | |
| Models | 137 | | |
| Texture files | 34, 70.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 90 models, 46,759 triangles (0.10 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,026 / 8,168 / 10,530 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 3 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 415 / 466 / 511 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,958 | 2 | 2 | 7 |
| 29,35 | 10,731 | 21 | 21 | 50 |
| 29,36 | 1,117 | 3 | 3 | 6 |
| 30,34 | 37,097 | 67 | 23 | 136 |
| 30,35 | 94,248 | 213 | 67 | 367 |
| 30,36 | 47,974 | 93 | 43 | 225 |
| 31,34 | 39,124 | 84 | 33 | 179 |
| 31,35 | 134,875 | 321 | 104 | 740 |
| 31,36 | 72,303 | 143 | 55 | 292 |
| 32,34 | 2,609 | 6 | 6 | 11 |
| 32,35 | 10,311 | 18 | 18 | 42 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoMarketHomes | 10,530 | 6.5 | 11 | 360 | 1242 | 1 |
| ARGTsoFruitReturn | 10,420 | 7.8 | 11 | 420 | 1176 | 1 |
| ARGTsoTreeMindersHall | 10,224 | 6.5 | 11 | 420 | 1246 | 1 |
| ARGTsoQuayHouse | 10,160 | 6.3 | 10 | 384 | 1224 | 1 |
| ARGTsoLowerMarket | 9,768 | 5.7 | 11 | 492 | 1043 | 1 |
| ARGTsoXanmeerNW | 9,602 | 4.5 | 10 | 264 | 1263 | 1 |
| ARGTsoQuarryBunks | 9,466 | 5.8 | 10 | 384 | 1396 | 1 |
| ARGTsoCarversHomes | 9,134 | 6.1 | 9 | 324 | 1134 | 1 |
| ARGTsoXanmeerSW | 9,064 | 4.3 | 10 | 408 | 1193 | 1 |
| ARGTsoMasonWest | 8,847 | 6.3 | 10 | 348 | 1201 | 1 |
| ARGTsoForge | 8,794 | 6.1 | 10 | 420 | 1031 | 1 |
| ARGTsoHuntersHouse | 8,787 | 6.4 | 11 | 336 | 1107 | 1 |
| ARGTsoDreamLodgings | 8,778 | 6.9 | 11 | 324 | 1016 | 1 |
| ARGTsoQuarryHouse | 8,265 | 6.9 | 11 | 360 | 893 | 1 |
| ARGTsoHighWatch | 8,104 | 5.6 | 10 | 300 | 1112 | 1 |
| ARGTsoApothecaryStores | 7,780 | 7.6 | 11 | 336 | 838 | 1 |
| ARGTsoGamMeeshHouse | 7,684 | 7.0 | 10 | 360 | 826 | 1 |
| ARGTsoSapSeller | 7,674 | 6.6 | 11 | 324 | 914 | 1 |
| ARGTsoCookRow | 7,639 | 6.7 | 10 | 288 | 949 | 1 |
| ARGTsoElderEast | 7,430 | 6.6 | 11 | 348 | 1002 | 1 |
| ARGTsoCaravanHouse | 7,193 | 6.2 | 10 | 288 | 845 | 1 |
| ARGTsoXanmeerSE | 6,884 | 3.2 | 10 | 288 | 1077 | 1 |
| ARGTsoCarversYard | 6,873 | 6.2 | 10 | 336 | 825 | 1 |
| ARGTsoXanmeerNE | 6,832 | 3.2 | 10 | 156 | 1056 | 1 |
| ARGTsoRaftStore | 6,786 | 6.5 | 10 | 324 | 944 | 1 |
| ARGTsoElderWest | 6,648 | 7.2 | 11 | 264 | 898 | 1 |
| ARGTsoWheelwright | 6,600 | 7.0 | 11 | 312 | 660 | 1 |
| ARGTsoListeningRoom | 6,184 | 7.2 | 11 | 228 | 767 | 1 |
| ARGTsoCartStore | 5,790 | 7.3 | 11 | 264 | 602 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoSmokeHouse | 5,534 | 6.5 | 10 | 228 | 704 | 1 |
| ARGTsoMasonEast | 5,339 | 6.1 | 8 | 228 | 709 | 1 |
| ARGTsoLowWatch | 4,289 | 5.5 | 7 | 180 | 539 | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoRockFaceA | 1,700 | 11.0 | 1 | 216 | 272 | 6 |
| ARGTsoYardHandCart | 1,540 | | 1 | 36 | | 2 |
| ARGTsoMudRing | 1,412 | 7.9 | 2 | 356 | 262 | 1 |
| ARGTsoRockQuarryA | 1,400 | 15.1 | 1 | 106 |  | 1 |
| ARGTsoHistRing | 1,334 | 3.9 | 3 | 348 | 336 | 1 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 6 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 4 |
| ARGTsoYardClothRack | 1,156 | | 3 | 36 | | 1 |
| ARGTsoYardDryingRack | 1,156 | | 3 | 36 | | 5 |
| ARGTsoGateThorn | 1,108 | 4.9 | 3 | 36 | 40 | 1 |
| ARGTsoLinkWaterStair | 1,094 | 4.9 | 5 | 72 |  | 1 |
| ARGTsoGateTselan | 1,080 | 5.0 | 3 | 36 | 40 | 1 |
| ARGTsoYardScaffold | 1,074 | | 2 | 48 | | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoRockLedgeA | 900 | 17.4 | 1 | 112 |  | 8 |
| ARGTsoLinkMasonsLane | 850 | 5.6 | 5 | 72 |  | 1 |
| ARGTsoYardCanopy | 744 | | 3 | 48 | | 1 |
| ARGTsoYardCanopyOchre | 744 | | 3 | 48 | | 1 |
| ARGTsoYardTimberStack | 708 | | 2 | 24 | | 2 |
| ARGTsoYardLoadedSledge | 638 | | 2 | 24 | | 1 |
| ARGTsoYardSlabRack | 576 | | 3 | 12 | | 3 |
| ARGTsoRockSplitA | 556 | 16.3 | 1 | 110 |  | 25 |
| ARGTsoYardSledge | 544 | | 1 | 12 | | 2 |
| ARGTsoYardRolledMats | 520 | | 1 | 12 | | 4 |
| ARGTsoYardBankerCap | 494 | | 2 | 24 | | 1 |
| ARGTsoYardReedSheaves | 492 | | 1 | 12 | | 3 |
| ARGTsoRockBoulderB | 479 | 25.1 | 1 | 112 |  | 20 |
| ARGTsoRockBoulderC | 479 | 19.9 | 1 | 106 |  | 10 |
| ARGTsoYardBanker | 466 | | 3 | 24 | | 1 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |
| ARGTsoRockBoulderA | 380 | 21.1 | 1 | 56 |  | 34 |
| ARGTsoYardToolTray | 368 | | 2 | 12 | | 4 |
| ARGTsoYardOffcuts | 330 | | 1 | 12 | | 3 |
| ARGTsoYardWashStone | 324 | | 2 | 12 | | 3 |
| ARGTsoYardGoodsStepsOchre | 322 | | 3 | 36 | | 1 |
| ARGTsoYardCookStone | 300 | | 2 | 60 | | 1 |
| ARGTsoYardTradeTable | 268 | | 2 | 12 | | 6 |
| ARGTsoRockCobbleA | 258 | 43.0 | 1 | 166 |  | 42 |
| ARGTsoYardBlockPile | 206 | | 2 | 36 | | 2 |
| ARGTsoYardGreatBlock | 132 | | 2 | 12 | | 2 |
| ARGTsoYardStoneSeat | 128 | | 2 | 12 | | 11 |
| ARGTsoYardStoneSeatOchre | 128 | | 2 | 12 | | 4 |
| ARGTsoYardStoneSeatRed | 128 | | 2 | 12 | | 4 |
| ARGTsoYardOfferingStone | 100 | | 2 | 24 | | 3 |
| ARGTsoYardLowStoneTable | 98 | | 2 | 12 | | 4 |
| ARGTsoYardHerbTrough | 90 | | 3 | 12 | | 11 |
| ARGTsoYardJarLedge | 76 | | 1 | 12 | | 5 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 3,730 | 9.3 | 9 | 204 | 479 | 1 |
| ARGTsoGround47 | 3,116 | 5.9 | 7 | 276 | 740 | 1 |
| ARGTsoGround86 | 2,849 | 6.2 | 6 | 712 | 904 | 1 |
| ARGTsoGround96 | 2,797 | 7.3 | 6 | 228 | 203 | 1 |
| ARGTsoGround75 | 2,778 | 9.4 | 7 | 228 | 271 | 1 |
| ARGTsoGround94 | 2,777 | 6.9 | 7 | 300 | 599 | 1 |
| ARGTsoGround57 | 2,745 | 13.2 | 6 | 156 | 237 | 1 |
| ARGTsoGround73 | 2,591 | 8.7 | 7 | 204 | 423 | 1 |
| ARGTsoGround95 | 2,587 | 6.6 | 6 | 180 | 249 | 1 |
| ARGTsoGround37 | 2,359 | 5.5 | 6 | 204 | 681 | 1 |
| ARGTsoGround78 | 2,330 | 7.1 | 8 | 216 | 460 | 1 |
| ARGTsoGround87 | 2,193 | 5.9 | 6 | 504 | 658 | 1 |
| ARGTsoGround85 | 2,072 | 4.8 | 7 | 368 | 603 | 1 |
| ARGTsoGround48 | 1,950 | 5.4 | 5 | 280 | 619 | 1 |
| ARGTsoGround97 | 1,888 | 5.0 | 9 | 240 | 447 | 1 |
| ARGTsoGround77 | 1,611 | 4.9 | 5 | 216 | 484 | 1 |
| ARGTsoGround24 | 1,400 | 3.9 | 5 | 48 | 362 | 1 |
| ARGTsoGround63 | 1,333 | 6.3 | 7 | 144 | 277 | 1 |
| ARGTsoGround74 | 1,310 | 13.7 | 4 | 60 | 3 | 1 |
| ARGTsoGround49 | 1,280 | 7.0 | 5 | 188 | 194 | 1 |
| ARGTsoGround67 | 1,225 | 7.9 | 7 | 108 | 148 | 1 |
| ARGTsoGround25 | 1,002 | 3.0 | 4 | 36 | 244 | 1 |
| ARGTsoGround64 | 942 | 9.0 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 925 | 5.1 | 5 | 84 | 218 | 1 |
| ARGTsoGround68 | 831 | 5.0 | 4 | 156 | 287 | 1 |
| ARGTsoGround72 | 748 | 7.2 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 732 | 7.7 | 2 | 96 | 4 | 1 |
| ARGTsoGround46 | 717 | 4.0 | 5 | 84 | 188 | 1 |
| ARGTsoGround26 | 683 | 3.4 | 4 | 36 | 60 | 1 |
| ARGTsoGround54 | 598 | 8.6 | 3 | 84 | 80 | 1 |
| ARGTsoGround53 | 581 | 5.4 | 4 | 64 | 101 | 1 |
| ARGTsoGround76 | 580 | 5.3 | 5 | 156 | 158 | 1 |
| ARGTsoGround81 | 542 | 7.3 | 2 | 80 | 2 | 1 |
| ARGTsoGround66 | 455 | 2.3 | 3 | 48 | 57 | 1 |
| ARGTsoGround56 | 454 | 2.1 | 3 | 48 | 63 | 1 |
| ARGTsoGround36 | 439 | 4.4 | 2 | 48 | 48 | 1 |
| ARGTsoGround43 | 429 | 4.3 | 3 | 60 | 109 | 1 |
| ARGTsoGround83 | 320 | 5.5 | 4 | 36 | 80 | 1 |
| ARGTsoGround33 | 299 | 11.2 | 3 | 36 | 87 | 1 |
| ARGTsoGround93 | 271 | 1.4 | 3 | 36 | 86 | 1 |
| ARGTsoGround44 | 236 | 1.7 | 3 | 48 | 39 | 1 |
| ARGTsoGround45 | 210 | 2.8 | 3 | 36 | 108 | 1 |
| ARGTsoGround88 | 204 | 8.9 | 3 | 48 | 76 | 1 |
| ARGTsoGround82 | 187 | 12.6 | 2 | 8 |  | 1 |
| ARGTsoGround65 | 154 | 0.6 | 3 | 36 | 51 | 1 |
| ARGTsoGround27 | 149 | 2.1 | 3 | 36 | 65 | 1 |
| ARGTsoGround98 | 135 | 6.8 | 3 | 24 | 60 | 1 |
| ARGTsoGround71 | 99 | 9.9 | 2 | 8 |  | 1 |
| ARGTsoGround23 | 78 | 8.6 | 2 | 12 |  | 1 |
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
