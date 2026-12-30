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
| `python export.py` | writes models, textures, placements, `../rooms/*.json` and [BUDGETS.md](BUDGETS.md), then furnishes each room | about 5 min |
| `python furnishing.py` | furnishes the rooms again from their records, only those whose code or room changed | about 4 min |
| `python furniture.py` | measures our own furniture again; `--show out.jpg "dres bed" loom` draws the pieces named | 5 s |
| `python leaks.py` | fires rays from inside each room and finds where the game would draw nothing | 30 s |
| `python uses.py` | what every building gives the player, whose it is and whether its door is open by day: the one table (`USES`), written to `../USES.md` and into each room's record as `gives` and `purpose` | 2 s |
| `python beds.py` | measures by rays that every fire lies on its bed and inside the rim | 1 min |
| `python backs.py` | finds every face that shows somebody standing in a room, or round a piece of furniture, its back, which the game does not draw | 2 min |
| `python checks.py` | holds each room to `docs/rooms-for-furnishing.md` | 30 s |
| `python walk.py` | walks every room in its own collision, from each door to every point | 15 s |
| `python build.py Canal02 --view all` | pictures of a room; `--furnished` adds its furniture and loose things | 10 to 20 s |
| `python full.py` | how much of each floor and wall stands under furniture, beside the middle room of its kind (`full.json`) | 1 min |
| `python fuller.py` | brings a room to that middle: one more working part of its own life at a time, and nothing that shuts a way. Run it again and it first takes out what it put in | 12 min |
| `python furnishing.py --keep` | stamps the rooms as they stand. **Run it after any change to the table or the furnishing code and before `export.py`**, or the export fits the changed rooms afresh | 1 min |
| `python pictures.py` | one sheet an interior, each room once, for its reader (`../progress/rooms`); `--record` writes their rows for `tools/handover.py` | 90 min |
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
| `furnishing.py` | how a room's needs become furniture, and the search for places the furnishing check accepts |
| `trades.py`, `households.py`, `groups.py` | what each trade needs at its bench; what is different about each household; whole groups for the larger rooms |
| `furniture.py` | Thorn's own furniture: 106 pieces, modelled, measured into `kits/core/furnish/made/thorn.json` and exported as `Furniture...` models |
| `own.py` | whose hand made a room's furniture (a Dres joiner, a marsh family, the watch, the city's halls) and which made piece answers a word of the table |
| `dress.py` | what fills a room once its needs stand: stores, hangings, things along the walls |
| `full.py`, `fuller.py` | how full a room is, and what brings it to the middle of its kind (`LIFE`: the parts of each life, its commonest first) |
| `goods.py`, `loose.json` | where each loose thing would lie, for our pictures; the game's own are laid from the `goods` rows |
| `dressed.py` | our pictures of a furnished room. Our own pieces are as exported. Held pieces and loose things are stand-ins at their measured size |
| `worklog.py`, `worklog.json` | the work log, `../progress/WORKLOG-ROOMS.md` |
| `ship.py` | the inside of the Saltrice Queen |
| `palette.py` | the 16 texture sheets and the uses that share one by tint (`ALIAS`) |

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

## Furniture

Each room is furnished by the code that built it. `../rooms/furnish/<name>.json` says what stands where, by relation to a named part of the room,
with its owner and the reason it is there. A thing takes the first place on its list that `kits/core/furnish/check.py` accepts. If it then shuts a
way, it moves on to its next. A needed thing that finds no place gets a second search once the room is settled. The room's record then follows its
furniture: a bed that moved takes its reserve, its use and its waking spot with it.

- `../rooms/<name>.json`: who lives there and who built it, uses, whose each bed is, fires, daylight, routes and door pairs.
- `../rooms/solids/<name>.json`: the room's solids.
- `fires`: one row for each hearth, stove, oven, forge, fire pit and lamp ([fire](../../../docs/fire-kit.md)), written by `fittings.py` `burn`.
- Jars, baskets, barrels, food, arms and tools are never modelled here. A player expects to take them, so they are the game's own.
- `wants`, in a room's furnish file: pieces the shared table does not have yet.
- `checks.py` prints every room that falls short of a size in `docs/rooms-for-furnishing.md`.

What we learned on the way is in [lessons.md](lessons.md).
