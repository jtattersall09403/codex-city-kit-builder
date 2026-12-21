# Skyrim mesh review · Thorn and Fort Thornmoth

21 December 2026 · Level 1, subject 04 · **tested, ungraded**. This is a clean modular export to isolated directories. The exterior and 52 local cells use the same opaque game-profile kit. No plugin, project registration or game installation was written.

[Master comparisons](master.md) · [Tower repair](switch.md) · [Exterior costs](outside.json) · [File receipts](meshes.json) · [Room routes](walk.json) · [Camera counts](visibility.json)

![Decoded diffuse, neutral mesh, collision and depth differences in six cells](rooms.jpg)

## Changes against 2046c03

- **Three towers.** The distant Belvedere now uses the fired caps and smoked sheathing of the near cut. Only Thorn selects this variant. In the [fixed street view](switch.jpg) mean red drift fell from +7.75 to +0.23 levels, blue from −8.68 to +0.70. The high view still loses the raised rows. [Compressed close-ups](details-compare.jpg) and [light sweep](details-sweep.jpg) confirm a darker field on the far hip. The two former tower maps, clay and umber, remain available in the workshop. The active stock now uses 37 pairs. The [detail receipt](details.json) binds the original [full chain audit](../../L1-03/finish/chains.json).
- **Four stalls.** Each far GrainSale keeps both edges and the middle of each dye band, with three spans over the slope and the original turned hem. It drops from 2,156 to 1,136 triangles. All four together save 4,080 triangles. In the [installed mark study](marks.jpg) the frontal madder mask overlaps by 98.89% and the low hem by 98.07%. The earlier, heavier version reached 100% and 99.88%. The [underside camera](master-colour.jpg) shows a coarser scallop. Its p95 near to far depth difference rose from 9.36 to 30.17 mm. This remains a switch check.
- **Bearing.** Both cuts still cover all 183,596 vertical rays per panel assembly in test_thorn_marks. On the new distant cut the minimum clearance over wood was 6.21 mm, minimum roller bearing 4.85 mm and shortest continuous roller seat 9 mm. All [four roof and attendant boxes](spacing.json) still clear their surroundings. The [second angle](master-grey.jpg) retains the roll under the slope.
- **Prior review.** The [delta](delta.json) checks identical near geometry, placement rows, hulls and sockets across all 238 exterior keys. Only two distant NIFs changed across the 682 independently emitted files. The other 680, including every room mesh and all near collision, match byte for byte. The [local sweeps](thorn-walks.json) and [outbound and return results](through.json) agree with the control except for the source digest. Both survey streams still reach 278 points and 187 local segments. Those exterior tests include the trial land.

## Measured output

The [registered atlas](registration.json) has [2,041 exterior references](inventory.json). The terrain preview contributes one reference and 29,786 triangles per cut. It stays out of the mesh export. The game repository at [ba5dc3a](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b) supplies the independently pinned readers and [survey inputs](../../../../terrain/README.md). The two marker locations remain 159.1 m apart. The field route, Coldbrine and the separate fort approach retain their original coordinates. The pinned LAND window remains outstanding.

| Scope and cut | Placed meshes | Shape instances | Visual triangles | Decoded collision triangles |
| --- | ---: | ---: | ---: | ---: |
| Exterior near | 2,040 | 11,335 | 9,329,170 | 131,904 |
| Exterior distant | 2,040 | 9,108 | 1,039,391 | 0 |
| All rooms near | 104 | 928 | 3,194,743 | 56,664 |
| All rooms distant | 104 | 679 | 476,732 | 0 |

There are 474 exterior NIF files and 208 room NIF files across both cuts. Repeated doors account for shared paths. Across 578 case-insensitive filenames every repeated name had identical contents. All 74 referenced DDS paths resolved to complete mip chains. Repetition counts are before culling and rooms are separate loads. A clean diagnostic uses the workshop's conventional ARGGid and Argonia/Gideon names, isolated by folder. Never copy this set over a city installation. Separate project namespaces, release assembly, terrain fitting and world LOD require their own checks.

The [readback](meshes.json) reopens every file with the game's reader, checks material names and shader flags, solid collision layers, indexed positions, normals and UV winding against the atlas, and compares the corners of each transformed collision box with the decoded triangles in both directions. Exterior maximum vertex displacement was 0.000135 game units rounded up, maximum collision error under 0.000049 units. The chart error field measures fractional repeat displacement after half packing. The measured displacement and box agreement test the transfer. The choice of hull shape needs its own review.

