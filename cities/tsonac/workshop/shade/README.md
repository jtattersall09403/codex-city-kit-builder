# Behind the counter · 21 December 2026

The [generated study](../studies/CounterView.png) shows a short rush blind above the shop counter. It leaves a gap under the roll. [The shop](../returns/) keeps that setting for the sales opening. The [privacy fitting](../../../../kits/arnesian/shop_shade.py) tests the same opening as a screen for a private room. Both are separate static arrangements.

| Sales setting | Privacy setting |
|---|---|
| ![Gap beneath the roll](control.jpg) | ![Wider mat and stepped stops](near.jpg) |
| Geometry | Forced mid |
| ![Cord positions and cylindrical roll](grey.jpg) | ![Same camera after switching meshes](mid.jpg) |

[Trial and full measurements](report.json) · [Original woven stock](../screens/) · [Shop fitting](../returns/fit.py)

## Fit

Keep one fitting on the screen socket of the right return. The local front faces −Y and the shop applies a −90° turn at (1.08, 1.70, 2.15) m. A 1.32 × 1.05 m opening starts 880 mm above the floor. The shorter blind spans 1.40 m with a 1.04 m drop. The privacy mat spans 1.80 m with a 1.16 m drop. The timber behind the roll closes the bottom slit. Two side stops and an upper rail block oblique views. The knot and tassel hang beyond the side of the projecting stone counter.

The pin centres are 1.932 m above the floor. Each knee has a 5 × 5 contact grid at the wall and a second at the pole. The bronze rim is sampled separately because near reduction removes the buried caps. Across both cuts the knees engage the jambs by 44.59–51.32 mm and the pole beds by 2.13–7.34 mm. Pin rim depth ranges from 12.25 to 25.01 mm. Moving the host back by 75 mm fails the support check. Lowering the screen by 60 mm intersects the clear counter area on both game cuts and collision. The four stepped stops give the low screen its own supported position without moving the stonework.

## Sight and passage

At the aperture face, 55,440 locations on a 5 mm grid were tested along 35 directions both ways. In wall-local terms these combine yaw of 0°, ±25°, ±45° and ±60° with rise of 0°, ±25° and ±45° measured against wall depth. Only the wall and its fitting can obstruct a sample. All 3,880,800 rays per cut were blocked in the privacy arrangement. The shorter sales setting left an opening at 32 of the 35 angles.

The second check places 39 eye points at each height on the public side. Each looks at 621 targets beyond the back face. Values below count unobstructed lines among the 24,219 at each eye height.

| Eye height | Sales near | Sales mid | Privacy near | Privacy mid |
|---|---:|---:|---:|---:|
| 0.97 m | 5,274 | 5,234 | 0 | 0 |
| 1.20 m | 917 | 820 | 0 | 0 |
| 1.62 m | 632 | 483 | 0 | 0 |
| 1.80 m | 617 | 469 | 0 | 0 |

Collision was checked separately. The full gallery passes the four swept boxes from the entrance to the cashier and all three deliberate obstructions. Minimum headroom in the 2,121-point survey was 2.248 m. This evidence applies to the measured aperture, positions and poses. Recheck privacy from the beds, living area and guest stair after each placement.

## Cost and appearance

| Geometry | Near | Mid |
|---|---:|---:|
| Privacy fitting | 5,778 | 988 |
| Whole test scene with sales fitting | 36,753 | 5,272 |
| Whole test scene with privacy fitting | 37,189 | 5,320 |
| Difference | +436 | +48 |

The fitting exports as five visual shapes per cut and nine collision boxes, 108 collision triangles. The two temporary SSE files occupy 302,211 and 58,136 bytes. Game-side readback checked vertex colour, positions and collision corners. The trial uses the existing writer’s study namespace. A second test rotates oak and oxide-stained cedar stops through a quarter turn at the minimum and maximum sizes. The assembled views use plain cedar.

The timber and mat appear darker in the covered gallery than in the generated reference. The ridge relief and individual tassel threads disappear at mid. The roll and five cords remain distinguishable. Check the actual switch, light and texture response in game. An animated change between trading and private use requires its own swept test and gameplay binding.

## Rebuild

Use the existing workshop maps and the [isolated stone palette](../patina/). Set NIF_WRITER to the compiled v3 writer and include the Argonia project on PYTHONPATH for SSE checks.

~~~sh
python -B -m unittest discover -s tests -p test_arnesian_shop_shade.py
python -B cities/tsonac/workshop/shade/fit.py "$MATERIALS" "$STONE_MAPS" --out work/TsonacScreens/fit
~~~
