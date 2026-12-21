# Merchant street — joined shops and the lower approach

21 December 2026 · Level 1-01 · **Review open**. This is the actual physical assembly on a test deck. The topography and skyline are still to be integrated. The owner's [exact overview](../../../../concepts/overview.png) and [merchant street](../../../../concepts/merchants.png) remain the design authorities.

![Built street in daylight](street.jpg)

[Grey](street-grey.jpg) · [Forced mid at the same lens](street-mid.jpg) · [Fresh generated study](study.jpg) · [Prompt and inputs](study.txt) · [Opened crops](zooms.jpg) · [Assignments](matches.json) · [Crop and image hashes](pairs.json)

## Three occupied shells and real grade change

![Rear of the corrected stepped shop row](back.jpg)

[Rear before coping and drainage corrections](back-before.jpg) · [Before camera and mesh hash](back-before.json) · [Grey](back-grey.jpg) · [Forced mid](back-mid.jpg) · [New generated rear study](back-study.jpg) · [Prompt](back-study.txt) · [Opened crops](back-zooms.jpg) · [Assignments](back-matches.json) · [Crop hashes](back-pairs.json)

Three widths of 6.4 m each take measured depths of 6.4, 5.6 and 4.0 m. Each has a continuous rear wall with deep glazed openings, side and party walls, two supported floor planes and a closed roof. Their masonry skin, returned courses, bonded quoins, separate coping blocks, continuous bedding and pierced drainage throats are built geometry. The later room programmes must determine the stairs and upper-storey use. Actual roof discharge and soil/grade contact remain open.

The first rear render lacked individual coping and corner details. The revised geometry passed the same floor, wall and envelope tests. A third stream of simplified collision was checked separately. The new outlets have a clear throat and bounded stone jambs. Both near and mid show the opening. The near coping joints and quoins read in the new render. The mid cut loses individual bonds. The hall's rear gable changes to ochre and the plinth loses horizontal courses at mid; reopen the responsible generators.

![Stairs seen from the lower approach](foot.jpg)

[Grey](foot-grey.jpg) · [Oblique at standing height on the pad](apron.jpg) · [Grey oblique](apron-grey.jpg) · [Actual landing measurements](landing.json) · [Combined walking, fit, camera and mesh hashes](views.json)

- Ten risers of 161.48 mm, each 325 mm deep, a 2.1 m continuous apron and a lower pad. The stair is 2 m wide outside and 1.42 m clear between cheek walls; the study requests a 2 m clear route. One actor passes, and the full passage and pedestrian flow need rechecking. The measured tread heights are within 2.8 mm on the near triangles and the collision error rounds to zero at 0.1 mm. Independent isolated tests measured all 552 support rays per stream and 288 mm minimum footing burial on the sampled terrain. Three doors clear when open and block when closed.
- A party-pier arch connects the arcade to the east row. Both ends bear on the actual adjacent structures. Independent tests check six points across the bearing strip and seven heights, passage and pier hits in all three streams, plus spans of 3.4 and 6.2 m. No cap return needed.
- All nine stations connect from the lower pad to the three doorways, three shop interiors, landing head and court on both the render and collision meshes. Surrounding ground, fall protection on exposed deck edges and connection to the real road still need fit. The visible void below the test deck is recorded and has no completion credit. The filled study has the stairs facing the court, whereas the built steps reach the opposite approach around the turn. Recheck wayfinding after placing both approaches.
- Union of projected near and collision triangles covers the actual stepped footprint. The combined shop, plinth, leaves and screen stay in surveyed land and city, with 294.5 mm to the south boundary and 100.9 mm minimum gap to protected areas. The exact union avoids the false obstacle from a convex hull across the empty stair corner. It overlaps 154.55 m² of the draft Market outdoor polygon. The new district must reauthor the remaining public market, circulation and all nine affected uses. No site approval.

## The visual checks

Both generated studies were conditioned on approved references and the preceding actual samples. All twelve corresponding grey and colour pairs per study were opened. The rear report explicitly marks the two terrain cells absent. The street report marks palace and shrine skyline absent. The rear sky-only cell has no architectural credit. The crop files are regenerated at native pixel coordinates by the command below; the compact strips preserve the inspection record and full views preserve composition.

The physical join, roof profiles, plinth and door scale are present. The references show deeper irregular stone surfaces, uneven worn glazing and copings, stained waterways and roof discharge, more varied joint and paving relief, and many more small occupied details. In our render the courtyard surface is flat and the channel and basin lack convincing water. Fine roof boarding, tile texture, quoins and lantern ornament simplify at mid. Sky and terrain gaps are explained by the staging boundary. Actual city streets, roofs and users must still be built and tested; images alone cannot pass these checks.

## Skyrim mesh readback

[Exported comparison on four cameras](packed.json). Modular and packed Skyrim-format meshes were read independently. No runtime verification.

| Measure | Modular | Packed |
| --- | ---: | ---: |
| References | 86 | 47 |
| Near shapes | 654 | 356 |
| Mid shapes | 614 | 341 |
| Near triangles | 567,108 | 567,108 |
| Mid triangles | 72,598 | 72,598 |
| Collision boxes | 1,115 | 1,115 |
| Sockets | 173 | 173 |
| Unique referenced near NIF MiB | 10.82 | 16.11 |
| Near shapes above four lights, box/vertex | 8/8 | 0/0 |
| Mid shapes above four lights, box/vertex | 5/5 | 0/0 |

