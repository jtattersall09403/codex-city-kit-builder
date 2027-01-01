# root-canopy: what stops a player, and what hangs off its wall

26 findings, 1 January 2027, on models built from the branch at `4c1521d61`, which has no export yet. They come from `python kits/core/lite/layout.py show-root-canopy`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: three-caps, EggGallery, GillHall, SedgeLodge.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| crown-village | (16.2, 1.3, 4.9) | The way in by HungFamily is not clear: ARGRcnVilEastDeck leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| egg-bank | (-14.6, 227.6, 1.1) | The way in by EggGallery is not clear: ARGRcnEggRuns leaves a way 0.1 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| egg-bank | (-7.6, 217.8, 1.7) | A flight of ARGRcnEggArch, 15 steps from (-7.6, 217.8, 1.7) to (-3.0, 218.1, 5.3): the landing at its foot is too small to turn on | A landing is as deep as the flight is wide, 0.9 m at the least |
| fallen-tree | (113.6, -212.5, 5.4) | The ladder of ARGRcnFalLadder from (113.6, -213.1, 1.1) to (113.6, -212.5, 5.4) has no floor to stand on at its head | End it at a floor: its poles stand a pace over the edge, its foot on the ground |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| egg-bank | (13.3, 227.2, 0.6) | 35.5 m2 of floor about (14.5, 229.5, 0.6) cannot be reached: ARGRcnEggWardenLodge leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## Frames off their wall

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| crown-village | (-6.6, -5.4, 0.4) | 1 frame of ARGRcnVilReeds stands off the wall behind: one 0.5 by 1.6 m, along 64 in 100 of its edge, by up to 32 cm | Bend the frame to the wall or cut a flat seat for it: `seat.frame` does either |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| crown-village | (4.9, -3.9, 5.1) | 1 part of ARGRcnVilDeckStrings touch nothing, the largest 0.64 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| tapped-root | (230.7, -1.0, 2.5) | 1 part of ARGRcnRooSapSkins touch nothing, the largest 1.03 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| tapped-root | (223.1, -7.5, 5.0) | 1 part of ARGRcnRooRearing touch nothing, the largest 0.58 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| egg-bank | (-12.2, 215.2, 3.4) | 1 part of ARGRcnEggStakeStrings touch nothing, the largest 1.66 m long and 0.29 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| fallen-tree | (103.9, -206.1, 2.9) | 3 parts of ARGRcnFalLongTrunk touch nothing, the largest 1.95 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| fallen-tree | (125.9, -200.6, 7.5) | 8 parts of ARGRcnFalGreatNest touch nothing, the largest 1.45 m long and 0.19 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| fallen-tree | (119.4, -213.2, 4.2) | 2 parts of ARGRcnFalRootPlate touch nothing, the largest 0.83 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| fallen-tree | (105.4, -214.8, 2.7) | 1 part of ARGRcnHungHackle touch nothing, the largest 0.76 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| fallen-tree | (105.0, -214.9, 2.7) | 4 parts of ARGRcnFalYardLitter touch nothing, the largest 0.71 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HungFamily | (1.5, 1.5, 0.8) | 4 parts of ARGRcnHungFamilyIn touch nothing, the largest 1.66 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HungGuest | (2.1, 0.0, 0.8) | 2 parts of ARGRcnHungGuestIn touch nothing, the largest 1.33 m long and 0.30 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HungGuest | (-2.2, 0.6, 2.3) | 1 part of ARGRcnHungHackle touch nothing, the largest 0.77 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MinderLodge | (2.2, 0.0, 0.8) | 2 parts of ARGRcnMinderLodgeIn touch nothing, the largest 1.60 m long and 0.36 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MinderLodge | (-2.6, -0.7, 2.1) | 1 part of ARGRcnHungFrond touch nothing, the largest 0.82 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MinderLodge | (1.5, 2.1, 2.2) | 1 part of ARGRcnHungHackle touch nothing, the largest 0.77 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| RootRoad | (14.5, 19.6, -0.5) | 1 part of ARGRcnSapHollow touch nothing, the largest 2.09 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| StemLodging | (-0.0, 2.9, 5.3) | 4 parts of ARGRcnStemHung touch nothing, the largest 1.98 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| TrunkHall | (-2.1, -1.2, 2.7) | 3 parts of ARGRcnTrunkHallIn touch nothing, the largest 1.15 m long and 0.34 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| TrunkHouse | (2.1, 3.0, 0.9) | 2 parts of ARGRcnTrunkHides touch nothing, the largest 1.72 m long and 0.17 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| TrunkHouse | (0.9, 1.3, 9.3) | 2 parts of ARGRcnTrunkHouseIn touch nothing, the largest 0.99 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
