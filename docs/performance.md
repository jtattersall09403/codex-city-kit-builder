# Pack a city the Skyrim way

Every Skyrim SE export of a city is packed, checked and read back by default. The modular survey stays the editable source. The exported game data holds fewer, larger static meshes that draw exactly what the modular pieces drew. A city needs no configuration for this. A recorded policy file tunes it, and an explicit flag keeps the modular export for editing.

## When it runs

| Step | Command | What the packing stage does |
| --- | --- | --- |
| Review of any built city | `python tools/city.py review` (`review/review.sh` runs `src/pack.py --check`) | Plans the groups, counts every offline economy below, writes `Review/pack.json`, `Review/pack-views.csv` and `Review/lamps.json` and fails on a gate. No mesh is written. About 61 s and 1.5 GB on Gideon, most of it the object LOD plan. |
| New independent site | `python tools/city.py new-site` | Runs the same `pack.py --check` on the new site with the kit defaults, or with the site's own `plans/pack.json`. Cameras are the registered views, else two eye-height views at every door. |
| Gideon transfer | `python tools/city.py transfer` (`targets/skyrim-se/transfer.sh`); `--site cities/NAME` packs under `Data/meshes/Argonia/<Name>` at that place's anchor | After the modular export: plan, write the packed site, export it, read both exports back, compare them, then hand only the packed meshes and placements to the project build and `publish.py`. The object LOD candidates are written beside `Data` as `LOD`. The registered project draft is packed again in its own frame by `targets/skyrim-argonia/project.sh`, which stages `ProjectDraft/LOD` and `ProjectDraft/Review/lamps.json`. |
| New-site game export | `targets/skyrim-se/site_export.py` | Packs the exterior after the modular emission at the export origin and reads both back before keeping anything. Doors, signs, lamps, sockets, reservations and interiors keep their addresses. Writes the object LOD tier of the packed models as `LOD/meshes/Argonia/Gideon/<model>_lod_0.nif` and `_lod_1.nif` under the site's own mesh prefix, reads each back and lists them in `LOD/lod.json` and `transfer.json` (`objectLod`). No setting is needed. |
| Opt out | `python tools/city.py transfer --modular`, `PACK=0` for the shell scripts, `site_export.py --modular` | One mesh per piece, unchanged from before, for editing or diagnosis. |

Packing depends on final placements, so it runs on the build that will ship. On Gideon that is the integrated build after every lane has merged and the city has been rebuilt and reviewed. Nobody needs to remember it: the review gate and the transfer both run it. Record the budget once after an accepted rebuild (see Policy). Never pack the editable survey in place.

## What it does

`targets/skyrim-se/pack.py` holds the logic and `DEFAULT` holds the kit policy. It reuses `consolidate.py` for grouping and writing and `packcheck.py` for readback.

1. **Group.** Nearby fixed pieces in the same section and the same 4,096-unit exterior cell join one mesh. Pairs sharing materials and repeated arrangements are preferred. A repeated arrangement stores one NIF for every copy. `limit` is the weighted extra stored triangles accepted per saved near shape. `span` is the widest group in metres. `member`, `dense` and `total` cap a candidate piece, its triangles per shape and a whole group.
2. **Keep independent stock apart.** Doors, the hatch, strongboxes, lamps and light carriers, signs, banners, marks, motif carriers, climbing plants, water, land, the Watch registration and anything listed in `separate` are never merged.
3. **Repair.** A group is split again when it makes a camera materially worse than modular, or when it puts a merged shape within reach of more lamps than `lights.limit`. A camera is worse when its shapes or triangles rise by more than the larger of the fraction and the count in `view`, unless the camera still ends below the `view.floor` quantile of all modular cameras. A cheap view has that room by definition. Splitting picks the groups that add most to each failing camera and repeats until nothing fails.
4. **Propose lamp radii and shadows.** Every lamp starts at the planning reach `lights.radius`. Where a near shape is reached by more than `lights.limit` lamps, the farther lamps are shortened to stop just short of it, never below `lights.floor`. Shadow casting is then proposed for the widest lamps first, while no lamp position is reached by more than `lights.shadows` casters. Repair and the light gate use the proposed radii.
   A large unmerged part still reached by more than `lights.limit` lamps is cut along lamp reach. Its near triangles are reordered into the cells of a grid over its own extent and each cell becomes one shape (`consolidate.cut_order`). The smallest grid in `lights.cut` that brings every cell within the limit at the floor radius is taken, else the one with the fewest lamps on a cell. The radii are then proposed again on the cut shapes. A cut moves no corner and adds no triangle. It never crosses the part's own 60,000-corner shapes, and triangles meeting at a welded vertex whose tangent frames differ stay in one cell, so each written tangent is the one the whole part had. Only parts with one entry per material are cut. `"lights": {"cut": []}` keeps every part whole. The proposals go to `Review/lamps.json` (row of the modular layout, piece, section, position in survey-frame game units, `radiusUnits`, `shadow`). They are proposals for the downstream light records. No game record is written.
