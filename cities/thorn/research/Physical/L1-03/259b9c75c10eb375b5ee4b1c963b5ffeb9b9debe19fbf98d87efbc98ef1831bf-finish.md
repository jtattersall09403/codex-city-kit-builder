# Thorn and Fort Thornmoth · material response

21 December 2026 · L1-03 · game profile · **90% workshop milestone**. This review covers the current opaque stock, source maps, workshop DDS encoder and matched offline views. All five groups were inspected on both cuts. Runtime shading, NIF readback, transition distance and cost belong to the game-stock review. The [prior survey](../dec21/README.md) retains the counter correction, physical coupons and weave close-ups.

![Fixed lens on the cabin, wherry, practice target, tower and rice](details-compare.jpg)

## What changed

- [WestForge and ResinShop](fans.md). A twisted reed lip lost 55–61 mm of depth on two diagnostic rays. The return now uses the shared sheet operation. The measured near addition is 31,992 instanced triangles. The [final replay](fan-replay.json) gave the same [sheet](fans.jpg) as the intermediate build. None of 438,642 directed trials or 1,354,752 frame samples lost coverage or moved over 1 mm with culling. Both holds and the quartermaster's loft retain continuous backing.
- [Trade awning](marks.md). The [control](marks-before.jpg) exposed sky through nine edge-on strips. The [repair](marks.jpg) wraps alternating madder and weave over two rollers. On each cut all 183,596 cover samples now land. The transverse mark retains 9,524 common pixels. All four installations use the same stock.
- [Size](scale.json) and [spacing](spacing.json). Near stall dimensions changed from 2.559 × 1.743 × 3.056 m to 2.811 × 1.792 × 2.986 m. Distant dimensions are 2.811 × 1.791 × 2.986 m. The lowest cloth is 2.215 m above datum. No surrounding render triangles enter the expanded roof boxes. At CardruhnStall, Speech, Relics and Saltrice both cuts clear the socket-centred 0.914 × 0.914 × 1.829 m attendant boxes. This covers the static market arrangement.
- [Foliage](mask.md). Keep the opaque recipe. The [final replay](mask-replay.json) reproduces the [optional mask study](mask.jpg). All 5,592,405 threshold decisions agreed before filtering, but the forced 4 × 4 mip retained only 51.51% of native visible card samples. The [active opaque geometry](leaves.json) preserves its reverse faces. Verify any future alpha recipe separately under actual filtering.

## Comparison at matched lenses

Each comparison row shows source and decoded near, then source and decoded distant. The light sheets pair the two sweep endpoints at each cut. Each subject stays in the same frame across cuts. Distant stock at close range deliberately exposes what will change at the switch.

| Subject | Fixed light | Turning light | Observations |
| --- | --- | --- | --- |
| City | [Comparison](houses-compare.jpg) | [Sweep](houses-sweep.jpg) | The pale stone crown keeps its tapered joints. Riana's uprights and granary ties run along their members. Roris loses individual raised roof ribs at distance. The Two Lanterns reed edge gathers into a band. |
| Interiors | [Comparison](inside-compare.jpg) | [Sweep](inside-sweep.jpg) | The gaol bars retain the window grid behind them. The woven lining, border, painted plaster edge, ship ribs and stair rail remain distinct under opposing light. Fine diamonds in the lining merge on the far cut. |
| Fort | [Comparison](garrison-compare.jpg) | [Sweep](garrison-sweep.jpg) | Courses turn at the bond corner and continue beside the postern. The captain's roof, yard gate and watch boat keep separate outlines. Shutters simplify. The issue boss loses four pins in the [mark trial](marks.md). |
| Harbour and market | [Comparison](quays-compare.jpg) | [Sweep](quays-sweep.jpg) | The ship spars, raised arches, hood rim and awning stripes survive. Individual bridge stones give way to a dark tiled surface. The foundry's amber light loses the cross grille. Check both in motion. |
| Small finishes | [Comparison](details-compare.jpg) | [Sweep](details-sweep.jpg) | Blue panes, the wherry's gold zigzag and the wound sheaves retain their colours and orientation. The practice shield becomes polygonal. The tower's roof shifts towards orange as the fired ribs change to a painted repeat. Test the switch against the skyline. |

