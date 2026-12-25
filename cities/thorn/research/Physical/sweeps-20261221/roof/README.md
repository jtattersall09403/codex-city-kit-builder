# Roof silhouette experiment • L1 planning diagnostic

This is a reversible alternative view of the existing massing model. It changes no plan, buildings in the workshop, integration assets or published renders. Its output is a proxy diagram. No grades, placement, external viewshed, game budget or physical proof follow from it.

From the scratch directory, with the workshop's Python dependencies installed, run

```
OPENBLAS_NUM_THREADS=1 python -B rooftrial.py --blocks ../../../../blocks --out ordinary --view massing --view eastern
```

Omit both view arguments for the envelope measurements alone. Add `--view regional` for the existing wider context. Use a distinct output directory for each trial. The optional `--waterfront` also replaces four separate deck annex roof proxies within their existing buffered envelope. This is disabled in the principal comparison because those records require reconciliation. The annex assignments specify +2.4 and height 4.4 while the baseline crowns reach +7.95 above a +5.8 wall. No correction to that discrepancy is assumed.

## Camera and construction choices

Visual references were the new generated study `exec-f88c3896-8920-43ea-85f2-4d14e0773c2a.png`, the owner's approved overview and the earlier harbour concept, compared at overview scale with the stock survey diagrams and rendered merchant street and Canal17 walk. Use the inhabited warm tiled shoulders, continuous roof runs, bowed reed and lower quay texture as the target. Preserve the detached western hill. Discard the small field-side defensive building in the generated image as a fort location. Keep the stepped civic terraces, Velothi crowns and StoneMarket's curved cap. The primary study places waterfront along the foreground, while the survey has the dry southern approach, eastern inlet and separate island quay.

The diagnostic indexes the original generated triangle stream and preserves its pseudo-random draw order. It marks the hip, cap and chimney spans inside the generic branch only. Ordinary roofs use the long axis of each parcel's minimum oriented rectangle. MerchantHall and Ulvarys use two north-running parallel ridges. The concave fired-tile sections turn up at the end of a long run and carry an amber gable surface. Timber roofs are asymmetric with a narrow raised ridge and dark bands. Reed roofs have rounded shoulders, a thick lower edge and transverse bindings at roughly 1.6 m. Their profile cells are intersected with the original plan polygons and triangulated. Side strips meet the eave ring at the exact lot edge. The ceiling of each trial equals the prior *maximum* including any old chimney. This can increase area high in the silhouette. A shared peak and footprint do not imply unchanged intermediate roof volume, identical occlusion or feasible support.

## Measured change in ordinary/report.json

| Family | Parcels | Ridge spans | Projected m² | Prior roof triangles | Trial roof triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tiled merchant and Dres-influenced hybrid | 6 | 8 | 961.574 | 878 | 5,620 |
| Quay and other timber | 12 | 12 | 1,145.684 | 917 | 8,098 |
| Reed | 5 | 5 | 558.596 | 668 | 6,281 |

All 23 heights matched the old maxima. Largest symmetric difference of the union of trial roof triangles against the surveyed parcel was 0.000000307 m² at a 0.1 µm overlay precision grid. The independent summed projection also agrees with each plot within 0.00001 m². Total triangles change from 206,042 to 223,578. The 203,579 retained triangles have identical ordered float64 coordinate and colour SHA-256 `a77c960ce62d9e2ae57f4e876e82d75356ce344fdf3c76990c0510d0c7208c57`. This includes all podiums, walls, terrain, vegetation, camera-visible detail outside the changed roof spans, Imperial roofs, all four setback studies including Canal26, the existing non-hip Dres terrace branch, the separate fort and StoneMarket. Local shadow and skylight changes are expected even on unchanged geometry.

No chimney requirement is removed from actual housing. Resolve flues at room and shell level. The displayed bands suggest battens, lashings and ridges without certifying their depth, contact, drainage or bearing. No generative transfer of these proxies into a production asset. Correct irregular ends, crossed merchant tips, gable windows, intersections with taller neighbours, outlet paths, eaves, corner roof junctions and the different treatments of ordinary dwellings and offices in actual section studies. Re-evaluate street access and external exposure at real grade.

## Second trial • retain flues separately and lower the wings

