# Tsonac · the exterior, built

The whole city is one short chain. Nothing is baked. Every step runs in under a minute.

| File | What it does |
|---|---|
| `ts_plan.py` | The plan as data: streets with their levels, stairs, planting beds, gates, and 29 buildings |
| `ts_build.py` | Raises the city from the shared stone pieces, one merged model a building |
| `ts_street.py` | What stands in the streets for good: stall frames, fire bowls, basins, benches, carved stones, sign brackets, the paved end of each road |
| `ts_check.py` | Faces that look the wrong way, thresholds with no landing, too many materials |
| `ts_walk.py` | Walks the city on its collision alone: every street, stair and door, and the summit |
| `ts_scene.py`, `ts_render.py`, `ts_views.json` | Pictures from fixed views. Trees, rocks, water and light are stand-ins |
| `ts_export.py` | Skyrim SE models, textures, far cuts, ground patch and the draft records |
| `ts_spaces.py`, `ts_ground.py` | Records of open spaces, ground paint and planes that hide what stands behind |
| `ts_buildings.py` | `cities/tsonac/buildings.json`, for whoever builds the insides |
| `ts_table.py` | `cities/tsonac/BUDGET.md` |

The pieces are in `kits/arnesian/sleeper_kit.py` and the sheets are painted by `kits/arnesian/sleeper_maps.py`. Both stand on `kits/core/lean.py`.

One round:

~~~sh
(cd kits; PYTHONPATH=core:arnesian ../.venv/bin/python arnesian/sleeper_maps.py ../work/ts/maps)   # only after a change to a sheet
python cities/tsonac/exterior/ts_check.py & python cities/tsonac/exterior/ts_walk.py & python cities/tsonac/exterior/ts_scene.py --land & wait
blender -b -P cities/tsonac/exterior/ts_render.py -- $PWD/work/ts/r East,HistSquare 1200 6 [dusk]
~~~
