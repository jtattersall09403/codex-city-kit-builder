# Saltrice crossings: optional measured grade adaptor

21 December 2026 · L1-01 physical evidence. The unchanged [horizontal stock](../README.md) and [game-mesh readback](../native/REPORT.md) remain independently reproducible. New optional grade variant is not installed in Thorn. The plan and exact previous native receipt remain the source; this is an isolated correction and review, not a terrain patch or actual hydrology simulation.

![Actual graded upstream mouth with flat walking deck](mouth.jpg)

[Generated development study](study-original.png) · [Exact prompt and input hashes](study.txt) · [Grey](mouth-grey.jpg) · [Forced mid textured](mouth-mid.jpg) · [Forced mid grey](mouth-mid-grey.jpg) · [Reverse](reverse.jpg) · [Reverse grey](reverse-grey.jpg) · [Eye](eye.jpg) · [Deck](deck.jpg).

The 40 earlier horizontal crossing mouths were correctly aligned in XY but had up to ±0.121142857 m elevation discrepancy with the authored water line. This new stock generates lower foundation, sloping invert and 0.20 m water-depth envelope from the measured grade through true local channel Y, including the skew's oblique boundary. The level 0.45 m stone deck, side access and flat slab underside remain the dimensions originally tested. Four original semantic sockets keep their labels and bearings; the water socket heights follow actual mouth grade. Two explicit invert sockets per crossing give the integration agent the required bottom elevations, independently of the water reference. The water plane and invert polygon vertices are written in both local and registered project metres.

The grade record rejects nonfinite, uncentred, rising downstream or too-high water envelopes. Each matching measured grade produces a reusable named variant; 40 instances form 13 distinct dimension/grade keys, including the road-gate skew. No edit to the existing level constructor, existing plan or land data.

## Physical findings and failures

1. First pitched abutment collided incorrectly at its downstream lower edge: two of the foot rays escaped because the thick rotated wall hull shifted upstream by approximately 88 mm. [Failed code](failed-pitched-wall.py) · [failure note](failed-pitched-wall.txt). Corrected by keeping a true inclined, pitch-aligned collision bed under the waterway and using vertical abutment hulls that incorporate their own foundations, divided along flow only when steepness requires. Upper surfaces support the level slab without penetrating the walking deck.
2. Front jamb end blocks project 8 mm beyond the previously coplanar side course ends; the original end-face dots largely disappear at both mouths. Aperture width remains controlled by unchanged side bearing faces. Thin dotted marks persist at the old slab/flag upper edge, separate from the wall reveal. The existing plain slab front, angular joints and unweathered long coping remain visible in grey.
3. The first contextual approach for the steepest grade failed near-render body sweeps because temporary crop patches reached into the path. [Failed view](failed-context/eye.jpg) and [route evidence](failed-context/views.json). Restored the original protected crop offset of H+2.62 m and extended only the detached ditch shoulder to retain crop bearing. The revised context checks the same centre and passing routes through the banks.
4. The initial skew bank butt joint failed at the exact oblique mouth seam: fourteen samples per cut, nine missed the coplanar edge and five fell 12–20 mm below the intended invert. [Failed exact-seam result](failed-skew-join/failure.txt). A detached recessed sleeve crosses the seam by 25 mm at both sides and sits 5 mm below the water-depth datum. Shared stock remains unchanged; the actual landscape adapter recipe needs its own proof. Final seam samples pass.
5. This trial still uses old crop stock in its temporary scene. Fine roots, more natural foliage and panicles are a separate physical family. The actual terrain is uninstalled and the native water material/animation is unresolved.

## Measured actual native meshes

[40 instance manifest, native shape/UV/normal/collision/texture and sockets](grade-native.json) · [independent collision bounds and every water-plane corner](grade-bounds.json) · [compact numerical summary](summary.json). The real game writer emitted 13 near and 13 mid stock meshes using the prior street soil variant. All geometry was decoded from actual SSE NIFs and sampled both locally and at each draft world's rigid transform. Same near/mid tests and collision dimensions apply to every instance; native values use actual 70-unit/metre convention.

