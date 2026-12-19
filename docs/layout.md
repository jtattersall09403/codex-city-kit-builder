# Source map

| Path | Responsibility |
| --- | --- |
| [kits/core](../kits/core) | Local frames, geometry, fabrication fields, surfaces, attached rows, road sections and the plan compiler |
| [kits/blackwood](../kits/blackwood) | Regional construction and assembly operators including river craft, reed dwellings and civic buildings |
| [kits/materials](../kits/materials) | Tileable texture synthesis in metres and millimetres |
| [cities/gideon](../cities/gideon) | Survey, programme, plot assignment, landform, placements, cameras and research |
| [examples](../examples) | Independent declarative plans |
| [viewer](../viewer) | Three.js explorer, Cycles cameras, lighting and film output |
| [review](../review) | Geometry, routes, cropped comparison, sightlines, revision tracking and release gate |
| [targets/skyrim-se](../targets/skyrim-se) | DDS, NIF writer, project reader checks and dual export |
| [targets/skyrim-argonia](../targets/skyrim-argonia) | Site anchors, records and terrain draft |
| [skills](../skills) | Two complete recipes, each with its comparison tool, plus authoring sources |
| [tools](../tools) | Entry points for repeatable builds and packaging |
| [tools/lanes](../tools/lanes) | Parallel-lane tooling: memory gate, copy-on-write lane view, row recorder, takeover note |

The compiler uses local metres, east X, north Y and height Z. A front looks toward negative Y. A plan pose has four values, east, north, elevation and counterclockwise yaw in degrees. The internal representation uses radians. Placement rows contain piece ID, three coordinates, yaw, assembly ID and three positive scale factors. Keep moveable parts at unit scale.

The working copy is assembled by [city.py](../tools/city.py). Its sources.json maps each generated src filename back to a tracked module. Each filename must be unique. Existing evidence in work/Gideon/Review is retained. Use a separate clean checkout to test removal or renaming of operators. A new survey must carry independent review evidence.

The catalogue at work/Gideon/survey/catalogue.json gives sockets, bounds, materials, proxies and both triangle counts. The city manifest references two packed streams of little-endian 32-bit floats, one vertex per eight values (position XYZ, normal XYZ, UV). Material groups specify a byte offset and vertex count. Do not read the third field as triangles. Each three vertices form one triangle. Use the resulting geometry for an independent exporter.

## A second city

Every [city.py](../tools/city.py) task takes `--site cities/<name>` and `--out work/<Name>`; without them it builds cities/gideon into work/Gideon. A site folder holds plan.json, views.json, the site modules the tasks call (Gideon's build.py, district.py, land.py, surveycams.py, craftcams.py, almanac.py and their helpers) and data files. Copy a Gideon module only to replace its local geography; keep reusable logic in the kits. Kit modules read their surveyed layouts through `fabric.site_plan(NAME)`, from the work folder's plans/ or the site folder: moorings.json for the berths, arena.json for the ring and reedcourt.json for the huts of the reed common (`reedcourt.huts`, which `reedcourt.place` takes as `layout`). The review and interiors tasks run each check whose data the site holds and print a skip naming the missing file otherwise:

| Site data | Checks it switches on |
| --- | --- |
| route-goals.json | Fixed walking lines and goals for headroom.py and navigate.py. Every block is optional. |
| survey/fleet.json, written by the site build | berths.py, moorings.py --strict, vesselfit.py --strict, waterline.py, the boats criterion of goal.py |
| outbound roads (survey/outbound.json) and roadway plans | route_walk.py, road_cost.py |
| arena.json | seat_reach.py --strict |
| curtain.json | curtain_gap.py |
| open-yards.json | open_band.py |
| ground-intent.json | landhits.py (report) |
| any gutter with an `outfall` socket | outfall_check.py (report): each shoe lands on a drain, a channel or open ground. `outfalls.drain` places the missing drains for a new site. |
| macro.json | macro.py: pins, gates, traces, ridges, skylines, frontage, approaches (report) |
| register-views.json | extra cameras per review subject in register_review.py |
| occupancy-states.json | room_occupancy.py --states in the interiors task |
| pack.json | pack.py --check in review and the packed transfer: policy keys that differ from the kit defaults and the recorded budget a later review must not exceed |
| terrain-delta.json | tools/terrain_delta.py regions and required patch, on demand with a downstream heightmap ([terrain delta](terrain-delta.md)) |

A site without a folder of its own, one or more streets from a settlement plan, uses `city.py new-site`. It writes the records the generic checks read in the Gideon survey shape: survey/district.json (every address and street), survey/catalogue.json (pieces and sockets), survey/fleet.json for each hull a `berth`, `slip` or `landing` node moors, plans/arena.json for the one ring an `arena` node places, and plans/NAME.json for each entry of the plan's own `plans` object (see `records` in [settlement.py](../kits/core/settlement.py)). It then runs [site_checks.py](../review/site_checks.py) after the pack check. Each check runs only when the new folder holds its subject and every file it reads: door pairs need rooms/index.json (written with --interiors), route walks survey/outbound.json, seat reach plans/arena.json, moorings survey/fleet.json, vesselfit a room in rooms/index.json whose exterior is a vessel of the fleet. The curtain gap and open band measure a walled city's survey (plans/curtain.json or plans/open-yards.json with blocks, backing, spaces and interiors), so a street site skips them. Every skip is recorded in Review/checks.json with the missing subject first.

## On-demand tools and notes

| Tool or note | Use |
| --- | --- |
| [terrain_delta.py](../tools/terrain_delta.py) | Compare the landform with a downstream heightmap window and solve the smallest blended patch. See [terrain delta](terrain-delta.md). |
| [host_audit.py](../review/host_audit.py) | Research screen of house-section opportunities before a site change ([site guide](../skills/authoring/guide-site.md)). |
| [quest_brief.py](../review/quest_brief.py) | Read the quest and place records before any dungeon or quest-linked interior ([dungeons](../skills/authoring/guide-dungeons.md)). |
| [publish_bundle.py](../tools/publish_bundle.py) | Hosted copies of the field register and the 3D explorer ([delivery](../skills/authoring/guide-delivery.md)). |
| [cellar bearings](cellar-bearings.md) | Measured bearing stock for the South Watch cellar piers and vault springers (`kits/core/bearing_stock.py`). |
