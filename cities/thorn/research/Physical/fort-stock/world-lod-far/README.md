# Fort Thornmoth: distinct LOD8 experiment and packed mesh readback

21 December 2026 · L1-01 detached performance evidence only. No grade, no site placement, no deployment. Continuation of [side profile trial](../world-lod-side/README.md) following the [world silhouette trial](../world-lod/README.md) and physical [stock proof](../README.md). Fort-specific rain-inlet and day-market condition the study. The generated study is a target; all other images are measured stock or mesh renders.

![Actual final LOD8 model enclosure](lod8-primary-near.jpg)

[Generated far-development study](study-original.png) and [fixed input digests](study.txt) · [same-lens grey](lod8-primary-grey.jpg) · [held-back oblique](lod8-alternate.jpg) · [actual far camera](lod8-far.jpg).

## Experiment and result

Trial: lower the distant profile depth on each opted-in kit kind only at world LOD8. Keep every real LOD4 crown, aperture, wall silhouette, wet-base join and native independent reference. Test all six stock kinds, both cuts and both side/front projections; choose the least depth that passes the wet-join and silhouette tests. No default Gideon or physical construction data altered.

**First depth trial rejected:** the stronger reduction to 8,061 block triangles caused 19 new missed side rays on MothReturn out of 19,311 source hits. [Failed image](failed-return.jpg), [policy](policy-failed-return.json), [measurement](failed-return-continuity.json), [readback](failed-return-receipt.json). No apparent problem at the main overview lens; the 2.5 mm sample caught it. Restore only Return's depth limit to 2. At the corrected policy, 948,718 sampled wet-band rays across both cuts are all supported. 7,200 sampled crown bearing points produce zero newly unsupported points. 7,482 independently cast aperture rays in actual NIFs remain clear. [Full sample data](crown-bearing.json) and [NIF/readback/camera receipt](receipt.json).

| World cut | Block triangle budget | Measured used | Remaining |
| --- | ---: | ---: | ---: |
| LOD4 | 9,327 | 9,055 | 272 |
| LOD8 | 14,263 | 8,189 | 6,074 |

LOD8 now has 866 fewer triangles than LOD4, a reduction of 9.56%. LOD8 retains 42.6% of its measured budget as headroom. Six stock LOD4 files and four test camera renders are byte-identical to the earlier side experiment, confirmed in [equality receipt](byte-equivalence.json).

| Piece | LOD8 side mask IoU | LOD8 front mask IoU | LOD8 plan mask IoU |
| --- | ---: | ---: | ---: |
| MothBay | 97.81% | 99.68% | 97.63% |
| MothEast | 96.16% | 99.21% | 99.76% |
| MothReturn | 97.96% | 99.62% | 97.62% |
| MothTower | 98.76% | 99.39% | 99.95% |
| MothWatch | 97.71% | 99.12% | 99.57% |
| MothWater | 96.18% | 99.06% | 99.63% |

World cuts are non-colliding render-only pieces. These sampled bearings refer to the visible crown/wet wall surfaces, and the independent near/mid collision readback below covers the actual gameplay meshes.

## Visual correspondence

Opened every A1–D3 enlarged native pair, grey and textured. The generated study depicts smoother arches and lighter olive staining, with slightly altered crown silhouette. The measured mid meshes and earlier LOD4 comparator control geometry. Empty background tiles provide no grade. Native-resolution source crops were inspected; manifests and crop digests permit replay with the exact inputs using the workshop correspondence tool.

| 12-cell row | Textured | Grey |
| --- | --- | --- |
| 1 | [A1–D1](near-row-1.jpg) | [A1–D1](grey-row-1.jpg) |
| 2 | [A2–D2](near-row-2.jpg) | [A2–D2](grey-row-2.jpg) |
| 3 | [A3–D3](near-row-3.jpg) | [A3–D3](grey-row-3.jpg) |

