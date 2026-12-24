# Thorn outside: status

The exterior is built whole by the light kit in `build/`, on its own ground, to the approved overview. The earlier workshop diary is in [STATUS-workshop.md](STATUS-workshop.md).

## Built

- 72 buildings in 134 lots, each lot one mesh with its own roof, openings, lamps and roof garden, and one ship. 130 street doors, the ship's door and 2 gate doors, each made for its opening.
- The curtain with 22 pylons and three gates, the claims stair, the palace, the Velothi shrine court with its bridge and pool, the merchants' hall, the old keep, the cistern and the stele.
- The stone market and its low quay, the stilt row, the grain yard, the island with its quays, cranes and houses, and the bridge with stairs down to the stilt deck.
- Fort Thornmoth on its western rise, the toll road, the south road and the flooded rice beds cut into the land.
- Walkable collision on every street, stair, deck and bridge. `build/walk.py` reaches 133 of 133 doors from the south gate and every named standing point (`walk.json`). This is a check on the collision geometry, not a walk in the game.
- Far models for the 196 pieces over 512 units, 64 occlusion planes, 165 lamps of which 77 cast light.
- What [PROGRAMME.md](PROGRAMME.md) asks of the outside: the Saltrice Queen to board, the ferry bench, Ervyn Cardruhn's stall, a cook's stall with seats, Llaros Seloth's two lanterns and name board, the field shelter, the toll bar, the fort's jetty, and 65 named points in `draft/spots.json`. `serves` is on every building and open space.
- `draft/`: every record the intake needs, with [handover.md](draft/handover.md). [BUDGET.md](BUDGET.md) holds the counts.
- Doors told apart by who lives there (temple, merchant, workshop, old Barsaebic, poor, plank), four wall lamps, painted wall feet, rain runs and bare patches, climbers with a woody foot, treads of long stones, and Thorn's own harbour crane.
- Gables of the quay and merchant houses end in a turned gilt spire over painted barge boards. Nothing crossed, nothing Nordic.

## Checks

- Models are written by `kits/core/lite/nif.py`, which reads each file back. skyrim-argonia's collision reader opens all of them.
- Surfaces that face away from the player: 0.13 percent of what is seen from the streets, from 1.5 before the repair step (`build/faces.py`).
- `tests/test_thorn_light.py` holds the hand-over to `buildings.json`, the land limits and the counts.
- Every open space was looked at from eye height (`build/tour.py`); the pictures are in `progress/gallery/`.

## Remaining

- The street score. A reader with no brief gave the streets 70 in 100 (`r18-streets-after`), then 74 (`r20-streets`), then 76 (`r22-streets`), all on small pictures; at full size 68, so later rounds are read at full size; the aim is 90.
- The road from the fort's west gate on, made in the world: `fort-road.fort-end` in `draft/spots.json` is where ours ends.
- The intake: held ground textures, held plants in place of the suggested ones, the held Hist at its marked spot, water at the marked basins, the navigation mesh.
- Dressing of the 61 spaces, planned in `draft/spaces.json`.
- With every suggested plant kept, the heaviest 25 cells stand over the aim for draws and under the limit. Fewer plants, or held ones in one shape each, close that.

## Not possible here

- Nothing has been seen in the game: no lighting, weather, far-model switch or frame time. The pictures come from the preview renderer, whose light is not Skyrim's.
- The far model atlas is made on the play machine from the `_lod_0` files.

# Thorn inside: status

The guide is [interior/README.md](interior/README.md); the counts are in [interior/BUDGETS.md](interior/BUDGETS.md).

## Built

- A room for every building a player can enter: 91 interiors, 256 rooms, and all 130 doors paired, the door of the trading ship Saltrice Queen among them. Her rooms fit the hull that stands outside.
- Shells, stairs, vaults and beams, hearths, ovens, counters, cages, altars, basins, lanterns and doors; collision; room bounds; light places.
- `rooms/<name>.json` for each: who lives there and who built it, every use with the wall or floor kept for it, whose each bed is, what the room serves in `programme.json`, the lights, the routes, the door pairs.
- Something for the player in every one of the 91 interiors, written in `gives` and `purpose` in its record and in one table, [USES.md](USES.md). Homes are 22 per cent of the buildings, and 50 of 72 stand open by day.
- Furniture in every room, chosen for who lives and works there (`rooms/furnish/<name>.json`). 67 pieces are Thorn's own, modelled in `interior/furniture.py` from studies of whole furnished rooms: tables, seats, beds, chests, dressers, a loom, racks, screens, rugs, hangings, and goods in bulk (bales, a sack pile, a rice bin). The rest are pieces the game or a mod holds, the smithy's anvil, grindstone and armour bench and the watch's weapon racks among them.
- A bed or a place in a bunk for each of the 98 people where they sleep. A built bunk sleeps two.
- Seven beds, each with a joined or lashed frame, a mattress, a pillow or bolster and a blanket, at the height a person lies at (0.50 to 0.57 m). `made/thorn.json` says where the head and the pillow are.
- Loose things on every table, shelf, counter, niche and shrine, by the beds and along the walls (`rooms/loose/<name>.json`). Each is a piece the game or a mod already holds, named by its editor id, with its place, what it lies on and whose it is. None is modelled by us. There are 5,553 of 236 kinds, 48 kinds of furniture and goods in a middling building; where a list names one thing, a house takes the next of its kin, so no house owns ten of one cup.
- Every hearth, stove, forge and lantern is a row of `fires`, with its light. Lamp glass and window panes are separate materials.
- Every piece, room and cell inside the budgets. 16 texture sheets.

## Checks

- `tests/test_thorn_interior.py` holds the doors, the records and the budgets together.
- skyrim-argonia's own budget reader (`tools.kits.budgets kit`) opens all of the models: 396 triangles at the middle, 3,924 at most, 516 pixels a metre at the middle, no texture over 2048.
- `interior/leaks.py` fires 5,000 rays from up to five standing places in each room: 61 of 91 interiors are fully closed, and in the rest a few rays in 100,000 find a crack. `interior/checks.py`: each room against `docs/rooms-for-furnishing.md`.
- `interior/walk.py`: from every door to every use in 91 interiors, in the rooms' own collision, with the walker in `kits/core/furnish`. None is lost.
- The furnishing check (`kits/core/furnish/check.py`, in the rooms as drawn): no fault in any of the 91.
- `interior/goods.py`: every loose thing lies on something, none are in one place, and no book is twice in a house.
- `kits/core/lite/fire.py check`: no fault. At most four lights meet at any spot, and every room has one.

## Remaining

- What was seen and left at 90 is listed in [WORKLOG.md](progress/WORKLOG.md).
- No stair fits in GuildGranary, Canal18, Canal22 and at the top of Canal06, so those upper storeys are closed.
- `checks.py` lists the small rooms with no free wall of 2.4 m, and those whose ways are between 0.9 and 1.2 m wide.
- Pieces the furniture table does not have yet, named under `wants` in the furnish files: an enchanting table, a tanning rack and a large carved stone.
- A few beds and chests that found no place without shutting a way; `interior/furnishing.py` names them.
