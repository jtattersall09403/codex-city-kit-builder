# Fort Thornmoth — side-aware world LOD repair · 21 Dec 2026

**Detached measured physical trial, grade unchanged.** This follows the [first world LOD correction](../world-lod/README.md). That correction restored apertures and a visible wet base but side silhouettes on the curtain fell to 80.9% IoU and the wet-band seam remained visible. It has been retained as evidence. The fort's placed terrain, native devices and actual game runtime remain outside this trial.

| Actual mid source | Previous world candidate | Revised NIF-readback world candidate |
|---|---|---|
| ![Actual mid](actual-mid-end.jpg) | ![Earlier candidate](prior-lod4-end.jpg) | ![Revised candidate](candidate-lod4-end.jpg) |

The actual side profile has a recessed shoulder, narrow wall shaft, projecting cap and crenel gaps. A single full-depth front projection inflated the side and turned vertical stains across the end faces. The repair uses the actual mid triangle union projected from the side and measured every 30 mm in height, simplifies the two depth curves, and uses a common piecewise-linear envelope for mating structural material bands. Bands share exact contours. Gate parapet and merlon plan projections are now separate, retaining the actual raised shoulders and open central deck. The Watch timber hoarding receives its own measured depth and end-projected sloped roof. End-face UV orientation follows gravity. Slit relief, close trim and individual small masonry features remain the responsibility of the near/mid cuts.

The world stock is only a passive visual stand-in. The prior/current actual near and mid binary streams and full atlas JSON have identical SHA256, confirming unchanged source geometry, collision boxes, attached lights, sockets and independent stock rows. [Source equality](physical-source-equality.sha256).

## Fresh generated study, matched visual development

![Generated target](study.jpg)

The targeted end-view study used exactly the frozen actual mid end and oblique pictures, the previous unsuccessful LOD end image, [rain-inlet](../../../../concepts/rain-inlet.png) for fort identity and [day-market](../../../../concepts/day-market.png) for daylight humidity. [Prompt and hashes](study.txt). The study intentionally preserves actual geometry and creates coarse vertical moisture streaks, softened profile details and stronger moss. Its fine slit, quoins and masonry trim remain visible; the candidate omits them on this world tier.

Both twelve-cell correspondence archives generated and verified, with every native pair explicitly opened at actual source resolution (24 checks). Sky-only cells D1/D2/D3 have no architectural content; clipped feature edges in A1–C1 and A3–C3 are genuine partial silhouettes. B2 and C2 show the most informative detail. Grey isolates geometry/contours. Texture shows the restored wet band and vertical dirt direction. World UV remains coarser (some side stone courses visibly larger than actual mid); this is an outstanding appearance limitation at close deliberately forced world cuts. Thin horizontal lines in grey at depth contour changes remain visible; direct independent dense rays found no missing wet-band surfaces in the tested interior area.

| Row | Textured | Grey |
| --- | --- | --- |
| 1 | [A1–D1](textured-row-1.jpg) | [A1–D1](grey-row-1.jpg) |
| 2 | [A2–D2](textured-row-2.jpg) | [A2–D2](grey-row-2.jpg) |
| 3 | [A3–D3](textured-row-3.jpg) | [A3–D3](grey-row-3.jpg) |

[Textured assignments](matches-textured.json) · [manifest](textured-pair-manifest.json) · [grey assignments](matches-grey.json) · [manifest](grey-pair-manifest.json). Full native and enlarged archive checksums preserved; source full images and reproducible crop maps retained. No duplicate archive binaries.

Also inspected actual source and candidate [end grey](candidate-lod4-end-grey.jpg), [mid end grey](actual-mid-end-grey.jpg), [oblique mid](actual-mid-oblique.jpg), [candidate oblique](candidate-lod4-oblique.jpg) and [oblique grey](candidate-lod4-oblique-grey.jpg). The camera foreshortens the separated stock displays and hides part of the narrow bay behind the gate. The full local fort actual NIF-readback [same primary camera](fort-primary-textured.jpg) and [grey](fort-primary-grey.jpg) preserve gate openings, separated crowns, extended curtain wet bases and joined massing. [Held-back](fort-heldback.jpg) and [far same camera/lens](fort-far.jpg) provide actual alternate and distance checks against the prior trial's full renders. Both new LOD cuts have exactly identical byte hashes, so no duplicate LOD8 frame is retained.

## Measured acceptance results

