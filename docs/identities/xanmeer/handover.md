# Handover: xanmeer

30 December 2026, handed over on the lead's order at 21:10 UTC. **It is not finished: 3 of 12 rows pass.** The other nine are short of 95, and the last build holds cures that no reader has seen.

## What there is

- **Three kits**: `kits/xanmeer-stone` (towns that are lived in), `kits/xanmeer-ruin` (wild and broken), `kits/drowned-xanmeer` (halls under water). Each has its `USE.md` and `furnish.json`. The town kit holds what all three share: sheets (`xanlook.py`), blocks (`stones.py`), tier, stair, paving, walls.
- **The sculpts** are written in code: `kits/xanmeer-ruin/sculpts.py`, baked into `made/` by `kits/core/lite/carving.py`. No picture maker is needed for more.
- **Four scenes** in `cities/show-xanmeer`: the drowned temple, the stair street, the crocodile light, the idol pit, with seven rooms and thirteen furnished open spaces. Every room and space has 0 faults in the furnishing check.
- **A study for every scene and room**: `studies/README.md`. No more may be generated.
- **Water**: `water.json`, 16 spots. The street's channels, basins and chutes are written to `draft/water.json` by the build, so the explorer draws them; the falls are in `draft/moving_water.json`.

## Every scene and room

Whole picture / mean of the counted squares, by fresh readers with `tools/closeup.py`. The bar is 95 for both. The last scores are of the build before the last.

| Row | First | Last | State | What is left, by square, and what to try |
| --- | --- | --- | --- | --- |
| stair-street | 88 / 94 | 95 / 97 | **pass** | Nothing owed. B1 the crane load is a plain box: brace it; a tall gap by the upper stair (picture 4, 6.3 by 4). |
| idol-pit | 86 / 89 | 97 / 99 | **pass** | Nothing owed. B4 longer ivy on the upper wall. |
| crocodile-light | 88 / 91 | 96 / 98 | **pass** | Nothing owed. |
| SleepersHouse | 78 / 76 | 90 / 93 | short | Read 97 / 98 before fullness counted. B4 72 the hung cloak was a flat slab, B1 82 the hung pelt too, B3 85 bare shelves and niches. **Cured in the last build, not read**: woven star and flat basket in their place, crocks and a crate. |
| ElderHouse | 65 / 69 | 90 / 95 | short | B3 82 the far shelf and floor, B2 88 the niche shallow and empty, C2 88 the hearth. **Cured in part, not read**: squarer hearth stones, coals and logs, a basket. Next: jade masks in the niche. A small god carved at 7,600 triangles was too heavy (limit 6,000): carve one at 1,500. |
| CarverShop | 74 / 75 | 90 / 94 | short | C1 76 the hearth bed, C4 78 the bare corner, B4 86 and B3 91 thin shelves. **Cured in part, not read**: coals and logs, basket, crate, jar, mat. Next: carved pieces on the shelves. |
| middle-street | 70 / 76 | 93 / 93 | short | C4 84 the planter lost under leaves, C3 88 plain block ends, B3 and B4 92 a gap under the planter's coping. **Cured, not read**: gap shut, half the ivy, tufts in the joints. Next: ferns at the block ends. |
| LampRooms | 65 / 73 | 84 / 91 | short | B2 72 the empty niche, B1 76 the bare table side, B3 83 the bench, C1 84 the corner. **Cured in part, not read**: two sacks. Next: bales and rolled mats on the bench, goods in niche 3 to 5, net and crate by the table. |
| QuarryCave | 68 / 63 | 80 / 92 | short | B2 80 the table side, C2 82, B1 85 the shelves, C1 85 the stool corner. **Cured in part, not read**: lantern moved off the capital, goods on all three boards, second lit niche, lamps at the lip. Next: a mat under the table, tools hung on the pier. |
| WaterHall | 70 / 67 | 89 / 89 | short | C3 80 the near pool edge, C1 85 no roots on the pool wall, B2 86 the sun, B4 87 plain niches, C2 88 even steps. **Cured in part, not read**: glare off the niches, the hole at the near corner. Next: hang `roots` over the coping on the west side; break three treads of the stair; frame the niches with a corbelled sill. |
| drowned-temple | 70 / 69 | 83 / 88 | short | B1 80 roots do not grip, B2 80 the torn core too shallow, C1 80 clean fallen blocks. **Cured in part, not read**: worn blocks, west head set back on its pedestal, trunk closed round the tree. Next: bite the core a metre deeper (`torn` in `sculpts.py`, `back`), lay `grip` over the broken edge itself. |
| IdolHall | 65 / 67 | 80 / 79 | short | C1 62, B1 65, B3 68, B4 70, C2 70, B2 72: the gods were blurred. The cause was the carved sheet packed at half its size. **Cured, not read**: full size, signs on every face of the crowns, no checker on the bowl. Read this one first: it should gain most. |

