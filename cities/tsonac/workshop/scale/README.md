# Tsonac · Composition and standing scale

[View seven overlays](index.html) · [Measurements](report.json) · [Original camera intake](../intake/) · [Root and access survey](../roots/) · [Joined district](../../blocks/)

Open index.html from the checkout. Each observer has a native-aspect SVG measurement plane above the original image. Turn the layers off to inspect the unaltered PNG. The two square views share one standing position. All seven views use the original handedness. The measured coordinates and camera alternatives live only in this study.

## Constraints to carry into the next trial

- Preserve the single crooked Hist, three concentric treads, west-side Xanmeer, east inlet and shared square. Keep the east-facing council entrance, the southwest side of the opening framed by the minders’ frontage, and the upper shrine visible over the stair.
- Keep the high Tselan way in the northwest and the low Thorn approach to the south. Carry the south study’s low arch, continuous market roof and right-hand inlet into massing. Record the upper arch’s horizontal position as contradictory.
- Reserve the forge against the north side of the square. Its visible roof and smoke identify the upper working frontage. Test an opening to the south from the square. Leave the quay carvers, one crane and the transfer route independent of the smith’s work bay.
- Keep 6.9 m as the measured outer-radius trial with this proxy. Compare an 8 m radius at the same camera. Keep 9 m as an upper visual comparison. Both larger options preserve the tested public connections. Check the actual owned tree, wind and activation before sizing the masonry.

## Observer order and the high arch

Horizontal offsets below are native pixels relative to the Hist. Each pair shows study then projection. Positive values are to the right. A translation of the whole image cannot change the sign.

| Observer | Xanmeer summit | High way | Forge | Crane |
|---|---:|---:|---:|---:|
| Discovery | −262 / −203 | +663 / +666 | +448 / +241 | +235 / +237 |
| East | −273 / −180 | +629 / +605 | +416 / +212 | +258 / +195 |
| North | +554 / +477 | +374 / +566 | −116 / −144 | −551 / −673 |
| South | −527 / −564 | +249 / −293 | +304 / +126 | +614 / +561 |
| West | +449 / +222 | −657 / −706 | −484 / −177 | −213 / −120 |

The [south brief](../../concepts/prompts/south.txt) puts the high way beyond the Hist. Its painting puts the upper arch at (1033,128). The same camera projects the proposed threshold at (399,150). Intersecting that painted ray with the high gate’s northing of +44 m yields (+31.09,+44,+19.22) m. The gate stands at (−30,+44,+17) m in the district. The 61 m easting conflict exceeds the width of the civic square. Moving it east of the Hist would reverse the high arch’s side in the north view.

This discrepancy survives the cardinal intake solver’s full range. For a south observer at (s,−d,h) looking north and down by angle p, depth to the Hist is D = d cos p + (h−10) sin p. The sign of the projected gate offset is the sign of −30D + s(44 cos p − 7 sin p). With d ≥ 95, h ≥ 30 and |s| ≤ 15, that expression is at most −2190 cos p − 495 sin p. It stays negative. The low arch in the same study also crosses the centre, −111 px observed versus +195 px projected. Preserve the foreground framing without forcing the camera to centre on both arches.

## Forge identification

The existing observations label a visible work frontage. The proposed point is a specific threshold. The solid outline encloses the full 4.7 m tall forge plot, extruded from +11.5 m, and includes its projected roof. Dashed outlines bound the east mason’s plot and Gam-Meesh’s house. Distances are to the nearest part of each convex projection. Zero means the mark falls inside the outline. No geometry is moved to obtain these distances.

| Observer | Threshold gap | Forge envelope gap | East mason gap | House gap |
|---|---:|---:|---:|---:|
| Discovery | 216 px | 40 px | 0 px | 0 px |
| East | 196 px | 54 px | 0 px | 4 px |
| North | 330 px | 258 px | 160 px | 170 px |
| South | 271 px | 125 px | 252 px | 132 px |
| West | 351 px | 244 px | 81 px | 149 px |

