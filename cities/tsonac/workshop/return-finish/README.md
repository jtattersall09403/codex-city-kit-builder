# L1-02 · Handed market walls and service opening

[Study target](../studies/MarketReturn.png) · [Original bay](../returns/) · [Measurements](report.json) · [Door from the counter](service-near.jpg)

| Near | Grey | Forced mid |
|---|---|---|
| ![Market front](front-near.jpg) | ![Worked stone beds](front-grey.jpg) | ![Front at mid](front-mid.jpg) |
| ![Rear of the head](rear-near.jpg) | ![Timber seats](rear-grey.jpg) | ![Rear at mid](rear-mid.jpg) |

The street view in the [first return](../returns/front-near.jpg) repeated one stone wall, including the long black stains across the lower courses. These two [wall variants](../../../../kits/arnesian/return_finish.py) use seven staggered courses in the same mineral field as the piers. The left wall has 32 facing stones, the right 31. Each stone receives its own texture offset, exposed lip, bed and joint. The recessed backing closes the joints. Both walls carry a separate instance of the same carved head, retaining the wavy red band.

The [service opening](service-near.jpg) now has two limestone jambs, projecting feet and a stepped head in front of the existing stops. The door surround receives splash near the feet. The upper courses sit under the timber cover. The turn behind remains open on the right. The sun reaches the right foot and part of its shaft. The right corner and the face behind the turn are still visible in the approach, and the inside return still carries the original coursed map.

## Screen measurements

The original and revised front views share the camera, 880 × 660 resolution, eight ambient samples and sun. The check projects fixed rectangles on a plane at Y = 3.067 m through that camera. Each value is the median luma of the saved JPEG pixels on a 0–255 scale, with RGB weights 0.2126, 0.7152 and 0.0722. The difference is the mean of the three frame medians minus the opening median. These measurements apply to this offline view.

| Region | Pixels | Previous near | New near | Previous mid | New mid |
|---|---:|---:|---:|---:|---:|
| Left jamb | 842 | 44.99 | 63.91 | 45.17 | 56.28 |
| Right jamb | 655 | 60.20 | 83.41 | 57.63 | 75.77 |
| Header | 498 | 48.63 | 70.40 | 54.62 | 76.51 |
| Opening | 15,392 | 33.86 | 33.86 | 33.86 | 33.86 |
| Difference | | 17.41 | 38.71 | 18.61 | 35.66 |

The front grey pass shows the bevels along both walls. At mid the joints widen and some narrow nicks disappear. The rear view looks outward under the cedar ties. Its mid cut has a single reverse pixel and loses the small bevels above the mat. The central green neck and the floor joints still simplify at mid.

## Fit and repeated stock

Use `flank(f, hand=-1)` at X = −3.60 and `flank(f, hand=1)` at X = +3.60. Each uses `runoff(hand)` on its local body. Four tracks begin at the joint positions of the seed 6 coping, split sideways at the beds and spread at the foot. Mount the [fitted](../contact-fit/) seed 6 weathered cornice at Z = 2.418 with its four local cap plumes. Use `ceiling(f)` and `shelter()` on the central roof. The original central head, blind, counter room, steps and service turn remain the [first market fixtures](../returns/fit.py). The [assembly script](check.py) shows the complete placement and source recipe.

Both cuts were sampled at 66,079 paired front points on a 12 mm grid. The mean absolute surface offset between the two walls is 6.600 mm near and 7.492 mm at mid. The optical depth multipliers differ by more than 0.5 at 34,108 points per cut. Deliberately copying the left wall's depths or its projector field onto the right triggers separate repeat failures. All 82,764 horizontal probes across the two upper joints met stone in each packed cut.

The packed assembly and decoded SE assembly each clear four swept passages and strike all three displaced controls. Minimum clear heights from 2,121 samples are 2,244.10 mm near, 2,243.71 mm mid and 2,243.00 mm in collision. The fitted header lowers collision clearance by 7 mm. All twenty NIFs were decoded and checked before in-memory Tsonac material rebinding. The largest collision corner error was 0.000257 mm. Separate tests turn the two walls through opposite quarter turns and the deeper service opening through a half turn.

| Placed cost | Previous | Revised |
|---|---:|---:|
| Placements / unique statics | 9 / 8 | 11 / 10 |
| Near / mid triangles | 36,753 / 5,272 | 37,932 / 6,226 |
| Near / mid shapes | 46 / 45 | 44 / 43 |
| Unique near NIF bytes | 1,403,290 | 1,607,484 |
| Unique mid NIF bytes | 264,502 | 332,966 |

The variants share the existing maps. Repeating this pair along a longer street repeats the bond every two walls. Check a longer run, moving shoulder clearance and the change of joint width in the installed game.

## Reproduce

Use the [market preparation environment](../returns/) from the repository root including the SE writer.

~~~sh
python -B cities/tsonac/workshop/return-finish/check.py "$MATERIALS" "$PATINA_MATERIALS" work/Stone/market-check
python -B -m unittest discover -s tests -p test_arnesian_return_finish.py
~~~
