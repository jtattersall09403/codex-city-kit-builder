# 21 December 2026 — swept clay roof game-mid cut (L1-01, optional local trial)

The combined merchant proof's forced mid roof loses all of its vertical
ceramic cover rolls. The actual upper view, its forced-mid partner and the
approved merchant/day-market concepts condition the new study. See
`study.txt` for the exact input and output digests, and `study.jpg`.
The study affirms visible rows of rounded overlapping terracotta covers,
small dark seams, weathered and chipped clay, and moss concentrated along
joints. This study does not establish physical completion.

## Lowest-level correction and stock checks

The Thorn-only `house._roof(...,mid_roll=True)` option retains the original
near roll pitch, station coordinates and shared smoked material. It retains
the doubled row stations of the near pan geometry. A new local
`swept_tile.roll` helper develops an economical open-bottom cover rib
against the existing closed roof bed, with embedded side tabs, end
closures and existing material. There is no changed Gideon source,
replacement texture, new material group, collision or socket. The default
constructor and both source-profile cuts remain unchanged. All approved
middle cut changes require explicit option selection in assembly.

First stock prototype seated 1492/1496 feet at the 5 mm gate, with the
deep stop's least embedded foot only 0.585 mm. The diagnostic
`stock-first.json` is preserved. Descending the side tabs by 12 mm removes
that failure. The first full three-facet prototype restored the roof
rhythm and passed packed gates but produced visually too squared-off
standing ribs. Its original report, packed receipt, image comparisons
and reverse source diffs remain under `first/`; the subsequent five-facet
refinement makes the upper cross-section broader and more rounded with
explicit vertical tabs.

The final stock evidence `stock.json` covers three depth/end variants,
including two rotated/translated installations. 748 measured crest
samples all rise at least 30.819 mm above the equivalent lapped pan; 1496
foot samples all embed ≥12.585 mm. Mean actual near/mid crest height
difference falls from 90–97 mm to 18.8–19.03 mm. Largest sampled final
deviation 28.59 mm. Costs near/mid respectively: depth-one stop
8878 / 1000→1864; rotated depth-two running roof 10187 / 448→1504;
rotated depth-three stop 23858 / 2368→4576 triangles. All three have
byte-identical near mesh arrays and equal hulls and sockets. Their
alternate stock views are bounded geometry checks, not installed roof
junction approval.

## Actual assembled gates

The complete previous combined sample was freshly baked and hash matched.
The refined trial changes four swept roof keys, eleven installed pieces,
only at the existing smoked material in cut 1. All other material arrays
and pieces, layout, socket and hull records and entire near binary
remain byte-identical. Near 567368 triangles; mid 78224→95152
(+16928, 21.6% above previous mid) still 16.77% of near. All 48
opening/shade clearance groups pass. Actual western cap-to-roof minimum
68.938 mm mid and 76.529 mm near; actual collision gap 110.853 mm.
Zero edge crossings in either direction. All 17 route/user targets,
13 structural stations, four occupied user profiles, twin entrance
tracks and measured 936 stair / 2808 tower finite sight rays pass both
physical streams. Other city's plans and route allocation unchanged.

The three prior near finished and grey views are reused after complete
near stream hash equality and identical transforms/material list/camera
checks. This avoids six unnecessary new captures of identical geometry.
Their exact original image hashes and capture metadata remain in the
original combined receipt. The actual new mid captures retain same lens,
camera, dimensions, shading and sun. The reverse lens is a fresh held
back view of both cuts, including the roof's rear profile.

## Explicit twelve-cell comparison

Each of the twelve paired native crops was opened individually in both
passes (24 pairs; full study and actual frames also opened). Cell A1 and
B1: ridge silhouette, lift and cover pitch now read correctly; the ridge
remains broad, with missing stone chips and damp joint relief. A2/B2:
the final five-facet cover casts coherent side shadows; its apparent
width in the enlarged finish is narrower than the study's plump ceramic
covers. Study has individual lapped cover joints and true hollow tile
ends. Current cover runs are continuous, pan seams are visible in grey
but subtler in the finish. No scalloped cap joints or tile-specific
normal map yet. C1: lifted verge preserved; stair treads and opposite
bowl still demand the separate stair refinement. D1: two fabric tiers
keep brackets and continuous outer edge; finish comparatively smooth.
C2: measured west bearing cap and cover clearance, retained timber
fascia and stone intersection; need chipped verge and greater weathering.
D2: canopy/cap relationship retained; texture masonry joints apparent,
lack small rounded/cut edges. A3: arch band, fascia and recess preserved,
coarse arch stone segmentation. B3: timber ventilation pockets and
double arch band, angular arch curvature and missing masonry relief.
C3/D3: preserved cap offsets, faded band, protruding triangle plaques
and humidity damage; missing carved block edges and finer chips.
The held-back roof reverse view confirms continuity over both roof faces,
lifted eaves and distant connected run. The original near is visibly
richer than the final mid. No visual grade assigned for the subject.

Verified native crop construction and archive digests are in
`pairs.json`, with `matches.json` retaining explicit cell correspondence.
Actual matched mid grey and finish are the intended changed physical cut.
The near images are the physically identical prior evidence, with fresh
reverse near. The 25 MiB regenerated crops remain reproducible from
these exact original frames and the correspondence tool so need not be
duplicated in the repository.

## Packed export

Complete modular and packed NIF readback passed. Actual sample 86 to 47
references, near shapes 655 to 366, mid 617 to 372, 1155 boxes and 173
sockets preserved. Near and mid unique-reference NIF sizes modular →
packed: 11.675 → 16.022 MiB and 2.654 → 3.718 MiB, respectively.
All twelve installed socket-selected lights verified. Packed box and
vertex light counts over four: zero at both cuts; conservative sphere
warnings 9 near / 8 mid (retained pre-existing paving and ground groups).
796116 grouped corners plus 66411 cut corners verified; tangent and
bitangent no deviation above 0.04. Far 4/8 candidate world LOD totals
1013/940 triangles, all budget checks passed; 15 models and 30 files
decoded. Actual engine transition, light flicker, occlusion, performance
and far-distance display still require runtime verification.

## Replay and next experiment

From the workshop root with the existing Thorn game-profile build
environment (roomkit, fabric, Embree, Recast, NIF writer, renderer):

    python cities/thorn/workshop/market/swept_tile_review.py --source kits/thornmarsh/house.py --link kits/thornmarsh/factor_link.py --prior cities/thorn/research/Physical/merchant/combined --out /tmp/thorn-roof-replay
    python cities/thorn/workshop/market/swept_tile_matches.py cities/thorn/research/Physical/merchant/roof-mid /tmp/thorn-roof-native

Use the --stock flag for the independent three-shape mesh fit. Validate
the prior baseline atlas by hashes and keep the original combined proof.
This optional roof builder is scoped to the exact tested sample. Rebuild
and remeasure when any surrounding geometry changes. Next improve cover
tile lap visibility and roof ridge/weathering at minimal cost, using
existing compressed-material conventions and a single tested atlas
normal/diffuse if feasible; measure near-v-mid at actual transition
lens. Preserve the 68.938 mm cap gap, 1496 seated-foot samples, entire
near stream, verified light sockets and route checks across variants.
Solve the remaining stair and architectural details in their own
operators; integrate only after replay and packed readback of the
combined candidate. No change to district allocation or engine approval.
