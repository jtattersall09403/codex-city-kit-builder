# Tsonac's rooms: where they stand

This file covers the insides only. `cities/tsonac/STATUS.md` belongs to the outside.

## Built

- 27 rooms, one for every building a player can enter, with all 30 doorways paired. They are fitted to the exterior's `buildings.json` at 2e56293.
- Shells, floors, stairs, windows, roof wells and fixed fittings. Collision, room bounds, light places and reserved spots for the furnishing.
- Every need `PROGRAMME.md` gives to a room, and whose each bed is, written in each `room.json`.
- The council hall, the old foundations below it, and the masons' cut in two states, open and closed.
- Soot at each hearth, carved piers, painted bands and bound posts.

## Checked

- `tests/test_tsonac_rooms.py`: every door has its room; every room can be walked; the furnishing rules are met; no spot is reached by more than 4 lights; no piece is over budget; every face is turned to the player.
- `interior/intake.py`: the mod's own intake reads all 27 rooms with their doors.
- The cost of each room is in [BUDGET.md](BUDGET.md).

Nothing has been loaded in the game.

## Remains

- Pictures are still compared with the studies. Faults seen are written in `progress/gallery/captions.jsonl`.
- The far end of the foundations and Gam-Meesh's hall are dim.
- The Raft Store's east window is 2.2 m wide outside and 1.5 m inside, because the loft and its stair meet that wall.
- Two windows of the Quay House's bridging room are built inside and asked for outside (#3).
- Answers needed on #4: which way `arrival` turns; whether the small carved and corded tree may stay; whether the masons' slab is exported as a door that locks.
- The furnishing fit test, once that code is ready.

## Not possible here, without the game's files

- Judging light, brightness and frame time in the game.
- Furnishing the rooms with the game's own things.
- Placing the Hist's root at the masons' cut. Its place is marked and left bare.

## Sources

The stone, wood and plaster grain comes from Poly Haven textures, CC0, listed in `kits/core/sheets/sources.json`. The carving, painted bands and weaving are drawn by code.
