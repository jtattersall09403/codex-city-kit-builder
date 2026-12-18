# Pack a city the Skyrim way

Every Skyrim SE export of a city is packed, checked and read back by default. The modular survey stays the editable source. The exported game data holds fewer, larger static meshes that draw exactly what the modular pieces drew. A city needs no configuration for this. A recorded policy file tunes it, and an explicit flag keeps the modular export for editing.

## When it runs

| Step | Command | What the packing stage does |
| --- | --- | --- |
| Review of any built city | `python tools/city.py review` (`review/review.sh` runs `src/pack.py --check`) | Plans the groups, counts every offline economy below, writes `Review/pack.json` and `Review/pack-views.csv` and fails on a gate. No mesh is written. About 20 s and 1.3 GB on Gideon. |
| New independent site | `python tools/city.py new-site` | Runs the same `pack.py --check` on the new site with the kit defaults, or with the site's own `plans/pack.json`. Cameras are the registered views, else two eye-height views at every door. |
| Gideon transfer | `python tools/city.py transfer` (`targets/skyrim-se/transfer.sh`) | After the modular export: plan, write the packed site, export it, read both exports back, compare them, then hand only the packed meshes and placements to the project build and `publish.py`. The registered project draft is packed again in its own frame by `targets/skyrim-argonia/project.sh`. |
| New-site game export | `targets/skyrim-se/site_export.py` | Packs the exterior after the modular emission at the export origin and reads both back before keeping anything. Doors, signs, lamps, sockets, reservations and interiors keep their addresses. |
| Opt out | `python tools/city.py transfer --modular`, `PACK=0` for the shell scripts, `site_export.py --modular` | One mesh per piece, unchanged from before, for editing or diagnosis. |

Packing depends on final placements, so it runs on the build that will ship. On Gideon that is the integrated build after every lane has merged and the city has been rebuilt and reviewed. Nobody needs to remember it: the review gate and the transfer both run it. Record the budget once after an accepted rebuild (see Policy). Never pack the editable survey in place.

## What it does

`targets/skyrim-se/pack.py` holds the logic and `DEFAULT` holds the kit policy. It reuses `consolidate.py` for grouping and writing and `packcheck.py` for readback.

1. **Group.** Nearby fixed pieces in the same section and the same 4,096-unit exterior cell join one mesh. Pairs sharing materials and repeated arrangements are preferred. A repeated arrangement stores one NIF for every copy. `limit` is the weighted extra stored triangles accepted per saved near shape. `span` is the widest group in metres. `member`, `dense` and `total` cap a candidate piece, its triangles per shape and a whole group.
2. **Keep independent stock apart.** Doors, the hatch, strongboxes, lamps and light carriers, signs, banners, marks, motif carriers, climbing plants, water, land, the Watch registration and anything listed in `separate` are never merged.
3. **Repair.** A group is split again when it makes a camera materially worse than modular, or when it puts a merged shape within reach of more lamps than `lights.limit`. A camera is worse when its shapes or triangles rise by more than the larger of the fraction and the count in `view`, unless the camera still ends below the `view.floor` quantile of all modular cameras. A cheap view has that room by definition. Splitting picks the groups that add most to each failing camera and repeats until nothing fails.
4. **Gate.** The stage fails if any placement is lost or duplicated, if an independent kind or a door is merged, if a group crosses a cell or section, if any camera is still worse, if packing adds shapes over the light limit, if placed near or distant triangles change, or if a recorded budget metric is exceeded by more than `tolerance`.
5. **Write and read back.** The packed site is exported with the same writer. `packcheck.py` decodes both exports and compares every grouped corner position, half-float UV, normal, tangent and bitangent, texture binding, collision box corner and layer, every socket, cell and section. Unmerged meshes must match byte for byte. Placed triangles, shapes, collision boxes and sockets must agree with the plan. Any difference stops the transfer before the project build, and nothing is adopted.

