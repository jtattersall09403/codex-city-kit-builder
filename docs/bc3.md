# Tangent normals and polish in Skyrim SE BC3 maps

Run the audit in a prepared city with Python, NumPy and Pillow. Use the repository's kits/materials/finish.py or the prepared src/finish.py that corresponds to the export. The commands below assume the repository layout.

```sh
python tools/bc3_audit.py work/Gideon --out audit.json
python tools/bc3_audit.py work/Gideon --only setts wash --blocks 32 --out paving.json
python -m unittest discover -s tests -p test_bc3_audit.py -v
```

Use `--dds DIRECTORY` to supply an alternative flat directory of *_n.dds files. The default is Data/textures/Argonia/Gideon under the prepared city. Each DDS must contain a single complete square power-of-two DXT5 chain. The audit checks every material in materials/index.json. It records silt as skipped if no silt DDS was emitted. Explicit requests for a missing texture fail. Output includes the material profile and SHA-256 for all three files per material. It leaves existing outputs untouched.

## How to read a result

The reference starts from native PNG normals with the profile's normal gain and one game green-channel flip. The roughness PNG determines the target specular mask. Averages of the original unit vectors retain the lost slope variance for the exporter's mip gloss attenuation. Pillow decodes every DDS level separately through 1×1. Overall and per-group angles compare normalized vectors in degrees. Mask RMS compares byte values. The measurements include quantization to the export representation.

Phase indices are [y mod 4][x mod 4]. Each of the 16 positions inside a BC3 block has its own count and statistics. Tilt bins use the reference normal's angle from tangent-space +Z. A zero-count group reports only its count. No extrapolation is used for partial tail blocks.

Motion uses identical deterministic subsets of complete blocks for both inputs. Each material and mip gets up to 32 blocks per axis by default. Two orthogonal 25-position eye sweeps compare an unoccluded Blinn highlight at each sampled texel. The first runs from x = −2.4 to +2.4 m at y = −2.8 m and z = 1.65 m with a lamp at (0.35, 2.8, 1.95) m. The second exchanges X and Y. The response is profile strength × mask/255 × max(N · H, 0) raised to the profile gloss exponent on the dot product. Step error is the RMS difference in consecutive intensity changes. These are fixed-texel diagnostics. Real viewing includes texture filtering, shadows, scene lighting and motion across texels. Game rendering and frame times remain unmeasured.

## Snapshot

The existing exports in bc3_all.json.gz have 10 native 4096 maps and 33 native 2048 maps, 526 levels, 408,245,575 measured texels and 3,921,223 movement samples. The scan took 120.14 seconds on one CPU. All 129 source and export hashes and 43 profiles were rechecked. The exports predate the updated specular-mask encoder.

At full resolution, wet setts led angular p95 at 12.201°, followed by endgrain and greycross at 11.510°. The setts lower-right phase alone measured 15.185° and phase [1][1] measured 9.552°. The 0–15° slopes account for 10,090,733 texels with p95 error 6.130°. Steep slopes above 50° cover 1,365,015 texels with p95 error 19.236°. Across all levels the highest p95 occurs on setts mip 2 at 21.605°, followed by brick mip 2 at 20.278°. The full-resolution alpha leaders were amber at 7.562 codes, glaze at 7.456 and leaf at 6.531.

## Fresh in-memory exports

bc3_fresh.json.gz contains seven complete normal chains measured after rerunning the prepared dds.emit and normalblocks.cpp encoder in memory. Angular p95 was unchanged for all 86 levels. Mask RMS dropped on 68 levels and stayed equal on the others. The larger of the two response RMS errors dropped on 65 levels and the larger step error dropped on 66 levels. The small step increases on setts mips 1 and 2 warrant checking wet highlights in motion in the engine. The updated encoder preserves texture size and lowers the mask error without changing the normal p95.

| Material | Mip | Alpha RMS, old → fresh | Highlight RMS, old → fresh | Step RMS, old → fresh |
| --- | --- | --- | --- | --- |
| setts | 0 | 3.024 → 1.128 | 0.042881 → 0.042801 | 0.015064 → 0.015061 |
| setts | 1 | 7.478 → 2.530 | 0.049948 → 0.049737 | 0.017661 → 0.017712 |
| setts | 2 | 11.153 → 3.540 | 0.047284 → 0.046202 | 0.016887 → 0.016897 |
| setts | 4 | 15.155 → 4.414 | 0.032161 → 0.027459 | 0.011506 → 0.010925 |
| setts | 5 | 17.065 → 4.822 | 0.031897 → 0.024485 | 0.010941 → 0.009803 |
| wash | 0 | 2.380 → 0.946 | 0.027894 → 0.027789 | 0.008729 → 0.008719 |
| glaze | 0 | 7.456 → 1.379 | 0.020113 → 0.018109 | 0.009779 → 0.009391 |
| amber | 0 | 7.562 → 1.406 | 0.014356 → 0.011051 | 0.004966 → 0.004446 |
| oak | 0 | 1.544 → 0.635 | 0.003264 → 0.003080 | 0.000475 → 0.000465 |
| greycross | 0 | 1.123 → 0.589 | 0.002387 → 0.002287 | 0.000311 → 0.000309 |
| quarry | 0 | 3.836 → 0.871 | 0.022849 → 0.022664 | 0.011710 → 0.011689 |
