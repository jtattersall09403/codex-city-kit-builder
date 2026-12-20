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
| Fort Thornmoth | Centre (−158.87, −8.78), estimated radius 60 m. The fort has its own yard and gate records. Reserve the original site whenever the fort is omitted. |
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

## Height trial for design

[trial.json](trial.json) carries a measured, unpinned local replay of the Skyrim-Argonia terrain code. It uses the same north-west sample, anchor and dimensions as the exact importer. The payload holds game units at each LAND vertex. The [reader](trial.py) verifies the SHA-256 after unpacking. Its `row_range` and `column_range` index the small trial. Index the full province with the ranges in the previous section.

The full province run completed the water classification and signed distance field, then exhausted memory during erosion. The surviving coast is the input for the local height trial. Details for interpreting or repeating the experiment follow.

1. Keep the full province's repaired signed distances and classified water bodies, including the owner's water overrides. Sample in the original frame. Rebuild terrain using the same revision's `tools/newworld/terrain.py`, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, scikit-image 0.26.0 and Numba 0.68.1.
2. Centre a 17 × 17 map-cell scope on (26, 20). The game adds one map cell at each edge. The resulting 1,217 × 1,217 grid starts at game (139264, 245760). Use the original coastal field from row 896, column 4544. This window is entirely within the map.
3. Read the checked-in JSONL tables. Index region IDs by cell X,Y. Build road lines in vertex sequence from the table's rounded map coordinates. Retain vertices within 325 pixels on both axes of (2840.9, 566.2), dropping lines left with fewer than two vertices. The trial contains 24 road lines. Keep only in-window settlement centres during regional levelling. None of the held terrain cells or their blend margins reach this window. The local experiment omitted other cities' held heights.
4. Run relief, weathering, forms, beds, place needs, roads, shores, clearance and LAND rounding. Restore the full coastal field before relief. Re-anchoring the relief noise to this smaller window changes the hills. Parallel erosion can also vary between runs. The trial's height estimates need confirmation against the pinned build. The saved trial data allow repeatable comparisons without rerunning the experiment.

Run a proposed level platform through the same [comparison functions](../../../tools/terrain_delta.py) Gideon uses. These commands print estimates only. They never modify ground.

~~~sh
python cities/thorn/terrain/assess.py --datum 2.4
python cities/thorn/terrain/assess.py --datum 2.4 --pinned work/Thorn/LAND
~~~

On the initial 45-plot plan all nominal house plates had dry LAND samples. Across 2,639 interior curtain samples the low, median and high elevations were 0.23, 2.40 and 4.57 m above water. One level 2.4 m platform there would cut approximately 3,304 m³ and fill 4,096 m³ before feathering or foundations. This comparison excludes the walls' physical width. Keep the ferry crossing and the shoreline masonry on surveyed bearings. A small inlet reaches the eastern curtain in the continuous contour even when no interior sample falls in it.

The terrain trial gives +3.82 m at the proposed field Hist, −0.67 m at the quay datum and −0.85 m at the game pin. The surveyed east spit and the mainland therefore demand separate attention at their landings. Preserve headroom and water depth under the crossing. Check final dredging, foundations, route gradients, portal returns and the seam to road 335 after exact import.

## Bounded grading

[grading.py](grading.py) fits the local ground beneath the commissioned plan. The site driver can construct a callable from the loaded plan, the source JSON dictionary and the dry-land Shapely geometry in the coast file.

~~~python
from terrain.grading import solve

field = solve(plan, source, land)
height = field(x, y)  # scalar or arrays, metres relative to local deck
print(field.report)
~~~

The local deck is 1.5 m above water. Dry bearings are 28 mm below that deck. The constrained half-metre grid includes the plot, porch, 3.5 m door approach, all road axes with 4 m clearance on each side, walls with 2 m margins, stations, six field rectangles, Hist root zone, both abutments and the shoreward quay apron. The weight interpolates through a 26 m maximum margin that narrows toward the coast or a protected neighbour. Six constrained smoothing passes soften the transition between adjoining pads. The exterior ground retains the source profile beyond the influence area.

