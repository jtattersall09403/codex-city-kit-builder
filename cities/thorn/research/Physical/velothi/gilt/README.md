# Velothi crown: lapped gilt sheet and masonry detail — 21 December 2026

**Detached physical L1-01 experiment; no subject grade.** The earlier blue-crown/broad-crown prototype ([previous comparison](../README.md)) has been developed at the same dimensions with real stepped roof courses, rounded gilt rib feet, a lifted frieze and relief at the low masonry and flank. The original apertures and foundation dimensions remain.

[Fresh generated study](study.png) · [Actual near](front-near.jpg) · [Matching grey](front-grey.jpg) · [Forced mid, same lens](front-mid.jpg)

![Actual near rendering of trial shrines](front-near.jpg)

The image generator was conditioned on the approved city overview and merchants view, the earlier generated study and actual front. The requested design was the same pair of measured regional Velothi stone pavilions, one blue glazed crown with restrained gilt meridians and one broad aged gold crown, roof sheet laps, rounded feet, warm weathered metal, diamond flank relief without heraldry, tall stone openings, physical low carved courses and worn plinths. Original inputs are identified by [digests](source-digests.json).

## Repeated improvement

* [Over-budget first result](front-overbudget.jpg) and [measurement](overbudget.json): 101,565 near triangles / 28,022 mid for the pair, visually checkerlike contrasting low wall blocks. The cause was use of generic fine angular turned stock for dozens of small fittings. A bounded angular sag-error turn is now local to these fittings. Restored continuous old stone at the base, recessed low joints and darkened the gold stock. The final pair uses 46,143 / 28,510 near/mid triangles including the fixture deck, lamps and ledges.
* Actual close [human-height opening](head-near.jpg), [grey](head-grey.jpg); [roof oblique](roof-near.jpg), [grey](roof-grey.jpg); [held-back reverse](reverse-near.jpg), [grey](reverse-grey.jpg). There are eight formed overlapping courses, cap lip/rib bearings and rounded collars; opening bevels continue to need correction.
* Reuse in taller blue variant [near](tall-near.jpg), [grey](tall-grey.jpg), [mid](tall-mid.jpg) and another **gold** radius [near](gold-tall-near.jpg), [grey](gold-tall-grey.jpg), [mid](gold-tall-mid.jpg). There is no extra texture stock per radius. Tall shafts retain large plain expanses; both forms need contextual stone cornices and distinct district programme.

| Form (radius m / shaft height m) | Near triangles | Mid triangles | Collision triangles |
|---|---:|---:|---:|
| Blue (2 / 6) | 20,321 | 13,421 | 3,360 |
| Gold (2.937755 / 4.8) | 21,982 | 14,373 | 4,188 |
| Tall blue (3.3 / 9.1) | 25,577 | 15,841 | 6,000 |
| Tall gold (3.3 / 7.1) | 24,165 | 15,085 | 5,328 |

All four variants in near, mid and collision streams: three offset actor paths pass from low approach through thresholds, 207 support rays and 54 step rays each, 289 roof-cover rays; no loss of roof coverage. Maximum near/mid roof elevation difference 15.2 mm. Near/collision roof difference 95th percentile ≤62.4 mm; maximum 0.535 m at the deliberately uncollided ornamental spike, roof not a walkable terrace. See [geometry and camera receipt](receipt.json).

## Measured finish and native export

The new opt-in gilt sheet uses a dedicated muted warm alloy tint and a shallow hammer field at one metre UV scale. The gilt.py recipe uses the reusable bronze hammer operation, with a distinct final material. Its material index is [1,123,.161] (scale metres, stock specular, std relief mm). Actual source diffuse and normal 2048² RGB, roughness 2048² L; quantiles of calculated roughness .391/.457/.576. finish.check_roughness('gilt') checks the current generated roughness against the native colour and normal. The ordinary bake selects it through Thorn's materialRecipes, leaving earlier Gideon stock generation unchanged. Both crown surfaces and their small trim reuse the exact finish.

Actual Skyrim SE source writer compiled and emitted detached NIFs for all four variants at both cuts, then decoded visual and collision records and checked position, normals, UV orientation and repeat offsets, shape counts and material shader policy. Ten material shapes per variant in each cut. Near collision triangle totals match the table, exported mid has intentionally no collision. Shader readback for gilt checks gloss 52, specular strength .9 and warm colour (1,.82,.52); no change to other materials' specular colours. Detailed [native NIF readback](nif-readback.json). Exact native texture names and material assignment are bound by the existing writer and decoder, including the shared textures/Argonia/Gideon path. Existing site export uses this shared material namespace; the transfer must bind the new gilt stock under that path or use a coordinated namespace migration. Exported size for the four variants together is near 4,048,662 bytes, mid 2,945,344 bytes; actual per-piece sizes in the receipt.