## What failed, so do not try it again

- More boxes, finer scales or more triangles on gods and snakes: four rounds, no gain. Carve them (`sculpts.py`).
- Things of the game's own whose stand-in is a flat slab (cloak, pelt, cloak pegs) where a reader looks: it reads as a fault.
- Hanging herbs over a floor that people walk: refused under 2 m. Put them by a wall or a hearth.
- A verdict by whoever built it. All twelve were too kind.

## To go on

1. Draw: `python tools/explore.py show-xanmeer --all --pictures` (the readers had them at 2,560 wide), then `python tools/closeup.py cut` for each row and four fresh readers.
2. The progress pictures and pairs in `cities/show-xanmeer/progress` are of the build before the last, so `tools/handover.py check` will ask for new ones and a reading.
3. Walk the fourteen door passages again (`--walk --drawn`): they were walked with 0 faults before the pool walls, the flank stair and the thrown gods changed.

## What another lane or the intake must do

- Lay the game's water at the rows of `water.json`, and its flames at `draft/fires.json`.
- Lay skeletons on the two biers of the star chamber (`spots` of `WaterHall`).
- Plants are rows (`draft/plants.json`), never models of ours.

## What is not made, and why

- **The tilted room**, the one part of 38 in no scene: two places ask for it, and `Place.put` turns a piece about the upright alone.
- What belongs to single places is listed at the end of each `USE.md`.

## How to build and draw it

```
git clone https://github.com/ousnius/nifly at 108d7d61; build libnifly.a in its build folder; link it as work/scratch/nifly
pip install -r requirements.txt scikit-image fast-simplification bpy==5.3.1
python cities/show-xanmeer/paint.py                        # the sheets, half a minute
python cities/show-xanmeer/build.py records [room ...]     # rooms and furnishing only, seconds
python cities/show-xanmeer/build.py                        # everything, about two minutes
python kits/xanmeer-ruin/sculpts.py [gods beasts earth]     # only when a sculpt's shape changes; CARVE=512 before it for a quick look
python cities/show-xanmeer/see.py OUT street "from the river" --quick       # a picture of one view
python cities/show-xanmeer/water.py; python cities/show-xanmeer/scenes_json.py
python tools/explore.py show-xanmeer --all --pictures --walk
```

Made pieces are remembered in `work/xanmeer/pieces` by the hash of their file. A new scene goes into `scenes.py`, `scenes_json.py` and `order.json`.

## What was learned

- **A flight and a tier are both placed by their foot**, and both lie along the line of the top edge. Setting a flight by its head puts it one storey too high.
- **Places in `refs.jsonl` turn clockwise; those in `room.json` are metres and turn counter-clockwise.** The explorer reads them so.
- **Goods fall if a solid does not end within 2.5 cm of the drawn top.** Hollows that hold goods are therefore shallow, and shaded to look deep.
- **A kerb over 16 cm round a floor fire shuts the pot**: nobody has room to stand at it.
- **Land that dips under 0 is flooded by the explorer** unless the scene gives `water`. The pit gives -60.
- **Coarse land pokes through a wall cut into it.** Let the land drop a grid step outside the wall and pave the lip.
- **A piece that stands has no underside.** One that is thrown down needs it closed, and rests on its lowest point, not its middle.
- Stones that are chipped or loose let the sky through between them. Each such course has a dark strip behind it.
- Elves ear and frost mirriam hang 0.8 to 1.0 m down: they need a ceiling of about 3 m.
