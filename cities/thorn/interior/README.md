# The rooms of Thorn

A room stands behind every door a player can open: 91 interiors, about 255 rooms, 130 door pairs. Each room is made to the
footprint, storeys, windows and doors that `cities/thorn/buildings.json` gives its building, so nothing here is on a grid.
Shapes and helpers come from `kits/core/lite` and `kits/core/sheets`. Colours, bands, arches, ceilings and signs are Thorn's own.

## Make them

Run these in this folder with the kit's Python. Each works on every cell, or on the cells named after it.

| Command | What it does | Time for all, 4 cores |
| --- | --- | --- |
| `python palette.py` | paints the sheets whose recipe changed | 9 s for two sheets |
| `python plan.py` | fits rooms, stairs and doors to the buildings and lists what does not fit | 15 s |
| `python export.py` | writes models, textures, placements, `../rooms/*.json` and [BUDGETS.md](BUDGETS.md) | 40 to 60 s |
| `python leaks.py` | fires rays from inside each room and finds where the game would draw nothing | 30 s |
| `python checks.py` | holds each room to `docs/rooms-for-furnishing.md` | 30 s |
| `python walk.py` | walks every room in its own collision, from each door to every point, and runs the furnishing check on it empty | 15 s |
| `python build.py Canal02 --view all` | pictures of a room | 10 to 20 s |
| `python plans.py` | measured plans of every storey | 20 s |

## Where to change what

| File | Owns |
| --- | --- |
| `plan.py`, `sites.py` | which rooms a building has, the stairs, the doors between rooms, halls with a gallery, a dome or two storeys of height |
| `shells.py` | the eight ways of building (`STYLE`): walls, floors, ceilings, stairs |
| `form.py` | the edges light catches: cut stones, cornices, worn steps, hewn beams, eased boxes |
| `fittings.py`, `signs.py` | built-in things: hearths, counters, niches, cages, piers, lanterns, and each building's own wall |
| `programme.py` | what each building is for, its look, and what each room must hold (`HOUSE`, `VARY`) |
| `people.py` | who lives in it and whose each bed is, from `../programme.json` |
| `ship.py` | the inside of the Saltrice Queen |
| `palette.py` | the 15 texture sheets and the uses that share one by tint (`ALIAS`) |

## The eight ways of building

| Name | Where | What marks it |
| --- | --- | --- |
| `dres` | most stone homes, Saint Roris | cream limewash over a dressed foot, stepped fret, pointed arches, ribbed vaults |
| `civic` | palace, Vicecanons, three homes | painted wine frieze and painted beams, or a tinted plaster in the homes |
| `velothi` | the conclave, votives, Canal21 | block walls, tile bands, lattice glass |
| `tile`, `timber` | quayside houses, Ulvarys, the ship | panelled foot, hewn posts and beams, teal collars |
| `reed` | stilt houses | woven walls, lashed poles |
| `imperial` | fort, old keep, the Nine | grey stone, round arches, tile floors |
| `tsonac` | the Stone Market | old basalt with teal glyphs |

## What a room promises the furnishing

Rooms are delivered empty of loose furniture. `../rooms/<name>.json` says who lives there and who built it, the uses with
the wall or floor kept for each, whose each bed is, the lights, the routes and the door pairs. `../rooms/solids/<name>.json` holds its solids. `checks.py` prints every
room that falls short of a size in `docs/rooms-for-furnishing.md`.

What we learned on the way is in [lessons.md](lessons.md).
