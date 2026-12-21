# Tsonac ground window

![Contour study](Ground.png)

Local trial reconstructed 21 December from the available Argonia terrain tools, scoped road, place and region tables, previously sampled coast distance and water labels. The build used a 17 by 17 map-cell scope centred on (15,17), selected roads within 325 map pixels and a 1,217 × 1,217 output. It omitted the province extension, flow and held-place pass. The pinned province heightmap is a separate integration dependency. Use this window only for fitting studies.

- `local-window-units.npy` is a 181 × 181 float32 crop from trial rows 502–682 and columns 518–698 inclusive. Top left is (115456,156928) world units. Move 128 units east per column and 128 south per row. Divide height by 70 for metres. Water is zero.
- `terrain.npz` contains east_m, north_m and z_m. The CSV gives the same interpolated heights rounded to millimetres, east samples in the top row and north in the first column. Both span ±155 m at 1 m spacing, north up, origin (127017,145408) world units. Bilinear sampling gives +11.85 m at the pin.
- The two minor roads are 343 to the west and 344 to the north-east. Their vertices are in roads.csv. The game table gives 34.9 m of water crossing on 344. Keep the regional connections and solve the final approach behind the quay.

The study uses a separate local origin at the Hist. Fit the dry mass, quay and roster of approaches together. Test an inlet-side bank walk to the low Thorn threshold and a climbing approach to Tselan. The background waterfall, high terrace and view across the whole inlet are art choices. Survey the actual channel width, possible sources of water, drop and outfall before adopting them. Measure all footprint cuts, fills and gradients with the pinned window and verify protected water, seams and landing depths. No terrain changes have been exported.
