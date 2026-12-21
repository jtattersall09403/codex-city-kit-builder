# Bearing and wear · Thorn and Fort Thornmoth

21 December 2026 · L1-02 · game profile

The [previous survey](joints.md) found intact skins. Testing the supporting members separately exposed three faults behind those surfaces. The [registered build](bearing/registration.json) includes the repairs. All views below show actual packed pieces with near materials, neutral near geometry and the distant cut from one camera. The right column deliberately holds magnification fixed.

## Roof intersections

![Valley, inner turn and underside at Saint Roris and the palace](bearing/valleys.jpg)

[Before](bearing/before.json) and [after](bearing/valley.json) are independent measurements of the running roof and its return. The collision strips used a transverse axis that moved away from the adjacent plate as the return fell. Aligning the long axis with the fall and projecting the four corners retains the bearing. A separate test of the foremost corner caught another 21 mm beyond the allowed lip. Including the half thickness in the trim keeps the box within 135 mm of the front datum.

| Host | Collision sections short before | Short now | Least near / distant / collision bearing |
| --- | ---: | ---: | ---: |
| Saint Roris | 304 of 516 | 0 | 340 / 335 / 275 mm |
| Thorn Palace | 568 of 774 | 0 | 310 / 310 / 295 mm |

For each plate, 43 transverse stations start 5 mm inside its two edges. At each station, measure heights from above and below both isolated roof batches on a 5 mm grid along the run. Require 20 mm common vertical depth over at least 50 mm continuously. The calculated intersection centres the search window. It supplies neither measured surface. All 3,870 sections meet this test. Pulling the return out 940 mm breaks the test on both buildings on each stream. These figures are projected spans of the outer surfaces. They exclude the ornamental crest and the supporting wall.

The [low light](bearing/valleys.json) shows the ribs terminating below the rising run at both valleys. The tile lips lose their narrow highlights at distance. The two folded silhouettes, raised return and dark recess under the ivory band remain legible. In the underside view the brace reaches the light-coloured post and the lower gallery roof.

![Gallery tie, reed eave, post foot and pointed rake](bearing/timber.jpg)

In the [timber study](bearing/timber.json) the oak tie and plaster wall cast separate shadows along Riana's covered walk. Wear rounds the beam arrises, leaving the recessed seat covered. The binding on the reed corner remains visible at both distances. The individual strands merge across the distant fringe. The palace post meets the lower valley plate. The two pale dressed edges at Saint Roris cross over the triangular opening at the same height in both cuts.

### Gallery and axial ties

Run `OPENBLAS_NUM_THREADS=1 python tests/test_thorn_gallery_bearing.py` from the repository root. Each case uses game-packed oak and end grain without the plaster and tiles. Side probes cross a 52 mm strip along each post, tie, purlin and diagonal brace, with seven tracks and a maximum 1 mm step along each. A probe must find wood within 218 mm of the member centre plane.

| Assembly | Side probes per cut | Misses near / far | Projected lap near | Projected lap far |
| --- | ---: | ---: | ---: | ---: |
| Saint Roris | 214,844 | 0 / 0 | 209–233 mm | 209–234 mm |
| Palace | 243,040 | 0 / 0 | 138–142 mm | 207–231 mm |

For each upper post, cast up to the post foot and down independently onto the lower timber assembly over a 120 × 100 mm core on a 5 mm grid. The 525 pairs per post measure projected overlap with the first surviving timber face. Removal of hidden faces can change that depth. The separate collision test puts the post foot 2.4185 m above the threshold, within the column head.

At the butt between the porch tie and the next walk, different weathering opened the right end on the old build. Of 14,399 transverse samples in a 30 × 118 mm strip, 63 missed near and 396 missed far. The maximum open width sampled on a row was 0.25 mm near and 1.25 mm far. A recessed oak tongue now extends 108 mm either side of each porch tie end. All 115,192 samples across left and right, plain and pointed junctions, near and far, now meet timber. The porch changes from 1,453 / 448 to 1,473 / 472 triangles. Collision and sockets are unchanged. These are contact and coverage tests, with no load simulation.

![Roof cover, knee, hoist and approach](bearing/landing.jpg)

The [working ends](bearing/landing.json) retain the D2 raised deck, free middle and side stair. The new rails sit below the tile plane. Under the eave the diagonal returns into the wall post. The dark hoist iron remains distinct from the tie against the sky. Each plank nose catches a separate light band at the Ulvarys approach. The small cord wraps simplify at distance.

