# Imperial hips at Thorn and Fort Thornmoth

20 December 2026. Game profile, diagnostic isolated roofs, four ambient rays. [Packed renders](hips.jpg) and [input, pixel and camera receipt](hips.json).

The registration in house.assemble now uses the common roofing.fired_distant operation. The coarse pans, ridge and hip reuse the fired surface. The former clay atlas was visibly orange at the switch. It also projected the tile pattern under the eave. The underside is visible across the last row because this study isolates the roof. Only the margin projects beyond the building in situ.

![Near, neutral near, former distance and current distance](hips.jpg)

Mean display red over the entire visible assembly on a 0–255 scale, before JPEG. See the receipt for green and blue and the camera matched to each row. The former distance control directly calls house._hip on the same dimensions and seed.

| View | Near | Former distance | Current distance |
| --- | ---: | ---: | ---: |
| Three bays, low | 142.4 | 160.4 | 148.4 |
| Three bays, sun | 147.0 | 163.9 | 152.1 |
| Three bays, shade | 86.6 | 98.1 | 88.6 |
| Five bays, sun | 148.5 | 167.4 | 153.6 |
| Five bays, underside | 51.1 | 70.0 | 61.7 |

In all five views the red shift fell. All 20 captures had zero back-facing hits and all colour captures used complete maps. Rows now run upslope on both visible faces. The reduced roof still loses kiln variation, rounded mouths and the individual shadow ends of the rafters. The residual underside shift is largest. Inspect the exposed eave at the actual game switch distance.

The four width and depth combinations each use 32 plate hulls and four additional diagonal hip ribs after the envelope test. The captain's low view exposed two unlined second-course barrels. Their added inner surfaces are enabled on the Thorn hips only. The earlier low camera found two pixels where front-only depth receded by over a millimetre, with the maximum displacement at 943.8 mm. Both cleared on the final image. The three-by-two profile costs 45,631 near and 1,742 far triangles. The five-by-three costs 81,233 and 3,132. Both previously used 168 at distance. The combined layout uses seven small roofs including all four fort houses and one large roof at Vicecanons. This raises total far cost by 13,982 triangles before culling. Batch count stays at three per distant piece. Retest compressed response and throughput before accepting that cost.

Run tests/test_thorn_hip.py and tests/test_moth_house.py from the root. From a prepared work/Thorn with maps, supply a fresh destination.

```sh
OPENBLAS_NUM_THREADS=1 KIT_PROFILE=game PYTHONPATH=src python ../../cities/thorn/research/Physical/L1-02/hip_study.py Review/HipReplay
```
