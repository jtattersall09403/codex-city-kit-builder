# Fort Thornmoth — MothWatch/MothTower physical stock

21 December 2026, L1-01 investigation. Isolated physical stock only; no subject grade. The separated hill fort remains a functioning inherited Imperial fort with local service and gate programme. This coupon covers the wide gate, timber hoarding and tile canopy, adjacent curtain and turned tower; the narrow foot postern is the second use. It does not decide the fort's regional terrain, route, yard or room plan, or its ownership and banners.

![Actual revised near view](street-near.jpg)

![Generated development study](study.jpg)

The new study was conditioned on the exact stored [baseline](study-baseline.jpg), [baseline slit detail](study-slit-baseline.jpg), [approved hill fort context](../../../concepts/rain-inlet.png), and [daylight materials](../../../concepts/day-market.png). The image-generator input copies were frozen beforehand. [Exact prompt and input/output hashes](study.txt) · [Original generated image](study-original.png). The study suggests weathered stone, shaped jambs, mortar seams, canopy profile and peg definition; dimensions and actual construction are governed by the measured stock. The supplied baseline was rendered under the source profile; final corresponding view and comparison use the game profile. Both original/full comparison renders are preserved. The apparent floating cut-off deck is the isolated test display showing a sample foundation, not a placed fort on the hill.

## Diagnosis, correction and verification

The tower had thin dark shadow wedges standing in front of a solid core. In the new shared tower generator, a genuine recessed blind aperture is set into all four faces. The 240 mm masonry gap and 360 mm depth are constructed from split bearing bands, solid stone backing and seated jambs, lintel and sill. The overlapping construction bands meet under the dressing. This is a decorative blind recess, not an accessible room opening. The MothWatch gate recesses remain old simulated slit geometry and are an outstanding physical fix.

- [Old game-profile slit](baseline-slit.jpg) · [First source-profile correction](trial1-slit.jpg) · [Final source-profile correction](fix-source-slit.jpg) · [Final game-profile slit](slit-near.jpg) · [Grey close](slit-grey.jpg)
- First trial used 6 mm overlap and visibly interrupted the wall face with fine streaks. The revised band overlap is 18 mm; close view still shows fine horizontal marks near the lower seam. Investigate this remaining profile/finish issue in the next construction round.
- [Old game-profile full fixture](baseline-near.jpg), [revised grey](street-grey.jpg), [forced mid at identical camera](street-mid.jpg), held-back [reverse finished](reverse-near.jpg) and [reverse grey](reverse-grey.jpg), [distant near at 82 m](distant-near.jpg) and [distant forced mid](distant-mid.jpg). The smaller postern is an alternate actual stock use shown [finished](alternate-near.jpg), [grey](alternate-grey.jpg), and [forced mid](alternate-mid.jpg).

| Fixture | Before near | After near | Before mid | After mid |
|---|---:|---:|---:|---:|
| Watch / two curtain bays / tower / deck | 38,324 | 40,672 | 4,680 | 4,800 |
| Water / return / rotated tower / deck | 24,955 | 27,303 | 3,408 | 3,528 |
| Tower only visual | 10,836 | 13,184 | 1,728 | 1,848 |

Tower collision stream is 228 → 348 triangles. Four faces × 35 central probes × two visual cuts demonstrate a changed first hit from 0.5702–0.5753 m baseline to 0.9558–0.9605 m revised from the same 2.7 m probe station. Collision first hit changes 0.610 → 0.970 m and remains closed. Off-centre flap/flank rays hit the outer face as before. The core and stocking envelopes remain unchanged. The wider and narrower gate assemblies were tested by 1,247 actual triangle-stream rays for each gate, geometry stream and cut: all clear. 153 actual up/down common bearing probes across the 0.8 m deep keyed section were successful for both tower and adjoining curtain or return meshes (including collision), at the actual fort's 90 mm nominal overlap. Three existing fort geometry/programme tests passed against the revised staged module. The test proves the listed sample clearance and bearing, not all game mechanics or site-level traversal. No new texture assets. [Game-profile original receipt](baseline.json), [final camera/measurement receipt](receipt.json), [test log](tests.log). [Source-profile baseline](baseline-source.json), [failed first overlap trial](trial1-source.json), [revised source-profile receipt](fix-source.json) record the exploratory loop.

