# Chamber of issue, drill post, reed ends and sale cloth

21 December 2026 · L1-04 · isolated physical comparisons

[Grey](master-grey.jpg) · [Textured](master-colour.jpg) · [Packed and first-hit measurements](master.json)

Each row holds projection, seed and lighting fixed. The first column uses the workshop source profile with master detail. The second and third use game near and distant geometry. Render all three from the prepared game-profile Thorn folder with `python src/master_trial.py Review/Master` and a fresh output path. Run `python tests/test_thorn_master.py` from the checkout to exercise silhouette changes, a background-only pair, socket and hull changes and same-position UV corruption.

Each constructor is reevaluated with the same key. Compare every generated game material batch with the corresponding installed atlas bytes at its own cut, including normals and UVs. Require the master, near and distant recipes to reproduce the installed socket and collision definitions. The boxes describe the common physical stock. The trial leaves collision in the exported files for independent verification. Costs below count the visible mesh indices divided by three before any view culling. Count one copy per key.

| Piece | Source | Near | Distant | Boxes | Sockets |
| --- | ---: | ---: | ---: | ---: | ---: |
| GrainSale | 124,220 | 3,597 | 1,136 | 3 | 2 |
| MothPell | 46,548 | 4,458 | 366 | 1 | 1 |
| TmMothArmsJamb | 51,048 | 3,064 | 178 | 4 | 0 |
| TmSheaf2Run | 538,187 | 13,479 | 440 | 2 | 1 |
| TmSheaf2Stop | 832,245 | 16,932 | 760 | 10 | 1 |
| TmSheaf3Run | 681,173 | 15,559 | 504 | 2 | 1 |
| TmSheaf3Stop | 1,150,482 | 19,316 | 824 | 10 | 1 |

For the two comparisons in each row the figures are first-hit silhouette intersection over union, then absolute difference in ray travel at p95 in mm over common foreground pixels. A ray changing layers can move a long distance. These are image-space comparisons of each pose, including any cropping. The separate 15 and 40 m probes back away from the aim point on the same axis and take a central 320 × 240 crop from a 1920-wide, horizontal 60° frame. Those distances are diagnostic choices. Identify the actual switch in game before qualifying distant simplifications.

| Camera | Source to near | Near to distant | Near to distant at 15 m | Near to distant at 40 m |
| --- | ---: | ---: | ---: | ---: |
| 1 GrainSale | 99.57% / 6.01 | 98.60% / 11.13 | 98.52% / 11.13 | 98.29% / 10.12 |
| 2 GrainSale | 98.96% / 19.95 | 98.49% / 30.17 | 98.05% / 31.07 | 97.56% / 18.73 |
| 3 TmSheaf2Stop | 99.73% / 7.41 | 97.95% / 128.97 | 100.00% / 120.15 | 98.74% / 108.81 |
| 4 TmSheaf2Run | 99.55% / 6.98 | 96.54% / 156.84 | 98.14% / 121.87 | 98.97% / 117.38 |
| 5 TmSheaf3Stop | 99.73% / 23.16 | 97.64% / 437.34 | 99.78% / 270.31 | 99.45% / 203.28 |
| 6 TmSheaf3Run | 99.93% / 4.45 | 99.30% / 92.67 | 99.85% / 110.66 | 99.06% / 87.42 |
| 7 MothPell | 99.16% / 5.07 | 94.75% / 64.11 | 95.21% / 63.00 | 95.34% / 61.91 |
| 8 TmMothArmsJamb | 99.68% / 3.67 | 99.18% / 24.15 | 99.51% / 6.85 | 99.47% / 5.17 |

## What to revisit

The front hem sits over both sides of the stall frame. The alternating colours and lower scallops continue over the roller. The master catches finer highlights at the counter's feet. At distance the original cloth alone used 704 madder and 920 wicker triangles. Keeping the centre and edges of each stripe and reducing the number of spans yields 256 madder and 348 wicker triangles. The near pair has 608 and 800. See the [installed views](marks.jpg) for the trade-off in the hem.

The four sheaf keys preserve the fall of each course, the turned ends, the ridge and the supporting gable in master and near. Distant models replace projecting straw and individual cord with a single ribbed surface. At the low grazing eye in row 5, 97.64% overlap coincides with a 437 mm p95 depth shift. The reduced fringe exposes the timber behind it and individual projecting gable boards disappear. The corresponding distant gable carries 248 drift triangles against 4,974 near. Retest against a neighbouring roof run and its actual switch. At 13,479–19,316 near triangles each, these full-width roof strips also need an installed cost trial including repetition.

Both Thornmoth shields retain their bronze centre. The far version of the drill post has a faceted shield rim and a thinner shoulder outline. This has the lowest near-to-far overlap in the fixed views. On the issue jamb four small pins drop and the boss becomes six-sided. Check the angular size of both service fittings at the real switch.

The three columns use opaque, two-sided workshop rendering and native source maps. This study omits neighbouring buildings and projected shadows from them. Crop overlap cannot establish absence of a pop while walking, physical contact, runtime cost or a safe switch distance. Leave the game-stock review open.
