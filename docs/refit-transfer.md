# Stream a Skyrim SE transfer check across the trial registry

Run from a full workshop source checkout with Python 3.12 and the packages in requirements.txt. Build the local writer as described in docs/site-kit.md, substituting the repository root for KIT. Provide a trusted downstream Argonia checkout for the Python NIF readers. Use a recorded refit.json from the same design and a fresh output directory.

~~~sh
export PYTHONPATH=/absolute/path/to/skyrim-argonia
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B tools/refit_transfer.py work/Gideon/Review/refit.json \
  --root "$PWD" --writer /absolute/path/to/nifwrite --output ../TransferTrial
~~~

The CLI refuses optimized Python because the exporter uses assertions for file and mesh checks. Disk usage stays small by regenerating one stock key at a time, decoding each temporary NIF and deleting it immediately. Plan temporary space for the largest single model. Large meshes can require much more RAM than their file size during fabrication. No complete atlas or plugin is written.

## Method

1. Compile each trial independently with the live registry. Compare the placement count with the record and identify the constructor, closure data and arguments behind each key. A name resolving to multiple constructor fingerprints stops the run.
2. Select the default game assembly profile with opaque vegetation. Use the precise growth path for detached sites. Share a NIF when the stock name and exported scale agree. Uniform scale can remain on the reference. Key names, recipes and module hashes are audit evidence. They do not establish interchangeability of differently authored stock.
3. Exercise both levels through the writer for each referenced variant. Use the same local packing and NIF readback checks as compose_costs.py. Verify shader flags, texture paths, index counts, rendered coordinates and decoded collision corners. Record distant foliage omissions explicitly. Keep the smaller proxy bounds for independent furniture and container reservations.
4. Rebuild each trial at its native pose and at 17, 90, 156 and 274 degrees with the fit test translation. Use the recorded world offsets to test cell boundaries and negative coordinates. Verify placement ownership, scale, yaw, stable identities within each trial, transformed sockets, matching door hosts and separate reservations. One local NIF can serve multiple references and registrations. The writer does not need to rotate and re-emit identical meshes.

## Interpreting results

* **coverage.json** gives counts, numeric maxima, missing far placements, unsupported records and the exact offsets. Check both errors and failed. Inspect changedDuringRun before claiming a current snapshot. legacyGrowthBlocked counts placements whose historical growth bucket would fail precise placement.
* **manifest.json** identifies inputs, the writer, scale table and per-key constructor fingerprints. Trial indices start at zero.
* **stream.gz** contains a JSON object per line for each key, with trial indices, sockets, both levels, NIF hashes, geometry costs and texture dependencies. File totals count distinct transferred variants across independent examples.
* **frames.gz** contains one compressed JSON dictionary keyed by trial index. The per-trial reports count every placed shape and triangle. Summing independent trials gives no meaningful gameplay frame budget.

Near and distant inventories are separate. Measurements omit DDS validation, world LOD, destination links, in-game lighting, actor clearance, engine culling, registration into a shared world and runtime performance. The registry has no coherent world origin for all examples. A door-frame check establishes a matching physical seat. It cannot prove travel or return placement.

## Check the effect of an optimization

Keep the previous trial output. Repeat with the same refit, writer and poses. Run `python -B tools/refit_delta.py ../Before ../After > delta.json` from the full checkout. A differing pose, ownership, reservation, frame digest, layout or scale needs review before comparing costs. The tool checks file totals against the receipts. It records every changed NIF, including material-only changes with unchanged triangle counts. Review the most expensive trial at each distance as well as all increased costs. Changing an assembly may justify different addresses. Treat that as a new baseline with fresh review.

For each altered family compare independently rendered grey and textured views from the same eye, including the silhouette and open joints. Recheck contacts and collision even when render triangle counts match. Look at adjacent active cells before estimating texture savings. Keep the evidence as an engineering comparison until a runtime test confirms the effect.

## Find expensive variants

Run `python -B tools/refit_triage.py ../After --top 10 > ranking.json`. Each cost column has its own witness. A recipe with ten alternate layouts occupies one ranking slot per metric. Look up its peak trial number in the original refit or its peak scale key in the stream. Check which near items have no matching distant file.

To test limits established on the recipient’s machine, add flags such as `--limit stock.near.tri=12000 --limit trial.far.shapes=300 --fail-on-limit`. These numbers illustrate the syntax. Each limit compares all samples including variants outside the top ten. An exact match is allowed. A breach returns status 1 with the report. Stock supports tri, shapes, coll and bytes. Trial supports tri, shapes and coll. Distinguish unique file costs from repeated submissions, and measure the active cell with its neighbours and lights in the game.

If terrain work dominates, retain the exposed coping, end returns and dimensional wear while reducing hidden subdivisions in the fitted stone beds. Check walked surface heights and the collision footprint separately. For bundled roofs inspect the cut fibres at head height and the sky behind the weather skin. For tile roofs, `roofing.compact_hips(lib, selected_keys)` returns a new registry for explicitly named, inaccessible hips. Inspect every placement of each key, including sightlines from neighbouring galleries, terraced paths and wall walks. Keep the original whenever access is unknown or close approach is possible. Test both versions at grazing angles and inspect the transition to distant stock. A cost ranking alone cannot choose a substitute.
