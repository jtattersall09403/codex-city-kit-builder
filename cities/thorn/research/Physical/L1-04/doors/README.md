# Thorn and Fort Thornmoth · doors at the distance switch

L1-04 remains open. Compared the [previous kit](https://github.com/jtattersall09403/codex-city-kit-builder/tree/f0b9749b7a43e9e6d6b56be61a1cf2f8367fe424) with [the revised generators](https://github.com/jtattersall09403/codex-city-kit-builder/tree/87ba1677628c97574ef8bb5c0e01629722ec112f) on 21 December 2026. The [game place records](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl) put the Archwarden's Imperial garrison at its own site. Keep its issue door, road gates and landing separate from Thorn's port. The arched iron fanlight belongs to the Imperial bay. The plastered and woven entries keep their own heads and reveals. The shared load door keeps the same closed dimensions in each setting.

## Installed inspection

![Prior near, revised near, prior distant and revised distant](door-rgb.jpg)

[Grey comparison](door-grey.jpg) · [Paired camera measurements](door.json) · [Interior views](inside.jpg) · [Room records](inside.json)

The control drops both forged pulls, all sixteen pin heads and the joints between boards. The armoury fanlight loses its iron completely. In the revision the board seams still split the grazing light, each strap carries four pins and the dark loop is open against the backing plate. The low view exposes the angular distant pivot. The fanlight diamonds now follow the glass under both cuts. The outer arch still loses stone joints and the lintel changes shadow. In the Queen cabin the adjacent side window still loses its grille.

| Same camera, near to distant | Prior p95 depth difference in mm | Revised in mm |
| --- | ---: | ---: |
| Thornmoth armoury | 38.16 | 0.39 |
| Armoury fanlight and surround | 49.42 | 39.17 |
| Palace | 38.55 | 0.38 |
| Dres | 39.60 | 0.43 |
| Reed | 39.13 | 0.40 |
| Pulls from below | 85.92 | 3.68 |
| Lower strap | 51.92 | 0.53 |
| Upper strap | 53.68 | 0.43 |

Depth compares shared target pixels. Check losses separately. Fanlight bay overlap rises from 82.84% to 95.13%, with 941 near and 911 distant visible iron pixels in the revised camera. The four inside views cover the armoury, palace, Canal05 and Saltrice Queen cabin. The door overlaps exceed 99.7% with p95 below 0.46 mm. A few edge pixels still change depth by up to 126.4 mm. These are offline, forced cuts.

## Correction and measurement

[Prior master](prior-master-grey.jpg) · [Revised master](master-grey.jpg) · [Prior colour](prior-master-colour.jpg) · [Revised colour](master-colour.jpg) · [Prior distance](prior-switch.jpg) · [Revised distance](switch.jpg)

1. Used the kit board, forged loop and stud operations again in the distant leaf. Left the Gideon defaults alone. On the [first coupon](first.json) the reduced rings and pins recovered only 84.19% bronze intersection over union. With sixteen stations per loop and seven sides per pin this reaches 91.85%. The [control](before.json) and [final](current.json) cover the same 3,374,400 frontal rays at 1 mm spacing. Absolute depth p95 falls from 35.360 to 0.346 mm. The distant cut still misses 240 visual samples on the rim, zero beyond a 3 mm inset. The closed proxy covers the entire grid. The bronze projects up to about 156 mm beyond it. Check activation, opening and player contact in engine.
2. Tested the full chain from pin to strap to oak and loop to pivot to plate to oak. The [decoded meshes](change.json) also expose a second defect. The original near iron sat a median 16.06 mm clear of the glass. Moved both diagonal sets into the glass with staggered faces and kept the curved reveal in the distant bay. Each bar now has 9 to 13 positive samples on a 13-point centre run in both cuts. Over the visible iron the positive counts are 57,377/57,529 near and 58,142/58,288 distant. The edge and short-end exceptions remain visible in the measurements. This establishes attachment for each bar, with local gaps.
3. In the [master trial](master.json) the three leaf views give 2.90–3.84 mm p95 master to near. Near to distant falls from [38.57–96.78 mm](prior-master.json) to 0.40–5.59 mm. The high arch view still gives 78.73 mm. In the [distance trial](switch.json) the three leaf views give mean absolute changes of 0.97–1.15 against [9.50–12.55 previously](prior-switch.json). The two stone views retain 13.89–15.06. Revisit the arch at a moving switch.

## Cost and regression

| Exterior piece | Uses | Near triangles | Distant prior → revised | Distant materials |
| --- | ---: | ---: | ---: | ---: |
| Leaf | 50 | 2,536 | 84 → 876 | 2 → 4 |
| TmImperialEntry | 8 | 4,049 | 424 → 712 | 5 → 6 |

This adds 41,904 instanced distant triangles before culling. [Inventory](inventory.json) gives 8,816,758 near and 1,200,673 distant including survey land. The new distant bronze maps at about 2,051 texels/m at the median. No new sheets. Check [near visibility](visibility.json) separately from distant cost. The [export comparison](change.json) isolates 53 changed files across 682 NIF paths. Only the distant Leaf in 51 scopes and both exterior Imperial entry cuts changed. All 49 building cells and the cabin match the exterior leaf byte for byte in each cut. Both holds keep their hatches. The room shell meshes, 74 DDS files, placements, sockets and collision hulls are unchanged. Keep these legacy-named trial exports isolated.

[Mesh audit](meshes.json) · [Exterior](outside.json) · [52 rooms and 333 stations](walk.json) · [278 exterior points and 187 local links](through.json) · [91 swept lines](thorn-walks.json) · [Registration](registration.json) · [Envelope](envelope.json)

Both decoded room streams pass. Exterior reach, return and sweep results match the preceding revision. No change to the [trial terrain](../../../../terrain/README.md), road reservations, or site extents. The 159 m separation locates the two markers. Confirm grades against the pinned world window. Check the lamp, counter, ladder, guards and roof switches before considering L1-04. Engine costs and interaction remain unverified.

## Repeat

Follow the [isolated export workflow](../sse/README.md) for both revisions with KIT_PROFILE=game. Save both clean stock roots and atlases. Set absolute paths, use the corresponding prepared src and reader dependencies on PYTHONPATH and run from work/Thorn. For the prior master and switch run the revised door_master.py with --control using the old generators and old working directory. To repeat the intermediate leaf, apply [first.patch](first.patch) to the revised source in a separate checkout, prepare, run [coupon.py.txt](coupon.py.txt) there and pass coupon as the atlas to door_check.py with --detailed.

~~~sh
python src/door_master.py "$TRIAL/new"
python src/door_views.py capture "$CONTROL_ATLAS" "$TRIAL/before"
python src/door_views.py capture atlas "$TRIAL/current"
python src/door_views.py pair "$TRIAL/before" "$TRIAL/current" "$TRIAL/result"
python src/door_inside.py atlas/rooms "$TRIAL/inside"
python src/door_check.py "$CONTROL_ATLAS" materials/index.json "$TRIAL/before.json"
python src/door_check.py atlas materials/index.json "$TRIAL/current.json" --detailed
python src/envelope.py
~~~

From the revised repository root compare the decoded stock.

~~~sh
python cities/thorn/workshop/construction/door_delta.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
~~~

171 test executions passed across Thorn, terrain, register, shared kit and SSE readback tests. The checks above cover the physical revision. The remaining workshop subjects retain their prior status.
