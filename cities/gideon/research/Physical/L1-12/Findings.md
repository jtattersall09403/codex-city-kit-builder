# Skyrim SE texture survey

All 43 game materials cover 526 mip levels and 408,245,575 texels per role. Each temporary diffuse and normal pair matched its bake receipt. The historical files matched the source hashes and decoded measurements from the preceding survey. 0 historical materials carried current transfer receipts. The source site was left untouched.

The total compressed payload is 612,370,104 bytes, or 584.00 MiB. This excludes headers, allocation padding and streaming. Only the current material's game textures were staged at any time. The proposed DDS bytes were discarded after verification.

| All-mip error metric | Historical | Current | Materials improved | Mips worse |
| --- | ---: | ---: | ---: | ---: |
| Diffuse sRGB, codes | 3.121770 | 2.465756 | 42 | 0 |
| Linear colour | 0.010774 | 0.007880 | 42 | 0 |
| Normal angle, ° | 4.170650 | 4.150534 | 43 | 0 |
| Specular mask, codes | 3.153271 | 1.015931 | 43 | 4 |
| Highlight | 0.012161 | 0.010713 | 43 | 4 |
| Highlight step | 0.004358 | 0.003928 | 43 | 2 |

Rows use root mean square error across all texels or the matched 3,921,223 motion samples in each directional sweep. The sRGB metric compares rounded byte targets. The linear metric uses unrounded local intensities. The highlight model measures an isolated gloss lobe and excludes engine filtering, shadows and timing.

## Exceptions by mip

- Specular mask, codes had 4 higher-error levels. The largest increase was 0.6123724 on straw at 4×4.
- Highlight had 4 higher-error levels. The largest increase was 0.0001255745 on shadow at 32×32.
- Highlight step had 2 higher-error levels. The largest increase was 3.486188e-06 on shadow at 32×32.

## Per-material comparisons

