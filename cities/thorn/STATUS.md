# Thorn outside: status

The exterior is built whole by the light kit in `build/`, on its own ground, to the approved overview. The earlier workshop diary is in [STATUS-workshop.md](STATUS-workshop.md).

## Built

- 72 buildings in 134 lots, each lot one mesh with its own roof, openings, lamps and roof garden, and one ship. 130 street doors, the ship's door and 2 gate doors, each made for its opening.
- The curtain with 22 pylons and three gates, the claims stair, the palace, the Velothi shrine court with its bridge and pool, the merchants' hall, the old keep, the cistern and the stele.
- The stone market and its low quay, the stilt row, the grain yard, the island with its quays, cranes and houses, and the bridge with stairs down to the stilt deck.
- Fort Thornmoth on its western rise, the toll road, the south road and the flooded rice beds cut into the land.
- Walkable collision on every street, stair, deck and bridge. `build/walk.py` reaches 133 of 133 doors from the south gate and every named standing point (`walk.json`). This is a check on the collision geometry, not a walk in the game.
- Far models for the 196 pieces over 512 units, 64 occlusion planes, 165 lamps of which 35 cast light.
- What [PROGRAMME.md](PROGRAMME.md) asks of the outside: the Saltrice Queen to board, the ferry bench, Ervyn Cardruhn's stall, a cook's stall with seats, Llaros Seloth's two lanterns and name board, the field shelter, the toll bar, the fort's jetty, and 65 named points in `draft/spots.json`. `serves` is on every building and open space.
- `draft/`: every record the intake needs, with [handover.md](draft/handover.md). [BUDGET.md](BUDGET.md) holds the counts.
- Doors told apart by who lives there (temple, merchant, workshop, old Barsaebic, poor, plank), four wall lamps, painted wall feet, rain runs and bare patches, treads of long stones, and Thorn's own harbour crane.
- Gables of the quay and merchant houses end in a turned gilt spire over painted barge boards. Nothing crossed, nothing Nordic.

- The 61 open spaces dressed (`dress.json`, `build/dress.py`): our own fixed goods (stalls, carts, sacks, casks, crates, bales, large jars, timber, stone) in one draw for each half cell, and the game's own pieces and loose goods as rows in `draft/outdoors/`. Nothing a player could pick up is made by us. Steps, landings and the ways people and carts take are kept clear, so the stair lanes carry flags overhead instead.
- Climbers and spills of bougainvillea on 63 walls, each built to its wall by `kits/core/lite/climber.py`, and 608 plants for the game's own in `draft/plants.json`, with bare pots, beds and tree rings to hold them (`build/green.py`). `planting.jsonl` is gone; wild trees and reeds are left out.
- Things hung on bare walls, and pails, brooms, baskets, mats, brushwood and tiles by the doors.
- Window glass and lamp glass are materials of their own, `paneglass` and `lampglass`.

## Checks

- Models are written by `kits/core/lite/nif.py`, which reads each file back. skyrim-argonia's collision reader opens all of them.
- Surfaces that face away from the player: 0.13 percent of what is seen from the streets, from 1.5 before the repair step (`build/faces.py`).
- `tests/test_thorn_light.py` holds the hand-over to `buildings.json`, the land limits and the counts.
- Every open space was looked at from eye height (`build/tour.py`); the pictures are in `progress/gallery/`.

## Remaining

- The street score. Readers with no brief gave twelve pictures a mean of 72 (55 to 82) before the last two rounds. The reading that counts is the lead's, against the game's own streets in one sitting.
- The ship's hold and stern cabin, made by the interior session.
- The road from the fort's west gate on, made in the world: `fort-road.fort-end` in `draft/spots.json` is where ours ends.
- The intake: held ground textures, held plants in place of the suggested ones, the held Hist at its marked spot, water at the marked basins, the navigation mesh.
- Thorn's own rubble sheet, still to be replaced by the shared recipe.
- The rice in the flooded beds is ours, on the leaf sheet, until someone says otherwise.
- What is under 90, item by item: [progress/WORKLOG.md](progress/WORKLOG.md).
- The heaviest 25 cells hold about 796,000 triangles against an aim of 700,000 and a limit of 1,000,000; draws (about 1,920) and placed things (about 560) are inside their aims. The game's own plants come on top of that.

## Not possible here

- Nothing has been seen in the game: no lighting, weather, far-model switch or frame time. The pictures come from the preview renderer, whose light is not Skyrim's.
- The far model atlas is made on the play machine from the `_lod_0` files.
