# Fort Thornmoth · practice ground and arms issue · L1-04

21 December 2026 · [control](https://github.com/jtattersall09403/codex-city-kit-builder/commit/30ea484bd13fd6545ebffd6e83dd11f2cf090087) · [revised kit](https://github.com/jtattersall09403/codex-city-kit-builder/commit/b245d0774b3e817460f293dc831e5a24f510c337) · **Tested, ungraded**

The [game record](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl#L49) places the Archwardens in an Imperial stone fort west of Thorn, with road toll and bay watch duties. Retain the pair of straw practice targets in the drill yard and the fixed buckler marking the armoury door. They serve the current garrison. No new faction badge, service or activator was introduced. The 40 m square fort, road approach, postern, detention cells and elevations remain fixed on the [trial survey](../../../../terrain/README.md).

![Both practice targets and the issue board, prior and current cuts](pell-rgb.jpg)

[Grey companion](pell-grey.jpg) · [Installed cameras, visibility and depths](pell.json) · [Original issue](../sse/master.md)

## Repairs and visual inspection

The practice shield had 253 mm of oak from its back to its front. The overhead view showed a thick cylinder extending behind the iron. I used a 52 mm oak disc and fitted a separate timber tenon into the crossbar, keeping the face and boss at the original datums. The rim turns back inside the oak. Both cord edges now follow the local taper of the straw and wicker, including the shoulder slope. The overhead near edit changes depth by 272 mm at p95 as the gap behind the disc opens.

Both shields now share one turning recipe. It uses the workshop's radial error calculation on the largest radius in each section. The target chord bounds are 0.94 mm near and 3 mm distant before surface variation. The exercise post retains the open space behind the disc and under the crossbar in collision. The issue board uses the kit's forged studs with four heads also present at distance. The straps and projecting rim have their own collision boxes clear of the opening.

I inspected the six paired installed views in grey and colour. Both practice silhouettes keep the round rim, bronze centre and shoulder line. The high view exposes the crossbar and its short timber support. At the issue point, four pin heads remain visible across the two straps. The distant door still loses its rings and upper lattice detail. Visible jamb overlap at the approach remains 92.15%. Recheck the adjacent leaf, fanlight and opening assembly separately. The depth columns measure p95 absolute near-to-distant change on common visible target pixels, in mm.

| Installed camera | Prior | Current | Current overlap |
| --- | ---: | ---: | ---: |
| Practice line | 48.96 | 8.28 | 98.50% |
| Low rim | 57.77 | 4.55 | 99.66% |
| Ties from above | 64.81 | 8.76 | 98.83% |
| Issue approach | 7.45 | 5.05 | 92.15% |
| Upper pins | 27.15 | 6.44 | 98.01% |
| Lower pins | 35.74 | 6.32 | 98.24% |

## Isolated comparisons

[Prior colour](prior-master-colour.jpg) · [Prior grey](prior-master-grey.jpg) · [Prior data](prior-master.json) · [Current colour](master-colour.jpg) · [Current grey](master-grey.jpg) · [Current data](master.json)

| Camera | Master to near p95 now, mm | Near to far prior, mm | Near to far now, mm |
| --- | ---: | ---: | ---: |
| Whole target | 4.40 | 64.11 | 7.96 |
| Edge | 3.62 | 74.81 | 6.76 |
| Crossbar | 5.86 | 73.22 | 8.63 |
| Issue | 3.86 | 24.15 | 5.29 |
| Oblique issue | 6.81 | 18.85 | 5.02 |

The grey study still shows sharper shoulders on the distant bronze, square feet and simpler stonework. The isolated issue comparison against the master worsens slightly from 3.67 and 6.79 mm. In the [prior viewer switch](prior-switch.jpg) and [current switch](switch.jpg) the training ground views use all visible target materials and the issue views use the wood and metal. The [prior](prior-switch.json) and [current](switch.json) mean absolute RGB differences on common pixels fall from 10.77 to 7.09 in front of the target and from 7.29 to 5.14 at the issue point. All five crops use the same 43 m viewer rule with the sphere recomputed per revision. Skyrim object loading, live lighting and the moving switch remain open.

## Contact, collision and failure history

[Prior probes](before.json) · [Intermediate miss](intermediate.json) · [Patch to reproduce that trial](intermediate.patch) · [Final probes](current.json) · [Bearing](bearing.json) · [Decoded NIF measurements and UV charts](change.json)

* At half-degree intervals, p95 absolute iron radius difference between cuts fell from 26.5 to 2.5 mm on the targets and from 23.5 to 2.5 mm at the issue board. On a 1 mm frontal grid, visible iron intersection over union rose from 39.81% to 93.35% and 84.50% to 98.20%. The latter includes straps.
* The control left armoury metal up to 154 mm ahead of its collision. A first strap proxy missed its rounded ends. I padded the straps and repeated the grid. The intermediate installed target still missed two near rim samples at x 717.5 mm, just beyond its nominal radius. The final two crossed rim boxes span 696 mm and leave the rear space open. The tenon has separate collision. Increasing the distant pin heads from five to eight sides gives 1,126–1,139 visible square millimetres each.
* The same grid on both decoded cuts against the decoded near collision found zero uncovered visible metal samples and none projecting forward beyond collision. Box corners can still project up to 99 mm ahead of the metal. Test arrows, strikes, actor movement and the door interaction in game. The masked test checks the fronts. It cannot certify side or rear impacts.
* The first one-sided probe found apparent armoury support on only 478 of 720 spokes. The kit removes buried internal faces. Rebuilding with these faces preserved and measuring shared depth intervals confirms positive contact on all 720 spokes for both shields and bosses in both cuts. All 5,187 tenon probes at each end have a positive intersection with the disc and crossbar. Minimum shared depths are 12.48 and 11.28 mm respectively. Reapplying culling recovers the packed batches byte for byte. The four isolated culling cameras per fitting per cut lose no first hits or depth over 1 mm.

## Cost and access

[Inventory](inventory.json) · [Stock count](stock-count.json) · [Decoded cost](outside.json) · [Visibility](visibility.json) · [Mesh receipts](meshes.json) · [Registration](registration.json)

| Piece | Quantity | Near triangles | Far triangles | Boxes per piece |
| --- | ---: | ---: | ---: | ---: |
| MothPell | 2 | 4,458 → 3,964 | 366 → 1,030 | 1 → 12 |
| TmMothArmsJamb | 1 | 3,064 → 2,106 | 178 → 410 | 4 → 8 |

Across all placements the change saves 1,946 near triangles, adds 1,560 distant triangles and adds 312 collision triangles. Shape batches stay at 11,334 near and 9,112 far. The projected whole-shape count in the drill camera is still 6,320,909 triangles. Keep frame cost open. Four of 682 exported paths changed. All 74 texture hashes, sockets, placement frames and 52 interior export sets match the control.

[Envelope](envelope.json) · [Interior walks](walk.json) · [Through routes](through.json) · [Sweeps](thorn-walks.json)

Both decoded interior streams pass 333 stations. The 278 exterior destinations and returns, 187 local segments per stream and 91 direct lines match the preceding review. The registered terrain window, actual interactions, live engine performance and checks after L1-05 and L1-06 remain outstanding. No deployment.

## Repeat

Follow the [isolated workflow](../sse/README.md) for both revisions with KIT_PROFILE=game. Preserve both exterior atlases and clean stock roots. Set absolute paths and include the appropriate prepared src and reader dependencies on PYTHONPATH. From each work/Thorn run the revised pell_master.py with that revision's own generators and atlas. The control outputs here have a prior- prefix. To reproduce the intermediate stage apply intermediate.patch to the revised kit in a separate checkout and rebuild.

~~~sh
python src/pell_master.py "$TRIAL/study"
python src/pell_views.py capture "$CONTROL_ATLAS" "$TRIAL/before"
python src/pell_views.py capture atlas "$TRIAL/current"
python src/pell_views.py pair "$TRIAL/before" "$TRIAL/current" "$TRIAL/result"
python src/pell_check.py "$CONTROL_ATLAS" "$TRIAL/before.json"
python src/pell_check.py atlas "$TRIAL/current.json"
python src/pell_bearing.py atlas materials/index.json "$TRIAL/bearing.json"
python src/envelope.py
~~~

From the revised repository root run the final comparison with the same dependencies.

~~~sh
python cities/thorn/workshop/construction/pell_delta.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
~~~

159 distinct tests passed across the revision, including the final rerun of the affected fort, yard, shield, camera and conversion tests. Counts include 129 Thorn, register, terrain and curtain tests, 3 fort conversion tests, 19 shared stock and material tests and 8 SSE readback tests. Retain L1-04 for lamp rasterisation, door hardware, counter relief, Packet ladder and engine checks.
