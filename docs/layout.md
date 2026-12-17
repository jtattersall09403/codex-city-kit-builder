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

The compiler uses local metres, east X, north Y and height Z. A front looks toward negative Y. A plan pose has four values, east, north, elevation and counterclockwise yaw in degrees. The internal representation uses radians. Placement rows contain piece ID, three coordinates, yaw, assembly ID and three positive scale factors. Keep moveable parts at unit scale.

The working copy is assembled by [city.py](../tools/city.py). Its sources.json maps each generated src filename back to a tracked module. Each filename must be unique. Existing evidence in work/Gideon/Review is retained. Use a separate clean checkout to test removal or renaming of operators. A new survey must carry independent review evidence.

The catalogue at work/Gideon/survey/catalogue.json gives sockets, bounds, materials, proxies and both triangle counts. The city manifest references two packed streams of little-endian 32-bit floats, one vertex per eight values (position XYZ, normal XYZ, UV). Material groups specify a byte offset and vertex count. Do not read the third field as triangles. Each three vertices form one triangle. Use the resulting geometry for an independent exporter.
