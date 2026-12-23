# Split-rush blind · 21 December 2026

| Near | Geometry | Forced mid |
|---|---|---|
| ![Rush face](near.jpg) | ![Woven ridges](grey.jpg) | ![Same pose at mid](mid.jpg) |

[Fixing and pin](seat.jpg) · [Roll and pull](end.jpg) · [Room side](reverse.jpg) · [Measured trial](report.json)

The left shop in [Masons’ Lane](../../concepts/studies/06-Masons-Lane.png) has woven covers above the bench. The [programme](../../authority/) calls for privacy screens at Quay House and behind several counters. This fixed sample tests the suspension, reed grain and projection into the lane. A stair or bed still needs its own sightline and passage checks.

## Construction

The [blind](../../../../kits/arnesian/screens.py) hangs from a cedar pole on two curved knees. Bearing centres are 1.622 m apart. The wall sockets sit on the outward face of each jamb at 218 mm below the head axis. Pin heads and twin lashings hold the knees and rail. A bound double skin, developed with the shared fibre stock, carries rush grain across the opening. Five cords catch the lower roll. The two inner loads have second wraps. A short knotted pull hangs on the right.

For the matched camera the 1.40 m mat drops 985 mm between axes. The roll centre projects 236 mm. The greatest packed projection, including bindings, is 332.12 mm. There are 53 split-reed pitches. The near texture density on the mat and roll has an area-weighted median of 1,406 texels/m. Mid uses the same substrate and keeps all five lines. An early cut lost the two edge bindings and centre thread. The revised cut retains those lines and changes the wrapping stations to keep them above the cylinder.

## Measured scope

| Part | Triangles | Shapes | NIF bytes | Twelve placements, triangles |
|---|---:|---:|---:|---:|
| Source master | 72,264 | — | — | — |
| Near | 5,206 | 5 | 236,827 | 62,472 |
| Mid | 940 | 5 | 52,440 | 11,280 |
| Collision | 60 | 5 boxes | Included in near | 720 |

The temporary SSE export uses the workshop writer’s Gideon namespace. The decoder checks all 15,618 near corners and 2,820 mid corners for position and vertex colour, then checks the layer-1 collision corners. Maximum half-UV phase error was 0.00048 tile. The stone test surround adds 412 near and 108 mid triangles in the offline images. Its cost is excluded from the blind.

- At both cuts, two 5 × 5 grids per knee measured 47.50–52.74 mm of stone engagement and 2.49–7.43 mm of rail bedding. Recessing the support by 65 mm fails the test.
- 91,160 rays per cut hit the mat, roll or head from both sides, excluding the cords. The sample covers a central 1.384 m strip. The edges of the opening and the view beneath the roll remain open.
- A 1.5 × 0.9 × 2.2 m inspection volume starting 360 mm from the wall cleared both meshes and collision. Moving it 100 mm towards the wall hit 546 near, 148 mid and 10 collision triangles.
- All six cameras returned zero reverse-facing first hits. The tests also cover 850 × 640 and 1,850 × 1,900 mm variants rotated through a quarter turn and two wear settings.

The lower roll still has less relief than the front mat. The material shows dark horizontal streaks and muted gold compared with the study. The five material groups would produce 60 shapes across twelve placements before culling. Check the distant loss of individual picks, knee lashings, inner wraps, end spiral and tassel strands at the actual switch. Installation, moving highlights, DDS response, native collision and privacy tests remain open.

## Rebuild

From the repository root use the prepared material folder with its index. Set NIF_WRITER to the v3 writer and put the Argonia project supplying tools.navmesh on PYTHONPATH for SSE checks. The trial stores the image hashes, input hashes and poses with the measurements.

~~~sh
python -B -m unittest discover -s tests -p test_arnesian_screens.py
python -B cities/tsonac/workshop/screens/trial.py "$MATERIALS" --out work/TsonacScreens/repeat
~~~
