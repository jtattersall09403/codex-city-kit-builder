# Canal25 · floor and weathering screen · 21 December 2026

The streaks on the foreground floor come from the finish and its placement across the field. The actual top triangles show little UV distortion. Eight pale replacement slabs have a separate fault. Their texture moves when the cut changes.

## Evidence

I opened the matched 960 × 720 Control near and forced mid views in grey and finish in both profiles. Grey shows orderly running slabs with thin straight joints. In the finish passes aligned olive streaks run across adjoining joints, especially at lower right. Source mid makes the effect more conspicuous as the bevels disappear. The source mid door loses its fittings. The game mid grey preserves pulls and straps but the board cuts are incomplete. These are workshop diagnostics, with opaque glass and 512 px maps. No runtime or final map approval.

Run the script against the original seat trials before replacing them.

```sh
python stone-screen.py /workspace/diagnostic/materials /tmp/dres-seat /tmp/dres-seat-game
```

The script checks the image, atlas, selected colour maps and packed mesh hashes against all eight Control receipts. It also reports both mesh hashes, samples the top surface of every individual slab and compares fitted UVs across cuts in repeat units. It requires the original nine course pattern. The 31 mm X offset keeps the probe off the rectangle diagonal. The 0.005 repeat screen distinguishes the observed drift of replaced stone from small geometry displacement. It is a diagnostic threshold.

| Profile and cut | Patina top triangles | Top area m² | UV axis ratio p95 / max | Max deviation from XY/2 in mm |
| --- | ---: | ---: | ---: | ---: |
| Source near | 500 | 43.166 | 1.0196 / 1.0282 | 4.831 |
| Game near | 172 | 43.166 | 1.0114 / 1.0182 | 4.831 |
| Both mid | 172 each | 44.678 | 1.0105 / 1.0178 | 4.519 |

Top faces are selected by location, height and geometric normal z above 0.97. Bevels, walls, the sill and floor border are excluded. The singular values of the UV-to-XYZ derivative measure metres per texture repeat. A ratio of one means equal scale in all directions. No selected top triangle is degenerate or exceeds 1.05. The area difference comes from dropping the bevels. The field uses 2 m repeats over a nominal 8.85 × 5.65 m surface. Almost every stone samples one continuous map. The XY residual measures alignment with that shared map, not texture quality.

Across near and mid, all 86 patina samples differ by at most 0.00189 repeats in source and 0.000357 in game. All eight freestone samples jump. The source median is 0.40184 repeat, range 0.07042–0.46396. Game median is 0.40152, range 0.07099–0.46474. The two profiles agree on the failure.

## Cause and correction

- The inspected patina map itself contains conspicuous parallel streaks. In kits/materials/ancient.py, distressed applies drip fields at 41 × 4, 85 × 3 and 179 × 11 to the patina colour. Across a 16 px offset on the diagnostic map, RMS changes in weighted sRGB values are 17.91 horizontally and 15.15 vertically, a ratio of 1.182. The corresponding ratio for the joint-free worn paving from kiln.py is 0.996. This directional check supports the visual finding. The exact pattern can differ at native resolution.
- In kits/thornmarsh/dres_section.py, pavement asks Fabric.box for patina across the main field. Patina defaults to zero shift and its UVs align to a single XY plane. Test worn for the 86 regular slabs. Fabric.box already supplies deterministic offsets from slab centres for worn. Keep wall patina and the border distinct. Check that the new material batch and maps are justified and that the existing nominal heights, joint spacing, floor contacts, reserved uses, geometry after wear and mapped scale survive.
- The pale stones use freestone. Fabric.box draws two random shifts from a stream that differs between cuts. Make these offsets stable by construction role and stone identity, or adopt the same worn substrate with a restrained pale variant. Preserve the existing random stream of unrelated parts. Verify identical material IDs at all 94 samples and no shift over 0.005 repeat, then inspect the same camera and a low side view in both cuts. A single point per slab does not establish full seam or edge quality.
- The ceiling and wall commonly show the same red brick failure at regular intervals. The shared rain-cut exposure.py maps are designed to reveal brick through lime. The unrolled ceiling now has a continuous chart. Keep that fix. Replacing the conspicuous red damage in the interior with a dedicated, more intact lime finish can preserve its scale. Apply a few local repairs at supported joints and darken the lower wall separately. Moving the UV phase alone moves the recurring motif.
