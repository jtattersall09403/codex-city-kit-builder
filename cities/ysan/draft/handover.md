# Ysan's outside, for the intake

The models and textures are not in the repository. Make them again at the commit you take, then compare the counts. The insides (the drowned hall and the room in the giant's head) come from `build/ysan-interior` (pull request 11), with a handover of their own.

## Make it again

```sh
export NIFLY=/path/to/nifly                 # built once: targets/skyrim-se/compile.sh
mkdir -p work/scratch
python cities/ysan/plan.py                  # where everything stands: refs, fires, doors
python cities/ysan/yards.py                 # the nine outdoor spaces, spots, LAND.npz; after plan.py
python cities/ysan/held.py                  # held pieces that stand as statics: tents, lanterns, herbs, the pot
python cities/ysan/build.py                 # models, far models and sheets, into draft/Data
python -m unittest tests.test_ysan
```

Python 3.12 with numpy, scipy, scikit-image, fast-simplification, embreex, mapbox-earcut and Pillow. The first run takes about two minutes, the giant most of it; after that only a changed piece is made again.

## Expect

| | |
|---|---|
| Placed pieces (`refs.jsonl`) | 33 |
| Models | 29, of which 2 are door leaves |
| Far models (`lod/lod.json`) | 17, with 6,430 triangles in all |
| Own sheets | 4: YsaStone, YsaSea, YsaScale (2048), YsaFibre (1024); 27 MB with their normals |
| Doors (`interactions.json`) | 2 |
| Fires (`fires.json`) | 7 |
| Outdoor spaces | 9, with 89 things of the held kind |
| Spots (`spots.json`) | every id of the brief, and the working places |

Cost outside: 118,495 triangles and 93 draws, against 120,000 and 250.

## Know this

1. **`turn`** in `refs.jsonl` and `spots.json` runs with the clock from north, in radians.
2. **The ground.** `LAND.npz` is the real ground made level under the giant's hand, its feet and the lid behind its seat, and under the cook fire, the shed, the mason's bench and the lane of piles. Everything else is left as it was.
3. **The sheets named `TsoIn_*`** are Tsonac's inside sheets, used for timber, paving, slab and rubble. They must be there before Ysan is.
4. **The last arch's door** is waist deep in the sea, never on the sea bed. The lid behind the seat opens from below only.
5. **Smoke.** The kiln's row in `fires.json` asks for the game's own smoke. The view from the road depends on it.
6. **The head** has no door. Its hall (`ARGYsaHeadHall`) is a model of its own, placed in the same frame as the head. Its lantern is built in and has its row in `fires.json`.
7. **Plants.** None of the kit's own, and no rows: shore grass and reeds are the world's.
8. **Tents** are held woven reed tents: rows in `held.json`.
9. **The smugglers' chest** is for you to place: the held "small chest", locked, at the spot `smugglers.chest` in the hollow of the jetty's south side. It must open and hold the hollow's reward. Every other container is a row in its space's `furnish.json`.

## Differs from the brief

- The brief lets the giant stand anywhere on the spit. It stands on the south lobe, facing south. From the island and the jetty's end it would otherwise have the head right in front of it.
- Five square piles, 3 to 7.4 metres high, one for each size of block.

## Left at 90

One reader without a brief looked at 22 pictures. What was plainly broken is cured. This is left:

- From far off the head reads as a lump of rock until a walker comes nearer.
- The torso is lumpy from straight behind and straight in front. Its feet, hand and spines say what it is.
- The kiln's draw mouth faces south, so from the west it is a white bottle with a stone porch. Its smoke is not in the pictures.
- One scale pattern does for the whole giant; the old and new stones among it break it up.
- Seen at full zoom, a hair of light shows along the edge of one leg, between two slabs.
- The jaw, seen from the water, lies on props over a hollow in the sand.