The [room replay](walk.json) uses the emitted local transforms and decoded near triangles with roomcheck.validate. Both streams passed 333 stations and 32 authored lines in 52 rooms. Maximum station errors were 99.7 mm on render and 91.7 mm on collision. The game door registrations, furnishing, dynamic occupants and runtime paths remain open.

## Read the room sheet

Rows show the palace entry, Two Lanterns, Canal05, Queen's hold, the fort gaol and the quartermaster. Columns show the indexed surface with vertex colours and diffuse DDS, neutral indexed geometry, Havok boxes, then a comparison of first-hit depths. Amber marks visible fabric over 100 mm ahead of collision or alone on the ray. Cyan marks collision ahead or alone. These are two-sided depth tests with simple lighting. The diffuse previews use the decoded base map and box filtering. They omit game lighting and tangent shading.

Joists and jambs stand proud of the backing. Solid rail boxes bridge the open balusters at the palace and Canal05. The hold has broad cyan patches between ribs, and the guard frame blocks sight through part of the visible grille in the collision view. Check projectile and interaction clearance there. The issue counter keeps a continuous hull below its rim. [Camera receipts](rooms.json) give the exact eyes and sampled differences.

## Cost work still required

[15 exterior cameras](visibility.json) use sse_visibility at 960 × 540 on actual near shapes. The market has 1,699 projected shapes, of which 591 own at least one nearest pixel. The fort drill view has 6,989 and 376 respectively. Inlet has 9,441 and 4,164. The raster omits terrain and treats roofs as opaque on both sides. These figures cannot predict draw calls, identify permanently hidden faces or establish a frame budget.

Start the next physical pass with the 665 reed, Imperial and Dres window bays. Together they contribute 2,985,938 near triangles, 5,079 shape instances and 47,880 collision triangles. They retain 398,928 triangles and 4,260 shapes at distance. On a single near reed bay 1,864 triangles are drift and 1,532 cord. Evaluate the back and sides, masters, local sightlines and installation frequency before simplifying any member. The Inlet view also exposes the reed stops and runs. Review their fringe against adjacent modules. Keep the far bridge colour, projecting iron grille, fine counter relief and shield pins open. The viewer's 43 m boundary is independent of the game's actual transition. Repeat affected tests after L1-05 and L1-06.

## Reproduce

Prepare a fresh game build as in [STATUS](../../../../STATUS.md). Compile the workshop writer using [pinned nifly](https://github.com/ousnius/nifly/tree/108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515) and targets/skyrim-se/compile.sh from work/Thorn. Set PROJECT to the absolute Argonia checkout with tools/navmesh/nif.py and nif_bounds.py. Set COAT to a private absolute folder produced by the [finish trial](../../L1-03/finish/finish.md) and TRIAL to a fresh absolute directory. Run from the kit checkout with RECAST set.

~~~sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$PROJECT:$PWD/work/Thorn/src:$PWD/tools"
mkdir "$TRIAL"
python cities/thorn/workshop/export/mesh_trial.py work/Thorn "$TRIAL/stock" work/scratch/nifwrite
python cities/thorn/workshop/export/mesh_audit.py "$TRIAL/stock" "$COAT/Data" "$TRIAL/measure"
python cities/thorn/workshop/export/mesh_lens.py "$TRIAL/stock" "$COAT/Data" "$TRIAL/measure"
python tools/sse_visibility.py "$TRIAL/stock/Exterior" work/Thorn/survey/views.json GrainBridge Market Quay Court Forecourt Weir Foundry Roris Drill Postern RiverWatch Bond Toll MothRoad Inlet > "$TRIAL/visibility.json"
python cities/thorn/workshop/export/mesh_delta.py "$CONTROL_ATLAS" work/Thorn/atlas "$CONTROL_STOCK" "$TRIAL/measure/meshes.json"
~~~

The final line uses the saved exterior atlas and independent clean export from 2046c03. Keep the control and new builds apart. In work/Thorn repeat master_trial, switch_trial, mark_trial, stall_spacing and finish_details as in the linked reports. For the snapshot test link the private texture tree into the trial exterior Data folder and set SSE_SNAPSHOT to the exterior scope. The checks ran with assertions enabled. All 96 tests passed across the previous 77, seven new master and transition controls, four mesh controls and eight SSE tests including real writer output.
