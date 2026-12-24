# Hand-over of the dressing kit

**What it is.** 332 models: 83 shapes, each in four makes (Argonian, marsh Imperial, Dunmer, poor and patched). They are the narrow furniture, fixed sets, trade shelves and street pieces that rooms and streets of Black Marsh lacked. Everything a player can take stays the game's own and is laid on these pieces by a `goods` row.

**Commit:** the one this file came in with; branch `build/dressing`.

## What to take

| File | What it holds |
|---|---|
| `bases.json` | the models, their names (`ARGDre…`) and their collision |
| `pieces.json` | a row for each model: word, make, size, front, where a person stands, flat `tops` with the room over each and the goods for them, `spots` where one thing hangs or lies, `fires`, the rooms that want it |
| `textures/` and the game files | not kept in the repository: `build.py` writes them again |
| `rooms/<slot>/room.json` | seven trial rooms and two street corners; their walls, tables, beds and held things are stand-ins and no part of the kit |
| `pictures/` | one picture of each shape in its four makes, one of each room; `seen.json` has what the readers said |

## How to make and check it

```
NIFLY=<the built nifly> python cities/dressing/build.py    # 332 models, 426,732 triangles
python cities/dressing/count.py                            # 332 models, and no line with a fault after its counts
python kits/core/lite/cost.py dressing                     # nothing placed, inside the limits
python tools/register.py check                             # no fault that names dressing
python tools/handover.py check dressing                    # 92 pictures, every one read
```

## Cost

- Four sheet pairs of 1024 in all, one for each make. Every piece wears one sheet, so fixed pieces of one make that stand close together join into a single draw.
- 70 to 3,410 triangles a piece, most of them 600 to 2,000. Over 2,500 are the wide barrel stand (2,889 to 3,410), the wide herb drying frame (to 3,230), the net rail, the wide shelf runs in the Argonian make, the clothes line, the shavings and the offering stand. Draws bind the frame rate and not triangles (`docs/cost.md`), so they keep their round staves and their herbs.
- Nothing here moves. Candles carry a `fires` row for the flame and no more.

## Things to know when furnishing

- The back of a piece is at y = 0 and its front looks to -y. A hung piece has the height of its lowest part in `hang`.
- Shelves run on from one another: a first shelf, as many repeating middles as fit, then the end. The reed fence does the same.
- A tool board shows where each tool hangs; its `spots` give the place and the tool, for the held one.
- The herb bunches hang from the hook rails or by themselves from any hook over 1.95 m.

LEFT
