# Window stock and the Thornmoth grilles

21 December 2026 · L1-04 · **Tested offline, ungraded**. Control e37c24c. The changed generators are in b842a9f and 88f63c7. Keep the diagnostic ARGGid files isolated from every game installation.

![Installed windows before and after, near then distant](installed.jpg)

## What changed on the street

The [control](control-colour.jpg) drops both open shutters and both sill brackets on the Imperial bay. In the [rebuild](bays-colour.jpg) the leaves, cleats and brackets stand out at the fort and at the Vicecanons. The far cut still loses the iron, pins and board joints. At Riana the Dres shutter blanks retain their height and projection. The diagonal braces and iron do disappear. At West Forge the turns of cord stay visible on both near posts at the joint. At distance, the binding disappears, the posts flatten and the roof fringe turns into a continuous hem. The near sheets show a lighter strip low on the Dres shutter. It is also present in the control. Inspect the finish and diagonal brace under game lighting.

The [neutral master comparisons](bays-grey.jpg) still show shading gradients across the broad rear faces of the near panels, especially the reed reveals. The rear planes of these exterior modules sit inside the shell. Inspect any exposed back separately before reusing the module. See [prior neutral](control-grey.jpg), [control measurements](control.json) and [new measurements](bays.json). Each row uses one camera across source master, near and distant, with the same illumination. Nine poses per sheet, 320 × 240 pixels per pose. Each [installed pose](installed.json) uses the same local neighbours across both revisions and both cuts. The columns above are old near, new near, old distant and new distant. Differences use uncompressed samples.

| Near to distant depth difference, p95 on common hits | Control mm | Revised mm |
| --- | ---: | ---: |
| Imperial front | 185.40 | 26.27 |
| Imperial across reveal | 446.07 | 33.56 |
| Barracks hinge | 177.05 | 43.34 |
| Barracks street | 98.87 | 39.51 |
| Vicecanons | 209.51 | 24.02 |
| Riana street | 57.73 | 57.74 |
| West Forge with eaves | 195.85 | 195.85 |

Across nine isolated poses the revised master to near silhouette intersection over union is at least 99.47%. The largest p95 depth change is 12.06 mm. The prior Imperial oblique near to distant comparison had 98.68% overlap even with the shutters missing. Use depth and image inspection alongside outlines. In the seven installed cameras the near revision loses and gains zero covered pixels. Both West Forge near images have identical samples. On the close barracks hinge the 99th percentile depth change is 0.25 mm and the maximum is 154.32 mm. At the close Dres hinge those figures are 0.57 and 90.58 mm. Inspect thin highlights in motion.

## Cost and bearing

| Stock | Count | Near per piece, prior → current | Distant per piece, prior → current |
| --- | ---: | ---: | ---: |
| Reed | 345 | 4,194 → 3,666 | 640 → 640 |
| Imperial | 154 | 5,407 → 4,791 | 428 → 572 |
| Dres | 166 | 4,255 → 3,883 | 676 → 676 |

The [comparison](change.json) checks all exterior keys, material batches, transforms, sockets and collision. Across 665 bays the near total fell from 2,985,938 to 2,647,162 triangles. The distant cost rose by 22,176. Near shape instances stay at 5,079. The [shared ironwork](../../../../../../kits/blackwood/joinery.py) uses existing strap and stud operations on request. The game-profile cut retains the original hardware stations. The [area-weighted UV study](density.json) covers each changed material batch and uses the actual diffuse sheet size. The near medians for iron and bronze are 2,044–2,048 texels/m. Cord moves from 3,269 to 3,283. These are geometric densities before filtering.

The reed bay drops 264 cord triangles at each post. Every removed triangle lies within a measured bed in the wicker. The comparison checks the final shaped vertices, allows 3 mm lateral drift from the construction box, and tests another 3 mm all round for intersections with panel triangles. Winding at the centres is 1.00075 and 1.00065. This is a local enclosure test. It does not certify watertight plank joints. Ordered positions and UVs of surviving faces match. Normals change on 96 cord triangles. The shared winding operation keeps its complete return by default.