5. **Plan object LOD.** Every static whose bounds diagonal, at its placed scale, reaches `lod.smallUnits` gets a coarse massing for each level in `lod.levels`. Smaller statics get no object LOD, as in Skyrim. The massing is a k-DOP, the intersection of the half-spaces that bound the piece's distant geometry along the six axes and its own largest face directions. It keeps the bounds, wall planes and roof pitches, fills openings and drops joinery, dressing and the base face. A piece that the convex massing would overfill in an axis view by more than 40 percent (a curved lane, a stair, an L plan) is split in half along its longest extent, up to the split depth, and each half is massed alone. Each LOD block takes the finest `lod.massing` option of [extra face directions, split depth] that keeps it within `lod.blockTriangles`. A kind used in several blocks takes the coarsest of their options, because one model serves every reference. A merged model is massed member by member in its own frame, so its bounds stay inside the source's. Totals are counted by placement position in 4x4 (LOD4) and 8x8 (LOD8) cell blocks.
6. **Gate.** The stage fails if any placement is lost or duplicated, if an independent kind or a door is merged, if a group crosses a cell or section, if any camera is still worse, if packing adds shapes over the light limit, if a cut puts more lamps on a shape, if placed near or distant triangles change, if an object LOD block exceeds its budget even at the coarsest option, or if a recorded budget metric is exceeded by more than `tolerance`.
7. **Write and read back.** The packed site is exported with the same writer. `packcheck.py` decodes both exports and compares every grouped corner position, half-float UV, normal, tangent and bitangent, texture binding, collision box corner and layer, every socket, cell and section. Unmerged meshes must match byte for byte. A cut mesh must hold the same triangles, compared as sorted sets of exact position, UV and normal, with the same boxes and layers, and every tangent within 0.08. Placed triangles, shapes, collision boxes and sockets must agree with the plan. Any difference stops the transfer before the project build, and nothing is adopted.
8. **Stage object LOD.** For every exported model that holds a static over `lod.smallUnits`, the stage writes `LOD/meshes/<mesh path>/<mesh>_lod_0.nif` (LOD4) and `_lod_1.nif` (LOD8) with the writer's `--lod` mode and reads each back. Each file must have a BSFadeNode root with only BSTriShape, BSLightingShaderProperty and BSShaderTextureSet blocks, shader flags 0x80400300 and 0x8001, no collision, the planned triangle count, UVs inside 0..1 and bounds inside the source model's. `LOD/lod.json` lists every model, its members and triangles. `--adopt` moves `LOD` into the staging root.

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
| `lights` | socket `light`, radius 512 units, floor 256 units, limit 4, shadows 4, cut [2, 3, 4] | Lamp sockets, the planning reach and shortest proposed radius, lamps per near shape, shadow casters reaching one lamp, grids tried when cutting a crowded part |
| `lod` | levels [4, 8], blockTriangles [9,327, 14,263], smallUnits 512, massing options per level | Skyrim's 90th percentile LOD4 and LOD8 object blocks, the size below which nothing gets object LOD, and [extra face directions, split depth] options from finest to coarsest |
| `near` | pieceTriangles 8,000 | Heaviest four-metre piece in the guide's planning range. Heavier stock is listed, not failed |
| `budget`, `tolerance` | {}, 0.05 | Recorded metrics and the allowed rise |

Record a budget after an accepted rebuild with `python src/pack.py --check --record` from `work/Gideon` and copy the printed block into `cities/gideon/pack.json`. Later reviews then fail on a rise of references, near or distant shapes and triangles, 95th percentile camera shapes or triangles, collision boxes, texture pairs per cell, LOD4 or LOD8 object block triangles or shapes over the light limit with the proposed radii.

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

## Object LOD

Skyrim draws the loaded cells (5x5 by default) with full models. Beyond them the game reads only object LOD blocks (`.bto`) that a generator merges from each base's `<model>_lod_0.nif` (LOD4) and `_lod_1.nif` (LOD8), and their textures into an atlas (`docs/design/lod.md:30-53` in the downstream checkout). The generator never decimates, so the block budget has to be met by the models themselves. The kit's tiers are used as follows.