Four fitted socket carriers retain all twelve emitters. Max fixture movement 0.00271 game units. Socket error under 0.000001 m; maximum grouped position drift 0.000062 game units and collision drift 0.000038 game units. Cut corners stay within 0.008 tangent component. The conservative sphere probe still flags four near and eleven mid shapes; actual moving camera and shadow checks remain owed. Object LOD4 and LOD8 candidates meet the stage budgets in the sample, 30 files read back. The busiest of four box-frustum cameras falls from 632 to 334 shapes, and the largest triangle count is now 547,920. No occlusion, actors, engine streaming or frame-time measurements. The current light plan uses explicit independent carriers and paving cuts at both distances, as in the previous trial.

## Optional pavement trial

![Near and forced mid paving before and after a material repair trial](flags.jpg)

[Measured material partition](flags.json) · [Regression and replay](../../../../../../tests/test_market_flags.py). Twenty-three repair areas retain the continuous surface and rill geometry. Of 921.94 m² of original flags, 101.64 m² use worn wash, 9.27 m² use setts and 6.31 m² have the wet treatment. Both cuts add 426 triangles. Independent support probes across 54,179 or 54,180 points in each cut agree with the original surface to 0.00000006 m. The packed projected union differs in area by less than 0.000002 m². No new texture maps. The repair edges cut some original stone joints; align patches to their actual bond and recheck the street. The coupon renderer has no native specular water effect. This is an opt-in trial and has not been included in the above packed court.

## Sightline and district revision

![Measured setback option on the earlier district](setback.png)

[Setback calculation](setback.json) · [Reproducible tool](../../../../workshop/market/setback_fit.py)

A ray band covers the entire 2 m leading stair segment and a 3 m projected crown at z30–31 m. The earlier pose only clears both streams across 0.25 m of sampled standing positions. The cistern, pot and entry arch are the first obstacles. Vicecanons can retain 104.72 m² at the lower storey, cap at z22.2, and a recessed upper candidate with 3.2 × 5.2 m clear dimensions. The lower cap leaves 0.43 m of measured clearance on the sampled rays. The proposed relief includes up to 4.575 m of fill. **This is an envelope check.** The upper tower, roof, retaining structure and nine displaced uses need full construction, programme and access proofs.

**Second trial.** [Wider view, geometry and user checks](widen.json) · [Search and measurement code](../../../../workshop/market/setback_widen.py). Using the final joined atlas, shift the entry arch 0.20 m, its outer pot 0.60 m, the west pot 0.15 m in each axis and the cistern group 0.30 m across and 0.20 m back in the hall frame. The shared viewing interval expands to 1.15 m across 24 sampled offsets and three eye heights, 3,744 rays per stream. Seventeen user/route stations pass in both meshes, including seats and water points; thirteen public/shop routes still pass with all four user boxes present. Two parallel entrance tracks, each sampled at 45 stations, pass support and swept clearance. Combined nominal way is 1.95 m. The combined protected gap remains 100.9 mm. The widened Vicecanons upper room candidate has 3.2 × 4.8 m clear dimensions; the roof cap retains at least 0.403 m to the crown rays. The adjusted Canal26 cap resolves five original ray margin failures and retains 97.36 m² lower footprint. The nine-use ledger remains explicit. Candidate transforms were applied to the actual triangles for this test; they still need building, matching daylight renders and packed readback. Repeated baseline atlas/search/route tests matched. The final Canal26 margin-only refinement was checked independently; the complete final JSON has not yet been replayed byte-for-byte.

The owner's latest instruction supersedes the illustrated parcel interpretation. Replan using the exact pinned overview image from commit 440bac5, preserving the separate western hill fort, offset climb, old keep, shrine precinct and waterfront composition. Current measurements are specific to the preceding district and must be rechecked against the new ground plan.

## Replay and next experiment

Prepare the game-profile market material atlas, Recast and NIF writer from the [workshop environment](../../../../workshop/). From the checkout root, with the market directory and review on PYTHONPATH:

~~~sh
python cities/thorn/workshop/market/landing_review.py --pack
python cities/thorn/workshop/market/landing_matches.py work/Review/LandingPairsNew
python cities/thorn/workshop/market/landing_matches.py --back work/Review/LandingBackPairsNew
python -m unittest discover -s tests -p 'test_factor*.py'
~~~

Use fresh local directories. Compare the recorded image and mesh hashes; the scripts reject mismatched camera passes and packed geometry. The 50 regression tests across Factor, correspondence, site export, fitted export, package recipes and packing passed; the three extra connector tests and paving trial also passed. [Site input digests](site-inputs.json) bind the fit and view measurements to this provisional plan.

Next: implement the widened court transform in a copied assembly, rerender at the same lenses, verify the arch, cistern, seats, pots and four actor boxes against the real surrounding slopes, preserving the whole market and nine displaced functions. Correct rear mid gables and footing courses. Trial weathered paving and rill surfaces in both cuts. Build actual Vicecanons setback, connected lower street, edge barriers, actual palace and shrine crowns in the corrected district reference frame. Recheck walk, lighting, site footprint and daylight matched comparisons. No 90% score awarded.

[Next cycle: tested detail and bond repairs, widened geometry trial](REPAIRS.md).
