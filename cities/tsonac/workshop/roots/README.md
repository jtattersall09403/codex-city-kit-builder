# Sleeping Hist · static clearance survey

![Plan and side projection of the stock gauge, three treads and two occupied approaches](clearance.png)

[Numbers and hashes](report.json) · [Square study](../../concepts/studies/05-Hist-Square.png) · [Programme](../../authority/programme.json) · [District](../../blocks/district.json) · [Terrain](../../terrain/) · [Landing module](../landing/)

**The original 6 m radius conflicts with the measured Thorn proxy by 557 mm** when three treads occupy its outer edge. Keep the master district unchanged until integration measures the owned sleeping Hist. This survey uses the existing [Thorn proxy](../../../../kits/thornmarsh/thorn_water.py) and [cistern seat and planter](../../../../kits/thornmarsh/market_cistern.py) as physical gauges. The source explicitly identifies the Thorn model as a stand-in for the held KotM Hist. The available local exports contain that stand-in. The owned tree and final species selection remain with integration. This folder creates no vegetation, placements or terrain edits.

## Ring options

All radii are measured in the 32 × 26 m square at +10 m. The 338 mm going and 172 mm rise come from the datum landing. The three treads take 1.014 m radially. The low envelope includes buried work, collision and both game cuts through 2.33 m above the paving. Its farthest projection measures 5.543 m from the trunk origin.

| Outer radius | Clear radius | Spare beside roots |
| --- | --- | --- |
| District, 6.000 m | 4.986 m | −556.6 mm |
| Minimum at 70 units/m, 6.557 m | 5.543 m | +0.52 mm |
| Trial with one extra going rounded up, 6.900 m | 5.886 m | +343.4 mm |

The plot projects the unchanged near stock. The dashed green circle encloses the full crown. It reaches 8.280 m radially and 12.572 m above the paving, leaving 4.720 m to the nearest square boundary. The lowest point beyond the trial ring stands 4.927 m above the paving. The minimum above the full three-rise height anywhere outside the inner rim is 3.659 m. These measurements include triangle edges cut by the test cylinders. The crown figure gives a static limit. Wind movement remains unmeasured.

## Use and access

- Place the seat gauge against the northern edge at X = −6 m. Its collision and visual union occupies 1.913 × 0.617 m. Its access socket supplies a 0.87 m standing offset. The planter’s widest section has radius 0.691 m. A one-going wall allowance and an actor radius of lateral separation leave 338 mm to the wall and 524 mm to the seat box. Both gauges use only existing stock.
- Place the visitor south of the ring at (0, −7.77), using the same standing offset until the blessing marker is measured. The separate target is on the first tread at (0, −6.90, +0.172) relative to the square. The 1.65 m eye height comes from the square camera. The slanted target ray measures 1.715 m. Both cuts and collision clear that segment, the camera aim and the sightlines to the council and minders’ thresholds. Check real activation range, kneeling, tail sweep and occupancy with the game bindings.
- Each approach sweeps the 32/70 m actor radius back one diameter to the 2 m route. Remaining lateral space measures 163 mm at the seat and 413 mm at prayer. With both positions occupied, the district’s 1 m inward offset still connects 27 stations, 29 principal thresholds and four arrivals. The check preserves the mud ring, bank apron and rain garden exclusions. It checks plan connectivity. Ground changes, navigation and live actor movement remain open.
- The negative checks expand roots by two goings, extend the crown beyond the nearest wall, lower a branch through the headroom plane, expand foliage across the wall and seat, and obstruct prayer. Moving the packed planter across the blessing ray gives 20 triangle hits. Blocking the square station fails the route test.

## Terrain sensitivity and provenance

The two origin trials each sample 145 terrain grid points inside the 6.90 m circle. At the pin the elevations span 8.407–12.000 m. Levelling to the proposed square needs up to 1.593 m of fill and 2.000 m of cut at those points. Aligning the district quay with the landing’s cut-bank transect shifts the origin 16 m west. That trial spans 11.769–12.226 m and needs up to 2.226 m of cut. These are sample extrema before foundation and root excavation. Registration to the pinned province remains open.

The shared SSE decoder read 36,516 near, 20,304 mid and 756 collision corners from ARGGidThornHist. Each set matched the corresponding packed gauge in count, with maximum bidirectional nearest-corner distance below 0.001 mm after conversion to metres. The [survey](survey.py) records hashes of the particular NIFs and local inputs. Supply the directory containing both exports to reproduce that comparison. The source-only survey and [tests](../../../../tests/test_tsonac_roots.py) run without those exports.

~~~sh
python -B -m unittest discover -s tests -p test_tsonac_roots.py
python -B cities/tsonac/workshop/roots/survey.py --nif-dir "$THORN_MESHES"
python -B cities/tsonac/workshop/roots/plot.py
~~~
