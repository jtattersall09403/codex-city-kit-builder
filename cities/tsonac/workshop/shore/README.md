# Tsonac · boarding at the fitted shore

![Public route around the cargo turn and section through the boarding shoe](shore.png)

[Landing baseline](../landing/) · [Terrain fit](../ground-fit/) · [Cargo turn](../crane/) · [Numbers](report.json)

| Near | Geometry | Forced mid |
| --- | --- | --- |
| ![Packed platform](near.jpg) | ![Geometry with shadows](grey.jpg) | ![Mid platform](mid.jpg) |

[Underside with water hidden](bed.jpg) · [Module](../../../../kits/arnesian/shore_seat.py) · [Survey](inspect_shore.py) · [Controls](../../../../tests/test_arnesian_shore_seat.py)

## Placement and corrections

The upper stair origin is (46.85, −5, 0) with yaw −π/2 in the Hist frame. The walk joins at x = 45.25, coping ends at x = 50, and the apron stands at +1.50. The crane pivot follows the working study at (48.30, 12.50, 1.50), yaw +π/2. Both fits move the whole assembly 14 m east and 35 m south of the terrain pin, then turn the local axes by the stated angle. The images isolate the packed models in their local frame. The diagram and checks use the reconstructed ground.

- **Footing.** The original stair left a narrow open joint between courses. At the 22° rotation, the low ray through that joint dropped 851 mm relative to the adjacent surface. The separate module seats six stone keys below the riser noses. It also beds the paving continuously and bridges the collision seam at x = 45.25 where a transformed floor ray had missed both boxes. The original landing source stays intact.
- **Passenger transfer.** The straight Bank Walk allocation crosses 11.96 m² of the inflated cargo path. A three-way stair now carries the walk across the carver threshold at +2.50. The new centreline passes west at x = 40.85 and north at y = 19.32 to meet the eastern approach. It clears the load by 81.5 mm at 1.20 m width with the crane’s five-degree swing allowance. The final eastern tongue is 1.30 m wide. The 1.80 m negative control fails. Keep this passage single file and hold furniture, guard posts and planting outside its clear width. Resolve the edge guards, a passing place and traffic control with the occupied route.
- **Departure.** The south log tip reaches y = −7.014 m and clips the original 4 m strip by 14 mm. Reserve 4.20 m from y = −7.10 to −2.90. This covers the actual beam and 30 m of straight travel from the packed raft, through x = 81.622 m. The depth check uses the lowest lashing, a −45 mm water sensitivity and bilinear extrema across the entire strip. Release the lines and withdraw the boarding shoe before moving. This measures the space needed for departure. Scripted release, wave motion and turning remain open.

## Measurements

| Static fit | Stair base | Minimum sampled embed | Minimum beneath raft | Largest sampled floor change |
| --- | ---: | ---: | ---: | ---: |
| 22° | −1.62 m | 569 mm | 440 mm | 182 mm |
| 24° | −1.68 m | 566 mm | 725 mm | 182 mm |

Each rotation uses separate sole elevations for 52 piers, rounded down after allowing 550 mm below the lowest reconstructed bed under each 540 mm square shaft. The caps meet transverse beams and a continuous setting bed below the flags. The stair base is computed across its full 3.60 × 4.75 m foundation. Upward rays check all 52 pier centres, two through-post centres and twelve stair positions in each cut. The ground comparison uses the measured bottoms. The schematic section passes between two pier rows at north −5 m.

Three walking traces cover boarding, transfer to the eastern deck and the carver entrance. Each cut samples 288 stations no more than 200 mm apart. The engine-sized 32/70 m radius sweeps every adjacent pair in both directions from the shared step allowance up to 2.33 m, giving 570 sweeps per cut. Both rotations test near, mid and collision. The terrain test covers the apron footprint and outgoing raft lane. The larger road connection and host buildings remain separate.

The 22° frame has 65,472 near triangles and 12,034 mid triangles with the crane and complete landing. The 24° comparison has 65,469 near and 12,034 mid. The quay shows large flag surfaces and a stepped west edge awaiting the adjoining frontage. Mid loses the small joints and pins. The physical trial leaves scope for weathering, structural engineering, actual movement and guard checks in game. No province edits or game records are generated.

## Repeat

Set MATERIALS to the prepared map directory and run from the repository root. The survey writes its report and four render files here. The source tests reuse the small material scale index.

~~~sh
python -B cities/tsonac/workshop/shore/inspect_shore.py "$MATERIALS"
python -B cities/tsonac/workshop/shore/chart.py
python -B -m unittest discover -s tests -p test_arnesian_shore_seat.py
~~~
