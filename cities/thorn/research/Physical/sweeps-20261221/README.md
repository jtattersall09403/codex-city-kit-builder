# Thorn in one sweep

21 December 2026 · L1-01 · [Approved city](../../../concepts/overview.png) · [District](../../../blocks/) · [Previous evidence](../city-identity-20261221/)

## Expanded city • roof experiment

![New massing trial](roof/second/massing.png)
![Eastern view](roof/second/eastern.png)

The earlier plan used one hip routine for 23 non-Imperial buildings. [Both trials](roof/) preserve the other landmark forms. The second pass separates chimney height from the pitch, replaces 23 roofs and tests four more over the waterfront. It holds 202,771 unaffected faces fixed. The stilt eaves overlap 320 mm and merge visually. Rework their joints. Resolve the 1.15 m annex top discrepancy against the plan. These are proxy shapes. No replacement of the approved plan or proof of viable structures.

![Equal gables](roof/merchant-full/first.png)
![Crossed hall and lower wing](roof/merchant-full/second.png)

## Generated design study • next three physical samples

![Study only](study.png)

[Prompt](study.txt) and [inputs in order](study.sha256). Test bowed fired Dres supports on stone boots, tied reed eaves on a fork, and a nested Velothi pool threshold. Start at 4 m and try 3.2 m. Check jamb clearance, bearings, fixings, roof shadows, parapet joint and rear views. Omit invented badges and people. The domestic doors must leave the great hall its special amber cross. Generated images carry no dimensional authority.

## Existing compact city • actual legacy geometry

![Southern approach](city/SouthCloser-full.jpg)
![Old market](city/Market-full.jpg)
![Reverse merchant frontage](city/Merchants-full.jpg)
![Ships](city/Shipping-full.jpg)
![Quay](city/Quay-full.jpg)

The old build leaves houses standing apart and the island apron bare. Keep a route for loading and connect occupied ranges. The [low fort](city/Fort-1.jpg) belongs to the superseded scheme. Replace it with the separate western hilltop fort of the larger plan. The two initial -1 images have fallback maps. Use [matched pairs](city/pairs.json) for the full forced mid survey. All 2,041 placements including terrain were grouped in world coordinates for visibility. Water is an analytic plane. No engine or LOD switch claim.

## All 52 legacy interiors

![Six spaces](rooms/first.jpg)
[Matching grey](rooms/first-grey.jpg) · [Forced mid](rooms/first-mid.jpg) · [17 civic and trade spaces](rooms/city.jpg) · [Canal 01–16](rooms/canal-a.jpg) · [Canal 17–28](rooms/canal-b.jpg) · [Fort and ships](rooms/fort-ships.jpg)

Shared window grids, plain ceilings and square timbering make the old palace, shrine and barracks too alike. See the [additional Vicecanons angles](rooms/screens.jpg) for the screen obstructing entry. [Camera matches](rooms/diagnostics.json) compare 705 same-camera pairs. Turn the 68 [room and wall proposals](../wall-use-20261221/) into furniture batches. Include protected blank surfaces and inaccessible positions as negative tests. Recorded navigation checks predate the redesign.

## Reproduction and limits

The [stock screen](stock/) covers 342 local definitions in 290 byte classes. Four window families alone cost 5,629 projected unmerged near shapes. Check packed meshes separately. The screen diagnoses inherited UVs and shape costs. It cannot certify any current family. Run check.py here and roof/pixels.py, then sha256sum -c against study.sha256 from the repository root. Source rehearsal used a frozen staged build at 9f5b34e with survey, src and atlas. For a replay replace the local freeze and baymaps roots in the diagnostic scripts with that site and corresponding material paths. Run rooms/sweep.py from rooms and city/sweep.py from that site with its src on PYTHONPATH and a sibling maps folder beside sweep.py. Select camera keys from pairs.json. Check source hashes before sharing any result. No new grade.

The paired lens now shares visibility, occlusion and water tests before applying surface normals. Both Bay cuts at 960 pixels and six ambient samples reproduced all four [earlier frames](../dres-section/tally-20261221/game/) byte for byte. Keep separate grey and finish records. Supplementary sheets only locate failures for native comparison.
