# L1-01 indoor Dres masonry lining — 21 Dec 2026

**Physical work in progress. No grade.** This experiment concerns the interior
window reveal, related door reveal, footing and tile surface. The selected
host is Riana's reading institution, and the other measured room variations
are Ulvarys and Canal25. The tests are local-room measurements and previews;
these are unfurnished architectural shells. Future fixtures, access from the
new district design, engine lighting, activation, runtime memory, and Skyrim
navigation remain to be verified.

## Study and physical changes

[Generated study](study.jpg) — built from the [immutable baseline room lens](inputs/baseline-Reveals.jpg)
and the approved merchant and day market references. The intended sill, head,
3.2 m repeat, 3.4 m floor-to-floor rise and room envelope were set before
generation. See [exact prompt](study.txt), [input hashes](study-inputs.sha256)
and [original approved image hashes](approved-originals.sha256).

[Actual finished window close](Reveals-0.jpg) | [Actual grey](Reveals-0-grey.jpg) |
[Reduced geometry, same lens](Reveals-1.jpg) | [Reduced grey](Reveals-1-grey.jpg)

The original Dres arch had only short metal imposts against the wall and
wooden sill brackets. The reusable `dres_reveal` now builds floor-founded
engaged ashlar jambs with physical plinth, stepped capital, bearing arch,
shallow green/bronze inlay, and stone sill corbels. Continuous footing runs
stop at timber posts and door datums. All window glass, sash, door leaf,
structural datums, lights and programme reservations are retained. The first
[failed physical iteration](failed-v1.jpg) intersected retained wooden sill brackets:
Dres cells explicitly opt out of those brackets. Other homestead families
remain on the original defaults.

The [rejected v4 mid view](failed-v4-mid.jpg) exposed a material discontinuity:
near clay repair tiles vanished to a grey foundation slab in mid. Dres cells
now opt into a keyed paving draw and per-tile flat faces in the reduced cut;
they use the same pattern, material and height with a smaller triangle count.
The latest Paving identity/shape checks cover near and mid cuts.

## Inspection record

All twelve study cells in both finish and grey passes were individually opened
at the scale of their native 362 × 362 study tile and corresponding native
actual crops (the larger source view is 1440 × 1080). The workshop
`corner_matches.pairs` created the full crop directories, and
`correspondence.verify` verified both (12 matched each). This checkpoint stores
the original images, crop coordinates, assignment hashes, exact manifests,
contact sheets and separate enlarged-pair report. The source images are
sufficient to reconstruct the full comparison archives. No unavailable cell
was passed as verified. "Matched" means correspondence, never aesthetic or
functional acceptance.

- [Textured inspection contact](matched/finish/contact.jpg), [manifest](matched/finish/manifest.json).
- [Grey inspection contact](matched/grey/contact.jpg), [manifest](matched/grey/manifest.json).
- [Feature notes and discrepant details](matches.json), [pixel correspondence](pairs.json).
- [Held-back near room](HeldBack-0.jpg), [grey](HeldBack-0-grey.jpg): continuous
  repeated windows around the corner and relation to actual stair clear space.
- [Alternative door reveal](Door-0.jpg), [grey](Door-0-grey.jpg): maintains full
  separate door opening, plinth terminations and stiles; no geometry added
  across the working opening.
- [Baseline grey](baseline-grey.jpg).
- The grey close reveals the coarse step inlay planes, deliberate joints and
  physical capital. The carved shoulders, true incised pattern, finer corbel
  profiles and weathered bevels in the generated study still have no equivalent
  depth in the geometry. Finish pairs reveal fine bronze line gaps and a
  cooler, flatter masonry palette with less base humidity mottling. Larger
  damp streaks, small carved shoulders, more local wear, a deeper step relief,
  cleaner stone/wood transitions and more coherent inlay detail remain open.
  The baseline room plaster and ceiling remain old stock. Mid loses physical
  leaded diagonals (retains textured pattern) and arch faceting simplifies.
  The identical-lens forced mid retains support profiles, shape and material;
  actual camera-distance switch timing and world/far LOD are unproved. This
  checkpoint covers only this indoor family and awards no 90% judgement.

## Assembled proof

`measurements.json` measures actual packed near, mid and collision triangles,
using Embree independent rays in each local bay frame. `measurements-assertions.json`
repeats those records with executable acceptance assertions. The test requires
zero missing ray lines or unseated bases, <=12 mm maximum course/spring gap,
<=29 mm maximum downward base probe distance and exact material identity at
corresponding floor tiles within 1 mm. Actual 132 jambs (48/64/20), every
sampled shaft 4 mm or smaller near/mid gap and no sampled collision gaps or
arch separation. All 1,862 floor sites where both rays strike the fired/smoked
surface retain the same material and maximum 0.253 mm height deviation.
This is a sampling proof, not a proof at infinite spatial resolution. Both
door transforms and structural hardware/light sockets are unchanged; a
Canal25 reserve was seated 1 mm lower to match the exact tile surface. Ten
representative default Gideon bay/paving cases compare byte-identical buffers,
hulls and sockets to the pre-repair homestead source, at both same-dependency
test passes. The second pass uses the current shared Fabric dependency, so
reported near triangle totals can differ between these two dependency states;
the same-dependency byte identity passes both times.

