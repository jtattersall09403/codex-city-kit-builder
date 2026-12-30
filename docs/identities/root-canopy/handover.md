# Root-canopy: handed over, 30 December 2026, evening

The kit is **not finished**. Everything but the look passes its checks. The bar for the look is 95 of 100 against each study, for the whole picture and for the mean of its squares (`docs/studies.md`). No scene or room is there: the best is TrunkHall at 89, the worst RootRoad at 48, and the average is 77. So nothing is exported or merged into main, and the register's three rows stay `in work`. `tools/studied.py check` and `tools/handover.py check` fail on that.

## Where each stands

Whole picture / mean of its squares, each by a fresh reader. Two readers of the same picture differ by up to about 5, so a change smaller than that says little.

| Scene or room | First scored reading | Fifth, the last |
|---|---|---|
| RootRoad | 45 / 33 | 48 / 36 |
| crown-village | 55 / 46 | 68 / 65 |
| three-caps | 70 / 62 | 73 / 64 |
| GillHall | 70 / 65 | 73 / 70 |
| wardens-camp | 76 / 74 | 76 / 72 |
| tapped-root | 68 / 69 | 76 / 75 |
| fallen-tree | 80 / 68 | 77 / 72 |
| EggGallery | 70 / 66 | 78 / 76 |
| TrunkHouse | 88 / 80 | 81 / 76 |
| SedgeLodge | 76 / 71 | 81 / 77 |
| MinderLodge | 73 / 68 | 81 / 78 |
| HungFamily | 72 / 68 | 81 / 80 |
| HungGuest | 74 / 74 | 84 / 84 |
| egg-bank | 82 / 86 | 85 / 84 |
| StemLodging | 82 / 81 | 87 / 85 |
| TrunkHall | 88 / 86 | 89 / 85 |
| **Average** | **73 / 69** | **77 / 74** |

After the fifth reading these were changed and **not read again**: the Wardens' camp (three poles over the fire, straw, coils of rope, a hide in the lodge's door, no bar over the hearth) and the fence round the young Hist, now woven. The readers' words for every square are in `studies/close/*.json`.

## Start here

```
pip install -r requirements.txt
git clone https://github.com/ousnius/nifly (at 108d7d6), build libnifly.a as targets/skyrim-se/compile.sh does; export NIFLY=<nifly>
python cities/show-root-canopy/build.py                        # all five scenes, one to two minutes. Read its last line: "N models written", or nothing was
python cities/show-root-canopy/look.py root_road:3             # one room, one view, half a minute; egg-bank:0,1 for a scene
python tools/explore.py show-root-canopy --all                 # packs the scenes; without --all the long trunk is left as it was
python cities/show-root-canopy/wide.py [study ...]             # each study's own view at 2560 pixels, for tools/closeup.py; two minutes for all
```

A changed painter: `rootkit.paint(["RooStrand"])`, then build. One model over its cost stops the whole write, and the pictures then show the build before.

## What moved the scores, and what did not

- **A wrong surface on a good shape** cost most. Withies wore chair caning; with bark on them three rooms rose by 6 to 12 at once. Bark, hewn wood, fungus flesh and earth were repainted next, and are on main.
- **A thing seen from the wrong place.** The village and the hall of the braid are now seen from where their studies are.
- **More things strewn about did not help**, and pale straw on floors was marked down each time.
- The lessons, a row each: `cities/show-root-canopy/lessons.md`.

## What is left, worst first

| Where | What the readers name | Owner |
|---|---|---|
| RootRoad | The jambs of the round mouth are straight posts: they need roots that flare into the floor, moss and rootlets. Pools need a rim and depth; columns should fork into the roof; the wall of sap and a basket show through the gap in the braid | `road.chamber`, `sap.pool`, `sap.glaze`, `rooms.root_road` |
| crown-village | The root stair is a straight slab with block treads; no struts seen under the deck; thin bridge ropes; no ropes or lashings on the limbs; lanterns all of one make | `roots.ramp`, `decks.ring`, `decks.bridge`, `crown`, `village.basket_lamp` |
| GillHall | Gills are thin sheets with a sawtooth hem; brackets are flat discs; the floor wants fine pale twigs and wet hollows | `fungus.ceiling`, `fungus.shelf`, `fungus.twigs` |
| three-caps | Stair treads thin and its rail like wire; log ends blunt; shallow gills and no torn veil; nothing by the door | `decks.winder`, `trunk.lay`, `fungus.cap`, `caps.py` |
| tapped-root | The way in is a shallow blank recess: the ground closes it after three metres. The bank has no overhanging lip | `rootroad.ground`, `road.mouth` |
| fallen-tree | The awning reads as flaps with gaps; canoe bare inside; fungus all of one shape | `fallen.py`, `works.canopy`, `works.boat` |
| Woven rooms | Smooth bedding, drawn-looking zigzags, few lashings, leaf bunches like cards | `hung.py`, `herbs.py`; the pallet is the shared reed pallet |
| Sedge lodge | Bare floor, thin fish traps, no pot over the fire, ribs not lashed | `lodge.py`, `rooms.sedge_lodge` |
| TrunkHall, StemLodging, TrunkHouse | Half-empty shelves and benches; roof hatch flat; hides seen as flat | the rooms' `goods` rows, `cell.py`, `trade.stretched` |

## Decisions, and why

- **One trunk for three kits, eight sides, one storey of 3.2 m**: any deck, stair, door or floor fits any trunk, and a round room has flat walls that furniture stands against.
- **Every piece of the root road ends in the same ring** (3.5 m wide, 3.05 high), so any piece follows any other.
- **The egg-minders live in a woven ball and the Wardens in a long thatched lodge**, so that the two peoples can be told apart.
- **The Wardens' roof ends in an upright sheaf.** A bent horn read as Nordic.
- **Outdoors, a lamp within 8.4 m of a lit fire or lamp glows and gives no light** (`build.py` does it).
- **Inside a woven room the weave is a model of its own**, as are furs, moss, twigs and blades: each keeps its model under the limit, and blades and twigs are left out of the corner shade, which turns them black.
- **No more generated pictures** (the owner, 30 December, evening): the sixteen studies are the bar.
