# Thorn inside: hand-over

Commit: the one this file is in. Everything is made by code, so the models are not committed.

## Make the files

```
export NIFLY=<folder with build/libnifly.a>      # targets/skyrim-se/compile.sh makes it once
cd cities/thorn/interior
python palette.py                                # 16 sheets
python export.py                                 # models, sheets as DDS, records, furniture, counts: about 5 minutes
```

`work/Thorn/Interiors` then holds one folder for each room cell, laid out as `tools.places.kit_intake` reads it: `room.json`, `survey/placements.json` and `Data` (a link to the one shared set of models and sheets). Model names begin `ARGThoIn`, so they do not meet the outside's.

## What is here

| File | Holds |
|---|---|
| `placements.jsonl` | every piece of every room: model, static or door, position in game units in the room's own frame, turn in radians clockwise, scale, `section` the cell |
| `doors.json` | the 130 door pairs: the outside door's `buildings.json` id, the cell, where the leaf stands, and where a person arrives (metres and radians) |
| `../../rooms/solids/<cell>.json` | the room's solids as turned boxes, for `kits/core/furnish/check.py` |
| `../../rooms/<cell>.json` | the room's record: people, uses, reserved spots, fires, daylight, routes, views |
| `../../rooms/furnish/<cell>.json` | what stands in it, and `wants`: pieces the shared table lacks |
| `../../interior/BUDGETS.md` | the counts to check against |

## Choices to know about

- A cell can have several outside doors. `room.json` gives the first as `arrival` and all of them as `doors`; the intake pairs only the first today, so give it `doors.json` for the rest.
- A building too large for one cell has several, named `Canal04`, `Canal04.1` and so on. They join only through the street.
- The door between a room and the street is a leaf of ours, the same shape as the outside opening. The Saltrice Queen's door, `SaltriceQueen.door`, needs its outside half from the ship's model.
- Fires, lamps among them, are rows of `fires`, each with its light. `lights` holds daylight only.
- The drawn triangles the furnishing check reads (`shell.npy`) are made by `export.py` in each room's folder under `work/`. They are not committed.
- Turns in the placements, in `doors.json` and in each `arrival` run clockwise, as the game's do. Every other turn in a room's record runs anticlockwise, as `kits/core/furnish/put.py` reads it.
