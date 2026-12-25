# 21 Dec 2026 — Fitted reed bank foundation and joined boardwalk

**No level review awarded.** Detached reusable physical stock for the lower waterfront reed houses, supporting the owner-selected overview's stilt row. This proof includes the fitted base, inherited partial reed wall fixture, and measured replay terrain. Legacy estuary.Base remains unchanged.

![Actual fitted base on replay slope, cropped roof](Canal17-bank-near.jpg)

[Generated study](study.png) · [same camera grey](Canal17-bank-grey.jpg) · [same camera mid](Canal17-bank-mid.jpg) · [walk near](Canal17-walk-near.jpg) · [walk mid](Canal17-walk-mid.jpg) · [water side](Canal17-water-near.jpg) · [held-back pile contact](Canal17-foot-near.jpg) · [second location, rotated](Canal16-rotated-bank-near.jpg)

## Authority and scope

- overview.png supplies the composition; reed.png supplies local vernacular; day-market.png supplies restrained weathering. Fresh study conditioned on these and the actual old [water coupon](baseline-water-near.jpg). Original study and three supplied reference thumbnails retained. The generator depicts living roots at the bases; these are excluded because the construction uses driven timber piles.
- The larger district.json reserves four connected dwelling footprints in the eastern reed-bank row. Canal17 local centre (-8.75,-86.95) and Canal16 (-8.75,-67.45) tested. The latter is turned 180° in the detached proof to challenge grade fit; this is not a proposed actual dwelling orientation.
- Platform 8.5 × 6.5 m, gross pedestrian allocation 2.6 m; deck 2.4 m above replay water. Partial house wall, open cropped roof, no stairs to shore or four-unit city assembly yet.
- inputs.json records source hashes. Embedded replay from skyrim-argonia@ba5dc3afb28ac248a4a1ccd096787cce285bf86b is unpinned to the commission's current game file. Native 128-unit raster pitch = 1.829 m. Local bed min/max from corners covered by each pile footprint bounds either possible native triangle diagonal. No game terrain changes.

## Physical construction, failures and repairs

- Historical 7.4 × 8 m base has fixed pile depth; now calculate each of 12 pile lengths from conservative minimum native corner elevation under its footprint. Driven pile bottom 450 mm below that corner. Continuous sill/header layers bear under 142 mm boards. Braces terminate inside actual pile and beam; explicit near/mid geometry and publicWalk socket.
- Continuous tongued deck with slightly irregular top arrises. Initial isolated rays revealed deep open seams. A recessed continuous timber layer closed them. The repeated join coupon then exposed 127.556 mm mid-visual recess at 1 mm from the end plane. The shared relief warp moved mating planes independently. Local end-plane normal-guide constraint (established bedcap/quoin pattern) corrected both cuts. Final 2,511 rays at a 1 mm seam raster in every visual/collision stream found max visual recess 0.926 mm near, 0.691 mm mid; collision plane error below 0.001 mm.
- Failed [solid green moss shoulder](failures/failed-solid-moss.jpg), [green tape segmented shaft](failures/failed-green-tape.jpg) and [mid board grain](failures/failed-mid-boards.jpg) preserved. Current timber shaft gets continuous established vertex soil absorption from proof-only named waterline rule. Mid geometry retains near board cuts. No new textures or global finish edits.
- Original study-conditioning baseline had neutral bed and different daylight context. Current matched cameras use the same lens, target, dimensions and daylight for the near, grey and forced mid.
 
## Measured results

| Detached platform | Canal17 | Canal16 (rotated) |
|---|---:|---:|
| Replay bed range versus deck (m) | -2.971 … -1.600 | -2.971 … -1.829 |
| Near visual embedding below lowest counted bed corner (m) | .4477 … .4534 | .4488 … .4526 |
| Native near collision triangles | 384 | 384 |
| Native render triangles near / mid | 12,897 / 3,012 | 12,888 / 3,012 |
| Native shapes near / mid | 4 / 4 | 4 / 4 |
| Native byte size near / mid | 609,831 / 222,554 | 607,441 / 221,274 |

Each source platform geometry stream passes 10,829 independent rays near and mid (visual tread hits within 9.419 mm below, 2.238 mm above datum; collision z=0). Eight walking segments per stream per case and cut cover three parallel aisle lines and one entrance line in detached/partial-wall contexts. Joined coupon covers three traversing routes per stream per cut. Alternative 9.2 × 7.5 m width/length opposing slope passes detached tests. Independent intersections verify positive sill/plank overlap (>5 mm), stacked header/sill overlap (>60 mm), pile-to-header overlap (>220 mm). Geometry evidence, not engineering certification.

