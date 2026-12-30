# Handover: xanmeer

30 December 2026. This session had no Fal tools, so by the lead's order in `orders.md` it hands over. The lane is not finished.

## Done

- **Requirements**: `requirements.md`, written by `requirements.py` from its own table. 36 of 38 parts asked for by two places or more are used in a scene. The claw post and the tilted room are not.
- **The parts**, on Tsonac's grid of 1.83 m, all sizes given as arguments, on the shared mesh (`kits/core/lite`): `kits/xanmeer-stone/`
  - `look.py` the sheets' settings, `quarry('pale')` or `quarry('black')`; `stones.py` blocks, courses, mouldings, weather, `drown`
  - `outside.py` tier, breach, tumble, flight, newel, paving, kerb, house, leaf, portal, pier, drum, channel, quay, mooring, creeper, loggia, crane, fall, bed, crossing, flue, ramp, blocks, quarry
  - `inside.py` wall, vault, gable, ceiling, passage, shaft_floor, and `chamber`, which lays a room of them; `fittings.py` altars, bowls, star table, slab door, bed ledge, counter, shelf and more; `carved.py` heads, serpent pier, idol
- **Four scenes, built, furnished and exported on this machine**: `cities/show-xanmeer/` `temple.py`, `street.py` (both for review), `lamp.py`, `pit.py`. Seven rooms and four furnished open spaces.
- **Checked**: every room and space passes the furnishing check. `tools/explore.py --pictures --walk` found nothing wrong in any of the four: 14 door passages walked. `tools/solved.py` and `tools/furnished.py` pass for all four. Heaviest outside view 66,979 triangles and 41 draws once joined.

## Half done

- **Two street lamps stand 4.2 m apart** and `cost.py` allows 8.4 m: `P.lights` in `street.py`. The export's push will refuse until it is cured.
- **The scenes have only been looked at by the session that made them.** No fresh reader has seen them, and `draft/seen.json` is not begun.
- `portal` (the gateway) and `passage` stand in no scene as pieces of their own beyond the temple's swum way: `portal` has only been drawn on the bench. `requirements.py` counts the part "gate" as shown in three scenes, which is too generous: put a `portal` in one, or correct the table.
- The cooks' row, the boat store and the camp are furnished. The quay, the middle street and the spring's court have rows in `spaces.json` and no furnishing.

## Not begun, in the order I would do it

1. **A study for each scene and room**, then the brief's loop, steps 4 to 6, on what is built. They would help most for: the stair street from the river; the elder's house; the crew room of the crocodile light; the spring's court, the barest space of the four; the hall under the pit.
2. **The split into three kits** ordered on 30 December: `xanmeer-stone` (towns), `xanmeer-ruin` (wild and broken), `drowned-xanmeer`. The folder is one today. Shared: `look.py`, `stones.py`, and from `outside.py` tier, flight, paving, kerb. Town: house, loggia, quay, crane, bed, flue, crossing, channel, bed ledge, counter, hearth. Ruin: breach, tumble, portal, drum, carved, vault, shaft floor, slab door, idols. Drowned: `stones.drown`. `kits/drowned-xanmeer/` is an empty folder, so git does not hold it.
3. `furnish.json` for each kit: the groups are written out room by room in `cities/show-xanmeer/furnishing.py` and still have to be drawn out of it.
4. `USE.md` for each kit, with six outlines.
5. The rows of `kits/register.json`: untouched. They still say `in work` and `planned`.
6. The reader's sitting, `handover.py check`, `export.py push show-xanmeer`, the merge into main.

## How to build and draw it

```
git clone https://github.com/ousnius/nifly at 108d7d61; build libnifly.a in its build folder; link it as work/scratch/nifly
pip install -r requirements.txt scikit-image fast-simplification bpy==5.3.1
python cities/show-xanmeer/paint.py            # 18 sheets, half a minute
python cities/show-xanmeer/build.py records [room ...]     # rooms and furnishing only, seconds
python cities/show-xanmeer/proof.py            # each piece against the game writer's rules
python cities/show-xanmeer/build.py            # everything, about a minute
python cities/show-xanmeer/see.py OUT street "from the river" --quick       # a picture of one view
python cities/show-xanmeer/scenes_json.py && python tools/explore.py show-xanmeer --all --pictures --walk
```

Made pieces are remembered in `work/xanmeer/pieces` by the hash of their file. A new scene goes into `scenes.py`, `scenes_json.py` and `order.json`.

## What I learned

- **A flight and a tier are both placed by their foot**, and both lie along the line of the top edge. Setting a flight by its head puts it one storey too high.
- **Places in `refs.jsonl` turn clockwise; those in `room.json` are metres and turn counter-clockwise.** The explorer reads them so. Get it wrong and half the pieces stand mirrored.
- **Goods fall if a solid does not end within 2.5 cm of the drawn top.** Hollows that hold goods are therefore shallow, and shaded to look deep.
- **A kerb over 16 cm round a floor fire shuts the pot**: nobody has room to stand at it.
- **Land that dips under 0 is flooded by the explorer** unless the scene gives `water`. The pit gives -60.
- **Coarse land pokes through a wall cut into it.** Let the land drop a grid step outside the wall and pave the lip.
- Stones that are chipped or loose let the sky through between them. Each such course has a dark strip behind it.
- The falling water (`fall`, sheet `XanFall`) is a stand-in: the game's own goes there, at the rows of `falls.json`.
