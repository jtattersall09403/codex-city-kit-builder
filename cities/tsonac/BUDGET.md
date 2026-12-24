# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 558,275 | 700,000 | 1,000,000 |
| Draws | 1004 | 2,000 | 2,800 |
| Placed things | 369 | | |
| Models | 136 | | |
| Texture files | 34, 78.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 91 models, 48,221 triangles (0.09 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,374 / 9,236 / 11,368 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 4 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 445 / 481 / 522 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,700 | 1 | 1 | 4 |
| 29,35 | 8,999 | 16 | 16 | 37 |
| 29,36 | 479 | 1 | 1 | 2 |
| 30,34 | 47,372 | 74 | 25 | 138 |
| 30,35 | 119,712 | 223 | 64 | 367 |
| 30,36 | 52,886 | 93 | 42 | 227 |
| 31,34 | 43,944 | 91 | 36 | 181 |
| 31,35 | 186,918 | 330 | 100 | 736 |
| 31,36 | 82,919 | 148 | 57 | 302 |
| 32,34 | 3,383 | 9 | 9 | 20 |
| 32,35 | 9,963 | 18 | 18 | 38 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoMarketHomes | 11,368 | 7.1 | 11 | 324 | 1286 | 1 |
| ARGTsoTreeMindersHall | 11,184 | 7.1 | 11 | 432 | 1366 | 1 |
| ARGTsoQuayHouse | 10,852 | 6.6 | 11 | 396 | 1272 | 1 |
| ARGTsoLowerMarket | 10,612 | 6.0 | 11 | 492 | 1043 | 1 |
| ARGTsoCarversHomes | 10,396 | 6.9 | 9 | 324 | 1200 | 1 |
| ARGTsoFruitReturn | 10,270 | 8.0 | 11 | 408 | 1288 | 1 |
| ARGTsoSapSeller | 10,108 | 8.4 | 11 | 336 | 968 | 1 |
| ARGTsoQuarryBunks | 10,106 | 5.8 | 10 | 384 | 1492 | 1 |
| ARGTsoHuntersHouse | 9,865 | 7.0 | 11 | 348 | 1059 | 1 |
| ARGTsoQuarryHouse | 9,771 | 8.5 | 11 | 360 | 979 | 1 |
| ARGTsoXanmeerNW | 9,725 | 4.5 | 10 | 264 | 1269 | 1 |
| ARGTsoDreamLodgings | 9,602 | 7.7 | 11 | 336 | 1048 | 1 |
| ARGTsoMasonWest | 9,599 | 6.9 | 11 | 372 | 1289 | 1 |
| ARGTsoXanmeerSW | 9,317 | 4.3 | 10 | 408 | 1199 | 1 |
| ARGTsoElderEast | 9,156 | 7.4 | 11 | 348 | 876 | 1 |
| ARGTsoForge | 8,722 | 6.1 | 10 | 420 | 1043 | 1 |
| ARGTsoApothecaryStores | 8,556 | 8.5 | 11 | 336 | 878 | 1 |
| ARGTsoXanmeerSE | 8,501 | 3.8 | 10 | 288 | 1673 | 1 |
| ARGTsoHighWatch | 8,374 | 5.9 | 10 | 300 | 1184 | 1 |
| ARGTsoXanmeerNE | 8,263 | 3.8 | 10 | 156 | 1652 | 1 |
| ARGTsoGamMeeshHouse | 7,580 | 7.0 | 10 | 360 | 826 | 1 |
| ARGTsoCaravanHouse | 7,569 | 6.4 | 10 | 300 | 857 | 1 |
| ARGTsoWheelwright | 7,526 | 8.1 | 11 | 312 | 702 | 1 |
| ARGTsoCookRow | 7,521 | 6.7 | 10 | 300 | 985 | 1 |
| ARGTsoCarversYard | 7,301 | 6.3 | 10 | 336 | 837 | 1 |
| ARGTsoElderWest | 7,020 | 7.1 | 11 | 264 | 946 | 1 |
| ARGTsoListeningRoom | 6,986 | 8.1 | 11 | 228 | 799 | 1 |
| ARGTsoRaftStore | 6,784 | 6.6 | 10 | 324 | 1008 | 1 |
| ARGTsoCartStore | 6,612 | 8.1 | 11 | 264 | 602 | 1 |
| ARGTsoSmokeHouse | 6,422 | 7.4 | 10 | 216 | 738 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoMasonEast | 5,565 | 6.2 | 8 | 228 | 721 | 1 |
| ARGTsoLowWatch | 4,381 | 5.7 | 7 | 180 | 551 | 1 |
| ARGTsoMudRing | 3,122 | 12.6 | 2 | 356 | 262 | 1 |
| ARGTsoYardCanopy | 3,072 | | 3 | 48 | | 1 |
| ARGTsoYardCanopyOchre | 3,072 | | 3 | 48 | | 1 |
| ARGTsoYardClothRack | 2,724 | | 3 | 36 | | 1 |
| ARGTsoYardDryingRack | 2,724 | | 3 | 36 | | 5 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoYardBankerCap | 1,868 | | 2 | 24 | | 1 |
| ARGTsoYardScaffold | 1,818 | | 2 | 48 | | 1 |
| ARGTsoYardCookStone | 1,732 | | 2 | 60 | | 1 |
| ARGTsoRockFaceA | 1,700 | 11.0 | 1 | 216 | 272 | 6 |
| ARGTsoYardHandCart | 1,668 | | 1 | 36 | | 2 |
| ARGTsoYardBanker | 1,660 | | 3 | 24 | | 1 |
| ARGTsoYardSlabRack | 1,492 | | 3 | 12 | | 3 |
| ARGTsoYardWashStone | 1,468 | | 2 | 12 | | 3 |
| ARGTsoRockQuarryA | 1,400 | 15.1 | 1 | 106 |  | 1 |
| ARGTsoYardTradeTable | 1,348 | | 2 | 12 | | 6 |
| ARGTsoHistRing | 1,334 | 3.9 | 3 | 348 | 336 | 1 |
| ARGTsoYardRolledMats | 1,320 | | 1 | 12 | | 4 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 4 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 5 |
| ARGTsoYardLoadedSledge | 1,202 | | 2 | 24 | | 1 |
| ARGTsoYardReedSheaves | 1,200 | | 1 | 12 | | 3 |
| ARGTsoGateThorn | 1,114 | 5.0 | 3 | 36 | 40 | 1 |
| ARGTsoLinkWaterStair | 1,094 | 4.9 | 5 | 72 |  | 1 |
| ARGTsoGateTselan | 1,084 | 5.1 | 3 | 36 | 40 | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoYardOffcuts | 1,026 | | 1 | 12 | | 3 |
| ARGTsoYardBlockPile | 1,024 | | 2 | 36 | | 2 |
| ARGTsoYardStoneSeat | 1,024 | | 3 | 12 | | 11 |
| ARGTsoYardStoneSeatOchre | 1,024 | | 3 | 12 | | 4 |
| ARGTsoYardStoneSeatRed | 1,024 | | 3 | 12 | | 4 |
| ARGTsoYardOfferingStone | 1,022 | | 2 | 24 | | 3 |
| ARGTsoRockLedgeA | 900 | 17.4 | 1 | 112 |  | 7 |
| ARGTsoLinkMasonsLane | 850 | 5.6 | 5 | 72 |  | 1 |
| ARGTsoYardLowStoneTable | 848 | | 1 | 12 | | 4 |
| ARGTsoYardHerbTrough | 836 | | 3 | 12 | | 11 |
| ARGTsoYardTimberStack | 772 | | 2 | 24 | | 2 |
| ARGTsoYardSledge | 736 | | 1 | 12 | | 2 |
| ARGTsoYardGoodsStepsOchre | 634 | | 3 | 36 | | 1 |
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
| ARGTsoGround84 | 5,369 | 13.7 | 9 | 204 | 461 | 1 |
| ARGTsoGround75 | 4,134 | 13.4 | 8 | 228 | 253 | 1 |
| ARGTsoGround73 | 3,427 | 11.5 | 8 | 204 | 391 | 1 |
| ARGTsoGround47 | 3,152 | 6.0 | 7 | 276 | 668 | 1 |
| ARGTsoGround96 | 2,989 | 7.6 | 6 | 228 | 167 | 1 |
| ARGTsoGround86 | 2,929 | 6.6 | 6 | 712 | 778 | 1 |
| ARGTsoGround57 | 2,872 | 14.8 | 7 | 156 | 237 | 1 |
| ARGTsoGround95 | 2,815 | 6.7 | 6 | 180 | 217 | 1 |
| ARGTsoGround94 | 2,602 | 6.7 | 6 | 300 | 473 | 1 |
| ARGTsoGround87 | 2,442 | 6.5 | 7 | 504 | 640 | 1 |
| ARGTsoGround37 | 2,394 | 5.5 | 6 | 204 | 663 | 1 |
| ARGTsoGround78 | 2,277 | 7.1 | 8 | 216 | 406 | 1 |
| ARGTsoGround85 | 2,190 | 5.1 | 7 | 368 | 531 | 1 |
| ARGTsoGround97 | 2,102 | 5.3 | 9 | 240 | 393 | 1 |
| ARGTsoGround48 | 2,012 | 5.4 | 6 | 280 | 475 | 1 |
| ARGTsoGround67 | 1,902 | 10.9 | 8 | 108 | 148 | 1 |
| ARGTsoGround77 | 1,816 | 5.3 | 5 | 216 | 466 | 1 |
| ARGTsoGround63 | 1,712 | 8.3 | 8 | 144 | 259 | 1 |
| ARGTsoGround24 | 1,498 | 4.2 | 5 | 48 | 344 | 1 |
| ARGTsoGround74 | 1,426 | 11.7 | 5 | 60 | 3 | 1 |
| ARGTsoGround49 | 1,280 | 7.0 | 5 | 188 | 162 | 1 |
| ARGTsoGround25 | 1,187 | 3.4 | 4 | 36 | 244 | 1 |
| ARGTsoGround64 | 1,048 | 7.5 | 6 | 216 | 278 | 1 |
| ARGTsoGround58 | 1,020 | 5.6 | 5 | 84 | 200 | 1 |
| ARGTsoGround68 | 917 | 5.2 | 5 | 156 | 269 | 1 |
| ARGTsoGround46 | 837 | 4.2 | 6 | 84 | 188 | 1 |
| ARGTsoGround26 | 774 | 3.8 | 5 | 36 | 60 | 1 |
| ARGTsoGround76 | 757 | 6.0 | 6 | 156 | 158 | 1 |
| ARGTsoGround72 | 748 | 7.2 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 732 | 7.7 | 2 | 96 | 4 | 1 |
| ARGTsoGround54 | 727 | 6.1 | 4 | 84 | 80 | 1 |
| ARGTsoGround53 | 640 | 6.7 | 5 | 64 | 101 | 1 |
| ARGTsoGround66 | 637 | 3.2 | 4 | 48 | 57 | 1 |
| ARGTsoGround56 | 619 | 3.1 | 4 | 48 | 63 | 1 |
| ARGTsoGround81 | 542 | 7.3 | 2 | 80 | 2 | 1 |
| ARGTsoGround36 | 538 | 4.8 | 3 | 48 | 48 | 1 |
| ARGTsoGround43 | 449 | 4.0 | 4 | 60 | 109 | 1 |
| ARGTsoGround83 | 380 | 6.5 | 5 | 36 | 80 | 1 |
| ARGTsoGround65 | 351 | 1.6 | 4 | 36 | 51 | 1 |
| ARGTsoGround44 | 347 | 2.7 | 4 | 48 | 39 | 1 |
| ARGTsoGround33 | 325 | 7.6 | 5 | 36 | 87 | 1 |
| ARGTsoGround93 | 283 | 1.5 | 3 | 36 | 86 | 1 |
| ARGTsoGround45 | 242 | 2.9 | 3 | 36 | 76 | 1 |
| ARGTsoGround88 | 204 | 8.9 | 3 | 48 | 76 | 1 |
| ARGTsoGround55 | 200 | 0.9 | 1 | 12 | 1 | 1 |
| ARGTsoGround82 | 187 | 12.6 | 2 | 8 |  | 1 |
| ARGTsoGround27 | 149 | 2.1 | 3 | 36 | 65 | 1 |
| ARGTsoGround98 | 137 | 7.3 | 3 | 24 | 60 | 1 |
| ARGTsoGround34 | 131 | 2.2 | 4 | 24 | 26 | 1 |
| ARGTsoGround71 | 99 | 9.9 | 2 | 8 |  | 1 |
| ARGTsoGround23 | 95 | 5.1 | 4 | 12 | 24 | 1 |
| ARGTsoGround69 | 63 | 4.0 | 3 | 36 |  | 1 |
| ARGTsoGround38 | 35 | 3.2 | 3 | 24 | 24 | 1 |
| ARGTsoGround59 | 33 | 3.3 | 3 | 24 |  | 1 |

## Doors

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoLeaf | 204 | | 1 | 12 | | 29 |
| ARGTsoLeafGreat | 204 | | 1 | 12 | | 2 |
