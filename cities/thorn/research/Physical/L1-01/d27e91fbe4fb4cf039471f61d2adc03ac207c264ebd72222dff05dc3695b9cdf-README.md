# Central long-island dry-bank quay — physical experiment, 21 December 2026

**State: incomplete Level 1 physical prototype.** No subject grade, district delivery, runtime verification or terrain registration. See [site and programme audit](PLAN.md). The approved overview is the original reference. The island contains dry ground above the replay waterline; neither boat placement nor deep-water berthing was assumed valid.

## Study and built sample

[Generated study](study.png) (conditioned on the approved overview, day-market finish and prior reed frontage actual render). [Actual aerial](aerial-near.jpg), [grey](aerial-grey.jpg), [quay-height doorway](join-near.jpg), [bank structure](bank-near.jpg), [cargo approach](court-near.jpg). The tested pair is HideStore and Canal28, on their exact primary rectangular envelopes and 12.2 m common wall. Two repeated 6.8 m × 6.1 m public deck modules occupy 82.96 m²; the other four deck modules support the warehouse footprints. The 3.52 m² allocated Canal28 south return and the remaining irregular YardCut are still missing; the two measured yard pads preserve their separate public land allocation. The early sample is deliberately empty of native activators and contents. Wall/fascia/roof projection and adjacent site footprint fitting still require independent whole-assembly audit.

The new opt-in stock shares reed deck primitives and joins, with grade-fitted bonded masonry/timber feet instead of extending driven marine piles to arbitrary heights on dry terrain. Every toe is surveyed from the actual replay raster corners. Posts bear on courses with a solid bonded core. Deck laps correct independently baked float32 edge errors. The two modest tiled gables close at a supported valley, a physical cradle below the gently falling liner. Native door bores and lintels are real geometry; the door object must later be a separate authorised binding. A fixed bollard and tie socket sit outside both pedestrian tracks. No invented ownership, heraldry or active crane. The cooperative tests only cover geometry and mesh navigation envelopes.

## Measurements

- Two continuous public lane centre lines at x=54.35 and 55.40 m in the larger draft, separation 1.05 m vs 0.914286 m workshop body diameter; both visually and collision-clear over this 12.2 m segment. 65 mm lower-body envelope and 200 mm extra headroom tested. Separate Canal28 and HideStore doorway paths and measured grade/thresholds; no island-wide navmesh or bridge/town path certification. Source checks include the complete short HideStore yard approach, native readback checks the final cargo bore and entry.
- 7,810 seam rays per source cut and stream all finite; near render -0.310 to +16.715 mm, mid -0.466 to +16.361 mm, collision 0 to +16.000 mm at door lips.
- Support embed across main dry-head fixture measured 357.42–361.75 mm visual, 360.00 mm hull. Held-back alternate southern station at world (56.6,-86.95,2.4) also passed 3,055 tread rays per cut and stream and two clear lanes, with 358.29–362.63 mm visual embed, 360 mm collision. Alternative shallow grade source-tested; not visually rendered separately.
- Native terrain source replay (from skyrim-argonia@ba5dc3afb28ac248a4a1ccd096787cce285bf86b) remains unpinned to the latest game record; 128 game-unit raster spacing (=1.829 m). Conservative bed extrema around every bearing. No actual LAND patch claimed.
- Initial source tests revealed 81 precisely seam-centred samples missed each visual cut due to float32 independently transformed boundaries; a recessed tongue on one side and 6 mm hull lap preserve visual contact and floor clearance. Initial marine sample expected too many collision triangles; a verified single primitive hull has 12 triangles, with toe and top checks. [Original failed tests](failed-source.txt). A possible high valley hanging over the adjacent roof skins led to a timber cradle seated at z=3.225 m across both cuts; both graded modules explicitly retested. [Earlier aerial](failures/pre-valley-aerial.jpg); final aerial above. [Failed wide-lens framing](failures/axis-framing.jpg) retained separately; it supplied no evidence.
- Final [measurements](measure.json), [five source tests](tests.txt), [native readback](native.json). Final post-valley rerender [receipt](receipt.json) and prior [source receipt](pre-valley-receipt.json) include original full views; the three final walk JPEG hashes are bit-identical to the prior stage. The join/court/bank views inspect unchanged components, prior camera/geometry receipts kept. Forced-mid bank captured separately [receipt](bank-mid-receipt.json).

## Actual native export readback

Twelve separate physical pieces: six platform modules, two door-bearing bays, one representative roof section, one party valley, two yard pads. Native geometry is decoded from actual exported NIFs, not inferred from counts. Source full fixture includes unexported architectural surroundings and replay terrain, 213,431 near / 36,984 mid render triangles. Actual subset:

| | Near | Mid |
| --- | ---: | ---: |
| Render triangles | 101,834 | 22,744 |
| Native shapes | 68 | 62 |
| Collision triangles | 4,044 | 0 |
| Native bytes | 6,374,029 | 1,740,604 |
| Readback seam rays | 9,234 / 9,234 | 9,234 / 9,234 |
| Readback visual floor extent | -0.300..16.721 mm | -0.457..16.361 mm |