The first city-wide shot gave the tiled roofs a recognisable sweep but made the side wings compete with the main gable. The first eastern shot showed the bright ochre reed backs at street scale and the remaining unmodified four hip caps on the independent annex row. The longest narrow roof in the central crop read as a large extrusion. That led to this second, deliberately separate trial.

```
OPENBLAS_NUM_THREADS=1 python -B roofs_v2.py --blocks ../../../../blocks --out second --waterfront --view massing --view eastern
OPENBLAS_NUM_THREADS=1 python -B merchant_detail.py --blocks ../../../../blocks --out merchant-full
```

The two comparison folders are `ordinary` for v1 and `second` for v2. The standalone detail script uses both reports relative to the script, the unmodified host builder in isolation against a neutral floor, one separate southern camera and the same fixed body for both alternatives. Its locally seeded wall shade may differ from the whole-city shot. The surrounding streets, elevations and neighbours are omitted only in this detail. Use the full city frames for context.

The second version records the highest original tapered roof surface separately from its flue tops. It clips the rise by span and use, allows a single more prominent crossed amber rake at MerchantHall and gives the adjacent run a lower crest. The two Ulvarys spans take different pitched profiles, with a muted service wing. The 28 retained chimney proxies are the original stone and cap pairs within tiled and timber plot boundaries outside MerchantHall. The reed covering and its binding bands are darker, with the four independent deck annexes included under the optional switch. Unchanged blocks and crowns remain controlled as in v1. The four annexes here have the original buffered eave bounds and original top rather than a revised datum. The nominal discrepancy is still open.

- The 27 spans of replaced source geometry occupy 23 main plots and four smaller independent deck areas. The 202,771 untouched faces and colours share pre/post SHA-256 `7cc80283366bcd572f6b6ff837f3c7b5e1d0ebee51dfb2efc8065b9c45877d79`. Source scene 206,042 triangles, trial 228,496. Combined changed-region count includes retained flues.
- All new roof peaks stay at or below the previous non-chimney roof maxima. All new visible details stay at or below the old overall maxima, and each vertex lies inside its own surveyed or annex eave limit within 0.000001 m. Largest measured polygon discrepancy remains 0.000000307 m². Canal10’s ridge falls from the first trial’s 4.98 m over the wall to 1.57 m, retaining its high chimney separately. MerchantHall’s roof rise is 4.024 m and the tips reach 4.764 m over wall, matching both corresponding previous maxima.
- Record each retained chimney as a positional proxy. Their shafts and the cross cut into the roof in this silhouette test. There is no proof of ventilation, support, opening fit, exact ridge carpentry, joint geometry or working drainage here. Restrict the script to this surveyed revision. The crossed rake uses the measured diagonal street face explicitly. Scripts assume the current proxy colours and builder order and should be rechecked if those change.

### What the pictures show

Use `merchant-full/first.png` and `merchant-full/second.png`. The initial camera test in `merchant/` clipped the back peak. Increasing the span from 27 to 31 m and raising the aim point by 0.6 m resolved it for the comparison pair. The first model reads as two equally important gables. On the second the crossed rake is visible against the larger swept tile surface. The bright gable stands forward against the lower neighbouring roof, while the stepped wall below is still the same diagrammatic block. The opening bars have coarse angular spacing. An amber-filled proxy supplies no actual glazing, undercroft or shutter construction.

In the second massing shot the island roofs no longer all form reddish pyramids. The timber spans are slighter, the warehouse roof projects above them and the reed backs are less bright. The four equal waterfront roofs still read as one long covered run. The old annex plans share 5.4 m edges at northings −83.7, −77.2 and −70.7. Independent 0.16 m buffers overlap by 0.32 m across each of those joins in both source and optional trial. They are a deliberate retained limitation of this comparison. Resolve the eave abutment and changes of ridge height with the actual joined stilt row before any production use.

The eastern second shot confirms a long reed barrel alongside the original StoneMarket curve, slimmer waterfront ridges and red warehouse covering. Its corner still turns abruptly at the irregular outer wing. The rendered annexes cannot establish actual individual ownership or entrances. `python -B pixels.py` here checks the saved RGB images against the workshop diagrams. The v2 main shot retains 1,891,705 of 2,021,400 exact pixel values and the v2 eastern shot retains 1,233,287 of 1,444,000. Changed pixels include cast shadows, sky occlusion and edge resampling. These measure image stability only. See pixels.txt for full image digests.
