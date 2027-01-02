# Handover: woven reed and floating villages

2 January 2027. Fifteen of seventeen passed. The camp and TowerHall remain. Forty handover pictures are in draft/pictures.

In hand, TowerHall rebuilt with fitted wraps. The walk and pickup check passed across all scenes. Camp is at 94 with the neck still under hide. Cold reading found blunt sedge cards on the fishing stall. Next draw the new tower room, move the neck forward and break the sedge ends into individual stems.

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
| leviathan-camp | 94, 95 | neck under hide | short |
| tower-and-shell | 96, 96.92 | see studies/close | passed |
| lantern-inn | 95, 95.11 | see studies/close | passed |
| HullStore | 95, 95.42 | see studies/close | passed |
| TowerHall | 95, 95.75 | A2 85 | lashings intersect hull |
| ShellRoom | 96, 95.33 | see studies/close | passed |
| LanternRoom | 96, 96.17 | see studies/close | passed |
| reed-island | 96, 95.38 | C4 83 | passed |

- **The rib hall has no study of its own kind.** Its picture is the hunters' hut, the nearest study of a hunters' room, as the orders said. The two files are the same picture.
- **Passed rooms share parts that were changed later:** the floor mats, the thinner litter, the lashings and the weed. TowerRoom, BellRoom, RiderRoom, MootRoom and book-bells have not been looked at since their reading. HomeRoom and RibHall were read with most of it.
- Readers of one unchanged picture differ by up to 6 points.

The last clean export is a6a5cf99 on the source branch, with 398 near models, 84 distant models and 62 other files. Check all three counts after each replacement.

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
python cities/show-woven-floating/hand.py
python tools/explore.py show-woven-floating --drawn --walk
python kits/core/lite/layout.py cities/show-woven-floating
python tools/export.py push show-woven-floating
```

A fresh reader, never the builder, then does `tools/ownlook.py` and `tools/closeup.py` for each name that has not passed, as their headers say. Empty the scores in the form first: readers otherwise keep the old ones.