- All 240 sockets correctly transform. Every actual water and invert mouth corner agrees with the measured sloping line to 0.000000001 m. This is mathematical/profile agreement, not surveyed or simulated water levels.
- 85,560 inclined bore rays and 16,200 horizontal upper-bore rays unblocked. 188,760 depth probes, 534,360 deck samples, 58,080 independent head/foot jamb probes, and 354 finite swept body paths passed across all three streams.
- Physical render depth ranges 0.19709–0.20267 m, collision depth 0.1999987–0.2000012 m. Minimum sampled air gap above the designed flowing surface to level soffit ~0.10249 m. Maximum visual near/mid mouth depth error 2.93 mm. Collision mouth error below 0.001 mm. Draft water surface remains fully open at the measured elevations.
- The road-gate skew collision drops 1,368→1,080 triangles; five steep orthogonal pieces add one lower support division each side (48→72); resulting all-40 collision cost 3,240→3,072, a 5.19% reduction. Actual NIF collision maximum plan mouth extent outside exact oblique outline 35.45 mm (includes tilted buried invert underside). No meaningful side-X or above-deck overhang; check final join against actual terrain and ditch extensions.
- Near triangle total 55,462→57,990 (4.56% increase from physically sloping faces and revealed end detailing); mid remains 25,632. Unique near/mid NIF storage 820,575→2,028,229 bytes, due to measured-grade-specific stock rather than sharing five horizontal variants. These are actual offline costs, not in-game framerate. A later L2 experiment may split the shared level slab into its own reusable module while retaining measured contacts and native stock identity.
- Four new grade tests pass. Original horizontal source SHA256 remains 561fcd9aeda5187b644c94d4bc0fa429d47d40e732755d88f107f0cd58104b9d. No inherited grade.
  
## Visual evidence

The freshly generated study (actual old mouth, actual skew, approved humid day-market as immutable inputs) shows finer stone courses, worn copings and running water. From the same physical mouth lens, the real new geometry retains an unobstructed aperture, the shaded invert joins through both sides without a sill, and the level slab continues the approach. Study masonry shape and water rendering remain much richer. Native flow, reflections, transition to real paddy banks, irregular face relief, dirt/moss, chipped stone and fine vegetation remain open.

All 12 enlarged native crop pairs opened in both grey and textured passes. Ten cells have measured geometric counterparts; the two lower water cells are explicitly **missing** native water and show only the real dry graded invert. No quality score from concept or generated artwork. Reproduce the archives with [matches near](matches-near.json), [matches grey](matches-grey.json), original study and exact actual images. Manifests and crop digests retained for verification.

| Row | Textured | Grey |
| --- | --- | --- |
| 1 | [A1–D1](near-row-1.jpg) | [A1–D1](grey-row-1.jpg) |
| 2 | [A2–D2](near-row-2.jpg) | [A2–D2](grey-row-2.jpg) |
| 3 | [A3–D3](near-row-3.jpg) | [A3–D3](grey-row-3.jpg) |

Forced mid at the same lens simplifies the near flag bevels and crop heads, retaining both jambs, sill, coping and opening. Held-back reverse reveals the deeper downstream opening and tapered jamb courses. A [steep held-back comparison](steep/inspection.jpg) and [skew held-back comparison](skew/inspection.jpg) test materially different grade/plan forms. Their three detached contexts include real, sloping mouth extensions for bearing; the actual approved terrain still needs its own join recipe and measurements. All three contexts pass their centre/left/right direct routes and Recast in all three streams (27 direct swept paths). Their 36,084 exact mouth-join samples pass (maximum error 3.20 mm wide, 2.73 mm steep and 6.92 mm skew). [Human-height and deck inspection montage](deck-eye.jpg). The main and held-back camera/route receipts are [wide](views.json), [steep](steep/views.json) and [skew](skew/views.json).

## Replay and integration

From the workshop root with game profile, prepared Thorn materials, independent game decoder, compiled nifly writer and pinned Recast (as in the earlier [native proof](../native/REPORT.md)), add the workshop construction/market directories, kits/thornmarsh, kits/core, kits/materials, work/Thorn/src, review, tools, targets/skyrim-se, independent game project and the earlier fields-crossing/native/source directory to PYTHONPATH. The latter owns the reusable native meshcheck decoder. The new review scripts in cities/thorn/workshop/construction are:
- field_grade_review.py --out <new directory> --plan <earlier plan.json> --native <earlier native/results/native.json> --writer <compiled writer>
- field_grade_bounds.py --native <new grade-native.json> --net cities/thorn/fields/network.json --meshes <new directory>/bake/meshes --out <bounds.json> --plan <earlier plan.json>
- field_grade_views.py --out <new views directory> --plan <earlier plan.json> --native <earlier native/results/native.json>.
- python tests/test_field_grade.py. Replay the same study correspondence with review/correspondence.py --verify after generating each archive from the supplied mappings.

Next: on measured/patched terrain author continuous graded channels and transitions, overflow/outfall and intake control at all 40 mouth positions, preserving lane crest and crop bearing. Resolve real native Skyrim water surface/flow material and motion along whole independent sloped surfaces. A single horizontal water record cannot duplicate a slope; integration must choose an authorised native solution and test flow segmentation/appearance, collision along the actual sampled mouths, tide and overflow, crop beds, cart sweeps, path connections and in-game player/NPC operation. Native bindings explicitly unresolved. The grade receipts establish physical fit and render/collision performance of a reusable candidate only. No L1, L2, or L3 subject earns a completion score.
