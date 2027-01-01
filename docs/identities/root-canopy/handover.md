# Root-canopy: handed over, 30 December 2026, evening

The kit is **not finished**. The build, joints, loose things, furnishing, cost and the explorer's 20 doors pass; the look, the walk check and the last sitting do not (see "What `tools/handover.py check` still finds"). The bar for the look is 95 of 100 against each study, for the whole picture and for the mean of its squares (`docs/studies.md`). No scene or room is there: the best is egg-bank at 92, the worst RootRoad at 48, and the average is 78. So nothing is exported or merged into main, and the register's three rows stay `in work`. `tools/studied.py check` and `tools/handover.py check` fail on that.

## Where each stands

Whole picture / mean of its squares, each by a fresh reader. Two readers of the same picture differ by up to about 5, so a change smaller than that says little.

| Scene or room | First scored reading | Last reading |
|---|---|---|
| RootRoad | 45 / 33 | 61 / 55 |
| crown-village | 55 / 46 | 73 / 72 |
| three-caps | 70 / 62 | 84 / 80 |
| GillHall | 70 / 65 | 68 / 65 |
| tapped-root | 68 / 69 | 89 / 85 |
| fallen-tree | 80 / 68 | 82 / 83 |
| EggGallery | 70 / 66 | 88 / 87 |
| TrunkHouse | 88 / 80 | 89 / 87 |
| SedgeLodge | 76 / 71 | 89 / 89 |
| MinderLodge | 73 / 68 | 90 / 90 |
| HungFamily | 72 / 68 | 86 / 87 |
| wardens-camp | 76 / 74 | 90 / 88 |
| HungGuest | 74 / 74 | 89 / 90 |
| StemLodging | 82 / 81 | 90 / 89 |
| TrunkHall | 88 / 86 | 91 / 89 |
| egg-bank | 82 / 86 | 90 / 92 |
| **Average** | **73 / 69** | **84 / 83** |

Two went down as whole pictures, TrunkHouse and fallen-tree: another reader, and no cure of theirs that showed.

**Changed since its last reading:** nothing. Egg-bank and wardens-camp were read once more at the very end, as they now stand; the other fourteen stand as the fifth reading saw them. Part of what egg-bank and wardens-camp gained is that bare ground is no longer counted: that is the owner's rule, and it was not in the readers' notes before. The other four outdoor scenes have the note now and were not read with it.

The readers' words for every square are in `studies/close/*.json`. A reader keeps the box of an earlier look unless told to find it anew: when something is added or moved, say so, or the new thing is cropped out and marked missing.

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

| Where, and its lowest squares | What the readers name | The cure to try | What already failed |
|---|---|---|---|
| RootRoad: C4 20, C1 22, B4 26 | Jambs of the round mouth are straight posts; pools flat; columns end at the roof; the wall of sap and a basket show through the gap in the braid | In `road.chamber`, give each jamb a foot of its own: three or four roots that flare and go under the floor, moss and rootlets on it. `sap.pool`: a floor under clear sap, a rim that stands over it. Move the basket | New bark, moss on the floor and a view from the mouth: 45 to 48 in all |
| crown-village: B1 48, A2 55, A4 60 | Root stair a straight slab with block treads; no struts seen; thin ropes; bare limbs; lanterns of one make | `roots.ramp` as an arch with treads notched into it; thicker hand ropes in `decks.bridge`; rope wound on limbs in `crown.boughs`; three makes of `village.basket_lamp` | More vines under the deck: they hang where the view does not see them |
| GillHall: A1 62, A4 62, A2 64 | Gills thin with a sawtooth hem; brackets flat | `fungus.ceiling` with thickness at the hem and a second, shorter tier; `fungus.shelf` cupped, its rim rolled | Straight painted lines, then torn hems; pale twigs still draw dark |
| three-caps: C4 46, C3 60, B2 62 | Blunt log ends under ferns; thin stair treads and wire rail; shallow gills, no torn veil; bare door | A splintered end in `trunk.lay`; thicker treads and rope in `decks.winder`; deeper folds in `fungus.cap`; a lamp, creels and a net by the door | A longer veil read as a clean band |
| tapped-root: B3 50, B2 65, B1 68 | The way in is a shallow blank recess; no overhanging lip | Lower `rootroad.ground` along the way in for eight metres, roof it with the bank's roots, a lamp inside | Roots laid on the slope: they read as painted strips |
| fallen-tree: C3 66, B1 to B3 68 | Awning like separate flaps; canoe bare; fungus all of one shape, root clumps stuck on | One sheet of hide with seams in `works.canopy`; ribs and thwarts in the canoe; three shapes of bracket | |
| wardens-camp: B1 60, C2 60 | No zigzag screen or long fence in sight; embers do not read; coils of rope out of view; thatch hems straight | Move the zigzag screen to the left of the lodge; embers and a visible flame; uneven hems in `cover.thatch` | Loose blades at each hem: 76 to 83 with the tripod |
| TrunkHouse: C4 55, B4 62, B3 66 | Hides and pelts read as flat; shelves sparse; roof hatch plain | Thicker folds in `hang.pelt`; more `goods` on the shelves; rope round the hatch in `cell.py` | Hair on the hides: too dark there to be seen |
| EggGallery: C1 65, C2 65 | Floor one even texture; beads dull | Rootlets and wet hollows raised in the floor's mesh | |
| Woven rooms and the Sedge lodge: B3 to C1 | Smooth bedding, drawn-looking zigzags, few lashings, leaf bunches like cards, thin traps | Lashings where every rib crosses a hoop; bedding is the shared reed pallet, whose owner should be asked | Paler cord on the skins; leaves modelled one by one |
| StemLodging, TrunkHall: C1 68, 70 | Half-empty benches and shelves | More `goods` rows and held pieces under the bench | Straw on the floor |
| egg-bank: B4 77 | Yard front bare, no fish on a rack | A rack with hung fish (a harvest row) and two traps before the fire | |

