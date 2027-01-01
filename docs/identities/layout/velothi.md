# Velothi layout

**0 outstanding findings** on 1 January 2027. The rebuilt five scenes and twelve rooms passed `python tools/handover.py check show-velothi`, including the player layout check. The 13 original findings below are closed. The three suspended shells and the submerged pit have their reasons and coordinates in [layout.json](../../../cities/show-velothi/layout.json). The curing bench also gained two bearers under its rail after the first round of repairs.

## Original report for comparison

13 findings, 1 January 2027, on the export made at `cf2e1dad6`. They come from `python kits/core/lite/layout.py show-velothi`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

This kit is built in Codex: the list is for its builder there, and nothing was changed on its branch. A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: ash-street, netch-farm, silk-courts, CalfShed, FarmHouse, FeedingPit, Founders, HighHome, StoneBarn.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| sea-tombs | (260.0, -0.9, 9.6) | Who comes through velothi/roof-0 gets no farther than 29.0 m2: no way joins it to the way in | See what is shut off, or a flight that fails, near it; else it wants a stair or a path |
| sea-tombs | (260.0, 16.6, 17.6) | Who comes through velothi/roof-1 gets no farther than 29.0 m2: no way joins it to the way in | See what is shut off, or a flight that fails, near it; else it wants a stair or a path |
| FirstTomb | (2.2, -1.5, 4.0) | Who comes through velothi/roof-0/in gets no farther than 21.4 m2: no way joins it to the way in | See what is shut off, or a flight that fails, near it; else it wants a stair or a path |
| SecondTomb | (2.4, -1.6, 4.0) | Who comes through velothi/roof-1/in gets no farther than 25.8 m2: no way joins it to the way in | See what is shut off, or a flight that fails, near it; else it wants a stair or a path |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| high-doors | (-7.2, -0.3, 1.4) | 7.8 m2 of floor about (-6.2, 4.0, 1.5) cannot be reached: ARGVsStorey80AAAAFr1 leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| AshWalk | (1.6, 22.2, -0.0) | 4.9 m2 of floor about (3.1, 22.3, -0.0) cannot be reached: ARGVsStreetTomb8 leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| BarredHall | (0.0, 4.5, -2.4) | 3.3 m2 of floor at (0.0, 4.5, -2.4) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| CuringHouse | (-3.5, 1.0, -0.0) | 6.8 m2 of floor about (1.2, 0.8, 0.9) cannot be reached: tied sack (lime) leaves a way 0.5 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| FirstTomb | (2.2, 1.7, 4.0) | 20.4 m2 of floor about (-0.2, -0.6, 4.0) cannot be reached: ARGVsRockLoft leaves a way 0.1 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| HarnessHall | (-0.5, -21.1, 1.9) | 4.4 m2 of floor at (-0.5, -21.1, 1.9) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| HarnessHall | (-1.5, -15.1, 2.4) | 3.1 m2 of floor at (-1.5, -15.1, 2.4) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| SecondTomb | (3.1, 1.8, 4.0) | 23.9 m2 of floor about (-0.2, -0.7, 4.0) cannot be reached: ARGVsPilotLoft leaves a way 0.3 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| AshWalk | (-5.3, 11.1, 1.4) | 2 parts of ARGVsBankShade touch nothing, the largest 1.01 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
