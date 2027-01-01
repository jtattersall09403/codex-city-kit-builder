# wreck-timber: what stops a player, and what hangs off its wall

30 findings, 1 January 2027, on the export made at `78e8249de`. They come from `python kits/core/lite/layout.py show-wreck-timber`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: CaskShop, SternHouse.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| BrokenHold | (6.8, 1.3, 4.4) | The way in by wreck/hatch/in is not clear: ARGWtHold3 leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| freebooters-berth | (189.9, -4.6, 0.1) | 3.4 m2 of floor about (187.2, -4.3, 0.1) cannot be reached: ARGWtStairHead leaves a way 0.4 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| BrokenHold | (-2.3, -2.3, 1.0) | 57.9 m2 of floor about (-9.5, 0.3, -0.4) cannot be reached: ARGWtHold2 leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| BrokenHold | (6.8, 0.8, 4.5) | 13.4 m2 of floor about (8.7, 0.5, 4.9) cannot be reached: ARGWtHold3 leaves a way 0.5 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| SawnStore | (-0.9, 1.4, 3.9) | 6.3 m2 of floor at (-0.9, 1.4, 3.9) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |

## Frames off their wall

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| hung-boats | (354.1, 8.0, 7.4) | 1 frame of ARGWtBoatSlings0 stands off the wall behind: one 0.6 by 0.6 m, along 56 in 100 of its edge, by up to 13 cm | Bend the frame to the wall or cut a flat seat for it: `seat.frame` does either |
| sawn-street | (552.0, -2.0, 2.3) | 1 frame of ARGWtBowForge stands off the wall behind: one 1.4 by 1.1 m, along 34 in 100 of its edge, by up to 8 cm | Bend the frame to the wall or cut a flat seat for it: `seat.frame` does either |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| keel-beach | (16.1, 6.4, 4.7) | 1 part of ARGWtCaskShop touch nothing, the largest 1.74 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| freebooters-berth | (163.8, 0.0, 6.5) | 1 part of ARGWtPoop touch nothing, the largest 2.92 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| sawn-street | (549.9, 0.0, 6.5) | 2 parts of ARGWtBowForge touch nothing, the largest 2.62 m long and 0.35 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| broken-ship | (721.5, 11.2, 3.1) | 3 parts of ARGWtWreckMid touch nothing, the largest 1.01 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| broken-ship | (721.9, 11.2, 3.2) | 1 part of ARGWtWreckFore touch nothing, the largest 0.96 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BrokenHold | (10.3, -0.3, 7.0) | 1 part of ARGWtWreckCords touch nothing, the largest 1.56 m long and 0.29 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BrokenHold | (2.7, -1.6, 6.5) | 1 part of ARGWtHold2 touch nothing, the largest 0.57 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BrokenHold | (-5.3, -3.8, 2.9) | 1 part of ARGWtHold1 touch nothing, the largest 0.55 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HulkHold | (-6.0, 0.1, 3.1) | 1 part of ARGWtHulkHammock touch nothing, the largest 2.55 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HulkHold | (-6.9, -0.6, 3.2) | 1 part of ARGWtHulkHammock2 touch nothing, the largest 2.43 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HulkHold | (1.2, 2.8, 2.2) | 1 part of ARGWtHulkRack touch nothing, the largest 1.42 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HulkHold | (-4.0, 0.0, 2.9) | 3 parts of ARGWtHulkLamp touch nothing, the largest 1.32 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HulkHold | (5.9, 0.8, 2.9) | 2 parts of ARGWtHulkCloth touch nothing, the largest 1.31 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| KeelHouse | (-3.0, -0.0, 4.0) | 1 part of ARGWtRoofNet touch nothing, the largest 3.15 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| KeelHouse | (5.6, 0.4, 3.8) | 1 part of ARGWtLoftLamp touch nothing, the largest 1.23 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| SawnStore | (-2.1, 0.2, 2.1) | 2 parts of ARGWtStoreRack touch nothing, the largest 1.72 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| SawnStore | (-2.2, 2.4, 3.5) | 2 parts of ARGWtStoreDress0 touch nothing, the largest 1.51 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| SawnStore | (-0.9, 0.9, 3.1) | 1 part of ARGWtStoreLamp2 touch nothing, the largest 1.28 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShipHall | (10.5, -2.0, 3.9) | 4 parts of ARGWtPrizeNames touch nothing, the largest 1.81 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShipHall | (-13.0, -0.2, 3.0) | 1 part of ARGWtFenceLamp touch nothing, the largest 1.33 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShipHall | (-8.6, -3.7, 5.3) | 1 part of ARGWtCabinCloths1 touch nothing, the largest 1.29 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShipHall | (-11.0, 0.0, 5.3) | 1 part of ARGWtCabinLamp touch nothing, the largest 0.95 m long and 0.17 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShipHall | (4.9, 0.0, 5.5) | 1 part of ARGWtHallCloths2 touch nothing, the largest 0.35 m long and 0.35 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
