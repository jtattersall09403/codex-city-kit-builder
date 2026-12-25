# 21 December 2026 — Old Keep Imperial physical family, L1-01

## Authority and scope

This is a representative physical façade construction, using the extant
9.6 x 6.4 m two-lift Imperial housing shell and a rotated 16 x 6.4 m
alternative. The current district's OldKeep and OldKeepReturn1 are larger
irregular connected plots at z=5 m, with 10 and 9 m heights; this fixture
does not approve that massing, gates, rooms, or street placement. The
site needs a distinctly historical square Imperial keep within Thorn,
separate from Fort Thornmoth. The approved overview shows older gray
masonry and tile roofs, while day-market gives humidity, wear and grime.
See authority/README.md, game.md and evidence.md (regional evidence I1).
Authority: the local watch operates bounty access. The separate Nine
shrine belongs within the old Imperial quarter. Preserve custody,
threshold access, existing historical fabric, and separate gameplay
uses; no present watch crest or unapproved flag. Those design records
are pinned to game main ba5dc3a. Actual inspected plan and assignments
hashes at onset: district.json
69fb6cabcd474f40b7e0d7dd067361ce8b4fd0e7c27671b59d88b30cd69c8fc1,
assignments.json
e20140821a675272e58d3faa52df59cb098a9049b5f92e3823e9c292b81fd893.
No game changes or deployment.

The fresh subject study uses approved overview, day-market and the actual
unmodified old facade at its street camera. See study.txt. The generated
study establishes heavy weathered ashlar, half-round tile eaves, raised
cut quoins and repairs, while retaining the door, window and floor datums.
The earlier all-red-brick actual comparison shows why a separate historic
stock is needed. This study proves no physical quality.

## Physical change and refinement

New explicit old_keep_stock module reuses house.assemble, house._bay,
streets.bay and their normal, collision, socket, bedding and joinery
methods. Two renamed stock keys are the only altered family. Existing
Imperial house, Gideon, fort, roof and leaf recipes remain untouched.
Material conversion limited to the two Fabric masonry calls, scoped to
the real builder instance and restored in finally; common stone relief
and ashlar texture stock reused. No new textures. Heavy square interposed
quoin blocks are seated into each old narrow pier and wall. A tiny brick
repair appears beside the load door. First small teeth candidate recorded
under first/ and visibly rejected for its weak broken profile. Full-width
alternating shoulders retain the original junction and stone behind the
bedding lines. First bearing diagnostic and corrective explanation retained.
The visual relief pipeline may remove hidden ashlar faces behind the
new shoulders; the independent collision core and actual opposing trim
surfaces are used for physical bedding.

## Verified measurements

Both fixtures rebuilt from ordinary control stock and opt-in recipe.
Every corresponding per-key hull and socket exactly equal; all transforms
equal; other stock meshes byte-identical. Three-bay near 134355→160312,
mid 16240→20092. Five-bay rotated alternative near 187208→223549,
mid 21994→27382. Both cuts and both bay types, 64 actual sample rays per
case: minimum new projection 96.499 mm relative to collision core front,
minimum back beyond that plane 132.360 mm. Fixed shutters' outer edge max
1.26445 m; nominal nearest shoulder edge 1.304 m (39.55 mm nominal
separation; exact triangle side gap not measured in this receipt).
All 483 clear aperture rays and continuous body sweep with leaf removed
pass in each near, mid and collision stream including rotated alternate.
All 483 rays and the continuous body sweep are blocked by the closed leaf.
Measured door proxy only; actual game activation untested. Full
interior programme, circulation and native room links still outstanding.

Native modular NIF readback of all used stock: both cuts, counts, material
groups, winding and half-UV area checks, collision bounds. Main 23
placements, 227 near shapes/188 mid, 1872 collision triangles, 3.095 MB
unique model files. Alternate 31 placements, 315 near shapes/260 mid,
2448 collision triangles, 3.960 MB unique models. Packed main verified
subsequently from identical atlas: 23→10 refs, 227→89 near shapes,
188→75 mid, unique NIFs 2.526→4.118 MiB near and
0.425→0.720 MiB mid; all four camera shape estimates drop from 227 to
89 at equal triangle count. 156 collision boxes and 60 sockets retained exactly.
Position maximum 0.00003052 game units, collision maximum 0.00001334,
409401 grouped corners, tangent and bitangent corners beyond .04 = 0.
Two world LOD models/4 files decoded, 80/68 triangles, measured planning
budget fits. No installed light fixtures were authored in this physical
coupon; existing window 'light' sockets are explicitly apertures, not
emitters. No claim of actual lamp, engine switch timing, gameplay or
whole-city runtime. Native exports are clean; ordinary daylight offline
renders show the existing soil recipe. Verify vertex-soiling and actual
in-game lighting at final use.

