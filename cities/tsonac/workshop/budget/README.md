# L1-04 · Arnesian bay transfer test

One worn front, two game cuts, two finish trials. Each uses the SE v3 writer and the shared temporary Gideon namespace. The [second trial](../stone/revised/report.json) is the comparison baseline. The [weathered fixture](../patina/probe.py) uses the damp 1.42 deposit setting. Both use the same five 880 × 660 camera grids from [trial.py](../stone/trial.py) for independent depth measurements.

## Reproduce

Run from the repository root in the stone trial environment. Set NIF_WRITER to the absolute v3 executable path and include the Argonia project providing tools.navmesh on PYTHONPATH. Use Python 3.11+, NumPy, Embreex, Pillow with BC support and g++ for the shared block encoder. Supply separate material folders, each containing index.json and the corresponding colour, normal and roughness PNGs. Use fresh output directories. The weathered command accepts an optional `--report` pointing to an SSE-enabled full patina trial for comparison against its regenerated cuts and maps.

~~~sh
python -B cities/tsonac/workshop/budget/readback.py "$MATERIALS" work/TsonacBudget/original
python -B cities/tsonac/workshop/budget/weathered.py "$PATINA_MATERIALS" work/TsonacBudget/changed --report cities/tsonac/workshop/patina/report.json
python -B -m unittest discover -s tests -p test_tsonac_budget.py
~~~

The generated [baseline](audit.json) and [weathered](weathered.json) records include the input digests, NIF digests, each source and DDS digest, mip results, collision and depth probes and both repeat scenarios. The baseline records the original stone source revision. Later changes to the weathered branch of that builder can change its file digest. Compare atlas bytes, exported geometry, placement signatures and source maps before adopting any later observation.

## Decoded geometry

The shared [NIF reader](../../../../targets/skyrim-se/packcheck.py) checks the two texture slots, opaque and vertex-colour flags, indices and Havok layers. Thorn’s [mesh audit](../../../thorn/workshop/export/mesh_audit.py) compares every corner with the source stream, including the flipped V axis and positive chart area after half-float packing. The [site exporter](../../../../targets/skyrim-se/site_export.py) independently matches each box’s corners against decoded Havok triangles. Position errors in the records use game units at 70 per metre. Repeat error is UV phase drift modulo whole tiles.

| Bay | Near triangles | Mid triangles | Vertices near / mid | NIF bytes near / mid | Boxes |
|---|---:|---:|---:|---:|---:|
| Original | 8,269 | 1,144 | 9,322 / 1,969 | 351,415 / 71,970 | 7 |
| Patina2 trial | 7,953 | 1,372 | 8,507 / 2,221 | 324,799 / 81,402 | 17 |
| Patina3 weathered | 7,953 | 1,452 | 8,513 / 2,295 | 324,991 / 84,250 | 17 |

The original exceeds the shared 8,000-triangle advisory by 269. The weathered near cut is 47 below it. The weathered mid cut adds 308 triangles over the original and retains a dark central groove. Both cuts retain five shapes. The near file carries collision on layer 1. Each of the three decoded surfaces per trial clears the central 1.80 × 1.60 × 2.33 m passage, hits the displaced side and overhead controls and closes 19,908 bearing rays. The largest measured box corner error was 0.000121 mm.

| First surface against near | Original | Patina2 | Patina3 |
|---|---:|---:|---:|
| Front collision p95 absolute difference | 135.313 mm | 32.799 mm | 32.793 mm |
| Underside collision p95 absolute difference | 199.596 mm | 54.298 mm | 55.514 mm |
| Front rays encountering collision over 100 mm early | 45,859 | 1,525 | 1,528 |
| Underside rays encountering collision over 100 mm early | 111,241 | 708 | 708 |
| Underside mid p95 absolute difference | 18.308 mm | 21.629 mm | 22.065 mm |

