# Handover: woven reed and floating villages

2 January 2027. Eight of seventeen passed. HuntersHutRoom scored 96 and 96.67 and its export succeeded.

In hand, The hut export succeeded with 481 models. In tower_shell.py the smoker, hide, rail and stores now have separate places. The camp gallery has suspension cords and a roof solid. Woven and floating floors follow the openings more closely. Next build and inspect BasketRoom and the collision report.

## For the lead

Intake details are under Owed by others below.

## Where each stands

The whole picture, and the mean of its squares, of 100. The bar is 95 for both. These are the last readings that were kept (round ten; round eight for book-bells, seven for MootRoom, five for the other three that passed).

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
| BasketRoom | 93, 95.08 | B2 87, A2 89 | changed since |
| leviathan-camp | 85, 85.33 | skull, ties, bone tips | changed since |
| tower-and-shell | 91, 91.3 | C4 80, C2 85 | short, changed since |
| lantern-inn | 90, 89.6 | C2 82, B2 87, C4 87 | short, changed since |
| HullStore | 88, 86.8 | A4 80, B3 80, B1 84 | short, changed since |
| TowerHall | 86, 86.9 | C1 78, A1 84, C4 84 | short, changed since (read last in round nine) |
| ShellRoom | 86, 87.5 | C2 68, C3 74 | short, changed since |
| LanternRoom | 86, 83.1 | A4 75, A3 76 | short, changed since |
| reed-island | 82, 85.0 | B1 80, B3 80 | short, changed since |

- **The rib hall has no study of its own kind.** Its picture is the hunters' hut, the nearest study of a hunters' room, as the orders said. The two files are the same picture.
- **Passed rooms share parts that were changed later:** the floor mats, the thinner litter, the lashings and the weed. TowerRoom, BellRoom, RiderRoom, MootRoom and book-bells have not been looked at since their reading. HomeRoom and RibHall were read with most of it.
- Readers of one unchanged picture differ by up to 6 points.

**The export** on `export/show-woven-floating` is `d9fbf83c`, made at `9a83def4`. Main was merged once after it: the tree still builds inside its limits, and its models were not written again.

## Built but not read, and not looked at by anybody

The last build came after round ten. Nobody has seen a picture of these:

- **reed-island:** planters with rice in rows and cut ends of true reeds; straw hanging over the deck's edge; three boats moved; cheaper outer islands.
- **lantern-inn and LanternRoom:** the lit hides painted darker with smaller stitches; weed on the pier.
- **HullStore:** pennants of sewn hide in place of furs; open sacking; crooked brackets for the poles; darker planks.
- **tower-and-shell and ShellRoom:** the broken dome's shells set one by one; greener weed; the pool's water lower, its wall lashed stakes; strung pearls.
- **BasketRoom:** the net above the shelf; a fire in the smoker. **TowerHall:** fringe and shells under the gallery, the landing clear.
- **leviathan-camp and HuntersHutRoom:** darker sockets in the skull; a sill, leant ribs and teeth over the door; sacking and chaff on the hut's floor.

So the first work is to draw all pictures, look, take out what went wrong, then read.

## What is left, worst first

| Where | What is short | Cure to try | What has failed |
| --- | --- | --- | --- |
| LanternRoom walls | hides pale and soft | look at the new sheet first; then `power` and `smoke` in `stock.py` | seams modelled over the sheet: read as cracks, then as barbed wire |
| ShellRoom pool | reads as a flat green sheet | weed on the shaft, light on the bed | a clearer colour: the explorer draws a room's water nearly solid |
| reed-island | repeated tubes, bare deck, prows that cross | a laid deck of mats, fewer horns | brighter reed alone |
| TowerHall | bare wall and clay under the stair, dark bands on the landing | bunks or baskets along C1, a mat on the landing | more hung goods: one string hung before the camera |
| HullStore | clean timber, bare poles | look at the new brackets and hides first | furs on the rail read as torn bark; ropes as slings read as hoops |
| lantern-inn | dry pier, clean posts | more growth by `things.tides` | a few moss cards |
| tower-and-shell | shells, lilies, a stair that ends in the thatch | a landing and a door, or take the stair away | larger shells from `cover.scales` |
| leviathan-camp | skull and door patches | paint the sockets in `carve.py` | the baked skull sheet: an edge at every island |

## Checks at the pause

- **Pass:** `solved.py check`, `register.py check`, and the tests of sheets, surfaces, solved materials and the register (63).
- **Layout:** one finding. A rail two metres long in the camp's false bank hangs 11 cm from the nearest thing. Two shifts of it did not cure it: find the part with its bounds first.
- **Walk:** nine lines outdoors and four rooms to look at. A foot falls through at the false bank, the lean-to and one spot of the inn's raft. Solids hang lower than what is drawn at the trunk racks, the hunters' hut and the riders' hall. Floors nobody can see: two islands at their edge, and the basket room, lantern room, moot hall and rib hall.
- **`handover.py check` does not pass.** Besides the above it names ten pictures short of their study, new models that no picture shows, and nine cold readings marked basic. Those readings, in `draft/seen.json`, are of 30 December's pictures: the cold reading was not taken again.
- **Cost:** the heaviest view is the reed island's and stands close to its limit of 404,000. Anything added there has to be paid for.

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
python tools/explore.py show-woven-floating --all --pictures --walk
python kits/core/lite/layout.py cities/show-woven-floating
python tools/export.py push show-woven-floating
```

A fresh reader, never the builder, then does `tools/ownlook.py` and `tools/closeup.py` for each name that has not passed, as their headers say. Empty the scores in the form first: readers otherwise keep the old ones.

## Owed by others

- The intake: `kits/woven-reed/items.json` asks for harvest models and six carved faces as items. Water is the rows of `water.json`.
- The explorer's stand-ins for goods are plain white shapes, and readers mark them.
