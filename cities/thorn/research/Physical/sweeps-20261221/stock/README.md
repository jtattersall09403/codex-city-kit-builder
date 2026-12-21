# Thorn frozen stock screen

The legacy survey and 52 room atlases contain 342 local definitions and 2,145 placements. There are 290 exact classes including the survey Land mesh. One pair of geometry streams per class is enough for this diagnostic because all placements have unit scale. Ordered material batches, vertices, collision hulls and sockets must agree before two definitions are treated as equivalent. No member of a class earns visual or physical acceptance from another member.

## Replay

Run these commands with Python 3.11 or later and NumPy, from this report folder. Use a fresh output folder. The site argument on this machine was `/workspace/freeze/work/Thorn`.

```sh
OPENBLAS_NUM_THREADS=1 python -B scan.py /path/to/work/Thorn new-scan
python -B check.py /path/to/work/Thorn new-scan
```

The reader requires the installed survey and room streams, review registrations, inventory and stock-count witnesses and the prepared src directory. It neither writes to the site nor runs a generator. The receipt in `scan/inputs.json` hashes the actual streams, metadata and relevant helper sources. There is no Git directory in the frozen tree. The legacy atlas has a gilt-only optional manifest and the driver defaults to the game profile. Neither fact alone proves which switches were used at bake time. This survey predates the replacement interior and district designs.

The two passes agreed on all ordinary mesh, placement, room-index and material counts. The primary scan also matched every witness in Review/stock-count.json, cross-checked the exterior inventory, validated in-range non-overlapping contiguous buffers and compared matching registration entries. The second pass counts shapes directly from layout batches using the 60,000-corner split. It intentionally rejects preconsolidated seams and cuts.

## Counts

| Scope | Placed | Near triangles | Mid triangles | Near shapes | Mid shapes | Hulls | Sockets |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exterior without survey Land | 2,040 | 8,796,364 | 1,177,427 | 11,330 | 9,216 | 10,962 | 2,726 |
| 52 rooms summed separately | 104 | 3,400,030 | 591,636 | 952 | 795 | 12,822 | 1,152 |
| Survey Land only | 1 | 29,786 | 29,786 | 3 | 3 | 675 | 0 |

The 289 distinct active stocks contain 4,459,011 near and 725,393 mid triangles. The shape forecast is 1,903 and 1,609 across that library. Room sums are independent spaces. Hulls are authored records counted once per placement, prior to collision export. Draw and physics costs in the running game remain unknown.

## What to inspect first

* **L1-01 and L1-02, repeated facade bays and rooms.** Four window types named TmReedLight, TmImperialLight, TmDresLight and TmPalaceLight account for 715 placements, 2,883,712 near triangles and 5,629 near shapes, about half the exterior shape forecast. Their mid cuts still retain 4,760 shapes on 454,904 triangles. These are architectural window bays in kits/thornmarsh/house.py. A key ending in Light does not establish a native light. Recheck endgrain breaks, reveals and fit before combining fixed opaque work. Keep moving leaves independent. Compare the most expensive registered interior, Ulvarys at 202,026 near triangles and 1,038 hulls including the door, with the repeated domestic rooms. The atlas has 49 homestead operators and three holds. It does not enumerate every furnishing primitive inside those assemblies.
* **L1-03, material direction and density.** There are 38 logical finishes on 37 substrates. Redcedar borrows cedar. Across placed exterior and room near geometry, rush accounts for 1,854.97 m² of the greater-than-2 ratio screen, oldstone 510.62 and drift 450.09. TmSheaf2Stop and TmSheaf2Run together have about 1,795 m² of flagged near area across their materials. Inspect roof turns, seams and visible arrises before changing charts. Compare with the matching mid geometry. Material and part tables are independent aggregates. They do not prove visibility or exact face attribution.
* **L1-04, game cost.** Mid triangles fall by about 86.6% outside, yet shapes fall by only 18.7%. The 30-camera conservative test gives Market 1,103,938 near triangles over 1,750 shapes and Fort 4,513,531 over 5,503. East intersects every exterior bound. Test packing with the real integration anchor, unmerged comparison, lamp reach, room transfer and actual NIF readback. Never combine collision or gameplay references solely because neighbouring finishes match.
* **L1-05, fields and water.** ThornHurdle has 44 placements and 288,068 near triangles, about 1,055 triangles/m² of drawn surface. The 72 ThornSaltrice meshes use 126,720 near triangles and 36,288 mid triangles. Mid retains only leaf. Neither ricecards nor leafcards occurs in either near material list. Compare native harvestable coverage against the actual planting exclusion plan. This legacy result cannot establish harvest states. ThornQuay falls from 18,859 to 492 triangles per copy and drops patina. Check the landing, gangway, hull clearance and visible wet line with forced mid at the same lens.
* **L1-06, curtain, paving and crossing.** Curtain uses 39 placements, with 540.2 m² over the anisotropy screen across all its materials. Causeway retains all five material groups while dropping from 4,489 to 1,496 triangles. Compare near and mid bearing, mortar turns, the underside, exposed arch ends and pavement across plot joins. No measured UV collapse on this scan warrants skipping a join or a close view.

