# wild-deep: what stops a player, and what hangs off its wall

36 findings, 1 January 2027, on the export made at `a33cfdf13`. They come from `python kits/core/lite/layout.py show-wild-deep`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| stacks-by-the-fall | (337.8, -1.1, 12.1) | The ladder of ARGWilStackLadders from (337.8, -1.4, 8.9) to (337.8, -0.8, 13.6) cannot be climbed: ARGWilWalkTop stands in front of its rungs from 12.1 m up | Keep 0.7 m clear before the rungs from foot to head, and open the hatch 0.8 by 0.9 m |
| rock-of-wings | (-6.1, 309.7, 9.2) | The ladder of ARGWilRopeLadder from (-6.1, 309.7, 9.3) to (-6.2, 309.6, 14.0) has no floor to stand on at its foot | End it at a floor: its poles stand a pace over the edge, its foot on the ground |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| stacks-by-the-fall | (340.1, -2.5, 1.5) | 19.0 m2 of floor about (326.6, 0.0, 3.5) cannot be reached: ARGWilWalkRight leaves a way 0.4 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| EarCave | (14.1, 3.6, -1.3) | 34.8 m2 of floor at (14.1, 3.6, -1.3) are seen and only a drop of 1.9 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| NestShaft | (7.3, 4.2, 10.1) | 16.0 m2 of floor at (7.3, 4.1, 10.1) are seen and only a drop of 3.4 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| NestShaft | (4.9, 1.6, 0.1) | 3.9 m2 of floor about (7.3, -0.1, 0.1) cannot be reached: ARGWilShaftRockA0 leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| StormPool | (9.1, 9.3, 0.4) | 15.0 m2 of floor about (14.5, 4.6, 0.5) cannot be reached: ARGWilStormRockB1 hangs 1.05 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| StormPool | (-8.2, 11.4, 0.4) | 11.8 m2 of floor about (-6.6, 17.5, 0.4) cannot be reached: ARGWilStormRockA1 hangs 1.65 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| StormPool | (3.7, 11.1, 0.4) | 3.8 m2 of floor about (3.9, 11.5, 0.6) cannot be reached: ARGWilStormRockA1 hangs 1.25 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| UnderJungle | (27.0, 8.6, 5.5) | 14.3 m2 of floor at (27.0, 8.6, 5.5) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| UnderJungle | (9.2, 9.5, 2.9) | 3.5 m2 of floor at (9.2, 9.5, 2.9) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| great-wheel | (-20.5, -16.9, 1.6) | 1 part of ARGWilTrunkHide touch nothing, the largest 3.95 m long and 0.37 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| great-wheel | (8.9, -10.6, 0.3) | 13 parts of ARGWilSlagHeap touch nothing, the largest 0.76 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| great-wheel | (27.3, 5.1, 1.7) | 20 parts of ARGWilYardStones touch nothing, the largest 0.68 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| great-wheel | (1.0, -19.1, 0.3) | 2 parts of ARGWilGlassHeap touch nothing, the largest 0.24 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| stacks-by-the-fall | (326.6, -6.0, 16.1) | 1 part of ARGWilSternRigging touch nothing, the largest 3.27 m long and 0.24 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| stacks-by-the-fall | (340.9, -3.4, 5.1) | 1 part of ARGWilSprayWeed touch nothing, the largest 2.83 m long and 0.28 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| stacks-by-the-fall | (307.3, -8.7, 1.3) | 24 parts of ARGWilShoreStones touch nothing, the largest 0.88 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| rock-of-wings | (4.2, 316.8, 2.0) | 4 parts of ARGWilFeatherPole touch nothing, the largest 0.91 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| rock-of-wings | (29.1, 335.3, 3.9) | 14 parts of ARGWilCliffStones touch nothing, the largest 0.47 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| wood-under-the-ground | (290.4, 324.0, -0.9) | 1 part of ARGWilDellRockA1 touch nothing, the largest 2.39 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| wood-under-the-ground | (317.6, 301.6, -0.0) | 9 parts of ARGWilDellStones touch nothing, the largest 0.90 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ClamHouse | (-2.7, -3.0, 1.5) | 2 parts of ARGWilClamHouseFrame touch nothing, the largest 1.45 m long and 0.24 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| EarCave | (1.1, -5.0, 1.4) | 4 parts of ARGWilEarStones touch nothing, the largest 0.48 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| FireGalleries | (29.8, 15.4, -3.1) | 6 parts of ARGWilFireStones touch nothing, the largest 0.62 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| GalleryHall | (9.4, 2.5, 1.7) | 2 parts of ARGWilHallCoils touch nothing, the largest 0.87 m long and 0.24 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| GalleryHall | (5.1, 2.6, 1.8) | 3 parts of ARGWilMineIrons touch nothing, the largest 0.51 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| GlassHome | (-1.4, -2.4, 1.6) | 3 parts of ARGWilKnapperFittings touch nothing, the largest 1.39 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| LimeGallery | (13.2, -30.4, 2.9) | 6 parts of ARGWilLimePebbles touch nothing, the largest 0.32 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| NestShaft | (2.2, -1.5, 0.0) | 6 parts of ARGWilShaftStones touch nothing, the largest 0.45 m long and 0.19 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| RoostHouse | (-0.6, 3.4, 0.4) | 1 part of ARGWilRoostSill touch nothing, the largest 1.05 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| SternCabin | (1.9, -3.5, 1.8) | 1 part of ARGWilCabinHangings touch nothing, the largest 0.93 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| StormPool | (24.6, -9.6, 3.5) | 1 part of ARGWilStormRockB0 touch nothing, the largest 2.24 m long and more than 0.8 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| StormPool | (-13.3, -4.9, 0.8) | 2 parts of ARGWilStormStones touch nothing, the largest 0.43 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| UnderJungle | (7.0, -12.1, 3.1) | 5 parts of ARGWilJungleStones touch nothing, the largest 0.29 m long and 0.23 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| UnderJungle | (17.3, -5.4, 1.2) | 1 part of ARGWilGlowCaps1 touch nothing, the largest 0.26 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