A merged mesh welds vertices only within each member and breaks shapes at 60,000 corners only between members (`consolidate.chunks`). Each member therefore keeps exactly the vertices and tangent frames of its own mesh.

## Policy

The kit defaults suit a city with no file. `cities/<city>/pack.json` (staged as `plans/pack.json`) overrides single keys. Unknown keys fail.

| Key | Default | Meaning |
| --- | --- | --- |
| `limit` | 2000 | Weighted extra stored triangles per saved near shape |
| `span` | 10 | Widest group, metres |
| `member`, `dense`, `total` | 40,000, 6,000, 150,000 | Largest candidate piece, triangles per shape, triangles per group |
| `separate` | [] | Further kinds to keep independent |
| `view` | shapes [0.05, 10], triangles [0.10, 20,000], floor 0.5 | Allowed rise per camera as [fraction, count], and the modular quantile below which a view has room |
| `lights` | socket `light`, radius 512 units, limit 4, shadows 4 | Lamp sockets, planning reach and the per-shape limit |
| `distant` | blockTriangles 9,327, smallUnits 512 | Skyrim's 90th percentile LOD4 block and the size below which nothing gets object LOD |
| `near` | pieceTriangles 8,000 | Heaviest four-metre piece in the guide's planning range. Heavier stock is listed, not failed |
| `budget`, `tolerance` | {}, 0.05 | Recorded metrics and the allowed rise |

Record a budget after an accepted rebuild with `python src/pack.py --check --record` from `work/Gideon` and copy the printed block into `cities/gideon/pack.json`. Later reviews then fail on a rise of references, near or distant shapes and triangles, 95th percentile camera shapes or triangles, collision boxes, texture pairs per cell, LOD4 block triangles or shapes over the light limit.

## Gideon measurements

Lane build of 2026-12-18, anchor (-242,503.7, -450.6) game units, 5,601 registered cameras. Planning trials ran `pack.plan` and `pack.measure` on the same atlas with the current camera rule. Every trial held placed triangles exactly.

| Policy (limit/span, caps) | References | Near shapes | Distant shapes | 95th camera shapes | Extra stored triangles | Groups split | Largest bound growth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Modular | 3,732 | 17,561 | 13,214 | 10,591 | 0 | | |
| 800/10, old caps | 3,168 | 16,361 | 12,043 | 9,798 | 289,969 | 12 | 8.3 |
| 800/10, mid caps | 2,913 | 14,788 | 10,718 | 8,728 | 1,897,773 | 13 | 11.5 |
| 1200/10, mid caps | 2,754 | 14,181 | 10,276 | 8,407 | 2,433,198 | 16 | 11.5 |
| **2000/10, mid caps** | **2,559** | **13,447** | **9,709** | **7,989** | **3,549,352** | **24** | **12.6** |
| 3000/10, mid caps | 2,476 | 13,389 | 9,614 | 7,968 | 4,591,664 | 49 | 12.6 |
| 2000/6, mid caps | 2,673 | 14,040 | 10,104 | 8,324 | 3,158,708 | 21 | 11.5 |
| 2000/16, mid caps | 2,541 | 13,318 | 9,624 | 7,897 | 3,515,563 | 26 | 22.1 |
| 2000/10, wide caps | 2,571 | 13,434 | 9,720 | 7,944 | 5,271,671 | 55 | 12.6 |

Old caps are 7,000 / 1,300 / 75,000 for `member` / `dense` / `total`, mid 40,000 / 6,000 / 150,000 and wide 300,000 / 30,000 / 600,000. The old caps left most of Gideon's heavy wall and roof stock out of every group, which is why the earlier 300 and 800 trials saved little here. 2000/10 with mid caps is the knee: 3000 saves 58 more near shapes for another million stored triangles, a 16 m span almost doubles the worst culling-bound growth for 129 shapes, and wide caps store 1.7 million more triangles for 13 shapes.

The full transfer stage at that policy, read back from the written NIFs:

