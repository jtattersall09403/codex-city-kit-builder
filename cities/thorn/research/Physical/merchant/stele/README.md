# 21 December 2026 — planted market stele physical trial

Original fixed market focal stock following approved overview, merchant street,
weathered daylight material direction and existing carved-cistern palette.
No writing, heraldry, native loot or proprietary game meshes added. The
[current reservation](../../../../blocks/district.json) specifies the
centre (-57.5, -117.5) m and a 2.65 m radius. This is an opt-in physical
generator; city placement, surface and adjoining uses are still pending.

![First actual / corrected actual near / corrected forced mid](before-after.jpg)

[Generated study](study.jpg) followed the recorded [prompt](study.txt) and
[frozen input digests](inputs.sha256); original generator image SHA-256
`69e58ff39a83ee3fd7519bb52722134761304c12e93a2458bd275f1d4043d406`
before archival JPEG. The first render showed the required raised stone keys,
octagonal planter and muted mineral crown but sparse narrow vines at the
sides and 4,088 reverse-facing eye-camera pixels. The revised stock preserves
all the contact planes and geometry envelope. The real foliage is rooted
into a retained soil bed and rises on three diagonal trained stems, with
branch shoots, closed leaf and petal forms, and visible muted red flowers.
Replacing duplicate two-sided foliage sheets eliminated the main reverse-pixel
defect. The final mid cut uses reduced closed petals while keeping the same
flower attachment nodes. Source SHA-256
`e75abb89884fcd3a2eb359b473f147eb1ddfd2ade995fe681e96f3051f5c7778`.

## Geometry, access, bearing, regional construction

The continuous retained earth is 0.432 m high, knee wall coping 0.536 m.
The octagonal masonry curb has real mitred joints and two load courses,
raised rectangular keys, bronze surrounds and mineral lozenges. Its
chamfered square battered shaft carries two joined-key relief bands, stone
shoulders, bronze mineral collar and a 3.85 m stepped corbel crown. Actual
packed extent: radius 2.49055 m near / 2.49049 m mid, maximum height
3.85122 m. Conservative collision radius 2.47868 m and height 3.85000 m.
Collision consists of four crossing bars below the curb / soil surface and
seven shaft boxes; no collision on leaves, buds or bronze detail.
The coarse collision can project locally a few centimetres beyond a curb's
individual lower stone face, remaining inside the coping envelope.
The bed has not been authored as an enterable path; the eight exterior
gardener approach sockets are outside the protected planter. Socket yaw is
the outward normal in the same local -Y frontage convention as the kit;
an actor facing the marker uses the reciprocal direction.

[Measured fit](district-fit.json) uses the actual mesh convex hull and the
measured Market polygon, not an image estimate. Centre (-57.5, -117.5), floor
datum +2.4 m. Four tested rotations (0°, 18.22°, 45°, 90°) fit the drawn
2.65 m reservation in each cut; minimum separation to the current Market
boundary is 1.4007 m near / 1.4007 m mid. All four keep a complete 1.2 m
buffer within that polygon. This proves only the reserved polygon,
independent of future stall/furnishing placement and actual paving grades.

The [three focused tests](tests.log) independently read packed triangles:
* 512 downward soil rays per visual cut over four radii, plus 15 actual planted
  root sockets, proving retained soil and seating within the measured allowance.
* 128 radial masonry probes in each near, mid and collision stream (no open
  sector); envelope, 11 identical collision hulls and all identical sockets.
* Rotated and lowered repeat (18.22°, -0.8 m vertically), 48 swept segments
  around outside plus all eight protected user boxes per stream, all clear.

The baked coupon independently repeats 32 swept positions around each cut and
all eight user boxes, with no contact; the floor-ray maximum error is under
0.001 mm. [Full receipt](receipt.json). Root and vine-point sockets identify
support poses for future deterministic asset variants; current original flowers
are fixed static geometry. No hanging or harvestable assets or claims of
native gameplay activation.

## Actual visual inspection