Distances use only rays hitting both surfaces. The weathered collision still occupies 3,682 additional front pixels and 7,496 additional underside pixels. Check shoulder and head contact moving under both edge returns. Inspect the underside at switch distance, where 917 shared rays encounter the weathered mid cut over 100 mm early. These are first-hit distances along each camera ray. Silhouette edges can expose a different surface at depth. A walking and sliding test in the occupied passage remains open.

The [weathered measurement](../patina/report.json) also checks the two bearing pads. The transfer test casts three upward rays per station along the middle 1.24 m of the decoded beam. All 125 central rays strike basalt at both cuts. All 250 flanking rays strike patina. Relative to the two dressed lands, median groove depth is 30.617 mm near and 29.516 mm mid. At the shallowest sampled station the mid groove is 14.006 mm deep. Inspect that transition under raking light.

## Repeated placement test

One local row of 12 independent references uses a 3.60 m pitch. Readback counts 60 shape instances per cut before culling. Original totals are 99,228 near, 13,728 mid and 1,008 collision triangles. Patina2 totals are 95,436 near, 16,464 mid and 2,448 collision triangles. Patina3 increases mid to 17,424 with the near and collision totals unchanged. This test checks the [fixed-repeat safeguard](../../../../targets/skyrim-se/consolidate.py) rejects the socketed bay. Merging would also discard each local soil frame. Keep these references independent. Re-evaluate eligible neighbouring fixed stock in the site pack.

For one synthetic lamp per bay, centred 0.80 m forward at height 2.10 m, the [planning radius](../../../../targets/skyrim-se/pack.py) of 512 game units reaches five lamps on 40 of 60 shapes in each cut. The floor radius of 256 limits the maximum to three. Both box and vertex probes agree. Use the final positions and actual neighbouring lamps for the site review. The exercise establishes no installed light settings, frame time or object LOD budget.

## Compressed maps

The [shared encoder](../../../../targets/skyrim-se/dds.py) creates six DDS files per trial. Each of the three 2,048² substrates has one BC1 colour and one BC3 normal with the specular mask in alpha. Red and green stones reuse freestone. The combined block payload is 25,165,944 bytes, shared by all twelve references. Omitting the top mip for comparison gives 6,291,576 bytes. Files also contain six 128-byte headers.

The [colour audit](../../../../tools/colour_audit.py) reconstructs the linear-light target for every mip, checks opacity and measures all RGB components. The [normal audit](../../../../tools/bc3_audit.py) accounts for channel inversion, gain, mask conversion and filtered gloss. Each array covers 12 levels down to 1 × 1. Normal p95 uses degrees. Colour RMS and mask RMS use byte units. Motion records compare two orthogonal 25-step specular sweeps over 16,384 stratified top-mip samples per material. The measurements cover the encoded textures and an analytical highlight response. Inspect in-game filtering, tangents in motion, UV seams, surface highlights and the actual street budget before review.

| Palette | 2K colour RMS | 2K normal p95 | 1K normal p95 | 512 colour p95 |
|---|---:|---:|---:|---:|
| Basalt control, both runs | 2.110 | 4.888° | 6.118° | 4 |
| Original freestone | 2.333 | 4.285° | 5.072° | 4 |
| Patina2 freestone | 5.264 | 12.452° | 17.056° | 18 |
| Patina3 freestone | 3.857 | 7.419° | 10.125° | 13 |
| Original patina | 2.355 | 5.749° | 7.008° | 5 |
| Patina2 patina | 4.677 | 12.683° | 17.430° | 16 |
| Patina3 patina | 3.653 | 7.648° | 10.478° | 12 |

The revised patina3 palette reduces compression error from patina2. Error still exceeds the original maps at the first two mip transitions. Check whether the fine grain produces unstable highlights on the coloured bands and pale stone at those distances. Retain the control maps for a comparison under moving light. The JSON records cover the original and patina3 revisions. Patina2 measurements are retained here for comparison. Any subsequent palette needs a fresh run.
