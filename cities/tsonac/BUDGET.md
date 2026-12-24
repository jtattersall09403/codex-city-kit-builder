# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 680,550 | 700,000 | 1,000,000 |
| Draws | 1015 | 2,000 | 2,800 |
| Placed things | 371 | | |
| Models | 136 | | |
| Texture files | 34, 70.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 91 models, 48,641 triangles (0.07 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,634 / 11,873 / 14,475 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 4 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 447 / 475 / 524 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 1092 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,700 | 1 | 1 | 4 |
| 29,35 | 8,999 | 16 | 16 | 37 |
| 29,36 | 479 | 1 | 1 | 2 |
| 30,34 | 54,247 | 74 | 25 | 138 |
| 30,35 | 150,484 | 232 | 66 | 523 |
| 30,36 | 61,453 | 93 | 42 | 227 |
| 31,34 | 55,564 | 93 | 36 | 181 |
| 31,35 | 233,847 | 329 | 100 | 745 |
| 31,36 | 100,431 | 149 | 57 | 302 |
| 32,34 | 3,383 | 9 | 9 | 20 |
| 32,35 | 9,963 | 18 | 18 | 38 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoTreeMindersHall | 14,475 | 8.0 | 11 | 432 | 1382 | 1 |
| ARGTsoMarketHomes | 14,001 | 8.4 | 11 | 324 | 1302 | 1 |
| ARGTsoQuarryHouse | 13,734 | 11.0 | 11 | 360 | 987 | 1 |
| ARGTsoQuayHouse | 13,714 | 7.5 | 11 | 396 | 1288 | 1 |
| ARGTsoLowerMarket | 13,554 | 7.1 | 11 | 492 | 1051 | 1 |
| ARGTsoSapSeller | 13,432 | 10.8 | 11 | 336 | 976 | 1 |
| ARGTsoElderEast | 13,381 | 10.0 | 11 | 348 | 892 | 1 |
| ARGTsoMasonWest | 12,463 | 8.1 | 11 | 372 | 1305 | 1 |
| ARGTsoForge | 12,281 | 7.8 | 10 | 420 | 1059 | 1 |
| ARGTsoFruitReturn | 12,207 | 8.5 | 11 | 408 | 1296 | 1 |
| ARGTsoCarversHomes | 12,038 | 7.6 | 9 | 324 | 1224 | 1 |
| ARGTsoApothecaryStores | 12,011 | 11.1 | 11 | 336 | 886 | 1 |
| ARGTsoDreamLodgings | 11,958 | 9.1 | 11 | 336 | 1056 | 1 |
| ARGTsoXanmeerNW | 11,875 | 5.1 | 10 | 876 | 1279 | 1 |
| ARGTsoHuntersHouse | 11,871 | 7.9 | 11 | 348 | 1075 | 1 |
| ARGTsoQuarryBunks | 11,457 | 6.3 | 10 | 384 | 1516 | 1 |
| ARGTsoCaravanHouse | 11,182 | 8.4 | 10 | 300 | 873 | 1 |
| ARGTsoCarversYard | 10,990 | 8.7 | 10 | 336 | 845 | 1 |
| ARGTsoXanmeerSW | 10,725 | 4.6 | 10 | 1092 | 1209 | 1 |
| ARGTsoElderWest | 10,580 | 9.7 | 11 | 264 | 954 | 1 |
| ARGTsoGamMeeshHouse | 10,266 | 8.7 | 10 | 360 | 842 | 1 |
| ARGTsoXanmeerNE | 10,024 | 3.8 | 10 | 420 | 1665 | 1 |
| ARGTsoXanmeerSE | 9,990 | 3.8 | 10 | 552 | 1686 | 1 |
| ARGTsoHighWatch | 9,944 | 6.5 | 10 | 300 | 1200 | 1 |
| ARGTsoCookRow | 9,602 | 8.1 | 10 | 300 | 993 | 1 |
| ARGTsoListeningRoom | 9,362 | 10.5 | 11 | 228 | 807 | 1 |
| ARGTsoMasonEast | 9,324 | 9.1 | 8 | 228 | 737 | 1 |
| ARGTsoRaftStore | 9,038 | 8.0 | 10 | 324 | 1024 | 1 |
| ARGTsoSmokeHouse | 8,851 | 10.2 | 10 | 216 | 746 | 1 |
| ARGTsoWheelwright | 8,688 | 9.1 | 11 | 312 | 710 | 1 |
| ARGTsoCartStore | 8,219 | 9.8 | 11 | 264 | 610 | 1 |
| ARGTsoCrane | 5,674 | 44.8 | 3 | 12 | 104 | 1 |
| ARGTsoLowWatch | 5,148 | 6.1 | 7 | 180 | 567 | 1 |
| ARGTsoMudRing | 3,125 | 12.6 | 2 | 356 | 262 | 1 |
| ARGTsoYardCanopyOchre | 3,077 | | 3 | 48 | | 1 |
| ARGTsoYardCanopy | 3,074 | | 3 | 48 | | 1 |
| ARGTsoYardDryingRack | 2,739 | | 3 | 36 | | 5 |
| ARGTsoYardClothRack | 2,738 | | 3 | 36 | | 2 |
| ARGTsoRaft | 2,405 | 16.5 | 1 | 12 | 88 | 1 |
| ARGTsoYardBankerCap | 1,881 | | 2 | 24 | | 1 |
| ARGTsoYardScaffold | 1,828 | | 2 | 48 | | 1 |
| ARGTsoYardCookStone | 1,732 | | 2 | 60 | | 1 |
| ARGTsoRockFaceA | 1,700 | 11.0 | 1 | 216 | 272 | 6 |
| ARGTsoYardHandCart | 1,690 | | 1 | 36 | | 2 |
| ARGTsoHistRing | 1,681 | 3.6 | 3 | 348 | 336 | 1 |
| ARGTsoYardBanker | 1,673 | | 3 | 24 | | 1 |
| ARGTsoYardSlabRack | 1,519 | | 3 | 12 | | 3 |
| ARGTsoYardWashStone | 1,475 | | 2 | 12 | | 3 |
| ARGTsoGateTselan | 1,435 | 6.3 | 3 | 36 | 40 | 1 |
| ARGTsoRockQuarryA | 1,400 | 15.1 | 1 | 106 |  | 1 |
| ARGTsoYardTradeTable | 1,348 | | 2 | 12 | | 6 |
| ARGTsoYardRolledMats | 1,335 | | 1 | 12 | | 4 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 4 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 5 |
| ARGTsoYardReedSheaves | 1,285 | | 1 | 12 | | 3 |
| ARGTsoYardLoadedSledge | 1,237 | | 2 | 24 | | 1 |
| ARGTsoLinkWaterStair | 1,224 | 4.6 | 5 | 72 |  | 1 |
| ARGTsoYardGoodsStepsOchre | 1,168 | | 3 | 36 | | 1 |
| ARGTsoYardOffcuts | 1,046 | | 1 | 12 | | 3 |
| ARGTsoCarversStone | 1,045 | 8.8 | 2 | 96 | 346 | 1 |
| ARGTsoYardStoneSeat | 1,030 | | 3 | 12 | | 11 |
| ARGTsoYardStoneSeatOchre | 1,030 | | 3 | 12 | | 4 |
| ARGTsoYardStoneSeatRed | 1,030 | | 3 | 12 | | 4 |
| ARGTsoYardBlockPile | 1,024 | | 2 | 36 | | 2 |
| ARGTsoYardOfferingStone | 1,024 | | 2 | 24 | | 3 |
| ARGTsoLinkMasonsLane | 1,009 | 5.0 | 5 | 72 |  | 1 |
| ARGTsoRockLedgeA | 900 | 17.4 | 1 | 112 |  | 7 |
| ARGTsoYardLowStoneTable | 848 | | 1 | 12 | | 4 |
| ARGTsoYardHerbTrough | 845 | | 3 | 12 | | 12 |
| ARGTsoYardTimberStack | 783 | | 2 | 24 | | 2 |
| ARGTsoYardSledge | 750 | | 1 | 12 | | 2 |
| ARGTsoGateThorn | 732 | 3.3 | 2 | 36 | 40 | 1 |
| ARGTsoYardJarLedge | 584 | | 1 | 12 | | 5 |
| ARGTsoRockSplitA | 556 | 16.3 | 1 | 110 |  | 27 |
| ARGTsoRockBoulderB | 479 | 25.1 | 1 | 112 |  | 20 |
| ARGTsoRockBoulderC | 479 | 19.9 | 1 | 106 |  | 10 |
| ARGTsoYardGreatBlock | 478 | | 2 | 12 | | 2 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |
| ARGTsoRockBoulderA | 380 | 21.1 | 1 | 56 |  | 32 |
| ARGTsoRockCobbleA | 258 | 43.0 | 1 | 166 |  | 42 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 9,548 | 22.6 | 9 | 204 | 461 | 1 |
| ARGTsoGround75 | 7,110 | 20.7 | 8 | 324 | 259 | 1 |
| ARGTsoGround73 | 5,593 | 17.7 | 8 | 204 | 391 | 1 |
| ARGTsoGround57 | 5,306 | 21.5 | 7 | 156 | 237 | 1 |
| ARGTsoGround97 | 4,531 | 10.2 | 9 | 240 | 393 | 1 |
| ARGTsoGround86 | 4,340 | 8.9 | 6 | 712 | 778 | 1 |
| ARGTsoGround67 | 4,305 | 21.1 | 8 | 108 | 148 | 1 |
| ARGTsoGround37 | 3,859 | 8.8 | 6 | 204 | 663 | 1 |
| ARGTsoGround96 | 3,813 | 9.4 | 5 | 228 | 167 | 1 |
| ARGTsoGround95 | 3,726 | 8.7 | 5 | 180 | 217 | 1 |
| ARGTsoGround47 | 3,624 | 6.6 | 7 | 276 | 668 | 1 |
| ARGTsoGround78 | 3,274 | 9.4 | 8 | 216 | 406 | 1 |
| ARGTsoGround87 | 3,222 | 7.8 | 7 | 504 | 640 | 1 |
| ARGTsoGround85 | 3,098 | 6.6 | 7 | 368 | 531 | 1 |
| ARGTsoGround94 | 3,050 | 7.3 | 6 | 300 | 473 | 1 |
| ARGTsoGround83 | 3,025 | 23.0 | 7 | 36 | 80 | 1 |
| ARGTsoGround77 | 2,753 | 7.1 | 5 | 216 | 466 | 1 |
| ARGTsoGround74 | 2,533 | 20.5 | 5 | 60 | 3 | 1 |
| ARGTsoGround63 | 2,527 | 11.5 | 8 | 144 | 259 | 1 |
| ARGTsoGround48 | 2,124 | 5.2 | 6 | 280 | 475 | 1 |
| ARGTsoGround58 | 2,041 | 10.3 | 5 | 84 | 200 | 1 |
| ARGTsoGround68 | 1,642 | 8.2 | 6 | 156 | 269 | 1 |
| ARGTsoGround64 | 1,626 | 10.3 | 6 | 216 | 278 | 1 |
| ARGTsoGround27 | 1,427 | 11.9 | 5 | 36 | 65 | 1 |
| ARGTsoGround49 | 1,411 | 6.5 | 5 | 188 | 162 | 1 |
| ARGTsoGround24 | 1,201 | 3.7 | 5 | 48 | 344 | 1 |
| ARGTsoGround76 | 1,112 | 8.8 | 6 | 156 | 158 | 1 |
| ARGTsoGround36 | 1,082 | 9.8 | 3 | 48 | 48 | 1 |
| ARGTsoGround54 | 1,064 | 9.0 | 4 | 84 | 80 | 1 |
| ARGTsoGround25 | 983 | 3.0 | 5 | 36 | 244 | 1 |
| ARGTsoGround26 | 917 | 4.5 | 5 | 36 | 60 | 1 |
| ARGTsoGround46 | 875 | 4.2 | 6 | 84 | 188 | 1 |
| ARGTsoGround72 | 796 | 7.1 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 782 | 6.8 | 2 | 96 | 4 | 1 |
| ARGTsoGround53 | 666 | 6.7 | 5 | 64 | 101 | 1 |
| ARGTsoGround66 | 651 | 3.2 | 4 | 48 | 57 | 1 |
| ARGTsoGround56 | 626 | 3.1 | 4 | 48 | 63 | 1 |
| ARGTsoGround81 | 578 | 7.1 | 2 | 80 | 2 | 1 |
| ARGTsoGround43 | 514 | 4.2 | 4 | 60 | 109 | 1 |
| ARGTsoGround65 | 404 | 1.7 | 5 | 48 | 59 | 1 |
| ARGTsoGround93 | 377 | 1.8 | 4 | 36 | 86 | 1 |
| ARGTsoGround44 | 350 | 2.7 | 4 | 48 | 39 | 1 |
| ARGTsoGround33 | 332 | 7.6 | 5 | 36 | 87 | 1 |
| ARGTsoGround45 | 245 | 2.9 | 3 | 36 | 76 | 1 |
| ARGTsoGround88 | 211 | 8.7 | 3 | 48 | 76 | 1 |
| ARGTsoGround55 | 200 | 0.9 | 1 | 12 | 1 | 1 |
| ARGTsoGround82 | 199 | 11.9 | 2 | 8 |  | 1 |
| ARGTsoGround98 | 141 | 7.2 | 3 | 24 | 60 | 1 |
| ARGTsoGround34 | 135 | 2.2 | 4 | 24 | 26 | 1 |
| ARGTsoGround71 | 105 | 9.5 | 2 | 8 |  | 1 |
| ARGTsoGround23 | 101 | 5.3 | 4 | 12 | 24 | 1 |
| ARGTsoGround69 | 76 | 4.2 | 3 | 36 |  | 1 |
| ARGTsoGround38 | 43 | 3.5 | 3 | 24 | 24 | 1 |
| ARGTsoGround59 | 37 | 3.4 | 3 | 24 |  | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 204 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 204 | | 1 | 12 | | 2 |