Actual Skyrim BC1 diffuse / BC3 normal+specular alpha DDS mip-chain readback using the stock encoder and colour/normal audits. At level zero, sRGB RMS 2.52 byte, linear RMS .00824, 95th byte error 5; normal angular error p95 2.19°, normal-alpha RMS 1.39 byte. Actual complete 12-mip additional compressed file storage 8,388,904 bytes (2,796,344 diffuse + 5,592,560 normal/spec). One reusable texture pair for the four variants; storage size estimates full mip resident bytes, not measured engine allocations or frames. [Native compressed texture, dimensions, hashes and channel readback](dds-readback.json). Generated textures and detached NIFs are not stored in the source repository; reproduce with the recipe and writer.

## Native correspondence

All twelve study cells were individually opened and compared at native crop scale in both passes. Both repository correspondence archives passed checksum verification; 11 matched, one missing (C2 flank lozenge unavailable on the short broad form without intrusion). Original frames, exact maps, checksums and source digests preserve reproducibility without duplicated uncompressed archives.

[Row 1](row-1.jpg) · [Row 2](row-2.jpg) · [Row 3](row-3.jpg) · [Textured map](matches.json) · [Grey map](matches-grey.json) · [Textured archive manifest](textured-pair-manifest.json) · [Grey archive manifest](grey-pair-manifest.json)

* A1: true lapped shoulders and rib cuffs evident in both passes; sheet laps and stud marks insufficient in diffuse.
* B1: warm apex and modeled foot present, but rib profiles and lobe shapes need refining.
* C1: the gold sheet replaces orange copper; its diffuse preview remains matte and uneven, with too little sheet seam definition. Native reflectance has an actual exported warm specular response; in-engine sheen remains unverified.
* D1: raised meridian and decorated frieze visible, the cap courses need clearer formed edges and fine fixings.
* A2: actual uninscribed relief, arch and vents; sufficient basic structure, no lancet tracery, thin dark trim seams and insufficient wall relief.
* B2: lozenge exists and visible in both passes; study has more carved depth and less uniform blocks. Built arch points retain a flat edge and dark thin lines.
* C2: missing lozenge at short broad shaft. Door and openings still exist; preserve their working clearance for the next layout-aware carving pass.
* D2: opening and interior ledge present, mismatched relative to the requested carved wall niche. Arch annulus blocks need more convincing bevels.
* A3: supported actual steps, but study much deeper molded feet and stone edge relief.
* B3: newer low masonry courses real in grey; contrast restrained in texture; still insufficient moisture transition and rough join between the two materials.
* C3: support and threshold maintained; recessed joints are too sparse and small, plain altar pending programme.
* D3: new low block joints, footing and lamp; plinth courses and water staining remain too shallow. Street plane is a fixture, not an authored plaza.

## Reproduction and next test

Run normal Thorn site preparation and material bake with the opt-in recipe. Incremental bake on an already prepared work folder:

    REPO="$PWD"
    (cd work/Thorn && python src/gilt.py)
    export PYTHONPATH="$REPO/kits/thornmarsh:$REPO/work/Thorn/src:$REPO/tools:$REPO/tests"
    export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
    export SOIL_PLAN="$REPO/cities/thorn/soil.json"
    python tests/test_velothi_crown.py
    python cities/thorn/workshop/construction/velothi_review.py --out /tmp/velothi-gilt-views
    cd cities/thorn/research/Physical/velothi/gilt
    python "$REPO/review/correspondence.py" study.png matches.json /tmp/velothi-gilt-textured
    python "$REPO/review/correspondence.py" --verify /tmp/velothi-gilt-textured
    python "$REPO/review/correspondence.py" study.png matches-grey.json /tmp/velothi-gilt-grey
    python "$REPO/review/correspondence.py" --verify /tmp/velothi-gilt-grey

For detached NIF readback, compile the current target writer with the pinned Nifly dependency, add the read-only game project root to PYTHONPATH for tools.navmesh.nif.Nif, and from repo root:

    python cities/thorn/workshop/construction/velothi_export.py --materials work/Thorn/materials --writer /path/to/nifwrite --out /tmp/velothi-gilt-native

Next: retain exact apertures and measured roof coverage while correcting fine sheet lap edge and fixing relief at distance, add a short-form carving variant and a deeper coherent plinth profile. Reuse gilded and glazed variants in an actual shrine street assembly with the approved skyline, compare with fresh matched study and all twelve cells. Verify packing, transition, world LOD, navigation, native furniture/door/light bindings, collision in engine and actual native shader under ordinary daylight. No grade, full precinct assembly, exterior/interior programme, packed-city proof or runtime verification is claimed.
