# Tsonac study intake

The panorama establishes the inlet climb and the prominence of the sleeping Hist and Xanmeer. The sheet records the four observers. Each full compass study and street painting has its own entry and scope in [references.json](references.json). [Visual sources](../../concepts/References.md) describes the two reference boards and the uses of local, Velothi and Ayleid details. Only the new generated paintings supply image observations.

## Repeat the checks

From the repository root, with complete original PNGs, Python, Pillow, NumPy, Shapely and SciPy installed, run the following. The reference archive command needs an unused destination. On a second pass, verify the existing archive or use a fresh directory.

```sh
python -B tools/reference.py --input cities/tsonac/workshop/intake/references.json --output work/Tsonac/reference
python -B tools/reference.py --verify work/Tsonac/reference
python -B cities/tsonac/workshop/intake/tests/test_tsonac_intake.py
python -B tools/city.py --site cities/tsonac --out work/Tsonac plan
(cd work/Tsonac && python -B src/work.py --item L1-01 && python -B src/work.py --audit-archive)
(cd work/Tsonac && CITY_SITE=../../cities/tsonac python -B src/tsonac_intake.py plan --fit)
```

The tests check original bytes and dimensions, compare each labelled quadrant against the exact crop used to generate its full view, and exercise incorrect headings, mirrored water, a moved door and changed holdouts. The reference tool separately extracts the art within each quadrant, trimming the labels and dividing the 19 sources and four panels into 276 cells.

The site driver checks the survey against the proposed allocation and writes `work/Tsonac/Review/intake.json`. The last command prints optional fitted poses. It leaves the authored poses alone. The driver currently supports the plan survey. Later assembly, rendering, interiors and release require the physical and modular reviews and a production driver.

## Camera experiment · 21 December 2026

XYZ are metres east, north and above sea. The Hist base is (0, 0, 10). In [plan.json](../../plan.json) the Xanmeer point is the centre of the summit, Door is its entrance, Mud is the rootworm landing, and Market, Forge and Minders use their respective thresholds. Crane indicates the base. Other control points represent the Hist base, two road arches and quay.

Observations are hand estimates in native pixels from the top left. The hypothetical cameras use horizontal 36 mm sensor width and preserve the observer's compass axis. Use each study's aspect ratio or centre-crop to it at equal horizontal resolution. Street poses await clearance and sightline tests. The perspective fit changes distance, lateral offset, eye and target height, and focal length with a soft L1 loss at 40 px. The crane and forge take no part in that fit. The RMS values below measure deviations of projected points from the paintings.

| Observer | Width × height | Fit RMS (px) | Crane and forge RMS (px) |
|---|---|---:|---:|
| Discovery | 1672 × 941 | 98.3 | 154.9 |
| North | 1536 × 1024 | 125.2 | 266.7 |
| East | 1536 × 1024 | 111.4 | 144.8 |
| South | 1536 × 1024 | 284.3 | 228.3 |
| West | 1536 × 1024 | 146.7 | 266.9 |

The quay passes the four water-side checks. The south painting puts the apparent West Way arch to the right of the Hist, opposite the projected position. Check the arch identification and the skyline when testing massing. Discovery puts the crane within 35 px, but the apparent forge differs by 216.3 px. Check the forge and teaching hall independently on the walking route. Several fitted lenses reach the 75 mm limit. The observations support a composition trial only. Terrain registration, geometry, occlusion and route checks remain separate.

## L1-01 · Mason’s Lane observations

Study 06 uses 1672 × 941 pixels. The grid edges are x = 0, 418, 836, 1254, 1672 and y = 0, 313, 627, 941. The mason at x ≈ 730 spans y ≈ 400–620 including the crest. An assumed 1.83 m span gives about 8.3 mm per pixel at that depth only. Compare the actual player capsule, body and tool sweep before fixing a course height. Use matching lenses for grey, material and forced-mid samples.

| Cell | Inspect in the painting | Check in the physical sample |
|---|---|---|
| A1 | Stepped relief above left shop | Projecting lip, carved shadow and vine contact |
| B1 | Red curved band on green follows corner, x ≈ 542–800 | Full return, pigment registration, dry upper bearing |
| C1 | Woven shutters at x ≈ 856–1110 above lane | Recess depth, screen thickness and jamb clearance |
| D1 | Laundry line and water pouring off coping | Post support and spout outlet clear of fascia |
| A2 | Open counter beside thick jamb | Shop sill and reach at standing height |
| B2 | Hide rack beside recessed shop door | Hanger contact, socket and tool clearance |
| C2 | Deep soffit at bridge and forge posts | Bearing width and distinct underside finish |
| D2 | Hanging bowl and forge opening | Chain fixing, smoke staining and heat separation |
| A3 | Worn lip on raised mason’s work terrace | Preserved load surface and legible broken edge |
| B3 | Steps beside drain below work terrace | Nosing, channel fall and corner turn |
| C3 | Wet irregular setts beneath crossing | Joint scale and wet response across repeats |
| D3 | Recessed threshold beside pot and carved pier | Sill return, hinge space and usable approach |

These are inspection targets. Report measured dimensions, contact failures and visual comparisons for actual built parts before assigning a review score.
