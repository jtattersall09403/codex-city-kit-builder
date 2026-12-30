# Plants: ask for what grows from earth, build what climbs

For every kit, outside and in. Owner of this page: the kits lane.

A plant looks false when it is a picture held up on a flat sheet. Skyrim uses pictures of leaves too, but never one alone: small pieces, bent and tilted, two deep, standing off the wall. This page gives you both halves of the cure.

| The plant | Who makes it | How |
| --- | --- | --- |
| In a pot, a trough, a bed or the ground: ferns, bushes, flowers, palms, bananas, trees | The game already has it | You write one row. Our intake puts the plant there |
| On a wall, a post, an arch or a trellis, or hanging over a parapet | You, from `kits/core/lite/climber.py` | It must fit your wall, and the ivies we hold are temperate, flowerless and at most 3 m wide |
| Hist trees | The game's | A row in `reservations`, as before |
| Reeds, grass and wild trees outside the walls | Ours | Leave them out |

## How Skyrim does it

Measured on 23 December 2026 from the models themselves: Skyrim's three wall ivies, three more from the mods we use, hanging vines, moss, potted ferns, tropical shrubs and small trees.

| | Wall ivy | Hanging vine | Potted fern | Tropical shrub | Small tree |
| --- | --- | --- | --- | --- | --- |
| Triangles | 76 to 456, about 60 for each square metre of wall | 195 to 400 | 128 in 8 fronds, without the pot | 384 to 1,443 | 1,179 to 2,783 |
| Pieces | 16 to 85, each of 5 to 7 triangles and about half a metre across | 14 to 20 | 8 | | |
| Leaves deep, on average | 1.6 to 2.8 | 3.2 | | 2.6 | |
| From the wall to the outermost leaf | 0.22 to 0.25 m on a flat wall, more where it spills over a top | 0.86 m through | | | |
| Tilt off the wall: a tenth, half, nine tenths of it | 5, 14 to 24 and 39 to 78 degrees | 22, 59 and 87 | | 29, 51 and 73 | |
| Leaf sheet | 512 pixels for 1.4 m, half of it empty | | 512 | 128 by 512 | |

All of them cut the leaf's edge with an alpha test, never a blend. Nearly all are two-sided. Their normals lean upward, so a wall of leaf takes light from the sky. Wall ivy does not move in the wind. Its colour is a dark olive, 70 72 22 on average: ours were far too green.

## A plant that grows from earth

1. **Model the pot, the trough or the bed, with bare earth in it.** Stop the earth a hand below the rim.
2. **Write its row** in the function that makes the pot, so every copy has one. Outside, rows go in `draft/plants.json`, in world units. In a room they go in `plants` in its `room.json`, in metres.

```json
{"id": "steps-east-pot-3", "kind": "palm", "at": [8120.0, -6244.5, 611.0], "tall": 1.7, "wide": 1.4, "fixture": "ARGThoPlantPot"}
```

| Field | What it says |
| --- | --- |
| `kind` | `fern`, `leafy`, `shrub`, `flowering`, `palm`, `banana`, `slim`, `tree` or `tallpalm`. `KINDS` in `kits/core/lite/plants.py` says what each is for and how tall it may be |
| `at` | The soil it stands in, not the foot of the pot |
| `tall` | Metres from that soil to its top |
| `wide` | The most it may fill, in metres across. Write it beside a wall, a door or a walk |
| `turn` | Only where it matters |
| `fixture` | The pot's key, or `built in` for a bed that is part of a larger model. Leave it out for a plant in open ground. `joint` is a joint of the paving planted on purpose |
| `why` | For a `joint` only: the reason it is planted. It must leave the walk clear |

**A plant's foot is never on paving or a floor.** It stands on bare earth, in a pot, in a bed with a rim round it, or in a joint marked as above. The game's intake reads what is under each foot from the real triangles and refuses a plant that breaks this. Ask it yourself where you write the rows, with the triangles you built: `plants.unfounded(rows, T)` lists each foot with nothing under it, and `over = plants.roofed(built)` with `over(x, y, z)` says whether a deck, a boat or a stair lies over a root, so that no reed comes up through it.

**A shore, a ledge and a yard are planted in stands.** Reeds, lily leaves and grass by the height of the ground over the water, thick here and none there; on a ledge, clumps of fern and grass of unlike size bent over the edge, with gaps. Cards scattered evenly read as bare ground, and fill the heaviest squares: a tussock of earth with a few stalks, and the game's reed rooted in it, costs less and reads better. What floats lies 0.045 m over the water's level, or only its flower shows.

