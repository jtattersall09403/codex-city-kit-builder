# ayleid: what stops a player, and what hangs off its wall

5 findings, 1 January 2027, on the export made at `a6ca9e507`. They come from `python kits/core/lite/layout.py show-ayleid`, which `tools/handover.py check` runs: run it again after each cure, with the space's name for one room in seconds. Spots are metres, a room's in the room's own. The worst is first in each part. How to cure: [the stair, the clear way and the seat](../../light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again).

This kit is built in Codex: the list is for its builder there, and nothing was changed on its branch. A stair or a drop that a ruin has on purpose is answered in `layout.json` ([how](../../materials-and-methods.md)); a low head, a narrow way and a loose frame never are.

Nothing was found in: sculptor, bath, library, arches, ArchHouse, SculptorsCourt, VaultsOfGemin.

## Floors nobody gets to

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| gemin | (213.0, 226.3, 1.8) | 6.5 m2 of floor about (214.8, 225.9, 2.8) cannot be reached: ARGAyGeminBeds0 leaves a way 0.5 m wide; a body needs 0.59 | Make the way 0.9 m wide, or move what stands in it |

## What touches nothing

| Where | Spot | What is wrong | Cure |
|---|---|---|---|
| theatre | (-13.5, -5.8, 4.9) | 3 parts of ARGAyWetRubble2 touch nothing, the largest 0.77 m long and 0.12 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BathHalls | (-3.2, 7.7, -1.7) | 1 part of ARGAyBathPeg touch nothing, the largest 1.22 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| BookTunnels | (15.0, 14.0, 0.2) | 1 part of ARGAyRubble12 touch nothing, the largest 0.49 m long and 0.10 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
| KeystoneHall | (14.8, 12.4, -5.7) | 2 parts of ARGAyCaveMouth touch nothing, the largest 2.21 m long and 0.08 m from anything | Hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall |
