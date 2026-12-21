# Material and sightline follow-up

21 December 2026 · L1-01 open · [First combined checkpoint](README.md) · [Primary city composition](../../../../concepts/overview.png)

![Near control, original mid and corrected mid, matching lens and crop](lod-repair.jpg)

The upper rear gable had lost its timber surface at the forced mid cut. The plinth had lost its horizontal weather courses. The revised stock keeps three visible faces on each coarse weatherboard strip and retains merged body and cap courses. The entire baked near mesh still equals the previous checkpoint byte for byte. The mid sample grows from 72,598 to 74,340 triangles. The revised landing itself remains 962 mid triangles against its 1,000 limit. Tests verify held-back roof widths, reed exception and reversed guard use, with unchanged near mesh, collision and sockets. The first correction exposed relief-induced cracks at a mid plinth joint, diagnosed by reverse-facing hit ownership; seating coplanar courses removes all 108 landing reverse hits. The original Factor madder warning persists, with 215 hits in the same camera. [Full scoped receipt and 35 regression tests](lod-repair.json).

![Previous repair cuts at left, bond-aligned repair at right; near top and forced mid bottom](flags-bond.jpg)

The earlier material partition had straight edges crossing mapped flagstone joints. Measure their actual mortar centers in each of seven rows in a 2 m texture chart; choose whole staggered slabs. A mortar-everywhere attempt added 2,506 triangles in each cut. The chosen geometry adds 1,556, about 1.69 per square metre, retains the original rill and collision, and measures packed uncovered area below 0.00000048 m² with zero overlap. Actual grade difference below 0.00000006 m. The wider surface uses 102.17 m² of relaid wash, 9.08 m² of setts and 5.82 m² of wet slabs, with 0.684 m² of internal wet seams. New material's own pitch continues to require a cut-stone perimeter. No new maps. Existing texture roughness and optical water still need native engine review. [Exact input atlas, cost, support rays and visual check](flags-bond.json).

![Provisional widened assembly before combined LOD and surface integration](widened-trial.jpg)

[Physical widening replay and measurements](widened-trial.json). The transformed actual court passed all 3,744 finite rays per stream, seventeen stations, thirteen occupied public routes and both entrance tracks with four bodies. The control camera and held-back view were independently inspected; other provisional captures are local and will be superseded by the full combined export. Its sampled target/camera does not prove the completed skyline. The source hash in this report identifies its original build driver. The driver now includes the next combined experiment.

## Next combined experiment

From the checkout root, in the prepared environment, run `python cities/thorn/workshop/market/widen_build.py --out /tmp/thorn-wide --weathered --full --pack`. Verify the two cuts, four occupied user boxes, all real emitters, exact site fit, packed readback, and fresh twelve-cell matched studies with the widened placements. Review actual terrain and new parcel composition against the pinned reference at 440bac5; repeat all affected site calculations. Runtime remains open. No subject grade.
