# Wild Deep: how to build with it

Caves, caverns, sinkholes, cliffs and burrows of every country, and the building of three peoples: the Mine-Burners, the Spray-Folk and the Sarpa. The scenes in `cities/show-wild-deep` use every part and are the examples to copy.

## Rock

`kits/core/lite/hollow.py` carves any plan out of living rock. Say the block of rock, then in this order: ports, what is carved, what is added, `pad` for furniture, `cut`.

| Call | What it gives |
| --- | --- |
| `H.way(points, size)` | A passage. Sizes: `crawl` 1.7 by 1.9 m, `walk` 2.6 by 2.9, `wide` 4.8 by 4.0, `great` 9.6 by 7.5, or your own (wide, high), one for each point if you like |
| `H.room(at, half, high, bed, shape)` | A chamber; `bed(x, y)` lays its floor: a river, a pool, a shore. Shapes `DOME`, `LOW`, `BELL`, `JAR` |
| `H.shaft`, `H.spiral` | A hole to the sky, and a ledge that winds round it |
| `H.shelf(points, wide, arch)` | A ledge, a ramp, or with `arch` a bridge |
| `H.cliff`, `H.sky` | A cliff that takes holes and houses; the land over a cave |
| `H.block`, `H.pillar`, `H.drape`, `H.stone`, `H.air` | Fallen blocks, dripstone, or any shape of your own |

`deep.py` has five countries: `JUNGLE`, `LIME`, `SEA`, `BURNT`, `CLAY`. Each says how its rock breaks, its sheets and its colours. `replace(C, tint=...)` makes a sixth without a new sheet.

**The snap rule.** An end said with `H.port(at, out, size)` is cut to a ring of points that every end of that size shares. So `deep.run(C, 4 or 8, size, turn=0, 45 or 90, rise=0 or 2)`, `deep.fork`, `deep.end` and `deep.chamber(C, long, wide, high, ways=[...])` join one another, and join a cave that was carved whole. `dark` in `cities/show-wild-deep/jungle.py` closes an end with a door. All of them joined, in three countries of rock: `cities/show-wild-deep/progress/pieces.jpg`, drawn by `pieces.py` beside it.

**What a body meets.** The carver writes the solids too, and a floor that runs under another floor has its own. A room (`cell=None`) has them no higher than its drawn floor, so furniture stands on it.

## What grows and lies in it: `growth.py`

`rootfall` (roots that braid and flare at their foot), `figtree` (an old fig over a hole), `crawl`, `log`, `creeper`, `mosslocks`, `tufts` and `grass`, `caps` (glowing, .3 to 1.9 m), `shelves`, `icicles`, `straws`, `drapery`, `crystals` and `crust` (any colour), `egg` (lit or dark), `arc`, `nest`, `plumes`, `castskin`, `talus`, `stones`. Each asks the rock where it is, so nothing hangs in the air. Fire in rock is `fissure`, a ribbon that runs over the drawn wall and forks; a thin place in black glass is `thinplace`. Rock furred with light is a sheet, laid by `pick=` when the rock is cut (`cities/show-wild-deep/jungle.py`, the burrow).

`made(M, name, at, yaw, tall)` lays a sculpt: `bole` (a trunk of black glass), `roots`, `twigs` (a nest), `mossy` (river stones), `forge`, `pans`, `chimney`, `rubble`, `column`, `drips`, `eggs` (a storm beast's nest), `clam`. `dead(pose)` is a traveller under lime: `shields`, `kneels`, `slumps`, `robed`. A defining piece of your own is made the same way, by [materials and methods](../../docs/materials-and-methods.md), "A piece from a sculpt".

What a player may take has its own small models: `glowbud`, `fallen` (feathers) and the kelp bunch, with their rows in `items.json`.

## Water

The kit makes what holds the water and none of the water. Each pool, run and fall is said once in its space (`s.water`, `s.falls`), and `mkscenes.py` writes them to `docs/identities/wild-deep/water.json`.

## The peoples: `peoples.py`

- **Mine-Burners**: `headframe`, `gallery` (any length; posts under it; open bays), `trunk` (black glass, 5 to 12 m), `kiln`, `portal`, `rail`, `ore_cart`, `slagheap`, `lamppost`, `stump`, `wallshelf`, `shards`, `hidedrop`.
- **Spray-Folk**: `clam` (4, 6 or 8 m), `hull` (stern or bow), `plankwalk`, `prop`, `earshells`, `chartshell`, `netswag`, `shellstring`, `bunk`, `capstan`, `anchor`.
- **Sarpa**: `roost`, `wing`, `featherpole`, `perch`, `ropebridge`, `hangladder`.

`gallery`, `hull`, `clam` and `roost` take `inside=True` for the room behind the same front.

## Furnishing: `furnish.json` and `households.py`

Each people has its look, colours, habits, what it never has, its pools of loose things by id and its groups of furniture. `households.lay(space, people, group, id, seed, ...)` writes the rows. Another seed takes other things from the same pools.

## Eight outlines

1. **Jarecai**: five `gallery` pieces at five heights stepping up a slope, one `headframe` at their head.
2. **Kharaxos**: two `headframe`s with wheels of 3 m side by side, no gallery, kilns at their feet.
3. **Glasswood**: a dozen `trunk`s of black glass standing alone on bare clay.
4. **Seafalls**: two stacks of `clam` and `hull` either side of a fall.
5. **Winged Rock**: one pillar with a pair of `wing`s as wide as a field.
6. **Medusa Fig**: nothing above ground but a tree; `LIME`, `drapery` and `dead` below.
7. **Sawbeak Cliff**: a square white head of rock pierced like a flute, and a spiral shaft inside.
8. **Percar Scar**: one slab of crust tipped up on a flat black plain.

## Who else may borrow

Any underground place may use the carver: the workings of the Empire, the Kothringi's galleries, a wreck's sea cave. Ka-Asei and Hollow Tide Camp can take `hull`, `prop` and `plankwalk`; Old Goldseam and Ninth Shaft `headframe`, `rail` and `ore_cart`; Snakeskin Hollow and Inoio the burrow and `castskin`.

## Left for a place to make itself

The wasps' comb, the skull as large as a headland, the crocodile's backbone, the stair in a tusk, the wall of beads, the hollows in the shape of bodies, and the soldiers caught in glass. A sea cave with an arch to the sea and jammed ships is not in a scene: carve it with `SEA`, `cliff` and `way`, and take its timber from the wreck kit. Puzzles, traps and machines are not made: every chamber leaves a flat floor for them (`H.pad`).
