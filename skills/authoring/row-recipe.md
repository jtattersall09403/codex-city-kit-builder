## Build attached streets

Use plans/trades.json as a complete independent example. The row pivot is the centre of the combined footprint. Local −Y faces the street. Use degrees for the fourth component of a JSON pose. Arrange the named plots in increasing local X. Give each a positive integer width in 3.2 m bays and a level count in 3.4 m storeys. Use one common depth of one, two or three bays. A plot may supply normal house options. Select entry and balcony by zero-based bay, counting from local −X, and balcony level from one.

~~~json
@EXAMPLE@
~~~

Run python src/compose.py plans/trades.json ../scratch/trades-fresh with a new output path. The sample has a 28.8 m frontage with three independent doors, one upper Casement, four shared Party sections, nine Pan2 roof strips and four Firebreak2 ends or steps. Verify these counts with python src/fit_test.py. The test also rejects duplicate plot names and unsupported depths. Walk along both sides of each joint. When heights change, inspect the higher exposed cheek, lower flashing, exhaust termination and gutters independently. An exact shared footprint does not demonstrate a weatherproof roof.

For the actual city use plans/streets.json. Its short form is a run name, centre pose [east, north, yaw in degrees], common depth and ordered [plot ID, width, storeys] triples. Elevation comes from the building assignment in src/district.py. Do not confuse plot IDs with row positions in the output inventory. Use src/blocks.py to compute the centres and suppress the hidden side bays. Keep the shared wall once. Inspect the party field in survey/district.json and the footprint check in src/quality.py. Produce a labelled plan with python src/parcels.py Review/frontage.svg and inspect Linen, Herbs, RowSky, InnerQuay, CastleBank and MarketTurn. Check the street from the opposite footway and the alley from within.

Choose fixtures after the final bay count. In src/domestic.py reserve the balcony bay and downpipe stack before assigning an ivy end. Leave the socket empty when both ends are occupied. Also test canopy overhang, drain head, signs, pegs and hanging strands at the neighbouring frontage. Rerun both local route reports after any plot change. Reachable doors do not prove that the landing is clear. Look at each entrance from street level, a high reverse angle and the arrival position.
