# Wreck timber: hand-over

Written for the session that takes the lane on with the Fal tools, by the lead's order of 30 December.

## Done

- Requirements: 55 parts from all 37 places, all 55 used in the scenes.
- The kit, `kits/wreck-timber`: `wt_stock.py` (sheets and the two peoples' sets), `wt_parts.py` (outside), `wt_fit.py` (inside), `furnish.json`, `USE.md`.
- In the library: `kits/core/lite/hull.py` (hull planking, decks, faces, boarded walls), `sheets/net.py`, `sheets/sand.py`, with rows in `solved.json`.
- Five scenes, seven rooms, five yards in `cities/show-wreck-timber`; four scenes are marked for the owner. Models and sheets are on `export/show-wreck-timber`.
- Every door opens both ways in the explorer. The checks of `register.py`, `solved.py` and `furnished.py` pass. The heaviest view is 101,543 triangles, far inside the limit, so there is room for detail.

## Not done

- **No scene or room has a study** (`tools/handover.py check` lists all twelve). My session had no Fal tools.
- **The reader's faults are not cured.** 4 pictures good, 8 basic, 26 broken.
- The furnishing check still names a few seats and tables that are hard to reach, in ShipHall, BoatCamp, HulkHold and WreckCamp.
- The register says `exported`, which is true of the files. It does not mean finished.
- Not merged into main.

## What the reader found, by cause

I have not traced these in the code, except where I say so. Start with those that repeat.

| Fault | Seen in | Where to look |
|---|---|---|
| Hammocks whose ends reach no rib or post | KeelHouse, ShipHall, HulkHold, SternHouse | the two end points in each scene's `rooms()`; give `hammock` a hook at each end |
| Goods, lamps and bottles in the air beside a shelf | CaskShop, ShipHall, captain's cabin, SternHouse | the `top` reserves are set by hand beside `shelf` and are not read from its boards. Let `shelf` return its own tops |
| Shelves that go through the ribs, or look empty | ShipHall, HulkHold, SawnStore | the same call. Ribs stand every 1.2 m and shelves are 1.5 to 2.4 m wide |
| Curtains with no pole, rings or folds, on a cord that reaches nothing | every room, both camps | `drop` in `wt_parts.py`: give it a pole or two eyes, deeper folds and a hem. Leave out the ground pegs indoors |
| Stern lanterns over their stalks with a gap | berth, sawn street | `sternlamp` in `wt_parts.py` |
| Posts and shores that stop above the sand | sawn street, broken ship | `cradle` foot in `sawn_street.py`; the `foot` of the ramp's `walk` in `broken_ship.py`. I put that one 2.5 m over the ground on purpose, and it is wrong |
| Patches that are blank rectangles | every hull | `quilt` and the plank patches in `shell`: nails, a hem, a ragged edge |
| Cask: light between head and staves, no chocks, a thin loose ring | keel beach | `cask` in `wt_parts.py` |
| Bunks that look like bare frames | KeelHouse, ShipHall | the mattress lies below the lee board; raise it and add a blanket |
| The great hung boat carried by nothing | hung boats | `BoatSlings` in `hung_boats.py`: a beam from rock to rock |
| Broken planks with square ends; sand with a hard edge; no weed or wear at the waterline | broken ship | `planking` in `hull.py` (splintered ends), `sand` in `wt_fit.py` |
| Forge with no coal bed, anvil or tools | sawn street | `forge` in `sawn_street.py` |
| Walks that end at a hull with no gap or step | hung boats, broken ship | the scene files |
| Hull walls and lining long, plain and one brown | berth, sawn street, most rooms | wales, ports, gun lids, a weed line; a second timber for the lining |

## Where detail is poorest

The captain's cabin, the fence's store and the broken hold are the barest rooms. The great ship's plain side, the sawn faces and the wreck's figurehead are the plainest things outside.

## Make it again

1. `pip install -r requirements.txt bpy`. Build nifly at 108d7d6 (docs/dependencies.md) and set `NIFLY`.
2. `python kits/wreck-timber/wt_stock.py cities/show-wreck-timber/draft/maps`. Then save `place.sand_sheet()` as `WtSand` and `place.rock_sheet()` as `WtRock` in the same folder with `field.save`, and copy each `_d.png` to a `.png` of the plain name.
3. `python cities/show-wreck-timber/try.py <scene>`: one scene in memory, with its costs and furnishing faults, in seconds.
4. `python cities/show-wreck-timber/build.py`: everything, about 45 seconds.
5. `python tools/explore.py show-wreck-timber --scenes <scene> --pictures --walk`: up to a minute a scene. Two at once at most.

Views and starts are in `views.json`, about each scene's own middle. `build.py` writes `scenes.json` from it: never edit that one.

## Learned

- Room refs are in metres and turn counter-clockwise; outdoor refs are in game units and turn clockwise. An outdoor door row with a `room` key is taken for an indoor door.
- A scene's `centre`, `start` and outdoor views are in the whole city's metres, not the scene's.
- A held piece is laid level, so on a slope it needs a level frame under it.
- A lining block's chord stands up through the floor unless `hull.solids` is told where the floor is (`low`).
- My own look at small contact sheets missed most of what the reader saw. Look at each picture full size before the reader does.
