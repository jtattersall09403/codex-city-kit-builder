# Quay House kitchen

| Near | Grey | Forced mid |
| --- | --- | --- |
| ![Kitchen with cooking and work spaces clear](trial/near.jpg) | ![Grey relief](trial/grey.jpg) | ![Kitchen at mid](trial/mid.jpg) |

[Dedicated study](../studies/Hearth.png) · [Worktop and feet](trial/prep.jpg) · [Through the flue](trial/low.jpg) · [Collector from above](trial/rim.jpg) · [Measurements](trial/report.json)

## Building the support

The [stock](../../../../kits/arnesian/quay_hearth.py) is a wall-backed domestic surround. Set Z = 0 at finished floor, with the kitchen facing −Y. The sample is 3.64 m wide and 1.62 m deep, with an open flue at 2.96 m. The basalt firepad replaces a 2.46 × 1.62 m floor panel. Its top meets Z = 0. Allow 155 mm nominal depth for its bed and approximately 12 mm of penetration for the separate worktop pier. The trial shows these normally buried edges. Continue the rectangular throat through the roof and check the joists and fire clearance in the actual inn.

The [brief](../studies/Hearth.txt) proposed a stone collector and a 2.04 m lintel. The generated study shows three sloping tiers of riveted iron and pale dressed uprights on dark shoes. This example follows those forms, with the soffit lowered to 1.78 m to retain three folded tiers within the overall height. The central appliance allowance ends at 1.53 m. Keep people outside the mouth. A pair of inward scrolls reuses the [merchant porch](../../../../kits/thornmarsh/tsonac_bay.py) carving on a shallow bed, with a smaller version struck into each iron plate. The 1.84 m clear span between the shoes can vary from 1.80 to 2.10 m. The right ledge moves with the right pier.

The kitchen serves the [Quay House cooking request](../../authority/furnishing.json) for service 15. The local sockets are trial datums only. The inn has no registered room here. No fixed reserve was consumed. No owner, staff member, active furniture, native item or recipe was assigned. The outdoor court and Cook Row have separate cooking requests.

| Local datum | XYZ metres | Use |
| --- | --- | --- |
| cook | 0, −0.910, 0 | Provisional centre of the cooking footprint |
| prep | 1.820, −0.635, 0.910 | Centre of the 1.18 × 0.72 m cold ledge |
| flue | 0, −0.790, 2.960 | Join above a clear 600 × 470 mm smoke path |

## Physical checks

The [trial](trial.py) reads the historical [Thorn Dock Tavern reserves](../../../thorn/fit_trial/requirements.json). It borrows the 1.56 × 1.10 × 1.53 m cooking envelope, the 916 × 916 × 1,846 mm worker envelope and 1.21 m separation. The provisional cook faces +Y at (0, −2.12). A second worker at (1.82, −1.571) faces the cold shelf. The two simultaneous stances clear each other, the pot and a 4.36 × 1.08 m cross passage. Each straight approach and exit from this passage clears the other occupied station. The cook can sidestep to the prep lane with the prep stance empty. The swept boxes allow 2.33 m overhead. The room must provide flooring and navigable connections for all these routes.

The shared [clearance checks](../../../../review/clearance.py) found zero intersections for the nine test spaces at both game cuts and in collision. A control displaced each of the lateral transfer, prep worker, proposed load and smoke path into material. All four intrusions were detected in every stream. First appliance contact was measured in millimetres of travel from the nominal socket with a 0.1 mm inset.

| Travel | Near | Mid | Collision |
| --- | ---: | ---: | ---: |
| Left | 141 | 140 | 141 |
| Right | 141 | 140 | 141 |
| Back | 156 | 156 | 159 |
| Up | 250 | 252 | 251 |

The 759 appliance and 273 worktop rays per stream agree with the contact heights within 0.1 mm. The worktop has one local 940 × 550 mm support polygon at 910 mm and a tested 640 mm overhead allowance. Exclude the hot side, back wall and bevel. Upward samples under the slab and pier found beds 153.91–156.85 mm and 11.04–12.28 mm below the reference floor across the visual cuts. Check these against actual floor triangles when assembling the room.

The first front view revealed daylight beside the right jamb. Extending the upper backing closed that gap. A rear ray check then caught a second opening at X = 1.209 m, Z = 329 mm beside the low pier. The wider pier now closes the seam. All 31,320 wall rays and 9,581 upward rays around the smoke path hit in each stream. These are samples of two joints. The upper collision follows the rolled steps with conservative rectangular rings. The iron plates and small relief project beyond the simplified jamb boxes.

## Rendering and transfer

All six images were inspected. The forced mid retains the working profile, stepped collector, paired spirals and iron plates. It merges the two tile rows, flattens firebrick returns and drops rivet heads, local chips and the bracket lozenges. The sample has larger firebrick, a deeper shadow at the right cheek, darker iron and narrower uprights than the study. The shelf uses a continuous slab to preserve one level bearing. Review the sharp shadow boundary, soot pattern, oblique views of the mid fireback and collector highlights in the dressed room. The workshop renderer recorded zero reverse pixels and zero missing maps in the six views.

| Cut | Triangles | Shapes | Indexed vertices | NIF bytes |
| --- | ---: | ---: | ---: | ---: |
| Source master | 244,156 | — | — | — |
| Worn near | 7,642 | 7 | 11,822 | 432,858 |
| Mid | 1,270 | 7 | 2,623 | 94,371 |
| Collision | 480 | 40 boxes | — | Included in near |

The temporary Skyrim SE transfer used the stock writer and its Gideon texture namespace. Readback checked all 22,926 near and 3,810 mid corners within 0.001 mm and matched vertex colours byte for byte. Decoded visuals and collision repeated the clearance and contact results. Area-weighted medians run from 1,020 to 1,026 texels/m for stone and paint, 1,596 to 1,597 for clay and 2,048 for iron. Check the 40 collision boxes and seven shapes in the furnished inn before any repeated use.

Follow the [Thorn furnishing process](../../../thorn/USABLE.md) and [Tsonac routing](../fixtures/) at installation. Resolve the winning CraftingCookpot FURN, mesh, marker, effects and workbench data. Verify targeting, recipe, approach, motion, exit, ownership, reuse and reload for a player and a scheduled cook. Register the cold top as a fixed support only if commissioned. Recheck its transform, contacts, polygon and room atlas before placing separately owned smoked fish, saltrice or table service in the full [room solve](../../../thorn/ITEMS.md). Keep the rentable bed accessible.

## Rebuild

Run from the kit root. The three tests need the normal workshop dependencies. For rendering, use prepared Thorn maps. Set NIF_WRITER to the v3 executable and add the game checkout containing tools.navmesh to PYTHONPATH to repeat the SE receipt. Without that environment the trial skips the transfer. The temporary atlas and NIFs are removed at exit.

~~~sh
python -B -m unittest discover -s tests -p 'test_arnesian_quay_hearth.py' -v
python -B cities/tsonac/workshop/hearth/trial.py "$MATERIALS" --out work/TsonacKitchen/repeat
~~~
