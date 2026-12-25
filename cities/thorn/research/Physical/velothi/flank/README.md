# Thorn Velothi shrine flank — 21 December 2026

Detached Level 1-01 physical study. No subject grade, no edit to the district, no game deployment. The approved [city composition](../../../../concepts/overview.png) places the gold-capped Saint Roris shrine and the blue-capped return on the east shrine terrace. The current measured district draft has SaintRoris radius 2.937755m, floor 19m, shaft 4.8m; SaintRorisReturn1 radius 3.3m, floor 18m, shaft 9.1m. Authority records assign the shrine to local Dunmer families to serve Temple worshippers, with a shrine blessing curing disease and eight hours of Resist Disease. Native altar activation remains unbound. No heraldry or religious icon has been invented.

[Generated detail study](study.jpg) · [Original actual](base/front.jpg) · [Final actual](verified/front.jpg) · [Matching grey](verified/front-grey.jpg) · [Forced mid](verified/front-mid.jpg)

![Actual carved flank, ordinary daylight](verified/front.jpg)

![Measured detail](verified/detail.jpg)

## Physical construction and corrections

An optional wrapper adds a two-sided pair of shallow attached carved stone panels to the exact existing tapered crown shell. No edits to the original crown, dome, apertures, socket definitions, or collision design. Each panel has returned backing, profiled nested shoulder moulding, stone bed, blue and gilt inlay, geometrically raised gilt diamond, three stepped chevrons, projecting stone sill and two corbels. Narrow variants move the panel angular position away from the door and compress its upper extent; broad variants preserve the actual vent clearance.

The [first result](failure/first.jpg) was too short, too far out on the flank and lacked the study's richer edge treatment. [Second attempt](failure/chevron.jpg) corrected the proportions and added the supported sill but its strokes crossed the trim at the foot. The final code applies a geometric containment guard to every stroke and lifts the chevrons within the recessed field. Existing shell decoration on blue/tall variants remains intact. Existing lamp is unchanged and its light socket is explicitly separate.

All twelve reference and actual native cells were opened in each of the 24 paired near grey/finish comparisons, archive verified by the existing correspondence tool. Regenerate both complete archives using matches.json and the verified full images; hashes are in comparison/pairs.json and the two manifests. Compact six row comparisons: [finish 1](comparison/finish-1.jpg), [2](comparison/finish-2.jpg), [3](comparison/finish-3.jpg); [grey 1](comparison/grey-1.jpg), [2](comparison/grey-2.jpg), [3](comparison/grey-3.jpg). A1 and D1 are mostly sky in the generated study, so their corresponding roof edges were enlarged deliberately. A2 and D2 also have relatively little geometry. The review does not treat empty sky as an accomplished feature. C2 and C3 show the new real profile and support. Grey clearly shows the depth and clean geometric field; finished C3 retains triangle-sized shading variability at the inner sill which needs a subsequent continuous trim-UV/normal pass. B2 shows the earlier shallow arch bevel and large stone faces, B3 and D3 insufficient humidity streaking compared to study. The retained upper gilded cap is still coarser than the reference.

[Near flank detail](verified/detail.jpg) · [Grey detail](verified/detail-grey.jpg) · [Forced-mid detail](verified/detail-mid.jpg) · [Held-back reverse](verified/rear.jpg) · [Full far near cut](verified/far.jpg) · [Full far mid cut at identical lens](verified/far-mid.jpg). Main shape and low panel remain readable through these cuts; the rear still has long plain masonry and the far image is a detached fixture. Narrow blue reuse [actual](alternate-verified/front.jpg) · [grey](alternate-verified/front-grey.jpg) · [forced-mid detail](alternate-verified/detail-mid.jpg).

## Independent measured and native proof