## What others owe, or should know

- **The lead**: whether 95 is meant for a picture drawn in the browser against a generated one. Five readings moved the average from 73 to 78, and the closest scene took the most hand work.
- **The intake**: nothing is exported. `kits/root-and-sap/items.json` holds eight hung harvests that need their models and records; `docs/identities/root-canopy/water.json` holds seven rows of sap for the water lane's recipe.
- **Everything shared is on main** (`tools/shared.py owed` lists nothing): bark, hewn wood, fungus flesh, earth, the rod's covering, books by title.

## Decisions, and why

- **One trunk for three kits, eight sides, one storey of 3.2 m**: any deck, stair, door or floor fits any trunk, and a round room has flat walls that furniture stands against.
- **Every piece of the root road ends in the same ring** (3.5 m wide, 3.05 high), so any piece follows any other.
- **The egg-minders live in a woven ball and the Wardens in a long thatched lodge**, so that the two peoples can be told apart.
- **The Wardens' roof ends in an upright sheaf.** A bent horn read as Nordic.
- **Outdoors, a lamp within 8.4 m of a lit fire or lamp glows and gives no light** (`build.py` does it).
- **Inside a woven room the weave is a model of its own**, as are furs, moss, twigs and blades: each keeps its model under the limit, and blades and twigs are left out of the corner shade, which turns them black.
- **No more generated pictures** (the owner, 30 December, evening): the sixteen studies are the bar.

## What `tools/handover.py check` still finds

Run on 30 December at 20:33 UTC, after the last build. None of these is cured.

- **Every study is short of 95.** The scores are above.
- **The walk, 8 faults.** The explorer's own walk through the 20 doors finds none of them; this check walks the collision itself.
  - Outside, a solid hangs in the way: `ARGRcnVilHungEast` (71 walked points, one at -76.0, -10.5, 4.0), `ARGRcnVilHungWest` (70, one at -107.5, -7.5, 5.7), `ARGRcnEggMinderBall` (59, one at -101.5, 201.5, 1.0) and the ground beside it (20, one at -101.5, 203.0, 0.5). Look first whether a player really walks under these hung houses; if so, bring the solid in to what is drawn.
  - RootRoad, a foot falls through: `ARGRcnKnotSap` (53, one at -2.5, 29.5, -3.5), `ARGRcnKnotFit` (17, one at -4.5, 28.0, -3.6) and `ARGRcnKnotHair` (9, one at -5.0, 29.5, -3.1). Either the floor under them needs a solid, or the drawn thing stands where the walk should not go.
  - TrunkHouse, a solid hangs in the way: `ARGRcnTrunkHouseIn` (9, one at 2.5, -0.5, 6.4).
- **The sitting is old.** `cities/show-root-canopy/draft/seen.json` is from before most of this session's work. So the check lists new models as in no picture, and its `broken` lines describe earlier pictures: some are cured, some not, and nobody has gone through them again. Take a new sitting before curing from that list.

## The test suite

The full run on this branch gave 21 failed, 1839 passed, 18 skipped and 10 errors. The 10 errors (`tests/test_tsonac_rooms.py`) are the missing module `bpy`. Of the failures, `test_tsonac_exterior` also fails on main. The other 20 (`test_pack.py` 18, `test_profile_lod.py` 2) pass when their files are run by themselves, here and on main, and fail only in the full run. Whether main's own full run fails the same way is not known: that run was stopped at the wrap-up before it finished.
