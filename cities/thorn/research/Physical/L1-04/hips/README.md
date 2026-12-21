# The Imperial hips of Thorn and Thornmoth

21 December 2026 · L1-04 · offline comparison, ungraded

[Installed grey views](hip-scene-grey.jpg) · [Isolated roofs](master-colour.jpg) · [Grey cuts](master-grey.jpg) · [Packed stock](change.json) · [Diagnostic export](meshes.json)

![Prior near, current near, prior distant and current distant at six installed cameras](hip-scene-rgb.jpg)

## Where the work applies

The [game's Thorn record](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/building_style.jsonl#L32) distinguishes Imperial construction from the Dunmer and reed quarters. [Thornmoth](../../../../fort.md) retains the inherited Imperial military buildings and separate jurisdiction. The small hip covers the Nine, Old Keep, Toll Clerk and the four fort blocks. The large one covers the Vicecanons. These eight roofs share the same tile construction. No other building family changed in the packed comparison.

Control `3b4d3e44`, implementation `51991287`. Both use the same terrain, registered placement frames and material library. The [inventory](inventory.json) and [stock count](stock-count.json) include the survey ground.

## Construction and corrections

- Used the kit's compact hip cutter at near distance. Kept the mouth and cut tile positions. The test below the corner exposed a narrow view through the back of a shortened pan high on the slope. The next facing tile lay 273 mm behind it. Mitred pans now use the existing closed starter construction. The low view test retains the original angular cuts so the cheaper cover cannot mask a regression.
- The [control](prior-master-colour.jpg) loses the entire run of rafter ends at distance. The current far cut uses the same cedar beam axes as the near stock. It retains the oak grain placement and projects the starter covers 69 mm and pan edge 63 mm past the bed, with an underside return. Scattered smoked covers break up the fired field.
- A [first cap trial](solid.jpg) carried both shoulders down over the hip but left solid polygonal ends. See the [grey version](solid-grey.jpg) and [measurements](solid.json). Reused the swept hollow starter from the common roll cutter, with six divisions, then lapped a lighter run over its tail. In the final fourth row the opening is visible in all three cuts. The distant slope still has longer vertical bands and fewer dark individual tiles. The low view at the Nine has a visible change in cap curvature.
- The [prior](prior-master.json) and [revised](master.json) isolated comparisons use identical eyes and the same source master. Near-to-distant p95 depth decreased in all twelve pairs across the close, 15 m and 40 m views. At 40 m the small underside went from 433 to 9 mm. The large corner went from 286 to 153 mm. **Tradeoff** — the near cut's deviation from the master increased. In the closest large corner comparison master-to-near p95 went from 16.5 to 32.1 mm. Retain this for motion and highlight inspection.

## In place

[Measurements and camera records](hip-scene.json). Each image includes the surrounding occluders between the camera and roof. The edge of the cropped fort watch structure is visible at the left of the yard. The masks measure the selected roof alone. Overlap is silhouette intersection divided by union. Depth is the 95th percentile absolute first-surface difference on common samples in millimetres. Both columns compare near and distant stock within the respective revision.

| Installed view | Overlap before → after | Depth before → after |
| --- | ---: | ---: |
| Vicecanons street | 73.74% → 95.75% | 353 → 57 |
| Vicecanons roof | 99.68% → 99.70% | 88 → 70 |
| Nine corner | 83.17% → 98.55% | 431 → 386 |
| Barracks yard | 87.04% → 97.23% | 598 → 132 |
| Barracks underside | 88.24% → 97.26% | 369 → 18 |
| Barracks roof | 99.43% → 99.50% | 93 → 77 |

All six views also decreased mean absolute grey and colour differences. The new distant barracks underside shows 3,933 cedar pixels against 3,791 at near distance and zero on the prior far cut. The largest remaining installed depth discrepancy is at the Nine. Test the pop there during an approach.

### Culling

[Before](before.json) · [After](current.json) · [Before at double width](before768.json) · [After at double width](current768.json)

For each revision the two isolated ray grids cover 17,694,720 samples across both sizes and cuts. Four control rays looked through a back face to a surface over 1 mm away. Of 9,752,788 revised surface hits, eight encountered a reverse first. Each has a facing surface within 1 mm. No rays were lost.

All installed 320 × 240 frames passed the facing check. The [640 × 480 replay](edge.json) flagged one 4.02 mm difference on the distant Vicecanons roof. At pixel (322,395), the strict double precision intersection of the same ray and transformed fired triangles places front 142 at 18.188875581 m and back 145 at 18.188875626 m. Both land on the shared edge within floating point tolerance. Retain the original discrepancy and check rasterisation at grazing angles in Skyrim.

## Cost and access

| Roof | Count | Near triangles each | Distant triangles each |
| --- | ---: | ---: | ---: |
| TmHip32 | 7 | 45,631 → 36,697 | 1,742 → 3,772 |
| TmHip53 | 1 | 81,233 → 65,404 | 3,132 → 6,022 |

The combined survey saves 78,367 near triangles and adds 17,100 distant triangles. Only the four expected NIFs changed among 682 exported files. Both sizes retain all 36 collision boxes and their sockets. Across the [decoded exterior](outside.json) the 2,040 references excluding terrain total 8,787,262 near and 1,116,239 distant triangles. Shape batches change by −1 near and +16 distant. All 74 DDS hashes match. The [15-camera analysis](visibility.json) still finds 4,970,203 near triangles in whole shapes with a visible sample at the inlet. Engine culling, memory and frame times remain open.

The [survey](registration.json), [envelopes](envelope.json), [return routes](through.json), [swept lines](thorn-walks.json) and [decoded rooms](walk.json) retain the separate court and fort access. Outdoor route results match the previous review apart from source hashes. All 52 room exports match and their 333 stations pass on both streams. The terrain remains provisional. No game deployment. Recheck the current stock after contact and closure work.

## Reproduce

Use the [isolated writer](../sse/README.md) and identical readers for each revision. Preserve both exported directories and both exterior atlases. Set absolute paths, game profile and the staged Thorn src on PYTHONPATH. Run the following from the revised work/Thorn folder. Run hip_master.py in the control folder as well, using the new driver with the control modules.

~~~sh
python src/hip_master.py "$TRIAL/current"
python src/hip_scene.py capture "$CONTROL_ATLAS" "$TRIAL/prior"
python src/hip_scene.py capture atlas "$TRIAL/new"
python src/hip_scene.py pair "$TRIAL/prior" "$TRIAL/new" "$TRIAL/result"
python src/hip_edge.py atlas "$TRIAL/edge.json"
python src/hip_check.py "$CONTROL_ATLAS" "$TRIAL/before.json"
python src/hip_check.py atlas "$TRIAL/current.json"
python src/envelope.py
~~~

For the high density checks, call hip_check.run on each atlas Path with width=768. The control and intermediate master images in this folder have prefixes to disambiguate the original master filenames in their reports. Run the stock comparison from the repository root with the same staged modules.

~~~sh
python cities/thorn/workshop/construction/hip_delta.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
~~~

141 regression and readback tests passed. The run covered eight hip tests, 17 shared roof tests, 108 further Thorn, terrain, register and shared building tests, and eight SSE readback tests on the final snapshot. Use the Gideon site fixture for its curtain homes test. Further L1-04 work includes bridge paving, lamp edge, shields, counter relief, Packet ladder and switch costs.
