# Skyrim SE mesh, texture and lighting audit

Run the tools against one emitted placement set at a time. Supply the Argonia project's `tools.navmesh.nif` on `PYTHONPATH`. These tools read the v1 and v2 static geometry layout emitted by `targets/skyrim-se/writer.cpp`. Keep NIFs, DDS and placements from the same build for release acceptance.

```sh
export PYTHONPATH=/path/to/argonia
python tools/sse_readback.py work/Gideon --out exterior.json
python tools/sse_readback.py room-export/Shopfloor --data work/Gideon/Data --out shop.json
python tools/sse_readback.py room-export/CouncilSeat --data work/Gideon/Data \
  --lights council-lights.json --shapes shapes.csv --out council.json
python tools/sse_visibility.py work/Gideon work/Gideon/survey/views.json Street West --resolution 1920 1080
python tools/sse_visibility.py room-export/CouncilSeat room-export/CouncilSeat/room.json Petitions Council
SSE_SNAPSHOT=work/Gideon python tests/test_sse_readback.py
```

Each lighting scenario supplies simultaneously enabled lights in the frame of `survey/placements.json`. A record needs a unique `id`, `pos` in game units and positive effective `radius`. Use the winning base and any reference overrides. Include adjacent cells and carry a separate file per state. A missing file reports unmeasured lighting. `--stock` accepts a JSON mapping from exact mesh stem or unscaled stem to class names. Defaults collapse the exporter's scale and soil suffixes. Merged geometry retains only its emitted model identity.

### Dirt strength

Use `SOILING=1` with the normal export command. Set `SOIL_STRENGTH` between 0 and 2. Zero writes clean meshes. The default of 1 preserves existing names and the CSV schema. For an intermediate or strong export the mesh stem carries the preset and a final `__g` followed by 16 hexadecimal digits encoding the binary64 setting. This suffix is reserved. Each nondefault export adds a `soilStrength` column to readback.csv, with zero for skipped clean pieces. Each level in the audit lists explicitly marked painted variants under `soilStrengthOverrides` when present. These values describe the names. The auditor also checks for vertex colour storage. Verify actual colours against matching geometry, recipe and UV order before release.

The same optional setting controls Cycles. It changes diffuse absorption independently of the separate emission and finish controls. Compare the same view and light setup at 0, 1 and 2. Use separate output folders for these comparisons. The web viewer has its own interactive control.

### Interpret the results