[Decoded NIF proof](receipt.json) includes all 12 NIF hashes, material shape counts, bounds, UV and independent real corner projections. Both cuts currently choose the same measured profile option (12 directions, depth 3). The first finer side-aware candidate was rejected at 10,407 triangles against 9,327 cap, and the earliest trial ([source](profile-depth-trial1.py), [policy](policy-depth-trial1.json), [measurements](try.log)) retained a 92.1% Watch side profile. Separated parapets, measured hood projection and reduced contour knot count resolved this. [Updated intermediate measurements](try2.log).

| Stock | Tris each cut | Side IoU | Front IoU | Plan IoU |
| --- | ---: | ---: | ---: | ---: |
| MothBay | 200 | 98.88% | 99.68% | 97.63% |
| MothReturn | 167 | 97.98% | 99.62% | 97.62% |
| MothTower | 467 | 99.10% | 99.40% | 99.95% |
| MothWatch | 927 | 98.52% | 99.11% | 99.58% |
| MothEast | 397 | 98.00% | 99.21% | 99.75% |
| MothWater | 327 | 97.84% | 99.06% | 99.58% |

- Six source variants, 12 actual NIFs; the same actual normalized source and decoder. 7,482 measured gate aperture points across both cuts, all clear.
- Actual crown footprint ray test: 7,200 source-supported interior crown points across both cuts, 0 newly unsupported (render-surface bearing only); largest MothWatch support depth displacement 0.173 m, remaining stock approximately 23 mm or less. See [Crown bearing and wet alignment checks](crown-bearing.json).
- 474,359 rays along both front and side across wet material joins, 2.5 mm vertical sampling, 70 mm inboard of actual silhouettes: all corresponding source hits still hit candidate. No lost faces in that tested area.
- 9,055 triangles in conservative one-block detached fort, both modular/packed planned cuts. LOD4 cap 9,327; margin 272 (2.9% cap). LOD8 cap 14,263; margin 5,208 (36.5% cap). Only 230,277 bytes unique six masonry meshes per world cut. Identical cuts: further LOD8 optimization due.
- MothBar separate native-reference group and explicit world LOD exclusion in the staged candidate policy. No native activation/runtime claim.
- Four profile tests and all 27 pack tests, including real compiled writer, passed. Six genuine Gideon stock generators compared to the original k-DOP implementation across 66 actual default variants, all exact arrays. [Comparison receipt](gideon-default.json). Default absent opt-in code path remains unchanged.

## Next concrete work

Retain the measured front/side silhouette and material continuity. Test an explicit coarser LOD8 contour policy; acceptance >99% front and >95% side at the same apertures/crown points and wet-band ray checks, fewer triangles than LOD4, no altered source or default Gideon arrays. Then examine world texture atlas scale on forced side view and within a truly placed full combined city/fort packing stage. World candidate policy remains deliberately **inactive** in city pack.json until all block costs, actual packed references, source and native function checks are reviewed. Need actual DynDOLOD atlasing, engine distance transitions, placement and runtime. Physical L1 score remains unchanged.

## Reproduce

Prepare the Thorn/game profile and material cache, original Argonia checkout and the normal compiled Skyrim NIF writer. Run at the workshop root; targets/skyrim-se must precede the prepared work source on PYTHONPATH. Use new empty output directories.

    C=cities/thorn/workshop/construction
    E=cities/thorn/research/Physical/fort-stock/world-lod-side
    P=cities/thorn/research/Physical/fort-stock/world-lod
    export PYTHONPATH=targets/skyrim-se:work/Thorn/src:/path/to/skyrim-argonia
    python "$C/fort_world_trial.py" --out /tmp/fort-side-new --policy "$E/policy.json" --writer work/scratch/nifwrite --prior "$P/prior-objectlod.py"
    python "$C/fort_world_side_check.py" --proof /tmp/fort-side-new --policy "$E/policy.json"
    python "$C/fort_world_side_views.py" --proof /tmp/fort-side-new --out /tmp/fort-side-views
    PYTHONPATH=targets/skyrim-se:work/Gideon/src python "$C/fort_world_default_check.py" --out /tmp/gideon-side-default --prior "$P/prior-objectlod.py"

For exact prior candidate reconstruction, the first world LOD evidence's prior policy has no side groups or parapet keys; use the recorded original operators and frozen receipt. Add --old /path/to/prior-actual-proof to the side views command if that proof has been reconstructed. From the evidence folder, the workshop correspondence tool accepts study.jpg and matches-textured.json or matches-grey.json; regenerate full archives in new temporary directories and verify them. All measured binary outputs and large intermediate atlases stay as reproducible local products.
