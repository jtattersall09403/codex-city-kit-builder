# Wreck timber: handed over, 30 December 2026

The kit is **not finished**. It builds, its doors, furnishing and cost pass, and most of its pictures read well alone. But every scene and room is still short of its Fal study: the wholes stand at 55 to 78 against a bar of 95. `tools/studied.py check` and `tools/handover.py check` fail on that. The branch is not merged into main, and the register says `in work`.

## Start here

1. `pip install -r requirements.txt bpy`. Build nifly at 108d7d6 (docs/dependencies.md) and set `NIFLY` to its folder.
2. `python kits/wreck-timber/wt_stock.py cities/show-wreck-timber/draft/maps`. Then save `place.sand_sheet()` as `WtSand` and `place.rock_sheet()` as `WtRock` in the same folder with `field.save`, and copy each `_d.png` to a `.png` of the plain name.
3. `python cities/show-wreck-timber/try.py <scene>`: one scene in memory, its cost and furnishing faults, in under a minute.
4. `python cities/show-wreck-timber/build.py`: everything, six to seven minutes. It writes `scenes.json` from `views.json`: never edit `scenes.json`.
5. `python tools/explore.py show-wreck-timber --scenes <scene> --pictures --walk`: up to two minutes a scene. Scenes: `keel-beach`, `freebooters-berth`, `hung-boats`, `sawn-street`, `broken-ship`.
6. Read it: `python tools/handover.py reader show-wreck-timber` writes a fresh reader's brief. `tools/closeup.py` (`cut`, `pair`, `keep`) scores a render against its study and writes the verdict itself.

Models and sheets are on `export/show-wreck-timber`, 5c920a10, made from 78e8249d. Only words have changed since.

## The scores

Whole, then the mean of the counted squares. Three rounds, a fresh reader each time. The words for every square are in `studies/close/*.json`.

| Scene or room | Study | First | Second | Last |
|---|---|---|---|---|
| Keel beach | keel-beach | 72 / 74.8 | 72 / 74.2 | 78 / 74.9 |
| Keel house | keel-house | 68 / 65.6 | 62 / 57.6 | 66 / 60.8 |
| Cask shop | cask-shop | 48 / 48.2 | 66 / 64.1 | 55 / 55.0 |
| Freebooters' berth | berth | 65 / 64.7 | 68 / 68.8 | 70 / 65.1 |
| Ship hall | ship-hall | 74 / 70.2 | 73 / 72.4 | 78 / 77.5 |
| Captain's cabin | captains-cabin | 62 / 65.4 | 60 / 61.3 | 66 / 71.2 |
| Hung boats | hung-boats | 70 / 78.5 | 76 / 80.4 | 75 / 80.5 |
| Hulk hold | hulk-hold | 75 / 72.9 | 79 / 83.0 | 78 / 81.1 |
| Sawn street | sawn-street | 68 / 67.9 | 67 / 68.5 | 74 / 74.4 |
| Sawn store | sawn-store | 67 / 65.1 | 62 / 54.1 | 68 / 66.2 |
| Stern house | stern-house | 62 / 60.7 | 70 / 68.7 | 65 / 62.5 |
| Broken ship | broken-ship | 70 / 70.1 | 70 / 71.8 | 70 / 75.3 |
| Broken hold | broken-hold | 72 / 68.0 | 71 / 67.8 | 78 / 76.2 |

The same room moves by ten points or more between readers, so a gain under ten proves little.

Read alone, 36 of 38 pictures are good and two are basic: `hung-boats-4`, answered with `meant`, and `keel-beach-3`.

**Changed after the last scores, and not scored:** the cask's heads are closed behind, so no sky shows through; the doors' iron straps are wooden battens, since iron burned white in the lamplight. The battens have not been read by anyone.

## What is left, worst first

