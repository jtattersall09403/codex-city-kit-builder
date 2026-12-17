# Gideon exterior performance trials

Keep the modular survey editable. Test `--limit 300` first if mesh storage matters. Test `--limit 800` if profiling points to submission cost. Both preserve the authored near and distant triangles. **Skyrim SE frame time and memory still need measurement.**

## What changed

The exporter groups nearby fixed pieces in the same section and exterior cell. It expresses their offsets and rotations relative to the first piece so repeated arrangements can share one NIF. Pieces with matching materials share shapes. The score favours repeated groups that save many shapes for few additional stored triangles. Doors, the hatch, strongbox, wall lamps, signs and climbing plants remain independent.

`--limit` controls that weighted cost per saved near shape. `--span` bounds the spread of member origins along each axis in metres, with a default of 10. Both are tunable search parameters. A wider group can stay visible when only one corner is in view.

## Measured survey snapshot

The frozen `atlas/city.json` had SHA-256 prefix `a9b6c841e847633c`. All three SSE exports contained 9,691,552 placed near triangles, 1,057,650 distant source triangles, 9,030 collision boxes and 2,903 kit sockets. New surveys and the separately registered project site need fresh measurements.

| Export | References | Near shapes | Distant shapes | Near NIF MiB | Distant NIF MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Modular | 3,390 | 13,471 | 10,322 | 121.29 | 20.21 |
| 300 | 2,148 | 9,248 | 6,756 | 137.57 | 23.37 |
| 800 | 1,683 | 7,203 | 5,173 | 174.25 | 30.32 |

Shapes count placed BSTriShapes. Sizes count each referenced NIF once on disk and exclude textures. The camera model tests axis-aligned object bounds against a four-by-three frustum. Bounds touching the five-by-five cell neighbourhood use near geometry. Remaining visible objects use all available distant source geometry. This excludes terrain, actors, occlusion, fading, batching, shadows and extra shader passes. Actual draws depend on the engine and generated world LOD.

| Across 4,491 cameras | Median shapes | 95th percentile shapes | Median triangles | 95th percentile triangles |
| --- | ---: | ---: | ---: | ---: |
| Modular | 1,022 | 8,735.5 | 882,208 | 4,930,456 |
| 300 | 819 | 5,744.5 | 908,479 | 4,990,217 |
| 800 | 701 | 4,360.5 | 938,893 | 5,062,482.5 |

At 800, 4,134 views showed fewer shapes and 182 showed more. At `Ground-Temple-entry-Edge`, the estimate rose from 87 to 132 shapes and from 86,284 to 131,079 triangles. Try a smaller span there. At `StreetEdge`, shapes fell from 4,552 to 2,383 while triangles rose by 146,361.

## Reproduce the comparison

Complete [review and transfer](argonia.md) in a clean work tree. Confirm the current Gideon world X and Y in `ProjectDraft/registration.json`. Replace the example anchor when it changes. Use a new output directory for each trial.

~~~sh
cd work/Gideon
export PYTHONPATH="$PWD/../project" OPENBLAS_NUM_THREADS=1
for limit in 300 800
do
  out="../scratch/survey-$limit"
  python src/consolidate.py "$out" --anchor -242503.7 -450.6 --limit "$limit" --export || exit 1
  python src/packcheck.py "$out" || exit 1
done
~~~

Read each trial's `Review/packcheck.json` and sort `Review/packing-views.csv` by both deltas. `survey/groups.json` maps each output row to original layout indices. The checker reads the saved SSE files, compares transformed triangle corners, packed directions, half-float UVs, texture bindings, collision triangles and layers, then checks sockets, cells and interactive placements. Independent meshes must match byte for byte. Both trials passed. The largest position difference was below 0.00009 game units.

For a registered trial, run the same pair inside the independent project build after export and before moving its meshes. Use the absolute script paths from `work/Gideon/src`. Pass `--camera-dir` to the checker for matching site cameras or `--no-views` for readback alone. Keep each site's placements and meshes together.

## Acceptance in game

Stage each candidate separately. Rebuild navigation and world LOD. Walk the temple entry, streets, stairs and docks with a follower. Check doors, lighting, collision, seams and cell transitions in both directions. Repeat a fixed route under the same hardware, save, weather, vegetation and shader settings. Record CPU and GPU frame times, high-percentile stalls and peak memory during travel and combat before choosing an export.

See the Creation Kit guides to [statics](https://ck.uesp.net/wiki/Static) and [visibility and optimization](https://ck.uesp.net/wiki/Bethesda_Tutorial_Optimization). In the downstream checkout, consult `docs/research/new-art/skyrim-asset-pipeline.md` for SSE records and collision, and `docs/research/new-art/vegetation-and-vessels-by-hand.md` for shared boat materials and foliage shader costs.
