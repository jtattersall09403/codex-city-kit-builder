# Compact shelf consumer replay · 21 December 2026

The usable shelf edge moves inward 18 mm at each end after the independent near, mid and collision prism test. This is a metadata repair. Geometry, UVs, sockets, collision and every standalone NIF byte match the earlier grain stock across all widths. Both room geometry streams also match their earlier equivalents. Existing room designs remain provisional hosts for physical tests. Nothing here approves a final location, installs assets or tests Skyrim.

## Rebuilt consumers

* [Handoffs](handoff.json) for Riana and Ulvarys each reserve three 644 × 327 mm surfaces at 340, 860 and 1,400 mm. Each fixture record comes from regenerated room.json. The moved grid changes the minimum overhead samples to 368.01, 386.90 and 577.88 mm. These are samples. The independently clipped volume is 310 mm high. Test every taller object against its exact position.
* [Native stock](native.json) and [room readback](stock-readback.json) use the rebuilt polygons. [Atlas provenance](atlas-provenance.json) compares the original host bytes plus each isolated stock append, 64 hulls and the sockets. The inherited hosts are frozen controls. This replay uses the updated material metadata on the added stock. Room city.json surfaces and revision hashes change despite unchanged geometry. Earlier and current scales.json hashes are f540e37f91d0fc337b048fe15efbc4e1f43b2c21a8f86d6aaf41d4befa306631 and ad3c2ea4591cd86ac1e97cad1dcd51c19bcb4fc9a37034eb479036a2a82cafae.
* [Compiled requests](actual-supports.json) use a synthetic book on the lower and upper shelves and a synthetic vial on the middle one. Old normalized coordinates now move the low and middle trial positions by −2.52 mm and the upper by +3.60 mm in the second datum coordinate. All 60 [bearing samples](exact-plane-samples.json) on room render and collision are within 0.036 mm. Both rooms refused the oversized item, unknown board, missing board delta, wrong room and wrong returned height.
* [Occupied checks](occupied.json) and [route summary](routes.json) protect existing user and arrival reservations. [Solver output](solver.json) separately records the whole-room trials. The route summary retains the scratch-relative report paths for regeneration. The large reports and intermediate geometry are omitted.
* The adapter uses the unchanged integration blobs in actual-supports.json. Its historical gameBranch marker is f068089. The executed integration checkout was 2d8c1e3c69cfefe363b5738b956d042b3c8a214f. The prove_adapter.py copy changes only the solver timeout from 180 to 900 s to tolerate competing jobs.

## Integration work

The loader reads dimensions from each handoff. No new width constants are needed in the game project. On the measured checkout the only literal shelf references found were docs/design/kit-shelf-proof.json, docs/design/kit-surfaces.md and tools/tests/test_places_kit_shelf.py. Those describe synthetic tests and historical counter checks. Preserve their original scope. The measured static has no game FormKey or ownership record.

Before placing on any shelf, regenerate the local and transformed polygons, top and overhead ranges, clear height and assembled measurements in room.fixedFurnishings. Refresh the handoff, stock proof, native readback for each room, compiled requests and solver audit together. Use the support IDs, current surface measurements, fresh locks and a confirmed owner. Keep inventory and activation references separate. Repeat the check in the final rooms with actual models, camera clearance and native runtime behaviour.

**Cache weakness.** [Adversarial replay](delta.json) confirms a lone stale handoff and the old room readback each fail against current records. In a separate controlled test, changing both the in-memory room fixture and its handoff to the matching old pair still passes tools/places/kit_surfaces.py _inspect with the new readback. Atlas hashes alone cannot distinguish these metadata versions. No project files were changed for this experiment.

For production, add a SHA-256 digest of the completed fixed fixture to the producer's per-room and per-instance native receipt. Compute it independently at export from the freshly measured record. Sort JSON keys recursively, reject nonfinite values, use Python json.dumps with compact separators and UTF-8, and agree the schema version. Include the actual pose, named surfaces, local and world polygons, measurements and user datum. When selecting a native candidate, require the instance identity and compare this digest in _inspect before accepting any board. The recordsSHA256 pairs in delta.json provide old and current test vectors for each host. Extend the adapter tests with stale matched metadata, changed board edges, opposite rotations and duplicate same-piece instances. Rebuild old receipts before requiring the new field. That schema extension remains pending.

