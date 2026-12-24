# What Tsonac's exterior costs

Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.

## The whole city

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles | 646,541 | 700,000 | 1,000,000 |
| Draws | 1011 | 2,000 | 2,800 |
| Placed things | 371 | | |
| Models | 136 | | |
| Texture files | 34, 70.0 MB | 90, 340 MB | |
| Lights that cast | 28 of 129 fittings, none with shadow | 24 to 29 | |
| Lights reaching one lamp | 1 | 6 | 6 |
| Far cuts | 91 models, 48,221 triangles (0.07 of full) | 0.14 | |

The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.

## Models

| | Tsonac | Aim | Never over |
|---|---|---|---|
| Triangles a model: middle / nine in ten under / most | 1,528 / 10,990 / 13,336 | 5,000 to 15,000 a building | 40,000 |
| Shapes: middle / most | 4 / 11 | 9 a building | 15 |
| Texture pixels a metre: one in ten under / middle / nine in ten | 443 / 474 / 523 | 450 to 650 | 950 |
| Collision triangles a model: middle / most | 96 / 712 | 400 | 1,500 |

## Each cell

| Cell | Triangles | Draws | Placed | Collision solids |
|---|---|---|---|---|
| 29,34 | 1,700 | 1 | 1 | 4 |
| 29,35 | 8,999 | 16 | 16 | 37 |
| 29,36 | 479 | 1 | 1 | 2 |
| 30,34 | 51,408 | 74 | 25 | 138 |
| 30,35 | 141,928 | 231 | 66 | 371 |
| 30,36 | 58,898 | 93 | 42 | 227 |
| 31,34 | 52,846 | 91 | 36 | 181 |
| 31,35 | 220,924 | 328 | 100 | 736 |
| 31,36 | 96,013 | 149 | 57 | 302 |
| 32,34 | 3,383 | 9 | 9 | 20 |
| 32,35 | 9,963 | 18 | 18 | 38 |

## Each building and landmark

| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |
|---|---|---|---|---|---|---|
| ARGTsoTreeMindersHall | 13,336 | 8.6 | 11 | 432 | 1366 | 1 |
| ARGTsoMarketHomes | 13,110 | 8.9 | 11 | 324 | 1286 | 1 |
| ARGTsoQuarryHouse | 13,071 | 11.9 | 11 | 360 | 979 | 1 |
| ARGTsoSapSeller | 12,698 | 11.4 | 11 | 336 | 968 | 1 |
| ARGTsoQuayHouse | 12,630 | 7.9 | 11 | 396 | 1272 | 1 |
| ARGTsoLowerMarket | 12,602 | 7.4 | 11 | 492 | 1043 | 1 |
| ARGTsoElderEast | 12,502 | 10.8 | 11 | 348 | 876 | 1 |
| ARGTsoMasonWest | 11,583 | 8.5 | 11 | 372 | 1289 | 1 |
| ARGTsoForge | 11,464 | 8.3 | 10 | 420 | 1043 | 1 |
| ARGTsoFruitReturn | 11,386 | 9.0 | 11 | 408 | 1288 | 1 |
| ARGTsoApothecaryStores | 11,318 | 11.9 | 11 | 336 | 878 | 1 |
| ARGTsoHuntersHouse | 11,253 | 8.5 | 11 | 348 | 1059 | 1 |
| ARGTsoDreamLodgings | 11,166 | 9.7 | 11 | 336 | 1048 | 1 |
| ARGTsoCarversHomes | 11,126 | 7.9 | 9 | 324 | 1200 | 1 |
| ARGTsoXanmeerNW | 10,855 | 5.2 | 10 | 264 | 1269 | 1 |
| ARGTsoQuarryBunks | 10,796 | 6.6 | 10 | 384 | 1492 | 1 |
| ARGTsoCaravanHouse | 10,365 | 9.1 | 10 | 300 | 857 | 1 |
| ARGTsoCarversYard | 10,347 | 9.3 | 10 | 336 | 837 | 1 |
| ARGTsoElderWest | 9,866 | 10.1 | 11 | 264 | 946 | 1 |
| ARGTsoXanmeerSW | 9,711 | 4.6 | 10 | 408 | 1199 | 1 |
| ARGTsoGamMeeshHouse | 9,612 | 9.2 | 10 | 360 | 826 | 1 |
| ARGTsoHighWatch | 9,254 | 6.8 | 10 | 300 | 1184 | 1 |
| ARGTsoCookRow | 9,073 | 8.5 | 10 | 300 | 985 | 1 |
| ARGTsoXanmeerSE | 9,062 | 4.1 | 10 | 288 | 1673 | 1 |
| ARGTsoXanmeerNE | 9,022 | 4.2 | 10 | 156 | 1652 | 1 |
| ARGTsoMasonEast | 8,715 | 9.8 | 8 | 228 | 721 | 1 |
| ARGTsoListeningRoom | 8,708 | 10.8 | 11 | 228 | 799 | 1 |
| ARGTsoRaftStore | 8,528 | 8.4 | 10 | 324 | 1008 | 1 |
| ARGTsoSmokeHouse | 8,432 | 10.6 | 10 | 216 | 738 | 1 |
| ARGTsoWheelwright | 7,994 | 9.6 | 11 | 312 | 702 | 1 |
| ARGTsoCartStore | 7,668 | 10.7 | 11 | 264 | 602 | 1 |
| ARGTsoCrane | 5,612 | 44.9 | 3 | 12 | 104 | 1 |
| ARGTsoLowWatch | 4,637 | 6.4 | 7 | 180 | 551 | 1 |
| ARGTsoMudRing | 3,122 | 12.6 | 2 | 356 | 262 | 1 |
| ARGTsoYardCanopy | 3,072 | | 3 | 48 | | 1 |
| ARGTsoYardCanopyOchre | 3,072 | | 3 | 48 | | 1 |
| ARGTsoYardClothRack | 2,724 | | 3 | 36 | | 2 |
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
| ARGTsoGateTselan | 1,308 | 7.2 | 3 | 36 | 40 | 1 |
| ARGTsoRockCragA | 1,300 | 11.5 | 1 | 162 |  | 4 |
| ARGTsoRockCragB | 1,300 | 13.1 | 1 | 168 | 208 | 5 |
| ARGTsoYardLoadedSledge | 1,202 | | 2 | 24 | | 1 |
| ARGTsoYardReedSheaves | 1,200 | | 1 | 12 | | 3 |
| ARGTsoLinkWaterStair | 1,094 | 4.9 | 5 | 72 |  | 1 |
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
| ARGTsoYardHerbTrough | 836 | | 3 | 12 | | 12 |
| ARGTsoYardTimberStack | 772 | | 2 | 24 | | 2 |
| ARGTsoYardSledge | 736 | | 1 | 12 | | 2 |
| ARGTsoYardGoodsStepsOchre | 634 | | 3 | 36 | | 1 |
| ARGTsoGateThorn | 588 | 3.5 | 2 | 36 | 40 | 1 |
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
| ARGTsoGround84 | 9,113 | 23.6 | 9 | 204 | 461 | 1 |
| ARGTsoGround75 | 6,806 | 21.4 | 8 | 228 | 253 | 1 |
| ARGTsoGround73 | 5,411 | 17.8 | 8 | 204 | 391 | 1 |
| ARGTsoGround57 | 5,155 | 21.8 | 7 | 156 | 237 | 1 |
| ARGTsoGround97 | 4,391 | 10.4 | 9 | 240 | 393 | 1 |
| ARGTsoGround67 | 4,222 | 22.0 | 8 | 108 | 148 | 1 |
| ARGTsoGround86 | 4,072 | 9.0 | 6 | 712 | 778 | 1 |
| ARGTsoGround37 | 3,654 | 8.9 | 6 | 204 | 663 | 1 |
| ARGTsoGround47 | 3,419 | 6.8 | 7 | 276 | 668 | 1 |
| ARGTsoGround78 | 3,067 | 10.1 | 8 | 216 | 406 | 1 |
| ARGTsoGround83 | 3,002 | 23.1 | 6 | 36 | 80 | 1 |
| ARGTsoGround85 | 2,939 | 6.8 | 7 | 368 | 531 | 1 |
| ARGTsoGround87 | 2,933 | 7.8 | 7 | 504 | 640 | 1 |
| ARGTsoGround96 | 2,758 | 7.5 | 5 | 228 | 167 | 1 |
| ARGTsoGround94 | 2,602 | 6.7 | 6 | 300 | 473 | 1 |
| ARGTsoGround77 | 2,600 | 7.7 | 5 | 216 | 466 | 1 |
| ARGTsoGround95 | 2,596 | 6.6 | 5 | 180 | 217 | 1 |
| ARGTsoGround74 | 2,402 | 19.5 | 5 | 60 | 3 | 1 |
| ARGTsoGround63 | 2,400 | 11.5 | 8 | 144 | 259 | 1 |
| ARGTsoGround58 | 2,014 | 10.5 | 5 | 84 | 200 | 1 |
| ARGTsoGround48 | 1,936 | 5.3 | 6 | 280 | 475 | 1 |
| ARGTsoGround64 | 1,592 | 10.2 | 6 | 216 | 278 | 1 |
| ARGTsoGround68 | 1,565 | 8.6 | 6 | 156 | 269 | 1 |
| ARGTsoGround27 | 1,357 | 13.0 | 5 | 36 | 65 | 1 |
| ARGTsoGround49 | 1,280 | 7.0 | 5 | 188 | 162 | 1 |
| ARGTsoGround24 | 1,179 | 3.7 | 5 | 48 | 344 | 1 |
| ARGTsoGround76 | 1,093 | 8.7 | 6 | 156 | 158 | 1 |
| ARGTsoGround36 | 1,082 | 9.8 | 3 | 48 | 48 | 1 |
| ARGTsoGround54 | 1,063 | 9.0 | 4 | 84 | 80 | 1 |
| ARGTsoGround25 | 964 | 3.0 | 4 | 36 | 244 | 1 |
| ARGTsoGround26 | 902 | 4.4 | 5 | 36 | 60 | 1 |
| ARGTsoGround46 | 837 | 4.2 | 6 | 84 | 188 | 1 |
| ARGTsoGround72 | 748 | 7.2 | 2 | 104 | 6 | 1 |
| ARGTsoGround39 | 732 | 7.7 | 2 | 96 | 4 | 1 |
| ARGTsoGround53 | 640 | 6.7 | 5 | 64 | 101 | 1 |
| ARGTsoGround66 | 637 | 3.2 | 4 | 48 | 57 | 1 |
| ARGTsoGround56 | 619 | 3.1 | 4 | 48 | 63 | 1 |
| ARGTsoGround81 | 542 | 7.3 | 2 | 80 | 2 | 1 |
| ARGTsoGround43 | 449 | 4.0 | 4 | 60 | 109 | 1 |
| ARGTsoGround65 | 351 | 1.6 | 4 | 36 | 51 | 1 |
| ARGTsoGround44 | 347 | 2.7 | 4 | 48 | 39 | 1 |
| ARGTsoGround33 | 325 | 7.6 | 5 | 36 | 87 | 1 |
| ARGTsoGround93 | 283 | 1.5 | 3 | 36 | 86 | 1 |
| ARGTsoGround45 | 242 | 2.9 | 3 | 36 | 76 | 1 |
| ARGTsoGround88 | 204 | 8.9 | 3 | 48 | 76 | 1 |
| ARGTsoGround55 | 200 | 0.9 | 1 | 12 | 1 | 1 |
| ARGTsoGround82 | 187 | 12.6 | 2 | 8 |  | 1 |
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
