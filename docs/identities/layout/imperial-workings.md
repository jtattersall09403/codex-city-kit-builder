# imperial-workings: what stops a player, and what hangs off its wall

32 findings, 1 January 2027, on models built from the branch at `ddd615310`, which has no export yet. They come from `python kits/core/lite/layout.py show-imperial-workings`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: sunken-watchtower, CutBarracks, WinchHouse.

## The way in

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| CutStreet | (-17.2, 0.0, 2.1) | Nobody can stand where the visitor arrives | Put the start or the arrival on a floor with a body's room over it |

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| burnt-gold-mine | (391.0, 8.8, 0.6) | Who comes through mine-adit cannot stand where it says: ARGWrkMineCut hangs 1.46 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |
| CutStreet | (-17.2, 0.0, 2.1) | Who comes through fort-stair cannot stand where it says: no floor is under it | The arrival stands on the floor, its height the floor's |

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| cut-fort | (607.0, 7.2, 4.6) | The ladder of ARGWrkHillLadder from (607.0, 7.7, 0.3) to (607.0, 7.2, 4.6) has no floor to stand on at its head | End it at a floor: its poles stand a pace over the edge, its foot on the ground |
| SunkenTower | (-0.9, 1.8, -1.8) | A flight of ARGWrkShaftSe0Sl910StTrue, 10 steps from (-0.9, 1.7, -1.8) to (-0.6, -1.9, 0.0): beyond its foot there is no floor and no door | End it on a floor or at a door, or take it away |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| PrisonWard | (10.8, 12.0, 0.0) | 278.0 m2 of floor at (10.8, 12.0, 0.0) are seen and only a drop of 3.8 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| PrisonWard | (10.5, 10.5, -1.7) | 225.7 m2 of floor at (10.5, 10.5, -1.7) are seen and only a drop of 5.1 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| PrisonWard | (0.3, 20.9, 4.2) | 10.2 m2 of floor at (0.3, 20.9, 4.2) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| PrisonWard | (8.5, 20.6, 4.2) | 10.1 m2 of floor at (8.5, 20.6, 4.2) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| PrisonWard | (12.9, 20.9, 4.2) | 10.0 m2 of floor at (12.9, 20.9, 4.2) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| PrisonWard | (9.5, 10.4, 4.3) | 9.0 m2 of floor at (9.5, 10.5, 4.3) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| SunkenStable | (8.1, 4.2, 0.0) | 9.2 m2 of floor at (8.1, 4.2, 0.0) are seen and no way leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |
| SunkenTower | (-0.3, -0.5, -8.4) | 69.4 m2 of floor at (-0.3, -0.5, -8.4) are seen and only a drop of 6.6 m leads to them | Give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| drowned-prison | (10.6, -2.3, 1.7) | 1 part of ARGWrkBoughrootHi4p6N7Ou3p0Se3Th0p32 touch nothing, the largest 0.38 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (407.9, 3.1, 3.5) | 2 parts of ARGWrkChipsBi0p42De1p8Lo3p6MaIwrockN70Se1 touch nothing, the largest 1.49 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (391.0, -14.8, 0.1) | 2 parts of ARGWrkRailsKiBrokenSe0 touch nothing, the largest 1.16 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (402.0, 21.5, 11.5) | 1 part of ARGWrkShowTreeH15p0KiCypressSe0 touch nothing, the largest 1.10 m long and 0.52 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (407.0, 3.1, 1.4) | 3 parts of ARGWrkChipsBi0p42De1p8Lo3p6MaIwrockN70Se0 touch nothing, the largest 0.93 m long and 0.20 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (405.0, 10.4, 14.7) | 2 parts of ARGWrkHeadframeBa4p0Hi10p6StCharred touch nothing, the largest 0.24 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| burnt-gold-mine | (402.7, 1.4, 1.1) | 1 part of ARGWrkCartFiRockSe1 touch nothing, the largest 0.18 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| cut-fort | (611.0, -7.0, 4.0) | 1 part of ARGWrkCraneHi6p0Re4p2Se1 touch nothing, the largest 1.89 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| cut-fort | (595.6, -11.0, 3.4) | 1 part of ARGWrkFortBr10p4Gam2p44p75Se2Wi4p66p03p6N1p26p05p2Nm4p65p83p971d88eb touch nothing, the largest 0.49 m long and 0.28 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| cut-fort | (589.9, -6.2, 0.3) | 1 part of ARGWrkCartFiRockSe0 touch nothing, the largest 0.19 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| cut-fort | (611.1, 3.8, 0.3) | 1 part of ARGWrkCartFiRockSe1 touch nothing, the largest 0.19 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| CutStreet | (-7.2, 0.1, 3.5) | 1 part of ARGWrkRootsDr1p3N4Se1Sp0p5Th0p05 touch nothing, the largest 0.66 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| CutStreet | (-1.7, -0.1, 0.0) | 1 part of ARGWrkChipsBi0p05De1p1Lo2p6MaIwtrodN110Se0 touch nothing, the largest 0.19 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MineLevels | (16.8, 3.0, -1.7) | 1 part of ARGWrkDriftKiDownSe0 touch nothing, the largest 1.98 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MineLevels | (4.8, 8.7, 2.1) | 1 part of ARGWrkRootsDr1p6N6Se0Sp0p9 touch nothing, the largest 0.64 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MineLevels | (4.2, 6.8, 0.4) | 2 parts of ARGWrkCartFiRock touch nothing, the largest 0.18 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| MineLevels | (9.1, 7.3, 0.5) | 2 parts of ARGWrkMineCartDown touch nothing, the largest 0.18 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| PrisonWard | (17.1, 3.8, 7.5) | 2 parts of ARGWrkRootsDr1p7N5Se0Th0p1 touch nothing, the largest 0.61 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| SunkenStable | (3.3, 4.5, 3.3) | 3 parts of ARGWrkGreatrootSe1 touch nothing, the largest 1.44 m long and 0.14 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
