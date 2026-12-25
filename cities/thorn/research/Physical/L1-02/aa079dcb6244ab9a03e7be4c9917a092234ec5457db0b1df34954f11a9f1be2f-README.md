# 21 December 2026 — monumental civic flight, forced-mid profile repair

Physical trial within L1-01. The combined actual market inspection found that
its broad stair became a flat-looking ramp in the forced mid cut. The riser
height already held physically; the old mid bed and cap presented coincident
front faces at the mid viewing scale, losing the lip and course rhythm.

![Same lens, old near / old mid / new mid](before-after.jpg)

The fresh generated [study](study.jpg), [prompt](study.txt) and
[conditioned source hashes](inputs.sha256) establish the continuous 8 m-wide,
24-rise, 175 mm × 325 mm flight; weathered pale lip, settled dark backing,
supportive staggered stone courses, and the existing layered cheek. Original
generator image SHA-256 before JPEG archival:
`a26ca343a8e621dda564148ab83f64f178dc15adf902c57353a748e80ba032ad`.
The study includes a gallery behind the flight, examined in the actual
held-back palace context. It is a generated construction reference.

The reusable flight in `kits/thornmarsh/civic_stair.py` now retains a real
19 mm projecting nose (52 mm cap thickness), 8 mm recessed supporting tread
bed and divided dark basalt backing on the true front face, without a
coplanar face overlay. The simplified cap groups three or four long panels
across the tread with 5 mm joints and changes joint phase on consecutive
courses. Near flight, landing stock, cheek form, contact datums and the
collision generation are byte-for-byte unchanged. No palace or market
assembly source was edited by this experiment.

## Measurement

Two flights, two landings and apron, actual baked game-profile atlas:

| Measurement | Previous | Repaired |
|---|---:|---:|
| Near triangles | 31,772 | 31,772 |
| Mid triangles | 2,972 | 4,508 |
| Collision triangles | 1,356 | 1,356 |
| Near atlas city0.bin | f5cd233d… | identical |
| Actual near triangle stream | df4f868b… | identical |
| Collision triangle stream | measured | identical |
| Actual mid/near flight triangles | — | 1,776 / 9,078 (19.56%) |

Full exact hashes, sockets, hulls and material counts: [old receipt](baseline-receipt.json)
and [new receipt](receipt.json). In each of the three streams the two-flight
arrangement was measured by 4,408 downward rays and twelve swept-person tests
plus the existing Recast programme. Arrival, intermediate and upper landings
are connected in near, mid and collision streams. Maximum foot-plane deviations
are 10.10 mm near, 10.31 mm mid (includes stone joints), and under 0.001 mm
collision. Mid route spans remained 63,609. No missing support or blocked sweep.
Every cap nose and both backing planes were individually ray tested at six
lanes on all 24 risers, including actual material partition and minimum
13 mm physical lip projection. The first focused test used a 1 mm face tolerance
and detected the packer's existing bounded 3 mm wear. The corrected regression
retains both the measured 3.2 mm wear tolerance and the independent 13 mm
minimum projection test. [First failure](first-test.log), [three passing tests](tests.log).

The alternative rotated 27° and lowered assembly tested 1,976 actual
foot-height samples per stream across all risers and both landings and twelve
swept-person routes per stream, within 14 mm visual foot-plane allowance; all
passed. [Actual far](far-mid.jpg) and [oblique](oblique-mid.jpg) views retain
repeated noses in ordinary daylight. The [descent view](down-mid.jpg)
retains each tread edge and the cheek silhouette; it reveals simpler aggregate
tread texture. Automatic runtime cut transition remains unverified.

## Comparison and measured context

The identical cameras, lighting and projection are repeated in near finish,
near grey, forced-mid finish and forced-mid grey. All 48 correspondence pairs
were generated and verified with the repository native correspondence tool,
and their enlarged pairs opened for visual inspection. Compact sheets:
[row 1](correspondence-1.jpg), [row 2](correspondence-2.jpg),
[row 3](correspondence-3.jpg). Source images and per-cell
[feature coordinates and defects](matches.json), [native crop hashes](native-pairs.json)
allow exact recreation without archiving duplicate native pixels. For the
grey passes the generated study remains the source, and the actual geometry
is untextured. The complete first camera, [near](foot.jpg) /
[near grey](foot-grey.jpg) / [mid](foot-mid.jpg) / [mid grey](foot-mid-grey.jpg),
assesses the entire silhouette; [oblique near](oblique.jpg),
[oblique grey](oblique-grey.jpg), [oblique mid](oblique-mid.jpg) and
[oblique mid grey](oblique-mid-grey.jpg) show the physical course depth.

