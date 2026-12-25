# Compact shelf on current room baselines: actual adapter witness

21 December 2026. This isolated trial uses the corrected
`../source`, compact shelf installed at measured alternate bays
in `../revised`, exact actual native exports in `../native`, and
the current verified room baselines under
`../../paving22/site/Review/room-trial`. The last verified game integration
tip remains `f068089da2c99fcd1776626cef20f05d1c55f7cd`.
The previous shelf22 nine-file receipt has remained frozen; all nine
hashes were rechecked before comparison.

The physical bay search records rejection of unsuitable door/arrival
locations before placing the 1.08 m compact stock. Both current room
records preserve their programme and actual measured native reserves.
The separate physical room checker reaches all nine Riana and all 15
Ulvarys stations in both render and collision, with the compact fixture.

## Exact stock and distinct room receipts

[atlas-provenance.json](atlas-provenance.json) ties the actual new room
metadata hashes, ordered full atlas revisions and old geometry prefixes
to both file-complete isolated stock suffixes. Each room contains the
same compact physical stock, with actual identical near and mid stock
bytes, piece geometry and collision hull metadata, sockets and materials.
The isolated atlases can differ in the room host label. We explicitly
match the native exporter source atlas (the Ulvarys isolated stock).
Riana's isolated geometry matches that source byte for byte, with
equivalent layout aside from its group name. All original room geometry
prefixes and stock records are preserved in both revised trial atlases.

Both rooms have one fixed `DresLedgerShelfCompact-1` STAT fixture. The
two distinct actual native readback rows per LOD are keyed by room and
filename to retain distinct atlas identity. Both share the actual same
compact native file hashes and retain separate room revision and pose.
`stock-readback.json` carries these room-matched receipts; the near row
uses the maximum native board delta across near, mid and collision.

The native exporter produced all three widths. SHA-256 and byte lengths
of all six native files match their new receipt. The assembled compact
stock has 6,277 near triangles, 2,412 mid triangles and 768 collision
triangles. The wide and narrow stock file identities are retained as
independent native exports, with no claim they are installed in these
rooms. The first native export attempt reported missing SOIL_PLAN.
The corrected run created the new measured native receipt and the
exact file and geometry identity checks subsequently passed.

[handoff.json](handoff.json) retains both unchanged actual fixed shelf
records, keeping their actualForm, ownerForm and per-board nativeReference
unresolved. No native game form or placed ref was invented.

## Actual support and loose goods replay

[revision-comparison.json](revision-comparison.json) records deliberate
changes in position and stock between the prior shelf22 old-context
test and the current compact shelf at the measured new bays.

| Current context | Board | Room-local Z (m) | Clear height (m) |
| --- | --- | ---: | ---: |
| Riana | Low | .35284 | .36768 |
| Riana | Middle | .87284 | .38750 |
| Riana | High | 1.41284 | .41609 |
| Ulvarys | Low | .35100 | .36768 |
| Ulvarys | Middle | .87100 | .38750 |
| Ulvarys | High | 1.41100 | .41609 |

The .20 × .12 × .045 m synthetic book and .34 m closed vessel still
fit the actual compact .68 × .327 m support polygon. The middle board's
minimum clearance after the .34 m height and 5 mm budget is 42.5 mm.
No alternate item substitution was needed.

[actual-supports.json](actual-supports.json) records all six successful
actual board gate calls with the unchanged committed game-side adapter,
and two three-board whole-room compilations. Both fixtures refused an
oversized object, unknown board, invalid native support-plane reading,
same-stock but different-room native export receipt, and a clear-looking
solution displaced to the wrong board. A shared mesh never shares the
room registration proof.

[exact-plane-samples.json](exact-plane-samples.json) uses the exact
committed kernel's bearing primitive at each actual item position on
both render and collision streams. Maximum five-sample deviation was
.036 mm in Riana and .0022 mm in Ulvarys, within the 1.5 mm limit.

[solver.json](solver.json) is the Riana complete added-goods solve against
the current verified baseline plus compact fixture. The first invocation
placed all three synthetic goods at room-local Z .3558, .8758, 1.4158 m,
with zero room contacts, overlap or blocked users. All nine walking
stations remained reachable. Same XY on lower and middle boards, with
the two genuine bearing heights .520 m apart, passed the exact
post-solve adapter. The other room has the direct actual bearing check
and separate full revised 15-station room route proof. A second full
added-goods solver run on Ulvarys was intentionally omitted. Plan raster
diagnostics are also omitted.

This receipt covers measured actual static meshes, synthetic loose goods
and actual offline triangle/route judgments only. Final integrated native
bindings, actual Skyrim/mod items, current final room authorship and
runtime activation/ownership/performance remain open. This trial gives
no subject grade and writes no native game scene edits.

## Reproduce

From the adapter directory:

```sh
RECAST=/path/to/pinned/recast OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
python prove_adapter.py --trial /path/to/shelf25 --rooms-name revised \
  --native-name native --baseline-root /path/to/paving22/site/Review/room-trial \
  --workshop /path/to/workshop --game-path /path/to/skyrim-argonia-f068089 \
  --out /path/to/evidence --solve Riana
```

The reproduction requires the actual frozen current baseline room atlases,
new trial atlases, exact source/native measurement receipt and native mesh
bytes. Without `--solve` it repeats the source, exact geometry identity,
native file, adapter negative gate and direct exact plane probe suite.
The original game tool source blobs are checked before any computations.