## Working ends at GuildGranary and Ulvarys

Run `python tests/test_thorn_loading_bearing.py`. Both use the same three loaded stock keys in the same frame as the central rear bay. The prior hood had a falling timber rail under a level eave. Near the wall the posts passed up to 108 mm through the plate. At the nose the inner rail shoulder was 58 mm below it. A level rail and shortened post seat under each slope. The forward braces now terminate in the tie and rake. The hook socket remains at 3.181 m. The hood uses 3,604 near and 416 distant triangles and four collision boxes.

| Packed surface witness | Near minimum mm | Distant minimum mm |
| --- | ---: | ---: |
| Cover over timber behind the front verge, 66,864 samples per cut | 12.89 | 10.99 |
| Side rail into roof plate, 1,146 samples per cut | 37.02 | 37.08 |
| Hood wall posts and hoist beam into host skin, 83 samples per cut | 141.15 | 137.90 |
| Ledger into rear bay skin, 31 samples per cut | 7.19 | 6.10 |
| Eleven planks on three joists, 33 samples per cut | 4.75 | 5.80 |

These are ray overlaps of finished surfaces. The wall skin includes projecting trim. The static hoist still needs interaction and carrying trials.

### Fasteners

In the same test, compare independent transverse sections of the packed metal and the oak at its seat. Use a 5 × 5 grid over a 32 mm square on each bronze band of the walk and porch, four hood straps, the hoist plate and six platform shoes. Across 375 sections on each cut the minimum projected common widths were 274.33 / 262.33 mm for the galleries, 157.16 / 162.50 mm at the hood and 205.72 / 209.31 mm on the platform. This tests geometric seating of the visible fittings. There is no simulation of mechanical strength.

## Reset stone and garrison

![Niche beds and drill-yard masonry](bearing/beds.jpg)

The [second light](bearing/beds.json) shows the pale arch blocks stepping into the springer at First Burning and the crown closing over the Nine precinct. The edges catch interrupted highlights and retain the joints through the distant cut. In the third row the continuous belt turns the corner behind the quoins of MothBond. The projecting heads shade the window bars. The captain's house retains its red hip, double row of lights and paired pennants across the switch. The green horizontal band reads distinctly from the older pale stone. Compare the [previous garrison](garrison.jpg) and [interior returns](inside.jpg).

## Combined review

- The four sheets add 48 frames at 16 positions. The 32 textured frames contain 4,478,976 camera samples. Back-face culling loses no sky coverage and moves no depth over 1 mm. This includes 1,005 reverse first hits. The earlier lamp-edge discrepancy at 448 pixels remains a raster check. See the [independent rays](bearing/edges.json).
- The [envelope replay](bearing/envelope.json) covers 18 installed combinations of five traditions, including the fort, with 36,178,434 wall and roof probes across the three streams. Zero misses. In 52 interiors, 252 eyes per cut gave zero escapes over 4,128,768 directions per cut. [All extents](bearing/scale.json) match the previous millimetre survey. The [counter trial](../L1-03/dec21/README.md) separately verifies the revised relief against all 52 originals.
- The [91 lines](bearing/thorn-walks.json), [187 local segments and 278 return journeys](bearing/through.json), [entrances](bearing/entrances.json), [occupied trials](bearing/occupied.json) and [gate closures](bearing/locks.json) passed. These checks retain the separate fort access. They use trial terrain at the scale recorded in the [site brief](../../../STATUS.md).
- Review scope is the five envelope families and their indoor stock. The previous [hip study](hips.md), [gaol and historical returns](joints.md) and this contact review cover the exposed construction seams in the representative set. The samples leave finite spacing, hidden intersections and final game culling to verify. The timber and stone seats retain their profiles at both cuts. Surface response, hidden triangle cost, water contacts and installed street joins remain distinct subjects.

### Repeat

Use the build and review commands in the site brief. Run the three bearing tests from the checkout, then use fresh output directories in the staged site.

~~~sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
python tests/test_thorn_valley.py
python tests/test_thorn_gallery_bearing.py
python tests/test_thorn_loading_bearing.py
cd work/Thorn
python src/valley.py
python src/edge_probe.py
python src/scale_survey.py
python src/envelope.py
for group in timber beds valleys landing
do
    python src/joint_study.py "Review/Replay-$group" --width 432 --groups "$group"
done
~~~
