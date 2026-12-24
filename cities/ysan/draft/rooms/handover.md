# Ysan's insides: handover

| | |
|---|---|
| Commands | `python cities/ysan/inside/rooms.py` writes the records and runs the furniture check. `NIFLY=<folder> python cities/ysan/inside/export.py` writes the game files, bases and sheet. Under a minute each |
| Rooms | 2: `DrownedHall`, an interior; `HeadHall`, open to the outdoors, no door |
| Models | 14 (`bases.json`): 13 of the hall, 1 of the head's board floor (`outdoors.jsonl`). The slab is the outside's `ARGYsaArchDoor` |
| Placements | 23 in the hall, 1 outdoors |
| Triangles | stair and passage 3,634; sleepers' hall 6,970; side cell 902; upper chamber 4,423; the head's room 4,303, its shell included |
| Sheets | 1 pair of our own, `YsaDeep`, 2048 |
| Doors | 2 (`interactions.json`): the slab, partner `ysan/last-arch`; the shaft's lid, partner `ysan/seat-lid`, opens from below only |
| Boxes | 257 solids in the hall, 76 in the head |
| Lights | 3 in the hall, all daylight down a shaft; 1 lamp in the head, the same row as in the outside's `fires.json`. Never more than 2 at one spot |
| Furniture check | 0 faults in both rooms |

## For the intake

- **Water**: one level at z 0 through the whole hall, the sea's own height. The passage runs under it.
- **The giant's other eye**: `spots` in `DrownedHall/room.json`, id `ysan.hall.eye`. Nothing of the kit's stands there.
- **Beasts**: `ysan.hall.beast-water` in the hall's channel, `ysan.hall.beast-dry` on the upper chamber's floor.
- **The reward**: the chest in the side cell.
- **Berths**: two in the head, Tsatva-Ru's and the boatman's.
- **Added to the brief**: the side cell, so that the third fresh lintel stands over a way worth taking; the board floor in the head.

## Waiting on the outside's shell of the head

- Steps up to the empty eye are ready in `cities/ysan/inside/headroom.py`. They switch on when `head.py` has `climb`.
- Slits of sky beside the mouth, teeth that hang clear of the upper lip, and stones with a smeared sheet are in the shell's own files.
