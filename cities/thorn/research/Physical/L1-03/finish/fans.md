## Rush ends, fort wall heads and hold planking

[Inspection sheet](fans.jpg) · [Survey and ray replay](fans.json) · 21 December 2026

From the staged game site run `python src/fan_trial.py Review/Fans --previous /path/to/previous/atlas`. The optional control is the packed exterior at 4db727d. The survey reads the opaque kit. The four tests in tests/test_thorn_fans.py include a one-sided sheet, an exact reverse, a recessed substitute and the actual game-packed west forge eave.

At WestForge the heel and loose ends had reverse triangles. The cut face between them could expose its back on a twisted bundle. Starting 1.55 m above the threshold plane at local (−6.8, −6.8), two oblique rays lost 60.95 and 54.94 mm of depth under back-face culling. The unculled points were inside the same rush face, with minimum barycentric weights of 0.0190 and 0.0196. Repeating the calculation in double precision confirmed both. The returned eave option now uses the workshop sheet operation on that strip. Both sides reuse the same diagonal and UVs. Only Thorn opts into this option. Both replayed distances now agree to double precision at 4.200120 and 4.208258 m.

The audit traces every partial pair and unbalanced edge reported on this stock by edge_audit. Each incident triangle gets nine targets along the shared edge, from 10% through 90%, up to 2 mm in toward its third vertex. An initial hit within 1 mm of the target counts as exposed. A reverse first hit is repeated against front faces alone. The report counts total ray trials, including coincident probes of paired faces. It uses one assembled host per exterior piece with eight exterior eyes at each of two heights. Indoor checks use each room's arrival and camera positions.

| Assembly | Edges | Exposed | Rays | Visible probes |
| --- | ---: | ---: | ---: | ---: |
| TmSheaf2Stop | 240 | 222 | 103,680 | 10,808 |
| TmSheaf2Run | 208 | 192 | 89,856 | 9,626 |
| TmSheaf3Stop | 239 | 220 | 103,248 | 8,481 |
| TmSheaf3Run | 208 | 186 | 89,856 | 8,036 |
| All unbalanced edges | 490 | 0 | 52,002 | 0 |
| All tested | 1,385 | 820 | 438,642 | 36,951 |

No directed trial lost coverage or moved more than 1 mm after culling. The 16 textured cameras cover 1,354,752 samples with zero such losses or shifts. Partial pairs rose from 672 to 895 as the new reverse faces meet the backs of single skins. The change adds 360 near triangles to each of 62 stop placements and 312 to each of 31 runs. This is 31,992 instanced triangles before culling. Distant geometry retains the previous cut. The exterior layout measured here is `cf82defae448d1219e5c3fb59386486b66d690a8fcc7f3af810c88bd7851a570`. The [survey](fans.json) records its exact packed streams.

The four reed variants are the two depth cuts at ResinShop and WestForge. Their differently sized stops and central fields retain the turned bottom course. In the matched distant views the fine torn splints merge into a band. The fifth row looks up along the repaired side from the original diagnostic eye. At the fort the loft edge and joist ends cover the plaster head over the quartermaster's window. The 1,147.45 mm edge was hidden from all six room eyes. The two holds show continuous plank runs behind separate ribs. Their endgrain junctions and the short distant oak and driftwood warnings all lay behind the first visible skin from the tested eyes.

The directed checks are local. They do not establish that every other triangle is closed, or cover arbitrary player positions, moving shutters or runtime rasterisation. Each sheet row holds the camera fixed across near, neutral near and distant. The two textured cuts were independently replayed with back-face culling.
