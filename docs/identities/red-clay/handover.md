# Hand-over of the red-clay kit

30 December 2026. Branch `kits/id-red-clay`, pull request 29.

## What there is

- **The kit**, `kits/red-clay-mound/`: how to build with it is in [USE.md](../../../kits/red-clay-mound/USE.md). One operator makes every wall, stair, kiln and room, in any size and at any turn. 49 of the 50 parts in [requirements.md](requirements.md) are shown. The grate over a flue is not: two bars across a `rooms.gallery` make it.
- **The show**, `cities/show-red-clay/`: the potters' hill, the wall by the lake, the mud mouth and the foot of Stormhold, with eight furnished rooms and five furnished yards.
- **What a player takes**: eleven new things in `kits/red-clay-mound/items.json`. Five are pots and bowls, painted or not yet fired. Six are hung bunches that are harvested where they hang. Each one placed is a row with `item` in a room's `refs` or in `refs.jsonl`. Everything else loose is a held thing in a `goods` row.
- **Water**: [water.json](water.json) has a row for each fall, pool, channel, flooded room and the pool of sap. The kit builds what holds it.
- **The studies** and what each pair showed: [studies/studies.json](studies/studies.json).

## What the game's side does with it

1. Take the export by the commit named on the pull request: `python tools/export.py take show-red-clay <commit>`.
2. Make the eleven items and their database rows from `items.json`.
3. At Stormhold, put the game's own falling water in the cleft between the two shelves, before the white arch.
4. Swap the trees, ferns and grass of `plants.json` for a place's own. They belong to the show.
5. Two pieces only hold the place of other lanes' work: `border.white_arch` (Ayleid) and `yard.root` (root).

## How to build and draw it

`pip install -r requirements.txt fast_simplification bpy==5.2.6`; nifly built as `targets/skyrim-se/compile.sh` does, its folder in `NIFLY`. Then `bash cities/show-red-clay/make.sh look`. One room by itself takes 20 seconds: `python cities/show-red-clay/room_look.py OUT WallRoom in`. One scene: `python cities/show-red-clay/look.py OUT hill front`.

Decisions and their reasons are in [worklog.md](worklog.md). Lessons for every kit are in the shared pages: `docs/materials-and-methods.md`, `docs/furnish-while-building.md`, `docs/explorer.md`, `docs/studies.md`.
