# woven-floating: what stops a player, and what hangs off its wall

17 findings, 1 January 2027, on the export made at `8507fc28d`. They come from `python kits/core/lite/layout.py show-woven-floating`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: reed-island, lantern-inn, HomeRoom, RiderRoom.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| LanternRoom | (0.0, -3.4, -0.0) | The way in by lantern/in is not clear: ARGWfLanternRoom leaves a way 0.1 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| TowerRoom | (1.6, 0.2, -0.0) | The way in by tower-hatch is not clear: ARGWfTowerRoom leaves a way 0.1 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| TowerHall | (2.9, 0.3, 1.9) | A flight of ARGWfTowerHall and one of ARGWfTowerHall run into one another: 1.7 m between their treads | Turn one, or set its foot beyond the other's head: `ways.Flight(...).lay(m, others)` refuses a place where they meet |
| TowerHall | (2.0, 1.3, 2.8) | A flight of ARGWfTowerHall, 14 steps from (1.7, -2.6, 0.0) to (2.2, 1.5, 2.7): ARGWfTowerHall hangs 1.45 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m: `rooms.stairs` finds a place for a flight with its well, headroom and landings |
| TowerHall | (0.2, -1.9, 5.1) | A flight of ARGWfTowerHall, 12 steps from (-2.3, -0.4, 2.8) to (0.2, -1.7, 5.3): ARGWfTowerHall leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it: `rooms.stairs` finds a place for a flight with its well, headroom and landings |

## Frames off their wall

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| book-bells | (207.6, 0.1, 0.0) | 2 frames of ARGWfRaftSmall stand off the wall behind: one 0.6 by 0.5 m, along 31 in 100 of its edge, by up to 21 cm | Bend the frame to the wall or cut a flat seat for it: `seat.frame` does either |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| leviathan-camp | (-9.8, 193.9, 1.5) | 2 parts of ARGWfFalseBank touch nothing, the largest 1.84 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| tower-and-shell | (214.7, 201.7, 1.2) | 7 parts of ARGWfShellGrown touch nothing, the largest 0.78 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| tower-and-shell | (222.1, 194.3, 0.8) | 1 part of ARGWfShellBroken touch nothing, the largest 0.54 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BasketRoom | (-2.0, -1.4, 2.2) | 4 parts of ARGWfBasketRoom touch nothing, the largest 2.65 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BellRoom | (-0.9, -0.8, 2.1) | 2 parts of ARGWfBellRoom touch nothing, the largest 0.88 m long and 0.33 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HullStore | (-2.5, -1.4, 1.8) | 1 part of ARGWfHullStore touch nothing, the largest 0.80 m long and 0.19 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HuntersHutRoom | (-0.3, 1.5, 1.4) | 1 part of ARGWfHuntersHutRoom touch nothing, the largest 0.46 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MootRoom | (0.0, -4.8, 3.0) | 5 parts of ARGWfMootRoom touch nothing, the largest 3.37 m long and 0.23 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| RibHall | (-7.2, -0.6, 2.3) | 7 parts of ARGWfRibHall touch nothing, the largest 2.16 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ShellRoom | (0.3, 1.0, -0.5) | 5 parts of ARGWfShellRoom touch nothing, the largest 1.37 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| TowerHall | (2.0, 0.3, 3.9) | 4 parts of ARGWfTowerHall touch nothing, the largest 1.40 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
