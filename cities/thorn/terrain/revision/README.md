# Thorn and Thornmoth · the two climbs

![Sampled heights, revised coast approaches and cross sections](sections.png)

This is an initial earthworks patch for the approved composition. It runs on the [north-up regional replay](../README.md) and preserves the registered anchor, world grid and original water. The [receipt](trial-report.json) applies to this terrain revision in isolation. No game terrain has been written. The previous single-level plan and its grading solution remain separate.

## Heights and access

East, north and height are metres from the Thorn pin and the saved water level. Local deck coordinates in the previous kit require conversion.

- The market apron runs from east −70 to −51 and north −110 to −100 at +2.40 m. A stair 8 m wide, flanked by two 0.8 m margins for drainage and lights, climbs north along east −61 to the palace at +19.20 m. Reserve 40 m between the aprons. Four flights each have 24 rises of 175 mm with 325 mm going. The first riser stands at north −98.5. Three 1.6 m intermediate landings break the climb. The substrate leaves up to 1.24 m for masonry under the proposed stair profile using bilinear sampling. The palace pad spans 32 by 18 m. Its north-west corner lies about 10.3 m from the shore. Fit retained banks and edge protection here.
- Fort Thornmoth moves about 84.86 m from the previous proposal to (−245, −35). The old wet marker lies 90.04 m away. Register this move in the game intake, including spawn, travel, law and quest markers. The map estimate of 60 m radius would reject this relocation in the earlier grader. A 44 m square plateau at +10.286 m leaves a 2 m foundation margin around a 40 m square fort. Hold the west and east gates at (−265, −35) and (−225, −35). The east gate is 69.84 m by road from Thorn’s new west gate at (−162, −59.75862). The old gate at (−108, −90) remains as the inner toll 61.93 m farther along. The continuous 131.77 m route keeps its original axis and grade.
- The road descends from +10.286 m at the fort through +4.018 m at the curtain to +2.40 m at the inner toll. Maximum grades sampled on the centre and both edges are 12.23% outside the city and 11.26% inside. At the new opening the edge heights differ by about 0.105 m across the 3 m cartway and 0.219 m across the complete 5.8 m street. Fit the gate threshold and drainage to the crossfall. The two legs in the receipt subdivide the toll road east of the fort. Count their length once.
- Reserve a 7 m root zone for the field Hist at (−181, −92). The centre sits at +2.15 m. The root zone clears the mapped bank by 5.04 m. Every native sample within one full grid diagonal of this zone remains above +1.14 m. Retain the slope and provide a public approach from the west gate. Root bearing, route grades, sightlines and level standing space need separate checks.
- The 3 m toll road joins road 346 at source vertex 36, replacing its approach through vertices 35 to 0. Preserve the onward road. The trial peaks at 18.8% sampled centreline grade on the western approach. Verify loaded carts and crossfall in the final road mesh. The separate 2.4 m passage from the eastern postern at (−225, −22) needs steps to the jetty apron at (−199, −22). The piled walk must then cross the last dry margin and reach navigable water. Boat and docking clearances remain open.
- All changed samples are north of −115, outside a 4 m buffer along road 335. Keep field irrigation and Coldbrine grading coordinated with the town plan. Run the validation again on the combined surface. The patch covers three bearings and approaches. Additional terrace blocks, curtain footings, quay, fields and housing still require fitting. The peak edited neighbour difference of 544 game units occurs on a steep bank. Treat steep shoulders as retained faces and audit protected routes separately.

## Repeat the trial

Run from the repository root with the kit Python and Matplotlib for the figure.

~~~sh
D=cities/thorn/terrain/revision
python "$D/relief.py" > "$D/trial-report.json"
python "$D/test_relief.py"
python "$D/sections.py"
~~~

The tests check native apron vertices, the west gate and inner toll alignment, road centre and edge grades, the Hist reservation, both possible stair terrain diagonals, protected land and the trial export refusal. The terrain algorithm uses the kit window loader, smooth transition and binary change-mask exporter. The sampling function returns metres above water. Its bilinear interpolation is a design aid. Validate actual LAND triangles, navigation and headroom separately.

Once the [matching game raster has been verified](../README.md), run the following to produce a local draft for inspection. Review altered and unaltered heights at seams and recompute the road grades before integration. Changed samples already include feathering.

~~~sh
python cities/thorn/terrain/revision/relief.py --pinned work/Thorn/LAND --suggestion work/Thorn/relief-proposal.npz
~~~
