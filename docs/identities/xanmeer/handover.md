# Handover: xanmeer

**In hand** — Complete. The three kits and show-xanmeer are exported from f7e8b6ef. All scenes and rooms passed. The lead can review PR 31 and merge when ready.

Review command after paint.py is `QUICK=1 python cities/show-xanmeer/see.py /tmp/full WaterHall --review`. For the new work use `reservoir`, `WellStair` and `GateRoom` in place of `WaterHall`. Use the default Cycles render for seeing into water.

Source `f7e8b6ef` produced `export/show-xanmeer` at `133bc402`. Restore it with `python tools/export.py take show-xanmeer f7e8b6ef` in a fresh checkout. All 1,940 file hashes and sizes match the local build.

The last full walk covered 10,420 exterior points and all nine rooms with no faults.

## What there is

- **Three kits on one set of parts**: `kits/xanmeer-stone` (towns that are lived in), `kits/xanmeer-ruin` (wild and broken), `kits/drowned-xanmeer` (halls under water). Each has a `USE.md` and a `furnish.json`.
- **Five scenes** in `cities/show-xanmeer` with nine rooms and thirteen furnished open spaces.
- **The sculpts** are written in code: `kits/xanmeer-ruin/sculpts.py`, baked into `made/` by `kits/core/lite/carving.py`.
- **A study for every scene and room**: `studies/README.md`. One original triptych covers the island and both rooms.
- **Water**: `water.json`, 24 spots.

## Every scene and room

Whole picture / mean of the squares, the latest kept reading (`studies/close/*.json`). The bar is 95 for both.

| Row | Latest | State |
| --- | --- | --- |
| stair-street | 95 / 96.7 | passed 30 December |
| idol-pit | 97 / 98.7 | passed 30 December |
| crocodile-light | 96 / 97.6 | passed 30 December |
| CarverShop | 95 / 97.7 | passed 1 January, middle of three (94, 95, 95) |
| SleepersHouse | 96 / 97.8 | passed 1 January (97, 96) |
| ElderHouse | 95 / 97.2 | passed 1 January (96, 95). Two readings, no third: one under 95 would leave it at 95 |
| LampRooms | 97 / 96.5 | passed 1 January (97, 97), cured after two readings of 94 |
| middle-street | 95 / 95.2 | passed 1 January, middle of three (94, 96, 95) |
| drowned-temple | 95 / 95.25 | passed 1 January, middle of three (96, 94, 95) |
| IdolHall | 95 / 95 | passed 1 January, middle of three (95, 95, 94) |
| QuarryCave | 97 / 97.92 | passed 1 January, middle of three (96, 97, 97) |
| WaterHall | 97 / 97.25 | passed 1 January, middle of three (96, 98, 97) |
| reservoir, WellStair, GateRoom | 95 / 95.83 | passed 2 January, middle of three (94, 95, 95) |

All five scenes and nine rooms clear the bar. The three reservoir spaces share a single study. The middle street has its own reading within stair-street.

Two fresh readers of one unchanged picture differ by up to 5 points. So within three points of the bar take three readings and keep the middle one.

## Fresh readings

- **QuarryCave** passed both diagonals, lamp detail and study comparison. Tested both sizes of recess and both room edges.
- **WaterHall** Roof sealed, roots carried over the coping, serpent tails seated and submerged passage faced. All seven views cleared ownlook and the ninth revision passed closeup.
- **middle-street** Both mats and the bed lip have goods. Staggered flags, dressed stalls and oven rebuilt. First revised walk cleared the hanging solids and invisible floor.
- **Passed rows that the same shared parts touch**, looked at by the builder only in part: the lamp rooms (a hoist rope that reaches its load, a chain that meets its slab; looked at, no fault seen), the stair street (the flags, the oven and the moss lie in its views; its picture 1 was drawn and not studied), and any room with a `drying_line`, whose gourds, pods and feathers are fuller.

## The deep ruin

`cities/show-xanmeer/reservoir.py` joins the island to WellStair and GateRoom. Approach from the boat, climb the side flight and enter through the pierced stone eye. Follow both stair flights to the grille at the foot. The channel beyond the control ledge passes under the gate to an air well. A side outlet leads to the round cistern.

- `wells.py` supplies the platforms and iris. `mural.py`, `pictures.py` and `marks.py` make the reliefs and signs. `engines.py` supplies moving gear and fixed bearings. These five live in the ruin kit.
- `hydraulics.py` in the drowned kit supplies the sluice, diversion trough, tank, short cut and screened openings.
- `cities/show-xanmeer/alternates.py` supplies unplaced alternatives. The build writes 69 entries to `draft/alternates.json`. See the kit use pages for the pivots and paired states.

