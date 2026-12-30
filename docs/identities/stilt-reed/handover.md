# Handover: stilt-reed

Written 30 December 2026, on the lead's order in [orders.md](orders.md). The kit and all five scenes are built, furnished, lit and exported locally. No scene has had a study or a cold reading, and nothing has been pushed by `tools/export.py`.

## Done

- The kit, `kits/argonian-stilt-reed/`, its page `USE.md`, its furnishing sets `furnish.json` with `sets.py`, and three tests in `tests/test_stilt_reed.py`, which pass.
- [Requirements](requirements.md) and [plan](plan.md): 87 in 100 of the parts asked for are shown.
- The show, `cities/show-stilt-reed/`: five scenes, 12 rooms, 16 outdoor spaces, 361 models.
- Passing on 30 December: `tools/solved.py check`, `tools/furnished.py check` and `kits/core/lite/cost.py` (161,704 triangles and 22 draws in the heaviest view). The furnishing check finds 0 faults in every room and yard.
- `tools/register.py check` finds six faults, all in Ysan and Fort Thornmoth, none in this kit.

## Half done

- **The doors in the explorer.** 26 door ways walked, 4 faults. `weir-house`, `bone-post` and `burnt-gallery` have none.
  - `RoseHouse/1` (`drowned-steps`): one who goes through is shut in, with 0.25 m to move in.
  - `Vault/2` (`two-harbours`), three lines: one comes to stand 1.85 m from where the door says, and outside it is not offered to one who stands before it.
  - That walk was made just before the last export, which changed only which flames give light and the ground file.
- **The walk outdoors**, from `tools/handover.py check show-stilt-reed`, has six faults to look at, and one indoors. The other eleven rooms have none.
  - A foot falls through `StiltHall` (184 points) and `WaterStair` (15).
  - A solid hangs in the way at `WeirHouse` (15), `DeckFront` (11), `Hull` (10) and `DeckSquare` (8).
  - Indoors, a foot falls through the `Vault` near (-1.5, 2.0), 9 points: look at the hatch first.
- **The register's row** says `in work`. It still needs pieces, cost, how to take it and a picture.
- **`furnish.json` is not yet used by our own rooms**: they are placed line by line in `rooms.py`. No whole room has been laid from it and checked.

## Not begun, in the order I would do it

1. Merge `origin/main`: it holds the new brief, `docs/studies.md` and the check for studies.
2. A study for each scene and room, then the brief's steps 4 to 6 for each. These need one most, by the last pictures:
   - **ClayCellar** (`bone-post-7`): its light throws hard black and white polygons on the ceiling and floor. That is a fault, so cure it first.
   - **The skull house** (`bone-post-5`): its cheek is one flat plane, and the brow and jaw are plain tubes.
   - **WeirHouse** (`weir-house-6`): a large bare floor for a family's room.
   - **Vault** (`two-harbours-6`): lit now, but the brick is one even red and the middle of the floor is empty.
   - **The shore of `two-harbours`** (view 4): its front is bare sand.
3. View 3 of `burnt-gallery`: the new hanging lamp fills the front of the picture, burnt white. Move the camera in `scenes.py` or the lamp in `gallery.py`.
4. The walk's seven faults above.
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
