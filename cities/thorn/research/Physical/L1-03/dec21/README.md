# Workshop finishes · Thorn and Fort Thornmoth

21 December 2026 · L1-03 in progress

The [material survey](report.md) reads all 53 final atlases. The geometry, culling and compression checks below separate deliberately paired faces, excess draw work and visible changes. The source and packed normal patches have opposite green by design. The wicker height bands, stone bed and individual oak fibres are still distinguishable on the native coupon. In the enlarged third mip, small grain merges and the ashlar joint remains visible.

## Duplicate triangles

The [baseline](before.json) was taken at f62d0dc after the roof correction. The [repeat](edges.json) matches the 106 layout and mesh digest pairs in [measured.json](measured.json). Run the following from the checkout with the game survey built. Copy the rooms tree from the baseline before building the revision.

~~~sh
python cities/thorn/workshop/construction/edge_audit.py work/Thorn --out /tmp/edges.json
python tests/test_thorn_edge_audit.py
python tests/test_thorn_counter.py
cd work/Thorn
python src/counter_trial.py /tmp/original-rooms Review/BudTrial
python src/wicker_trial.py Review/WickerTrial
~~~

Each edge has more than two faces incident on the first position in a 10 µm weld cell. Counts group by scope, cut, scaled piece and first incident material. The separate grain measurement agrees per material. Endpoints are scaled local metres. Face indices start at zero across a piece's material batches.

| First matching condition | Before | After |
| --- | ---: | ---: |
| Different raw endpoints | 22 | 22 |
| Repeated third vertex and same winding | 10,096 | 2,416 |
| All third vertices paired with opposite winding | 54,505 | 54,505 |
| Some third vertices paired | 672 | 672 |
| Distinct third vertices, balanced directions | 29,958 | 29,958 |
| Distinct third vertices, unbalanced directions | 490 | 490 |
| Total | 95,743 | 88,063 |

The central bud on each plaster sprig had both ends on the reflection plane. Each half emitted the entire beam. Thorn now requests one central bud from the shared counter. Existing callers retain their original streams. The isolated test reproduces the 512 extra triangles per counter and rejects the reverse comparison.

![Quartermaster and Ulvarys plaster sprigs](counter.jpg)

The [comparison](counter.json) covers all 52 rooms. Ten changed by exactly 512 removed near faces each. All remaining unique triangles match byte for byte in position, normal, UV and winding. Each layout, surface table, hull and socket matches. Every distant binary is identical. In both close views the leaves and raised buds straddle the joint as before, with zero changed RGB pixels. At the same magnification the distant cut retains the green rails and omits the sprigs. Check the transition at the actual engine switch under L1-04.

The residual exact pairs total 1,076, including 144 with different materials. The [sight probe](coincidences.json) covers all 1,076. It targets each triangle centroid and three 80/10/10 barycentric samples from the arrival at 1.5 m and each inspection eye against the whole packed cell. Even a blocker less than 1 mm in front counts as exposed. Zero of 22,064 probes reached the target. This includes 3,072 probes at plaster and ochre pairs and 192 at drift and oak. Unvisited positions, edge slivers, culling in game and hidden triangle cost remain open. Reproduce with `python src/duplicate_sight.py Review/coincidences.json` from the staged kit. The negative control in tests/test_thorn_sight.py checks both sides of the tolerance. Trace the 1.147 m MothArms fan and four rush sheaf junctions separately.

## Two Lanterns wall weave

![Wicker in the installed room with unchanged cameras](weave.png)

The [receipt](weave.json) records each measured camera, cut and map. Left uses the source pyramids with linear colour and unit-vector averaging. Middle decodes the workshop BC1 and BC3 chains, restoring the normal green sign for the kit basis. Right multiplies absolute RGB differences by five. Grey masks all first hits outside wicker. A fixed grazing diffuse light isolates relief without shadows or specular. Both use the workshop projected footprint and the same trilinear sampler.

Of 292,969 lining pixels, 82,245 were viewed at 60° or more from the face normal. The front view shows the alternation of dark ties through the vertical bands. At 63° median incidence the crossings still read separately along the near right reveal on both cuts. Differences cluster at the raised ties. The 95th percentile absolute channel error is 13/255 there. The long view reaches a median mip of 4.70 near and 4.78 far. Individual fibres merge across the room in both versions. RGB RMS across the six frames ranges from 4.90 to 6.26 levels. This comparison leaves gloss in motion, masking at grazing incidence, markings, other substrates and engine filtering open.

### Leaf orientation on Thorn stock

21 December 2026. From the opaque work/Thorn survey run `OPENBLAS_NUM_THREADS=1 python src/leaf_audit.py Review/leaves.json`. The test in tests/test_thorn_leaf_audit.py deliberately damages a winding pair, UV and normal to exercise the detector.

Across the 72 bank batches, five dry woodland keys, saltrice and Hist, all 107,692 near and 23,556 distant leaf, moss, rush and straw triangles had an exact reversed triangle with matching positions and UVs within the same material and piece. All face areas were positive. All vertex normals had positive dot product with their own geometric face normals. A double-sided diagnostic can select either member of a coincident pair. Both sets are present in the opaque survey.

The independent dry-stock trial holds the five dry woodland variants, Hist and saltrice against the optional masked recipe, using eight shared local views per piece and cut at 160 × 120, including directly above and below. Both versions include stems. The card counts cover only leafcards after bilinear native alpha rejection. The opaque counts cover all four fibre materials. The survey uses one copy of each key. Repeated placements have no weight. All sockets and hulls match between versions.

| Cut and surface | Front hits | Reverse hits | Lost to sky if backs culled | Over 1 mm deeper if culled |
| --- | ---: | ---: | ---: | ---: |
| Near opaque | 49,101 | 63,674 | 0 | 0 |
| Distant opaque | 41,195 | 53,466 | 0 | 0 |
| Near masked | 55,388 | 47,440 | 37,776 | 9,649 |
| Distant masked | 42,621 | 34,098 | 31,060 | 3,038 |

Preserve the explicit reverse fans for opaque stock. The optional card version relies on double-sided shading. Its deliberate one-sided negative control loses 37% of accepted near samples and 40% of distant samples to sky. Keep the export check for the 0x10 double-sided bit and NiAlphaProperty flags 4844, GREATER 127 on leafcards only. These CPU measurements use the workshop's generated mask and stock_sight cameras. The trial establishes orientation and visibility. BC3 mip behaviour, tangent-space response, NIF readback and game lighting need separate evidence.
