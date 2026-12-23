# Tsonac's exterior, for the intake

These records are made by `ts_export.py`. The models and textures are not in the repository. Remake them at the commit you take, then compare with the counts.

## Remake it

~~~sh
export NIFLY=/path/to/nifly                                   # built once, see targets/skyrim-se/compile.sh
(cd kits; PYTHONPATH=core:arnesian python arnesian/sleeper_maps.py ../work/ts/maps)   # sheets, 20 seconds
python cities/tsonac/exterior/ts_export.py                    # 30 seconds; writes work/Tsonac/ProjectDraft
~~~

Python 3.12 with numpy, scipy, shapely, embreex, mapbox-earcut and Pillow. A C++ compiler for the model writer.

## Expect

`counts.json` holds every count. In short: 98 models, 23 texture files, 127 placements, 30 door slots with 31 leaves, and one ground patch.

## Take it in

`kit_intake` reads this folder as it stands:

~~~sh
python -m tools.places.kit_intake statics work/Tsonac/ProjectDraft --namespace tsonac
python -m tools.places.kit_intake place work/Tsonac/ProjectDraft tsonac --sections Tsonac/ --namespace tsonac
~~~

Both steps were tried by calling the same functions. They gave 99 bases and 128 rows. One of each is the Hist's stand-in `ARGTsoHist`, which has a spot and a height but no model. The intake puts the held Hist there.

## What each file is

| File | Holds |
|---|---|
| `bases.json`, `refs/` | Models and where each stands, in world units |
| `interactions.json` | Doors. The Xanmeer's pair is one slot with two leaves; `partner` names the second |
| `reservations.json` | Things for you to place: the Hist, planting, water, fires, smoke, signs, stall goods, seats |
| `lights.json` | Every fitting. Only those with `casts` should have a light |
| `spaces.json` | Each open space with its ways, pitches, walls, cover and views |
| `LAND.npz` | Ground heights with a blend weight |
| `ground-intent.json` | Ground paint, with each texture described in words |
| `occlusion.json` | Proposed planes. See below |
| `lod/lod.json` | The far cut of each model over 512 units |

## Decide or know

1. **The ground is a trial.** It was cut from `cities/tsonac/terrain`, which was rebuilt outside the province build. Fit it again to the pinned ground. The fill reaches 16 m under the Tselan gate and its road, where the trial ground is under water.
2. **Ground texture ids are missing.** `paint_rows` wants an `edid` in each row. The rows here carry a `want` in words, because the game's texture list is not in this repository.
3. **Occlusion planes.** The asset methods ask for 40 or more. The place check in skyrim-argonia allows none in the open world. The file holds 60 proposed and none is placed.
4. **The Hist.** Keep its crown within 8 m of the trunk, or it hides the Xanmeer's portal from the quay.
5. **Stall frames are built.** The dressing guide leaves stalls to the dressing, but the owner's brief for this kit asks for their frames. Each of the 8 is listed as a pitch.

## Differs from the records

- The Xanmeer has two front flights, not four.
- There are two bridging rooms over streets, at Masons' Lane and the Water Stair. The earlier plan had eight crossings.
- The old foundations and the masons' cut are entered from inside the Xanmeer, so they belong to the insides.

## Not tested

Nothing has been loaded in the game.