Four same-lens pairs at human eye, crown, bed and held-back reverse,
near and forced mid, grey and finish. Full native views:
[near](eye.jpg), [near grey](eye-grey.jpg), [mid](eye-mid.jpg),
[mid grey](eye-mid-grey.jpg).
The [upper](upper.jpg) and [bed](bed.jpg) cameras expose crown and footing.
The [rear](rear.jpg) and [far mid](far-mid.jpg) are held-back views.
All enlarged pairs at native crops opened and visually inspected, 12 cells
in each of four passes; ten subject matches and two missing contextual
cells in each pass. A1 and D1 show missing background foliage/buildings,
which require assembled site review. A2/D2 contain partial planter,
inspection kept the actual corresponding planting edge and flags; distant
terraces and neighbouring streets remain missing. B1/C1 show cap, mineral
and undercut. B2/C2 show attached stems, carved key bars, real block face
and diagonal corner. A3–D3 inspect coping joins, raised knee-wall keys, inlay,
soil lip and pavement. The final mid flower reduction is visible at close
range in B2/C2 (simpler narrower blossom silhouettes). It retains the colour
rhythm in the actual same lens far approach. Remaining defects: study has
more organic stem sweep, richer chipped stone and key shoulders, individual
cap-block joints, weather/moss in joints, and more extensive ground
underplanting and litter. Mid kneewall seams contain slight stippling at
enlarged view; no acceptance of finished visual quality.

[Row 1 correspondence](correspondence-1.jpg), [row 2](correspondence-2.jpg),
[row 3](correspondence-3.jpg). Every actual camera, its
[fixed rectangles, findings and defects](matches.json), and
[native crop digest manifest](native-pairs.json) are retained. These compact
sheets show every native crop in both cuts and finish/grey; use the
verification command below to recreate the source resolution review.
First failed visual [near](first-eye.jpg) and [grey](first-eye-grey.jpg),
[first measurements](first-receipt.json); preceding full-petal mid
[second](second-eye-mid.jpg) and [receipt](second-receipt.json).
Near bytes are identical between second and final cut. Final actual
reverse-facing pixels eye 2, crown 1, bed 3, held-back rear 0 near / 1 mid,
far 0; zero missing material samples in all views.

## Exported Skyrim SE mesh

Actual game-profile output and independent decoding using workshop NIF writer;
source atlas compared with decoded triangle vertices, collision and shader.
See [readback](readback.json), [export log](export.log). Weathered street
soil variant of the stock, no native game project writes.

| Actual emitted | Near | Mid |
|---|---:|---:|
| Triangles | 16,038 | 8,168 |
| Vertices | 34,266 | 17,780 |
| Shape batches | 11 | 11 |
| Collision triangles | 132 | 0 |
| NIF bytes | 1,198,923 | 622,208 |

Mid petal revision saved 1,600 triangles across one stock and kept the near
bytes, sockets and collision unchanged. Actual decoded position error zero,
normal component error 0.003922, UV-repeat error 0.000245, vertex RGB error
zero. Genuine decoded 64 radial probes and 32 swept approaches across both
render cuts and near collision passed (bounds verified). The static's
11 material batches and the near complexity need reconsideration if repeated
in large quantities. Two distant world-LOD candidate meshes were emitted
and independently decoded: 65 triangles level 4, 49 triangles level 8.
They are diagnostic massings; actual generated game LOD integration,
textured distance switch, runtime memory and engine lighting remain open.
No grade.

## Reproduce

Root checkout; reuse prepared Thorn materials, project NIF readback tools
on PYTHONPATH and executable workshop NIF writer. Use new temporary outputs.

```sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1 SOIL_PLAN="$PWD/cities/thorn/soil.json"
export PYTHONPATH="$PWD/tests:$PWD/kits/thornmarsh:$PWD/kits/core:$PWD/kits/materials:$PWD/kits/blackwood:$PWD/work/Thorn/src:$PWD/tools:$PWD/cities/thorn/workshop/market:$PWD/review:/path/to/skyrim-argonia"
python tests/test_market_stele.py -v
python cities/thorn/workshop/market/stele_review.py --root /tmp/stele-atlas --out /tmp/stele-proof
python cities/thorn/workshop/market/stele_fit.py --atlas /tmp/stele-atlas/atlas --out /tmp/stele-proof/district-fit.json
python cities/thorn/workshop/market/stele_export.py --root /tmp/stele-atlas --out /tmp/stele-export --writer work/scratch/nifwrite
python cities/thorn/workshop/market/stele_matches.py cities/thorn/research/Physical/merchant/stele /tmp/stele-native
```

Next trial: improve physically laid crown and coping joins, edge/tool relief,
moss stain and organic planted soil, keeping envelope and user sockets fixed;
retest under low/grazing light, both cuts and packed export. Then place using
the measured market polygon, verify stairs and palace sightline with actual
connected surrounding dressing. No change to live market assembly or game.
