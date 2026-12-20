# Thorn ground survey

Thorn's origin lies in a tidal inlet. An approach from the south arrives on the west bank. An island opposite that bank shelters a second quay. A further channel separates the northern tongue of land from the city. Distinguish this inlet from the open sea beyond the east shore. Preserve the passage to navigation.

## What fixes the plan

Use local metres east, north and up. The water plane is zero. Source positions are in the migrated world frame of [skyrim-argonia at ba5dc3a](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b). All evidence below comes from this snapshot.

| Control | Measurement or rule |
| --- | --- |
| Thorn | PT3 pixel (2840.9, 566.2). Game XY (213176.3, 170762.2), Skyrim cell (52, 41). |
| Conversion | World XY = pin + 70 × local XY. One PT3 pixel spans 204.8 game units, or 2.926 m. Map rows increase south. |
| Road 335 | 3 m minor road. The complete 56-vertex source line ends at the mine. Its first two vertices are flagged wet by the game's road table. |
| Harbour | The programme asks for shore access within 120 m. The first 8.93 m of the road axis from the pin traverse water in the reconstructed coast. Provide a landing and keep the through channel free. |
| Height | The 220 m flat-pad request coexists with a wet pin. The game's terrain builder skips the flat pad for this flag. Fit buildings to separate local grades or specify bounded earthworks. |
| Fort Thornmoth | Centre (−158.87, −8.78), estimated radius 60 m. Preserve a separate site. |
| Other neighbours | The file records nearby Bala Karag, the mine, outpost and shipwreck. Radii are estimates. |

The accepted map governs position. Regional lore supplies the grassland, saltrice and the Tear trade. Only one road in the project's recorded network terminates at this pin. A direct northern exit onto a continuous land route would require an additional crossing and a new regional connection.

## Survey inputs

- [source.json](source.json) includes the exact raster cells as dry polygons, the road, neighbouring site controls and coordinate metadata. Its water source has the same SHA-256 as the game's [water acceptance record](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/sources/water_accepted.json). Coordinates are rounded to 0.00001 m. The game flags a road vertex using the nearest pixel index. The polygon follows the cell edges. Vertex 1 falls within one pixel of this boundary.
- [coast.json](coast.json) gives the traced zero contour after the game's island carving, edge extension, smoothing, fine noise and channel repair. It uses the full 6,849 × 5,761 grid and the original 4,737 × 5,825 noise anchor at (512, 512). The trace is simplified to 0.18 m with millimetre coordinate precision. This contour precedes final bank shaping and LAND rounding. Use it for siting.
- Both files contain a GeoJSON geometry in the local metre frame under `land`. Clip extent is ±360 m. The difference between wet and dry classifications covers 8,389 m² across 518,400 m². This includes both the island carvings and the change in shoreline representation. The smoothed pin is 8.87 m from shore.
- The source map labels the settlement with a symbol 34 pixels wide. The game's raster reconstruction infers hidden land and water by proximity. Matching the raster establishes agreement with the project's convention, including this uncertainty.

The source tables are `place`, `map_frame`, `place_terrain_need`, `road`, `road_node`, `road_vertex`, `road_class`, `terrain_build` and `travel_stop` in [newworld/story/data/db](https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db). The migrated shift of [−8, 166] Skyrim cells is already included. The old tile reads alone require their original frame. The tools apply that frame only while recovering glyph centres.

## Regeneration

Run from the kit repository with the recorded game checkout at `$GAME`. The ordinary build consumes the checked-in JSON. Reconstructing it also needs scikit-image 0.26.0. Use a fresh Python process and local output directory.

~~~sh
D=cities/thorn/terrain
python "$D/test_terrain.py"
python "$D/replay.py" "$GAME" work/Thorn/survey-replay
cmp "$D/source.json" work/Thorn/survey-replay/source.json
cmp "$D/coast.json" work/Thorn/survey-replay/coast.json
~~~

The replay uses the game's own functions. It builds the acceptance mask in a temporary directory and checks its digest before tracing. To extract only the map controls from an existing built game, run `python "$D/survey.py" "$GAME" work/Thorn/source.json` after creating the destination directory.

## Exact height import

The pinned terrain build is `20261111T100156Z`. Its float32 heightmap lives in the downstream build cache. From a built checkout, use the following command.

~~~sh
python cities/thorn/terrain/window.py "$GAME" work/Thorn/LAND
~~~

The importer checks the current place anchor, the complete heightmap against the game's SHA-256, format, bounds and finite samples. It writes a north-up 411 × 412 sample window in game units and a registration receipt. The recorded slice is rows [1277, 1688), columns [4916, 5328), including eight samples of margin. Its north-west sample is (186880, 196992) game units. Easting increases by 128 per column and northing decreases by 128 per row. Use the receipt as the source of these values when running the shared [terrain comparison](../../../docs/terrain-delta.md). Keep changes to the navigable inlet, separate fort and field drainage under explicit review.
