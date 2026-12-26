# Thorn outside: status

The exterior is built whole by the light kit in `build/`, on its own ground, to the approved overview. The earlier workshop diary is in [STATUS-workshop.md](STATUS-workshop.md).

## Built

- 72 buildings in 134 lots, and one ship to board. 123 street doors, each made for its opening. Neighbours that share a cell and its sheets are one model (`kits/core/lite/join.py`).
- The curtain with its pylons and three gates, the claims stair, the palace, the Velothi shrine court with its bridge and pool, the merchants' hall, the old keep, the cistern and the stele.
- The stone market and its low quay, the stilt row, the grain yard, the island with its quays, cranes and houses, and the bridge with stairs down to the stilt deck.
- The toll road, the south road and the flooded rice beds cut into the land. Fort Thornmoth is made by its own session on `build/fort-thornmoth`; the road to it ends at `fort-road.fort-end` in `draft/spots.json`.
- What [PROGRAMME.md](PROGRAMME.md) asks of the outside: the Saltrice Queen, the ferry bench, Ervyn Cardruhn's stall, a cook's stall with seats, two lanterns at Llaros Seloth's and no board, the field shelter, the toll bar, and 55 named points in `draft/spots.json`. `serves` is on every building and open space.
- 58 open spaces dressed (`dress.json`, `build/dress.py`): our own fixed goods in joined models, and the game's own pieces and loose goods as rows in `draft/outdoors/`. Nothing a player could pick up is made by us.
- Climbers on 63 walls (`kits/core/lite/climber.py`) and 609 plants for the game's own in `draft/plants.json`, with bare pots, beds and tree rings to hold them. The Hist in the pictures is a stand-in and is not among the models.
- 152 lamps, of which 30 cast light. Six trade signs and six faction banners, all the game's own, as rows with the spot by each door (`build/signs.py`). Thorn itself has no mark.
- Walkable collision on every street, stair, deck and bridge; far models for 128 pieces; 64 occlusion planes.
- `draft/`: every record the intake needs, with [handover.md](draft/handover.md). [BUDGET.md](BUDGET.md) holds the counts.

## Checks

- `build/walk.py`: every door and every named point is reached from the south gate, on the collision geometry.
- Outdoor, plant, register, furnishing and cost checks: 0 faults, inside every limit of docs/cost.md.
- `draft/seen.json`: every big piece stands in a picture, and every broken row is cured with a new picture or left by the lead. The pictures are in `progress/seen/` and `progress/gallery/`.
- Every space, wall side and made piece was drawn and looked at again after the first delivery; what that found is in the work log, cured.
- `build/holes.py`: rays from head height over every open space find nothing but thin seams (see the work log).

## Remaining

- The intake: held ground textures, held plants, the held Hist at its marked spot, water at the marked basins, the signs and banners in `draft/reservations.json`, the navigation mesh, and the far model atlas from the `_lod_0` files.
- The ship's hold and stern cabin, made by the interior session.
- What was left at 90, line by line: [progress/WORKLOG.md](progress/WORKLOG.md).
- The pictures come from the preview renderer, whose light is not Skyrim's.
