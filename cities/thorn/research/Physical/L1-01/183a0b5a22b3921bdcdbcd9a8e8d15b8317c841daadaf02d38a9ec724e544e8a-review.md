# 21 December 2026 — western shoulder of the sheltered stone link (L1-01, local trial)

The new close construction study uses the approved merchant street and the
actual prior sheltered sample at the upper connection. Its input receipt is
`study.txt`, with the exact built image input in `study-input.jpg`. No score
is awarded by this experiment, and the existing sheltered proof is retained.

## Fault, design and actual measurement

The previous sheltered atlas is freshly rebaked and verified byte-for-byte
against its recorded hashes. The tall west end of FactorLink intersects the
actual TilePass roof: near edge crossings 332/880 in opposing directions,
mid 170/339, collision 30/78. The link's top also lacks full horizontal
masonry bearing. `roof-scan.json` records the ray survey; the underside in
the first approximately 0.9 m is about 6.711 m above sample datum.

The optional west_shoulder=(6.65, 0.95, 0.85) lowers the end to 6.65 m,
holds that height for 0.95 m, then follows a rising continuous shoulder over
0.85 m. The short sloping body and weathering bands follow the measured
profile, with conservative sectional hulls. The clay roof, all other stock,
all row transforms, all sockets and the passage are unchanged. Six screened
alternatives are recorded in `screen.json`; the chosen high profile
satisfies the 50 mm gap criterion. Existing unmodified stock is byte-identical
for both cut mesh streams, hulls and sockets (`default.json`).

The full assembled candidate records zero edge crossings between FactorLink
and the tile roof in both directions for both visual cuts and collision.
Measured gaps: 76.529 mm near, 68.938 mm forced mid and 110.853 mm collision.
The old unsupported top is removed from the bearing envelope. At the west
end both the original 80% and expanded 98% collision width station arrays
have 126/126 active stations seated, with at least 150 and 100 mm sampled
horizontal overlap respectively.

The east structural section is unchanged and all samples through z=7.12 m
are seated, with minimum 120 mm at 98% width. The upper decorative coping
has an unchanged nine-point projecting lip at z=7.37 m. The first broad
bearing gate failed by including that lip as unsupported structural masonry;
its receipt is preserved. The revised gate separates structural horizontal
embed from the cap's vertical overlap and checks both. A second gate failed
because near geometry deliberately culls fully hidden material faces. The
second receipt is preserved. Re-baking just the link with KEEP_BURIED=1
reveals the exact unchanged exposed top and hidden overlap; the normal
packed scene keeps covered-face reduction (220 faces removed). The ray
measurement uses 720 samples per cut: minimum body/drip overlap is
100.898 mm near and 100.395 mm mid; drip/cap overlap 92.468 mm in each.
The assembled exposed top matches the uncullled audit and is within
3.484 mm of the intended profile at sampled points. These are bounded
geometry and bearing checks, not civil structural calculations.

All 48 opening/shade groups in both visual and collision comparisons retain
zero edge crossings and minimum measured clearance 51.289 mm. The eight
remaining awnings are unchanged. Two alternate rotated and translated
stock sizes passed near/mid envelope, collision and socket checks in
`stock.json`. Those alternate trials have no neighbour geometry: a
different actual roof interface still needs its own measured constraint.

## Visual inspection

Before/after upper and reverse cameras were opened at matching lens and
ordinary daylight. The visible stone penetration through the red roof
vanishes in the corrected view, including reverse and side views. The
separate continuous sloped stone cap remains below the uncut timber/clay
verge, retaining the red and bronze bands. No new major visible contact
appears. The full assembled street and forced-mid street still retain the
crossed gable, fountain and offset stair approach; the temporary stair and
missing upper city remain limitations.

The fresh study, grey and finish upper views, both reverse/side views and
both forced-mid lenses were opened. All 12 native reference crops and their
actual crops in the grey comparison, and all 12 reference and actual finish
pairs, were opened individually. Archive verification returned 12 matched
in each pass. `matches.json` contains the explicit feature/crop mapping
and `pairs.json` retains native tile bounds, source and archive hashes;
the reconstruction driver regenerates the full native archives without
25 MiB of duplicate full views and crops in Git. Observations per pair:

- A1 ridge: grey reveals continuous raised rolls and two fine ridge seams;
  finish needs local moss, pitted/chipped edge and individual roll ends.
- B1 upsweep: grey confirms continuous curved ridge geometry; finish
  retains a smooth broadly mottled surface with fewer irregular joints.
