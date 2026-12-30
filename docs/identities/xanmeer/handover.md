# Handover: xanmeer

30 December 2026. The lane's work is done; this page is for whoever takes the kits in or adds to them.

## What there is

- **Three kits**: `kits/xanmeer-stone` (towns that are lived in), `kits/xanmeer-ruin` (wild and broken), `kits/drowned-xanmeer` (halls under water). Each has its `USE.md` and `furnish.json`. The town kit holds what all three share: sheets (`xanlook.py`), blocks (`stones.py`), tier, stair, paving, walls.
- **Four scenes** in `cities/show-xanmeer`: the drowned temple, the stair street, the crocodile light, the idol pit, with seven rooms and thirteen furnished open spaces. Three are for the owner's review.
- **A study for every scene and room**: `studies/README.md`, with our picture beside each in `cities/show-xanmeer/progress/pairs`.
- **Water**: `water.json`, 14 spots for the water lane. Channels, spouts and basins are dry until it fills them.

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