## Reading the tables

* `stock.tsv` is per definition, prior to multiplying by count. `groups.tsv` and `materials.tsv` are placement weighted. Category names are a triage aid extending stock_count.category. Doors are listed separately from rooms and exteriors in groups. Survey is separate. Material totals omit Land.
* `m2` sums physical triangle area in local metres, including reverse sheets and hidden surfaces. `triPerM2` is mesh density. `eq2kPxM` is 2048 times the square root of total absolute UV area divided by total physical area. This is a normalized comparison. No diagnostic PNG or installed DDS is assumed. Low and high areas fall below 75% or above 125% of nominal linear density from the atlas repeat scale on each triangle. Anisotropic area has a UV Jacobian singular-value ratio above 2. These are investigative screens, not pass thresholds. Custom charts and curved trim can produce intentional differences. No nonfinite corners, zero UV areas, triangles with double XYZ area at or below 1e-12 m² or uncured half-float winding failures were found. The last check uses export.py's V flip and uvpack.pack_uv on writable copies. It is a preflight, not decoded NIF evidence.
* `cameras.tsv` uses review/budget.py stock bounds and 4:3 frustum planes, first with every intersecting stock at near and then with all at forced mid. Bounds span both cuts. This omits occlusion, projected LOD choice, distance culls, fixed cell anchor, lamps, shadows, packing, terrain, actors and draw passes. The mid stream is not world LOD. `docs/performance.md` distinguishes staged LOD4 and LOD8 candidates from these two geometry cuts.
* `summary.json` includes socket-type counts, UV failures and the exact class totals. The gate only reports a legacy inventory. There are no texture files in the frozen materials folder and no DDS or NIF files in the site. Inspection, contact tests, collision readback, in-game transitions, actual compressed map density and world LOD remain open.

## Existing workshop routines

Read `cities/thorn/workshop/site/stock_count.py` for class identity, `review/budget.py` for stock bounds, `targets/skyrim-se/consolidate.py` for shape splitting and `targets/skyrim-se/uvpack.py` for the actual packing operator. The prepared site exposes these under src. For a displayed face, `src/bay_density.py` measures area-weighted density percentiles using real sheets. For finer ownership follow `src/stock_inventory.py`, `stock_pack.py`, `stock_risk.py`, `stock_sight.py`, `stock_focus.py` and `stock_triage.py` after checking registry and room aliases for Thorn. These replay generators and require matching material and coverage inputs. The Thorn `src/mesh_audit.py` and `tools/site_costs.py` take actual export evidence. None of those heavier replays or native audits were run by this screen.