## Native visual review (all 24 pairs individually opened)

A1: actual roof corner has the retained caps, fascia and horizontal
rafter support; study has stronger irregular endgrain, moss and recess.
B1/C1: same hip silhouette and rafter pitch; repeated tile lips, eaves
and shallow lintel present. Missing heavier dentil/cornice run and chipped
profile of generated study. D1: matching end eave and sky; source study
offset in framing, original actual camera retained. A2: left return
windows and now heavy quoin silhouette, but dark continuous corner seam
and broader pale smooth faces remain. B2: original glazing, shutter
strap, sill and corbels are clear, new ashlar texture and block masses
strong. The study's stone texture, small chips, patinated bedding and
sill surface are more detailed; actual heavy string course dark and
smooth. C2: double door arch, pale shoulder and shuttered precise
openings retained; study's internal slender pilasters and richer carved
arch not met. D2: rebuilt end piers carry a clear alternating bond;
localized wall repair absent at this end; old repeated lintel and
shutter geometry unchanged. A3: heavy base meets stone corner, but
splash material reads a dark smooth continuous course; study has real
smaller stone beds and individual base blocks. B3: corbels and plinth
present; greater local repairs and stone chips in study. New tiny
brick repair is adjacent to the load door, not this lower window.
C3: correct native load leaf, pulls and separate fanlight; tiny selected
brick rectangle sits beneath the outer pier, needs properly interlocked
brick infill and chipped perimeter. The moulded arch is too regular,
door lintel less worked than the study. D3: right lower window, support
base and paving; repeated plain dark plinth and minimal moss. Overall
finish remains flatter, sharper and less humid than the generated
weathered stone detail. Full study and all near grey/finish native pairs
viewed, forced mids and distant matched camera pair viewed; separate
reverse, high roof and doorway close view opened. Wider 90-degree rotated
alternative still has the same joined bond pattern, apparent bearing and
threshold. The held-back views disclose smooth continuous string and
base courses, plain vertical seams at the true corner and modest roof
contrast loss at mid. The new full-width quoins visibly persist at both
cuts. No score assigned: this is a measurable step in family quality,
with material polish and reuse/placed fit still open.

The correspondence maps and exact original full native-resolution
images reproduce the checked pairs. pairs.json records all archive
digests and crop coordinates; the temporary duplicate native crops can
be regenerated rather than tracked separately.

## Replay and next experiment

Run from the workshop root with the existing Thorn game build environment
(KIT_PROFILE=game, prepared work/Thorn materials, roomkit/fabric, Embree,
Recast, NIF writer and renderer in PYTHONPATH):

    python cities/thorn/workshop/construction/old_keep_review.py --baseline --out /tmp/keep-proof
    python cities/thorn/workshop/construction/old_keep_review.py --out /tmp/keep-proof
    python cities/thorn/workshop/construction/old_keep_matches.py cities/thorn/research/Physical/old-keep /tmp/keep-native
    python cities/thorn/workshop/construction/old_keep_pack.py --out /tmp/keep-proof --scratch /tmp

Run native archive against the published proof's matches and study. The
next low-level experiment should carry damp joint-aligned stone beds into
the dark string and plinth, repair the vertical corner seam by true
alternating keyed returns, and replace the tiny brick patch with seated
brickwork within the repaired masonry's measured outline. Add clipped
dressed cornice profiles without losing eave contact. Generate a fresh
join/threshold and return study from this actual evidence; test one
near/mid rotated return and joined run. Accept no opening or load slot
movement, support minima at least the current 132 mm, repeat closed/open
body sweeps, actual side gap, texture/joint alignment and packed readback.
Treat scaling and larger irregular OldKeep/Return1 footprint as later L2
and L3 work with actual authoring, enclosing rooms and measured terrain.
