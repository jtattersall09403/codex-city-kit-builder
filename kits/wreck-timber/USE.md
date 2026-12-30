# Wreck timber: how to build with it

Houses that were ships. Every hull is cut from one set of lines (`kits/core/lite/hull.py`), outside and inside, so a room always fits its shell.

```python
import sys; sys.path[:0] = ['kits/wreck-timber', 'kits/core']
from wt_fit import *                    # wt_parts and wt_stock come with it
L = LUGGER(); z = .55                   # a hull, and how high her turned rail stands
m = shell(L, KIN, [porch_hole(L, 2.4, z)]); pose(m, math.pi, at=(0, 0, z+float(L.top(0))))
```

Paint the sheets once: `python kits/wreck-timber/wt_stock.py cities/<city>/draft/maps`. Ten sheets, of which a hull wears two to five.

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
| Rooms | `inside`, `hull.ceiling`, `hull.beams`, `curb`, `post`, `ladder`, `bars`, `sand` |
| Fittings | `bunk`, `hammock`, `stove`, `chart_table`, `shelf`, `locker`, `counter`, `armrack`, `irons`, `cords`, `ceiling_table` |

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

A hull house 14,000 triangles, a great ship 35,000 in six models, a hulk with its tent 14,000, a room's shell 6,000 to 12,000. `python cities/show-wreck-timber/build.py` makes all five scenes in 45 seconds.