| Export | References | Near shapes | Distant shapes | Near NIF MiB | Distant NIF MiB | Collision boxes | Sockets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Modular | 3,732 | 17,561 | 13,214 | 585.3 | 25.2 | 10,318 | 3,545 |
| Packed | 2,559 | 13,485 | 9,709 | 661.7 | 30.9 | 10,318 | 3,545 |

The read-back near shapes are 38 more than the plan's 13,447 because member-preserving shape breaks cost an extra shape in a few heavy merged parts. Placed triangles are 59,895,492 near and 1,314,868 distant in both. 619 groups hold 1,792 placements, 220 meshes are shared by 399 repeated placements and the largest group has 25 members.

| Across 5,601 cameras | Median shapes | 95th shapes | Median triangles | 95th triangles |
| --- | ---: | ---: | ---: | ---: |
| Modular | 1,078 | 10,591 | 4,458,191 | 29,622,053 |
| Packed | 942 | 8,010 | 4,614,097 | 29,943,816 |

4,666 cameras draw fewer shapes and 408 more. None rises past the rule. The largest rises are cheap views below the median, for example `Tenement-16-BootPin-1-Block` from 162 to 205 shapes and `Cloister-1-Pent-1-Edge` from 273 to 314. Triangles rise in most views by a few percent because a group is drawn whole once any member is in view.

Readback of 46,119,195 grouped corners: position within 0.00018 units, collision corners within 0.00006 units, UVs identical, normals within 0.0093 per component, sockets within 3e-14. Tangents and bitangents are within 0.04 except 10 corners, all at the same apex of the `Pinnacle3` ivory stock in five placements, at up to 0.060. The writer averages tangents at each vertex, and where several faces meet at a tip the sum nearly cancels, so rounding of the rotated position is amplified. The gate counts those corners and fails past 0.08.

Same-camera clay renders of the modular and packed atlas (`Street`, `StreetTenement25`, NEAR 45 m) are compared pixel by pixel in the L3-27 evidence.

Run times on the shared host: `pack.py --check` 20 s, 1.3 GB peak. The full packed stage (plan, write 1.6 GB of packed atlas, export 1,542 packed NIF files and read both exports back) 210 s, 1.6 GB peak, about 2.3 GB of scratch disk on top of the modular export.

## Inventory of engine-side economies

Sources are in the downstream checkout at revision 2ad3c04e and are cited by file and line. Engine behaviour not in those notes is left as a question for the game test.

