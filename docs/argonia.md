# Staging Gideon for skyrim-argonia

These instructions prepare a draft outside the mod. A mod maintainer must still merge records, validate in the Creation Kit and test in Skyrim SE. No ESP is emitted.

## Inputs

Use the [build guide](../README.md) through review. Provide a separate skyrim-argonia checkout at work/project. A symbolic link to your existing checkout also works. The survey was researched against commit 178468086b13c6e84183ccf4e208deb22f32463d. Record your actual revision and inspect anchor changes. The project supplies the NIF reader, place database, service kinds, ground palette and units.

~~~sh
git clone https://github.com/jtattersall09403/skyrim-argonia.git work/project
git -C work/project rev-parse HEAD
python tools/city.py transfer
~~~

The transfer runs local NIF generation and then an independent site build at the project coordinates. Route, readback and ground failures should block publication. The authoring survey and registered variant differ in terrain, roads, anchors and placed geometry. Do not translate their records a second time. Do not combine their meshes. Check work/Gideon/Review/transfer.json before using output. If validation fails, repair the underlying source and rebuild. Earlier draft directories may remain present.

## Read the registered variant

Use **work/Gideon/ProjectDraft**. Read registration.json and integration.json. Compare world X and Y, water, the Gideon anchor and the two satellite anchors with the place database. The project uses 70 units per metre, 4096 units per exterior cell, and 128-unit LAND samples.

| File | Use |
| --- | --- |
| Data | Matched mesh and texture subtree, including near and distant NIF candidates |
| bases.json | Proposed base records, bounds and signatures |
| refs/cy*.jsonl | Placed references partitioned by cell row |
| interactions.json | Independent door leaves, hatch and usable container slots |
| LAND.npz | Optional height suggestion in project units, row zero north. Blend using the weight array. Do not replace existing terrain wholesale. |
| ground-intent.json and ground-check.json | Symbolic LTEX selection and paint arithmetic, before game resolution |
| Review | Project-coordinate local collision, navigation and asset evidence |

Allocate real IDs through the downstream project's own pipeline. The generated base names, reference IDs and ArgoniaOwn.esp names are provisional. Preserve the relationship of each service, building and door. For a storage object set project_ref_id, space_id and stock_container deliberately. Bind inventories, ownership, locks, persistence, sounds and activation in game. Connect DOOR destinations in pairs after interior approval. Confirm teleport direction and safe return. Rebuild navmesh and distant assets after terrain and placement integration.

## Resolve ground paint

Obtain the downstream place builder's actual LTEX catalogue as a JSON list or an object containing ltex. Each row needs edid, fk (plugin:FormID) and grass. With the project on PYTHONPATH, from work/Gideon run the following with a new output filename.

~~~sh
PYTHONPATH=../project python src/paint_ground.py ProjectDraft/ground-intent.json /path/to/facts.json ProjectDraft/paint.jsonl
~~~

Resolve only real, grassless materials. The resolver rejects missing editor IDs, missing grass evidence, duplicate names and malformed keys. Merge with existing place paint by explicit stroke order, preserving authored work. Check the composed LAND with the project's groundtex and grasscheck tools, including shared vertices, quadrant bases, the six-layer limit, real GRAS bounds and distant seams. Refit the paving and collision after actual LAND quantization. Recheck all spaces for grass popping through. Never use symbolic intent as ready-to-load game paint.

## Runtime acceptance

Walk both directions with a follower and use both landings of every bridge, boat, gate and stair. Check the mesh and collision overlays, seams, terrain gaps, doors, distant transitions, dialogue, lights and persistence after reload. Measure frame time and memory at player and aerial viewpoints with Community Shaders, the intended swamp vegetation and busy combat. A Cycles image, WebGL frame or Recast result cannot verify game performance.
