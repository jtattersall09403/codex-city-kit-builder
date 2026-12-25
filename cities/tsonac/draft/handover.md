# Tsonac's exterior, for the intake

These records are made by `ts_export.py`. The models and textures are not in the repository. Remake them at the commit you take, then compare with the counts.

## Remake it

~~~sh
export NIFLY=/path/to/nifly                                   # built once, see targets/skyrim-se/compile.sh
(cd kits; PYTHONPATH=core:arnesian python arnesian/sleeper_maps.py ../work/ts/maps)   # sheets, about a minute; the first run downloads two CC0 stone photographs
python cities/tsonac/exterior/ts_export.py                    # 30 seconds; writes work/Tsonac/ProjectDraft
~~~

Python 3.12 with numpy, scipy, shapely, embreex, mapbox-earcut and Pillow. A C++ compiler for the model writer.

## Expect

`counts.json` holds every count, and `cost.json` what each model costs to draw. In short: 136 models, 29 texture files, 371 placements, 30 door slots with 31 leaves, and one ground patch.

**The sheet `small`** holds the awning cloth, the window lattice and the lantern panes. It takes the place of `cloth`, `glow` and `lantern`, so those three files are no longer written.

## Take it in

`kit_intake` reads this folder as it stands:

~~~sh
python -m tools.places.kit_intake statics work/Tsonac/ProjectDraft --namespace tsonac
python -m tools.places.kit_intake place work/Tsonac/ProjectDraft tsonac --sections Tsonac/ --namespace tsonac
~~~

Both steps were tried by calling the same functions. They gave 99 bases and 128 rows, before the rock was added (ten bases, 156 rows).

**Rock.** The city brings its own: `ARGTsoRock*`, statics placed with a size (`scale`, 0.6 to 1.35) as well as a turn. No held rock is needed within 30 m of the walls. Each model is open underneath, and every one is set so the ground covers the opening; if the ground there is changed, run `ts_check.py`, whose `rocks` line lists any that show it. One of each is the Hist's stand-in `ARGTsoHist`, which has a spot and a height but no model. The intake puts the held Hist there.

## What each file is

| File | Holds |
|---|---|
| `bases.json`, `refs/` | Models and where each stands, in world units |
| `interactions.json` | Doors. The Xanmeer's pair is one slot with two leaves; `partner` names the second |
| `reservations.json` | Things for you to place: the Hist, planting, water, fires, smoke, signs, stall goods, seats |
| `fires.json` | Every lantern, fire bowl, forge and hearth, by `docs/fire-kit.md`. All are built into the models, so hang none; the flames are the game's. Only rows with `light` true cast one |
| `outdoors/<space>/` | All 21 outdoor spaces furnished: `room.json` (with `world` and `people`), `furnish.json`, `solids.json`. The ids in `in_refs` are furniture of ours and already stand in `refs/` as `yard/<space>/<id>`: do not place them again. Every other row is a held piece or a lot of goods for you to place. `awaiting` rows name held pieces the table does not measure yet |
| `outdoors/pieces.json` | Our 28 kinds of yard furniture in the form of `kits/core/furnish/table.json`, each with the held pieces it stands in for |
| `spaces.json` | Each open space with its ways, pitches, walls, cover and views, and the needs it `serves` |
| `points.json` | 31 named spots for quests, services and law, each on ground the walk test reaches. Also what each stall sells, the empty pitch `quay-cart` and the rootworm ring |
| `LAND.npz` | Ground heights with a blend weight |
| `ground-intent.json` | Ground paint, with each texture described in words |
| `occlusion.json` | 45 planes. See below |
| `lod/lod.json` | The far cut of each model over 512 units |

## Decide or know

1. **The ground is a trial.** It was cut from `cities/tsonac/terrain`, which was rebuilt outside the province build. Fit it again to the pinned ground. The fill reaches 16 m under the Tselan gate and its road, where the trial ground is under water.
2. **Ground texture ids are missing.** `paint_rows` wants an `edid` in each row. The rows here carry a `want` in words, because the game's texture list is not in this repository.
3. **Occlusion planes.** The 45 largest that hold, upright and inside closed stone. Each was tested with 4,320 level and rising lines. A plane was dropped if more than three got out. No reference is placed for them.
4. **The Hist.** The held tree you named fits: its crown reaches 5.9 m and the limit is 8 m.
5. **No far waterfall.** The lead ruled on 23 December 2026 that the province's ground is not raised for a view, so nothing stands in for one. Falling water in the city comes from the carved spouts over the drinking basins, listed as `falling water` in `reservations.json`.
6. **The bedroll in Breakers' Court** is a reservation under the awning. The awning and breaking stone are built.
7. **Stall frames are built.** The dressing guide leaves stalls to the dressing, but the owner's brief for this kit asks for their frames. Each of the 8 is listed as a pitch with `built` true.

## Differs from the records

- The Xanmeer has two front flights, not four.
- There are two bridging rooms over streets, at Masons' Lane and the Water Stair. The earlier plan had eight crossings.
- The old foundations and the masons' cut are entered from inside the Xanmeer, so they belong to the insides.

## Not tested

Nothing has been loaded in the game.
