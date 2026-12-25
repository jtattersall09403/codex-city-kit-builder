# Coldbrine Mine: handover

Everything stands in one frame with Marshgate Watch: kit metres become world units by x * 70 + 202752 (east) and y * 70 + 149094.4 (north); height * 70, water at 0. The two places are made by one set of scripts, in `cities/coldbrine`.

Each room of `rooms/` has its own frame, in metres.

## To make it again

`NIFLY` names nifly's folder. `bpy` is needed for the pictures only.

| Command | What it does | Time |
|---|---|---|
| `python cities/coldbrine/joinery.py`, then `spaces.py` | placements, doors, fires, water, plants, held pieces, spots, ground, rooms, for both places; checks the furniture | 15 s |
| `python cities/coldbrine/check.py` | walks from the road to every goal, headroom, the ten metres round the hedge, budgets | 15 s |
| `python cities/coldbrine/backs.py` | every face whose back a walker can see | 60 s |
| `python cities/coldbrine/build.py` | models, far models, bases, sheets and the count, to `draft/Data` (git ignores it), both places | 80 s |
| `python cities/coldbrine/seen.py draw`, then `add` | the hand-over's pictures of both places | 30 min |
| `python tools/handover.py check coldbrine` | what stands in no picture, is unread or is not cured | 2 s |

## Counts to expect

| Thing | Count |
|---|---|
| Placements outside | 52 |
| Models | 87 with the rooms' own (each room's inside is cut in parts of at most 6,000 triangles, all placed at the room's origin), and 20 far models |
| Own sheets | 11, among them `CbPans`, the seven tints for the pans' far floors |
| Doors | 13 rows: six pairs and the walled gallery's own door. Pan-house, hut and shed have a leaf; the main shaft, the older shaft and the crab's hole are dark passages |
| Rooms | 4: `PanHouse`, `Hut`, `Shed`, `Mine` |
| Outdoor spaces | 9 |
| Outdoor frames | each is written about the world's axes, `turn` 0; each askew thing has its own turn |
| Spots | 25 |
| Held pieces outside | 13 |
| Fires outside | 4, three of them smoke alone |
| Water | 9: seven pans, the hollow's pool, the mine's pool |

## Cost

| Part | Triangles | Limit |
|---|---|---|
| Outside, which is also its heaviest view | 230,954 in 115 draws, 46 once joined | 250,000 and 750 |
| The mine | 172,546 | `docs/cost.md` sets none for a room; its great halls never stand in one view |
| The far models, all of them | 26,864 | a seventh of the near ones |

## What the intake has to do

- **`held.json` and each room's `furnish.json`** say every held piece. None is modelled here: the pictures show plain blocks where they go.
- **Seven pieces of furniture are the kit's own** (`coldbrine:SaltBin` and the rest, from `joinery.py`). They are models in the export and stand among the refs of their room or yard. Where such a ref has `thing`, it is the row of that id in `furnish.json`: set it down once.
- **`water.json`**: the pans are flat, still and clear, a few centimetres deep. Their colour lies in the floor under the water and not in the water.
- **The hollow's pool** wants the game's own water, green and clear.
- **The shed** is locked and barred on the outside. Its bar is part of the door's model.
- **The two chimneys and the hut's pipe** are smoke without a flame.
- **`LAND.npz`** has the terraces, the pit, the hollow, the older shaft's cut and the hedge's ditch. Marshgate's file is the same ground.
- **The dead of the gallery** get up on `gallery.floor`: 8 by 8 metres clear, props outside it.
- **The crab's track** is modelled in the white pan's crust and leads to the hollow.

## What differs from the brief's proposal

The reasons are in `progress/WORKLOG.md`, "Choices".

## What is left

`progress/WORKLOG.md`, "Left at 90".