## Replay

Run `python check.py /absolute/path/to/DresLedgerShelf/grain-20261221/adapter` to compare this archive with the original published fixture controls. Without an argument the check only tests the current receipts.

Use a clean, prepared Thorn site and an isolated scratch directory. BASE points at the frozen game profile base folder from the earlier contact-20261221/rebuild.py trial using the 22d761e workshop and original scales. Confirm the two baselineAtlas entries before measuring. Run from the workshop root with the pinned Recast checkout, nifwrite binary and dependencies. Use absolute paths. The sourceSHA256 entries in atlas-provenance.json identify the three trial inputs.

```sh
export KIT_PROFILE=game SOIL_PLAN="$PWD/cities/thorn/soil.json" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$TRIAL/source"
for script in dres_ledger_shelf.py shelf_trial.py shelf_export.py
do
    cp "work/Thorn/src/$script" "$TRIAL/source/"
done
export PYTHONPATH="$TRIAL/source:$PWD/work/Thorn/src:$DEPS:$ARGONIA"
python -B "$PROOF/bake.py" "$TRIAL" "$BASE"
python -B "$PROOF/prove_adapter.py" --trial "$TRIAL" --baseline-root "$BASE" --workshop "$PWD" --game-path "$ARGONIA" --out "$TRIAL/adapter" --solve Riana Ulvarys
python -B "$PROOF/delta.py" "$OLD_ADAPTER" "$TRIAL" "$TRIAL/delta.json"
```

## Offline cache check

The scratch guard binds each completed fixture to the verified readback, both NIF digests and the room revision. Run `python guard.py /absolute/path/to/DresLedgerShelf/grain-20261221/adapter` here. It also compares sampled clear heights against native measurements to 0.001 mm. The current pair passes. The earlier stock readback and handoffs, a shifted polygon edge, a changed orientation and a replaced near hash all fail. These checks supplement the game adapter. They depend on an independently retained guard.json and cover only this single-fixture-per-room trial. In a clean export directory containing both freshly verified JSON inputs, the separate `--publish` switch writes the sidecar exactly once. Keep that file immutable when validating a later cache.

## Measured outcomes

The full Riana and Ulvarys solves placed all six trial goods at the requested supports. No blocked user or pair conflict remained. All 9 Riana and 15 Ulvarys stations were reached and both results passed check_batch. This repeat tests the compact shelf. The historical older counter replay remains separate.

From the integration checkout, the initial fast pass ran 20 tests successfully with one environment-dependent skip. The separate opt-in run passed that final method across seven synthetic cases. Both logs are archived. The generated synthetic fixture proof has SHA-256 b7d1983516f78887c35a565cb5ffd9be4d91b57446ba038bfe3ec94c84f9c7b6 on this run. Recreate with the workshop and pinned Recast paths.

```sh
python -B -m unittest -v tools.tests.test_places_kit_surface_batch tools.tests.test_places_kit_surfaces tools.tests.test_places_kit_bindings tools.tests.test_places_kit_shelf
ARGONIA_KIT="$WORKSHOP" KIT_SHELF_PROOF="$TRIAL/synthetic.json" python -B -m unittest -v tools.tests.test_places_kit_shelf.ShelfGeometry
```

The regenerated synthetic proof agrees on every emitted value with docs/design/kit-shelf-proof.json. That file also stores the historical existingCounterReplays section, which the synthetic command does not produce.

### Guarded replay

[Integration revision 81930d5](https://github.com/jtattersall09403/skyrim-argonia/commit/81930d5e69e0420053100727146aa01aa4779f4b) requires independent fixture, room and mesh evidence for these Thorn shelves. See [adapter instructions](https://github.com/jtattersall09403/skyrim-argonia/blob/81930d5e69e0420053100727146aa01aa4779f4b/docs/design/kit-surfaces.md), [replay](guarded_replay.py) and [results](guarded.json). All 34 tests and 102 subtests passed. Stale board metadata failed on all six boards. Both provisional hosts still refuse staging even with the guard. No gameplay or new room credit.
