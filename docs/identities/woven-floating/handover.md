# Handover: woven reed and floating villages

2 January 2027. All seventeen passed at 95.9 across the show. Forty handover pictures are in draft/pictures.

All five scenes and twelve rooms are ready for intake from export/show-woven-floating once the checks on pull request 22 are confirmed. The latest change in leviathan_camp.py leaves the eastern approach to the gallery open. The final check results and source and export commits belong on that pull request.

## For the lead

Merge remains with the owner. The intake needs the harvests and six carved faces in kits/woven-reed/items.json. Water follows water.json. Portable goods in the explorer are proxies and the reviews judge their placement.

Keep the same root clone_lane.sh and README.md as the stilt-reed branch. Neither branch drops history. Floating also ignores local map locks and arrays. A compressed scene cache is local to each worktree, one file per scene. It can always be regenerated from the source.

## Where each stands

Whole picture and grid mean are out of 100. Both must reach 95, and every own view must clear 95 without a visible fault.

| Scene or room | Whole, mean | Poorest squares | State |
| --- | --- | --- | --- |
| RiderRoom | 97, 97.3 | C2 91 | passed |
| BellRoom | 97, 96.6 | none under 95 | passed |
| TowerRoom | 96, 96.9 | A2 91 | passed |
| book-bells | 95, 97.1 | A3 91 | passed |
| MootRoom | 96, 96.3 | C1 93, C4 93 | passed |
| RibHall | 100, 96.2 | B3 89, C3 91 | passed, against the hunters' hut |
| HomeRoom | 96, 95.2 | C4 89, C2 90 | passed |
| HuntersHutRoom | 96, 96.67 | see studies/close | passed |
| BasketRoom | 97, 97.33 | see studies/close | passed |
| leviathan-camp | 96, 96.33 | see studies/close | passed |
| tower-and-shell | 96, 96.92 | see studies/close | passed |
| lantern-inn | 95, 95.11 | see studies/close | passed |
| HullStore | 95, 95.42 | see studies/close | passed |
| TowerHall | 96, 96.42 | see studies/close | passed |
| ShellRoom | 96, 95.33 | see studies/close | passed |
| LanternRoom | 96, 96.17 | see studies/close | passed |
| reed-island | 96, 95.38 | C4 83 | passed |

- **The rib hall has no study of its own kind.** Its picture is the hunters' hut, the nearest study of a hunters' room, as the orders said. The two files are the same picture.
- **Passed rooms share parts that were changed later:** the floor mats, the thinner litter, the lashings and the weed. The earlier study passes stay closed under the 17:25 order. The cold review covered every handover picture, including the changed surfaces.
- Readers of one unchanged picture differ by up to 6 points.

The build has 400 near models, 85 distant models and 62 other files. Use the source commit from the manifest on export/show-woven-floating as the argument to `python tools/export.py take show-woven-floating <source commit>`. The peak view is 401,680 triangles in 43 joined draws. No surplus model files.

## Cold review

All forty handover pictures were read independently. The six initial findings led to a continuous hide lining under the tower rim, independent rushes, a bound kitchen floor, varied cases of books, gallery splints and individual sedge tips. The second reader marked all thirteen changed pictures good. A further independent reading cleared the new lagoon view after the boat came alongside. The original comments remain in draft/seen.json. Hand.py is for new pictures only. Replacing a reviewed picture requires keeping the old finding with tools/handover.py cured.

The full walk sampled 6,407 exterior points and all twelve rooms without a fault. The sample grid depends on the median of the references. Before the boarding change it also sampled the scum and weed 3–5 mm above water beside RaftRound and the immersed bottom face 42 cm below the water inside RaftGreat. The vegetation yields to swimmers and the lower face encloses the buoyant body, so neither is a walking surface. The turf lip of FalseBank needed real support and now has a sloped solid.

## Where things are

| For | Open |
| --- | --- |
| A house, outside or in | `kits/woven-reed/woven.py`: `run`, `round_`, and each with `_inside` |
| What fills a corner or a deck | `kits/woven-reed/dress.py`, `lived.py`, `fittings.py`, `things.py` |
| Rafts, islands, boats, moorings | `kits/floating/afloat.py` |
| A scene or a room | `cities/show-woven-floating/<scene>.py`; `place.py` holds `Scene`, `Room`, `Yard` |
| Sheets and their settings | `cities/show-woven-floating/stock.py`, `materials.json` |
| What each reader said | `studies/close/` and `studies/own/` |
| What worked after it failed | `cities/show-woven-floating/lessons.md` |

## How to build, draw and read

```
export NIFLY=<a folder with nifly>
cd cities/show-woven-floating
python paint.py                      # the sheets that are missing; name one to paint it again
python try.py reed-island            # one scene: counts and limits, about a minute; a room over 40,000 stops the build
python build.py                      # writes only the models that changed
cd ../..
python tools/explore.py show-woven-floating --all
python cities/show-woven-floating/wide.py --all
python cities/show-woven-floating/hand.py   # first registration only, see Cold review above
python tools/explore.py show-woven-floating --drawn --walk
python kits/core/lite/layout.py cities/show-woven-floating
python tools/export.py push show-woven-floating
```

A fresh reader, never the builder, then does `tools/ownlook.py` and `tools/closeup.py` for each name that has not passed, as their headers say. Empty the scores in the form first: readers otherwise keep the old ones.