The 93 roof sections still cost 1,481,329 near triangles including 764,027 in rush. The 72 shoreline banks are separate at 103,328 near triangles. In the wider West Forge view 2,613 near rush faces win at least one of 10,594 rush pixels. The distant equivalents are 206 faces and 14,004 pixels. Keep both sides of the loose fringe visible from below. Test a second cut that preserves the gaps and mates at the corner before any reduction.

## Decoded Skyrim files

[Receipts](meshes.json) · [Exterior](outside.json) · [15 cameras](visibility.json) · [Room sheet](rooms.jpg) · [Depth data](rooms.json) · [Grilles and lock states](grille.md)

| Scope | References | Shape instances | Visual triangles | Collision triangles |
| --- | ---: | ---: | ---: | ---: |
| Exterior near without trial land | 2,040 | 11,335 | 8,990,394 | 131,904 |
| Exterior distant | 2,040 | 9,108 | 1,061,567 | 0 |
| 52 rooms combined, near | 104 | 928 | 3,194,743 | 57,816 |
| 52 rooms combined, distant | 104 | 679 | 476,732 | 0 |

Of 682 files, only three near window meshes, the distant Imperial bay and the near gaol changed. All 74 DDS paths have the previous digests. The integrated gaol repeats the isolated projection sheet and lock results byte for byte. Its two long screens now have open slots on all four tiers. On the [room sheet](rooms.jpg) the stair balusters still show continuous collision in the gaps, and cyan strips persist alongside the hold ribs. Measure these on the decoded meshes before changing any hull. Keep fall protection and test passage independently.

At the Inlet the opaque test still counts 5,167,401 triangles in 4,163 whole shapes winning at least one pixel, down from 5,208,201. Across Drill the same measure went from 520,540 to 511,388. At the Weir the roof sections alone account for 132,877 of 189,315. This method has no runtime LOD, streaming, terrain occlusion, actors or dynamic lights. It cannot establish engine cost.

[Registration](registration.json) · [18 envelopes](envelope.json) · [Room entrances](entrances.json) · [Occupied](occupied.json) · [Locks](locks.json) · [Decoded routes](walk.json) · [Local lines](thorn-walks.json) · [Returns](through.json)

All 36,178,434 envelope probes passed. All 333 stations and 32 lines across 52 cells passed on both decoded streams. Maximum station errors were 99.7 mm on visible geometry and 91.7 mm on collision. Both exterior route reports match the control apart from input hashes. Keep the registered XY survey, separate fort access and provisional vertical fit. Actual heights, service and jail references, projectile checks, paths with live gates and actors, game switches and frame measurements remain open. L1-05 and L1-06 must feed back into this review.

## Reproduction

Keep separate clean game-profile builds and export directories for the control and revision. Use the [previous export procedure](../sse/README.md) through the visibility command. Use absolute paths and the same workshop Python, project readers, Recast and writer. Run bay_master from each prepared root with the new review script available, each time importing the corresponding staged house constructor. Keep the old city.json and both streams together.

~~~sh
python cities/thorn/workshop/construction/bay_change.py "$CONTROL_ATLAS" work/Thorn/atlas "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
python cities/thorn/workshop/construction/bay_density.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$TRIAL/density.json"
python cities/thorn/workshop/access/grille_trial.py "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/grille"
cd work/Thorn
python src/envelope.py
python src/bay_master.py "$TRIAL/masters"
python src/bay_street.py "$CONTROL_ATLAS" "$TRIAL/installed"
~~~

119 tests passed across the Thorn modules, terrain, work register, SSE readback, thatching, joinery, metal stock, street turn, trade bays, high gable and Moth house. The eight readback tests also passed against the new clean export. The checks use assertions. The site plan and the provisional land are unchanged.
