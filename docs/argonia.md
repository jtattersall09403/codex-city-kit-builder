# Staging Gideon for skyrim-argonia

The [record of the first draft](gideon-first-draft.md) gives the exact revision, commands, expected counts and open defects of the current draft.

These instructions prepare an **unaccepted draft** outside the mod. Use the [queryable survey](survey.md) to identify hosts, intended services and outstanding decisions before staging. A mod maintainer must still merge records, validate in the Creation Kit and test in Skyrim SE. No ESP is emitted.

## Inputs

Use the [build guide](../README.md) through review. Provide a separate skyrim-argonia checkout at work/project. A symbolic link to your existing checkout also works. The survey was researched against commit 178468086b13c6e84183ccf4e208deb22f32463d. Record your actual revision and inspect anchor changes. The project supplies the NIF reader, place database, service kinds, ground palette and units.

~~~sh
git clone https://github.com/jtattersall09403/skyrim-argonia.git work/project
git -C work/project rev-parse HEAD
python tools/city.py transfer
~~~

The transfer runs local NIF generation and then an independent site build at the project coordinates. Route, readback and ground failures should block publication. The authoring survey and registered variant may differ in terrain, roads, anchors and placed geometry. Do not translate their records a second time. Do not combine their meshes. Check work/Gideon/Review/transfer.json before using output. If validation fails, repair the underlying source and rebuild. Earlier draft directories may remain present.

`python tools/city.py --site cities/NAME transfer` stages another city under its namespace: the site's plan.json `namespace`, else the folder name (Gideon gives gideon). transfer.sh, project.sh, pack.py, stage.py and publish.py take it as `SITE_NAMESPACE` or `--namespace` for the downstream place anchor, reservation IDs, the mesh folder Data/meshes/Argonia/<Namespace> and the registration entry. Textures stay in the shared Argonia/Gideon library. The downstream place database must hold that place id before a transfer.

## Read the registered variant

Use **work/Gideon/ProjectDraft**. Read registration.json and integration.json. Compare world X and Y, water, the Gideon anchor and the two satellite anchors with the place database. The project uses 70 units per metre, 4096 units per exterior cell, and 128-unit LAND samples.

### Check the satellite anchors

In the default build, [registration](../targets/skyrim-argonia/register.py) adds **(+21, +45.38) metres** to the Giovesse design point (104, 34). The resulting centre is (125, 79.38) relative to Gideon. [Staging](../targets/skyrim-argonia/stage.py) preserves that position in the project variant. In `registration.json`, compare `built_world` with `project`. The reported `correction_m` is the difference to the project pin. Giovesse deliberately uses zero `applied_m` at this step. Applying the difference would move the castle away from its authored approach. Check the separate South Watch registration against `imperial-ruin-m25-m85`.

Follow the single northern road from the gate across the saddle to the hamlet, then climb the castle stair. The survey names the adjoining portions `Castle Road` and `Giovesse`. Keep their shared endpoint, the common, the supports and the terrain together. Check the downstream road network for an obsolete parallel trace before merging.

### Match each staged file to its purpose

| File | Use |
| --- | --- |
| Data | Matched mesh and texture subtree: near NIFs and the distant mid tier (`_lod_0`), which serves the explorer and review renders, not the LOD generator |
| LOD | Object LOD candidates: `meshes/Argonia/Gideon/<mesh>_lod_0.nif` (LOD4) and `_lod_1.nif` (LOD8) for every model over 512 units, and `lod.json`. Present only when the transfer found a NIF writer (`NIF_WRITER`, else the compiled nifly writer); otherwise `Review/pack.json` records the skip |
| registration.json | The staging transform per site: Gideon anchor, `built_world`, `project`, `correction_m` and `applied_m` for Giovesse and South Watch |
| integration.json | Draft status, counts of references, reservations and bases, units, water level and cell size |
| placements.json | The packed placement rows in project metres, the source of `refs` |
| district.json, walks.json, spaces.json, blocks.json, arena.json, groups.json, fleet.json | Survey data of the registered variant: roads and hosts, walking lines, named open spaces, house blocks, the arena, packed groups and the moored fleet. A site without one of these omits it |
| bases.json | Proposed base records, bounds and signatures |
| refs/cy*.jsonl | Placed references partitioned by cell row |
| interactions.json | Independent DOOR slots for entries, gallery doors, hatches and same-cell swing leaves |
| reservations.json | Proposed FURN and CONT object and actor poses, bounds and cells in game units. The embedded survey retains the original data in metres. |
| LAND.npz | Optional height suggestion in project units, row zero north. Blend using the weight array. Do not replace existing terrain wholesale. See the [measured terrain difference](terrain-delta.md). |
| ground-intent.json and ground-check.json | Symbolic LTEX selection and paint arithmetic, before game resolution |
| Review | Project-coordinate local collision, navigation and asset evidence. `lamps.json` proposes a radius and shadow flag for every lamp |

## Resolve doors and reserved objects

The physical exterior export stages STAT and DOOR candidates. `StoneSeat` and `Strongbox` are planning proxies. They are omitted from the game meshes and references. The west arena smith and cloth bays keep their fixed frames with clear working space. A reservation ID identifies that space. It allocates no actual furniture, container, idle or NPC.

