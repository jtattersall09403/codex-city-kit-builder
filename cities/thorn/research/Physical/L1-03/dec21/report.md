# L1-03 · Thorn and Fort Thornmoth material audit

**Diagnostic only.** Retain the atlas and source digests with the figures. Re-run on changed geometry or finish inputs.

Read 52 room atlases and the exterior at two cuts. Inspected 5,119,232 triangles counting each scaled stock variant once per scope and cut. The geometry includes hidden faces and terrain. City exterior includes shared stock. Fort exterior groups Moth, TmFort, TmMoth, TmGaol and Watch prefixes. Other shared items such as imperial roofs remain in the common group.

Of 39 physical substrates, 0 have missing source maps or a response mismatch (none). Logical redcedar inherits cedar. See [surfaces.json](surfaces.json) for hashes, repeat widths, nominal texels per metre, baked source height standard deviation in mm and response profiles. This height statistic comes from surface_core.out. It describes the normal-map source. The measured mesh profiles below include deliberate curvature.

After the game V flip, direct half conversion loses or reverses 1,012 UV triangles. The exporter’s uvpack.pack_uv leaves 0 triangles in failed groups. Geometry diagnostics report 0 degenerate faces and 88,063 non-manifold edge incidences. Review shared edges, hard cuts and closed overlapping solids before treating an incidence as a hole.

## Profiles by family

grain.measure tests continuation along feature edges. A quiet sample has less than 0.05 mm sag at the centre of an 82 mm chord test. A zero sample count leaves relief unmeasured at this span. Area ratio is packed UV area times repeat area divided by mesh area. A ratio near one cannot establish grain direction or local stretch. Longest feature witnesses include straight single edges. [Measured data](measured.json) includes the other three spans, witness coordinates, layout and binary hashes and any UV failures.

| Region / cut / family | Faces | UV losses before / after | Area ratio | Profiles / quiet | Longest m | Witness |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| city interiors / far / fibre | 20,004 | 0 / 0 | 1.000 | 0 / 0 | 3.406 | HomeThorn_Canal05 |
| city interiors / far / forged | 31,850 | 0 / 0 | 1.000 | 0 / 0 | 3.491 | QueenCabin |
| city interiors / far / glass | 8,160 | 0 / 0 | 1.000 | 0 / 0 | 1.471 | HomeThorn_Canal04 |
| city interiors / far / hearth | 43,992 | 0 / 0 | 1.000 | 0 / 0 | 4.722 | HomeThorn_Ulvarys |
| city interiors / far / stone | 29,388 | 0 / 0 | 1.000 | 0 / 0 | 16.003 | HomeThorn_Vicecanons |
| city interiors / far / wood | 296,118 | 13 / 0 | 1.000 | 400 / 2 | 15.867 | HomeThorn_Vicecanons |
| city interiors / near / fibre | 78,467 | 0 / 0 | 1.000 | 0 / 0 | 3.402 | HomeThorn_Canal05 |
| city interiors / near / forged | 1,093,359 | 40 / 0 | 1.000 | 28286 / 0 | 3.485 | QueenCabin |
| city interiors / near / glass | 17,171 | 0 / 0 | 1.000 | 0 / 0 | 1.469 | HomeThorn_Canal04 |
| city interiors / near / hearth | 375,176 | 0 / 0 | 1.000 | 0 / 0 | 4.702 | HomeThorn_Ulvarys |
| city interiors / near / stone | 456,418 | 0 / 0 | 0.994 | 5400 / 1 | 15.991 | HomeThorn_Vicecanons |
| city interiors / near / wood | 838,776 | 18 / 0 | 1.008 | 397 / 4 | 15.866 | HomeThorn_Vicecanons |
| city or shared exterior / far / fibre | 29,162 | 0 / 0 | 0.998 | 0 / 0 | 9.982 | Rig |
| city or shared exterior / far / forged | 8,058 | 0 / 0 | 1.014 | 0 / 0 | 5.441 | HighThroat |
| city or shared exterior / far / glass | 212 | 0 / 0 | 1.000 | 0 / 0 | 4.628 | TmPetitionGable |
| city or shared exterior / far / hearth | 11,818 | 0 / 0 | 1.003 | 0 / 0 | 17.262 | TmHip53 |
| city or shared exterior / far / stone | 105,107 | 397 / 0 | 0.993 | 4 / 3 | 259.871 | Land |
| city or shared exterior / far / wood | 24,078 | 0 / 0 | 0.960 | 0 / 0 | 17.264 | TmHip53 |
| city or shared exterior / near / fibre | 274,225 | 8 / 0 | 1.003 | 29641 / 0 | 9.982 | Rig |
| city or shared exterior / near / forged | 141,455 | 0 / 0 | 1.013 | 17981 / 0 | 5.412 | HighThroat |
| city or shared exterior / near / glass | 818 | 0 / 0 | 0.994 | 114 / 0 | 4.628 | TmPetitionGable |
| city or shared exterior / near / hearth | 222,830 | 40 / 0 | 1.018 | 34541 / 0 | 16.101 | TmHip53 |
| city or shared exterior / near / stone | 344,650 | 406 / 0 | 0.992 | 3309 / 7 | 259.871 | Land |
| city or shared exterior / near / wood | 111,198 | 84 / 0 | 0.978 | 543 / 0 | 11.369 | Rig |
| fort exterior / far / fibre | 5,808 | 0 / 0 | 0.607 | 0 / 0 | 3.426 | WatchWherry |
| fort exterior / far / forged | 1,884 | 0 / 0 | 0.999 | 0 / 0 | 1.519 | TmGaolBars |
| fort exterior / far / hearth | 284 | 0 / 0 | 0.999 | 0 / 0 | 4.949 | MothWatch |
| fort exterior / far / stone | 8,332 | 0 / 0 | 1.000 | 0 / 0 | 12.004 | MothEast |
| fort exterior / far / wood | 3,112 | 0 / 0 | 0.993 | 0 / 0 | 8.483 | MothBar |
| fort exterior / near / fibre | 28,915 | 0 / 0 | 0.616 | 5101 / 0 | 1.390 | WatchWherry |
| fort exterior / near / forged | 14,326 | 0 / 0 | 1.000 | 2919 / 0 | 1.506 | TmGaolBars |
| fort exterior / near / hearth | 1,900 | 0 / 0 | 0.999 | 1088 / 0 | 4.949 | MothWatch |
| fort exterior / near / stone | 97,024 | 0 / 0 | 0.997 | 411 / 0 | 11.974 | MothWatch |
| fort exterior / near / wood | 12,561 | 6 / 0 | 1.008 | 0 / 0 | 6.113 | MothShade |
| fort interiors / far / fibre | 96 | 0 / 0 | 0.997 | 0 / 0 | 1.127 | HomeThorn_MothArms |
| fort interiors / far / forged | 2,256 | 0 / 0 | 1.000 | 0 / 0 | 3.350 | HomeThorn_MothBond |
| fort interiors / far / glass | 912 | 0 / 0 | 1.000 | 0 / 0 | 1.471 | HomeThorn_MothBond |
| fort interiors / far / hearth | 10,260 | 0 / 0 | 1.000 | 0 / 0 | 7.155 | HomeThorn_MothBond |
| fort interiors / far / stone | 1,032 | 0 / 0 | 1.000 | 0 / 0 | 9.604 | HomeThorn_MothBond |
| fort interiors / far / wood | 32,664 | 0 / 0 | 1.001 | 48 / 0 | 9.466 | HomeThorn_MothBond |
| fort interiors / near / fibre | 1,104 | 0 / 0 | 0.998 | 0 / 0 | 1.119 | HomeThorn_MothArms |
| fort interiors / near / forged | 140,138 | 0 / 0 | 1.000 | 220 / 0 | 3.334 | HomeThorn_MothBond |
| fort interiors / near / glass | 1,976 | 0 / 0 | 1.000 | 0 / 0 | 1.469 | HomeThorn_MothBond |
| fort interiors / near / hearth | 35,518 | 0 / 0 | 1.000 | 0 / 0 | 7.139 | HomeThorn_MothBond |
| fort interiors / near / stone | 35,001 | 0 / 0 | 0.992 | 444 / 0 | 9.593 | HomeThorn_MothBond |
| fort interiors / near / wood | 121,639 | 0 / 0 | 1.012 | 44 / 0 | 9.465 | HomeThorn_MothBond |

