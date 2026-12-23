# Tsonac's rooms: where they stand

This file covers the insides only. `cities/tsonac/STATUS.md` belongs to the outside.

## Built

- 27 rooms, one for every building a player can enter, with all 30 doorways paired. They are fitted to the exterior's `buildings.json` at 0a171e7.
- Shells, floors, stairs, windows, roof wells and fixed fittings. Collision, room bounds, light places and reserved spots for the furnishing.
- Every need `PROGRAMME.md` gives to a room, and whose each bed is, written in each `room.json`.
- The council hall, the old foundations below it, and the masons' cut in two states, open and closed.
- Soot at each hearth, carved piers, painted bands and bound posts.
- Two rooms furnished from their own code, as a trial: the Sap-Seller and the elder's house (`furnish.py`). The furniture of the other 25 is written in `furnish_more.py` and passes the shared check. It is not exported until the trial passes on the game's real shapes.
- Every hearth, fire bowl and lamp is a row of `fires` (`docs/fire-kit.md`). The kit models the fixture and leaves its bed bare.

## Checked

- `tests/test_tsonac_rooms.py`: every door has its room; every room can be walked; the furnishing rules are met; no spot is reached by more than 5 lights, fires included; no piece is over budget; every face is turned to the player.
- `interior/intake.py`: the mod's own intake reads all 27 rooms with their doors.
- The cost of each room is in [BUDGET.md](BUDGET.md).

Nothing has been loaded in the game.

## Remains

- Pictures are still compared with the studies. Faults seen are written in `progress/gallery/captions.jsonl`.
- Fourteen lamps burn without lighting anything, because five lights already reach those spots. Each says so in its row (`light: false`, `why`).
- The Raft Store's east window is 2.2 m wide outside and 1.5 m inside, because the loft and its stair meet that wall.
- Answers needed on #4: which way `arrival` turns; whether the small carved and corded tree may stay; whether the masons' slab is exported as a door that locks.
- Proof of the two furnished rooms on the game's real shapes, which skyrim-argonia runs. The other 25 rooms are then exported the same way.

## What is ours and not the shared recipe's, and why

- The `slab` sheet (dressed stone with worn arrises) and the `rock` sheet of the old foundations: the shared recipes did not give this city's stone.
- Timber members, modelled with their own chamfers and cord bindings, and the few modelled rubble stones at openings and corners.
- Openings and gables, which follow the exterior's stepped lintels and lattice.

## Not possible here, without the game's files

- Judging light, brightness and frame time in the game.
- Furnishing the rooms with the game's own things.
- Placing the Hist's root at the masons' cut. Its place is marked and left bare.

## Sources

The stone, wood and plaster grain comes from Poly Haven textures, CC0, listed in `kits/core/sheets/sources.json`. Stone, plaster and timber are painted by the shared recipes with the settings in `paint.py`. The carving, painted bands and weaving are drawn by code.
