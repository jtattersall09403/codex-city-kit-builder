# Merchant street · eastern shops and the twelve lamps

21 December 2026 · Level 1 · scale and material review remains open

The view from the covered entrance needs to show a continuous trading street, a way up the steps and the palace and shrine above the roofs. The [approved street](../../../../concepts/merchants.png) fixes the composition within the [larger district](../../../../blocks/). This test turns the three eastern shops together so their backs can fit inside the south boundary.

![Daylight model from the entrance, looking towards the provisional first stair](east.jpg)

[Previous position](../return/corner.jpg) · [Grey geometry](east-grey.jpg) · [Measured fit](east.json) · [Camera, first hits and material hashes](views.json)

## What fits on the shore

The original row ran 5.002 m over the limit. The [search](../../../../workshop/market/east_fit.py) retained the 24 possible positions of the main buildings from the [earlier test](../return/fit.json). Of 10,860 positions satisfying the frontage screen, 1,076 allowed a uniform depth of 3.2 m and none allowed 6.4 m. These are samples from a local grid.

Keeping the original eye at (−92.5, −106), the middle shop moves to (22.25, 0) in the hall frame. The whole row turns another 30° clockwise. Stepping the proposed depths from 6.4 to 5.6 to 4.0 m leaves 297 mm inside the south edge, 903 mm to the nearest protected area and just 163 mm between the building envelopes. Close that last seam with a designed junction. The render shows the moved facades and leaves. The backs are still planning rectangles.

The door tests checked all three approaches, passage with each leaf removed and obstruction with it present, using the visual and collision triangles independently. They assume level paving. The street deck at 4.015 m is 1.615 m above the current ground at the doors. The rear ground requires up to 1.709 m of fill. The proposal still overlaps five plots and four outdoor spaces, including 214.33 m² of Market. Keep those uses in the plan. No district or landscape edits were made.

## Study and inspection

![Generated reference for the lighting and shopfront test](study.jpg)

[Generation brief and references](study.txt) · [Crop choices, observations and defects](matches.json) · [Verified image hashes and native crop coordinates](pairs.json)

Read down A1 through D1, A2 through D2, then A3 through D3. Each row shows the generated study, grey model and finished model. Ten features have camera matches. C1 and D1 record the empty palace and shrine positions. The count measures coverage only.

![Twelve enlarged comparisons](zooms.jpg)

At 1.65 m the right shop shows a strip of sky where it should return into the arch. The staircase ends in open air. The hall has empty counters and the rill is dry. The basin still needs jade mouths, flowing water and planting. Two reverse hits on the red cloth at pixels (1015,455) and (966,378) each have exactly one opposite triangle on the same surface. The image has 1,288 reverse pixels overall. The two rays alone cannot clear every pixel.

A2 uses the reverse view at 1.62 m to inspect the entry lamp. The second image forces the mid model at the same lens. The body and diagonal stay remain. The scrolls, lower knob and small diamonds disappear. Check their visibility at the real switch distance before spending extra triangles. Neither capture simulates a lit wick.

![Physical model of the lantern under the vault](lamp.jpg)

![Mid model at the same camera](lamp-mid.jpg)

[Grey detail](lamp-grey.jpg) · [Earlier grille correction](../return/DETAIL.md)

## What survived the Skyrim mesh export

The [control](../return/cost.json) still fails both cameras with 29 window markers counted as lights. The [fitted trial](../../../../workshop/market/corner_cost.py) selects the eight real lantern sockets and four stair bowls on independent hosts. This export uses the unchanged folded street before the east turn, in a temporary site at the origin. The camera and mesh hashes identify that assembly. Repeat after joining the eastern shops.

| Read back from mesh files | Modular | Packed with near cuts | Packed with both cuts |
| --- | ---: | ---: | ---: |
| Placed references | 81 | 45 | 45 |
| Near shapes | 614 | 339 | 339 |
| Mid shapes | 574 | 303 | 324 |
| Near triangles | 536,133 | 536,133 | 536,133 |
| Mid triangles | 66,846 | 66,846 | 66,846 |
| Unique referenced mesh MiB | 10.44 | 15.56 | 15.56 |
| Mid shapes above four lights by box or vertex | 5 | 5 | 0 |

[Before the mid repair](before.json) · [Final decoded output](../return/packed.json) · [Readback code](../../../../workshop/market/fitted_readback.py) · [Shared performance checks](../../../../../../docs/performance.md)

The first export left five mid shapes exposed to as many as six lamps. Splitting the paving by material added 21 mid shapes and about 8.3 KiB. Both distances now pass the four-light box and vertex tests. The more conservative sphere test still flags four near shapes and rose from six to eleven mid shapes. All 153 sockets and 900 collision boxes survive. Maximum fixture position error is 0.00271 game units. Grouped vertex and collision position errors stay below 0.000062 and 0.000038 game units respectively.

In the busier camera the planned visible shape count falls from 514 to 306 and triangles increase from 484,823 to 506,774. The two cameras exclude surrounding streets and occlusion. The export also produced 22 world LOD candidate files. Game lighting, shadow changes, world LOD, stained compressed finishes, frame times and memory need runtime checks.

A separate export test caught a route that discarded cuts when there were no merges. It now writes all four planned shapes in each tier, retaining all eight sockets and 3,200 triangles. The six suites covering packing, detached transfers, stock, correspondence and guide packaging passed 48 tests. The five new renders repeated byte for byte.

## Repeat

Start from the [workshop setup](../../../../workshop/). Prepare the game profile, materials, Recast and NIF writer. Run at repository root with a new review directory. Save the diagnostic outputs outside the tracked receipts for comparison.

~~~sh
market=cities/thorn/workshop/market
export PYTHONPATH="$PWD/review:$PWD/$market:$PYTHONPATH"
mkdir -p work/Review
python "$market/east_fit.py" > work/Review/east.json
cmp work/Review/east.json cities/thorn/research/Physical/merchant/lamps/east.json
python "$market/fixture_view.py"
python "$market/corner_matches.py" --fixtures work/Review/LampPairs
python "$market/corner_cost.py" --diagnose > work/Review/cost.json
python "$market/fitted_readback.py" > work/Review/packed.json
~~~

## Next experiment

Build the three stepped shop backs with actual eaves, foundation walls and a continuous supported landing. Test a recessed upper floor at Vicecanons against the line to (−66, −52, 31) before changing the palace height. Retain the stair view, all nine affected uses, the demonstration space, saltrice routes, fort road and south approach. Require no accidental slivers or overlap, three usable doorways and connected walking routes on both meshes at grade. Check a fresh study against grey and finished daylight views from the entrance and above. Repeat the light test with the joined street and adjoining fittings.

**Follow-up.** [Joined shops, lower steps and Skyrim readback](../landing/) provide the built counterpart, complete comparison and further sightline experiments.
