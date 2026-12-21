# Grain bridge · L1-04 · 21 December 2026

**Tested, grade open.** Compare the [control](https://github.com/jtattersall09403/codex-city-kit-builder/commit/cc8295e29c9bef846dc5674901581cb5ea57c311) and [laid deck](https://github.com/jtattersall09403/codex-city-kit-builder/commit/f4bbf38e69a06cf31de78123de9ef136e0a54af7). This is the eastern field crossing, twelve 4 m sections between x −8 and 40 at y −76. The route connects the saltrice land to the gate. The [game evidence](../../../../game.md) and [trial terrain](../../../../terrain/README.md) remain the basis. The separate Thornmoth approach, plots and postern retain their original placements. Keep live game review and the registered height window open.

![Six matched low sun views with the prior and current cuts](deck-rgb.jpg)

[Grey companion](deck-grey.jpg) · [Camera and pixel results](deck.json) · [Isolated distance switch](switch.jpg) · [Switch data](switch.json)

## Where the paved surface went

In the control the distant deck had one streaked slab, five bars in each grate and a different surface height. Thorn now opts into the shared causeway's laid cut. Each of the 80 distant stones follows the near camber, course, material and random texture phase. The 15 light worn stones stay in place among 65 basalt stones. Keeping the two basalt phase draws matters because the generator picks the next stone from the same sequence. A narrow sloping skirt ends inside the continuous bed. All nine bars remain on both sides.

I inspected the approach from the gate, the reverse view, both gutters, the wheel tracks and the elevated bed joints in colour and grey. The light blocks and two dark wheel lines now persist across the switch. The west grey view still loses bright rounded edges. The high view exposes the repeating patch of wear at 4 m intervals. In the gutter close-ups the square distant bars lose the near rounded highlights. The cameras hold the surroundings fixed and compare visible bridge pixels. The numbers below are 95th percentile absolute depth differences on common hits in millimetres.

| Installed view | Control | Current |
| --- | ---: | ---: |
| West | 88.42 | 11.49 |
| East | 84.99 | 10.47 |
| Wheel tracks | 92.66 | 8.81 |
| North gutter | 23.41 | 12.36 |
| South gutter | 21.70 | 11.45 |
| Bed joints | 27.22 | 6.28 |

At the [viewer distance](../sse/switch.md), mean absolute RGB change in the two isolated deck views fell from 10.31 and 12.53 to 5.77 and 5.31. This uses source textures and the workshop camera. Skyrim streaming, shader response and timing remain unmeasured.

## Four views of three cuts

[Control colour](prior-master-colour.jpg) · [Control grey](prior-master-grey.jpg) · [Control measurements](prior-master.json) · [Current colour](master-colour.jpg) · [Current grey](master-grey.jpg) · [Measurements](master.json)

| View | Master to near p95 now, mm | Near to far p95 before, mm | Near to far p95 now, mm |
| --- | ---: | ---: | ---: |
| Whole section | 7.58 | 39.43 | 5.74 |
| Low along the tread | 8.69 | 115.37 | 8.33 |
| Drain | 4.94 | 60.73 | 17.00 |
| Outlet from below | 10.91 | 1.94 | 2.08 |

The outlet throat stays visible. The isolated end shows the backing projecting into the next bed. The master has finer stains and breakup at the water line. The outlet comparison worsens slightly. Silhouette differences at edges can be much larger than p95. Preserve end checks with the abutment installed.

## Two joint repairs

[Control](before.png) · [First tongue](intermediate.png) · [Final backing](current.png) · [Control data](before.json) · [First trial](intermediate.json) · [Current data](current.json) · [Full edges](edges.json)

The control let rays look down through the south coping at internal joints. Of 92,169 probes there, 6,110 near and 4,702 distant missed or fell below −250 mm. A short entry tongue covered this band. It left the outside lip exposed and collision dropped into the 4 mm gaps between kerb blocks. On the installed coping grid of 174,132 samples the count of near versus collision differences above 100 mm went from 307 to 1,194. I retained that failed comparison and its [reverse patch from current](intermediate.patch).

The second build uses a low wide tongue, continuous stone backing and one uninterrupted collision box along each kerb. The deck core and coping height stay fixed. The same grid has 30 differences above 100 mm. On the full-width run both visual cuts found a surface above −250 mm on all 14,151,854 probes each. Exactly on the outer north boundary 15,178 collision probes miss. All 72,388 probes inset 0.1 mm from the four edges and inside the end lines hit +213 mm.

The east end remains open for L1-06. Within the central 350 mm of each coping, all 10,908 near and 9,898 distant differences above 100 mm on the dense grid fall at the east seat. The last roughly 2 mm drop to the ground at about −33 mm. Also check the west 31 mm tongue projection, the 43.9 mm near tread change at the west seat and 28 mm collision step at the east seat. Retain the taper at the sides and the intentionally open recess below the bars for inspection.

Across 1,175,391 installed tread probes, near versus distant p95 fell from 23.524 to 6.963 mm. Maximum absolute difference remains 61.491 mm. Three 59 m lines through both approaches at offsets −1.4, 0 and +1.4 m were supported and clear in each of near, far and collision, 473 stations per line. This checks walking independently of the coping probes.

## Decoded meshes and cost

The [control](mix08.json) and [new export](mix09.json) isolate twelve decoded references with their real transforms. Keep collision from the near NIF in all four runs. The coping grid stays at least 25 mm inside each side and 5 mm inside the two end lines. The separate edge test above includes both ends.

| Cut order | Control deep or missed out of 691,242 | Current |
| --- | ---: | ---: |
| Near only | 792 | 0 |
| Far only | 440 | 0 |
| Near first, alternate | 632 | 0 |
| Far first, alternate | 600 | 0 |

All four tread runs had 4,853,721 hits each. In the alternating cuts 293 and 354 tread samples still differ from collision by over 50 mm, maximum 63.5 mm. Check these narrow joints in motion.

[Stock and UV delta](change.json) · [Inventory](inventory.json) · [Count](stock-count.json) · [Decoded cost](outside.json) · [15 cameras](visibility.json) · [Mesh receipts](meshes.json)

Only the two Causeway NIFs differ among 682 paths. The near cut grows from 4,351 to 4,489 triangles per bed. One previously exposed basalt triangle now lies inside the tongue. The distant cut grows from 564 to 1,496 with one fewer material. Across twelve beds this adds 1,656 near and 11,184 far triangles and removes 1,152 collision triangles and twelve distant shape batches. The near GrainBridge projected whole-shape estimate rises by 828 triangles to 4,781,954. This estimate excludes timing. All 74 DDS hashes, 2,041 packed placements, sockets, remaining stock and 52 room export sets match the control.

[Registration](registration.json) · [Envelope](envelope.json) · [Room walks](walk.json) · [Through routes](through.json) · [Sweeps](thorn-walks.json)

Both decoded streams pass 333 room stations. The 278 exterior goals, return results and 187 local segments per stream match the previous trial. All 91 swept lines remain clear. Terrain fit remains provisional. No game files were written.

## Repeat

Use the [isolated export procedure](../sse/README.md) on both revisions. Preserve separate atlases and export roots. Set KIT_PROFILE=game, use the prepared Thorn src and the matching reader dependencies on PYTHONPATH, and use absolute paths. Run the new deck_master.py in each revision's work/Thorn with its own modules and atlas. The control files here have a prior- prefix. To repeat the intermediate test apply intermediate.patch to the revised source in a separate worktree and rebuild.

~~~sh
python src/deck_master.py "$TRIAL/master"
python src/switch_trial.py "$TRIAL/switch"
python src/deck_views.py capture "$CONTROL_ATLAS" "$TRIAL/old"
python src/deck_views.py capture atlas "$TRIAL/new"
python src/deck_views.py pair "$TRIAL/old" "$TRIAL/new" "$TRIAL/result"
python src/deck_contact.py "$CONTROL_ATLAS" "$TRIAL/before.json"
python src/deck_contact.py atlas "$TRIAL/current.json"
python src/deck_edges.py atlas "$TRIAL/edges.json"
python src/envelope.py
~~~

From the repository root with the same dependencies run the complete comparisons.

~~~sh
python cities/thorn/workshop/construction/deck_delta.py "$CONTROL_ATLAS" work/Thorn/atlas work/Thorn/materials "$CONTROL_STOCK" "$TRIAL/stock" "$TRIAL/change.json"
python cities/thorn/workshop/construction/deck_mix.py "$CONTROL_STOCK/Exterior" "$TRIAL/mix08.json"
python cities/thorn/workshop/construction/deck_mix.py "$TRIAL/stock/Exterior" "$TRIAL/mix09.json"
~~~

146 tests passed in isolated discovery runs. These include 119 Thorn, terrain, register and shared building tests, 19 shared road and paving tests and eight readback tests against this export. Keep the lamp edge, shields, counter, Packet ladder, roof switches and frame cost under L1-04. Repeat affected comparisons after contact and closure.
