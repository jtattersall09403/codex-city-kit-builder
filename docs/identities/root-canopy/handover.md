# Root-canopy: paused on the owner's word, 1 January 2027, 18:50 UTC

The kit is **not finished**. It builds strictly, every model is inside its limit, it is exported, and its furnishing and loose things pass. The look does not: no scene or room has reached 95 for the whole and for the mean of its squares. Nearest are TrunkHall (94 / 92.8), StemLodging (92 / 93.7) and HungGuest (92 / 92.9); furthest are the root road (60 / 54.2) and the white hall (74 / 71.8). The register's three rows stay `in work`, and no row of `studies.json` says `passed`. Start again only on a newer order in `orders.md`.

## Where each stands

Whole picture / mean of its squares, each by a fresh reader, kept in `studies/close/`. Readers of one picture differ by several points. Two rooms read a second time today gave 92 after 93 and 91 after 93. After more work on them, fallen-tree went from 85 to 81 and three-caps from 85 to 78 with other readers.

| Scene or room | Start of 30 December | End of 30 December | Latest |
|---|---|---|---|
| TrunkHall | 88 / 86 | 91 / 89 | 94 / 92.8 |
| StemLodging | 82 / 81 | 90 / 89 | 92 / 93.7 |
| HungGuest | 74 / 74 | 89 / 90 | 92 / 92.9 |
| TrunkHouse | 88 / 80 | 89 / 87 | 92 / 91.1 |
| MinderLodge | 73 / 68 | 90 / 90 | 91 / 90.8 |
| HungFamily | 72 / 68 | 86 / 87 | 91 / 90.4 |
| egg-bank | 82 / 86 | 90 / 92 | 90 / 92.5 |
| EggGallery | 70 / 66 | 88 / 87 | 90 / 90.2 |
| SedgeLodge | 76 / 71 | 89 / 89 | 90 / 89.8 |
| wardens-camp | 76 / 74 | 90 / 88 | 90 / 88.0 |
| tapped-root | 68 / 69 | 89 / 85 | 86 / 86.0 |
| fallen-tree | 80 / 68 | 82 / 83 | 81 / 84.3 |
| three-caps | 70 / 62 | 84 / 80 | 78 / 73.8 |
| crown-village | 55 / 46 | 73 / 72 | 76 / 73.2 |
| GillHall | 70 / 65 | 68 / 65 | 74 / 71.8 |
| RootRoad | 45 / 33 | 61 / 55 | 60 / 54.2 |

RootRoad read 73 / 71.3 at 18:02 from further back in the road. The reading after it was of a nearer place to stand, where the last arch filled the picture.

**Changed since its latest reading, so unread:**

- **RootRoad**: the last arch is now a bundle of fifteen thin roots, moss lies on the braid, the pools are sunk in dug earth, the sap is more golden, and the place to stand is half a metre back.
- **GillHall**: fluted pillars, finer veins, brackets with a lip, twice the caps, no bracket below head height (the slab the reader marked 50 is gone), cracked wet floor, paler threads.
- **HungGuest, HungFamily, MinderLodge**: their walls are now the shared osiers (`cover.osiers`). The beds and hammocks were made again too.
- **The other rooms and all scenes outdoors**: beds, hammocks, washing line, traps and shelves; the bank and boat at tapped-root; the fence, fish rack and spit at the egg bank; ropes in the village. And none of the latest readings but those of the root road and the white hall had the list of stand-ins, so beds, jars and shelves that are the game's own were marked down in them.

## Start here

```
pip install -r requirements.txt
# build libnifly.a from ousnius/nifly at 108d7d6 as targets/skyrim-se/compile.sh does; export NIFLY=<nifly>
python cities/show-root-canopy/build.py                          # strict, all scenes. Read its last line: "N models written"; over a limit it writes nothing
LOOSE=1 python cities/show-root-canopy/look.py root_road:3       # one view, 60 to 80 seconds: run it in the background and check the picture's time
LOOSE=1 python cities/show-root-canopy/build.py rootroad; python cities/show-root-canopy/wide.py root-inside    # the study's own view at 2560, for tools/closeup.py
python tools/export.py push show-root-canopy                     # from a clean tree
```

- A changed painter: `rootkit.paint(["RooSap"])` first, then build.
- Views: `root_road:3`, `gill_hall:0`, `trunk_hall:1`, `egg_gallery:1`, the other rooms `:0`, scenes by name (`three-caps:0`).
- Readings: `closeup.py cut`, and only then start the reader. Give it the stand-ins of its picture: every piece and loose thing named in `cities/show-root-canopy/draft/rooms/<room>/room.json` is the game's own and drawn plain.

## What is left, worst first

The order in force before the pause: the root road, the white hall, then the scene nearest to 95, one at a time. Within three points of the bar, three readings, and the middle one kept.

