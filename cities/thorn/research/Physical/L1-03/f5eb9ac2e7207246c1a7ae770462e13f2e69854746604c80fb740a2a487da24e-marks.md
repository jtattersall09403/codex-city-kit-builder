# Dyed stock and service marks

21 December 2026 · Thorn and Fort Thornmoth · L1-03

The [study](marks.jpg) shows textured near, neutral near and textured distant cuts at identical projection. The [receipt](marks.json) binds the views to the atlas, binaries, camera, material files and sun. Use `python src/mark_trial.py Review/Marked` from the prepared game-profile site with a fresh output folder. Run `python tests/test_thorn_marks.py` from the checkout for mask overlap, occlusion by another object of the same colour and single-sided negative controls.

Each camera follows the first installed instance with its actual turn, including the Cardruhn market stall, the southwest rampart and the watch wherry. The neighbourhood retains every surveyed piece intersecting a 9 m half-width cube around the eye using a conservative bounding radius. The grazing light is 9° above horizontal in the local frame. This bounds the shadow study. Distant occluders may be absent.

The selected material is madder on all nine exterior stock keys containing it, plus bronze on the issue and lock jambs. Count only the named instance's first hits, including any occlusion by other materials or neighbours. The last column gives the intersection divided by the union. The masks measure the visible patch at 320 × 240, including cord or framing that covers part of the dye.

| Observation | Near pixels | Distant pixels | Common pixels | Overlap |
| --- | ---: | ---: | ---: | ---: |
| Cardruhn | 9524 | 9524 | 9524 | 1.0 |
| Stall hem | 5076 | 5082 | 5076 | 0.99882 |
| Canopy | 10920 | 11158 | 10902 | 0.97548 |
| Toll underside | 6757 | 6866 | 6660 | 0.95648 |
| Rampart | 3802 | 3831 | 3713 | 0.94719 |
| Behind | 3483 | 3544 | 3439 | 0.95847 |
| Wherry | 1775 | 1824 | 1706 | 0.90122 |
| Captain | 2498 | 2862 | 2497 | 0.87216 |
| Issue | 2570 | 1849 | 1846 | 0.71745 |
| Lock | 963 | 1040 | 963 | 0.92596 |
| Wire seal | 2405 | 2564 | 2396 | 0.93121 |
| Toll arm | 119 | 115 | 115 | 0.96639 |

Across 49,892 near and 50,259 distant selected pixels, the camera-facing triangles alone retained every sampled mark to within 1 mm. At the issue jamb the largest connected bronze patch covers 2,172 near pixels. Four metal pin heads account for another 398. The distant cut omits the pins and the round boss becomes six-sided at this magnification. Check the transition at the game switch under L1-04. Eight-neighbour components here use the same first-hit mask returned by `mark_trial.mask`.


## Thorn · sale cover

The market approach in reference.md calls for low trade awnings. The [earlier views](marks-before.jpg) and [camera record](marks-before.json) at 4db727d show the nine 309 mm bands standing on edge on a 310 mm pitch. Light passed directly between the boards. In the new assembly the same madder and wicker bands share sewn edges using the workshop fabric skin. Their developed UVs follow the folded front hem. An isolated first repair showed the spar coming through the front. The revised hem covers both rollers and the small sag diminishes toward the side rails.

Run the cover test in tests/test_thorn_marks.py on each game cut. Both use 183,596 vertical samples per stock key at 5 mm spacing across the cloth core, 138 transverse contact samples per roller and nine 1 mm pitch searches across each bevelled rafter end. Replaying the previous sale function with the same probe yields the first column.

| Detail | Misses before | Misses now | Least cover over wood | Least cloth bearing on roller | Shortest continuous roller seat |
| --- | ---: | ---: | ---: | ---: | ---: |
| Near | 162,858 | 0 | 5.56 mm | 11.90 mm | 14 mm |
| Distant | 162,871 | 0 | 5.29 mm | 4.48 mm | 9 mm |

All four placements share the repaired key. The two sockets and three collision boxes are unchanged. Per stall the cost moves from 2,521 / 608 to 3,597 / 2,156 triangles. Include the distant cloth cost in L1-04. The diagnostic checks the registered awning with gravity projected vertically. It leaves side rain, service operation and furnishing for separate review.

## Thornmoth

The quartermaster's canopy carries the stripes over a turned lip. The toll shade retains the stripe rhythm underneath. At the rampart and above the watch wherry, the woven tails and red strip remain distinct on both cuts. The stays pass in front of part of the red strip in the wherry view. The captain's two outer triangles broaden as the small cord edging simplifies. The locks and wire seal remain legible at the test magnification. All four red bands are visible against the raised arm. These captures cover the present physical stock. They leave new service signage, gameplay activation, compressed filtering and actual switch distances open.
