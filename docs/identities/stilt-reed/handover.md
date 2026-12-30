# Handover: stilt-reed

Written 30 December 2026. The kit and its five scenes are built, furnished, lit, held to a study each, read cold and exported.

## What is there

- The kit, `kits/argonian-stilt-reed/`: its page `USE.md`, its furnishing sets `furnish.json` with `sets.py`, its five new items `items.json`, and three tests in `tests/test_stilt_reed.py`.
- The show, `cities/show-stilt-reed/`: five scenes, 12 rooms, 16 outdoor spaces.
- [Requirements](requirements.md), [studies](studies/README.md) with their verdicts in `studies.json`, [water spots](water.json) for the water lane, [what is the explorer's](viewer.md).

## What a taker should know

- **A door on the harbour floor.** `harbour/vault-under` stands 3 m under water. The door walk reports it at every run, because the explorer's walker cannot dive.
- **Two lines of the outdoor walk are of house shells nobody enters** (`WeirHouse`, `Hull`): the check stands inside the outer shell. The way in is a door to a room.
- **The third gallery and the watch over it** are reached by ladders, which are drawn and not climbed by the walk.
- **`items.json`** has four hung bunches and one sheet of rubber. skyrim-argonia makes their records.

## How to build and draw it

`docs/handover.md` lists what is needed: Blender and the NIF writer (`export NIFLY=...`).

```
python cities/show-stilt-reed/rooms.py [Room ...]     # the rooms, each with its furnishing check
python cities/show-stilt-reed/yards.py                # the outdoor spaces, the same
python cities/show-stilt-reed/scenes.py               # scenes.json: views, hours, starts
python cities/show-stilt-reed/place.py [--quick]      # the export; --quick writes changed models only and no far cuts
python cities/show-stilt-reed/draw.py [scene] --pack  # every view into work/draw
python cities/show-stilt-reed/pairs.py                # study and render side by side, progress/pairs
python cities/show-stilt-reed/hand.py                 # the views into the hand-over
python kits/core/lite/cost.py show-stilt-reed
```

## Learned

- In `room.json`, positions are metres and yaw runs counter-clockwise. In `refs.jsonl` they are game units, and `turn` is minus the yaw.
- An outdoor row of `interactions.json` carries `leads_to` and never `room`, or the explorer does not join the door.
- Our furniture is modelled with its back to +y and its user at -y.
- `beast.bone` needs an even number of sides, or its pattern shows as a ladder.
- Vertex colours above 1 are cut to 1 in the file: a tint can darken a sheet and never lighten it.
- A light nearer than about a metre to pale clay burns it white. Coals keep theirs 1.15 m up.
