# stilt-reed: what stops a player, and what hangs off its wall

62 findings, 1 January 2027, on the export made at `64825b25a`. They come from `python kits/core/lite/layout.py show-stilt-reed`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: BurntRoom, PostHouse, RoofHouse, SkullRoom, Vault.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| weir-house | (1.8, 0.2, 4.6) | The way in by weir/post is not clear: ARGSrdPostHouse hangs 1.78 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| two-harbours | (186.0, 199.7, 1.2) | The way in by harbour/vault is not clear: ARGSrdY_BarrelQ leaves a way 0.2 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| ClayCellar | (0.0, -2.7, -0.0) | The way in by ClayCellar/1 is not clear: ARGSrdInCellar hangs 1.75 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| weir-house | (5.2, 1.4, 0.1) | The ladder of ARGSrdMaze7 from (5.1, 1.4, 0.0) to (5.2, 1.4, 1.2) cannot be climbed: ARGSrdMazeWay7 stands in front of its rungs from 0.1 m up | Keep 0.7 m clear before the rungs from foot to head, and open the hatch 0.8 by 0.9 m |
| weir-house | (-7.2, -7.8, 1.2) | A flight of ARGSrdStair12, 4 steps from (-7.1, -7.8, 1.2) to (-7.1, -7.1, 2.0): nobody gets to either end of it | Join its foot to the floor below and its head to the floor above, or take it away |
| bone-post | (179.5, 0.3, 5.5) | A flight of ARGSrdMastStair, 17 steps from (179.8, 0.3, 1.7) to (179.6, 0.4, 5.5): ARGSrdMastRing leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it: `rooms.stairs` finds a place for a flight with its well, headroom and landings |
| drowned-steps | (0.9, 217.6, 8.2) | A flight of ARGSrdY_StairHigh, 9 steps from (-1.0, 217.6, 6.2) to (0.9, 217.6, 8.2): beyond its head there is no floor and no door | End it on a floor or at a door, or take it away |
| drowned-steps | (-1.1, 217.6, 6.2) | A flight of ARGSrdY_StairHigh, 9 steps from (-1.0, 217.6, 6.2) to (0.9, 217.6, 8.2): beyond its foot there is no floor and no door | End it on a floor or at a door, or take it away |
| two-harbours | (173.5, 198.8, 4.2) | A flight of ARGSrdStairRoof, 13 steps from (170.5, 198.8, 1.2) to (173.5, 198.8, 4.2): beyond its head there is no floor and no door | End it on a floor or at a door, or take it away |
| burnt-gallery | (407.6, -2.0, 8.3) | The ladder of ARGSrdY_LadB from (407.6, -2.2, 6.4) to (407.6, -1.8, 9.5) cannot be climbed: ARGSrdGal3 stands in front of its rungs from 8.3 m up | Keep 0.7 m clear before the rungs from foot to head, and open the hatch 0.8 by 0.9 m |
| burnt-gallery | (407.9, -2.1, 3.8) | The ladder of ARGSrdY_LadA from (407.9, -2.1, 3.8) to (407.9, -1.8, 6.1) has no floor to stand on at its foot | End it at a floor: its poles stand a pace over the edge, its foot on the ground |
| RoseHouse | (1.0, 1.1, 1.2) | A flight of ARGSrdStairRose, 11 steps from (1.5, 0.2, 0.0) to (1.4, 2.2, 2.4): ARGSrdInRose hangs 1.26 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m: `rooms.stairs` finds a place for a flight with its well, headroom and landings |
| WeirHouse | (-2.5, 1.7, -1.9) | A flight of ARGSrdStairPool, 8 steps from (-2.5, 1.7, -1.9) to (-2.2, 0.1, -0.2): beyond its foot there is no floor and no door | End it on a floor or at a door, or take it away |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| weir-house | (9.6, -3.9, 2.2) | 16.6 m2 of floor about (11.8, -1.5, 2.2) cannot be reached: ARGSrdMendRoof hangs 1.80 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| weir-house | (1.4, 0.1, 4.6) | 3.0 m2 of floor about (3.9, 1.9, 4.6) cannot be reached: ARGSrdPostHouse hangs 1.80 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| bone-post | (224.5, -17.4, 0.5) | 19.2 m2 of floor about (224.0, -12.0, 0.5) cannot be reached: ARGSrdSkull hangs 1.05 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| drowned-steps | (13.7, 205.0, -1.9) | 94.5 m2 of floor about (12.2, 208.4, -3.2) cannot be reached: ARGSrdVillaDry leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| drowned-steps | (-3.4, 201.8, -0.6) | 55.4 m2 of floor about (0.0, 199.9, -0.6) cannot be reached: ARGSrdVilla leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| two-harbours | (189.6, 200.9, -2.4) | 147.2 m2 of floor about (185.8, 202.9, -1.1) cannot be reached: ARGSrdBayW1 leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| WeirHouse | (0.1, -0.0, -3.7) | 67.1 m2 of floor at (0.1, -0.0, -3.7) are seen and only a drop of 2.2 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| weir-house | (-6.2, -10.6, 1.5) | 1 part of ARGSrdY_PileTie1 touch nothing, the largest 0.76 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| bone-post | (224.3, 11.5, 3.8) | 1 part of ARGSrdTail1 touch nothing, the largest 3.22 m long and 0.51 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| bone-post | (224.6, 14.0, 1.7) | 1 part of ARGSrdTail2 touch nothing, the largest 3.05 m long and 0.60 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (13.6, 201.2, 2.3) | 1 part of ARGSrdY_Wash2 touch nothing, the largest 3.87 m long and more than 0.8 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (-10.6, 198.6, 6.1) | 1 part of ARGSrdY_NetRose touch nothing, the largest 3.51 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (-2.6, 190.8, 4.8) | 1 part of ARGSrdY_Wash1 touch nothing, the largest 2.68 m long and 0.24 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (10.2, 204.7, 4.5) | 1 part of ARGSrdVillaDry touch nothing, the largest 2.17 m long and 0.77 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (10.2, 204.5, 3.3) | 1 part of ARGSrdFence touch nothing, the largest 1.94 m long and 0.22 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (9.6, 210.3, 1.5) | 1 part of ARGSrdTableHatch touch nothing, the largest 1.15 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (-7.5, 204.0, 0.7) | 12 parts of ARGSrdY_SunkRoof touch nothing, the largest 0.72 m long and 0.28 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-steps | (-4.4, 217.1, 8.1) | 2 parts of ARGSrdY_LoftNet touch nothing, the largest 0.69 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| two-harbours | (221.0, 205.2, 1.3) | 1 part of ARGSrdTableShip touch nothing, the largest 1.26 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| two-harbours | (194.2, 199.4, 0.7) | 5 parts of ARGSrdY_Weed0 touch nothing, the largest 1.08 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| two-harbours | (180.2, 199.0, 3.9) | 2 parts of ARGSrdY_Weed1 touch nothing, the largest 0.51 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (407.9, -1.9, 5.2) | 1 part of ARGSrdY_LadA touch nothing, the largest 3.53 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (409.6, -9.0, 6.5) | 1 part of ARGSrdBasket touch nothing, the largest 3.33 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (404.6, -0.6, 2.8) | 1 part of ARGSrdY_Street1 touch nothing, the largest 1.91 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (407.2, -0.6, 5.4) | 2 parts of ARGSrdY_Street2 touch nothing, the largest 1.80 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (402.9, 0.3, 7.9) | 2 parts of ARGSrdY_LampTop touch nothing, the largest 1.31 m long and 0.31 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (406.0, 0.1, 11.2) | 1 part of ARGSrdY_WatchLamp touch nothing, the largest 1.31 m long and 0.40 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gallery | (405.1, 1.1, 2.3) | 1 part of ARGSrdY_StreetCoil touch nothing, the largest 0.65 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (0.6, 1.3, 1.8) | 1 part of ARGSrdDHullHouseWash touch nothing, the largest 1.71 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (-0.6, -0.1, 0.3) | 1 part of ARGSrdTableShip touch nothing, the largest 1.22 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (4.7, -0.0, 1.3) | 1 part of ARGSrdDHullHousePort touch nothing, the largest 1.08 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (-2.1, -1.4, 1.9) | 1 part of ARGSrdDHullHouseBoat touch nothing, the largest 0.98 m long and 0.35 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (1.3, 0.8, 2.4) | 1 part of ARGSrdDHullHouseNetA touch nothing, the largest 0.54 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullHouse | (0.6, -1.9, 1.4) | 2 parts of ARGSrdDHullHouseHanks touch nothing, the largest 0.53 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (0.2, 1.0, 3.0) | 1 part of ARGSrdDHutHighFeather0 touch nothing, the largest 1.56 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (1.7, 1.5, 1.8) | 1 part of ARGSrdDHutHighBags4 touch nothing, the largest 1.03 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (-1.1, 2.1, 1.7) | 1 part of ARGSrdDHutHighShield2 touch nothing, the largest 0.85 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (-2.0, 1.3, 1.0) | 1 part of ARGSrdDHutHighMend1 touch nothing, the largest 0.53 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (2.1, -1.3, 1.2) | 1 part of ARGSrdDHutHighMend4 touch nothing, the largest 0.53 m long and 0.19 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutHigh | (2.1, 1.3, 1.0) | 1 part of ARGSrdDHutHighMend0 touch nothing, the largest 0.52 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (0.2, 1.0, 3.0) | 1 part of ARGSrdDHutLowFeather0 touch nothing, the largest 1.56 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (1.2, 2.0, 1.6) | 1 part of ARGSrdDHutLowMask touch nothing, the largest 0.92 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (1.6, 1.8, 1.5) | 1 part of ARGSrdDHutLowCordsA touch nothing, the largest 0.63 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (-2.2, -0.7, 1.6) | 1 part of ARGSrdDHutLowMask2 touch nothing, the largest 0.56 m long and 0.17 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (0.8, 2.2, 1.6) | 1 part of ARGSrdDHutLowCordsB touch nothing, the largest 0.56 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HutLow | (2.0, -1.3, 1.2) | 1 part of ARGSrdDHutLowMend2 touch nothing, the largest 0.53 m long and 0.19 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| StiltHall | (3.2, -1.2, -2.2) | 1 part of ARGSrdDStiltHallWetGaffs touch nothing, the largest 2.05 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| StiltHall | (1.3, 0.3, 2.6) | 1 part of ARGSrdDStiltHallGlobe3 touch nothing, the largest 0.67 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| WeirHouse | (-2.8, 2.2, -0.8) | 1 part of ARGSrdDWeirHousePoolCoil touch nothing, the largest 0.62 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
