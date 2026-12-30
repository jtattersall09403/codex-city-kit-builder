# Handover of the Kothringi lane

Written 30 December 2026, on the lead's order in `orders.md`: the first session had no Fal tools.

## Done

- `requirements.md`, written by `requirements.py`: 65 parts, of which the scenes are planned to show 62. The share was counted from the plan, not checked piece by piece against what was built. See "Not begun", 5.
- The kit's code. `kits/kothringi-stone/`: `ko_base` (sheets, `stones`, `skin`, arches), `ko_stone` (walls, domes, towers, pillars, terraces, steps, blades, cairns), `ko_metal` (wire, chimes, bells, decks, gates), `ko_carve` (figures, faces), `ko_gear` (fixed furniture), `ko_paint` (13 sheets), `furnish.json` with `ko_furnish.py` (the furnishing set). `kits/kothringi-deep/ko_deep.py`: galleries, shafts, caverns, joints, the clay wall.
- Five scenes in `cities/show-kothringi/` with 11 rooms and 11 outdoor spaces: `hill.py`, `under.py` (scene `deep`), `pool.py`, `knights.py`, `seam.py`. The furnishing check found no fault in any of them on its last run.
- The export builds here: 187 models, 443,660 triangles, 39 far models. It has **not** been pushed with `tools/export.py`.
- `tools/solved.py check` and `tools/furnished.py check` pass. In the explorer all 22 door crossings were walked on the last build without a fault.
- Two shared tools changed: `tools/furnished.py` also takes ids of takeable things from `measures.jsonl`; `tools/solved.py` reads the `kits/` folders that a show's register row names. Neither has a test yet.

## Half done

- **Pictures.** The last set was looked at once, small, by the session alone. These cures show in it, but for the shelves:
  - Outdoor fires were drawn 70 times too wide: `build.py` now writes `width` in metres.
  - The pool had no water: `build.py` now writes `water.json` as an outline and a level.
  - Goods on built shelves floated: `site_.py` gives each such spot `top: 0`. Nothing floats now, but the shelves in the relic-smith's shop and the founder's house look nearly bare: not cured.
  - A black gap over the front wall in the founder's house: `rockroom` in `seam.py`.
  - A torch stood in a carved singer's head: `under.py`.
- **Faults seen and not cured.** Windows show black in the explorer (a room's `windows` rows are not written). `cost.py` says two lamps stand 7.0 m apart where 8.4 is the least: `pool.py`, the `LampPost` rows. **The carved singer reads as a headless lump, which is basic**: `ko_carve`, its head and its rock, and the step and triangles in `_cut`. Chimes read as flat slats from below.
- **Register rows** of both kits say `in work`, with folders and branch. Pieces, cost, places, picture and how to take them are not filled in.

## Not begun, in the order to do it

1. Studies, then what they change.
2. Look at every picture again large, and cure.
3. The reader's sitting: `tools/handover.py add`, `reader`, `rows`, `cured`. Nobody but the session has judged the work, so there is no score yet.
4. `USE.md` for both kits, and `docs/identities/kothringi/worklog.md` (none was kept; the decisions are in `requirements.md` and here).
5. Check the coverage against what stands. These were written and are in no scene: `ko_carve.face`, `ko_deep.shaft` with a ledge, the horn. Rope hooks (`gear.hooks`) and a potsherd bank (`deep.bank`) are named in the requirements and were not written; `slag` in `seam.py` is the nearest.
6. `tools/export.py push show-kothringi`, `tools/handover.py check`, register rows to `exported`, lessons to the shared pages, merge to main, and the closing comment.

## How to build and draw it

```
pip install -r requirements.txt scikit-image fast-simplification
git clone https://github.com/ousnius/nifly work/scratch/nifly      # commit 108d7d61; compile src/*.cpp into build/libnifly.a (docs/site-kit.md)
export NIFLY=$PWD/work/scratch/nifly
python kits/kothringi-stone/ko_paint.py cities/show-kothringi/draft/maps      # the sheets, half a minute; draft/maps is not committed
python cities/show-kothringi/rec.py [scene | scene:Room]                      # rooms and spaces, and their faults
python cities/show-kothringi/build.py            # models, two minutes: run it in the background
python cities/show-kothringi/build.py --sheets   # the packed sheets
python cities/show-kothringi/build.py --records  # placements, doors, fires, water, scenes.json
python tools/explore.py show-kothringi --all --pictures --walk
```

`look.py` draws faster working pictures with Blender: Python 3.11 with `bpy==4.3.0`, numpy 1.26, scipy, shapely, embreex, mapbox_earcut, scikit-image and fast-simplification.

## Learned, and not yet in a shared page

- `refs.jsonl` and `interactions.json` turn clockwise; a room's own turns are counter-clockwise. `build.py` changes the sign.
- A piece whose key contains `rack`, `shelf` or `table` is taken for one that goods lie on: `BarrackRoof` stopped the export.
- An opening's inner faces must be wound from the front edge to the back, or the thickness of every wall is invisible from the front.
- Two lengths of one gallery meet without a slit only when both read the same path: `ko_deep.Part`.
- What stands on a sloping floor needs a levelled slab under it.
- `Space.settle` moves a piece that stands badly to the nearest free spot and keeps the answer in `nudges/`. Delete a room's file there after moving its walls.

## Where a study would help most

1. The cairn hall: how bead light, water and the older wall share the dark.
2. The carved singers: how the figure leaves the rock, and the face.
3. The street in the seam from the turf, at dusk.
4. The Chime-Keepers' pool from the water.
5. The royal hall from inside, under the broken dome.
6. A Chime-Keepers' room: how much cloth, reed and colour.