- C1 verge/stairs: preserved raised profile and provisional tread geometry;
  less irregular nosings and weathering, and sky where the city is owed.
- D1 shade: actual bracket and scalloped edge remain. Grey folds are simple,
  finish has a strong flat red face and needs hems and end hardware details.
- A2 roll beds: grey shows a continuous rounded roll and flat tile beds
  without individual overlapping small terminal cuts. Surface colour
  mottles repeat and fine clay chips/lichen are absent.
- B2 sweep and eave: roll taper follows the upturned roof. Grey has regular
  joins and smooth timber section; finish needs irregular grain and breaks.
- C2 actual shoulder: grey reveals two continuous solid trim bands below
  the verge and a short lowered sloped coping. Finish shows the cleared
  tile and stone joint, but thin straight seams, grey block joints and
  surface mottling are simpler than the study's hand-dressed mossy cap.
- D2 straight cap: continuous section and intact awnings, repeated masonry
  blocks. Material has broader surface stains, less chipped edges.
- A3 arch crown: grey shows the segmented bevel and largely flat vault;
  finish stone pattern supplies most small relief, timber looks regular.
- B3 arch impost/vents: arch ring and triangular ventilation rhythm are
  present, with shallower vent relief and smaller timber grain contrast.
- C3 cap/ochre wall: grey shows two layered bands and the solid upright
  wall, with small straight join lines. Finish has a visibly continuous red
  band and veneer, but the triangle and patch grain need finer irregularity.
- D3 vents: grey projection and small bevel are present; finish shows
  repetitive plaster/weathering, shallow trim and little chipped relief.

Identical-lens forced mid retains the corrected cap slope and separation,
but removes much clay roll depth and simplifies arch and tread relief. No
actual distance transition or runtime render has been tested. Context,
held-back higher skyline, final decorative and material detail remain open.

## Assembled use and export gates

The final dry-run retains all 17 route/user targets, 13 named station
positions and four standing user proxies, both sight tracks and finite
planned sight ray checks. All other actual mesh entries and sockets are
byte-identical. Exact east union remains within recorded city and land,
with minimum 0.2945 m extent at the south boundary and 0.1009 m hard
reserve clearance; this does not allocate finished rooms or revise district.

565409 near / 75584 mid triangles versus 564970 / 75368 before (+439/+216).
The readback uses actual Skyrim NIFs in the existing explicit scoped grid6
paving cut trial. 12 socket-selected actual fixtures; box and sampled vertex
over-four counts zero packed at both cuts, conservative sphere warnings
remain (9 near, 8 distant). Shape counts 655→366 near, 617→372 mid;
objects 86→47; 1155 collision boxes and 173 sockets preserved. Referenced
NIF MiB 11.592→15.939 near, 2.244→3.270 mid; these are file sizes, not
runtime memory. 789876 grouped corners and 66411 cut corners decoded with
zero tangent errors over 0.04. Max position error 0.00006103515625 units,
collision 0.000037208199557881017 units. 15 LOD candidates, 30 files
read back; L4=1009, L8=943 triangles within measured budgets. Engine
light/shadow budget, scene transition, occlusion and performance remain
unverified. Source-stability gate and all hashes passed.

## Replay and next experiment

From repository root with the existing workshop dependencies/environment
(see adjacent sheltered trial): run

    python cities/thorn/workshop/market/link_cap_review.py --prior cities/thorn/research/Physical/merchant/sheltered --out /tmp/new-link-proof
    python cities/thorn/workshop/market/link_cap_stock.py --out /tmp/new-link-stock.json
    python cities/thorn/workshop/market/link_cap_matches.py cities/thorn/research/Physical/merchant/link-cap /tmp/new-link-native

The source receipt records the immutable prior live source and staged
candidate hashes separately; once staged source is integrated, the stock
default must still reproduce the old atlas exactly. This trial is opt-in:
the previous workshop scene is unchanged. Future assembly must select the
measured variant and recheck clearance in its new placement.

Next measured architectural experiments: retain this under-roof clearance
and bearing while adding locally varied clay roll ends and ridge joints,
timber eave and triangular relief/weathering from the close study. Compare
at the same lenses, test alternate real roof context, verify near/mid
silhouettes and actual transition. Keep 48 openings and the 17 route
targets clear, preserve sockets and re-run packed measurements.
The monumental skyline and complete actual city/rooms are still unpaid
scope; no L1-01 completion is claimed.