The discovery and east marks can overlap neighbouring roofs. A whole workshop envelope still misses both. Keep these observations as unresolved façade cues. The north camera is behind the south-facing entrance. Verify the flue, smoke and approach as separate points in the next pass. The square camera faces away from the forge. Turning at the same eye towards its threshold frames a 113 px adult, with no proxy tree hits in either cut or collision. Physical walls, smoke visibility and other occluders remain to test.

## Hist scale and people

The [measurement script](measure.py) projects the full near-cut Thorn proxy and the circular paving datum through the existing 36 mm horizontal sensor cameras. Ring marks read the outer step edges by eye. Crown bounds are approximate, especially against forest. The last column uses the proposed 6.9 m ring to screen out subjects inside it or outside the square.

| Observer | Observed ring width | Projected at 6.9 / 8 / 9 m radius | Painted / proxy crown width | Locally scaled radius from standing figures |
|---|---:|---:|---:|---:|
| Discovery | 308 px | 241 / 280 / 315 px | 298 / 249 px | 9.26 m |
| East | 300 px | 214 / 249 / 280 px | 293 / 223 px | 8.05–8.47 m |
| North | 333 px | 199 / 231 / 260 px | 311 / 241 px | 6.89–9.32 m |
| South | 324 px | 186 / 216 / 243 px | 302 / 231 px | 8.17–8.75 m |
| West | 290 px | 194 / 225 / 253 px | 305 / 201 px | 8.58 m |

For each standing figure, intersect the marked foot ray with +10 m paving. Project an upright [1.83 m body](../../../../docs/handover.md) and mark its 1.65 m eye. Solve separately for the height that would reproduce the painted vertical span. Multiply the radius inferred from the ring span by 1.83 divided by that fitted height. This is a local similarity experiment with camera and scene distances scaled together. It cannot establish a global terrain scale. Each figure’s sensitivity to a ±3 px change of span is in the report. The two north figures disagree by 2.43 m. On the west image the second figure back-projects beyond the plaza. Perspective, pose, crests and unknown elevations limit these estimates.

The 6 m radius loses 557 mm of root clearance with three 338 mm treads. At 6.9, 8 and 9 m the measured spare is 343, 1,443 and 2,443 mm. With occupied seat and prayer positions, the 1 m inward offset retains all 60 destinations and leaves 2,109 / 2,051 / 1,991 m² of connected centre area respectively. The measured proxy reaches 12.57 m above paving. Increasing the ring alone leaves the proxy crown unchanged. Check the actual crown separately.

## Ordinary eye checks

At (10,−5,11.65) the original 24 mm square view projects the council sill at (732,627) and summit at (734,150). A trial 18.35 mm view aimed at (−12,−10.65,10.57) places them at (894,481) and (895,104). The corresponding hand marks are approximately (970,478) and (888,107). Both lenses clear the proxy to the doorway, summit and minders. The wider trial helps the high shrine and threshold heights but moves the minders’ frontage inward. Its observed shop figure is an area cue. Door position and the raised entrance landing still require a model.

The 28 mm low road trial crops a standing figure’s feet at y = 1087 on a 941 px frame. With the same eye and aim, 20 mm brings the feet to y = 911 and includes the 2.33 m headroom control. The 27 mm high way trial already frames the gauge. A person 10 m along the 29 mm masons’ lane camera axis spans about 248 px. Road readings assume level gate paving up to the observer.

## Repeat

From this folder, use the repository Python environment and dependencies for the intake and root survey.

~~~sh
python -B measure.py
python -B overlay.py
python -B test_scale.py
~~~

The checks exercise camera inversion, correspondence identity, standing height, proxy intersections, occupied access, source hashes, repeatability and SVG registration. The painting measurements remain estimates. The study authorises no grade, placement or terrain edit.