## Checks on 2 January 2027

- The three register rows show 95.7 across 14 of 14 passed. The middle street also passes on its own.
- The build has 1,730 near models, 140 distant models, 34 sheets and 1,289 exterior placements. Cost is inside the limits. The export has 1,870 models and 70 other files, 270 MB.
- `tools/handover.py check show-xanmeer` passed. A fresh reader saw every one of 76 working pictures. These cover all 534 large placements and all nine rooms. Layout found no obstructed way or misplaced fitting.
- All 18 explorer door transitions passed. After changing the stairs I packed the reservoir and walked its four transitions again. The register, materials, furnishing and loose item checks passed. Shared work owed is empty.
- `tools/main_check.py` passed the place build and tests on the final geometry at `50184795`. Only scores, readings and documentation changed after that check began.
- Rechecked the design before closing. No further kit changes were requested there.

## Left at 90

No broken pictures remain. The last study comparison noted wear on the quay cap, gallery shafts and the long flank of the stair. It passed at 95 overall and 95.83 for the squares. The game supplies the tree crowns, loose goods, urns, ripples and reflections seen as placeholders in the working pictures.

## What failed, so do not try it again

- More relief, finer scales or more triangles on a plain stone, a god or a snake: many rounds, no gain.
- Wear by turning and tilting blocks: readers call it badly laid. Chip, split and sink them on their line.
- Thick moss with a hard rim. `moss_skin` now thins out.
- Hanging herbs over a floor that people walk: refused under 2 m.
- A verdict by whoever built it.

## How to build, draw and read

```
bash tools/codex_setup.sh
# Run the last line it prints in each new shell.
python cities/show-xanmeer/paint.py                        # the sheets, half a minute
python cities/show-xanmeer/build.py                        # everything, two minutes
python cities/show-xanmeer/build.py records [room ...]     # furnishing only, seconds
python cities/show-xanmeer/scenes_json.py                  # after a view is moved
python tools/explore.py show-xanmeer --all --pictures --walk
python kits/core/lite/layout.py show-xanmeer               # stairs, headroom, fittings
python tools/closeup.py --help                              # docs/studies.md
python tools/handover.py check show-xanmeer
python tools/main_check.py
```

**Read the end of the build's output before you draw**: one model over its cost and nothing at all is written. Readers had the pictures 2,560 wide.

## What the intake must do

- Lay the game's water at the rows of `water.json`, and its flames at `draft/fires.json`.
- Lay skeletons on the two biers of the star chamber (`spots` of `WaterHall`).
- Plants are rows (`draft/plants.json`), never models of ours.

## What is not made, and why

- **The tilted room**, the one part of 38 in no scene: `Place.put` turns a piece about the upright alone.
- What belongs to single places is listed at the end of each `USE.md`.

## What was learned

`cities/show-xanmeer/lessons.md` has every fault with what failed and what cured it; `worklog.md` has the rounds in order. Besides those:

- **A flight and a tier are both placed by their foot**, along the line of the top edge.
- **Places in `refs.jsonl` turn clockwise; those in `room.json` are metres and turn counter-clockwise.**
- **Goods fall if a solid does not end within 2.5 cm of the drawn top.**
- **Land that dips under 0 is flooded by the explorer** unless the scene gives `water`.
- **A piece that stands has no underside.** One that is thrown down needs it closed.

## For the lead
- Merge only after review. The earlier pause and later restart conflicted. I followed the last dated instruction in orders.md and worked on the lane branch.
- Keep the moving pieces separate. The demonstration shows one pose. Scripts, triggers, sound, damage and changes of water belong to the place. Kit coordinates and the working travel of each part are recorded in the two use pages.
- An exposed axle needs a real shaft. craft.pin draws the ends because it is meant for a buried shank. I used engines.spindle for the free parts and left shared craft unchanged so nails in all the other kits do not acquire hidden geometry.
- The preview can report an invalid divide in `mesh.planar` on a zero-area side of a measured furnishing block in `kits/core/lite/inside.py`. The renderer drops the collapsed triangles. The kit geometry checked finite. I left this shared code unchanged. A shared fix could skip collapsed sides before computing UVs.
- The walk can warn at `kits/core/lite/walked.py:195` when both upward rays miss and their distances are infinite. The height condition already excludes those rays. I left the shared test unchanged. Masking misses before subtraction would silence the warning.