1. Match each slot and role to the same survey revision. Reconcile changes to numbering within a section before reusing assignments. The generated names, reference keys and `ArgoniaOwn.esp` labels are provisional. Allocate real IDs through the downstream pipeline.
2. Choose the actual Skyrim object. Compare its transformed collision, pivot and use markers with `objectCorners`, `actorCorners`, `position`, `actor` and both yaws. The staged world coordinates already include the origin, scale and yaw conversion. A standing envelope of 32 game units in radius and 128 in height is only an initial movement check. Test approach, the complete animation, exit and passing traffic, including a follower.
3. Keep the actual object independent of the architecture. Bind ownership, locks, persistence, sounds and activation in game. For storage, deliberately assign `project_ref_id`, `space_id`, inventory and any `stock_container` relationship. Preserve [service and sign policy](services.md).
4. Pair each load door or hatch with its approved interior destination. Check facing, thresholds, safe arrival and return in both cells. Gallery doors have their own exterior access role. A `swing` row is a same-cell, non-load leaf (the two arena back passage wicket gates): it carries its hinge, hand, a 90° swing arc and the open pose as default; author its door record, open/close animation and navmesh door link downstream, and keep it open in the draft navigation. Rebuild navmesh and distant assets after placement and terrain integration.

### Match a room

Develop interiors alongside exterior review once their host's dimensions and entry are stable. Compare `survey/interiors.json`, the [trial shell](../README.md#check-an-interior-against-its-entrance) and the registered exterior pose. Room coordinates belong to a separate local cell. An optional `roomset.py --export` draft still requires linking and validation downstream. Recheck every connection when a host changes.

At `West arena yard/entry.1`, keep the underground Ruction Ring separate from the public arena and the Giovesse dungeon. The west door opens onto a street-level landing. Test the full 29-riser descent, overhead seating clearance, both gallery routes and the climb back out. The gallery and fighting floor lie below the exterior water datum. Verify the interior water and lighting settings in game. Keep the private fixer off public signs.

## Build object LOD and lights

The game draws only generated LOD blocks beyond the loaded cells. Build them from `ProjectDraft/LOD`, never from the mid tier in `Data`.

1. Read `ProjectDraft/LOD/lod.json`. Each model lists its members, references and triangles per level. The staged worst blocks are within Skyrim's 90th percentile budget (9,327 triangles a LOD4 block, 14,263 a LOD8 block, from the project's `docs/design/lod.md`).
2. For the generator run only, lay `LOD/meshes` over the mod's `meshes`. It replaces the mid-tier `_lod_0.nif` of every listed model and adds `_lod_1.nif`. Hide every other `*_lod_0.nif` under `meshes\Argonia\Gideon` from the generator, so statics under 512 units get no object LOD.
3. Add the listed models to the project's own-LOD list (`tools/newworld/world/lod_models.json`), so its LOD plan neither derives a second model nor adds a `Full` rule for them. DynDOLOD finds `_lod_0` and `_lod_1` by name. If a mesh rule is used instead, give LOD4 `Level0`, LOD8 `Level1`, `FarLOD`, and None beyond LOD8.
4. Run the project's `world-lod` skill. Its atlas step packs the substrate textures the LOD models name. Every face has UVs inside 0..1, so nothing needs tiling. Check `lodplan coverage` for every listed model and walk out of the loaded cells along the northern road and the south approach.
5. Treat `Review/lamps.json` as proposals for the light records: `radiusUnits` and `shadow` per lamp, keyed by piece, section and survey-frame position. Use the proposed radius for the light record unless a game test shows that a larger one still keeps nearby shapes within four lights. With the proposed radii and the lamp cuts no near shape is reached by more than four lamps; see [performance](performance.md#lamps).

## Resolve ground paint

Obtain the downstream place builder's actual LTEX catalogue as a JSON list or an object containing ltex. Each row needs edid, fk (plugin:FormID) and grass. With the project on PYTHONPATH, from work/Gideon run the following with a new output filename.

~~~sh
PYTHONPATH=../project python src/paint_ground.py ProjectDraft/ground-intent.json /path/to/facts.json ProjectDraft/paint.jsonl
~~~

Resolve only real, grassless materials. The resolver rejects missing editor IDs, missing grass evidence, duplicate names and malformed keys. Merge with existing place paint by explicit stroke order, preserving authored work. Check the composed LAND with the project's groundtex and grasscheck tools, including shared vertices, quadrant bases, the six-layer limit, real GRAS bounds and distant seams. Refit the paving and collision after actual LAND quantization. Recheck all spaces for grass popping through. Never use symbolic intent as ready-to-load game paint.

## Runtime acceptance

Walk both directions with a follower and use both landings of every bridge, boat, gate and stair. Check the mesh and collision overlays, seams, terrain gaps, doors, distant transitions, dialogue, lights and persistence after reload. Use the [performance trials](performance.md) to choose comparisons. Measure Skyrim SE frame times and memory at player and aerial viewpoints with Community Shaders, the intended swamp vegetation and busy combat. Keep the results alongside the visual evidence in the [field register](register.md).
