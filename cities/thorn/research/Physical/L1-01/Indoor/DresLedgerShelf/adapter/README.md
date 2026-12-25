# Actual three-board shelf adapter witness

21 December 2026. Physical trial `../fifth`, actual static native exports
`../native3`; authoring source `../source`. This is a measured trial in
the pre-existing Riana and Ulvarys room contexts. Both current final room
design and native reference binding remain open. The game integration tip
was verified at `f068089da2c99fcd1776626cef20f05d1c55f7cd`. The adapter,
layout front-end, layout kernel and synthetic shape test sources used here
have exact local Git blob identities equal to the fetched remote files at
that commit. They were unchanged for these tests.

## Receipt and provenance

- [atlas-provenance.json](atlas-provenance.json) records SHA-256 of exact
  pre-addition room, isolated stock, assembled room, native files and
  source code. The assembled room revision is the ordered SHA-256 of
  city.json, city0.bin, city1.bin. All baseline room layout/stock records
  and both old geometry prefixes are preserved. Both exact new geometry
  suffix streams were byte-compared to the isolated stock atlas, all
  stock mesh ranges/offsets, sockets, materials and collision hulls also
  match. The original `sourceAtlas` agrees with its actual baseline room
  metadata digest.
- [stock-readback.json](stock-readback.json) is the adapter-readable
  bridge from real submitted native3 readback to the assembled room
  atlas. Near/mid NIF content SHA-256 and lengths match those files;
  near stock, mid stock and collision triangle counts agree with the
  actual room fixture receipts. For each board the worst support-plane
  deviation across native near, mid and near collision is retained,
  together with the separate mode results. The measured actual native
  max is 0.00000011921 m for both pieces. Near native and assembled
  room hashes remain distinct; the append proof is the connection.
- [handoff.json](handoff.json) preserves the actual fixed furniture
  records unchanged, including unresolved actualForm and ownerForm and
  each board's null nativeReference. They describe one inert STAT
  fixture per room. No native item or static FormID has been chosen.

## Exact board checks

[actual-supports.json](actual-supports.json) contains all six successful
calls of the committed `_inspect` adapter and two whole-room three-board
compilations. The measured plane elevation includes the actual seated
fixture floor pose. Board headroom is the minimum of its near, mid and
collision report.

| Context | Board | Room-local bearing Z, m | Min clear height, m |
| --- | --- | ---: | ---: |
| Riana narrow | low | .35515 | .41013 |
| Riana narrow | middle | .87515 | .43014 |
| Riana narrow | high | 1.41515 | .41541 |
| Ulvarys wide | low | .35399 | .41178 |
| Ulvarys wide | middle | .87399 | .43200 |
| Ulvarys wide | high | 1.41399 | .41700 |

All six exact support planes were separately sampled from the actual room
render and collision meshes using the committed layout kernel's bearing
primitive at the authored loose-object pose: [exact-plane-samples.json](exact-plane-samples.json).
Maximum deviation was .046 mm in Riana and .011 mm in Ulvarys (limit 1.5 mm).
A too-tall item, unknown board, invalid per-board native top measurement,
and a clear-looking output relocated to the wrong board were refused in
both actual fixtures.

[solver.json](solver.json) records one actual Riana room solve with two
.20 × .12 × .045 m synthetic book meshes and one closed lathed .34 m
high vessel mesh on the middle board. Both low and middle items share
the same horizontal coordinates; the middle position is independently
seated .520 m above the low one. The exact adapter accepts all three:

- PLACED at room Z .3581, .8781 and 1.4181 m;
- zero room contacts, overlapping pairs or blocked users;
- all nine walking stations reached;
- all items retained their own authored surface and angle.

No plan raster was requested; the proof is actual geometry and walking,
without the optional memory-intensive diagnostic. The alternate Ulvarys
shelf had all three adapter and actual render/collision bearing checks
repeated, and the separate physical room trial verifies all 15 stations
in render and collision. A second full added-goods solve was not run in
Ulvarys; the representative Riana solve and individual actual poses
supply this narrow geometry witness with that limitation explicit.

No native asset-machine choice, binding, stage, scene modification or
game runtime was attempted. Final room fit, actual loose Skyrim/mod
goods, ownership and engine checks must still be performed during the
authorised final handoff.

## Reproduce

From this adapter directory, with the exact workshop pre-addition baseline
rooms, assembled fifth trial, native3 output and source available:

```sh
RECAST=/path/to/pinned/recast OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
python prove_adapter.py --trial /path/to/shelf21 --workshop /path/to/workshop \
  --game-path /path/to/skyrim-argonia-f068089 --out /path/to/evidence --solve Riana
```

For the inexpensive six-board direct receipt and negative gate replay,
omit `--solve`. The script rejects changed source blobs, mismatched room
suffix or source prefix, changed fixture receipt/readback, native support
or pose differences, and writes only the evidence files. The actual NIF
measurement receipt comes from the separately recorded native3 exporter;
this adapter verifies its file identity and exact source-stock connection.
