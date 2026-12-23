# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 556,314 | 700,000 | 1,000,000 |
| Draws | 979 | 2,000 | 2,800 |
| Placed things | 369 | | |
| Models | 136 | | |
| Texture files | 34, 70.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 90 models, 47,389 triangles (0.09 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,400 / 9,007 / 11,290 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 3 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 431 / 470 / 521 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,958 | 2 | 2 | 7 |
| 29,35 | 8,749 | 15 | 15 | 36 |
| 29,36 | 1,158 | 2 | 2 | 5 |
| 30,34 | 47,522 | 68 | 23 | 133 |
| 30,35 | 116,163 | 214 | 65 | 368 |
| 30,36 | 52,511 | 92 | 42 | 226 |
| 31,34 | 43,048 | 87 | 34 | 180 |
| 31,35 | 189,034 | 323 | 100 | 734 |
| 31,36 | 82,547 | 149 | 59 | 309 |
| 32,34 | 3,346 | 8 | 8 | 16 |
| 32,35 | 10,278 | 19 | 19 | 45 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoTreeMindersHall | 11,290 | 7.0 | 11 | 444 | 1282 | 1 |
| ARGTsoQuayHouse | 10,898 | 6.6 | 11 | 396 | 1272 | 1 |
| ARGTsoFruitReturn | 10,586 | 7.9 | 11 | 408 | 1288 | 1 |
| ARGTsoMarketHomes | 10,562 | 6.9 | 11 | 312 | 1228 | 1 |
| ARGTsoLowerMarket | 10,558 | 5.9 | 11 | 492 | 1043 | 1 |
| ARGTsoCarversHomes | 10,214 | 6.8 | 9 | 348 | 1158 | 1 |
| ARGTsoMasonWest | 9,899 | 7.0 | 11 | 384 | 1289 | 1 |
| ARGTsoDreamLodgings | 9,822 | 7.7 | 11 | 336 | 1048 | 1 |
| ARGTsoQuarryHouse | 9,797 | 8.3 | 11 | 360 | 937 | 1 |
| ARGTsoXanmeerNW | 9,742 | 4.5 | 10 | 264 | 1287 | 1 |
| ARGTsoQuarryBunks | 9,606 | 5.7 | 10 | 384 | 1492 | 1 |
| ARGTsoSapSeller | 9,404 | 8.0 | 11 | 336 | 968 | 1 |
| ARGTsoHuntersHouse | 9,323 | 6.8 | 11 | 360 | 1101 | 1 |
| ARGTsoXanmeerSW | 9,204 | 4.3 | 10 | 408 | 1217 | 1 |
| ARGTsoForge | 8,810 | 6.1 | 10 | 408 | 1043 | 1 |
| ARGTsoElderEast | 8,446 | 7.2 | 11 | 348 | 968 | 1 |
| ARGTsoApothecaryStores | 8,114 | 8.2 | 11 | 336 | 828 | 1 |
| ARGTsoHighWatch | 7,792 | 5.7 | 10 | 288 | 1184 | 1 |
| ARGTsoGamMeeshHouse | 7,684 | 7.0 | 10 | 360 | 826 | 1 |
| ARGTsoCookRow | 7,449 | 6.8 | 10 | 300 | 985 | 1 |
| ARGTsoCaravanHouse | 7,395 | 6.4 | 10 | 300 | 857 | 1 |
| ARGTsoWheelwright | 7,270 | 7.9 | 11 | 312 | 660 | 1 |
| ARGTsoElderWest | 7,104 | 7.0 | 11 | 264 | 946 | 1 |
| ARGTsoCarversYard | 6,953 | 6.1 | 10 | 336 | 837 | 1 |
| ARGTsoRaftStore | 6,898 | 6.6 | 10 | 324 | 1008 | 1 |
| ARGTsoXanmeerSE | 6,888 | 3.2 | 10 | 288 | 1077 | 1 |
| ARGTsoXanmeerNE | 6,836 | 3.2 | 10 | 156 | 1056 | 1 |
| ARGTsoListeningRoom | 6,314 | 7.8 | 11 | 228 | 799 | 1 |
| ARGTsoSmokeHouse | 5,962 | 7.1 | 10 | 216 | 704 | 1 |
| ARGTsoCartStore | 5,900 | 7.8 | 11 | 264 | 610 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoMasonEast | 5,373 | 6.1 | 8 | 216 | 721 | 1 |
| ARGTsoLowWatch | 4,181 | 5.6 | 7 | 180 | 551 | 1 |
| ARGTsoYardClothRack | 3,780 | | 3 | 36 | | 1 |
| ARGTsoYardDryingRack | 3,780 | | 3 | 36 | | 5 |
| ARGTsoYardCanopy | 3,544 | | 3 | 48 | | 1 |
| ARGTsoYardCanopyOchre | 3,544 | | 3 | 48 | | 1 |
| ARGTsoMudRing | 3,122 | 12.6 | 2 | 356 | 262 | 1 |
| ARGTsoYardBankerCap | 2,448 | | 2 | 24 | | 1 |
| ARGTsoYardScaffold | 2,330 | | 2 | 48 | | 1 |
| ARGTsoYardBanker | 2,240 | | 3 | 24 | | 1 |
| ARGTsoRaft | 2,202 | 15.2 | 1 | 12 | 88 | 1 |
| ARGTsoYardHandCart | 1,796 | | 1 | 36 | | 2 |
| ARGTsoYardCookStone | 1,732 | | 2 | 60 | | 1 |
| ARGTsoRockFaceA | 1,700 | 11.0 | 1 | 216 | 272 | 6 |
| ARGTsoYardRolledMats | 1,680 | | 1 | 12 | | 4 |
| ARGTsoYardReedSheaves | 1,584 | | 1 | 12 | | 3 |
| ARGTsoYardSlabRack | 1,492 | | 3 | 12 | | 3 |
| ARGTsoYardLoadedSledge | 1,458 | | 2 | 24 | | 1 |
| ARGTsoRockQuarryA | 1,400 | 15.1 | 1 | 106 |  | 1 |
| ARGTsoYardTradeTable | 1,348 | | 2 | 12 | | 6 |
| ARGTsoHistRing | 1,334 | 3.9 | 3 | 348 | 336 | 1 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 6 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 3 |
| ARGTsoYardWashStone | 1,276 | | 2 | 12 | | 3 |
| ARGTsoGateThorn | 1,108 | 4.9 | 3 | 36 | 40 | 1 |
| ARGTsoLinkWaterStair | 1,094 | 4.9 | 5 | 72 |  | 1 |
| ARGTsoGateTselan | 1,080 | 5.0 | 3 | 36 | 40 | 1 |
| ARGTsoCarversStone | 1,026 | 9.0 | 2 | 96 | 346 | 1 |
| ARGTsoYardOffcuts | 1,026 | | 1 | 12 | | 3 |
| ARGTsoYardBlockPile | 1,024 | | 2 | 36 | | 2 |
| ARGTsoYardStoneSeat | 1,024 | | 3 | 12 | | 11 |
| ARGTsoYardStoneSeatOchre | 1,024 | | 3 | 12 | | 4 |
| ARGTsoYardStoneSeatRed | 1,024 | | 3 | 12 | | 4 |
| ARGTsoYardOfferingStone | 1,022 | | 2 | 24 | | 3 |
| ARGTsoYardSledge | 928 | | 1 | 12 | | 2 |
| ARGTsoRockLedgeA | 900 | 17.4 | 1 | 112 |  | 10 |
| ARGTsoLinkMasonsLane | 850 | 5.6 | 5 | 72 |  | 1 |
| ARGTsoYardLowStoneTable | 848 | | 1 | 12 | | 4 |
| ARGTsoYardTimberStack | 820 | | 2 | 24 | | 2 |
| ARGTsoYardHerbTrough | 802 | | 3 | 12 | | 11 |
| ARGTsoYardJarLedge | 584 | | 1 | 12 | | 5 |
| ARGTsoRockSplitA | 556 | 16.3 | 1 | 110 |  | 25 |
| ARGTsoRockBoulderB | 479 | 25.1 | 1 | 112 |  | 19 |
| ARGTsoRockBoulderC | 479 | 19.9 | 1 | 106 |  | 16 |
| ARGTsoYardGreatBlock | 478 | | 2 | 12 | | 2 |
| ARGTsoSisterRing | 434 | 6.1 | 2 | 168 |  | 1 |
| ARGTsoRockBoulderA | 380 | 21.1 | 1 | 56 |  | 26 |
| ARGTsoYardGoodsStepsOchre | 322 | | 3 | 36 | | 1 |
| ARGTsoRockCobbleA | 258 | 43.0 | 1 | 166 |  | 42 |

## Streets, by quarter cell

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoGround84 | 4,830 | 12.0 | 9 | 204 | 479 | 1 |
| ARGTsoGround75 | 3,538 | 12.0 | 7 | 228 | 271 | 1 |
| ARGTsoGround73 | 3,147 | 10.6 | 7 | 204 | 423 | 1 |
| ARGTsoGround47 | 3,116 | 5.9 | 7 | 276 | 740 | 1 |
| ARGTsoGround86 | 2,849 | 6.2 | 6 | 712 | 904 | 1 |
| ARGTsoGround96 | 2,797 | 7.3 | 6 | 228 | 203 | 1 |
| ARGTsoGround94 | 2,777 | 6.9 | 7 | 300 | 599 | 1 |
| ARGTsoGround57 | 2,745 | 13.2 | 6 | 156 | 237 | 1 |
| ARGTsoGround95 | 2,587 | 6.6 | 6 | 180 | 249 | 1 |
| ARGTsoGround37 | 2,359 | 5.5 | 6 | 204 | 681 | 1 |
| ARGTsoGround78 | 2,330 | 7.2 | 8 | 216 | 460 | 1 |
| ARGTsoGround87 | 2,193 | 5.9 | 6 | 504 | 658 | 1 |
| ARGTsoGround85 | 2,072 | 4.8 | 7 | 368 | 603 | 1 |
| ARGTsoGround48 | 1,950 | 5.4 | 5 | 280 | 619 | 1 |
| ARGTsoGround97 | 1,888 | 5.0 | 9 | 240 | 447 | 1 |
| ARGTsoGround77 | 1,611 | 4.9 | 5 | 216 | 484 | 1 |
| ARGTsoGround67 | 1,605 | 10.3 | 7 | 108 | 148 | 1 |
| ARGTsoGround63 | 1,537 | 7.3 | 7 | 144 | 277 | 1 |
| ARGTsoGround24 | 1,400 | 3.9 | 5 | 48 | 362 | 1 |
| ARGTsoGround74 | 1,310 | 13.8 | 4 | 60 | 3 | 1 |
| ARGTsoGround49 | 1,280 | 7.0 | 5 | 188 | 194 | 1 |
| ARGTsoGround25 | 1,002 | 3.0 | 4 | 36 | 244 | 1 |
| ARGTsoGround64 | 942 | 9.0 | 5 | 216 | 278 | 1 |
| ARGTsoGround58 | 925 | 5.1 | 5 | 84 | 218 | 1 |
| ARGTsoGround68 | 831 | 5.0 | 4 | 156 | 287 | 1 |
| ARGTsoGround72 | 748 | 7.2 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 732 | 7.7 | 2 | 96 | 4 | 1 |
| ARGTsoGround46 | 717 | 4.0 | 5 | 84 | 188 | 1 |
| ARGTsoGround26 | 683 | 3.4 | 4 | 36 | 60 | 1 |
| ARGTsoGround54 | 599 | 8.6 | 3 | 84 | 80 | 1 |
| ARGTsoGround76 | 580 | 5.3 | 5 | 156 | 158 | 1 |
| ARGTsoGround53 | 580 | 5.4 | 4 | 64 | 101 | 1 |
| ARGTsoGround81 | 542 | 7.3 | 2 | 80 | 2 | 1 |
| ARGTsoGround66 | 455 | 2.3 | 3 | 48 | 57 | 1 |
| ARGTsoGround56 | 454 | 2.1 | 3 | 48 | 63 | 1 |
| ARGTsoGround36 | 439 | 4.4 | 2 | 48 | 48 | 1 |
| ARGTsoGround43 | 429 | 4.3 | 3 | 60 | 109 | 1 |
| ARGTsoGround83 | 360 | 6.2 | 5 | 36 | 80 | 1 |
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