Every native collision seam ray finite at 0..16 mm, including the physical timber sill. Two tracks and two door bores pass actual decoded near/mid/hull headroom. Position error zero game units, normal quantisation error ≤0.003922, UV repeat error ≤0.000977, collision vertex error ≤1.502e-5 game units, exact vertex RGB. Mid export omits hulls by existing LOD policy and source mid hulls were separately checked. No new material textures; existing oak/drift, basalt/splash, plaster/ochre and smoked tile materials reused. Triangle cost of repeated structural detail and roof tile rolls still warrants packing, shape-budget and world LOD tests; this is a detached modular native-export proof. No packed equivalent, cell/light/runtime gate, final memory estimate or actual distance transition yet.

## Every correspondence inspected

Generated study and actual images are retained at original resolution. All 12 enlarged pairs explicitly opened in each pass, with D1 feature absent (observed against the actual bare skyline and guard); no unobserved positives inferred. The manifests preserve exact native crop and source hashes, maps reproduce the full verified archive instead of storing duplicated giant images. 
- Textured [row 1](correspondence/near/inspect-1.jpg), [row 2](correspondence/near/inspect-2.jpg), [row 3](correspondence/near/inspect-3.jpg).
- Grey [row 1](correspondence/grey/inspect-1.jpg), [row 2](correspondence/grey/inspect-2.jpg), [row 3](correspondence/grey/inspect-3.jpg).
- Same lens actual [walk near](walk-near.jpg) / [grey](walk-grey.jpg) / [mid](walk-mid.jpg), [door near](join-near.jpg) / [grey](join-grey.jpg) / [mid](join-mid.jpg), [cargo near](court-near.jpg) / [grey](court-grey.jpg) / [mid](court-mid.jpg), [bank near](bank-near.jpg) / [grey](bank-grey.jpg) / [mid](bank-mid.jpg).

Cell readings: A1 braces and body posts physically pronounced, but missing dense peg heads, carved end stops, irregular wear and vines. B1 actual connected rolled ceramic bed and simple eave; insufficient hollow curved ceramic mouths, elaborate fascia relief and rafter end detail. C1 actual joined pair and valley; reference larger mixed-height dense roof run and palace skyline still absent. D1 crane, hoist and skyline absent; guard-only crop. A2 actual boxed collar and worn plaster with small grille; stone scale too small, grille lacks finer crossbars and amber panes, roughness/scraped chips below required density. B2 real broad cargo bore and floor but no native leaf, straps or internal stock. C2 actual threshold and jointed upright, insufficient weathered door hardware, repeated frame profiles and no amber infill, native cargo absent. D2 structural joined rail and straps survive mid geometry, but rounded hand-polished rail edges, deep collar and work fittings insufficient. A3 foot and continuous timber tread: collar undersized and lack of accumulation at wall edge. B3 board seams and real textured tread persist, but visually repetitive grain and marks. C3 physical projecting joist and undercroft brace; coarse endgrain, insufficient visible fasteners and rounded worn edge. D3 actual stacked physically seated foot, sound silts but visually uniform; replay earth lacks moss, litter and humid strand detail. Mid preserves guard collar and structural form, removes tiny pegs; actual yard flag tone and joint scale visibly change from grey flagstones to bright paving at mid. Fix at owning paving/material operator, preserving tested grade. Actual distance-switch and world LOD remain outstanding.

## Next experiment

1. Produce fresh close study of the warehouse structural detail within approved style, with larger varied and locally damp collar stones, timber joint pegs, curved open-look ceramic lip with actual supported tile profile, deeper joinery, amber or functional unglazed lattice variant consistent with use and lore. Improve local plank repair and weathered base. New own-stock or verified reused primitive only; no unapproved faction decoration. Use the actual low-eave camera and one long view with both warehouse front and guard, plus held-back shallow grade. Recheck five existing test cases, all native seam rays, route and actual holding/door clearance. Add variant dimensions, light reach, native interactive references, and measurable exterior trim and roof projection. Repeat full grey/textured correspondence and distance cuts; fix yard paving near/mid colour difference.
2. Extend coupon through Canal28 remaining southern return and other named island yard boundaries to PuntLane and quay access; validate continuous door and quay grade, water edge and circulation. Author exact support/loose/native furnishing reserves and separate use identities without collision overlap. Use actual pinned current worldshore, complete public access proof.
3. Full island fit, hull and gangplank, wet berth area, functional loads and interior/ownership/lock schedules remain outstanding. Ulvarys full 16×9.6 m legacy core fit is not demonstrated; verify actual roof projection and height, preserve quiet route, native chests and required programme. No grade.

## Reproduce

From prepared repo root with existing workshop materials and game reader installed:

    export THORN_REPO="$PWD" KIT_PROFILE=game
    E="$PWD/cities/thorn/research/Physical/quay"
    export REED_MATS="$PWD/work/Thorn/materials" SOIL_PLAN="$E/soil/soil.json"
    export PYTHONPATH="/path/to/skyrim-argonia${PYTHONPATH:+:$PYTHONPATH}"
    python -m unittest discover -s tests -p 'test_quay_stock.py' -v
    python cities/thorn/workshop/construction/quay_review.py --out /tmp/quay-proof --view aerial --view walk --view join --view bank --view court
    python cities/thorn/workshop/construction/quay_native.py --out /tmp/quay-proof --writer /absolute/path/to/compiled/nifwrite
    python cities/thorn/workshop/construction/compare_quay.py "$E" --out /tmp/quay-pairs

The original temporary proof SOIL_PLAN is retained; no default recipe changes. [Input hashes](inputs.json) record observed source files and evidence. Current material build required; no claim of stable runtime memory or final site/registration. Generic optional stock additions made concurrently require revalidation at integration.
