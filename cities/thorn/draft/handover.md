# Thorn outside: hand-over

Commit: the one this file is in. Everything is made by code, so the models are not committed.

## Make the files

```
export NIFLY=<folder with build/libnifly.a>      # targets/skyrim-se/compile.sh makes it once
cd cities/thorn/build
python paint.py ../../../work/Thorn/maps         # 24 sheets, about 30 s; fetches five free photographs of stone and plaster the first time
python draft.py --models                         # records, models, sheets as DDS, about 1 minute
```

`work/Thorn/Data` then holds `meshes/Argonia/Thorn` and `textures/Argonia/Thorn`; `work/Thorn/LOD` holds the far models. The first run also casts corner shade, which adds about half a minute and is kept for later runs.

## What to expect

`counts.json` has the counts to check against. The Hist is in none of them.

| File | Holds |
|---|---|
| `bases.json` | each model: key, file, bounds, static or door |
| `refs.jsonl` | buildings, streets, walls and fixed pieces: id, key, world position, turn in radians clockwise, scale, cell, section |
| `plants.json` | every plant that grows from earth, as rows for the game's own (`kits/core/lite/plants.py`): kind, soil, height, breadth. Pots, beds and tree rings are ours and bare |
| `interactions.json` | 131 building doors by their `buildings.json` id, the ship's among them, and 2 gate doors |
| `lamps.json` | every lit lamp; `light: true` where it should cast light. No model takes more than four |
| `occluders.json` | upright planes inside solid walls: centre, turn, width, height |
| `land.npz` | heights in the game's grid with a weight that falls to 0 at the edge; row 0 is north |
| `ground-intent.json` | ground paint by plain name, and the ground build the land was cut from |
| `reservations.json` | the Hist, two ship berths, still water in basins with its level, and the held trade signs (6) and faction banners (6) by their doors |
| `spaces.json` | the dressing plan for 61 open spaces, 8 of them outside the streets (`outside: true`), each with the needs it `serves` |
| `spots.json` | 65 named points for people and things: need, kind, position, turn (a person at 0 faces north) |
| `lod.json` | full and far triangle counts for each far model |

## Choices to know about

- Stall frames are built, because the exterior brief asks for them. Their section begins `stall:` or is `square`, and each is also a pitch in `spaces.json`, so dressing can take them out.
- `ARGThoHist` has a base and a reference marked `stand_in` and no model. The held Hist goes there: footprint radius 8 m, crown 44 m, height 24 m.
- Uneven scales are baked into their own models, since a placed thing in Skyrim has one scale.
- The Saltrice Queen lies at the quest berth. Everything in section `SaltriceQueen` goes together when she sails: hull, gangplank and door. The jetty stays and is a separate model, so the quay has no hole.
- The other ships are `ARGThoShip`, fixed pieces that nothing depends on.