| Where | What is named, or plain to see | The cure to try | What has failed |
|---|---|---|---|
| RootRoad | Read it first. The sap over the last arch hangs from a bar too straight and stands off the wood; drips all club-shaped; the bays behind bare | `sap.curtain` on a line that follows the arch's own bark, its top let into it; strings of unlike thickness in `sap.drips`; jars and a bench behind the hurdles | One displaced wall (52 through four rounds); pipes with painted grain; great lumpy roots close to the eye; bright pastel sap, lava veins, tar-dark sap |
| GillHall | Read it. Roof leaves still hang in disorder; pillars lean in a twist; wall reads as plank | Ranks that run one way, each leaf lapping the next; take the sway out of `relief`'s warp for these pillars; a mottled flesh sheet for the wall | Fibre sheets on gills; tiers of curled leaves; bold white veins |
| crown-village | Few ropes and lashings on the boughs, small lamps, plain trunk door, fungus steps | Wound rope in `crown.boughs`; larger lamps in rope cradles | Vines under the deck, out of the view |
| three-caps | Roots like straight horns, log end bare, stem bark, shallow gills | `cords.cord` and `cords.braid` for the roots; `gills.leaf` under the caps; thick rounded treads | A longer veil |
| fallen-tree | Bark plates shallow, moss a flat tint, repeated root forks | `cords.coat` along the top; deeper plates; `cords.hair` in the root plate | |
| tapped-root | Bank in even bands, no fringe of rootlets, stump's end grain | `cords.hair` along the lip; crumbled earth | Roots laid on the slope |
| wardens-camp, egg-bank | Spit, tripod and embers; rush trough, rope coils; arch without vines | A visible flame bed; `cords.vines` on the arch | Loose blades at hems |
| SedgeLodge, EggGallery | Hammocks stiff, traps thin; no branching rootlets or bones | `cover.rushes` has not been tried here; `cords.hair` from the slanting root | |
| The woven rooms | Bedding with hard edges, stacked fringes of pelt | Look at the beds as they now are before changing them | Paler cord |
| TrunkHouse, StemLodging, TrunkHall | Empty wall by the hearth, hearth plain; bare bench tops; few handled tools on the shelves | More `goods` rows on those tops, a bow and a basket on the wall | Straw on the floor |

## Owed by this lane besides the look

- **Own pictures square by square** (`tools/ownlook.py`) has been run for no scene.
- **The walk**, by `tools/handover.py check`, after the last build. Look at each before curing it: the check walks the collision, not the picture.
  - RootRoad, a foot falls through the moss and sap laid on the hall's floor: `ARGRcnKnotCarpet` (273 points), `ARGRcnKnotFit` (80), `ARGRcnKnotSap` (68), `ARGRcnKnotMossPads` (33), `ARGRcnKnotBraidMoss` (20). The carpet of moss is new today and has no solid of its own. `ARGRcnDeadLoop` hangs in the way at (0.0, 36.5, -3.9).
  - EggGallery: `ARGRcnNestFloor` (8). TrunkHouse: `ARGRcnTrunkHouseIn` hangs in the way at (2.5, 0.5, 3.2).
  - Outdoors, solids wider than what is drawn: `ARGRcnVilHungWest`, `ARGRcnVilHungEast`, `ARGRcnEggMinderBall` and the ground beside it.
- **The layout**: no fault of stairs or headroom. Two things float: a part of `ARGRcnFalTrunkMats` at (104.0, -206.1, 2.9), 0.11 m off, and the peg rod in `ARGRcnSedgeLodgeIn` at (0.3, 2.5, 1.6), 0.10 m off.
- **The sitting is old**: the pictures in `cities/show-root-canopy/progress` were taken before the work of the last two days, so its `broken` lines describe earlier builds. Take a new one before curing from it.

## What others can use

On main: cushion moss, bark, hewn wood, fungus flesh, earth, and the veined flesh of gills and fins (`root.membrane`). Ready in the kits, with rows in their `USE.md`: `cords.py` (roots as solids, braids, hair roots, moss as a skin) and `gills.py`.

`kits/root-and-sap/items.json` holds the hung harvests that need models and records; `water.json` holds the rows of sap for the water lane.

## Decisions, and why

- **One trunk for three kits, eight sides, one storey of 3.2 m**: any deck, stair, door or floor fits any trunk.
- **Every piece of the root road ends in the same ring** (3.5 m wide, 3.05 high), so any piece follows any other.
- **The egg-minders live in a woven ball and the Wardens in a long thatched lodge**, so that the two peoples can be told apart. The Wardens' roof ends in an upright sheaf: a bent horn read as Nordic.
- **Outdoors, a lamp within 8.4 m of a lit fire or lamp glows and gives no light** (`build.py`).
- **Blades, twigs, moss and hair roots are models of their own**, left out of the corner shade, which turns them black (`BLADES` in `build.py`).
- **What stands within a yard of the eye is a solid** with its furrows in its shape; what is behind it is coarse and dark.
- **No generated pictures**: the sixteen studies are the bar.

## The checks, as last run

After the last build, at commit eac5f738:

- `build.py`, strict: 267 models written, none over its limit. The heaviest view outdoors costs 395,275 triangles of 404,000.
- `tools/export.py push`: 355 models and 64 other files, 267 MB, on `export/show-root-canopy`, made at eac5f738.
- `tools/loose.py check` and `tools/furnished.py check`: nothing found. The build itself still prints small notes outdoors: the log nobody can sit on at the root road, a counter, jar and jug in the village, two things at the egg bank standing 0.1 to 0.3 m into what is built.
- `tools/register.py check`: nothing about these three kits. Their score in the register is 83.9, the mean of the lower figure of fifteen scenes and rooms; the Wardens' camp is part of the egg bank's scene and is not counted there.
- `tools/solved.py check`: nothing about these three kits.
- `tools/handover.py check` and `tools/studied.py check`: do not pass, for the studies, the walk, the floats and the old sitting above.
- `tests/`: the whole suite was not run.
- Spent: 224.49 dollars.
