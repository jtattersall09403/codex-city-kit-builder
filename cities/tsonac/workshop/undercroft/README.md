# Two layers below the council chamber

[Excavation](../../concepts/studies/10-Masons-Cut.png) · [Close study](../studies/Undercroft.png) · [Construction](../../../../kits/arnesian/buried_ribs.py) · [Trial measurements](report.json)

| Near | Grey | Forced mid |
|---|---|---|
| ![Dark niche and pale rib](near.jpg) | ![Matched diagnostic geometry](grey.jpg) | ![Same lens, lower detail](mid.jpg) |

The basalt niche is a closed pocket. The ivory rib frames a walkable passage. These offline views put both pieces side by side at full scale for comparison. In the [programme](../../authority/programme.json), promise p19 places both beneath the newer Argonian fabric. The Masons’ Cut shows the pale passage **beyond** the opening, with the niche on the near left. The stone objective at Tselan belongs to a separate place.

## What changed

- The first recessed figure ran into the shelf. A tapered almond now stands above two shelf stones. A 236 × 236 mm patch on the left stone avoids the central joint. At 625 points per cut the patch stands 725.04–726.77 mm above the foot. Its socket marks a nominal datum. Refit the actual item at its measured contact height.
- The first crown stopped 13 mm short of its nominal 3.698 m apex. Keeping the apex mitre intact and shortening the worked edge at each joint brings the maximum height within 0.4 mm on both cuts. [View from below](crown.jpg).
- A smooth mid arch erased the radial joints. The revised sweep retains a recessed line across each stone boundary. On the pale rib the 12 measured recesses span 5.31–10.12 mm near and 7.91–9.53 mm mid. The pair of shaft rolls stand 53.57–56.69 mm proud up close and 44.52–47.29 mm at mid. [Shoulder](shoulder.jpg) · [High rear](rear.jpg).

The stock reuses the [Dres lancet](../../../../kits/thornmarsh/dres_bay.py) station equation with vertical jambs and a shared mitre. The [recessed arch bed](../../../../kits/thornmarsh/graincourt.py) informs the continuous backing behind the individual wedges. The pier cores and shelf use shared bearing stock. Each fixture adds three local losses. The near and mid meshes retain the same sockets and oriented boxes. Front faces point towards local −Y.

## Geometry and limits

| Piece | Master triangles | Near / mid triangles | Shapes per cut | Near / mid NIF bytes | Boxes / collision triangles |
|---|---:|---:|---:|---:|---:|
| Velothi recess | 215,984 | 5,200 / 1,486 | 2 | 257,447 / 87,820 | 6 / 72 |
| Ayleid rib | 131,420 | 7,638 / 1,664 | 1 | 346,749 / 93,482 | 14 / 168 |

The 2.30 m niche passes 18,605 backing rays at each cut. The 3.10 m rib passes 12,774 pier rays and 12,006 along its haunches per cut. A 1.80 × 1.63 × 2.334 m through prism clears the 2.20 m opening. A 305 mm side shift and a 739 mm lift both intersect the near mesh, mid mesh, collision stock and reopened Havok triangles. An illustrative run of one niche and four ribs would submit six shapes and 35,752 near or 8,142 mid triangles before culling. The two diagnostics use the temporary Gideon export namespace.

Two builds reproduced all six JPEGs byte for byte. The area-weighted median density of the reopened material batches lies between 1,024.14 and 1,024.91 texels per metre. The largest measured collision corner error was 0.0001052 mm.

Open questions include the lighter and cleaner stone compared with the study, shaft faceting at mid, the full-scale distance switch, and the plain hidden back that requires a wall host. The study shows shorter, bulkier piers relative to the opening. The physical test retains the stated clear width. Verify actual arch bearing under the upper works, the breach, torch positions, traversal, collision, compressed maps and run time in the installed space. These tests carry no grade.

## Repeat

From the repository root use the prepared Thorn materials. The optional SSE test needs an absolute NIF_WRITER path to the v3 executable and the Argonia checkout on PYTHONPATH for tools.navmesh. It checks decoded positions, normal and UV errors, vertex colours, material slots and collision corners. The report includes the camera, map, geometry, generator and image fingerprints.

~~~sh
python -B -m unittest discover -s tests -p test_arnesian_undercroft.py
python -B cities/tsonac/workshop/undercroft/trial.py "$MATERIALS" --out work/TsonacVault/repeat
~~~