* Each placed BSTriShape counts once per model level. Split geometry may have several shapes with a shared shader. Visible draws and additional passes require profiling in Skyrim. The near and distant inventories are separate. `noFile` lists referenced stems without a distant file. World LOD generation is outside this scan.
* Render totals come from index counts, collision from independently decoded Havok geometry. The [stair table](https://github.com/jtattersall09403/skyrim-argonia/blob/main/docs/research/new-art/buildings.md#L385-L402) measures collision. The same document's [2,000–8,000 hut-shell planning range](https://github.com/jtattersall09403/skyrim-argonia/blob/main/docs/research/new-art/buildings.md#L114) applies to one visible hut shell. Other asset classes need their own evidence.
* Full mip memory is the sum of BC1 or BC3 blocks over each unique texture path. Every tail level occupies at least one block. The output also gives bytes if the largest mip were omitted. Geometry bytes count vertex and index payloads. Unique counts deduplicate mesh files. Repeated reference counts expose potential submission cost. Measurements exclude allocator overhead, streaming and runtime object memory. Stock totals share textures and must not be summed.
* Compare light spheres against each placed NIF bound, each shape's oriented vertex box, and individual referenced vertices. Box intersections provide an upper bound on geometric hits. A light reaching a vertex witnesses an intersection. Counts above four are investigation flags by shape. Widely separated points can belong to one shape. Test spot overlap separately with the project's `tools/places/interiors.py`. Shadow settings and engine choices remain open.
* `sse_visibility.py` uses double-sided, opaque triangle rasterization at pixel centres with a 50 mm near plane. It maps survey cameras at 70 game units/m and 36 mm horizontal sensor width. A projected shape has at least one covered sample before depth rejection. A nearest shape owns at least one final pixel. Reported triangle costs include every triangle in each such shape. Tiny details, cutouts, missing terrain, translucent surfaces, camera pose changes and ties affect the estimate. No sampled result justifies removing hidden geometry or establishes engine culling.

### Measured development snapshots

Exterior measurements use the 12:01 NIF and placement snapshot under `/workspace/Gideon`. The room snapshots use `Game92`, with DDS from Gideon's current Data folder. Current browser geometry may be newer. These snapshots support comparisons within each export only.

| Near set | References | Shapes | Render triangles | Collision triangles | Unique geometry MiB | Unique DDS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exterior | 3,556 | 14,281 | 19,240,026 | 109,884 | 238.41 | 528.00 |
| CouncilSeat | 319 | 1,664 | 3,920,393 | 5,820 | 14.15 | 184.00 |
| Shopfloor | 2 | 65 | 966,929 | 1,284 | 29.32 | 240.00 |
| Home25 | 3 | 75 | 1,151,304 | 4,164 | 34.35 | 192.00 |

The exterior far files cover 3,352 references with 10,815 shapes, 1,124,676 triangles and 512 MiB of full-chain textures. Eight Ivy and Creeper stems lack far files. Reusing large texture paths limits potential memory savings from geometry-only LOD.

| Camera | Projected shapes at 1080p | Nearest at 1080p | Nearest at 540p | Whole-shape tris projected / nearest at 1080p |
| --- | ---: | ---: | ---: | ---: |
| Street | 8,837 | 683 | 647 | 9,883,483 / 925,869 |
| West | 13,510 | 4,998 | 4,378 | 18,176,806 / 11,436,294 |
| Petitions | 849 | 229 | 224 | 2,000,010 / 603,219 |
| Council | 676 | 230 | 223 | 1,559,201 / 535,199 |
| Sales | 48 | 35 | 35 | 695,576 / 435,576 |
| Stair | 49 | 35 | 35 | 774,928 / 494,928 |

For a stress scenario only, use the 256-unit torch radius documented in `project/.claude/skills/place-light/SKILL.md` lines 51–54. Place one point at each of the 47 exterior WallLamp amber bounds centres. In CouncilSeat place a point at each of its 24 preview point positions, excluding 98 preview area lights. No production LIGH records were available. Counts above four came to 42 sphere, 21 oriented box and 11 vertex witnesses in the exterior. CouncilSeat had 83, 17 and 13 respectively. Ten of the CouncilSeat vertex cases belong to CouncilSoffit and three to the central shell.

### Practical next checks

1. Start with heavily repeated small stock. WallLamp costs 17,050 triangles and three shapes per copy, or 801,350 triangles across 47. CouncilSoffit costs 480 shapes for 96 copies. Compare baked relief only on proven low-silhouette detail using close, grazing and distant views. Evaluate overhead of additional maps and preserve metal, paint and end-grain response.
2. Consolidate fixed shapes only where lights, visibility and texture state agree. Recheck projected costs, broad lighting bounds and repeated vs unique bytes. Keep doors, moving parts and room boundaries independent. The nine Saxhleel assemblies each carry 105,000 triangles. Audit the visible shell component before comparing with hut-shell guidance.
3. Compare actual room bounds and portals in the Creation Kit at stairs, screens and adjoining rooms. The repeatedly hidden CouncilWallW and CouncilSoffit shapes identify candidate sightline boundaries. Verify shadows and light selection in game while walking the paths in both directions. No FPS result follows from offline geometry alone.

### Smithy hardware and floor fixture

The [near readback](../cities/gideon/research/Physical/L1-10/export.json) covers the local room and separate load door after the floor, iron and bronze reductions. The earlier [isolated cut](../cities/gideon/research/Physical/L1-10/scan.json) used 65,720 render triangles. This cut uses 60,350. Both have 22 shapes, 492 collision triangles and 36 distinct DDS paths with 240 MiB of complete mip chains. The reference room has no permanent game lighting assignment yet. The file paths in the receipts identify the measured development snapshots.

At 1920 × 1080 the Shop camera saw all 18 fixed shapes, covering 57,670 whole-shape triangles. The load door was behind the camera. A stress test treated all nine preview lamp and window positions as active spheres at three hypothetical radii. The count of shapes with vertex contact from over four sources was 13 at 1.75 m, 15 at 2.50 m and 21 at 3.50 m. No conversion of preview watts to engine radii was assumed. The next assembly test should separate daylight and night states, bake static fill where appropriate and split long shapes if measurement justifies it. Recheck with actual game lights and inspect from both sides of room transitions.
