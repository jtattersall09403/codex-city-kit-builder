# Handover: xanmeer

**In hand** — Drawing the inherited WaterHall, QuarryCave and middle-street in cities/show-xanmeer/{temple,pit,street}.py for fresh readings before edits. Seven of twelve rows have passed. Next, cure WaterHall first.

Review command after paint.py is `QUICK=1 python cities/show-xanmeer/see.py /tmp/full WaterHall --review`. Use QuarryCave and street "the middle street" too. First readings exposed missing loose goods in see.py. Redrawing with explorer goods before holding the views against the studies.

The inherited export at 7a31f992 matches all 1,263 file hashes. Restore with `python tools/export.py take show-xanmeer 7a31f992` in a fresh checkout before editing. Review WaterHall from drowned-temple views 5–8 and 14–16, QuarryCave from idol-pit views 5 and 11, and middle-street from stair-street view 5.

The last build holds cures that no reader has seen (see "Unread"). It builds, every model is within its cost, the layout check has 0 findings and every room walks with 0 faults.

## What there is

- **Three kits on one set of parts**: `kits/xanmeer-stone` (towns that are lived in), `kits/xanmeer-ruin` (wild and broken), `kits/drowned-xanmeer` (halls under water). Each has a `USE.md` and a `furnish.json`.
- **Four scenes** in `cities/show-xanmeer` with seven rooms and thirteen furnished open spaces.
- **The sculpts** are written in code: `kits/xanmeer-ruin/sculpts.py`, baked into `made/` by `kits/core/lite/carving.py`.
- **A study for every scene and room**: `studies/README.md`. The new deep ruin gets one original study.
- **Water**: `water.json`, 16 spots.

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
| middle-street | 90 / 90.5 | **short**, changed since |
| drowned-temple | 89 / 89.6 | **short** |
| IdolHall | 89 / 90.1 | **short** |
| QuarryCave | 84 / 86.0 | **short**, changed since |
| WaterHall | 84 / 83.7 | **short**, built another way, changed since |

`tools/scores.py` counts 7 of 11: it knows scenes and rooms by their ids, and `middle-street` is a part of the stair street. Its 90 is missing from the register's `short`.

Two fresh readers of one unchanged picture differ by up to 5 points. So within three points of the bar take three readings and keep the middle one.

## Unread: what changed after the last reading

- **QuarryCave**: joints of the flags tight and dark, the slab roof that hung through the rock one taken out, the rim of the niches rougher and thinner, no black gap at the wall's foot.
- **WaterHall**: coping and sill laid straight, moss with a thinning edge, calmer and fuller roof courses, one stout trunk among the roots, snakes that grip the shaft and end in a thin tail, the vakka stone in facets, darker risers.
- **middle-street**: flagstones before the cooks, moss and weeds round the oven, ivy on the beds, the oven moved a metre and a half west, a view from further back.
- **Passed rows that the same shared parts touch**, looked at by the builder only in part: the lamp rooms (a hoist rope that reaches its load, a chain that meets its slab; looked at, no fault seen), the stair street (the flags, the oven and the moss lie in its views; its picture 1 was drawn and not studied), and any room with a `drying_line`, whose gourds, pods and feathers are fuller.

## What is left, worst first

1. **WaterHall.** Draw and read it first: most of the last reading's faults are cured in the unread build. Then: the altar's pale lump (a goods row), the kerb bars round the star table that leave a notch at the corners, roof courses of the star chamber that stop short at its corner, the empty wide niche by the star table.
2. **QuarryCave.** Read it. Then fuller shelves: folded cloth, bowls one in another.
3. **IdolHall.** Not touched today. Build it another way: bake slabs with their relief in the stone (`sculpts.py`) for `stele` and the seat backs, give the idol a neck and a chest (there is a dark box between jaw and bowl, and a plank between its knees), edge the hole in the roof with rubble, bring the roof courses to the end wall, lay straw under the sledge.
4. **drowned-temple.** Other bands on each tier in place of one fret, roots that lie matted and grip, a line of algae at the water, worn balustrades, slits in the gate pillars (view 6), a pallet and a log chest that clash in the camp.
5. **middle-street.** In the new view a stone table stands close on the right and a lamp on the left: move them or the eye. Then fish and roots on the mats, gourds along a bed's rim as `goods`.

## Other things owed

- `tools/register.py check` names seven plants of the beds under the height of their kind: in `street.py`, `well-plant`, leafy and shrub need 0.65 m or more, and the range there starts at 0.45.
- The export's walk has 4 faults outdoors: two house solids that hang a little in the way (17.0, -4.0 and 17.0, 4.5 in the street), and two floors nobody can see (a breach of the temple, a tier at 19.9, 2.4).
- The progress pictures in `cities/show-xanmeer/progress` are of an earlier build, `idol-pit-12` has been read by no stranger, and many pieces are in no picture: `tools/handover.py check` lists them.
- The fourteen door passages were last walked before the hall was rebuilt (`tools/explore.py show-xanmeer --all --pictures --walk`).
- The branch is not merged into main: that waits for the finish.

## What failed, so do not try it again

- More relief, finer scales or more triangles on a plain stone, a god or a snake: many rounds, no gain.
- Wear by turning and tilting blocks: readers call it badly laid. Chip, split and sink them on their line.
- Thick moss with a hard rim. `moss_skin` now thins out.
- Hanging herbs over a floor that people walk: refused under 2 m.
- A verdict by whoever built it.

## How to build, draw and read

```
git clone https://github.com/ousnius/nifly at 108d7d61; build libnifly.a in its build folder; export NIFLY=<that folder>
pip install -r requirements.txt scikit-image fast-simplification bpy==5.3.1
python cities/show-xanmeer/paint.py                        # the sheets, half a minute
python cities/show-xanmeer/build.py                        # everything, two minutes
python cities/show-xanmeer/build.py records [room ...]     # furnishing only, seconds
python cities/show-xanmeer/scenes_json.py                  # after a view is moved
python tools/explore.py show-xanmeer --all --pictures --walk
python kits/core/lite/layout.py show-xanmeer               # stairs, headroom, fittings
python tools/closeup.py cut ... ; a fresh reader ; python tools/closeup.py keep ...       # docs/studies.md
python tools/handover.py check show-xanmeer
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

Merge is reserved for the lead. The seven passed rows in the table agree with the five outstanding rows in the restart order. The previous headline counted one extra pass.
