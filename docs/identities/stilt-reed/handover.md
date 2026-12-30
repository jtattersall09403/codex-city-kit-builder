# Handover: stilt-reed

Written 30 December 2026, on the lead's order in [orders.md](orders.md). The kit and all five scenes are built, furnished, lit and exported locally. No scene has had a study or a cold reading, and nothing has been pushed by `tools/export.py`.

## Done

- The kit, `kits/argonian-stilt-reed/`, its page `USE.md`, its furnishing sets `furnish.json` with `sets.py`, and three tests in `tests/test_stilt_reed.py`, which pass.
- [Requirements](requirements.md) and [plan](plan.md): 87 in 100 of the parts asked for are shown.
- The show, `cities/show-stilt-reed/`: five scenes, 12 rooms, 16 outdoor spaces, 361 models.
- Passing on 30 December: `tools/solved.py check`, `tools/furnished.py check` and `kits/core/lite/cost.py` (161,704 triangles and 22 draws in the heaviest view). The furnishing check found 0 faults in the yards whose lines I read; its output for the rooms was not read after the last edits.
- `tools/register.py check` shows faults on its last lines in Ysan and Fort Thornmoth. Its earlier lines were cut off, so look there for any of ours.

## Half done

- **The walk of the doors in the explorer.** The run was still going when this was written. Its lines about doors were not read, except weir-house in an earlier run: 4 doors, 0 faults.
- **The walk outdoors**, from `tools/handover.py check show-stilt-reed`, has six faults to look at. The rooms it listed have none; the Vault's and WeirHouse's lines were not read.
  - A foot falls through `StiltHall` (184 points) and `WaterStair` (15).
  - A solid hangs in the way at `WeirHouse` (15), `DeckFront` (11), `Hull` (10) and `DeckSquare` (8).
- **The register's row** says `in work`. It still needs pieces, cost, how to take it and a picture.
- **`furnish.json` is not yet used by our own rooms**: they are placed line by line in `rooms.py`. No whole room has been laid from it and checked.

## Not begun, in the order I would do it

1. Merge `origin/main`: it holds the new brief, `docs/studies.md` and the check for studies.
2. A study for each scene and room, then the brief's steps 4 to 6 for each. These need one most, by what the last pictures show:
   - **Vault** and **HullHouse**: so dark that little can be read.
   - **The burnt gallery's walks**, `burnt-gallery-3` and `-4`: almost black.
   - **The skull house**, `bone-post-5`: smooth, more a carved toy than a skull.
   - **ClayCellar**: smooth walls, three plain posts, little in it.
   - **The shore of `two-harbours`**, view 4: thinly filled.
   - **WeirHouse**: a large bare floor for a family's room.
3. View 3 of `drowned-steps`: a rope and a cloth fill the front of the picture. Move the camera in `scenes.py`.
4. The walk's six faults above.
5. The pictures into `seen.json` with `tools/handover.py add`, the cold reading, the cures.
6. The brief's step 7: export, register row, lessons into the shared pages, merge into main, `Finished: nothing owed`.

## How to build and draw it

Blender 4.3 and the NIF writer are needed, as `docs/handover.md` says.

```
python cities/show-stilt-reed/rooms.py        # the rooms, each with its furnishing check
python cities/show-stilt-reed/yards.py        # the outdoor spaces, the same
python cities/show-stilt-reed/scenes.py       # scenes.json: views, hours, starts
python cities/show-stilt-reed/place.py        # the export; about 40 seconds
python kits/core/lite/cost.py show-stilt-reed
python tools/explore.py show-stilt-reed --all --walk --pictures     # into work/explore/show-stilt-reed; several minutes
```

`cities/show-stilt-reed/see.py` draws one piece or room in Blender. The rooms and yards must be written before `place.py`.

## Learned, and not yet in a shared page

- In `room.json`, positions are metres and yaw runs counter-clockwise. In `refs.jsonl` they are game units, and `turn` is minus the yaw.
- An outdoor row of `interactions.json` carries `leads_to` and never `room`, or the explorer does not join the door.
- `land.npz` needs `z` for the walk check. This show writes the same heights as `height` too.
- Our furniture is modelled with its back to +y and its user at -y.
- `beast.bone` needs an even number of sides, or its pattern shows as a ladder.
- A name used by two scenes for different models is a clash; `place.py` lists them all.