Native export.bake / packcheck.decode verifies actual exported NIF position error 0 game units, normal error ≤.003922, UV repeat ≤.000970, collision vertex error <1.31e-5 game units, exact baked RGB. Waterline vertex absorption changes timber readback RGB ~[126,132,121] below water against [208,211,207] at deck. Mid NIF intentionally has no collision; source mid hulls independently measured. Fixture, source and export scopes distinguished in receipt.json and native.json. Actual packed city performance and engine behavior unverified.

## Visual inspection: every 12-cell corresponding pair, both passes

[Textured row 1](correspondence/near/inspect-1.jpg) · [row 2](correspondence/near/inspect-2.jpg) · [row 3](correspondence/near/inspect-3.jpg) · [grey row 1](correspondence/grey/inspect-1.jpg) · [row 2](correspondence/grey/inspect-2.jpg) · [row 3](correspondence/grey/inspect-3.jpg).

The exact native original/crop hashes, pixel boundaries, mapping and verified file receipts are retained under correspondence. The compare_stilt.py script regenerates the full workshop archive from original sources without duplicate copies of the originals, reference, native crops and large pair grids. Both passes were visually opened and inspected; correspondence is no passing grade.

| Cell | Actual comparison and discrepancy |
|---|---|
| A1 | Two dressed rails and pile; rope wraps shaft but interrupted by rail. Near band decorative without true lashing; mid loses most upper band. |
| B1 | Inherited window grille, woven wall and depth; weave and joinery coarser; reference has greater tactile relief. |
| C1 | Actual guard post and rope foreground depth. Support readable; reference ties around rail and has richer hewn ends; resolve mortise/pegged joint or true tie. |
| D1 | Wall retains grille openings and sill depth. Dark reverse daylight reveals weaker ornament, wicker weave and plank edge; city backdrop absent in fixture. |
| A2 | Measured header, pile, diagonal brace. Reference richer irregular timber edges and pegs. |
| B2 | Sill/header stack bears with brace into post; source contains coarser square ends, lacks individual projecting joists. |
| C2 | Pile-to-girder intersection measured; peg ends and end-grain still too few and too clean. |
| D2 | Rear pile/brace silhouette consistent, less dense joist projection and cut detail. |
| A3 | Terrain slopes under actual foundation; positive contact. Mud uniform and dry-looking, lacking sediment, puddles, stones, vegetation. |
| B3 | Continuous timber grain at foot; root embellishment omitted intentionally. Native vertex stain proven, shore mud needs wet detail. |
| C3 | Analytical water plane clips pile at replay datum, hides bed; runtime reflection, foam, tide not verified. |
| D3 | Adjacent piles penetrate replay bed; shore ecology, transparency and waves unresolved. |

## Reproduce

Run from repository root using normal prepared Thorn materials, compiled native writer and read-only game navmesh reader:
    
    export THORN_REPO="$PWD" KIT_PROFILE=game
    E="$PWD/cities/thorn/research/Physical/reed-stilt"
    export REED_MATS="$PWD/work/Thorn/materials" SOIL_PLAN="$E/soil/soil.json"
    export PYTHONPATH="/path/to/skyrim-argonia${PYTHONPATH:+:$PYTHONPATH}"
    python -m unittest discover -s tests -p test_reed_stilt.py -v
    python cities/thorn/workshop/construction/reed_stilt_review.py --out /tmp/reed-stilt-proof
    python cities/thorn/workshop/construction/export_stilt.py --out /tmp/reed-stilt-proof --writer /absolute/path/to/compiled/nifwrite
    python cities/thorn/workshop/construction/compare_stilt.py "$E" --out /tmp/reed-stilt-pairs"

5 tests passed in 7.741s. soil/ proof-only source inputs include one named water rule inserted, ["(?:ReedStilt|StiltA|StiltB)",-2.4], in soil-beds.json. Names are the detached proof names; final integration must adapt to actual registered piece names. No default source recipe change.

## Next concrete experiment

1. Use fresh study and preserved actual bank/walk/foot views to resolve physical guard joining, disappearing mid bands, real peg ends and restrained irregular cut profile without breaching tread/mesh/material budget. Repeat matching cameras and held-back foot, both orientations, joined rays and all correspondences.
2. Pin actual game LAND and shore; survey all 4 real platform footprints. Reconcile actual bed and water with authored plots and native diagonal. Author joined connections, stairs/ramps and boarding paths. Gross 2.6 m aisle narrowed by guard and trim; tested actual centerlines (-3.19,-2.91,-2.52) establish passage but don't prove full nominal width. Measure real clear cross-section and widen as appropriate.
3. Develop detached saltrice and littoral water/drainage stock in separate studies. Runtime actual transitions/world LOD, material finish, full district and interior shell assembly remain unverified. No score or assembly credit.

