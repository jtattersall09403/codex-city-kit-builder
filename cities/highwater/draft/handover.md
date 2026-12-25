# Highwater: handover

Everything in this folder stands in the frame of the brief: kit metres become world units by x * 70 - 112000 (east) and y * 70 + 166185 (north); height * 70, water at 0. `rooms/Cavern` has its own frame, in metres, with the lower lake's water at z 0.

## To make it again

Python with numpy, scipy, shapely, Pillow, mapbox_earcut, embreex, scikit-image and fast-simplification; `NIFLY` names nifly's folder. `bpy` is needed for the pictures only.

| Command | What it does | Time |
|---|---|---|
| `python cities/highwater/plan.py` | placements, spots, rain ponds, the ground, reservations | 2 s |
| `python cities/highwater/spaces.py` | seven outdoor spaces, the cavern with its house, fires, held pieces, the pair of doors; checks the furniture | 15 s |
| `python cities/highwater/build.py` | runs `check.py`, `below_check.py` and `backs.py`, then writes models, far models, bases and sheets to `draft/Data` (git ignores it) | 60 s |
| `python cities/highwater/seen.py`, then `python tools/handover.py check highwater` | enters every gallery picture in `draft/seen.json`, beside what readers have said of it, then says what stands in no picture, is unread or is not cured | 5 s |
| `python cities/highwater/backs.py` | every face whose back a walker can see | 5 s |
| `python cities/highwater/look.py OUT`, `below.py OUT` | the pictures | 40 s each |
| `python tools/register.py check highwater --here` | the register | 5 s |

Run `plan.py` before `spaces.py`: the second adds the spots of the cavern to `spots.json`.

## Counts to expect

| Thing | Count |
|---|---|
| Placements outside | 39, each model once |
| Models | 53, and 23 far models |
| Own sheets | 12, at 2048: two of the leaf's top, its rim inside and outside, its under side, horn, the petal's inside and outside, moss, rock, flowstone, shingle |
| Shared sheets | `TsoIn_timber` (Tsonac's), `YsaFibre` (Ysan's) |
| Doors | one pair, `highwater/hole` and `highwater/cavern/throat`: a dark passage, no leaf |
| Rooms | 1: `rooms/Cavern`, with the house in it |
| Outdoor spaces | 7: Flower, FirstLeaf, RampFoot, BoatLeaf, NetLeaf, ReedLeaf, HoleMouth |
| Spots | 42, of them 18 for the game's own effects in the cavern (shafts of day with drips, glow round the weed) |

## Cost

| Part | Triangles | Limit |
|---|---|---|
| Outside | 244,650 in 118 draws, 67 once joined | 250,000 |
| Its heaviest view | 217,583 in 63 draws once joined | |
| The flower | 26,758 | 40,000, `big` |
| A leaf | 14,366 to 14,690 | 40,000, `big` |
| The floating house | 17,200 | 40,000, `big` |
| The cavern with the house | 133,220 | 135,000, its own bound |
| The cavern's walls | 38,793 | 40,000, `big` |
| The far models, all of them | 4,632 | a seventh of the near ones |
| Lights reaching one spot | 3 at most | 6 |

## What the intake has to do

- **`held.json`** gives every held piece outside: `base`, `pos` and `rot` in world units, or `want` where the piece is described and not chosen (clothes on the flower's stamens). `rooms/Cavern/room.json` has the same list, `held`, in metres.
- **The boat** is `ArgoniaOwn.esp:00C014` at 0.85 of its size, with its own +y taken as the bow. If that is its stern, turn it about. The bunk and the chest are to be seated on the hull's real triangles.
- **The Hist shoot, the frogs and the bones** are rows of `reservations.json`. None is made here.
- **`LAND.npz`** wears the ground down at 190 corners round the hole, the gutting stone and the basket's stake, and nowhere else.
- **The five rain ponds** are rows of `water.json`: flat water 5 centimetres over the leaf's hollow.
- **`plants.json` is empty on purpose.** Reed and grass on open ground are the game side's.
- **Light in the cavern** is in `room.json`: `ambient`, `lights` and `fires`. None casts a shadow but the window's lamp. `fog` says the steam. `spots` of kind `effect` say where a shaft of day, its drip or a glow hangs. The weed itself is ours, `ARGHigCaveWeed`.
- **The two darks** stand about the foot of their opening and look out along +y; `interactions.json` has their place, turn and arrival.

## What differs from the brief's proposal

The reasons are in `progress/WORKLOG.md`.

| Thing | Proposal | Built |
|---|---|---|
| Leaves 1 to 4 | (-50, -16), (-32, -8), (-14, -4), (10, 17) | (-46.6, -17.2), (-33, -8), (-19.4, -16.7), (10, 19) |
| Leaf 9 | slopes east | slopes to the north-east |
| Leaf 3 to leaf 4 | not said | not joined: 19 metres of air |
| The hole | (14, 26) | (14, 12.6), at the foot of the bank under leaf 4's southern rim |

## What is left

`progress/WORKLOG.md`, "Left at 90".
