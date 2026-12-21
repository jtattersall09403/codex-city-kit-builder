# Viewer transition · west tower, grain crossing and fort issue

21 December 2026 · L1-04 · [Rendered comparison](switch.jpg) · [Camera and measurement receipt](switch.json)

The workshop's unstreamed viewer changes ordinary pieces when the eye passes 43 m from their bounding sphere. The driver uses the combined near and far spheres in viewer/web/main.js on the actual local stock at unit scale. At the boundary it holds the camera still and renders both cuts. Each panel is a 240 × 180 centre crop of a 1,920 pixel wide view with a 28 mm lens and a 36 mm sensor. The low eye is 1.65 m above the local origin. High eyes at 34 m and 14 m expose the roof and deck. These are isolated pieces with source maps and workshop light. The game uses a separate object LOD path. Actual load distances, shader response and neighbouring occlusion remain open.

The first three columns show near, original far and three times their absolute difference. For both tower cameras the fourth column shows the repaired far cut. Elsewhere it records the material mask, white in common, red on near only and blue on far only. Measurements use raw frame values before JPEG encoding. Count common first hits on the named materials, then average absolute channel errors over those pixels.

| Target | Common samples | Original mean absolute error | Repaired error |
| --- | ---: | ---: | ---: |
| Belvedere roof from below | 5,388 | 20.85 | 16.49 |
| Belvedere roof from above | 16,864 | 19.67 | 13.76 |
| Causeway tread and kerb from below the skyline | 2,249 | 10.31 | — |
| Causeway tread and kerb from above | 9,101 | 12.53 | — |
| MothArms jamb bronze | 30 | 7.02 | — |

The distant tower changed to orange along both rising caps. Thorn's wrapper now retains fired caps and smoked sheathing at game distance. From the street the mean RGB change drops from (+7.75, −0.27, −8.68) to (+0.23, +0.57, +0.70). From above the repaired roof is still darker by (6.96, 3.55, 2.15) levels. The finial, hip and projecting eave remain visible. Individual raised rows disappear. Keep that loss under review alongside the cost of a lapped alternative. Both distant towers use the same 7,174 triangles per instance. The tests compare the entire near stream, oriented distant XYZ triangles, hulls and sockets against the unchanged Blackwood recipe.

On the grain crossing, isolated blocks and bright patina patches merge into a dark strip. The high view still shows both drain openings. Check continuous road colour through adjacent switches during L1-06. At the issue jamb the bronze boss retains all 30 far samples. Eight near-only samples include the four outlying pin heads. Keep the door's marking legibility and switch timing open for actual game views.

Run `python tests/test_thorn_switch.py` at the repository root and `python src/switch_trial.py Review/Switch` in a prepared game-profile site. This receipt used the packed 2046c03 control. The driver regenerates the two tower cuts from the shared and Thorn constructors, checking the corresponding distant control or repair against the supplied atlas. The other subjects come directly from that atlas.