| Tier | File | Used by | Not used by |
| --- | --- | --- | --- |
| Near | `Data/meshes/.../<mesh>.nif` | The game in loaded cells, review renders at LEVEL 0 | |
| Distant (mid tier) | `Data/meshes/.../<mesh>_lod_0.nif` | The web explorer and review renders beyond the NEAR cut, the 5x5 planning model in `pack.py`, readback and `publish.py` | The LOD generator. It is far too dense for a block and includes small kinds |
| Object LOD candidates | `LOD/meshes/.../<mesh>_lod_0.nif`, `_lod_1.nif` | The downstream LOD generator run only | The game at runtime, which reads only the generated blocks |

Budget, from `docs/design/lod.md:35-40`: what our models add to one block is capped at the 90th percentile of Skyrim's own object LOD, 9,327 triangles a LOD4 block and 14,263 a LOD8 block. No LOD16 budget is defined there, so no `_lod_2` is staged and the generator should give the city nothing at LOD16 and LOD32 beyond terrain.

Textures: each massing face names the substrate texture of the material with most area facing the same way near its plane (`textures\Argonia\Gideon\<substrate>.dds`) and carries UVs inside 0..1, one texture square per face at the face's own aspect. Nothing tiles, so the generator can place every texture in its atlas. The staged files do not include smaller LOD textures. The generator downsamples what it atlases.

### Downstream steps

1. Take `ProjectDraft/LOD/meshes` from the transfer and keep it out of the mod's `Data`. Read `ProjectDraft/LOD/lod.json` for the model list and per-level triangles.
2. For the LOD generator run only, lay `LOD/meshes` over the mod's `meshes`. It replaces the mid-tier `_lod_0.nif` of every listed model and adds `_lod_1.nif`. Hide the remaining mid-tier `*_lod_0.nif` under `meshes\Argonia\Gideon` from the generator, or every small kind gets object LOD from its mid tier.
3. List the Gideon models as statics with LOD models of their own (`lod_models.json` in `tools/newworld/world/lodplan.py`), so `lodplan` neither derives another LOD model nor adds a `Full` rule for them. DynDOLOD then finds `_lod_0` and `_lod_1` by name. Where a mesh rule is wanted, use LOD4 `Level0` and LOD8 `Level1` with `FarLOD`, and None beyond.
4. Run TexGen, DynDOLOD and LODGen as the downstream `world-lod` skill describes, then read the city's blocks back with `lodplan coverage`. Every listed model should be drawn from its own `_lod_N` file. The densest city blocks should hold no more than the staged worst blocks below, plus whatever else downstream places there.
5. Walk out of the loaded cells along the northern road and the south approach and compare the city's outline with the near city at the LOD switch.

### Gideon measurements

Integration build of 2026-12-18 (after the lane merge), `pack.py --check`.

| Level | Budget | Worst block before (mid tier) | Worst block staged | Blocks | Options used, kinds |
| --- | ---: | ---: | ---: | --- | --- |
| LOD4 | 9,327 | 536,332 | 8,616 | 239, 7,190, 8,405, 8,616, 8,213, 243 | [16, 4] 86, [12, 3] 35, [8, 3] 90, [4, 3] 38 |
| LOD8 | 14,263 | not counted | 11,663 | 11,663, 10,908, 243 | [12, 3] 9, [4, 3] 132, [2, 3] 108 |

716 placements in 249 kinds reach 512 units. A staging trial wrote and read back 321 models (40 of them merged) and 642 files, 4.5 MiB, in 2 s after the 61 s plan. The heaviest LOD4 model has 277 triangles. 222 small kinds keep only their mid tier.

Same-camera clay renders of the mid tier and the LOD4 massing (`/home/user/lanes/_show/perf/L3-27-LOD-*-mid-vs-massing.jpg`, red mid-tier roofline, blue massing roofline, measured against a terrain-only render): `SkylineSouth`, eye 290 m south at 22 m height, roofline median 3 px, 90th percentile 19 px, 70 percent of columns within 5 px, built-area IoU 0.71. `South`, 285 m aerial, median 4 px, 90th 24 px, IoU 0.68. `FarWatch`, Giovesse and South Watch from 340 m east, median 2 px, 90th 10 px, 87 percent within 5 px. The curtain wall, towers, keep, arena drum, roof ridges and both satellites keep their outline and height. Arcades, gates, crenels and ruin gaps fill in, as in Skyrim's own LOD. Closer than the loaded cells the massing is not meant to be seen.

## Lamps

Gideon, 62 lamp sockets, `pack.py --check` on the integration build.

| | Uniform 512 units | Proposed radii, uncut | Proposed radii, cut, modular | Proposed radii, cut, packed |
| --- | ---: | ---: | ---: | ---: |
| Near shapes reached by more than 4 lamps | 227 | 31 | 0 | 0 |
| Most lamps on one shape over the limit | 13 | 8 | 0 | 0 |
| Lamps at the 256-unit floor | | 18 | 0 | 0 |