| Economy | Status | Where | Evidence |
| --- | --- | --- | --- |
| Merge fixed pieces into fewer shapes and references | Applied by default | `pack.py`, `consolidate.py`, transfer and site export | Skyrim is bound by single-thread draw calls in cities (`docs/research/skyrim/skyrim-tooling.md:168-169`) |
| One NIF for a repeated arrangement | Applied by default | `consolidate.signature` | 220 shared meshes for 619 groups on Gideon |
| Shapes split by material, 60,000 corners a shape, 65,535 vertex cap | Applied by default | `export.py`, `writer.cpp`, `consolidate.chunks` | Writer limit, checked on readback |
| Camera regression check against modular | Applied by default | `pack.py` repair and gate | 5,601 cameras, none worse |
| Culling-bound growth from wide merges | Applied by default, bounded by `span` and reported | `pack.py` `bounds` | Median growth 1.8, worst 12.6 times the largest member |
| Groups never cross a cell or section | Applied by default | `pack.py` gate, `consolidate.run`, `packcheck.verify` | References belong to one exterior cell (`skyrim-tooling.md:203`) |
| Lights touching a shape | Applied by default: report, split, gate on increase | `pack.py` `lights` | Four shadow casters at once and about two non-shadow lights a mesh (`docs/research/new-art/interiors.md:55-56`). Gideon: 62 lamp sockets, 227 shapes within 512 units of more than four lamps both modular and packed, at most 13. The radius is a planning reach until downstream light records exist |
| Shadow-casting lights crowding one spot | Reported | `pack.py` `lights.crowded` | 26 lamps have more than four lamps within reach. Shadow selection needs the game |
| Texture pairs per cell | Reported and budgeted | `pack.py` `texturePairs` | At most 42 substrate pairs in one Gideon cell, 34 cells. Distant-only pairs (`umber`) are listed per cell |
| Distant `_lod_0` meshes and object LOD block density | Reported and budgeted. LOD generation belongs downstream | `pack.py` `distant` | `docs/design/lod.md:29-36`. The densest Gideon LOD4 block holds 536,332 distant triangles against Skyrim's 90th percentile of 9,327. No large piece lacks a distant mesh. 222 small kinds under 512 units have one, which object LOD would skip |
| Heavy near stock | Reported | `pack.py` `nearStock` | 224 kinds exceed 8,000 triangles and hold 89 percent of placed near triangles. `Belvedere` is 262,600 triangles in 14 placements |
| Collision weight | Applied by the kit (oriented boxes only), reported and budgeted | `export.py`, `pack.py` `collision` | 10,318 boxes, no triangle collision. Box, list and MOPP options (`docs/research/new-art/skyrim-asset-pipeline.md:32-36`) |
| Alpha-tested foliage | Reported (`cutoutTriangles`) | `pack.py` | Cards are two-sided and alpha tested (`docs/research/new-art/vegetation-and-vessels-by-hand.md:20-22,80`). The default Gideon export has none. The leaf-card build is a separate transfer |
| Vertex colour soil instead of unique textures | Tool exists, manual | `export.py` soil presets | `docs/research/new-art/buildings.md:108`. Merged meshes cannot carry member soil fields, so a soiled export stays modular |
| Precombines and previs | Not applicable | | The Skyrim engine has none (`skyrim-tooling.md:70`) |
| Occlusion planes and boxes | Not automated | | No sound derivation exists here. Gideon's curtain wall has gates, wall walks and towers, and the hill platform is open to the streets, so a plane derived from either would hide visible geometry. `buildings.md:275-277` only notes that open shelters lack it. Belongs downstream with a game test |
| Interior room bounds and portals | Belongs downstream | | Room markers and portals are records. Bounds must cover the whole visible area and extend under the floor, and small simple spaces need none (`interiors.md:49-54`, `buildings.md:232`). The room build's door and gallery openings are the measured inputs |
| Interiors as separate cells | Applied by the room build | `site_export.py`, `atlas/rooms` | Each room has its own origin and load doors. Open shelters trade a cell for object count (`buildings.md:275-277`) |
| Persistence | Belongs downstream | | References are persistent only if referenced (`skyrim-tooling.md:203`). Project IDs stay unset here |
| Frame time, memory, stalls | Belongs downstream | | Claimed only from a tested runtime (see Acceptance in game) |

## Diagnose a failure

Read `Review/pack.json`. `fails` names each gate. `cameras.worst` lists the largest rises and `Review/pack-views.csv` has every camera. To test a stricter rule, copy the policy, change `view` and run `python src/pack.py --check --policy copy.json`. A readback failure names the metric, the largest difference, the packed row and its original rows. Inspect those pieces in the modular survey. Fix the generator, not the threshold. Use `--modular` only to keep editing while a fault is open.

## Acceptance in game

Stage the packed export. Rebuild navigation and world LOD. Walk the temple entry, streets, stairs and docks with a follower. Check doors, lighting, collision, seams and cell transitions in both directions. Repeat a fixed route under the same hardware, save, weather, vegetation and shader settings for packed and modular. Record CPU and GPU frame times, high-percentile stalls and peak memory during travel and combat.

See the Creation Kit guides to [statics](https://ck.uesp.net/wiki/Static) and [visibility and optimization](https://ck.uesp.net/wiki/Bethesda_Tutorial_Optimization).
