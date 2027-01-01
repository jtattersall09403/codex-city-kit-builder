# kothringi: what stops a player, and what hangs off its wall

29 findings, 1 January 2027, on models built from the branch at `3a43450c3`, which has no export yet. They come from `python kits/core/lite/layout.py show-kothringi`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

 A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: Barracks, CaptainsTomb, Mine.

## Doors

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| RelicSmith | (1.5, -2.1, -0.0) | The way in by show-kothringi/pool/shop/hatch is not clear: ARGKoHatchRim leaves a way 0.1 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## Stairs and ladders

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| hill | (0.0, -25.4, 4.2) | A flight of ARGKoStepsLow, 13 steps from (0.0, -29.7, 2.1) to (0.0, -25.4, 4.2): the landing at its head is too small to turn on | A landing is as deep as the flight is wide, 0.9 m at the least |
| pool | (-7.3, 205.1, 5.7) | A flight of ARGKoPillarStair, 38 steps from (-7.6, 206.6, -0.7) to (-8.6, 205.3, 6.4): ARGKoStreetDeck leaves a way 0.5 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it: `rooms.stairs` finds a place for a flight with its well, headroom and landings |
| pool | (8.5, 203.4, 5.7) | A flight of ARGKoPillarStair, 35 steps from (7.2, 201.9, -0.7) to (8.0, 203.5, 5.7): ARGKoStreetDeck leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it: `rooms.stairs` finds a place for a flight with its well, headroom and landings |
| WetCellar | (1.5, -2.1, 3.8) | The ladder of ARGKoLadderC from (1.7, -2.4, 1.1) to (1.5, -2.1, 3.8) has no floor to stand on at its head | End it at a floor: its poles stand a pace over the edge, its foot on the ground |

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| pool | (3.7, 211.5, -1.1) | 3.3 m2 of floor about (4.6, 213.1, -1.8) cannot be reached: ARGKoQuaySteps leaves no way; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |
| seam | (206.4, 200.7, 7.2) | 12.7 m2 of floor about (206.6, 204.3, 7.2) cannot be reached: ARGKoCliff hangs 1.75 m over the floor; a body needs 1.85 | Lift it, lower the floor, or open what is over it to 1.85 m |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| hill | (19.2, 0.7, 5.9) | 1 part of ARGKoRuin2 touch nothing, the largest 1.64 m long and 0.28 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| hill | (1.5, -24.6, 4.2) | 1 part of ARGKoWayStreet touch nothing, the largest 0.55 m long and 0.13 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| hill | (23.1, -5.8, 4.2) | 1 part of ARGKoRubble touch nothing, the largest 0.44 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| hill | (-27.8, -21.6, 2.8) | 2 parts of ARGKoTowerFallen touch nothing, the largest 0.37 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| deep | (206.0, 9.0, 8.1) | 1 part of ARGKoHoist touch nothing, the largest 0.36 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| pool | (12.8, 216.1, 3.0) | 1 part of ARGKoGuestHouse touch nothing, the largest 1.54 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| pool | (-17.0, 212.9, 3.0) | 1 part of ARGKoShopHouse touch nothing, the largest 1.52 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| pool | (0.7, 226.2, 2.9) | 1 part of ARGKoSmallHouse touch nothing, the largest 1.28 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| pool | (5.0, 227.3, 2.3) | 2 parts of ARGKoShrine touch nothing, the largest 1.23 m long and 0.11 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| pool | (-16.7, 206.8, 2.6) | 2 parts of ARGKoHerbBunch2 touch nothing, the largest 0.59 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| knights | (400.0, 12.8, 5.3) | 1 part of ARGKoKnightsFront touch nothing, the largest 1.93 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| seam | (203.4, 190.4, 3.5) | 1 part of ARGKoBell touch nothing, the largest 1.68 m long and 0.18 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| seam | (201.3, 199.6, 6.7) | 1 part of ARGKoAwnings touch nothing, the largest 1.57 m long and 0.67 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| CairnHall | (4.2, 5.2, 6.3) | 2 parts of ARGKoCavernDress touch nothing, the largest 2.35 m long and 0.24 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| CairnHall | (5.7, -6.8, 6.2) | 35 parts of ARGKoCavern touch nothing, the largest 1.07 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| ChimeGallery | (4.5, 5.0, -5.2) | 1 part of ARGKoGalleryDress touch nothing, the largest 0.71 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| FounderHouse | (2.1, 3.0, 1.2) | 1 part of ARGKoFounderDress touch nothing, the largest 2.47 m long and 0.16 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| FounderHouse | (-0.2, 4.6, 1.3) | 2 parts of ARGKoShelfS2 touch nothing, the largest 1.96 m long and 0.23 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| GuestHouse | (-4.1, -1.2, 1.5) | 2 parts of ARGKoHangings touch nothing, the largest 1.79 m long and 0.09 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| HillHouse | (0.1, 2.9, 3.4) | 1 part of ARGKoHouseDress touch nothing, the largest 2.01 m long and 0.15 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| NeighbourHouse | (-1.4, 1.7, 2.2) | 2 parts of ARGKoWeaverDress touch nothing, the largest 3.35 m long and 0.40 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| WetCellar | (-2.3, 0.1, 0.8) | 1 part of ARGKoCellarDress touch nothing, the largest 0.69 m long and 0.21 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
