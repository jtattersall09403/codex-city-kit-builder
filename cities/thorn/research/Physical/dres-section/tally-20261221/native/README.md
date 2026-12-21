# Fitted tally mat · 21 December 2026

Run from the prepared Thorn site with KIT_PROFILE=game, PYTHONPATH for dependencies and Skyrim-Argonia, RECAST for its pinned source and NIF_WRITER for the pinned SSE writer. Set ROOT to the matched trial with rooms, band and stock folders, HERE to the directory containing tally.py and OUT to an empty result directory.

```sh
base=../../cities/thorn
fitted="$ROOT/stock/HomeThorn_Canal25"
python -B "$base/workshop/export/dres_workbay_check.py" \
  --shell "$ROOT/rooms/HomeThorn_Canal25" --fitted "$fitted" \
  --walls "$ROOT/band" --writer "$NIF_WRITER" --out "$OUT/readback.json"
python -B "$base/research/Physical/dres-section/checks/workbay/supports.py" \
  --fitted "$fitted" --writer "$NIF_WRITER" --proof "$OUT/readback.json" \
  --out "$OUT/supports.json"
python -B "$HERE/tally.py" --walls "$ROOT/band" --fitted "$fitted" \
  --writer "$NIF_WRITER" --proof "$OUT/readback.json" --out "$OUT/tally.json"
```

Both supplements repeat the room NIF export and compare all three references to the receipt before sampling. The four exterior panels are instances from the game profile source band. The room uses native readback. The test measures amber versus other first-hit materials at 6,798 corresponding points per window. The distance to a bar edge uses the nearest nominal upright or rail boundary. This verifies neither transparency nor game illumination.

The mounting tests use a local elevation centred at the return, with X north and Y measured west from the east party line. Each flange gets 192 axial rays from behind the wall. The mid cut retains the rear face. On the near cut the first hit can be in front of the wall because a buried cap was removed. A separate radial sweep samples 48 columns through 29 depth planes at 0.5 mm pitch. It compares every hit to the actual displaced ochre face and establishes minimum witnessed overlap without inferring a hidden surface.

The same issue affects the three hide loops. Positive radial gaps can reach the surviving outer skin where inner faces were removed. The second test casts actual hide edges against the shaft and requires direct bronze intersections on both sides of each loop, at least 20 mm from its centre. A positive first-hit gap alone cannot establish a loose strap. The hanging shares the wall’s render mesh and has no independent collision or activation. Clearance to jambs, arch, shelf and rib uses closest triangle features after checking axis separation.

The room, independent door and fixed ledger trial remain offline. Recast claims cover the household chest and bed proxies and an extra unassigned standing probe. They establish no actor ownership, activation, lighting, native pathing or game transition.

## Readings

Four windows each have five uprights and one rail on both sides. Eight fixed exterior shutters remain. Of 27,192 rays, 456 near and 386 mid differ between amber and oak, all within 2.5 mm of a nominal bar edge. The previous pattern differed on 9,048 and 9,134 rays. Five solid bays remain opaque.

Both flange perimeters cross the actual wall surface on all 96 columns per cut. The radial test witnesses at least 7.968 mm inward and 5.704 mm outward. The near centre loop has only 12 spanning outer triangles above the rod. The three loops show 27, 34 and 32 edge crossings near and 20, 28 and 28 mid. The textile clears the wall by at least 33.328 mm across 4,539 rays per cut.

| Nearest distance in mm | Near | Mid |
|---|---:|---:|
| Arch to rib | 71.655 | 71.629 |
| Hanging to arch | 169.490 | 166.402 |
| Hanging to sill | 278.123 | 278.304 |
| Hanging to closest jamb | 134.191 | 134.301 |
| Ledger to nonfloor geometry | 123.471 | 121.183 |

The ledger has 126.650 mm collision clearance from nonfloor geometry. No foot lifts across 330 samples per stream. All 561 top probes find at least 2.084 m overhead. Six source and native streams pass the fixture-only and occupied routes with at least 2.7245 m sampled visual headroom and 2.736 m collision headroom. All 88 ledge columns are supported, with no transverse rib escapes beyond 15 mm.

The three fitted references total 33,190 near and 11,964 forced mid triangles, 26 shapes per cut and 2,820 collision triangles. These counts exclude the exterior. The room and leaf NIFs remain byte-identical after fitting the counter.
