# Physical stock, timber finish and local dirt

Choose a structural material before assembling a kit. Let the timber generator make wood joints, bearers, grain and end cuts. Use finish_choice on packed groups to select silvered oak for a particular piece without changing its shape, UVs, scale, hulls or sockets.

- [Gideon’s optional oak](../cities/gideon/finishes.json) leaves the city in its warm oak, except for two hoists and twelve sister piles. Choose only side grain on an assembly with mixed wood end cuts. In a new settlement the same object goes under `finishes`. Omitting it keeps the base materials.
- [Locale presets](../cities/gideon/soil.json) control deposited dirt in both interiors and exteriors. Match the first case-insensitive regular expression against a section or a room name. Keep specific places before general rules. The seven numbers are background, foot buildup, spray, upward dust and three linear RGB multipliers at saturation. Use zero through one. The reserved clean profile bypasses the layer.
- [Material response](../kits/materials/soiling.py) provides independent absorption and tint per material. Add an optional `"materials": {"oak": [0.62, 0.4]}` object to the locale file to adjust just oak. Gain runs from zero to two. Warmth runs from minus one to one. A zero gain preserves the underlying diffuse. Erosion, normal relief, moss and gloss remain separate.
- [Contact heights and paving origins](../cities/gideon/soil-beds.json) are in local metres. Set a waterline where piles extend below water. A value of −100 suppresses the foot term on aerial parts. Give each continuous pavement grid its real pitch. In the locale file, `seams` maps a repeated centred mesh to its half width. Fade the pattern to a common edge value over 330 mm.

## Verify a change

Run these commands in the prepared city working directory. Keep the plan path absolute if crossing into a room directory.

```sh
export SOIL_PLAN="$PWD/plans/soil.json"
python src/soiling.py
python src/native_maps.py --game
SOILING=1 python src/export.py --estimate-indexed
```

The first command after setting the path updates the web lookup. Reload the 3D explorer and switch Dirt between off, nominal and extra. The second checks the actual source, web and game texture sizes after DDS generation. The third forecasts storage without writing meshes. Resolve unknown locations before release. Use SOIL_FORCE=clean and SOIL_FORCE=quay with the same Cycles camera and light as comparison controls. Clear the override and inspect the authored location too. Ground contact must not restart on every floor.

## Skyrim SE

Build the current writer. Run `SOILING=1 python src/export.py` for a separate placed export in a clean working copy. Use the ordinary clean export for a portable asset library. The colour pass writes per-vertex RGB on the existing triangles and preserves normal maps. It does not require a custom runtime shader. It does require per-preset mesh variants and extra vertex bytes. Forecast and compare both exports. Verify the shader flags, packed colours and ordinary materials after NIF reload, then compare in the actual game at several distances. The browser and Cycles simulate linear diffuse modulation. SSE and shader replacements can give a different response.

The current consolidation path changes local coordinates, so it cannot preserve the dirt layer. Export painted pieces separately. Changing a preset keeps the planned object identity stable. Place the newly generated variant at that identity.

## Evidence

The warm timber comparison used identical geometry and light with the eye 1.61 m above the walking surface. Median visible oak luma was 44.8, 42.3 and 39.7 out of 255 for civic, street and quay. Use these samples to judge the relative effect. Check sky and night exposures separately. At the lower quay wall and paving seams, compare corresponding corner colours on the two contacting models. Measure both median and worst differences. Repeat at every LOD and after packing. A flat-coloured seam can still have a geometric fault, so also inspect the edge in grey.

## Local buildup and paving

Use the same SOIL_PLAN directory for all three outputs. The optional soil-fields.json defines circular marks in plan metres. Each mark gives east, north, the two radii where feathering starts and ends, and an exposure name. Paving cells sample the normalized combination of all overlapping marks in world coordinates. Set the grid pitch in soil-beds.json to match the geometry. A local origin at the wrong grid cell can restart the shading at a join. Test actual shared edges, including those crossing the coordinate axes.

Use soil-sources.json for a localized source on a named mesh. The SmithyShop recipe tracks soot up the flue and reduces it toward the workbench. Each plume is a stack of sections in local metres. Supply elevation, centre X and Y, half widths X and Y, intensity multiplier and horizontal feather distance. The strongest overlapping plume wins. End sections continue outside their elevation range. Return the peak to the base value to terminate a plume. Exclude lights and glazing. An absent file leaves the ordinary response unchanged.

Keep oak warm by default. The current site opts in only on Davit and PileSister. Choose a different degree of dirt on the same timber without changing the species or its end-grain treatment. Weathering, local deposits and moisture have different causes. Compare them separately in one fixed view before combining them.
