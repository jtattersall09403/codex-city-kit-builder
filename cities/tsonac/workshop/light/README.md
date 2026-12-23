# The market lintel under moving sun

| Earlier near | Grey relief | Earlier mid |
|---|---|---|
| ![Damp stone](../patina/detail-near.jpg) | ![Construction](../patina/detail-grey.jpg) | ![Mid cut](../patina/detail-mid.jpg) |

| Low sun from the left, near | Low sun from the right, near |
|---|---|
| ![Cast shadows cross three bosses](west.jpg) | ![Light catches the opposite edge](east.jpg) |
| **Left sun, packed mid** | **Left sun, trial mid** |
| ![Stock mid switch](mid.jpg) | ![Retained patches and warmer red](test.jpg) |

The new renders use the two [exported meshes and compressed maps](../budget/) with the 44 mm detail camera from the [patina study](../patina/). Follow the pale patch on the right pier and the dark stain over the middle boss between cuts. The new light passes include a specular term. All measurements below use paired offline renders before JPEG compression.

## What changed at the switch

The packed mid moves the mottling across the coping and piers. On the detail camera, the typical patina sample moves 686 texels around a 2,048-pixel repeat. The two cuts also sample different amounts of weathering. At the same camera the mid patina vertex multiplier is 7.05 linear byte units darker on average.

The [trial operator](../../../../kits/arnesian/light_response.py) projects the coarser triangles back onto the matching near material over ±22 mm. It fits one translation per connected texture chart using area-weighted circular means of the repeat offsets. The trial preserves triangle positions and checks binary16 coordinates for winding, edge distortion and area changes. It moves 64 of 108 patina charts and 13 of 34 green charts. Ten of the wrapped stone charts use the principal face towards the street. Both cuts retain their original triangle counts and texture budgets.

| Lens | Median patina drift, packed → trial in texels | Mean mid minus near in display codes | Mean absolute change in display codes |
|---|---:|---:|---:|
| [Detail](../patina/detail-near.jpg) | 685.97 → 8.64 | −3.73 → −0.65 | 24.50 → 16.97 |
| [Front](../patina/front-near.jpg) | 598.55 → 7.42 | −3.48 → −0.64 | 21.93 → 15.01 |
| [Underside](../patina/underside-near.jpg) | 18.44 → 6.36 | −1.69 → +0.18 | 18.05 → 14.19 |

At the detail lens the green bed's median shift falls from 339.25 to 2.51 texels. Its mean absolute change falls from 17.05 to 11.05 display codes. Outliers remain. The 95th percentile patina shift is 755 texels. The mid loses separate green neck stones and flattens the left boss. The trial requires a fresh export and in-game switching check before use.

## Pigment trials

The red and green regions nearly coincide in brightness from underneath. At the weakest of 13 sun directions the median oxide falls 1.17 codes below the green. A uniform 1.28 multiplier lifts this difference to +6.30. At +1 EV it increases the fraction of detail-camera near samples clipping any channel from 2.80% to 3.39%.

The retained trial multiplies oxide vertex RGB by (1.00, 1.28, 1.13) on both cuts. It keeps the weakest underside difference positive at +3.51 near and +6.32 mid at standard exposure. At +1 EV, 2.80% of near and 2.58% of mid detail samples clip. Packed mid clips 2.33%. The trial also balances the mid to near area-weighted vertex luminance, using projected street area on patina. Mid gains are 1.0483 patina, 0.9557 oxide and 0.9747 green. The dark score and pale bosses retain their packed colours. The records include the area-only, uniform oxide and warm trials before the final UV adjustment.

## Moving highlights and distance

13 sun positions sweep from −75° to +75° across the front at 18° elevation. The two cuts use the same 16,384 rays per view sampled from first hits on the same material within 20 mm. The detail lens has 265,572 eligible pixels. The front has 185,232 and the underside 345,506. Display codes use the Rec. 709 weights on sRGB after exposure. The reported differences between cuts use each matched pixel at each angle. For colour separation, each region uses its median at each angle.

| Forced size on the detail view | Near original | Near weathered | Mid original | Mid weathered |
|---|---:|---:|---:|---:|
| 2,048 | .01210 | .01185 | .01262 | .01221 |
| 1,024 | .01197 | .01164 | .01250 | .01201 |
| 512 | .01172 | .01117 | .01224 | .01154 |
| 256 | .01141 | .01047 | .01194 | .01084 |

The table gives RMS frame-to-frame change in the linear specular term where both adjacent samples reflect direct light. Original and weathered maps run on the same damp cuts. The [report](report.json) records every level through 1 × 1 and the count of positive pairs. At 1K the weathered near has 124,999 such pairs. The ordinary detail render selects a median level of 2.38 using projected texel area and trilinear filtering. The nearest underside and distant front views reach median levels 2.04 and 2.79 on the near cut.

The independent side and rear cameras still show large shifts. Mean patina drift in texels changes from 637 to 567 on the left, 633 to 517 on the right and 516 to 481 at the back. A single wrap across four faces cannot follow every independent dressed block. Check separate face charts on exposed returns.

The [sweep](sweep.py) decodes BC1 in linear light and BC3 with its mask in alpha. Across both exports the split-component vector follows increasing U and the packed tangent follows increasing V, with median direction cosine above .98 per material. Green is already reversed in the exported normal. The offline shader uses these axes, the shared gloss and strength, a half-vector lobe, seven ambient rays and direct visibility. In-game filtering, tangent interpretation, the animated switch and surrounding bounce light still require inspection. This test covers one stone assembly.

## Reproduce

Use the [budget setup](../budget/README.md) to rebuild the original and weathered fixtures in distinct scratch folders. The sweep validates the saved camera images, both NIFs and both sets of DDS files by SHA-256. Supply a new output directory. Run from the repository root with the Argonia project on PYTHONPATH.

~~~sh
OPENBLAS_NUM_THREADS=1 python -B cities/tsonac/workshop/light/sweep.py \
    work/TsonacBudget/changed/Data \
    work/TsonacBudget/original/Data/textures/Argonia/Gideon work/TsonacLight/check
python -B -m unittest discover -s tests -p test_arnesian_light.py
~~~
