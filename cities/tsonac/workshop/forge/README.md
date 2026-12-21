# Tsonac · the smith’s fire surround

| Near | Grey | Forced mid |
| --- | --- | --- |
| ![Fire surround](trial/near.jpg) | ![Stone and metal in grey](trial/grey.jpg) | ![Same camera at mid](trial/mid.jpg) |

[Study](../studies/Fireback.png) · [Masons’ Lane](../../concepts/studies/06-Masons-Lane.png) · [Flue and drains](trial/high.jpg) · [Soffit](trial/low.jpg) · [Foot](trial/shoe.jpg) · [Foot in grey](trial/shoe-grey.jpg) · [Measurements](trial/report.json)

## What fits

The [generator](../../../../kits/arnesian/forge.py) supplies fixed masonry and metalwork for an open forge bay. The segmental ring beds against a continuous lining. Worked piers carry stepped caps, inset mineral colour and two riveted plates. Their bronze relief uses the stepped hook from Thorn’s Tsonac merchant porch. The collector has a folded inner skin and an open throat. The fixed slab spans the full workstation footprint between side grates. Five local losses in the [trial](trial.py) wear the foot, arch and jambs.

The sample has 2.12 m nominal clearance between basalt shoes and a 3.38 m foundation, 270 mm of which beds below paving. The kit accepts 2.06–2.46 m openings. The [study brief](../studies/Fireback.txt) suggested 2.6 m overall. Keeping the 1.807 m provisional station, lateral tolerance and broad load-bearing jambs led to a wider, deeper assembly. The isolated trial exposes its foundation. Seat it to Z = 0 in continuous paving when testing the arcade.

| Local datum | Metres, XYZ | Follow-up |
| --- | --- | --- |
| Forge | 0, −1.623, 0 | Keep the front towards −Y. Measure the installed working face, striking arc and entry markers. |
| Grate beds | ±1.405, −1.952, −0.106 | Fit the sump outlets into site drainage. Confirm ash removal, raised edges and quench-water routing. |
| Flue | 0, −0.1675, 3.527 | Continue to the roof. The visual throat clears a 340 × 46 mm vertical probe. Collision approximates the hood as solid overhead. |

## The former collision gap

[Thorn’s hood test](../stock-audit/README.md) found that moving a Gideon station box 223 mm towards the flue left collision clear while entering visible stone at both cuts. The new surround moves the inner faces outwards. The 1.807 × 1.240 × 1.595 m allowance clears at the original socket and after the full shift. A first draft placed the visual bearing 5–6 mm below collision. A common zero datum now meets all 399 support rays per cut across both positions, including the four corners.

| Test, measured in mm of travel | Near | Mid | Collision |
| --- | ---: | ---: | ---: |
| First left strike after the 223 mm shift | 158 | 157 | 157 |
| First right strike after the shift | 159 | 158 | 157 |
| First rear strike from the socket | 620 | 620 | 621 |

The test uses the [shared triangle and box checks](../../../../review/clearance.py) with a 0.1 mm inset. All cuts hit both ±270 mm side controls and the 780 mm rear control. The trial uses separate provisional standing boxes for smith and learner, each 916 × 916 × 1846 mm from the [historical Thorn survey](../../../thorn/fit_trial/requirements.json). It also checks a 3.5 × 1.08 × 2.33 m passing lane. These spaces extend onto adjoining paving. Their surfaces, routes, movement and occupancy need a complete site test.

## What changed on inspection

The first grey and finished views exposed a central rivet hidden by the crownstone, oversized firebrick and a cropped pad. The revised hood has paired seam rivets, the arch has a four-part red inlay, and smaller heat tiles close against the firewall. The first revision reused a diamond dimension for the lining radius, leaving two visible projections under the arch. Separate dimensions and a clearance probe beneath the keystone address this. The final front, high, low and foot views were inspected with both grey studies and the forced mid. The mid cut combines individual green tesserae, broadens the keystone and loses small seam rivets. The plate spiral projects where the study shows a cut line. Hood reflections, more local soot, pitting and chipped stone remain to review in engine lighting. One reverse-facing pixel appears in each near front view. The other five views recorded zero.

## Export receipt · 21 December 2026

| Cut | Triangles | Shapes | Indexed vertices | NIF bytes |
| --- | ---: | ---: | ---: | ---: |
| Master | 402,118 | — | — | — |
| Near | 10,890 | 7 | 14,588 | 537,461 |
| Mid | 2,058 | 7 | 4,202 | 149,630 |
| Collision | 180 | 15 boxes | — | Included in near |

The workshop exporter used the temporary Gideon namespace. Independent decoding matched all 32,670 near and 6,174 mid corners to within 0.001 mm, verified vertex colours byte for byte and repeated the clearance results including decoded collision. Surface-area weighted medians across cuts span 1,015–1,026 texels/m for stone and mineral paint, 1,596–1,597 for heat tile and 2,047–2,049 for metal. A single assembly exceeds the [planning reference](../../../../skills/derive-architecture-kit/references/skyrim-se.md) of 8,000 triangles for a four-metre piece. Four visible copies would submit 43,560 near or 8,232 mid triangles across 28 shapes before batching. Investigate lower-cost seam rivets, backing and tile returns before repetition. No installed performance or runtime use has been measured.

## Rebuild

Run from the repository root. The three tests use both cuts, a quarter turn, both width limits, seed changes, bare and painted surfaces, repeatability and invalid input. For the trial set MATERIALS to the prepared Thorn maps. Set NIF_WRITER to the v3 executable and add the game project containing tools.navmesh to PYTHONPATH for the export receipt. An offline run without NIF_WRITER skips SSE readback.

~~~sh
python -B -m unittest discover -s tests -p 'test_arnesian_forge.py'
python -B cities/tsonac/workshop/forge/trial.py "$MATERIALS" --out work/TsonacForge/repeat
~~~

[Service records 3 and 4](../../authority/furnishing.json) share the provisional request `forge-and-anvil`. Keep it unbound until the integration team confirms a winning FURN with CraftingSmithingForge, both menu actions, actual model contact, markers, user motion and exit. Split and remeasure if one station cannot fulfil both. Test the grave-iron quest stage, scheduled use, activation and save/reload. Keep the wheel, armour bench and their operators in separate bays. Use [Thorn’s current furnishing process](../../../thorn/ITEMS.md) for measured placement in the registered game space. The trial supplies no fire, tool, crafting model, deployment manifest or gameplay record.
