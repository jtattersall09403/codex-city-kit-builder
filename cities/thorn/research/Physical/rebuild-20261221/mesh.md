# Expanded Thorn • independent L1 massing study

Build the scene from the revised 64 surveyed parcels, their 51 public areas, four deck annexes, the detached western plateau and the measured regional window. There is no dependency on the retired compact plan, compiled houses, a room atlas, a previous render or a game install. The generator calls the expanded block model’s drawing, solid and camera functions. It separately builds the scene and roof profiles from supplied plan records, then measures the resulting geometry. The output is a coloured silhouette study for reference. This is neither a packaged game asset nor a city acceptance review.

## Reproduction

Run at the workshop root with its Python dependencies. Keep `expanded.py`, `roof_geometry.py` and `verify_district.py` together. Replace the diagnostic path below with the script directory.

```sh
D=cities/thorn/workshop/site
OPENBLAS_NUM_THREADS=1 python -B "$D/expanded.py" --site cities/thorn --out work/expanded-check --stream --field-cuts
OPENBLAS_NUM_THREADS=1 python -B "$D/verify_district.py" --site cities/thorn --out work/expanded-check --with-stream --stage
```

Default cameras are regional and city. A single `--view eastern` uses the survey’s separate eastern shot. `--preview` halves the pixel dimensions. `--geometry-only` skips rendering. `--stream` writes a disposable NPZ under the output directory. The 17-file input manifest, both source hashes, ordered cumulative group endpoints, field samples, roof bounds, stream digests, camera vectors and image hashes are in `report.json`. Do not commit generated NPZ files.

In a staged driver whose import path includes this directory, call

```python
from expanded import stream
xyz, rgb, receipt = stream(site_root, field_cuts=True)
```

Pass a root directory containing `blocks`, `concepts`, `terrain` and `fields` as listed in the manifest. Use serial calls. All placement coordinates are metres east, north and above local water. `xyz` is an N × 3 × 3 float32 triangle array. `rgb` is an N × 3 uint8 per-face display colour array. The stream has no UVs, collision or gameplay bindings. Verification with `--stage` copies only the input manifest to a clean temporary site, rebuilds there, checks the roof and group registers and demands identical vertex and colour digests. The script can also check the retained report and images without an NPZ by omitting `--with-stream`.

## Composition decisions

The exact [approved overview](https://raw.githubusercontent.com/jtattersall09403/codex-city-kit-builder/440bac5c54587fc5f20f8fdee63db099e572960f/cities/thorn/concepts/overview.png) remains the composition control. Use the harbour for the lower civic construction, merchants for the glazed gable and bend, day-market for daylight surface character, the measured dry southern road over the water in the painted foreground and rain-inlet only for the separate western hill. This pass also considered two generated controls at overview scale.

| Generated control | SHA-256 | Application |
| --- | --- | --- |
| Regional construction triptych | 4bafdc43f20fd2a4fd00f1905ff189b3daf2db38f06b08ee844bb26171b56528 | Swept tiled shoulder, thick bound reed silhouette and tapered shrine with a different crown. The finished piers and portals require separate physical proofs. |
| New overview study | 163ee6ee344b1e28b961b10cdbbe73636cd0dfe527719b8afe4ccb0c60571d58 | Keep a distant garrison, separate old keep, rising civic terraces, flowering stele and warm roof breaks. Preserve the actual east channel, quay, field locations and southern road. Discard any new water across surveyed dry land. |

The 23 non-Imperial pitched blocks have regional cross sections. The main merchant rake crosses above the higher amber gable. The neighbouring wing is lower. Rise is limited by transverse span and previous massing height conventions. Flue tops do not become continuous ridges. The four explicit setback studies retain their registered caps. StoneMarket keeps its curved roof, the shrine ensemble its registered shafts, and the palace its occupied terraces and paired pylons. No generation of the retired town occurs during this pass.

## Physical and terrain checks

- The local replay uses the revised 128/70 m LAND interval and north-up integer heights. The recorded source window is unpinned. In this image the display uses NW–SE diagonals. Confirm both orientations, working slopes and the actual downstream LAND source at integration.
- Fort Thornmoth sits at EN (−245, −35), height +10.285714 m, with a 60.745 m shortest footprint gap to the city polygon. Its measured eastern approach is 69.837 m. The western road and postern follow the revision axes over sampled ground. These are survey ribbons, pending physical road construction and a usable postern.
- The deck annexes retain their +2.40 floor. They now end at +6.80 m, the registered height, in place of the old +7.95 proxy. The test allocates 2.48 m to the body and 1.92 m to the roof. Trimming only the shared sides of the 160 mm overhang removes a 320 mm overlap per joint. Their four projected surfaces share three 5.72 m lines with zero measured area overlap, down from 5.424887 m². The largest projected roof mismatch anywhere in the 27 tests is 0.000000307 m² at the stated overlay grid. This does not establish watertight mitres, tied rafters or exact flashing.
- The first measured-ground trial showed existing grade above the recorded standing-water height at some 0.5 m samples in every planned field and at all samples in seven. Keep that conflict explicit. Without `--field-cuts` the original revised terrain is left visible. For the displayed field proposal `--field-cuts` clips precisely the 6,748 m² basin footprint out of the visual triangles and linearly preserves the surrounding triangle planes. Skirts, crop rows and standing water express the proposed levels. No LAND samples, terrain file, protected route or game record are edited. Resolve actual cut and fill, access, water balance, channels, crossings and harvest positions separately.
- The coloured field-cut stream contains 273,482 triangles. Positions SHA-256 `ace76db3c51eba5bf501bb98caff4250f4310dfaf6cb7aa2543744e754f416b3`, colours SHA-256 `bb590fde41db348101184155472b87db6b2b681b22201d689441d816a31808f0`. Keep per-image hashes in the report. The 35 mm wearing course on ordinary public aprons separates paving from level terrain in the view. Nearby undeveloped rises may still bury portions of walls and ground. The illustrative trees, cargo, supports and circulation markers have no installed bearing, gameplay or occupancy proof.

## Replay and visible limitations

The clean-stage replay reproduced the same vertex and colour bytes with only the 17 named input files. Reading the saved stream back, the upper edges on opposite sides of every annex seam matched at all 15 X stations at northings −83.7, −77.2 and −70.7 m. This checks the outer contours in addition to the plan intersections. Both full PNGs passed file digest and dimension checks.

In the regional view the hilltop and toll axis are distinct from the western keep. All 20 field beds are visible in the proposed cuts. The closer city view distinguishes the tiled shoulders, reed cover, bronze and blue shrine crowns and a dark curved civic roof. Two conspicuously blank setback studies remain beside the main stair. The upper terraces repeat awnings, further street edges still meet exposed grade and the joined deck reads as a single long barrel. Test retaining edges, changes in roof height, staggered use fronts and close construction before treating these silhouettes as final architecture. The flowering markers are proxies. No blanket quality score follows from the two general views.
