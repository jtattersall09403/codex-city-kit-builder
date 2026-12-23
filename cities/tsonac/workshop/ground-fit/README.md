# Tsonac · local ground fit

**Trial placement** — put the Hist 14 m east and 35 m south of the terrain pin. Turn the whole district 22° anticlockwise about the Hist. Keep all local lengths, parcel contacts and height targets. In the reconstructed frame, a local point (x, y) falls at (14 + x cos 22° − y sin 22°, −35 + x sin 22° + y cos 22°) metres. The high arch faces the north-west side of the hill. The quay faces east-north-east.

![Rigid placement and existing terrain, approaches, wet strips and cut and support overlay](overlay.png)

[Trial measurements](fit.json) · [District](../../blocks/) · [Terrain limitations](../../terrain/) · [Tree gauge](../roots/) · [Landing stock](../landing/)

## Choosing the site

The [screen](fit.py) samples 155,855 translations and turns. Origins range from −24 to +36 m east and −63 to +9 m north at 1 m spacing. Turns range from −32° to +36° at 2° spacing. Of these, 9,191 pass the coarse 1 m bed check on both working reserves. The north-aligned control has the lowest sum of cut and support at 2 m spacing among its 349 qualifying placements. The 22° trial favours clearance on departure, dry upper terraces and reduced cuts. The search covers a local window and a limited set of angles.

| Placement | Cut | Space below pads | Wet footprint | Wet under pads at +9 m or higher | Minimum beneath raft along exit |
| --- | ---: | ---: | ---: | ---: | ---: |
| At pin, 0° | 16,683 m³ | 24,251 m³ | 1,333 m² | 856 m² | 1.08 m, cargo reserve hits land |
| (+9, −21), 0° | 9,925 m³ | 17,669 m³ | 943 m² | 255 m² | Raft exit hits land |
| (+14, −35), 20° | 5,308 m³ | 20,415 m³ | 737 m² | 23 m² | 0.182 m |
| **(+14, −35), 22°** | **5,319 m³** | **20,607 m³** | **745 m²** | **9 m²** | **0.449 m** |

The overlay samples pad targets every 0.25 m, covering 8,251.875 m² against 8,251.5 m² of polygon area. Repeating at 0.50 m changes estimated cut by 0.11 m³ and support by 7.46 m³. Each of the 30 parcels and 29 spaces retains its published Z in this comparison. The sections below resolve selected inclines separately. The volume beneath a pad can contain rooms, arches, rock fill or open piers. Construction quantities depend on those choices and edge blending. The largest cut under a flat pad is 7.69 m near the rootworm landing. The High Watch corner needs up to 16.24 m of support. A detailed return or a local shift remains essential there.

The trial 6.90 m Hist ring lies over +9.934 to +11.982 m of ground against +10 m paving. This bounds the proxy gauge with a circumscribed 512-sided polygon. Existing vegetation, subsurface roots and foundation depth still need survey. The distinct rootworm arrival at (34, −6) starts over +6.669 m of ground at the +2 m platform.

## Arrivals and changes of level

![Two unfolded paths with current ground, proposed steps, water and support](sections.png)

- **343** joins the west road at vertex 10 (−69.427, +24.664), Z +5.431. A 30.61 m approach climbs at 17.57%. Six flights reach +17 m outside the upper arch. The walk into the +10 m square has 40 further risers.
- **344** keeps the existing upstream water crossing and meets vertex 55 (+32.183, +51.493), Z +5.833. A 34.67 m approach climbs at 5.36% to +7.692 m. Six flights descend to the +1.50 m cargo deck. About 17.74 m of this new tie crosses water and needs open supports. The existing upstream crossing still needs its own structure.
- **Bank Walk** runs from the cargo end beside the quay and turns south-west to the +3.50 m low arch. Its maximum continuous grade is 7.46%. It joins the inside of the gate 5 m from the threshold. The second section visits the threshold and retraces those 5 m before climbing to the square. A through-arrival outside the arch would require another exterior return. Keep the bank apron protected in this test.
- **Market ascent** crosses the mud-ring apron on the south, reaches the +4.50 m inn landing, then turns back and forth in three runs to +10 m. The proposed 46 risers include the climb from the apron. Check guarding and cross-access to the arcade between the parallel runs. A separate level 1.25 m spur meets the landing stock’s upper walk.

Both road ties use six runs of six 172 mm risers with 338 mm goings and five 1.35 m rests. The internal trial assigns stairs to legs above 14% grade with up to 14 risers per flight and a maximum rise of 180 mm. The 1.80 m buffered paths fit the district’s public polygons, avoiding both rings, the wet edges and the passenger stair foundation. The two external paths clear the footprint and both working reserves. A 2.20 m control fails. These are pedestrian tests. Cart access, opposite-direction movement, furniture, headroom and the actual navigation surface remain open.

## Water and bearing returns

The passenger stair projects eastwards from local (46.85, −5). Its front aligns with x = 50. The foundation spans ground from −1.066 to −0.468 m. The landing trial’s 550 mm embed allowance places the base at −1.62 m. At the −45 mm sensitivity level, subtracting 136 mm of measured raft draught leaves 767 mm at the hull, 371 mm across its complete reserve and 449 mm on the straight 30 × 4 m exit strip. The cargo reserve has 1.467 m of water, with 1.454 m on the 30 × 6 m exit strip. Check the actual loaded carrier separately. Bilinear bed extrema include interior grid nodes and stationary points on each clipped edge.

All eight links retain their local bearings in plan. Five host tops fall below the minimum soffit at 3.20 m street clearance. Extend the Pyramid Skirt bearing by at least 3.00 m, High Watch by 0.70 m, Quarry House by 1.10 m, Cart Store by 0.40 m and Dream Lodgings by 0.10 m. Add the actual structural section above this clearance. The high and low gate links use the upper street elevation on their graded approach. The other six use the district’s nominal street levels. The level difference between the two hosts of Axle Gallery is 5 m. Resolve the internal stair and all thresholds before committing the terraces.

## Reproduce

Run in this folder. The [tests](test_fit.py) cover a rotated bed extremum, the controlled failures, all joins, road tie levels, step limits, rigid dimensions and the sampled quantities.

~~~sh
python -B fit.py
python -B test_fit.py
python -B draw.py
~~~

The proposal uses the reconstructed slice. It writes only survey outputs in this folder. The district and authoritative terrain remain unchanged. Refit the pinned province window and retest regional road connections, protected water and adjacent cells before exporting changes.
