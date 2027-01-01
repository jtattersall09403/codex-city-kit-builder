# What each lane takes from the surfaces lane

Merge main, make the changes below, paint the sheets again, build, draw. Each is a word or a line, and `python tools/solved.py check show-<lane>` names every place that still lacks it, by file and line. What stays plain on purpose says why under `plain` in `materials.json`.

| Surface | Change this | Into this |
|---|---|---|
| **Timber and boards** | `craft.Stock(NAME, wood.rows(), wood.METRES)` | `craft.Stock(NAME, wood.rows(), wood.METRES, hewn=1.)`: .6 for house work and furniture, 1 for frames and decks, 1.5 for wrecks. Every beam, board and deck you already lay changes with it. Paint the sheet at `n=2048`; squared posts want `wood.Wood(tool='hewn')`, never `'adze'`, whose marks read as rings |
| **Joinery** | Posts, rails, gables, newels, bed legs and shelf edges that just stop | `joinery.finial`, `balustrade`, `bracket`, `moulding`, `tenon`, `peg` (`kits/core/lite/joinery.py`). Choose one family of outlines for each people, or give your own: an outline is a list of (height, radius) |
| **Thatch** | `fibre.stock(NAME)` | `fibre.stock(NAME, coat=True)`, and its sheet painted at 2048 through `strand.shag(c, h, s, a, straw, hem=strand.FINE)`. Age, mending and moss are arguments of `reed.coat`; `thatch_roof` lays the ridge and the gables' rolls by itself. Say `fine=False` for a roof nobody comes within 15 m of |

**What it costs.** A hut's roof of 41 square metres goes from about 1,400 to 9,700 triangles, a beam from 28 to about 80, a board from 10 to about 25. Count the view afterwards (`python kits/core/lite/cost.py show-<lane>`), and turn far roofs to `fine=False` first.