3. **Draw it** in your pictures with `plants.draw(bpy, plants)`; `unit=70` for `plants.json`. It is a plain stand-in that shows where and how big.
4. **Check it.** `python kits/core/lite/plants.py check cities/<city>/draft`, and `python tools/register.py check <kit> --here` runs it too. It fails on a pot with no plant, a plant of your own still in the export, and a height or a width no plant of ours fits. A pot that is meant to be bare has `Empty` in its name.

Leave a clear way past every pot. Give a tree real room. A tree 5 m tall spreads about 3 m, and needs a bed at least 1.5 m across, or a ring in the paving. On a roof it needs a trough people can believe holds its roots.

## A plant that climbs or hangs

```python
from lite import climber
from sheets import leaf
LEAF = leaf.Leaf(plants=(*leaf.CLIMBER, 'bush', 'fern', 'ivy', 'bloom'), form='heart', size=1., low=(40, 54, 20), high=(118, 130, 52), bloom=(176, 34, 104))
LOOK = climber.Look(cells=leaf.cells(LEAF), leaf='leaf', stem='wood', flower=.6)

face, holes, over = climber.wall(triangles, foot, out, 3.4, 4.2, opening)      # read from the wall as you built it
climber.climb(m, face, 1.7, LOOK, high=3.9, wide=2.7, holes=holes, seed=4)     # up the wall from its foot
face, holes, over = climber.wall(triangles, top, out, 3., -2.8, opening)       # the same wall, from its top down
climber.spill(m, face, .1, 2.9, LOOK, drop=2.3, holes=holes, over=over, seed=5)
```

1. **Paint your own leaf.** `form` is `heart`, `lance` or `lobed`; `size` 1 is a leaf 7 cm long. Set the two greens and the flower. Two cities never share a leaf.
2. **Let the wall shape it.** `climber.wall` finds the lean of the wall, its doors and windows, whatever stands out from it, and how far the coping reaches.
3. **Put it in the wall's own model,** as `m`. It then adds one draw to the building, and none when the building has that leaf sheet already.
4. **Choose few places and make them full.** One wall well covered reads better than ten small tufts. Give each a reason: a trough on the roof above, or earth at the foot.
5. **Look along the wall,** not only at it. A flat plant is found out from the side. Ivy is many sprays of 16 to 36 cm, each of two cards bent out and down and dark at the stalk; larger cards read as a picture stuck on.
6. **On a bank or a cliff** a creeper alone hangs like a curtain. First rocks of every size, then roots that hug the slope, then a short spill from the brow.

Held pieces tried for this job, so you need not try them again: Skyrim's `ivy01` to `ivy03`, the mods' `ivy04` to `ivy06`, `wtivywall`, `cornerivyl`, `smallivy`, the `hangingvines` and hanging moss. They are well made, but each has one fixed shape, none flowers, and the leaf is a cold country's.

A climber 3 m wide and 4 m high costs 1,600 to 2,600 triangles; green 3 m long over a parapet costs 900 to 1,900. Thorn's copy with all 219 of its old creepers remade came to about 240,000 triangles, a third of a city's whole budget: aim for sixty to a hundred. In the far model leave it out, or give it one bent sheet of a few triangles.

`tests/test_plants.py` holds the recipe to the measured depth, tilt and cost.

## What each city needs

Looked at on 23 December 2026, in each city's code and pictures.

- **Thorn.** The worst. `IvyHang` is one flat picture, `BloomHang` and `BloomClimb` are 5 to 17 large cards, and its pots, bushes and trees are crossed cards. All go: the first three to `climber.py`, the rest to rows in place of `planting.jsonl`.
- **Tsonac.** `vines` in `sleeper_kit.py` is bent and has two ranks, which is why it looks better from afar. Close to, each strip is as broad as a tablecloth and the row reads as a green blanket over the wall ([its hill street](images/materials/plants-tsonac.jpg)). Lay `climber.spill` there, with a broad lance leaf (`form='lance'`, `size=1.6`). Its ferns and trees are drawn for pictures only, so nothing of them reaches the game: each `planter` in `reservations.json` becomes a row or two.
- **Gideon.** Its creepers are leaves modelled one by one, with real depth, and stay. The city is short of plants. New pots and beds are rows.
