# Thorn · the reed verge at West Forge and Two Lanterns

21 December 2026 · Physical L1-04 · tested, open

[Street and underside pairs](roof-street.jpg) · [Source, near and distant](master-colour.jpg) · [Grey comparison](master-grey.jpg) · [Corner and interior controls](fans.jpg)

![Installed pairs, prior and current at each distance](roof-street.jpg)

## What changed

Control `72245332`, revision `b8520256`. The four returned reed sections cover 93 placements. The game cut keeps each split end and its closed point. The two shoulders root on a shared vertex inside the bunch. Longitudinal canes use five sides and the paired bindings use four. The [first trial](../f143d8107c878a5421d0fcee59f5367ebbecfa1012739b035813485d87b60e91-rejected.jpg) had regular triangular ends with roots away from the supporting edge. Read across as prior near, trial near, prior distant, trial distant. Rejected that construction.

Three uneven ends now share each distant toe segment. Their split points lie along its actual 3D edge. Both skirts of each of two folded bindings return into the slope. Kept the exposed rafter ends beneath the verge after checking the low view. In the near source and game cuts, a gap between bunches exposed the reverse of the upper triangular cheeks. Paired these faces on the returned stock with the workshop sheet operation. The ordinary round and lean-to recipes retain their earlier calls.

| Section | Placed | Near before → after | Distant before → after |
| --- | ---: | ---: | ---: |
| Two bay run | 29 | 13,479 → 12,258 | 440 → 812 |
| Two bay end | 58 | 16,932 → 15,528 | 760 → 1,180 |
| Three bay run | 2 | 15,559 → 14,367 | 504 → 876 |
| Three bay end | 4 | 19,316 → 17,931 | 824 → 1,244 |
| Instanced roof total | 93 | 1,481,329 → 1,356,564 | 61,144 → 98,716 |

The [change audit](change.json) compares the packed arrays, sockets, hulls, layout, charts and export hashes. The [inventory](inventory.json) includes survey ground. Its total is 8,895,415 near and 1,128,925 distant. The [fixed-plan count](stock-count.json) stays at 238 exterior keys. The 8.42% reduction across the near reed roofs costs 61.45% more triangles across their distant replacements. This adds 3.44% to the previous combined distant survey. Keep the distant cost under review.

## How the switch reads

On the street, both distant cuts now carry the broken bottom edge and two dark courses across the whole building. From above, the ridge and verge stay in place. At the end-on grey view the near ties and separate fibres give way to broad triangular points, and the vertical gable boards flatten. Beneath the eave the far cut closes many daylight gaps between the hanging ends. The two-bay run shows this most clearly against the sky. Treat the distant representation as provisional.

Measured from [registered roof masks](roof-street.json). Each pair uses the same camera, placement frame and site. Depth is the absolute difference along common visible rays at the 95th percentile in mm. The last two columns are intersection over union on the current near and far pair. The reed mask isolates straw and rush. A high overlap on the whole roof can hide a change in the fringe.

| Camera | Previous depth | Current depth | Whole roof | Reed |
| --- | ---: | ---: | ---: | ---: |
| Forge street | 411 | 342 | 99.32% | 71.80% |
| Forge underside | 208 | 211 | 97.21% | 58.54% |
| Forge crown | 95 | 91 | 99.42% | 84.00% |
| Weir survey | 623 | 470 | 99.26% | 67.15% |
| Weir underside | 314 | 226 | 94.70% | 59.79% |
| Weir verge | 147 | 137 | 98.59% | 79.61% |

The [two rays at the Weir](roof-edge.json) showed the next front face 134.52 and 90.99 mm behind the first surface in the control. The repaired capture has zero such misses over 6,428 reed pixels at 320 × 240. All twelve installed current frames have zero reed misses beyond 1 mm. The independent [edge trials](fans.json) count 84,358 visible samples in 1,390,338 directed rays over 35 cases, with zero lost or deeper by over 1 mm. These are sampled checks.

The [isolated master comparison](master.json) uses the same four poses as the [previous survey](../sse/master.json). In the close, 15 m and 40 m comparisons, near-to-far depth p95 decreased in all twelve pairs. The three-bay end still shows 390 mm in the close raking view and 179 mm at 40 m. Close master-to-near p95 ranges from 5.8 to 29.8 mm. Review the switches in motion, including the Forge underside regression.

## Both sites and the limits of this test

[Isolated mesh audit](meshes.json) · [Exterior readback](outside.json) · [Visibility](visibility.json) · [Registration](registration.json)

Eight of 682 diagnostic NIF files changed. The other files, all 74 DDS hashes and all placement hashes match the [guard revision](../guards/meshes.json). Excluding survey ground the decoded exterior has 2,040 references, 8,865,629 near triangles and 1,099,139 distant. The 15-camera projection includes the independent fort drill court, bond, toll, river watch and road. At the inlet even the shapes with nearest visible samples account for 5,048,570 near triangles if submitted whole. This is an offline count. Engine timings, loading, shadows and actual switch distances remain open.

All [52 room readbacks](walk.json) pass for 333 stations in both streams. The [envelope survey](envelope.json) repeats 36,178,434 probes of 18 cases. Both [swept lines](thorn-walks.json) and [return routes](through.json) match the control apart from input hashes. Preserve the separate fort approach, marker offsets and existing terrain qualification. Keep the [Packet ladder](../guards/holds.md), bridge paving, hip roofs, shields, lamp edge and counter relief open. Revisit L1-04 after the L1-05 contact and L1-06 closure reviews. No deployment or milestone award.

## Repeat

Follow the [isolated game writer instructions](../sse/README.md) with the same readers on both revisions. Use absolute paths for the control exterior atlas, both exported stock directories and trial output. From the staged Thorn work folder with src on PYTHONPATH and KIT_PROFILE=game run the following.

~~~sh
python src/roof_review.py "$CONTROL_ATLAS" "$TRIAL/street"
python src/roof_edge.py "$CONTROL_ATLAS" "$TRIAL/street/roof-edge.json"
python src/fan_trial.py "$TRIAL/fans" --previous "$CONTROL_ATLAS"
python -c 'import master_trial as t,sys,pathlib; t.CAMERAS=t.CAMERAS[2:6]; t.run(pathlib.Path(sys.argv[1]))' "$TRIAL/masters"
python src/envelope.py
~~~

From the repository root with the same staged modules and pinned game readers on PYTHONPATH run the packed and exported comparison.

~~~sh
python cities/thorn/workshop/construction/reed_trial.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
~~~

Regression runs passed 109 tests covering Thorn, roofs, work records and terrain, 35 more covering shared stock, reed contacts, Gideon curtain homes, archive and holds, and eight SSE readback tests against this snapshot. The two new suites are `test_thorn_reeds.py` and `test_thorn_roof_street.py`.
