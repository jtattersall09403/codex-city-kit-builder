# High watch gate · West Way

The [Tselan road study](../../concepts/studies/02-Tselan-West-Way.png) puts the player on the high side looking down into Tsonac. Its two watch eyes face incoming walkers. The closer HighGate study turns the apparent stair uphill towards the town. This section preserves the **inward descent** from the road study. It takes the curling red brows, slit pupils, central disc, projecting shoulders and painted necks from the closer study.

| Near | Geometry at the same lens | Forced mid |
| --- | --- | --- |
| ![Eyes from uphill](near.jpg) | ![Carved brows and corbels](grey.jpg) | ![Reduced head](mid.jpg) |
| ![From the lower street](up.jpg) | ![Step and parapet joints](up-grey.jpg) | ![Reduced stair](up-mid.jpg) |

[Down the flight](down.jpg) · [Soffit and shoulder](bed.jpg) · [Four-rise cut](small.jpg)

The [physical stock](../../../../kits/arnesian/high_gate.py) uses a continuous scored soffit and split coping over two stepped corbel courses. The pier cores, bedding blocks, weathered ashlar, quarry wear and mineral fields come from [the fitted stone stock](../patina/). The neck wraps the wave from the [raft stair](../landing/) around each return. Both eyes have a raised stone ground, dark outlines, green iris and central slit. The red brows turn over the outside edges. The rear carries a plain return visible on the climb. The close grey inspection shows the brow joint and separate caps. At mid, the pupils and central boss become more angular and the neck tiles merge beneath the returning wave.

## Measured sections

All lengths are metres. Positive local Y leads into town. Each section comprises four reusable items, a carved head, two handed shoulders and a fitted run including both paved landings. The 2.378 m upper pavement carries both piers. The first drop is 0.927 m beyond the gate centre. A 1.64 m lower landing receives the last step between solid parapets.

| Section | [West Way](report.json) | [Short cut](small.json) |
| --- | ---: | ---: |
| Head length | 5.16 | 4.62 |
| Opening between feet | 3.16 | 2.62 |
| Shoulder / beam height | 2.68 / 3.19 | 2.51 / 3.02 |
| Rise × going | 0.170 × 0.355 | 0.156 × 0.342 |
| Steps / total drop | 5 / 0.850 | 4 / 0.624 |
| Minimum visible foot overlap | 14.14 mm | 13.95 mm |
| Minimum visible beam overlap | 8.51 mm | 7.40 mm |
| Maximum change on 10 mm traces | 178.963 mm | 162.773 mm |
| Near / mid triangles | 16,432 / 3,944 | 14,835 / 3,736 |
| Near / mid shapes | 17 / 17 | 17 / 17 |
| Near boxes / reopened collision triangles | 37 / 444 | 36 / 432 |
| Near / mid NIF bytes | 747,858 / 239,774 | 677,820 / 224,638 |

The first paving joint gave a 251 mm apparent drop on the final approach. Raising the continuous backing to 10 mm under the stone faces closed the deep seam. A second fault appeared after export where two flush collar hulls separated at one sampled elevation. An internal 650 mm square collision core now spans the joints. The exterior contact profile stays the same.

Each packed cut and its SSE readback pass 1,798 rays per bearing interface, 775 headroom samples and six depth lines through the shoulders. The full section uses 24,582 stack rays and 2,132 floor samples. The shorter section uses 23,562 and 1,972. A 1.8 m wide, 2.334 m tall prism clears each step and landing with 18 mm bedding allowance. Moving into a pier, lifting into the soffit or crossing the top stair below pavement height gives positive contacts. Independent checks cover the near collision stream with its nominal 15 mm foot and 10 mm head overlaps. The shared export checks decode the corner positions, UVs, vertex colours and layer 1 collision from temporary NIFs. The reports record local mineral binding digests. The isolated renders use the damp recipe at 1.42.

The [programme](../../authority/programme.json) also requires joined approaches, a guard recess, a route totem and space for passers-by. These need the host street and guard return. The bare section shows the exposed foundation edges and the sky behind the aperture. Test occupied movement, navigation, lighting, city views and installed ground fit with the host.

## Rebuild

Run from the repository root with the shared maps, the [isolated mineral palette](../patina/), the v3 SSE writer in NIF_WRITER and the project containing tools.navmesh on PYTHONPATH. Use separate processes for the two atlas sizes.

~~~sh
python -B tests/test_arnesian_high_gate.py
python -B cities/tsonac/workshop/high-gate/trial.py "$MATERIALS" "$PATINA" --out work/TsonacGate/new
python -B cities/tsonac/workshop/high-gate/trial.py "$MATERIALS" "$PATINA" --out work/TsonacGate/new --small
~~~