A1/D1 check both retained bowls and sloping coping; B1/C1 check the unchanged
actual held-back gallery and pylon behind the steps. A2/D2 show the retaining
cheek, cap/step contacts and layered stone, with simpler mid joints and
coarser weathering. B2/C2 show the restored continuous rhythm and coarse
backing band of the upper stairs. A3/D3 compare the foot and old paving:
support maintained, wet joints and wear need further physical surface polish.
B3/C3 inspect the lower close lip and real nosing shadow, with stronger
regular dark contrast and wider aggregate grouping in mid than near.
The study's irregular masonry and chips remain richer. Near path and
landings are unchanged. No claim of completion for unrelated gallery, pylon,
paving, cheek or other stock.

[Actual held-back palace](palace.jpg) / [forced mid](palace-mid.jpg):
the arch/gallery and steps remain legible at the same lens, zero missing
material and zero reverse pixels in each pass. [Receipt](palace-context.json).
This view uses the then-current actual palace tier and changes only flight
stock.

The [actual combined market corrected mid](street-mid.jpg) /
[mid grey](street-mid-grey.jpg) uses the precise earlier camera and
assembly; [context receipt](context.json). Baseline [near](../combined/street.jpg)
and [mid](../combined/street-mid.jpg) remain in the recorded combined trial.
The new actual near atlas bytes and near-render SHA are exactly equal to that
old near. Combined triangles: near 567,368 unchanged; mid 78,224→79,760
(+1,536, 1.96%). Existing reverse-face pixels 636 near / 625 mid merit
separate investigation; all actual contexts report no missing material.
No claim of final Skyrim NIF readback, runtime LOD or complete city route
verification. Full four-flight use incurs approximately 3,072 extra mid
triangles under this stock.

## Reproduce

From repository root, with the established Thorn materials, Recast and game
profile available:

```sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1 SOIL_PLAN="$PWD/cities/thorn/soil.json"
export PYTHONPATH="$PWD/tests:$PWD/kits/thornmarsh:$PWD/kits/core:$PWD/kits/materials:$PWD/kits/blackwood:$PWD/work/Thorn/src:$PWD/tools:$PWD/cities/thorn/workshop/market:$PWD/cities/thorn/workshop/palace:$PWD/cities/thorn:$PWD/review"
export RECAST=/path/to/workshop/recast
python tests/test_civic_stair_mid.py
python cities/thorn/workshop/market/stair_mid_review.py --src kits/thornmarsh/civic_stair.py --out /tmp/stair-mid
python cities/thorn/workshop/market/stair_mid_palace.py --src kits/thornmarsh/civic_stair.py --out /tmp/stair-mid
cp cities/thorn/research/Physical/merchant/stair-mid/{study.jpg,matches.json} /tmp/stair-mid/
python cities/thorn/workshop/market/stair_mid_matches.py /tmp/stair-mid /tmp/stair-native
python cities/thorn/workshop/market/stair_mid_context.py --src kits/thornmarsh/civic_stair.py --link kits/thornmarsh/factor_link.py --out /tmp/stair-context
```

The contextual market build additionally expects the existing project tools on
PYTHONPATH for NIF reading. To recreate the exact archived comparisons even
after unrelated palace changes, run `stair_mid_matches.py` against this archive
and a fresh output directory. Old baseline renders are under `baseline/`;
unchanged near imagery is in the current coupon. The measured old near mesh,
sockets and collision hashes are preserved in the baseline receipt.

Next: integrate the repaired mid stock with the latest combined sample, export
and read back actual packed NIFs, verify the transition, resolve remaining
material/cheek and culled-face warnings and review the complete subject scope.
This trial records a repaired regression; no 90% judgement is awarded.
