# Ysan's outside, for the intake

The models and sheets, outside and inside, are on the branch `export/ysan`, with each file's hash. The rooms (the drowned hall and the room in the giant's head) have a handover of their own, in `rooms/`.

## Make it again

```sh
export NIFLY=/path/to/nifly                 # built once: targets/skyrim-se/compile.sh
mkdir -p work/scratch
python cities/ysan/plan.py                  # where everything stands: refs, fires, doors
python cities/ysan/yards.py                 # the nine outdoor spaces, spots, LAND.npz; after plan.py
python cities/ysan/green.py                 # the game's own plants asked for, in hand-picked beds
python cities/ysan/held.py                  # held pieces that stand as statics: tents, lanterns, herbs, the pot
python cities/ysan/build.py                 # models, far models and sheets, into draft/Data
python cities/ysan/inside/export.py         # the same for the rooms
python -m unittest tests.test_ysan
```

Python 3.12 with numpy, scipy, scikit-image, fast-simplification, embreex, mapbox-earcut and Pillow. The first run takes about two minutes, the giant most of it; after that only a changed piece is made again.

## Expect

| | |
|---|---|
| Placed pieces (`refs.jsonl`) | 55 |
| Models | 41 outside, of which 2 are door leaves, and 15 for the rooms |
| Far models (`lod/lod.json`) | 25, with 8,358 triangles in all |
| Own sheets | 7: YsaStone, YsaSea, YsaScale, YsaBand, YsaDeep (2048), YsaCloth, YsaFibre (1024) |
| Doors (`interactions.json`) | 2 |
| Fires (`fires.json`) | 7 |
| Outdoor spaces | 9, with 89 things of the held kind |
| Plants (`plants.json`) | 64 rows of the game's own |
| Spots (`spots.json`) | every id of the brief, and the working places |

Cost of the heaviest view: 174,002 triangles, 32 draws once joined (144 before), 11 sheets, 5 lights. All inside the limits.

## Know this

1. **`turn`** in `refs.jsonl` and `spots.json` runs with the clock from north, in radians.
2. **The ground.** `LAND.npz` is the real ground made level under the giant's hand, its feet and the lid behind its seat, and under the cook fire, the shed, the mason's bench and the lane of piles. Everything else is left as it was.
3. **The sheets named `TsoIn_*`** are Tsonac's inside sheets, used for timber, paving, slab and rubble. They must be there before Ysan is.
4. **The last arch's door** is waist deep in the sea, never on the sea bed. The lid behind the seat opens from below only.
5. **Smoke.** The kiln's row in `fires.json` asks for the game's own smoke. The view from the road depends on it.
6. **The head** has no door. Its hall (`ARGYsaHeadHall`) is a model of its own, placed in the same frame as the head. Its lantern is built in and has its row in `fires.json`.
7. **Plants.** None of the kit's own. `plants.json` asks for 64 of the game's: leafy shrubs, palms and tall palms, clear of every way and of the haulway.
8. **Tents** are held woven reed tents: rows in `held.json`. The stone-seller has none: her shop stands under our own awning (`ARGYsaHandShop`), and her lantern and herbs hang from its bar.
9. **What moved since the last take:** the head stands at (-9.5, 14.8), turned -50 degrees, sunk .35 m, and ends in a broken neck. The giant stands at (-60, -21), turned -95 degrees, 1.80 m up. `ARGYsaHeadLife` stands in the head's own frame and `ARGYsaHandShop` in the giant's. The haulways have a bed of their own. `LAND.npz` has changed with them.
10. **The smugglers' chest** is for you to place: the held "small chest", locked, at the spot `smugglers.chest` in the hollow of the jetty's south side. It must open and hold the hollow's reward. Every other container is a row in its space's `furnish.json`.

## Differs from the brief

- The brief lets the giant stand anywhere on the spit. It stands on the south lobe, facing south. From the island and the jetty's end it would otherwise have the head right in front of it.
- Five square piles, 3 to 7.4 metres high, one for each size of block.

## Left at 90

Twenty-six pictures, all read cold by readers without a brief. None is broken. Both readers of the outside called it a stone colossus and its head at the first look. What was plainly wrong is cured. This is left:

- The check of the walk still lists `ARGYsaPlatform`: its rays go up through the gaps between the boards. The solid is as deep as the beams under them, and nothing hangs in a walker's way.
- Straight from behind, the head shows neither eye nor jaw, and a reader took it for a spiked dome of unknown use. From every other side it was read as a head.
- The bed of the haulway ends in a ragged edge on the sand. The game's ground paint should run up to it.
- The floor and roof of the mouth are pitted stone with few joints to be seen.
- The awning's underside shows a bright patch where the sun comes past the giant's arm. That is the light of our picture.
