# Start without a city checkout

The portable kit contains the same Python and C++ modules used by the new-site command, material scales, dependency pins, the reference tools and a worked street corner. It excludes the cities directory, finished scenes, maps, installed packages and caches. The bundle supports geometric assembly and an optional Skyrim SE geometry transfer. Use the full workshop for rendering and painted textures.

## Try the Saffron Hook example

Use Python 3.12, the packages in requirements.txt and g++ with C++17 on Linux. For offline checks set RECAST to the absolute path to a local recastnavigation checkout at 6dc1667f580357e8a2154c28b7867bea7e8ad3a7. Without that setting, the walking test uses Git to fetch the pinned source. Give each build a fresh destination.

~~~sh
python -B tools/site_kit.py demo ../Hook
python -B tools/site_kit.py verify ../Hook --current
~~~

The demo copies the source kit before running. It archives a written brief and measured plan with a 12-cell map grid and a 12-cell passage detail. The plan diagram shares the layout inputs and provides a calibration check. It offers no independent visual judgement. The authored layout uses two street axes, four homes, two shop signs and a covered passage. The ledger keeper uses the upper return. Review both geometry levels in site/atlas and site/rooms, and inspect the passage checks in site/Review. Every pending decision still requires review.

Move the entire Hook directory. From another working directory verify a trusted copy without installing the build dependencies. Rebuild independently with those dependencies installed.

~~~sh
python -B ../Hook/kit/tools/site_kit.py verify ../Hook
python -B ../Hook/kit/tools/site_kit.py demo ../Rebuilt
~~~

The verifier checks the source ledger and the demo result files. The --current option also compares the package with the checkout running the command. Keep the ledgers with the bundle. They detect drift and do not authenticate the bundle's author. The optional kit/work dependency cache lies outside the source ledger. Keep generated site folders outside kit. A fresh build measures navigation again and records its own elapsed times.

## Use your own plan

~~~sh
python -B tools/site_kit.py pack ../Starter
python -B tools/site_kit.py verify ../Starter --current
python -B ../Starter/kit/tools/reference.py --input brief.md --output references
KIT_PROFILE=game python -B ../Starter/kit/tools/city.py new-site --input plan.json --reference references --output site --walk --interiors
~~~

Author the layout explicitly. Use kit/examples/saffron-hook.json for the street, frontage and turn fields. The source-only pack verifies the tools, not subsequent user-authored output. A passing walk covers the tested geometry and agent. Review future furniture, lighting, imagery and engine behavior separately.

### Choose distant roofs

With `KIT_PROFILE=game`, add `--fired-roofs` to `new-site` or set `"firedRoofs": true` at the top of the input plan. Either enables the option. Omit the flag and leave the field absent or false to keep the original clay. The option reuses the fired tile maps and adds distant courses on supported Pan, Hip, BackCourt and MarketWalk pieces. Near geometry and interior rooms stay unchanged. Other pieces such as RainShoe may still require clay. Compare actual texture paths, mesh bytes and triangles for each site.

Check `survey/site.json` under `fabrication`. An explicit request adds `firedRoofKeys`, the sorted list of selected names. An empty list means the layout had no eligible stock. The exporter checks the distant material groups and carries the fabrication settings and exterior timber finishes into `transfer.json`. Keep that file with the matching site, even when two builds use the same plan.

## Export a game-profile trial

The optional exporter reads the new-site result above. It needs a local build of the bundled writer and the target project's Python readers `tools.navmesh.nif` and `tools.navmesh.nif_bounds`. Use a trusted checkout of [nifly](https://github.com/ousnius/nifly/tree/108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515) at the linked revision. Review the GPL licence before distributing a linked executable.

~~~sh
KIT=../Starter/kit
NIFLY=/absolute/path/to/nifly
mkdir writer-build
(cd writer-build && g++ -std=c++17 -O1 -ffp-contract=off -I"$NIFLY/include" -I"$NIFLY/external" -c "$NIFLY"/src/*.cpp && ar rcs libnifly.a *.o)
g++ -std=c++17 -O1 -I"$NIFLY/include" -I"$NIFLY/external" "$KIT/targets/skyrim-se/writer.cpp" writer-build/libnifly.a -o writer-build/nifwrite
PYTHONPATH=/absolute/path/to/skyrim-argonia python -B "$KIT/targets/skyrim-se/site_export.py" site Trial --writer writer-build/nifwrite --namespace SaffronHook --origin -8190 4090 1
~~~

Choose a unique namespace and a new destination outside the source. Keep Python assertions enabled. The exporter packs the exterior by default with the kit policy or the site's `plans/pack.json`, reads the packed and modular meshes back and records the comparison under `packing` in `transfer.json`. Pass `--modular` to keep one mesh per piece. Saffron Hook packs from 146 to 112 references and from 725 to 591 near shapes with every grouped corner within 0.0001 units. The exporter checks the geometry digests, room bindings and reserved volumes report, writes each used near and available distant NIF, and checks the decoded collision corners within 0.05 game units. It rejects scale changes that distort rotated boxes beyond that allowance. Ordinary stock uses its clean finish.

Inspect `Trial/transfer.json` beside `Trial/Data`. The first group uses the supplied exterior origin, 70 game units per metre, 4096-unit cells and Skyrim Z yaw in radians. Each interior has a separate local origin. Follow the IDs in `links` to both door placements. Entries include the measured approach and arrival. Gallery pairs need independent destination markers. Use `sockets` to locate attachment points, `reservations` to plan separate game objects and `textures` to supply the required DDS pairs. Each mesh has a site and cell prefix. This writer retains the shared Argonia/Gideon library paths. Coordinate texture versions before combining sites.

Check each door reference’s `frame` against its socket ID. The exporter rechecks the street approach, arrival bearing and short indoor approach on packed visible and collision geometry. Read `entryClearance` for support errors in metres, using a 32-unit radius and 128-unit height. It also matches the room reservation list against the clearance report and shell sockets. Both the physical routes and marker ownership matter. This local test covers the closed loading door. Use the separate walking and gameplay checks for longer journeys, alternate approaches and activation.

Keep the same namespace and section names across rebuilds. Moving or rotating stock preserves its logical addresses. Reordering identical siblings, renaming a piece or changing the order of repeated socket labels can change assignments. Review the address diff before allocating persistent references. These keys are planning IDs. The export leaves plugin records, base objects, teleports, textures, navmesh, lighting, furniture, animation and in-game checks to the integration pass.

## Compare cell costs offline

In the full workshop, supply the transfer folder, original site and optionally a Data directory containing the exact DDS set.

~~~sh
python -B tools/site_costs.py Trial site --data /path/to/Data > costs.json
~~~

Read the near and distant columns independently. Each exterior row groups placements by pivot cell. Include neighbouring cells and wide shapes when testing visibility. Each interior has its own totals. The largest groups show placed cost, piece and count. Look at distant-only paths as well as triangles. Sharing one texture across repeated shapes can save memory while retaining many shape submissions. Missing distant files are listed separately.

The tool checks plan identity, exterior index digest, room revision and material, shape and triangle inventories. It reads supplied DDS headers for complete and reduced mip payloads. Without DDS, byte counts for textures are unknown. This is a planning comparison. Verify the matching NIFs, collision, active lights and world LOD before timing the target machine. See docs/readback.md for the full workshop procedure.
