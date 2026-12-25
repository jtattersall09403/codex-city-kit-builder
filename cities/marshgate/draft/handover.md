# Marshgate Watch: handover

Everything stands in one frame with Coldbrine Mine: kit metres become world units by x * 70 + 202752 (east) and y * 70 + 149094.4 (north); height * 70, water at 0. The two places are made by one set of scripts, in `cities/coldbrine`.

## To make it again

`NIFLY` names nifly's folder. `bpy` is needed for the pictures only.

| Command | What it does | Time |
|---|---|---|
| `python cities/coldbrine/spaces.py` | placements, doors, fires, water, plants, held pieces, spots, ground, rooms, for both places; checks the furniture | 15 s |
| `python cities/coldbrine/check.py` | walks from the road to every goal, headroom, the ten metres round the hedge, budgets | 15 s |
| `python cities/coldbrine/backs.py` | every face whose back a walker can see | 60 s |
| `python cities/coldbrine/build.py` | models, far models, bases, sheets and the count, to `draft/Data` (git ignores it), both places | 80 s |
| `python cities/coldbrine/seen.py draw`, then `add` | the hand-over's pictures of both places | 30 min |
| `python tools/handover.py check marshgate` | what stands in no picture, is unread or is not cured | 2 s |

## Counts to expect

| Thing | Count |
|---|---|
| Placements outside | 47 |
| Models | 20, and 14 far models |
| Own sheets | 3: bark, leaf, the body of leaf. Timber, iron, fibre and stone are Coldbrine's |
| Doors | none |
| Outdoor spaces | 3: `WardensHouse`, `BarFoot`, `Channel` |
| Outdoor frames | each is written about the world's axes, `turn` 0; each askew thing has its own turn |
| Spots | 11 |
| Held pieces | 24 |
| Fires | 3: the basket, the hearth, the lamp. The hearth has no light of its own |
| Plants | 70: ten mangroves and sixty reeds at the hedge's ends and on the shore |

## Cost

| Part | Triangles | Limit |
|---|---|---|
| Outside, which is also its heaviest view | 246,835 in 97 draws, 21 once joined | 250,000 and 750 |
| A section of the hedge | about 20,000 | 40,000, `big` |
| The far models, all of them | 18,356 | a seventh of the near ones |

## What the intake has to do

- **`held.json`** gives the boat, its line, the shackles, the pot, the lamp and the rest. None is modelled or drawn here. The rings that the bark has grown over are ours, with what is left of their chains.
- **The channel** is a row of `water.json`, waist deep, at the lake's height. Its bed carries who wades.
- **The house has no door** and stands in the world: its furniture is `outdoors/WardensHouse`.
- **The knotted rope** goes down through a hole in the leaves to the channel. A player who drops there lands in the water.
- **Light in the channel** is the day between the roots. The leaves let none through from above.
- **`LAND.npz`** is the same ground as Coldbrine's: take it once.

## What is left

`progress/WORKLOG.md`, "Left at 90".
