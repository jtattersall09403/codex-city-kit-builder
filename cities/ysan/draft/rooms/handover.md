# Ysan's insides: handover

| | |
|---|---|
| Commands | `python cities/ysan/inside/rooms.py` writes the records and runs the furniture check. `NIFLY=<folder> python cities/ysan/inside/export.py` writes the game files, bases and sheet. Under a minute each |
| Rooms | 2: `DrownedHall`, an interior; `HeadHall`, open to the outdoors, no door |
| Models | 15 (`bases.json`): 13 of the hall, 2 of the head, its board floor and its steps (`outdoors.jsonl`). The slab is the outside's `ARGYsaArchDoor` |
| Placements | 23 in the hall, 2 outdoors |
| Triangles | stair and passage 3,724; sleepers' hall 38,252 with its figures; side cell 902; upper chamber 15,758; the head's room 6,859, its shell included |
| Sheets | 1 pair of our own, `YsaDeep`, 2048 |
| Doors | 2 (`interactions.json`): the slab, partner `ysan/last-arch`; the shaft's lid, partner `ysan/seat-lid`, opens from below only |
| Boxes | 257 solids in the hall, 88 in the head |
| Lights | 3 in the hall, all daylight down a shaft; 1 lamp in the head, the same row as in the outside's `fires.json`. Never more than 2 at one spot |
| Furniture check | 0 faults in both rooms |

## For the intake

- **Water**: one level at z 0 through the whole hall, the sea's own height. The passage runs under it.
- **The giant's other eye**: `spots` in `DrownedHall/room.json`, id `ysan.hall.eye`. Nothing of the kit's stands there.
- **Beasts**: `ysan.hall.beast-water` in the hall's channel, `ysan.hall.beast-dry` on the upper chamber's floor.
- **The reward**: the chest in the side cell.
- **Berths**: two in the head, Tsatva-Ru's and the boatman's.
- **Added to the brief**: the side cell, so that the third fresh lintel stands over a way worth taking; the board floor in the head.

## The head

- Its shell comes from this branch or `build/ysan`: both have the same one.
- The steps to the empty eye (`ARGYsaHeadSteps`) and the board floor stand outdoors, at the head's own place and turn: two rows in `outdoors.jsonl`. With them the outside is 119,098 triangles, against 120,000.
- From the top step the way goes out through the eye. The drop outside is about 4.7 metres, into water less than half a metre deep, so it is a way out and not a way in.