Without cuts 43 lamps are shortened, 18 of them to the floor, and 31 shapes stay over: 20 street-surface shapes of `LaneW1S2`, `LaneW2S1`, `LaneW3S1`, `LaneW3N0`, `LaneW2N0` and `LaneW2N1`, 4 district-pavement shapes of three yards and 7 shapes of the `Arena` drum. The lamps stand on that pavement, so no radius fixes them. With cuts, 10 pieces are cut: every part named above on a 2 by 2 grid, and the `YardW1S2` patina on 4 by 4. Those 31 shapes become 136, a cost of 105 near shapes (3.4 each) against 17,561 modular and 13,434 packed. 35 lamps are shortened and none reaches the floor. Placed triangles, cameras (0 worse) and the object LOD blocks are unchanged.

Readback, on a trial site of the 10 cut pieces and all 62 lamps exported with the writer: 2,358,456 cut corners hold the same triangles with exact positions, UVs and normals as the modular meshes. The largest tangent component change is 0.0157 (a half-float step), with no corner over 0.04. Without the tangent rule the writer's per-shape tangent averaging moved Arena and lane corners by up to 0.44. All 62 lamps can cast shadows with no lamp reached by more than four casters. That is a proximity proxy. The game test decides how many shadowed lights a busy view can hold.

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
| Lights touching a shape | Applied by default: per-lamp radius proposals, cuts of crowded ground parts along lamp reach, split, gate on increase and on the recorded count | `pack.py` `lights`, `consolidate.cut_order`, `Review/lamps.json` | Four shadow casters at once and about two non-shadow lights a mesh (`docs/research/new-art/interiors.md:55-56`). Gideon: 62 lamps. Shapes over four lamps fall from 227 at a uniform 512 units (most 13) to 31 with the proposals and to 0 with the cuts, at a cost of 105 near shapes. The radii are proposals until downstream light records exist |
| Shadow-casting lights crowding one spot | Proposed (`shadow` per lamp) and reported | `pack.py` `lights.shadowCasters`, `lights.crowded` | With the proposed radii no lamp is reached by more than four lamps (26 before). Shadow flags are a proximity proxy. The game test decides |
| Texture pairs per cell | Reported and budgeted | `pack.py` `texturePairs` | At most 42 substrate pairs in one Gideon cell, 34 cells. Distant-only pairs (`umber`) are listed per cell |
| Object LOD candidates and block density | Applied by default in `transfer` and `site_export.py`: planned, gated per block, written and read back. The generator run belongs downstream | `objectlod.py`, `pack.py` `lod`, `LOD/` | `docs/design/lod.md:29-53`. Worst LOD4 block 8,616 of 9,327 (the mid tier would put 536,332 there), worst LOD8 block 11,663 of 14,263. 716 placements over 512 units get massing. The 222 small kinds are excluded |
| Distant mid tier | Kept for the explorer, renders and planning | `export.py` `_lod_0` | Not for the LOD generator (see Object LOD) |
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

## Fittings carried by an arch or landing

The optional `lights.roles` map selects the exact socket role by stock name. A null entry identifies a non-emitting marker such as a sill. Unlisted pieces keep the existing name and socket rules. Supply the names used in this atlas. Keep each selected host in `separate` so its independent placement survives the merge. Unknown stock and missing roles on placed emitters stop planning. The same selector supplies positions and the rows in the proposal report.

For example, in a sample with an arch carrying hanging lamps, a landing with fire bowls and an aperture named WindowLight, use the following overrides.

```json
{"separate":["Arch","Landing"],"lights":{"roles":{"Arch":"light","Landing":"brazier","WindowLight":null}}}
```

Count each installed fitting individually. Check transformed positions, including scaled and rotated hosts. Reconcile the saved packed references with the original sockets, read back the actual shapes and test light intersections with neighbouring fixtures on. Keep the unmodified planner as a control. The supplied roles only assign proposed light sources. The game project owns actual light records and runtime tests.

Compare the decoded near and mid shapes at the same proposed radii. Where the mid mesh combines several lit patches, try `"midCut":[2,3,4]` inside `lights`. The planner tries the smallest listed grid that clears every affected instance of a material, then checks the packed groups. Any remaining mid overload fails this opt-in check. An empty list preserves the original policy. Record extra shapes and bytes, compare triangle corners, tangents, collision and sockets, and check standalone site exports even with zero merges. Report sphere, box and vertex overlaps separately. Keep any conservative warnings for an in-game test of shadows and light switching at both distances.
