# Velothi crown and shaft · 21 December 2026

**An ungraded L1-01 physical experiment.** This is a reusable pavilion/roof construction in trial dimensions, not the built shrine precinct or a finished interior. The old shrine used pitched timber gables. Its [actual baseline](baseline.jpg) was isolated from the old city atlas. The owner selected the original [overview](../../../concepts/overview.png) and [merchants](../../../concepts/merchants.png) for composition; the revised shrine dimensions came from the larger draft district, not the old compact blueprint. The two actual representative forms are radius 2 m / shaft 6 m blue and radius 2.937755 m / shaft 4.8 m gold-intended; the tall alternate is radius 3.3 m / shaft 9.1 m blue.

[Fresh generated study](study-original.png) · [Actual textured](front-near.jpg) · [Actual grey](front-grey.jpg) · [Actual forced mid cut, same lens](front-mid.jpg)

![Actual near rendering](front-near.jpg)

The fresh original study was conditioned on the approved overview, merchant view and [actual old baseline](baseline.jpg). The prompt brief was an original regional Velothi stone family: two tapered circular drum pavilions, blue glazed tall crown and broad aged gold crown, visible metal laps and ribs, thick open carved pointed arch, actual lancets and triangular vents, damp costly masonry, stepped foundations and restrained lanterns. The exact original output is preserved; `study.jpg` is the image used in the twelve-cell archived comparisons. [Input digests](source-digests.json).

## Repeated physical and visual experiment

* [First trial](front-before.jpg): broader rounded opening, no layered trim, weak low framing and shallow lap edges.
* Second trial narrowed the arch and reshaped the peak with a two-course return. The three offset route probes caught a 16 mm collision intrusion, so the clear half-width was restored to .72/.80 m. A raised plinth lip was rejected when support rays detected a 75 mm obstruction; the drip profile is now below the step datum. The low deck abuts the two real 160/180 mm stone risers.
* The ring, cap, thick walls, real opening reveals, metal ribs and joint geometry are present in near and mid cuts. The relief and profile are measured independently. [Actual human-height opening](head-near.jpg) · [Grey](head-grey.jpg) · [Oblique roof](roof-near.jpg) · [Grey](roof-grey.jpg) · [Held-back reverse](reverse-near.jpg) · [Grey](reverse-grey.jpg)
* [Tall alternate near](tall-near.jpg) · [Grey](tall-grey.jpg) · [Forced mid](tall-mid.jpg). The tall form retains openings, dimensions, cap and foundation. It has a large plain mid-height surface that requires additional design; the low camera also foreshortens its crown spike.

| Trial form | Near triangles | Mid triangles | Collision triangles |
|---|---:|---:|---:|
| Blue | 22,321 | 9,409 | 3,360 |
| Broad | 26,128 | 10,057 | 4,188 |
| Tall alternate | 30,419 | 11,209 | 6,000 |

Complete two-pavilion fixture with deck, two lamps and offering ledges: 52,289 near / 20,182 mid. The alternate includes a deck: 30,463 near / 11,221 mid. Across all three forms and all three streams: floor support 207 rays per stream and 54 step rays; the three offset actor-cylinder lines from level ground through the threshold reach the chamber, and 289 roof rays per stream find cover. Roof near–mid max 11.4 mm; near–collision 95th percentile at most 70 mm, max about .535 m at the deliberately uncollided decorative finial. No engine or Skyrim export readback was performed on this subject. No navmesh, operating shrine door, activated lights, runtime, packing or city coverage credit can be claimed. The trial uses no new texture storage.

## Native correspondence review

All twelve study cells were individually opened and compared with actual matching near and grey native crops. The repository correspondence tool was run on both maps and both archives passed checksum verification. The published three-way row comparisons preserve the visual findings; original frames, exact rectangle maps, native crop hashes and the archive manifests are preserved to regenerate enlarged pairs without storing redundant uncompressed crops. The full original study and camera frames above preserve composition and context.

[Row 1](row-1.jpg) · [Row 2](row-2.jpg) · [Row 3](row-3.jpg)

[Textured match map](matches.json) · [Grey match map](matches-grey.json) · [Textured archive manifest](textured-pair-manifest.json) · [Grey archive manifest](grey-pair-manifest.json)

The following remain open:

* A1–D1: the raised dome meridians, lap stations and cornice silhouette are present in both cuts. They need finer cuffs and more defined seam highlights, especially on the broad dome. The original shared bronze reads copper-orange; a muted warm gold/brass sheet needs its own proven reusable finish. Textured offline review does not prove native specular behavior.
* A2–D2: wall and doorway masonry need warmer local stone, physical worked joints and deeper carved wall treatment; narrow dark lines on trim in grey and texture need attention. Lancet reveals exist, but tracery is too small, the trial lantern differs from the study wall fittings and the offering ledge does not yet match the carved interior recess. No insignia is invented.
* A3–D3: stepped foundation/treads are physically present and supported. Humid splash boundary is abrupt, block profiles too shallow and the district pavement/rill is absent from this isolated fixture. B3 deliberately marks missing rill/person correspondence. Actor size was checked using actual headroom radius and height, without adding a decorative figure to the trial.

## Reproduction and next experiment

From the repository root, prepare Thorn and ensure its current material bake exists; use the same test and render tools as the other construction samples.

```sh
export PYTHONPATH="$PWD/kits/thornmarsh:$PWD/work/Thorn/src:$PWD/tools:$PWD/tests"
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export SOIL_PLAN="$PWD/cities/thorn/soil.json"
python tests/test_velothi_crown.py
python cities/thorn/workshop/construction/velothi_review.py --out /tmp/velothi-replay
REPO="$PWD"
cd cities/thorn/research/Physical/velothi
python "$REPO/review/correspondence.py" study.jpg matches.json /tmp/velothi-textured
python "$REPO/review/correspondence.py" --verify /tmp/velothi-textured
python "$REPO/review/correspondence.py" study.jpg matches-grey.json /tmp/velothi-grey
python "$REPO/review/correspondence.py" --verify /tmp/velothi-grey
```

[Measurement and camera receipt](receipt.json).

Next experiment: preserve the openings, seating and reusable dimensions while adding physical wall carving/stone band relief and more coherent formed sheet edges. Independently measure near/mid roof cover, all three route offsets and both step levels again. Test the warm gold alloy finish using the repository's material generation/response path; compare it in ordinary daylight, with original blue/gold palettes and both texture and grey views. Reinspect all twelve cells plus the tall alternate. Then prove actual Skyrim export, native compressed material/normal readback, distance cuts and gameplay clearances. No subject is 90% based on this experiment.
