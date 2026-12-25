# Thorn outside: status

The exterior is built whole by the light kit in `build/`, on its own ground, to the approved overview. The earlier workshop diary is in [STATUS-workshop.md](STATUS-workshop.md).

## Built

- 69 buildings in 127 lots and one ship to board. 123 street doors, each made for its opening. Neighbours that share a cell and its sheets are one model (`kits/core/lite/join.py`).
- The curtain with its pylons and three gates, the claims stair, the palace, the Velothi shrine court with its bridge and pool, the merchants' hall, the old keep, the cistern and the stele.
- The stone market and its low quay, the stilt row, the grain yard, the island with its quays, cranes and houses, and the bridge with stairs down to the stilt deck.
- The toll road, the south road and the flooded rice beds cut into the land. Fort Thornmoth is made by its own session on `build/fort-thornmoth`; the road to it ends at `fort-road.fort-end` in `draft/spots.json`.
- What [PROGRAMME.md](PROGRAMME.md) asks of the outside: the Saltrice Queen, the ferry bench, Ervyn Cardruhn's stall, a cook's stall with seats, two lanterns at Llaros Seloth's and no board, the field shelter, the toll bar, and 55 named points in `draft/spots.json`. `serves` is on every building and open space.
- 58 open spaces dressed (`dress.json`, `build/dress.py`): our own fixed goods in joined models, and the game's own pieces and loose goods as rows in `draft/outdoors/`. Nothing a player could pick up is made by us.
- Climbers on 63 walls (`kits/core/lite/climber.py`) and 609 plants for the game's own in `draft/plants.json`, with bare pots, beds and tree rings to hold them. The Hist in the pictures is a stand-in and is not among the models.
- 152 lamps, of which 30 cast light. Six trade signs and six faction banners, all the game's own, as rows with the spot by each door (`build/signs.py`). Thorn itself has no mark.
- Walkable collision on every street, stair, deck and bridge; far models for 127 pieces; 64 occlusion planes.
- `draft/`: every record the intake needs, with [handover.md](draft/handover.md). [BUDGET.md](BUDGET.md) holds the counts.

## Checks

- `build/walk.py`: every door and every named point is reached from the south gate, on the collision geometry.
- Outdoor, plant, register, furnishing and cost checks: 0 faults, inside every limit of docs/cost.md.
- `draft/seen.json`: every big piece stands in a picture, and every broken row is cured with a new picture or left by the lead. The pictures are in `progress/seen/` and `progress/gallery/`.
- `build/holes.py`: rays from head height over every open space find nothing but thin seams (see the work log).

## Remaining

- The intake: held ground textures, held plants, the held Hist at its marked spot, water at the marked basins, the signs and banners in `draft/reservations.json`, the navigation mesh, and the far model atlas from the `_lod_0` files.
- The ship's hold and stern cabin, made by the interior session.
- What was left at 90, line by line: [progress/WORKLOG.md](progress/WORKLOG.md).
- The pictures come from the preview renderer, whose light is not Skyrim's.

# Thorn inside: status

The guide is [interior/README.md](interior/README.md); the counts are in [interior/BUDGETS.md](interior/BUDGETS.md).

## Built

- A room for every building a player can enter: 91 interiors, 256 rooms, and all 130 doors paired, the door of the trading ship Saltrice Queen among them. Her rooms fit the hull that stands outside.
- Shells, stairs, vaults and beams, hearths, ovens, counters, cages, altars, basins, lanterns and doors; collision; room bounds; light places.
- `rooms/<name>.json` for each: who lives there and who built it, every use with the wall or floor kept for it, whose each bed is, what the room serves in `programme.json`, the lights, the routes, the door pairs.
- Something for the player in every one of the 91 interiors, written in `gives` and `purpose` in its record and in one table, [USES.md](USES.md). Homes are 22 per cent of the buildings, and 50 of 72 stand open by day.
- Furniture in every room, chosen for who lives and works there (`rooms/furnish/<name>.json`). 102 pieces are Thorn's own, modelled in `interior/furniture.py` from studies of whole furnished rooms: tables, seats, beds, chests, dressers, a loom, racks, screens, rugs, hangings, and goods in bulk (bales, a sack pile, a rice bin). The rest are pieces the game or a mod holds, the smithy's anvil, grindstone and armour bench and the watch's weapon racks among them.
- A bed or a place in a bunk for each of the 98 people where they sleep. A built bunk sleeps two.
- Seven beds, each with a joined or lashed frame, a mattress, a pillow or bolster and a blanket, at the height a person lies at (0.50 to 0.57 m). `made/thorn.json` says where the head and the pillow are.
- Loose things on every table, shelf, counter, niche and shrine, by the beds and along the walls (`rooms/loose/<name>.json`). Each is a piece the game or a mod already holds, named by its editor id, with its place, what it lies on and whose it is. None is modelled by us. There are 8,112 of 250 kinds; where a list names one thing, a house takes the next of its kin, so no house owns ten of one cup.
- Every hearth, stove, forge and lantern is a row of `fires`, with its light. Lamp glass and window panes are separate materials.
- Every piece, room and cell inside the budgets. 16 texture sheets.

## Checks

- `tests/test_thorn_interior.py` holds the doors, the records and the budgets together.
- skyrim-argonia's own budget reader (`tools.kits.budgets kit`) opens all of the models: 396 triangles at the middle, 3,924 at most, 516 pixels a metre at the middle, no texture over 2048.
- `interior/leaks.py` fires 5,000 rays from up to five standing places in each room: 69 of 91 interiors are fully closed, and in the rest a few rays in 100,000 find a crack. `interior/checks.py`: each room against `docs/rooms-for-furnishing.md`.
- `interior/walk.py`: from every door to every use in 91 interiors, in the rooms' own collision, with the walker in `kits/core/furnish`. None is lost.
- The furnishing check (`kits/core/furnish/check.py`, in the rooms as drawn): no fault in any of the 87 of this work. The fort's four are asked by their own session: the table of pieces has changed since they were written.
- `interior/goods.py`: every loose thing lies on something, none are in one place, and no book is twice in a house.
- `kits/core/lite/fire.py check`: no fault. At most four lights meet at any spot, and every room has one.

## Remaining

- What was seen and left at 90 is listed in [WORKLOG-ROOMS.md](progress/WORKLOG-ROOMS.md).
- No stair fits in GuildGranary, Canal18, Canal22 and at the top of Canal06, so those upper storeys are closed.
- `checks.py` lists the small rooms with no free wall of 2.4 m, and those whose ways are between 0.9 and 1.2 m wide.
- Pieces the furniture table does not have yet, named under `wants` in the furnish files: an enchanting table, a tanning rack and a large carved stone.
- A few beds and chests that found no place without shutting a way; `interior/furnishing.py` names them.
