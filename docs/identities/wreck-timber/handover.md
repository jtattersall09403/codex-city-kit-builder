# Wreck timber: hand-over

## Done

- **Requirements:** 55 parts from all 37 places, all 55 used in the scenes.
- **The kit,** `kits/wreck-timber`: `wt_stock.py` (sheets and the peoples' sets), `wt_parts.py` (outside), `wt_fit.py` (inside), `wt_dress.py` (what finishes both), `furnish.json`, `items.json`, `USE.md`.
- **In the library:** `kits/core/lite/hull.py`, `sheets/net.py`, `sheets/sand.py`, with rows in `solved.json`.
- **Five scenes,** seven rooms and six yards in `cities/show-wreck-timber`. Four scenes are marked for the owner. Models and sheets are on `export/show-wreck-timber`.
- **Thirteen studies,** one for every scene and room, each beside our render in `cities/show-wreck-timber/progress/pairs/`.
- **Water:** three spots for the water lane in `water.json`.

## Left, and for whom

- **The explorer lane:** a `top` reserve carries `head`, the free height over a built board. `goods.py` does not read it, so a tall stand-in can stick through the board above. One word cures it: `q.get('head')` in place of `None` in `lay`.
- **The side that takes it in:** `items.json` has one new thing, smoked fish on a cord, harvested where it hangs.
- **Walk notes that fail nothing** (`tools/handover.py check`): solids under the turn of the great ship's side and beneath the slip, where nobody stands.
- What the readers named and we left: "left at 90" in [worklog.md](worklog.md).

## Make it again

1. `pip install -r requirements.txt bpy`. Build nifly at 108d7d6 (docs/dependencies.md) and set `NIFLY`.
2. `python kits/wreck-timber/wt_stock.py cities/show-wreck-timber/draft/maps`. Then save `place.sand_sheet()` as `WtSand` and `place.rock_sheet()` as `WtRock` in the same folder with `field.save`, and copy each `_d.png` to a `.png` of the plain name.
3. `python cities/show-wreck-timber/try.py <scene>`: one scene in memory, with its costs and furnishing faults, in under a minute.
4. `python cities/show-wreck-timber/build.py`: everything, about six minutes.
5. `python tools/explore.py show-wreck-timber --scenes <scene> --pictures --walk`: up to two minutes a scene.

Views and starts are in `views.json`, about each scene's own middle. `build.py` writes `scenes.json` from it: never edit that one.

## Learned

- Room refs are in metres and turn counter-clockwise; outdoor refs are in game units and turn clockwise. An outdoor door row with a `room` key is taken for an indoor door.
- A built board's reserve is the solid up to its top, `position` + `extent[2]` (`docs/rooms-for-furnishing.md`).
- A held piece is laid level, so on a slope it needs a level frame under it.
- A lining block's chord stands up through the floor unless `hull.solids` is told where the floor is (`low`).
- Make a study from your own working picture. It keeps the camera, so the pair can be compared tile by tile.
- Walk every door after the last build, not only after the first.
