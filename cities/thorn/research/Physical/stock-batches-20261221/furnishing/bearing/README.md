# Independent stock readback, 21 December 2026

These offline probes measure the game profile export with the interior preset. Run `python check.py` here for consistency checks on the archived results. No 90% claim, packed cell, native binding, room navigation or runtime result follows from this bench.

## Finding

The 200 mm shelf inset reached the inner cedar posts and collision hulls on both sides of all nine boards. Straight vertical probes alone missed the failure on the broad stock. The narrow shelf returned a first obstruction just 173.39 mm above the low board in the near cut. The compact shelf returned 169.41 mm on the high board in forced mid. Clipping every triangle against the usable volume caught the side faces even when vertical probes missed them. Worst intrusion was about 12.53 mm.

The 218 mm inset moves each edge inward 18 mm. Supported widths now measure 644, 884 and 1,164 mm. All three retain 327 mm depth. The old and new NIF bytes agree for every common piece and cut. Only the declared usable area changes for the shelf. Rebuild all surface handoffs, world polygons, clearances and derived placements before using them.

* Read 13 pieces in each cut including the host. Compared all corners, material groupings, normalized normals, UV repeats and orientation, vertex colours, near collision corners and layers, and absence of mid collision. Coordinate scale is 70 game units per metre. Sockets come from the atlas for separate placement. NIF readback does not attest socket records.
* Cast 23,175 probes across near, forced mid and near collision. Six counter polygons use 25 × 17 positions each. Nine shelf polygons use 25 × 23, including seams and both sides at 0.2 mm. Each stream meets the 1.5 mm top tolerance. All 15 prisms from 1.5 mm above the plane to 310 mm are clear. The lowest sampled shelf overhead is 366.43 mm. Keep the proven continuous clear zone at 310 mm. Taller objects need individual volume tests. Counter probes have no overhead hit in isolated stock.
* The 5,850 underside probes check the two feet per furnishing at the stock datum. Floor relief and exact foot contact remain host-specific. The 916 mm square centred on each standing socket clears the entire front envelope by at least 38.09 mm on counters and 50.62 mm on shelves. Shelf origins 270 mm off the nominal wall leave at least 25 mm behind the shelf. Counters at 850 mm leave at least 461 mm. Both include near visual, mid visual and near collision.
* In the first wall rig, 29 recorded bronze pins and two inferred tally plate centres seat at all 65 points each against both visual cuts and host collision. The tally atlas has no seat socket records. The inference uses X ±485 mm and Z 630 mm in maker space. No two non-host bounds overlap in the staged poses. The static wall fittings lack their own hulls. Reserve the full measured projection plus a host-specific movement allowance. Do not use these empty hooks for activation or assume camera clearance.

| First rig | Minimum reservation from wall, rounded up in mm |
|---|---:|
| DockCupRail | 199 |
| CanalWrapRail | 250 |
| KeepBeltRail | 183 |
| HideDryingBar | 343 |
| UlvarysSkid | 139 |
| GrainRubBoard | 128 |
| DresTallyMat | 84 |

**Open finding for this rig.** The dock cord extends 38.95 mm behind the nominal wall. The pins extend at most 17.96 mm on the six rails. Return the cord around the visible edges or route a dedicated recess. The grain rub board seats up to 2.62 mm below the nominal floor. Use the rig-specific measurements in `walls.json` for this iteration only. Later rig versions need a fresh receipt.

## Reproduction

Use the prepared Thorn site, game profile, workshop's material scales, project soil plan, Argonia checkout, workshop dependencies and built nifwrite. Run from the workshop root. Point SRC to the exact rig generator directory. The first rig's batch.py digest is bc2944c7c2b666b121d1c191cad09faa2de3ff3df6191697c8623beba704515a and wall_stock.py digest is e00a31903f4034fab7c80df31963843655c064a319996de8bef2bb5001077b6f. The tally source is 99800b9bce96e325cbfe562378e752fc3d949881602de16927a95e6b46334436. Set PROOF to this directory and TRIAL to a fresh scratch root. Use absolute paths.

```sh
export KIT_PROFILE=game SOIL_PLAN="$PWD/cities/thorn/soil.json" OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$SRC:$PWD/work/Thorn/src:$DEPS:$ARGONIA"
mkdir -p "$TRIAL"
python -B "$SRC/batch.py" "$TRIAL"
python -B "$PROOF/read_furniture.py" "$TRIAL/atlas" "$TRIAL/native" "$NIF_WRITER" --declared-inset .218
python -B "$PROOF/walls.py" "$TRIAL/atlas" "$TRIAL/native"
```

For the negative control run `control.py` in place of batch.py with the earlier .200 m shelf maker identified by the source hash in `before.json`. Use a separate destination and omit `--declared-inset`. Its final assertion intentionally fails after writing the complete receipt. The source is recoverable by reverting only the X inset expression in surfaces. The analytical proposal in that receipt uses identical physical geometry. The fresh rig receipt in `readback.json` independently queries the corrected declaration. Compare results only at matching input hashes.
