# xanmeer: what stops a player, and what hangs off its wall

23 findings, 1 January 2027, on the export made at `6ff152122`. They come from `python kits/core/lite/layout.py show-xanmeer`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

Every stair here named `Flight` was written with a shelf's solids, because the name holds the word light: main cures that (399b62f4b), so build again before you take up a stair. A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: CarverShop, ElderHouse, QuarryCave, SleepersHouse.

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| idol-pit | (663.5, 11.4, -2.7) | The ladder of ARGXanWorksLadder1F60 from (663.5, 11.2, -2.8) to (663.5, 11.6, -0.0) cannot be climbed: ARGXanShade638F stands in front of its rungs from -2.7 m up | Keep 0.7 m clear before the rungs from foot to head, and open the hatch 0.8 by 0.9 m |
| LampRooms | (2.2, 4.3, -4.9) | The ladder of ARGXanWorksLadder05EC from (2.5, 4.5, -7.6) to (2.2, 4.4, -4.9) has no floor to stand on at its head | End it at a floor: its poles stand a pace over the edge, its foot on the ground |
| LampRooms | (0.6, 1.2, -7.9) | A flight of ARGXanFlightF344, 5 steps from (0.6, 1.2, -7.9) to (0.6, 2.2, -7.1): nobody gets to either end of it | Join its foot to the floor below and its head to the floor above, or take it away |
| LampRooms | (6.7, 1.2, -4.0) | A flight of ARGXanFlightB1DA, 5 steps from (6.7, 1.2, -4.0) to (6.8, 2.2, -3.1): nobody gets to either end of it | Join its foot to the floor below and its head to the floor above, or take it away |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| stair-street | (199.7, 1.7, 3.5) | 595.7 m2 of floor about (219.7, 4.2, 3.9) cannot be reached: ARGXanLoggiaDC07 hangs 1.10 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| IdolHall | (8.0, 14.5, -0.0) | 11.9 m2 of floor about (2.5, 12.9, -0.0) cannot be reached: ARGXanWall1621 leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| IdolHall | (1.4, 4.6, -0.0) | 5.5 m2 of floor about (1.0, 7.4, -0.0) cannot be reached: ARGXanIdol6BDE leaves a way 0.5 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| LampRooms | (4.0, 3.4, -7.9) | 31.9 m2 of floor at (4.0, 3.4, -7.9) are seen and only a drop of 7.1 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| LampRooms | (3.5, 3.5, -3.9) | 27.2 m2 of floor at (3.5, 3.5, -3.9) are seen and only a drop of 3.1 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| WaterHall | (-13.5, 17.0, 1.4) | The spot `stars` of room.json cannot be walked to from the way in | See what is shut off near it |
| WaterHall | (-13.1, 21.6, 1.4) | The spot `dead` of room.json cannot be walked to from the way in | See what is shut off near it |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| drowned-temple | (2.1, -16.4, 2.4) | 2 parts of ARGXanHeadAC20 touch nothing, the largest 2.80 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-temple | (-8.4, -12.1, 0.9) | 1 part of ARGXanTumble245B touch nothing, the largest 1.30 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| drowned-temple | (-15.3, -7.0, 0.9) | 1 part of ARGXanBreach5E3C touch nothing, the largest 0.93 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| crocodile-light | (440.0, -4.2, 2.9) | 1 part of ARGXanFirebowl3835 touch nothing, the largest 1.90 m long and 0.30 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| crocodile-light | (459.6, 13.2, 6.4) | 1 part of ARGXanTumble9DBB touch nothing, the largest 1.33 m long and 0.34 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| crocodile-light | (433.4, -3.6, 1.9) | 1 part of ARGXanTumble5E90 touch nothing, the largest 1.03 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| crocodile-light | (424.5, -15.9, 0.8) | 1 part of ARGXanTumbleEA9B touch nothing, the largest 0.91 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| crocodile-light | (462.7, -10.7, 0.7) | 2 parts of ARGXanTumbleE202 touch nothing, the largest 0.73 m long and 0.23 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| IdolHall | (8.3, 3.8, 0.3) | 1 part of ARGXanTumble328D touch nothing, the largest 0.51 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| IdolHall | (9.7, 3.9, 0.2) | 1 part of ARGXanTumbleA50F touch nothing, the largest 0.27 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| WaterHall | (0.6, 15.5, 9.6) | 1 part of ARGXanLianasFEAB touch nothing, the largest 2.40 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| WaterHall | (7.6, 12.0, 2.6) | 2 parts of ARGXanVakkaE924 touch nothing, the largest 0.59 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
