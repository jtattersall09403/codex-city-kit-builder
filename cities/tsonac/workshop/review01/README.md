# The market lintel · first comparison

![The stone target](Lintel.png)

The cornice carries a red ribbon on a green mineral bed. The generated study takes the carved band of [Masons’ Lane](../../concepts/studies/06-Masons-Lane.png) and tests one open bay. The lane file was copied to its SHA-256 directory before generation. The input hash agreed before and after. See [prompt](Lintel.txt), [input digest](source.sha256) and [measured render metadata](build/report.json). All renders here are offline.

| First near | Grey | Forced mid |
| --- | --- | --- |
| ![First model](build/near.jpg) | ![Geometry](build/grey.jpg) | ![Distant cut](build/mid.jpg) |

## Defects found

The first cut uses six studs. The study has three within dark rings. The rings vanish at mid. Both capitals need the missing red and green courses. The front edge carries a single straight highlight. The shaft joints almost vanish at mid. The initial near has 3,914 triangles and the mid has 676. Both clear the centred 1.8 × 2.33 m test volume. The negative controls strike the piers and the soffit. These checks exercise a single opening.

The shop, screen and leaves are outside this fixture. B3 and C3 concern the inner returns. Keep a later occupied check open. [Twelve selections](cells.json) give the chosen first-camera rectangles in pixels, in left, top, width, height order. Use the closer [colour](build/detail.jpg) and [grey](build/detail-grey.jpg) cameras for the ring and pigment. The pair comparison is diagnostic and carries no grade.

Run from the repository root with a fresh output path.

~~~sh
python -B cities/tsonac/workshop/review01/compare.py work/firstpairs
~~~

This rebuilds and verifies the three sets of twelve study pairs. The program checks the source camera and hashes before cropping. Keep the generated copies outside the repository.

[Updated model and export checks](../stone/) · [Closer view](../stone/revised/detail.jpg)

[Second comparison](revised.json) uses the same source with a wider view of the real piece. Every row was examined at increased scale in grey, near and forced mid. The issue thread shows both iterations. Run this to reproduce the second set.

~~~sh
python -B cities/tsonac/workshop/review01/compare.py work/secondpairs --revised
~~~
