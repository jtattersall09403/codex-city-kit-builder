# Canal25 · first vault test · 21 December 2026

[Generated design study](../study.png) · [Prompt](../prompt.txt) · [First camera and section](canal-first.json) · [Ceiling discrepancy](ceiling-first.json) · [Clearances](clearance-first.json) · [Parcel measurements](plan-audit.txt) · [Game authority](lore.md) · [Native records](native.md)

This Level 1 trial uses the sole single-storey Dres house shared by the old survey and current plan. The workshop still builds the previous room by default. The experimental generator takes its real opening schedule from the existing exterior, keeps the separate leaf, arrival, nine daylight sockets, household chest and bed reservations and both user positions. The three 3.2 m spans run over a 9.6 × 6.4 m plate, 3.4 m high. The lime vault springs at 2.93 m and reaches 3.27 m. The 1.50 × 2.29 m door aperture and 1.16 × 1.44 m masonry window openings retain the old dimensions.

The [study](../study.png) uses the exact city overview, merchants and day-market images followed by the previous DresReveals and DresCounter renders. It shows curved ivory fields, wine-coloured painted edges, stepped corbels, a raised door keystone and wet dark masonry below the stone window ledges. The visible timber grid inherited from Gideon should give way to these structural features. The proposed room is a domestic variant. Do not assign a present owner based on this historical building tradition.

## Failed first build

The fixed control lens is 19 mm on a 36 mm horizontal sensor. Eye and aim are recorded in [poses](poses.json). Of 1,200 near first hits, 40 now land on the shell oak and 230 on ceiling plaster. The separate leaf still accounts for 62 oak hits. No camera ray escaped or first hit a backface at either density in either cut. All four reserved volumes clear. The source-profile installed room drops from 242,880 to 146,241 near triangles and rises from 10,378 to 11,804 mid. These are source buffers including the door. They exclude game-profile changes and are not frame cost estimates.

The four central capitals support the ribs, but the two edge ribs place the outer capitals across the shell boundary. The [mesh screen](plan-audit.txt) measures 197.08 mm overrun near, 196.91 mm mid and 195 mm collision. At 36,531 upward rays across the central floor, 23,362 near differences exceed the 30 mm diagnostic threshold. The flat collision surface misses the curve by 254.4 mm at p95 and the wider rib moulding by up to 530.3 mm. The near and mid surfaces differ by 6.2 mm at p95, with a 173.9 mm extreme. Preserve this failure for the next comparison. Fit the edge supports inside the wall, match the projecting rib width and follow the vault with inclined collision boxes. Recheck the error distribution and inspect the remaining edge outliers.

## Site implications

The revised ground partition closes over 16,391.36 m². All 45 old city roles remain, but at their original poses 37 house plates miss their namesake parcel entirely and eight overlap it only partly. At the tested Canal25 pose no near, mid or collision vertices lie outside the parcel. This says nothing about the wall overrun or access across the 4.6 m street height change. Riana fails even with a trial door facing the Hearing terrace. Replace its survey with a narrower stepped footprint and retain the old room as a functional control. Check the fort approach against the revised trial surface. At the gate the road proxy is over eight metres below the ground. These heights remain provisional pending the game terrain window.

## Replay

From the workshop root with pinned requirements, run the following. Use fresh output folders. The parcel audit can also run with no arguments to omit room mesh tests.

```sh
python tools/city.py --site thorn plan
cd work/Thorn
KIT_PROFILE=source python src/dres_trial.py /tmp/canal/rooms
python src/dres_profile.py /tmp/canal/rooms/HomeThorn_Canal25
python src/dres_control.py audit /tmp/canal/rooms /tmp/canal/views --only HomeThorn_Canal25
cd ../..
python cities/thorn/research/Physical/dres-section/review-20261221/plan-audit.py /tmp/dres-controls/rooms/HomeThorn_Canal25 /tmp/canal/rooms/HomeThorn_Canal25 /tmp/dres-controls/rooms/HomeThorn_Riana
```

L1-01 scope `b6b0767d5247bee11779f58d05fd097daa03094d4f7a3493f7c9601b59bcf9b5`. No score or acceptance. Native readback, near and mid visual correspondence, actual switching, the Riana alternate, furnished use, full material and performance review, and game tests remain open.

## Same-lens grey inspection

![Old Canal25](before.jpg)
![First vaulted room](Control-0-grey.jpg)

The joists and regular square tile grid in the [previous room](before.json) give way to three curved spans and longer staggered slabs. The window ledges now meet a deep stone dado. At left, the corbel profile ends in a blunt square. The triangular door block sits forward of the relieving arch like a plaque. The new opening still reads as a rectangular board door. Refine the junctions and inspect the side window under the vault. Grey views use thorn_lens, width 960, AO 6 and the Control pose. No direct window emission in this diagnostic. The two grey images establish the change in massing only. The full comparisons remain pending.

```sh
cd work/Thorn
python src/thorn_lens.py --atlas /tmp/canal/rooms/HomeThorn_Canal25/atlas --views ../../cities/thorn/research/Physical/dres-section/review-20261221/poses.json --output /tmp/canal/grey --view Control --level 0 --grey --width 960 --ao 6
```

## Follow-up inspection of the same buffers

[First full finish frame](Control-0.jpg) · [Forced mid](Control-1.jpg) · [Frontal grey](Front-0-grey.jpg) · [Frontal finish](Front-0.jpg) · [Grey assignments](matches-grey.json) · [Finish assignments](matches.json)

I opened each of the twelve reference tiles next to the corresponding two native crops, 24 actual crops in all. A1–D1 show a repeating dark fan in the plaster and an overlaid flat crest. A2–D2 show the stepped jambs and brackets but also a strip crossing the return window head and diamond leading still baked into the glass. A3–D3 show straight perimeter paving, hard transitions at replacement stones, a break in the plinth and little sign of damp at the foot. Each assignment records the specific finding. The forced source mid loses door pulls, straps and board divisions. The separate game-profile door requires its own readback.

The labelled finish frames use the [isolated diagnostic recipes](../fit-20261221/maps.py) at 512 pixels, with all sampled colour and normal channels present. These images use ambient occlusion and opaque glass. They establish neither final map quality nor actual daylight transmission. The [UV test](../fit-20261221/first-uv.json) found discontinuities greater than a thousandth of a texture repeat at 752 of 784 coincident near positions and 46 of 50 mid positions. The default local projection changes axis when the normal crosses the slope threshold. Retest after unrolling the underside by distance along the curve.

To reproduce the full comparison sheets from this folder, set TOOL to the absolute path of the prepared src/correspondence.py and choose fresh destination folders. The retained inputs regenerate the large zoom sheets without duplicating the full images in Git.

```sh
for pass in matches matches-grey; do
  python "$TOOL" ../study.png "$pass.json" "/tmp/canal-$pass"
  python "$TOOL" --verify "/tmp/canal-$pass"
done
```
