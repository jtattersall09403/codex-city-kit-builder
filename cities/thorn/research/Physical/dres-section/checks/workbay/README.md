# WestRim workbay · 21 December 2026

The [checker](../../../../../workshop/export/dres_workbay_check.py) decodes the room and load door before and after the fitting. Their native files remain byte-identical. The separate ledger counter adds one static mesh and two supports, with a provisional standing probe. These are offline measurements of an isolated room. The trial has no assigned user or new activation.

## A mismatch across the wall

The independent exterior bake matches the game profile band byte for byte. The [room readback](readback.json) registers each exterior panel to the entry and tests 945 rays per bay. The two south and two west windows each contain amber behind the bars. The three north and two east bays have zero amber hits. The light sockets face inward 254 mm inside the wall at 1.73 m height and coincide with the four preview lights. This verifies preview alignment only.

[Matched rays](apertures.json) reveal a difference that counts alone miss. Each exterior has two fixed cedar shutters, eight across four windows. The exterior shows three uprights and two rails over quarry panels. The room shows five uprights and one rail over amber. Both sides have an oak bar at the light axis. Across the four windows the first visible pane masks differ on **9,048 of 27,192 near rays and 9,134 mid rays**. The exterior here uses game profile source geometry and the interior uses decoded NIFs. Resolve the opposing patterns and offsets before relying on through-light. Check the revised masks and runtime lighting separately.

## Physical fit

The [support replay](supports.json) verifies all four transformed ledger sockets. The counter sits at (4.04, −1.60, 0.011412) m with its writing top at 1.001412 m and its standing probe west at x = 3.186 m. The 330 foot rays per stream find 9.015–12.826 mm embed near, 10.031–12.802 mm mid and 0.588 mm collision. All 561 working-area probes are within 0.0001 mm of the specified top and find at least 2.084 m free above. The blind shelf is adjacent. None of 507 vertical shelf rays also cross the counter. A separate triangle distance test finds 123.359 mm to nearby nonfloor geometry near, 121.035 mm mid and 126.650 mm collision.

All eight rib ends meet their caps with 17.71–21.48 mm overlap near, 17.02–25.64 mm mid and 44 mm collision. Buried near top faces remain unavailable for direct measurement. No sampled transverse rays escape beyond 15 mm of the expected edge across 32,700 near, 32,009 mid and 32,028 collision probes. All 88 corbel columns under the four ledges show continuous profiles across 10,648 rays per stream. The replay identifies the new dreslime group under the earlier helper's plaster lookup after validating the NIF receipts. Geometry and group order stay intact.

The [route protocol](../README.md) runs on game profile source and decoded near, mid and collision meshes. All six reach all four stations and the extra counter probe, including the return to the entry and the centre-to-counter line. The checks run both with the fixture alone and with the chest and bed reserves occupied. The minimum sampled occupied centre headroom is 2.7245 m visually and 2.736 m in collision. No tested side or roof exceeds the shell by more than one micrometre.

| Reference | Near triangles | Forced mid triangles | Collision triangles | Shapes per cut |
|---|---:|---:|---:|---:|
| Room | 26,201 | 9,456 | 2,556 | 13 |
| Leaf | 2,536 | 876 | 12 | 4 |
| Counter | 2,406 | 700 | 264 | 7 |
| Total | 31,143 | 11,032 | 2,832 | 24 |

Near carries collision. These counts exclude the exterior. The temporary exports use the diagnostic writer's legacy resource paths. Game transitions, live texture loading, native lights and shadows, interactive references, ownership, pathfinding and world LOD remain open.

## Replay

Work from the prepared work/Thorn folder. Set PYTHONPATH for dependencies and the Skyrim-Argonia checkout, RECAST for the pinned source, and NIF_WRITER for the pinned writer. Use the game profile WestRim trial root as ROOT, its separate counter trial output as RECESS and a fresh directory as OUT. The two supplementary scripts repeat the native export and compare receipts before sampling.

```sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
tools=../../cities/thorn/research/Physical/dres-section/checks/workbay
shell="$ROOT/rooms/HomeThorn_Canal25"
fitted="$RECESS/HomeThorn_Canal25"
python -B ../../cities/thorn/workshop/export/dres_workbay_check.py \
  --shell "$shell" --fitted "$fitted" --walls "$ROOT/band" \
  --writer "$NIF_WRITER" --out "$OUT/readback.json"
python -B "$tools/windows.py" --fitted "$fitted" --walls "$ROOT/band" \
  --proof "$OUT/readback.json" --writer "$NIF_WRITER" --out "$OUT/apertures.json"
python -B "$tools/supports.py" --fitted "$fitted" --proof "$OUT/readback.json" \
  --writer "$NIF_WRITER" --out "$OUT/supports.json"
```
