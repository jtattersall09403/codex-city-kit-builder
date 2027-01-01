# What each lane takes from the surfaces lane

Merge main, make the changes below, paint the sheets again, build, draw. Most are a word or a line, and `python tools/solved.py check show-<lane>` names every place that still lacks one, by file and line; the export stops on it too. What stays as it is on purpose says why under `plain` in `materials.json`. Pictures and costs: [solved materials](../../solved-materials.md).

| Surface | You have | Change it to |
|---|---|---|
| **Timber and boards** | `craft.Stock(NAME, wood.rows(), wood.METRES)` | `craft.Stock(NAME, wood.rows(), wood.METRES, hewn=1.)`: .6 for house work and furniture, 1 for frames and decks, 1.5 for wrecks. Every beam, board and deck you already lay changes with it. Paint the sheet at `n=2048`; squared posts want `wood.Wood(tool='hewn')`, not `'adze'`, whose marks read as rings |
| **Joinery** | Posts, rails, gables, newels, bed legs, shelf edges that just stop | `joinery.finial`, `balustrade`, `bracket`, `moulding`, `tenon`, `peg`. Choose one family of outlines for each people, or give your own: an outline is a list of (height, radius) |
| **Thatch** | `fibre.stock(NAME)` | `fibre.stock(NAME, coat=True)`, its sheet painted at 2048 through `strand.shag(c, h, s, a, straw, hem=strand.FINE)`. `thatch_roof` lays the ridge and the gables' rolls by itself. Age, mending and moss are arguments of `reed.coat`; `fine=False` for a roof nobody comes within 15 m of |
| **Sacking** | `wares.sack`, `wares.pile`, bags of your own | `drape.sack`, `laid`, `stack`, over one sheet of `sheets/weave.py` |
| **Beds, blankets, curtains, throws, cushions** | Functions of your own, slabs | `drape.bed`, `curtain`, `over`, `cushion`, in your people's dyes (`col=`, `stripes=`). It is the same sheet as the sacks: one draw |
| **Hides** | A rectangle | `drape.hide` with a row of `sheets/beast.py`; `beasts.hide` stays right for a wall of bands |
| **Roots, creepers, overgrowth** | Tubes laid on a wall, `hand.root_mass` | `grown.overgrow` for a stretch of wall, `grip` for one root, `spread` for a tree's foot, `hang` under a roof. Bark is `root.strand()`; `climber.Look(deep=.55)` keeps leaf close to the stone |
| **Baskets** | `wares.basket`, lathed cones | `basketry.basket` in one of five forms, with `wares.heap` in it |
| **Ropes and ties** | `craft.bind`, as sleeves | Nothing to change: with `coat=True` on the rope's stock each tie slants, rides up and ends in a knot |
| **Hearths** | A ring of your own, no embers, no irons | `hearth.fire` or `ring`, then `crane`, `spit` or `trivet`, and `hearth.soot` for the hood and the wall. What they return is the row for `fire.py` |

**What it costs.** A hut's roof of 41 square metres goes from about 1,400 to 9,700 triangles, a beam of three metres from 28 to 64, a board from 10 to about 22, a made bed is about 2,000. Ties cost what they did. Count the view afterwards (`python kits/core/lite/cost.py show-<lane>`), and turn far roofs to `fine=False` first.

**Velothi and Ayleid (built in Codex)** take the same: timber and joinery, cloth and bedding, hearths, and for Velothi roots and hides.