| Native pair | Colour codes | Degrees | Specular codes | Highlight step |
| --- | ---: | ---: | ---: | ---: |
| amber | 3.43458 → 2.43152 | 1.33637 → 1.02590 | 7.04386 → 1.45226 | 0.00398 → 0.00278 |
| ashlar | 2.74669 → 2.47163 | 3.96104 → 3.92194 | 2.59441 → 0.71577 | 0.00040 → 0.00035 |
| basalt | 2.26919 → 2.18475 | 3.11011 → 3.08450 | 4.42619 → 1.01944 | 0.00129 → 0.00117 |
| brick | 3.46067 → 2.51003 | 6.19433 → 6.17926 | 1.26439 → 0.63559 | 0.00027 → 0.00025 |
| brocade | 4.63258 → 3.33733 | 3.70679 → 3.70603 | 3.06216 → 0.74374 | 0.00035 → 0.00032 |
| bronze | 4.11506 → 2.62561 | 2.12621 → 1.99480 | 4.07703 → 1.51316 | 0.01118 → 0.00981 |
| cedar | 4.55424 → 3.53968 | 3.20398 → 3.20329 | 1.62079 → 0.66626 | 0.00052 → 0.00049 |
| clay | 2.68197 → 2.32290 | 2.76224 → 2.76074 | 2.29780 → 0.93309 | 0.00115 → 0.00110 |
| cord | 2.80786 → 2.27135 | 6.29666 → 6.29666 | 2.78468 → 0.75191 | 0.00047 → 0.00045 |
| damp | 2.08365 → 1.98732 | 4.65643 → 4.65209 | 3.32142 → 1.23608 | 0.00350 → 0.00335 |
| drift | 3.70861 → 3.01041 | 3.33986 → 3.33925 | 1.56536 → 0.64598 | 0.00023 → 0.00021 |
| earth | 2.44634 → 2.29399 | 2.90585 → 2.86358 | 2.01409 → 0.62938 | 0.00011 → 0.00008 |
| endgrain | 3.50785 → 2.72466 | 6.10400 → 6.10371 | 1.11075 → 0.59553 | 0.00022 → 0.00022 |
| fired | 2.43893 → 2.13214 | 3.66540 → 3.66178 | 2.24774 → 0.91841 | 0.00059 → 0.00055 |
| flags | 2.84831 → 2.50421 | 4.47306 → 4.44537 | 4.12988 → 0.97562 | 0.00117 → 0.00106 |
| freestone | 2.70607 → 2.39294 | 2.96989 → 2.93147 | 3.06246 → 0.79013 | 0.00049 → 0.00043 |
| glaze | 2.09496 → 1.99530 | 1.32082 → 0.97994 | 6.96260 → 1.43710 | 0.00794 → 0.00572 |
| greycross | 2.77320 → 2.37222 | 6.10400 → 6.10371 | 1.11921 → 0.59713 | 0.00022 → 0.00022 |
| greyoak | 2.65020 → 2.27263 | 3.38378 → 3.38325 | 1.75906 → 0.69017 | 0.00038 → 0.00035 |
| iron | 2.57277 → 2.23000 | 2.80755 → 2.77959 | 4.68257 → 1.74154 | 0.00610 → 0.00583 |
| ivory | 3.31882 → 2.67700 | 2.96989 → 2.93147 | 3.06495 → 0.79203 | 0.00049 → 0.00043 |
| leaf | 2.65009 → 2.44088 | 2.47355 → 2.39235 | 6.15737 → 1.31421 | 0.00168 → 0.00138 |
| lozenge | 9.45305 → 4.01006 | 3.21364 → 3.21023 | 3.17935 → 0.77970 | 0.00062 → 0.00058 |
| madder | 2.56387 → 2.34621 | 1.72366 → 1.54034 | 3.04676 → 0.76589 | 0.00022 → 0.00015 |
| moss | 3.09721 → 2.62069 | 2.90585 → 2.86358 | 1.62344 → 0.58271 | 0.00010 → 0.00008 |
| oak | 3.50755 → 2.75169 | 3.31372 → 3.31319 | 1.66789 → 0.67484 | 0.00037 → 0.00034 |
| ochre | 2.97371 → 2.38845 | 4.12640 → 4.09345 | 1.36887 → 0.65813 | 0.00033 → 0.00030 |
| oldstone | 2.34482 → 2.13162 | 3.91560 → 3.89799 | 1.43612 → 0.67433 | 0.00044 → 0.00040 |
| patina | 2.77061 → 2.36959 | 3.11528 → 3.10554 | 5.43857 → 1.19289 | 0.00117 → 0.00106 |
| plaster | 3.13935 → 2.56655 | 3.39744 → 3.35512 | 1.40038 → 0.66558 | 0.00031 → 0.00028 |
| quarry | 2.30818 → 2.10995 | 1.76856 → 1.41677 | 4.83849 → 1.19943 | 0.01012 → 0.00771 |
| rush | 2.99412 → 2.46551 | 3.81231 → 3.81229 | 2.29882 → 0.61763 | 0.00028 → 0.00026 |
| setts | 2.64024 → 2.32098 | 6.80083 → 6.79499 | 5.12260 → 1.73728 | 0.01427 → 0.01384 |
| shadow | 2.74387 → 2.74387 | 1.55675 → 1.34996 | 1.38548 → 0.53572 | 0.00003 → 0.00002 |
| signpaint | 5.36071 → 3.67734 | 2.10655 → 2.08417 | 1.36462 → 0.59752 | 0.00027 → 0.00023 |
| smoked | 2.18489 → 2.04367 | 3.66540 → 3.66178 | 2.24331 → 0.91738 | 0.00059 → 0.00055 |
| splash | 2.08833 → 2.00147 | 3.89292 → 3.87511 | 2.99089 → 1.12893 | 0.00320 → 0.00300 |
| straw | 3.92427 → 3.17605 | 3.69479 → 3.69466 | 2.90746 → 0.76600 | 0.00029 → 0.00026 |
| umber | 2.33591 → 2.21106 | 2.75063 → 2.74909 | 2.31725 → 0.94244 | 0.00116 → 0.00110 |
| wash | 2.71297 → 2.36635 | 5.73025 → 5.72015 | 3.68785 → 1.31423 | 0.00853 → 0.00811 |
| wet | 3.27083 → 2.58642 | 2.73493 → 2.68497 | 3.27901 → 1.24074 | 0.01156 → 0.01074 |
| wicker | 4.30631 → 3.20687 | 5.15249 → 5.15247 | 3.74589 → 0.92405 | 0.00081 → 0.00078 |
| worn | 3.13305 → 2.49995 | 4.52053 → 4.51842 | 3.90565 → 1.44729 | 0.00239 → 0.00229 |

## Optional stock sheets

- leafcards had a previous gate result of “leafcards_n.dds recipe changed”. The verified pair differs on 0 of two hashes. Measured compressed payload is 11,184,864 bytes.
  Native cutout occupancy was 1,532,018 pixels. The base texture changed 0 threshold decisions. Filtered coverage changed 0 threshold decisions across all levels relative to the encoder targets.
- steptile had a previous gate result of “steptile_n.dds recipe changed”. The verified pair differs on 2 of two hashes. Measured compressed payload is 8,388,648 bytes.

The amber control used the game exporter command directly. The two hashes and fingerprints matched the rolling record. A second run preserved file modification times. Flipping the last byte of either DDS caused the verification command to fail independently. Restoring the original bytes returned a clean result. See cli.json.
