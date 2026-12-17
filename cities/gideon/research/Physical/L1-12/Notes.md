# L1-12 independent check

The current generator reproduced the scratch export. I matched all 33 PNGs, 33 browser files and 22 DDS files by SHA-256 to scan148. The full base-field generator ran in memory with the same 11 names as the selective refresh. All retain the original physical repeat. The decoded 11 normal and roughness WebP pairs equal the native source pixels exactly.

The combined 44-key index contains 40 distinct decoded normal maps. The only shared pairs are earth and its terrain tint, timber cuts and their grey variant, fired and smoked clay, and the old wall surface across the splash line. None includes a refreshed field. The 43 game chains exclude the terrain tint. Material approval still needs a check that the intended renderer actually loads the refreshed hashes.

## Compression

Each regenerated sheet has 12 colour and 12 normal levels from 2048 to 1 px. All mip masks, angular errors and motion measurements come from the same BC3 audit as the 43 existing site materials. Here the compressor stays fixed while the authored fields change. The last two columns measure the error of the basic and refined BC1 encoder against the same refreshed colour field. They include every level, weighted by pixels.

| Material | Old angular RMS ° | New angular RMS ° | New native p95 ° | Browser RGB RMS | Raw BC1 RMS | Refined BC1 RMS |
|---|---:|---:|---:|---:|---:|---:|
| freestone | 2.9315 | 2.3726 | 4.2848 | 1.5102 | 2.6494 | 2.3188 |
| ivory | 2.9315 | 2.0188 | 3.6870 | 1.5319 | 3.0824 | 2.5504 |
| basalt | 3.0845 | 2.7657 | 4.8884 | 1.3130 | 2.3860 | 2.1201 |
| moss | 2.8636 | 5.2885 | 9.7136 | 2.9394 | 4.4428 | 3.4553 |
| leaf | 2.3923 | 0.7473 | 1.2384 | 1.5876 | 2.4379 | 2.3303 |
| ashlar | 3.9219 | 3.8789 | 6.9420 | 1.5923 | 2.7419 | 2.4689 |
| flags | 4.4454 | 4.3899 | 7.8015 | 1.6777 | 2.8355 | 2.4972 |
| madder | 1.5403 | 2.3496 | 4.0286 | 1.8779 | 3.4136 | 2.2434 |
| shadow | 1.3500 | 0.8885 | 1.4864 | 0.8278 | 3.1846 | 3.1846 |
| glaze | 0.9799 | 0.5478 | 0.8089 | 0.9968 | 1.8502 | 1.8493 |
| amber | 1.0259 | 0.5487 | 0.8192 | 1.3521 | 2.3942 | 2.3523 |

Replacing 11 of 43 site chains changes angular RMS from 4.1505° to 4.1590° across 408,245,575 texels. Mask RMS falls from 1.0159 to 1.0079 byte units. Nine materials have lower angular error. The more textured moss and woven madder have higher error. For the eight fields also measured under cuts146, identical source and colour hashes with the old refiner confirm all eight now have lower angular RMS at native resolution.

- Current 11-field replay, 132 levels and 61,516,455 texels, sRGB RMS 2.929508 → 2.526299 (−13.8%) and linear RMS 0.010086 → 0.008656 (−14.2%).
- Historical 45-chain comparison, 550 levels and 419,430,385 texels, sRGB RMS 3.107623 → 2.462577 (−20.8%) and linear RMS 0.010688 → 0.007836 (−26.7%).

The historical comparison includes the previous 43 site materials and the optional leafcards and steptile sheets. All 33 regenerated PNG hashes differ from that run. Its percentages apply to the earlier inputs.

## Safeguards

[Receipt test](test_fields.py) runs against G with REFRESH_DIR set to the complete stock_refresh report directory and SITE set to the prepared site. It checks report membership, declared sharing, native and browser channels, physical scales, tool versions, block budgets, every mip and sample counts. [Negative controls](control.log) reject a missing key, a shared borrowed normal, a stale source hash, a missing level, a bad BC1 tail length and a stale refiner.

In a larger build, fingerprint base_fields.py, material_cuts.py, surface_core.py and mossbed.py in the top-level receipt so a later recipe edit invalidates the affected comparisons. Keep the current all-site duplicate preflight. Selecting a single repair on a stale site can leave unrelated duplicate families, which rightly prevents a whole-site pass.

## Raking-light comparison

[Compression pairs](Compression.png) are computed directly from the two source fields and the actual BC1 and BC3 payloads. They are offline material diagnostics. Each row covers the 2048, 1024 or 512 px level. For each mip I chose the 256 × 256 patch with highest mean squared XY normal component among non-overlapping candidate patches, then the largest RGB RMS difference over eight directional key angles. The light sits 25.6° above the plane with ambient fill. The left image in each pair uses ideal linear source filtering. The right image uses decoded compressed colour, normals and specular alpha at the identical angle. No spatial texture filtering, occlusion, motion or engine timing is implied.

The clustered moss retains fine leaves with slightly rougher outlines. The red madder weave remains legible at the two highest levels and softens along the finer threads at 512 px. Across the three patches the largest RGB RMS was 5.85 codes on moss and 2.97 on madder. [Patch measurements](probe.log) include crop coordinates and light angles. Of the 55 sampled inter-material slope correlations the largest magnitude was 0.321 on ashlar and flags, which share a stone substrate but have different bond layouts. The next largest magnitude was 0.063. See [slope correlations](slopes.json) and [the recipe and tool digests at replay](producer.json).

The generator and compression checks support a scoped handoff. The wall returns, filtered leafcards, remaining carved shadow edges and sign bevels in motion need their own evidence. The isolated receipt has kept=false so it does not establish which files are installed.
