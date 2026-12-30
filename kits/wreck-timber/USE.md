# Wreck timber: how to build with it

Houses that were ships. Every hull is cut from one set of lines (`kits/core/lite/hull.py`), outside and inside, so a room always fits its shell.

```python
import sys; sys.path[:0] = ['kits/wreck-timber', 'kits/core']
from wt_fit import *                    # wt_parts, wt_dress and wt_stock come with it
L = LUGGER(); z = .55                   # a hull, and how high her turned rail stands
m = shell(L, KIN, [porch_hole(L, 2.4, z)]); pose(m, math.pi, at=(0, 0, z+float(L.top(0))))
```

Paint the sheets once: `python kits/wreck-timber/wt_stock.py cities/<city>/draft/maps`. Eleven sheets, of which a hull wears two to five. The plank sheets carry their own tarred joints and nails.

## The rule

- Hulls are sawn at frames, 1.2 m apart. Any cut takes the same face, deck and lining.
- `pose(mesh, roll, pitch, yaw, at)` lays anything over: keel up is `roll=pi`, a wreck's heel and slope are small angles. Its solids go with it.
- One door, 1.15 by 2.05. Walks 1.2 to 2.4 wide, at any height, turning at any angle.
- State is a setting. `lost(x, z, chance)` says which planks have gone, `broken` how many ribs, `worn` how many deck boards, `stump` a mast.
- A people is a `Set`: hull, trim, sail, pitch, paint, figurehead. `FREE` is tar and red, `KIN` is salt grey and blue. Make another with `of(FREE, ...)`.

## The pieces

| For | Calls |
|---|---|
| Hulls | `SKIFF` 7 m, `SMACK` 11.5, `LUGGER` 17, `SHIP` 31, `BARGE` 15, or `Lines(long, broad, deep)`. `shell`, `castle`, `stern`, `hull.face`, `hull.deck`, `hull.ribs`, `hull.planking` |
| Ways in and light | `porch` with `porch_hole`, `frame`, `leaf`, `skylight`, `pane`, `hatch`, `flue` |
| Footing | `plinth`, `cradle`, `slip`, `hung` with `drop` for its walls, `ribhouse`, `cask` |
| Rig | `mast`, `yard`, `shrouds`, `nest`, `sternlamp`, `figurehead`, `nameboard` |
| Shore | `walk`, `steps`, `bollard`, `capstan`, `anchor`, `cable_coil`, `netting`, `heap_net`, `garland`; jetties and boats are `works.jetty` and `works.boat` |
| On her sides | `port` with its lid open, propped or shut, `channel` with deadeyes, `fender`, `patch`, `barnacles`, `weedy`, `crust` |
| Rooms | `inside`, `hull.ceiling`, `hull.beams`, `curb`, `post`, `ladder`, `bars`, `sand` |
| Fittings | `berth` (made up, one or two high), `hammock`, `sideshelf`, `curtain`, `pegs`, `panels`, `keg`, `keg_counter`, `grating`, `stove`, `polerack`, `blockbin`, `ship_wheel`, `tackle` (blocks on a fall), `hangcoil`, `hung_fish`, `hung_herbs`, `chart_table`, `locker`, `counter`, `armrack`, `irons`, `cords`, `ceiling_table` |
| Beach and yard | `wrack` (the tide's line), `growth` (a mat of weed), `bale`, `staves` (any coopered tub or keg), `branch`, `crabpot`, `oars`, `stack_planks`, `sawhorse`, `tub` |

## In a room

- Say `back = lambda x, h: float(L.half(x, floor+h))-.12` once: how far her lining stands from the middle at each height. `sideshelf(P, back, x0, x1, heights, side)` cuts every board to it. Set `x0` and `x1` on ribs (multiples of 1.2). It gives back each board as a place to lay goods: reserve them all.
- A sling hangs from two irons, and each iron must be in something: `rib_at(L, x, z, side)` gives a rib's face; between beams, give the faces of two beams.
- A curtain has its own pole. `up` is how far over it the beam or rib is that carries it.
- A room's own panes take the day behind them: `of(P, glass=GD)`. A port cut outside is cut in the lining by the same `Hole`.
- Hung gear on `pegs` is rope, net, floats and lead line. Clothes, bags, cushions and tools that lie loose are items: a `goods` row lays them. `hung_fish` and `hung_herbs` are harvested where they hang (`items.json`). A lamp's panes take the stock `GL`, a flame behind horn.
- Leave the knees out over a run of shelves: say so in `hull.beams(knees=lambda x, side: ...)`, or a brace comes down through the boards.
- Lamps, goods and slings hang from what is built. If nothing is there, put a beam there first.

Furnish a room from [furnish.json](furnish.json): a group for each use, by people.

## Six outlines

1. **Acra-Tiin**: `SMACK` and `LUGGER` keel up side by side on `plinth`, rudders standing like fins, a `walk` of masts to the sea.
2. **Alten Corimont**: `SHIP` upright in a `cradle`, `castle` at both ends, a tall `mast` with a lamp, a wall set into her opened side.
3. **Marque Landing**: five `LUGGER` hulls in a line on one chain, `ribhouse` or `drop` on each deck, a name on each stern.
4. **Seafalls**: `stern`, bow and cabin lengths stacked on `walk` platforms, lights over lights. Use `hull.face` where each is cut.
5. **Capstan House**: the after third of a `LUGGER` on two runners, `capstan` and anchors before it.
6. **Wreck of the Salt Heron**: `shell` with `lost` true above the water and `ribs` whole: a comb of ribs over a sound lower hull. The Silt Bride is the same hull with `pitch` at a right angle.

## Left for a place to make

The diving bell, the great bow, the cased mast, the beached trunks, the hide sail and the straw man each belong to one place (`docs/identities/wreck-timber/requirements.md`). Caves are the wild-deep kit's. Puzzles and machines are left out: a hold's bulkhead doors, hatches and the capstan are where they would go.

## Cost

A hull house 21,000 triangles with its shell and weed, a great ship 80,000 in six models, a hulk with its tent 33,000, a wreck 60,000, a room's shell 6,000 to 26,000. Weed and barnacles are most of what a hull costs: ask for fewer points of `weedy` first. `python cities/show-wreck-timber/try.py <scene>` tells the cost and the furnishing faults of one scene in under a minute.