| Where | Fault | Cure to try | Tried, and not enough |
|---|---|---|---|
| Cask shop B2, C2, A1, B1, B3 | The bed nook is hidden by a rack; shelves are square slats; the floor is empty | Move the rack off the back wall, build the nook with porthole and curtain in view, bracketed shelves, chest and sack in the corner | More goods on the same rack |
| Keel house C1, B1, B3 | Thin shelves, stiff curtain, no cupboard, bare floor | A tall cupboard, shelves on brackets, a gathered and tied curtain, folded bedding | Deeper boards, uneven curtain folds |
| Stern house C1, B3, B2 | The stove is a pale box; bare bench; net and curtain in mid-air | A legged stove on a hearth plate, a cushioned bench from held goods, the curtain on ringed rods | A stove door |
| Captain's cabin B4, B2, C1 | Bare thin shelves, flat stern windows, one plain chest | Turned columns between the lights, deep window frames, iron-bound chests, a full book shelf | Real books, double goods |
| Sawn store C3, B4, C1 | The heron is a tube with a cone beak; shelves near empty | Carve the heron with `lite/clay.py` | Pole rack, block bin, coils |
| Berth A2, B2, A1, B1 | The great ship's side is one dark flat wall; her stern carving is loose cut-outs | A rail cap, red strake, port lids and netted fenders; scrollwork joined, in relief, in a frame | Channels, weed, a carved figurehead |
| Ship hall B3, A3 | The end wall is a dark void; the sail has no weave or roped edge | Nets, floats, map and a lamp on that wall; a rope edge and seams on the canvas | Seams on other sails |
| Hulk hold B3 | Hammock is a flat band; bare wall | Cords to the hammock's ends, a rack and chest wall | A bigger hammock |
| Sawn street C2, C3, C4 | Ground is flat pale sand | Ruts, puddles, a plank stack, tools on the trestles | Rows of plants |
| Keel beach C1, A4, A2 | Wrack is thin strands; the net dissolves to dots far off; the net heap is a faceted dome | Matted heaps with sticks in them; a coarser net sheet for the far view; a heap built from draped folds | Mats of weed, driftwood, a solid heap |
| Broken hold C2, A3 | The deck is whole where the study has a hole over water | Break the deck with `hull` over a sunk floor, keeping a way round | - |
| Broken ship B1, B3 | Plain plank end, sparse weed and shell | A window bay at the stern, dense crust along her bottom | Finer barnacles, strap weed |
| Everywhere | Plank faces look flat or streaked | Relief in the mesh near the eye, not in the sheet | Raising the sheet's contrast: it became noise |

Besides the look, `tools/handover.py check` lists nine walk notes, none of them met by a player at the doors walked (14 walks, both ways, 0 faults): solids wider than what is drawn, or hanging, at `ARGWtShipFore`, `ARGWtShipAft`, `ARGWtShipDeck`, `ARGWtHulkDeck`, `ARGWtSlip`, `ARGWtBowForge` and `ARGWtHall2`. It also names three mats of wrack that stand in no picture. Bring the solids back to what is drawn.

Three rounds of adding things levelled off. Take one room, the cask shop, to its study by itself and learn from it before touching the rest.

## Owed by others

- **The intake:** `items.json` has four new harvested things: `hung-fish`, `hung-leaf`, `hung-flower`, `hung-garlic`. The export is for looking at, not for taking in, until the scores are met.
- **The water lane:** three spots in `water.json`.
- **The explorer lane:** a `top` reserve carries `head`, the free height over a built board. `viewer/explorer/goods.py` does not read it, so a tall stand-in can stick through the board above. `q.get('head')` in place of `None` in `lay` cures it.
- **Nothing shared is owed to main** by this branch (`python tools/shared.py owed`).

## Learned

- Room refs are in metres and turn counter-clockwise; outdoor refs are in game units and turn clockwise. An outdoor door row with a `room` key is taken for an indoor door.
- A built board's reserve is the solid up to its top, `position` + `extent[2]` (`docs/rooms-for-furnishing.md`).
- A held piece is laid level, so on a slope it needs a level frame under it.
- A lining block's chord stands up through the floor unless `hull.solids` is told where the floor is (`low`).
- Make a study from your own working picture. It keeps the camera, so the pair can be compared square by square.
- Walk every door after the last build, not only after the first.
- The rest is in `cities/show-wreck-timber/lessons.md` and [worklog.md](worklog.md).