## Native twelve-cell comparison

The workshop correspondence tool was used to generate independent grey and textured 12-cell archives; both checksum verification commands passed. Each enlarged pair was opened, including the original-resolution crop images side by side. The full source and camera images remain available. The compact published archive retains exact maps, camera/measurement receipt, native crop hashes, and six row comparisons. Uncompressed individual copies can be regenerated using the command below.

Finished: [A1–D1](textured-row-1.jpg) · [A2–D2](textured-row-2.jpg) · [A3–D3](textured-row-3.jpg)  
Grey: [A1–D1](grey-row-1.jpg) · [A2–D2](grey-row-2.jpg) · [A3–D3](grey-row-3.jpg)

[Finished maps](matches.json) · [Grey maps](matches-grey.json) · [Finished manifest](textured-pair-manifest.json) · [Grey manifest](grey-pair-manifest.json)

- A1: cap profiles and crenellation proportion are present in both cuts; study leads on stone arrises, varied damp stone and vegetation deposits. B1: the hoarding has beams and an accurate board/roof silhouette; rounded tile edges, peg heads, timber seam edges and corner shadow remain simpler. C1 and D1 are mostly sky in study, only small crown profiles; use C2/D2 for masonry correspondence, and retain full sample silhouette. No claim of detail verified by sky alone.
- A2/B2: the gate pier slit in grey makes its former solid simulated opening apparent; deep arched opening, spring course, ring profile and actual supports compare. The outer voussoir course edges remain regular, grey arch soffit is comparatively plain and study shows more varied joints. C2: adjoining curtain and panel key align; seam and course detail/wear remain coarse. D2: the four-face tower mouth reads as a real blind recessed feature in grey and texture; grey cap/corbel blocks are mechanically regular. The source first trial's seam is reduced, with a residual fine line on the close shot. Reverse reveals the same recess form; under dimmer daylight face, contour shadows are subdued.
- A3–D3: dirty footing, through-gate walk and planted base correspond. The isolated deck's setts and wet horizontal base stain need more fine-grain relief, irregular mottling and local stone-to-soil transition; they are sample surfaces only and do not certify actual yard fit, bearing below the hilltop terrain, or circulation.
- At forced mid the open arch, tower recess and crown profile persist; small stone facial detail, arch ring articulation and hoarding woodwork simplify. The distant forced-mid view keeps major silhouette; this is a controlled cut test, not an automatic transition or world LOD test.

## Reproduce and next experiment

From workshop root with prepared current Thorn materials and work source directory:

```sh
export PYTHONPATH="$PWD/kits/thornmarsh:$PWD/work/Thorn/src:$PWD/tools:$PWD/tests"
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export SOIL_PLAN="$PWD/cities/thorn/soil.json"
python tests/test_thorn_fort.py
python cities/thorn/workshop/construction/fort_review.py --out /tmp/fort-stock-replay
REPO="$PWD"
cd cities/thorn/research/Physical/fort-stock
python "$REPO/review/correspondence.py" study.jpg matches.json /tmp/fort-stock-finished
python "$REPO/review/correspondence.py" --verify /tmp/fort-stock-finished
python "$REPO/review/correspondence.py" study.jpg matches-grey.json /tmp/fort-stock-grey
python "$REPO/review/correspondence.py" --verify /tmp/fort-stock-grey
```

Game profile was set for final and baseline game render processes; the source-profile exploratory measurements are explicitly separate. The reproducer defaults to game profile and records it in future receipts. `--proof-only` omits stills while rerunning both baked fixtures and independent sections. No NIF export/readback, packing, world LOD transition, actual game performance, activated gate, player/NPC path or in-engine testing has been certified here.

Next experiment: put genuine blind backing into the gate pier slits using common physical recess construction while preserving gate width and height. Resolve the remaining seam, give the tile canopy shaped roll ends and measurable pegs/bearing, and inspect same-lens close grey and finished crops. Repeat 1,247 broad gate aperture rays, 35 per-mouth probe rays and keyed bearing in both visual and collision streams, both gate sizes, and alternate/held-back angle. Test through the actual Skyrim export readback and distance transition before proposing any grade. Fort terrain, yard, roof tiles/service houses and whole gameplay delivery remain open.
