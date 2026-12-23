# Market return and rain course

The [study](../studies/MarketReturn.png) puts a side counter behind the painted head. This physical test uses the [weathered lintel](../patina/), [screen stock](../screens/) and [new masonry returns](../../../../kits/arnesian/return_course.py). The sample includes a rear turn and a receiving room. The two side pieces hold the line of the neighbouring shop fronts. The screen here is in the serving position. Its opening beneath the roll and oblique sightlines remain open.

| Near | Same view in grey | Forced mid |
| --- | --- | --- |
| ![Joined front](front-near.jpg) | ![Front construction](front-grey.jpg) | ![Mid front](front-mid.jpg) |
| ![Counter](sill-near.jpg) | ![Sill and brackets](sill-grey.jpg) | ![Mid sill](sill-mid.jpg) |
| ![Approach](step-near.jpg) | ![Split treads](step-grey.jpg) | ![Mid steps](step-mid.jpg) |

[Rear of lintel and timber seats](rear-near.jpg) · [Packed and SE measurements](report.json) · [Target comparisons](../studies/MarketReturn.json)

## Fit

Enter towards +Y from the wet flags. The 3.60 m head keeps its original sockets and profile. The roof beds behind its back and covers the two cedar ties and three crossing timbers. A 1.40 m mat on five bindings faces the passage from the right. Its head sits 2.15 m above the inner floor and its drop is 1.04 m. The knotted pull clears the 880 mm sill by 24.86 mm near and 23.50 mm at mid. The rear service opening is offset 200 mm left. A turn leads right into the room behind the counter.

The [probe](contact.py) checks the independent surfaces and the collision boxes using the same positions on the packed cuts and decoded SE output. The minimum overlaps below are measured at the embedded joints.

| Test | Samples per cut | Near | Mid | Collision |
| --- | ---: | ---: | ---: | ---: |
| Pier to side return | 3,298 | 19.87 mm | 17.83 mm | 40 mm |
| Lintel to roof backing | 2,912 | 25.19 mm | 24.51 mm | 26 mm |
| Feet on plinths | 960 | 10.54 mm | 10.28 mm | 11.50 mm |
| Lowest clear headroom | 2,121 | 2,248.33 mm | 2,248.09 mm | 2,250 mm |

Four swept boxes cover the approach, rear opening, turn and receiving side of the counter. They are 2.15 m high, with a minimum width of 1.02 m at the turn. All clear. Three controls moved into the sill, rear header and corner all strike geometry. Four longitudinal tracks sample 2,564 floor points per cut. The maximum adjacent near rise over a 10 mm sample interval is 135.34 mm. The nominal steps are 140 mm high and 475 mm deep.

A 54 mm watercourse cuts both treads. The sampled beds fall 21.15 and 20.28 mm towards the street across 384 mm. Collision bridges the groove. These measurements establish the direction of fall. Standing water, flow, actor movement, pathfinding and a wet surface in the installed game still need separate checks.

## Cost and transfer

| Item | Near triangles | Mid triangles | Near / mid shapes |
| --- | ---: | ---: | ---: |
| Original painted head and piers | 7,953 | 1,452 | 5 / 5 |
| Returns and sill | 4,388 | 204 | 4 / 4 |
| Roof and bearings | 762 | 180 | 6 / 6 |
| Steps, floor and wet road sample | 6,181 | 208 | 5 / 4 |
| Service turn | 146 | 48 | 3 / 3 |
| Receiving room | 895 | 120 | 4 / 4 |
| Serving screen | 5,342 | 940 | 5 / 5 |
| Flanking piece, each of two | 5,543 | 1,060 | 7 / 7 |
| **All nine placements** | **36,753** | **5,272** | **46 / 45** |

Eight unique statics require 1,403,290 near and 264,502 mid NIF bytes. The ninth placement reuses the flanking stock. With no culling, twelve uses of the return and sill alone would submit 52,656 near and 2,448 mid triangles across 48 shapes per cut. A whole street requires a separate visibility and lighting measurement. Adjacent bays share road and wall work.

The trial exports and decodes all sixteen NIFs. It checks coordinates, vertex colours, collision corners and layer 1. The [binding helper](../../../../targets/skyrim-se/locale_bindings.py) then associates the derived freestone and patina pairs with Tsonac in memory. The images use the original baked maps and packed vertices in the offline renderer. The adjacent wall repeats its streaks, the green neck tiles merge, and some sill shadows disappear at mid. Inspect the threshold joints, approach highlights, service doorway contrast, textile privacy and collision on a moving in-game camera.

## Rebuild

Use the same environment as the [patina trial](../patina/). MATERIALS points to the full prepared map directory. PATINA_MATERIALS points to the measured three-substrate palette. A fresh temporary overlay leaves both source folders intact. Include the SE writer and tools.navmesh to reproduce the transfer.

~~~sh
python -B cities/tsonac/workshop/returns/fit.py "$MATERIALS" "$PATINA_MATERIALS" work/Stone/repeat-return
python -B -m unittest discover -s tests -p test_arnesian_return_course.py
~~~

The [tests](../../../../tests/test_arnesian_return_course.py) also exercise a rotated 4.05 m return with a shifted seat, 520 mm treads and a different drain position.
