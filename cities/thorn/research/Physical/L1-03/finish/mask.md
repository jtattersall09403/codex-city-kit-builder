# Optional cutout foliage · mip and silhouette test

21 December 2026 · L1-03 · game profile

**Keep the current opaque canopy and paddy stock.** The optional card sheet passes the encoder threshold test. It loses distinct sprigs at coarse resolution. In particular, a forced 4 × 4 sheet opens the woodland crowns and removes nearly half the visible card pixels. Verify which levels the engine actually samples at each switch before considering the card variant.

![Rows in pairs show near and far saltrice, Hist and the second dry crown, with foliage in green and branches in brown](mask.jpg)

Read the columns left to right. The first is the original mask, then mip 5 before and after BC3 compression, then decoded mips 7 and 9. At mip 5 the two treatments preserve the forks of the rice shoots and the drooping fringe beneath the Hist. At mip 7 gaps merge and the second dry crown fills into broader strips. At mip 9 the lateral branches show through, particularly on the distant dry crown. The widely separated green strips on the rice obscure the original shape of the leaves.

## Measurement

Rebuild the optional sheet inside a temporary directory using the production leaf bindings and compressor. Capture the incoming eight-bit mask at each level immediately before alpha index selection. Compare every GREATER 127 decision with the corresponding decoded DXT5 texel. Across the 12 levels, all **5,592,405** decisions agree, including the 4,194,304 native texels. The native alpha hash matches the previous leaf orientation survey. The last 1 × 1 source texel is already below threshold.

The [receipt](mask.json) binds the encoder, camera code, opaque survey, sheet, native alpha, DDS and trial geometry. Each of the five marsh crowns, the Hist and the saltrice patch uses the same eye, aim and lens across both geometry cuts and all mask levels. Compare one oblique from above, another from below, and both polar views. Include opaque branches, keep both faces and advance through rejected hits. Every trial shares the original collision and sockets.

| Forced level | Width | Source card pixels | Decoded card pixels | Decoded share of native | Solid to sky / sky to solid at this level |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 2048 | 117,925 | 117,924 | 100.00% | 12 / 12 |
| 3 | 256 | 117,918 | 117,928 | 100.00% | 92 / 106 |
| 5 | 64 | 116,641 | 116,808 | 99.05% | 345 / 490 |
| 6 | 32 | 113,077 | 113,396 | 96.16% | 555 / 864 |
| 7 | 16 | 110,152 | 108,466 | 91.98% | 2,212 / 633 |
| 8 | 8 | 108,086 | 110,226 | 93.47% | 268 / 2,341 |
| 9 | 4 | 62,771 | 60,745 | 51.51% | 5,869 / 3,987 |
| 10 | 2 | 2,531 | 2,873 | 2.44% | 77 / 410 |
| 11 | 1 | 0 | 0 | 0.00% | 0 / 0 |

Each level compares 56 views at 160 × 120. The sheet replays the first view of three keys at twice the resolution. Counts are totals of first visible cards. Equal totals can hide changes in the outline. For instance, mip 8 loses 20,464 occupied pixels to sky and gains 13,113 over native, including all supporting geometry. The last table column compares the same mip immediately before and after compression. Bilinear interpolation at fractional UVs can cross 127.5 even where the discrete texel decisions all match. The receipt also counts depth changes exceeding 1 mm on jointly covered rays.

These are forced single-level stress views. Actual screen size, anisotropic filtering, trilinear transitions, card shading, shadow rejection and Skyrim visibility still need separate measurements. The findings apply only to the optional card trial. The trial leaves the site atlas and its permanent material index unchanged.

## Reproduce

From the checkout, after preparing the opaque Thorn game build, use a fresh output directory.

~~~sh
python tests/test_thorn_mask.py
cd work/Thorn
OPENBLAS_NUM_THREADS=1 KIT_PROFILE=game python src/mask_trial.py Review/CardTrial
~~~

Three tests cover moved coverage with equal counts, mismatched mask dimensions and a second visible layer.
