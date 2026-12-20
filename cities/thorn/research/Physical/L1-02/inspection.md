# External bay, verge, porch and door inspection

20 December 2026 · game profile · review in progress

Reproduce from the repository root with the Thorn materials generated in the work folder. Supply a fresh study folder on each replay.

```sh
python tests/test_thorn_house.py -v
python tools/city.py prepare --site thorn
cd work/Thorn
OPENBLAS_NUM_THREADS=1 python src/thorn_study.py --scales ../../kits/materials/scales.json --output Review/ShellStudy --width 512
```

The test covers the 40 combinations of five traditions, two widths, two depths and two storey counts. It verifies a unique centred load leaf, every return on the wall grid, the socket and hull conventions, and finite packed geometry in both cuts. The separate five-house coupon measures the following subset. The palace tests the wider, deeper roof and a third interior run. Each entrance leaf is counted separately.

| Case | Bays | Lifts | Placed parts | Keys | Hulls | Near triangles | Far triangles |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dres | 3 × 2 | 1 | 17 | 6 | 152 | 91,367 | 10,792 |
| Reed | 3 × 2 | 1 | 14 | 5 | 71 | 82,010 | 7,476 |
| Temple | 3 × 2 | 2 | 28 | 8 | 204 | 146,411 | 17,872 |
| Palace | 5 × 3 | 2 | 43 | 7 | 341 | 252,228 | 27,896 |
| Imperial | 3 × 2 | 2 | 22 | 4 | 131 | 150,141 | 8,328 |

The combined coupon uses 19 distinct keys in 124 placements. The atlas contains 722,157 instanced near triangles and 72,364 far triangles. Neither cut had a UV double-area below 1e-13 in this sample. The receipt records local packed bounds in metres, per-key draw batches before target packing, hull counts, socket datums, coverage, reverse pixels, camera, input digests and any missing maps. The 1.48 m door leaf sits 103 mm behind the exterior face. The nominal bore is 1.50 m. Approach and movement need their own site tests.

## Corrections from the first inspection

The ochre gable showed through the folded tiles at the raised verge. The stop now seats the gable deeper in the roof section and carries the rake over a slatted return. The cornice previously left daylight at the soffit. A split wall plate now takes the rise at the end of the roof. Added collision for fixed glazing, the porch roof and hip courses. Packed loose reed ends reach approximately 0.97 m beyond the side of the building on the two-deep cut. Include their reach in parcel spacing.

## Contact sheet

![Five shell studies with matched near, neutral and far cuts](shells.jpg)

The 15 captures are paired by shell and camera. All ten colour captures sampled complete colour and normal maps. The clay column uses only the packed geometry. The sky is a reference backdrop. The study deliberately omits ground, streets and neighbouring activity.

- **Dres.** The plaster intrusion through the tile field is gone on both cuts. The paired crossed prongs and the concave profile remain visible from the chosen angle. The long walk masks the transoms in shadow. Inspect from the visitor's height. A D2 raised work platform and ladder or stair belong to a holding assembly and remain outside this sample.
- **Reed.** Broad cut eaves, raised courses and the lateral lashings distinguish the roof from tile. The far roof loses many loose ends. The double-sided diagnostic saw 101 reverse-facing pixels in 36,900 covered near pixels and 3 in 36,841 far. Verify their owners and one-sided export before signing off the fringe.
- **Temple.** The pointed nested gable, smaller arch in the porch and ridge hood retain their outline at distance. Compare the porch intersection and depth of shadow with D1 from a head-on angle. The red-brown smoked tile reads warm in this sun.
- **Palace.** The broad five-bay eave and upper-window rhythm remain intact. The main entrance is hard to pick out in the long dark gallery. Test a lower approach angle and the masonry junction at the foundation. Civic distinction and the scale of Barsaebic remnants need further inspection.
- **Imperial.** The brick courses and stone surrounds continue across both storeys. The distant hip turns visibly brighter orange. Reconcile fired and distant clay response before accepting the switch.

## Review limits

Compare against D1 and D2 in the evidence register. The combined study uses the packed source atlas with the workshop PNGs, direct light and short-range ambient occlusion. Inputs are hashed per view. Final compressed material response, off-axis grazing light, target NIF cost and collision, end-on joint study, full bearing, and game acceptance remain open. A far cut can retain the roof silhouette while dropping its individual plank shadows. Recheck the game switching distance. The five-house sample does not establish a minimum stock proof, a closed subject or a grade.