All four real stock sizes passed the existing crown geometry tests, including three offset through-door routes, 207 floor support rays, 54 step support rays and 289 roof-cover rays in each of near/mid/collision. Additional actual panel geometry was read back, back ray tested against the original shell, and 56 radial surface rays in each of the two panels per cut measured actual projected relief. Maximum panel extent stays within its original plinth. Collision triangles are byte-identical to undecorated shells. An altar-compatible stand is tested only as physical stock: placeholder 0.82 × 0.55m ledge supports 25 sampled points; three clear user routes and 0.90 × 0.90 × 1.82m occupied box in each geometry stream. Actual assembled render and collision Recast validate entrance to threshold and altar stance, and direct lines, with no reported issues. The stand remains separately resolvable, no claimed blessing gameplay. See [geometry](measure-final.json) and [walking](walk.json).

| Crown form | Near triangles | Mid triangles | Exact collision triangles | Added triangles per cut | Min back penetration, mid |
|---|---:|---:|---:|---:|---:|
| Narrow blue |21525|14625|3360|1204|35.4mm|
| Broad gold |22908|15299|4188|926|36.4mm|
| Tall blue |26453|16717|6000|876|37.7mm|
| Tall gold |25041|15961|5328|876|36.5mm|

All four exported Skyrim SE NIF pieces passed existing position/normal/UV orientation and repeat, collision and shader checks, 11 material shapes each cut (one new basalt shape, texture already stock). A stale cached writer emitted a white gilt specular (failure retained); a freshly compiled source writer emits the required warm alloy specular, and exact readback is [native-final.json](native-final.json). A first packing attempt correctly refused the explicit lamp host because it was not declared independent; fixed policy separates the lamp and the altar stand. [Packed readback](packed.json) proves 4 references, 352 collision boxes, 4 sockets, 24,850/15,663 triangles and 17 render shapes at both cuts, 1 actual socket-driven emitter, 11 texture pairs in the cell and no over-limit lights. Small sample had no consolidation reduction (four distinct preserved stock references). World object LOD emits/decodes 4 files, massing 77 and 61 triangles for cuts 4/8 under existing budgets. These are offline measurements. Actual engine switch distance, gameplay activation, lighting and district integration are outstanding.

## Reproduction and next experiment

From repo root, prepared current Thorn site and material bake, using read-only game project mesh reader and pinned Nifly source writer:

    python cities/thorn/workshop/construction/flank_review.py --root /tmp/flank-basic --out /tmp/flank-proof/base --mode base
    python cities/thorn/workshop/construction/flank_review.py --root /tmp/flank-actual --out /tmp/flank-proof/verified --mode trial
    python cities/thorn/workshop/construction/flank_review.py --root /tmp/flank-narrow --out /tmp/flank-proof/alternate-verified --mode alt
    python cities/thorn/workshop/construction/flank_measure.py --out /tmp/flank-proof/measure-final.json
    python cities/thorn/workshop/construction/flank_walk.py --root /tmp/flank-actual --out /tmp/flank-proof/walk.json
    python cities/thorn/workshop/construction/flank_export.py --materials work/Thorn/materials --writer "$NIF_WRITER" --out /tmp/flank-native
    python cities/thorn/workshop/construction/flank_pack.py --root /tmp/flank-actual --out /tmp/flank-proof/packed.json
    python cities/thorn/workshop/construction/flank_matches.py cities/thorn/research/Physical/velothi/flank /tmp/flank-native-pairs

Set PYTHONPATH to kits/thornmarsh, cities/thorn/workshop/construction, work/Thorn/src, tools, tests, review and read-only game project root. Set KIT_PROFILE=game, OPENBLAS_NUM_THREADS=1, SOIL_PLAN, RECAST and NIF_WRITER as in previous crown workflow. [Input/source hashes and image generation brief](digests.json).

Next physical correction: contiguous trim UV chart and relief-normal treatment on narrow carved bevels and lower stone sill, verifying that the revised physical detail and muted material stay clean in matched near/mid images. Develop actual multi-storey shrine approach and connected return in a separately reviewed street/terrace assembly with stepped grade, user reserves, retaining bearing and approved skyline; repeat native correspondence and walking in that context. Native Saint Roris activation and runtime light/LOD checks remain separately open.
