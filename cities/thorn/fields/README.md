# The saltrice commons

[Plan data](network.json) in Thorn metres east, north and up from water level. This is a measured design for the new layout. The existing six display beds remain in the old build.

![Field beds, raised paths and water connections](network.png)

## Walk from the southern gate

The south opening at (−73.17143, −154.79857) shares vertex 21 of Coldbrine road 335. Follow the 3 m wide route southwest to vertex 22 and keep the survey alignment through vertex 43. Use each survey vertex once. The field approach may touch the city only within 3 m of the shared gate. Five cross paths join the road. The northernmost bund reaches the western lift via the ridge. At the broad third crossing wagons can turn west beside the sluices. Worn half-buried boundary stones at A3 and the cut in the bank opposite B3 give the two parties a claim to the same water. Keep ownership undecided until the Vicecanons' ruling. A covered west bypass allows a plank repair site and follower wait for [the Owing](../game.md) without blocking movement.

The graph reaches all 20 plots. Walks from the city gate to the individual turnoffs run 47.81 to 183.66 m in plan. Reserve harvests W2, W5, A3, B4, B6 and E4 for [Thorn service 20](../game.md), each with 0.90 m between a separate service target and the user position. Keep these positions free of fixed plants. The game supplies harvestable forms and handles resets and ownership. Site the existing [three-sheaf rack](../../../kits/thornmarsh/fieldwork.py) at each recorded stook anchor, long axis east. The rack's 1.936 × 1.002 m envelope stays off both crop and path. Fit the crop strips and boundary construction to the new dimensions before assembly.

## Run the water

The western bank intake lifts water through a covered rising main into a high header. The survey calls for 5.44 m of head. The lift mechanism will need staged wheels or a pump. The single decorative wheel in the earlier kit cannot establish this capacity. The intake feed source, tidal gate timing and salinity remain open for game review.

A and B draw independently from the central supply. Their tail ditches join covered bypasses dropping west to W and east below the Coldbrine road to E. Both lower tiers discharge through check sills to distinct tidal cuts. A closed upstream plot can be bypassed. The 14 cm-deep beds store water. The pond edges in the directed graph represent travel across each flooded bed. Build a separate inlet board and lower spill port at the two ends of each. Design all 40 route crossings as covered passages with the full width for the path. Water edge references are zero-based indices. Fix the pressure main below all laterals it crosses.

## Measurements and remaining work

The revised city edge and farm paths meet over 3.77 m², entirely within 3 m of the gate centre. All other farm paths clear the city by at least 4.09 m. Paddy beds clear the city by 5.60 m and the irrigation channels by 7.25 m. These are horizontal distances measured from the [district polygon](../blocks/district.py).

The 6,748 m² of beds clear the [smoothed bank](../terrain/README.md) by at least 7.87 m. All sampled land beneath the paths and plots remains dry after the [relief revision](../terrain/revision/relief.py). Levelling the beds alone would cut about 4,045 m³ and fill about 443 m³ on the unpinned trial. Use suitable spoil for raised walks and retaining shoulders after solving the complete earth balance.

The layout checks route and water topology, reach in plan, recorded slopes between water datums and sample clearances. It still needs a pinned LAND comparison, terrace grading, crest heights, culvert inverts, flow and overflow review, tide and return protection, dressed assemblies, generated space studies and placed evidence. Verify the graded surfaces, walking and cart sweeps, crop and marker interaction and activation in game. No terrain or plugin has been written by this design.

Run from the repository root with the workshop dependencies.

~~~sh
python cities/thorn/fields/network.py
python cities/thorn/fields/chart.py
python cities/thorn/fields/test_network.py -v
~~~