The [main series](sweep.json) covers 2,210,015 foreground samples. Clay, glaze, lozenge, straw and umber had fewer than 1,000 each. The [detail series](details.json) adds 358,362 samples on isolated copies from the same atlas, including 7,251 clay, 21,802 glaze, 4,933 lozenge, 45,970 straw and 35,857 umber. Clay and umber occur only on the tower's distant roof in this set. Their near counterparts are fired and smoked. Neither series uses JPEG values for the measurements.

For each visible hit, interpolate the packed surface basis and any vertex stain. Sample the source and independently decoded chains with linear colour filtering, restore the exported normal's green sign, and light both with the profile's gloss and strength. Nine azimuths span approximately −152° to +28° at 19° elevation. The largest per-material RMS differences in eight-bit output were 2.75 for brick across the main series and 4.93 for wicker on the small stock. The largest RMS errors in the change between successive steps were 2.10 for amber and 3.16 for wicker. This is a two-sided direct and ambient comparison with a footprint estimate and workshop UVs. Engine derivatives, final vertex packing, shadows and post-processing can change the result.

## Independent measurements

- [All compressed chains](chains.json). 39 substrates, 78 DDS files, 478 levels each for colour and normal with specular mask, 385,875,955 texels per family of maps. Highest native colour RMS 3.45 bytes on lozenge. Native normal p95 errors peak on setts (12.20°), endgrain (11.51°) and brick (10.69°). Setts also lead the two-axis highlight error at 0.04086 RMS. Check wet paving at a low eye during runtime review. [Map hashes and scales](surfaces.json).
- [Grain and stock delta](fit.json). Intersect the drying deck, cross tie, stall roller and two fort jambs, solve for physical V from each face chart and compare it with the independent timber axis. Across 1,637 probes per cut the largest angle was 0.758°. Individual p5–p95 length ratios lie within 0.9931–1.0074. The [geometry audit](measured.json) counted 5,123,200 faces across 53 atlases and both cuts. UV packing repaired all 1,012 raw half losses. Zero degenerate faces or failed groups.
- [Edge classification](edges.json). The change from 88,063 to 90,190 incidences comprises 1,904 additional opposed pairs and 223 partial pairs. Directed rays cover all 895 partial pairs and 490 unbalanced fans. The repeated winding count remains 2,416. Preserve the [coincidence test](../dec21/coincidences.json) for the unchanged rooms. Counts alone cannot prove watertightness.
- Against 4db727d the only changed exterior batches are GrainSale and the rush on four near TmSheaf keys. All prior reed face positions, winding and UVs survive. The new faces reverse existing ones. Shared smoothing changes 1,295 existing triangles, with no opposed corner normals in the changed rush batches. All 238 keys retain hulls and sockets. Layout, surfaces, the other 13 detail dimensions and all 52 paired room measurements agree.
- [Enclosure](envelope.json). Zero failures over 36,178,434 probes in 18 cases. The 52 room reports match the control including revisions. [Routes](through.json) reach 278 destinations and pass 187 local segments on each stream. All [91 swept lines](thorn-walks.json) clear. The trial terrain and game requirements remain as identified in [STATUS](../../../../STATUS.md). Real LAND and game registration are outstanding.
- [Inventory](inventory.json). 2,041 placements and 9,358,956 / 1,073,257 exterior triangles before culling. Relative to control this adds 36,296 / 6,192. Preserve the [stock count](stock-count.json) and [registration](registration.json) with this assessment.

## Replay

Use the game profile and the prepared Thorn workshop with generated maps. Keep the prior exterior atlas from 4db727d in a separate directory. Set BASE to its absolute path and SCRATCH to a private fresh directory outside the checkout. Run from work/Thorn. Encoder output stays in scratch.

```sh
python src/finish_trial.py "$SCRATCH" --emit
python src/finish_trial.py "$SCRATCH" --audit
for step in trace paint assemble
do
    python src/finish_views.py "$SCRATCH" Review/Finish "$step"
done
python src/finish_details.py "$SCRATCH" Review/Detail
python src/finish_fit.py "$BASE" Review/fit.json
python src/stall_spacing.py > Review/spacing.json
python src/mark_trial.py Review/Marked
python src/fan_trial.py Review/Fans --previous "$BASE"
python src/mask_trial.py Review/Mask
```

Regression run from the repository root used unittest discovery separately for test_thatching, test_high_gable, test_moth_house, test_thorn_*, test_work and test_work_recheck, then cities/thorn/terrain/test_terrain.py. All 77 tests passed, including seven terrain tests. The measured register retains these studies for the offline milestone. Final verification remains open.