| Host | Near incl. leaf | Mid incl. leaf | Clear reserve volumes |
| :-- | --: | --: | --: |
| Riana | 140,726 | 26,826 | 6 |
| Ulvarys | 202,026 | 37,262 | 11 |
| Canal25 | 53,254 | 11,242 | 4 |

All three room checks clear both walking streams and all tested occupied
routes in local assembled geometry. See [build log](build.log),
[roomcheck](roomcheck.json), [occupied](occupied.json), host room and clearance
records. None establishes furniture or real-game movement.

Actual portable NIFs exported from Riana and separately reusable native door
leaf. Actual NIF block decode via repository `tools/sse_readback.shapes` and
game project's navmesh collision parser: 138,190 near tris, 17 actual shapes,
253,391 vertices, 9,828 collision tris, 8,042,334 bytes for shell; mid
25,950 tris, 13 shapes, 57,685 vertices, 1,775,845 bytes. Separate leaf
2,536/876 triangles, 4 shapes in each cut. [Independent readback](sse-shapes.json),
[writer return CSV](readback.csv), [exact mesh SHA-256](nif.sha256). No new
texture materials were introduced: texture slots reuse the existing
diffuse/normal pairs. This is an isolated trial of portable mesh structure and
indices, not an engine proof of draw calls or light reach. Whole-room shape
and byte counts need reduction in subsequent profile/packing work. Full
interior and exterior correspondence, packing equivalence, far/world
treatment and future interactive furnishings remain open.

## Reproduction

From repo root prepare the same measured city into SITE and retain pre-change
homestead.py and baseline SITE/atlas/rooms before replacing the sources. The
[room programme snapshot](room-input.json) is Riana. Build a separate trial
directory containing symlinks to SITE/atlas, SITE/materials, SITE/survey and
use the owning generators (and their prepared local imports):

```sh
cd "$TRIAL"
PYTHONPATH="$SITE/src" python "$SITE/src/thorn_rooms.py" --only Riana Ulvarys Canal25 --walk
PYTHONPATH="$SITE/src" python "$REPO/cities/thorn/workshop/construction/check_reveals.py" "$BASELINE_SITE" Review/room-trial --original-homestead "$BASELINE_HOMESTEAD"
for camera in Reveals Door HeldBack; do
  python "$SITE/src/thorn_lens.py" --atlas Review/room-trial/HomeThorn_Riana/atlas --materials materials --views "$EVIDENCE/views.json" --view "$camera" --width 1440 --ao 7 --level 0 --output "$RENDER"
  python "$SITE/src/thorn_lens.py" --atlas Review/room-trial/HomeThorn_Riana/atlas --materials materials --views "$EVIDENCE/views.json" --view "$camera" --width 1440 --ao 7 --level 0 --grey --output "$RENDER"
done
```

For the forced mid view repeat Reveals with --level 1. For archive recreation
use the repository's native `corner_matches.pairs` helper as below, requiring
new scratch output. The archived actual and study SHA-256 plus the crop
records allow checking the reconstruction without rerendering.

```python
import json
from pathlib import Path
import sys
e = Path("/path/to/evidence")
dst = Path("/new/local/inspection-directory")
dst.mkdir()
sys.path.extend(["/path/to/repo/review", "/path/to/repo/cities/thorn/workshop/market"])
import corner_matches
frames = {p.name: json.loads(p.with_suffix(".json").read_text())
          for p in e.glob("Reveals-*.jpg")}
print(corner_matches.pairs(e, dst, frames))
```

## Next concrete indoor experiment

Rework bronze and patina inlay as individually course-bound faces or physically
incised bevels; avoid thin coplanar bands crossing chamfered joints and ensure
a recessed stone face shows beneath. Add subtle deeply carved shoulders,
hood-profile differentiation and local damp gradients at plinths. Keep
alternate door opening, room routes, child fixtures and collision stable.
Generate a fresh study constrained to the latest built close, inspect the
same twelve crops and whole/held-back frames again, retain cut material
identities and actual NIF comparison. Measure the extra vertices and actual
near-to-mid switch so profile detail and material improvements earn their
cost. This improvement is an early isolated architectural step, with all
other indoor/outdoor L1-01 required scope still open.