## Production compression on isolated coupons

Each selected substrate uses dds.emit in a temporary directory. bc3_audit decodes every mip including the 1 px tail. BC3 normal angular error and amplitude byte error compare with the gain-adjusted, V-flipped and gloss-filtered source. See [all mip measurements](compression.json) for both 25-point motion sweeps, sampled over at most 12 × 12 blocks per level. BC1 colour is decoded for visual comparison only. The raw source and game normal images deliberately have opposite green conventions.

| Family | Sample | Mips | Top p95 ° | Mip 3 p95 ° | Top mask RMS / 255 |
| --- | --- | ---: | ---: | ---: | ---: |
| stone | ashlar | 12 | 6.942 | 8.576 | 0.684 |
| forged | iron | 12 | 5.294 | 5.094 | 1.730 |
| wood | oak | 12 | 6.056 | 3.030 | 0.635 |
| glass | quarry | 12 | 2.741 | 4.511 | 0.871 |
| hearth | smoked | 12 | 6.752 | 5.692 | 0.858 |
| fibre | wicker | 12 | 8.142 | 19.697 | 0.867 |

![Central 160 texel patches. Last column uses the same footprint at mip 3 enlarged eightfold.](coupons.png)

## Reproduce

From the checkout root run `python cities/thorn/workshop/finishes/material_proof.py work/Thorn --out /tmp/thorn-material-trial` with a fresh path. Requires the prepared kit sources, C++17 compiler, full atlas, room index, response.json and original material PNGs. The prepared site remains read-only.

The audit covers no live shader, Skyrim mesh readback, two-sided leaf test, visibility proof, master comparison, signed relief attribution or completed appearance judgement. Review cutouts if introduced. Validate every other substrate in the final DDS build and retain a matched grazing, underside, grey and finished review on the installed pieces.