Separate [side grey](candidate-lod8-end-grey.jpg) and [side textured](candidate-lod8-end.jpg) / [oblique grey](candidate-lod8-oblique-grey.jpg) and [oblique textured](candidate-lod8-oblique.jpg) inspect the same three piece gallery at the [previous exact cameras](../world-lod-side/README.md). The front and side band is continuous; the broad dark moisture treatment persists, with a thin edge line visible in grey. Omitted recessed slit trim, dressing, cornice steps, arch mouldings and quoins remain visible in the mid source, as expected for world cuts. Large stone blocks, crenels, arch void, the step between walls and gate, and broader canopy remain legible from held-back views. Mud/waterline appearance is coarser and darker than the study, with simplified side material islands. Generated detail supplies no grade. The actual Skyrim distance transition remains to be tested on the placed site.

## Packed Skyrim export

The real consolidate stage and objectlod.stage emitted and read back 18 world NIF files for 9 models (total 765,438 bytes). Actual packed LOD use equals the modular conservative block cost; native MothBar reference ARGGidMothBar remains an independent singleton and is absent from world models. [Packed world receipt](packed-lod-receipt.json).

Physical near/mid export in the same detached source used the real game writer and packcheck, with actual modular and packed models:
- 44 references became 26; near shapes 232→143 and mid 228→139.
- Near triangles 233,959, mid 24,984, 433 independent collision boxes, 72 sockets unchanged.
- 371,703 corners checked: maximum position difference 0.00003195 game units, collision bounds difference 0.00000978 game units, socket position/direction precision 8.88e−16, normal component difference zero, tangent/bitangent component difference 0.007844, zero corners exceeding tolerance 0.04.
- Unique near referenced NIF storage 3.040→4.340 MiB; mid 0.633→0.844 MiB. This measurable storage increase is a tradeoff for fewer scene references and shapes, and does not establish draw-call or memory performance in the engine.

[Physical packcheck](packcheck.json). Exact packed atlas metadata/streams remained byte-identical across the two far-depth experiments ([equality receipt](byte-equivalence.json)). Physical packcheck used the clean modular/packed stock; it does not prove consolidated weather-baked textures. Full painted packing needs separate proof. World LOD proof used the real game NIF writer and decoded materials, UVs, triangle counts and transformed geometry bounds.

## Regression, replay and remaining acceptance

profileCaps only caps depth for an explicitly named profile key and named level. Default option and existing pack policy remain untouched. 5 profile tests and 27 writer/packing tests pass. Six actual Gideon defence/shore stock constructors, all 66 default massing variants, default block choices and uses are byte/record identical. [Gideon receipt](gideon-default.json), [profile tests](profile-tests.log), [packing tests](pack-tests.log).

Replay from repo root on the prepared Thorn game-profile site; provide installed game project NIF decoder through PYTHONPATH, compiled nifly writer, and correct site materials. Follow the existing world trial command in [parent evidence](../world-lod/README.md) using this folder's policy. Run fort_world_side_check.py for both levels, fort_world_side_views.py --level 8 for fixed end/oblique cameras, and fort_world_packed_trial.py on the detached trial with --proof <trial> --out <packed> --policy <this policy> --writer <compiled writer>. Compare source hashes, profile options, sample counts, exact LOD4 equivalence, packed NIF readback and packcheck to these receipts. Regenerate native comparisons using both matches files and review/correspondence.py, verifying every archive. The existing side and primary cameras remain available under their own evidence folders; duplicate primary LOD4 and side mid renders are excluded here.

**Next concrete work:** integrate this opt-in experimental policy into a representative *placed* fort ward/piece cluster using approved measured terrain/grade only after its physical scope is ready. Measure actual site chunk alignment, packed wet finish (including DDS/material/UV mapping), silhouette at street, hill and distant viewpoints, real separate references, correct collision and door/bar operation. Check actual engine LOD switching and run Skyrim frame, memory and burn-in checks when accessible. Keep the present policy inactive until the real placement, geometry, clearances and game requirements support it. No complete L1/L2/L3 subject has been proved by this experiment alone.
