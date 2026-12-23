# Water tracks and a scored stone soffit

[Generated target](../studies/Soffit.png) · [Earlier model](../stone/) · [Measurements](report.json) · [Transfer checks](../budget/)

| Damp near | Same geometry in grey | Forced mid |
| --- | --- | --- |
| ![Full opening](front-near.jpg) | ![Bearing profile](front-grey.jpg) | ![Full opening at mid](front-mid.jpg) |
| ![Paint and courses](detail-near.jpg) | ![Worked edges](detail-grey.jpg) | ![Paint and courses at mid](detail-mid.jpg) |
| ![Soffit and pads](underside-near.jpg) | ![Central score](underside-grey.jpg) | ![Soffit and pads at mid](underside-mid.jpg) |

The [sheltered view](detail-sheltered.jpg) uses the detail lens and a deposit strength of 0.48. The damp treatment uses 1.42. The [side light](rake-near.jpg) shows the stepped impost and the first cheek beside the opening. These are offline renders of the game cuts.

## Physical changes

The [weathered option](../../../../kits/arnesian/stone.py) fits the earlier span, bed sockets and coloured relief. The lintel stays continuous through the 3.60 m opening assembly. A single profiled underside carries a recessed central score. The milling stops 900 mm from each end, leaving solid beds over both piers. The first mid trial had a 10.35 mm gap at the inner edge of one seat. Matching stations at the stops now keep the cut out of both beds. The earlier near and mid trial meshes still rebuild byte for byte with the original options.

The [stone treatment](../../../../kits/arnesian/surface.py) derives four rain tracks from the open coping joints. Deposits spread across the lower beam and thicken at the base of each pier. Two native 2 m fields encode small cavities, grains and pale crust in the height and colour data. The weathered beds add rain streaks and yellow-green surface growth. Oxide and malachite use the pale field beneath per-vertex pigment. Basalt is the unchanged control and supplies the dark groove floor. This trial palette is isolated. Installation requires separate bindings for the two Tsonac maps before they can coexist with the other cities’ freestone and patina.

## Measurements

| Check | Near | Mid |
| --- | ---: | ---: |
| Triangles | 7,953 | 1,452 |
| SSE shapes | 5 | 5 |
| NIF bytes per finish | 324,991 | 84,250 |
| Decoded corners checked per finish | 23,859 | 4,356 |
| Minimum overlap over the two pads | 4.392 mm | 4.596 mm |
| Maximum overlap over the two pads | 12.489 mm | 11.381 mm |
| Median score depth between lands | 30.617 mm | 29.516 mm |

The source master has 203,118 triangles. Each cut uses 1,798 independent bearing samples and 125 score stations. Each cut and the 17 collision boxes intercepted all 19,908 test rays through the two stacks. The centred 1.80 × 1.60 × 2.33 m prism stayed clear. Side and overhead controls hit the assembly. The SSE readback verified all four NIFs against the source vertex colours and coordinates. The exports used temporary study names.

The grey view shows that the groove survives at mid. The green neck tiles merge into a band there. The sheltered and damp views retain similar mottling across the coping. The close surface still needs more variation in the size and distribution of bare patches in the paint. The score is shallowest towards its ends at mid. Inspect that transition and the visible grain under moving light at the first two mip transitions. The [budget study](../budget/README.md) records compression error, the remaining collision overhang and lighting costs. A fitted wall, door, moving actors and installed lighting remain open.

## Rebuild

From the repository root use a prepared source material directory for the basalt control, a fresh scratch folder for the isolated maps and a separate render directory. Set NIF_WRITER to the absolute v3 executable and include the project providing tools.navmesh in PYTHONPATH for SSE checks. Use Python 3.11 or newer, the workshop geometry and rendering dependencies, and the standard 2048 texture size.

~~~sh
python -B cities/tsonac/workshop/patina/probe.py "$MATERIALS" work/Stone/output --bake work/Stone/recipe
python -B -m unittest discover -s tests -p 'test_arnesian_stone*.py'
~~~

The [probe](probe.py) accepts a prebuilt materials folder in place of the first argument when the bake option is omitted. The preview option skips export and most cameras. Keep preview output separate from the measured study.