On the pre-fort layout with the Salt Way bridge approach, 4,335 native dry samples meet their bearing before quantisation. The target height rounds to 104 game units, 13.7 mm above the continuous design surface. The trial changes 10,593 samples on 35,420 m², with 40,609 m³ cut and 4,296 m³ fill. The 158.16 m² of requested envelopes over water include the quay, revetment and bridge seats. The structures span or retain those edges. The patch leaves the channel and protected neighbour samples alone. The largest difference between two adjacent native samples touching a change is 152 units. Inspect those banks at the grade transitions and retain railings or edge masonry where needed. Traversal and headroom need independent checks.

To prepare a downstream suggestion, supply `pinned=Path("work/Thorn/LAND")` to `solve` after running the importer. Use `field.write(path)` to save a separate draft NPZ with world X and Y axes, north-up game-unit heights and binary change weights. The heights include the graded falloff. Reapplying that falloff would blend the terrain twice. The exporter refuses the source replay. Before any game transfer, check the resulting registered sample heights, steep banks, structure bearings, bridge and hull depths, field sluices, wall footings, walkable ramps and the final waterline.

## Fort Thornmoth and the western approach

The fort site joins Thorn's build through `plan.fort`. The [place table](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl) gives a wet map anchor at (−158.86571, −8.77714). The proposed dry courtyard at (−166, −66) lies 57.67 m from that anchor, within the 60 m estimated siting radius. Both coordinates stay explicit. The 40 m square has 462 dry LAND samples. In the regional trial those range from 1.03 to 4.34 m above water with a median of 2.63 m. Building the fort here needs a cut to reach the town deck. Its northern apron holds the gate approach to the bank at north −40.79 m along east −166 m.

The [road table](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/road.jsonl) records minor road 346 from node 14 at the fort pin to junction 15. The 395.7 m source road has 60 recorded vertices. At junction 15, road 345 goes to outpost 23-m64 and 347 leads to junction 13. Route 354 then reaches Kharraluhl. The untouched network extends beyond the survey window. [source.json](source.json) preserves the entire original 346 line for handoff. Vertex 15 lies within this window. Junction **node** 15 is a different point further west.

On the map, vertices 0 to 3 are wet and the table records 26.9 m of crossing by counting segments with two wet ends. On the continuous coast the crossing reaches 32.62 m, ending at (−160.12, −41.31). The fort jetty follows this inlet. The recorded pin has 3.12 m of water in the height trial. At the proposed jetty centreline the bed is 0.84 m below water 12 m north of the wall, 1.54 m below at 20 m and 2.60 m below at 32 m. Confirm hull depth and pile bearing when the pinned LAND is imported.

The authored toll way follows the game points in reverse from vertex 15 to vertex 9, bends inland and passes through both gates to Salt Way. Retire the overlapping final road approach inside the compound when merging the kit, preserving the junctions beyond the site. Do not stamp a second game road across the yard or through the jetty. A settlement plan without the active fort retains the original neighbour protection. The joint plan releases only the identified fort reservation, requires the dry square, grades 2 m around its outer wall and masks the channel against fill. Other neighbours remain protected. Running `assess.py --datum 1.5` includes fort heights and the watch-boat landing profile.

With the toll road bend at (−192.5, −62), the smallest remaining lateral distance from the axis to shore is 4.14 m. The grade trial holds 5,378 dry samples at the requested continuous bearing. Quantised changes cover 13,335 samples or 44,588 m². Total cut is approximately 51,994 m³ and fill is 4,678 m³. No wet samples, other protected neighbours or water classifications change.

The Coldbrine pavement follows source indices 3 through 43 inclusive. Vertex 43 is (−106.81714, −258.51571) at the southern survey edge. The unaltered alignment of 44 through 55 belongs to the onward connection to the mine. Preserve the mouth at the town landing and avoid stamping either road twice. All numerical grade and bank checks in this document use a trial heightfield, pending the pinned world build.
