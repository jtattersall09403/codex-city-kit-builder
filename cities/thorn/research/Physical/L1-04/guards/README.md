# Interior collision · Thorn and Fort Thornmoth

21 December 2026 · L1-04 · **Tested offline, ungraded.** Control f2cd8e1. Revisions 206a095 and c2a787b. No deployment. The 22 stair interiors and two cargo holds have new collision. The exterior, distant meshes, doors, hatches, geometry charts and textures retain their previous appearance and placement.

![Canal stair, palace gallery, barracks return and gaol flight](guards.jpg)

## Stair openings

Read the [four views](guards.jpg) from left to right as decoded diffuse, neutral, prior collision and revised collision. In Canal05 the passage under the rail now shows individual balusters. From the palace gallery the turn is visible through the spindles. The barracks return has one shared corner post. The gaol rake now follows the visible handrail. The turned beads are square in collision and the newel caps have blunt shoulders. In these four cameras, pixels where collision leads by over 100 mm drop from 4,340 to 1,657, 18,470 to 3,993, 19,203 to 4,061 and 27,382 to 8,234 respectively. Those counts include the surrounding room.

The shared shopfloor rail can use separate collision for each newel, cap, spindle, bead and rail. The plumb grip projects onto the rake normal. The foot rail uses its own sawn section. The Thorn homestead subclass selects this option. Gideon retains its existing default. The [first fit](without-beam.png) missed the timber across the upper deck edge. Including that beam reduced Canal05 flight samples with visible timber and clear collision from 7,701 to 2,585. Early collision rose from 1,537 to 1,660 there. Compare the [first images](without-beam.jpg) and [measurements](without-beam.json) with the [revised sections](sections.png) and [file and ray records](guards.json).

![Three developed guard sections from Canal05](sections.png)

Every section uses a 5 mm grid in horizontal station and height relative to the stair or landing, through a 100 mm band each side. The diagonal in the developed flight is the horizontal deck edge. Cyan denotes collision alone and gold shows visible material alone. These masks include neighbouring pieces in the band. The four cameras above also compare first-hit depths.

| Across 22 stairs | Samples | Collision only, prior → revised | Visual only, prior → revised |
| --- | ---: | ---: | ---: |
| Flight | 3,993,154 | 1,756,197 → 36,437 | 156,307 → 62,061 |
| Landing | 4,280,210 | 1,825,610 → 41,835 | 510,980 → 63,155 |
| Return | 2,137,542 | 895,906 → 23,110 | 270,732 → 33,880 |
| Total | 10,410,906 | 4,477,713 → 101,382 | 937,019 → 159,096 |

All 66 sections have continuous grip and foot samples. Between 280 and 710 mm above the local baseline the largest sampled gap is 140 mm. The workshop actor diameter is 914 mm. Verify actual falls, jumping, projectiles, collision margins, sliding and snagging on separate bodies in game.

## The occupied stair turn

The new lower post initially broke the occupied barracks test. The [controlled replay](bunks.json) keeps the nine bunk volumes solid and independently runs Recast, body and floor checks on both streams. With lower centres at ±3.15 m, collision paths to the foot and loft intersected fabric. Visible geometry also failed to connect. Moving both pairs outward 200 mm cleared the collision route alone. Moving the rear pair 80 mm towards the door left a 1.03 m aisle between bunks. Access points now share its centreline. All 13 stations pass. The eight watch bunks and guest bunk remain reserved. [Quest 13](https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/main-plot.md#L157) specifies the Reel-Ka free bed benefit at Archwarden forts without a local bounty. Game actors, bed ownership and conditions remain to be installed.

Across the 24 edited rooms, all 219 occupied stations pass on both decoded streams with 72 solid reservations. The [gaol](locks.json) still separates its three lock targets. The replay checks each gate individually, as well as all open and all closed. A denied route is expected for its locked target. For the other rooms see the [full occupied collision check](occupied.json).

## Cargo, cost and limits

The [hold comparison](holds.md) shows where the two floors needed tapered closing strips. Early hull hits over 100 mm fall from 149,419 to 9,175 of 636,198 side samples. Keep the ladder mismatch open. In the packet, peak absolute error in the ladder band increases to 1,023 mm. The [six-room overview](rooms.jpg) also shows residual mismatches on beams, post bases, window trim and the quartermaster's counter. See [camera counts](rooms.json).

The [export comparison](guards.json) matches all 682 paths to the control. Only 24 near shell files differ. All their indexed visual corner records match byte for byte, including normals, UVs and colour. All 74 DDS digests, all placement files and all distant totals match. The revised collision costs 176 extra boxes per stair including the beam, 46,464 extra triangles and 526,592 more bytes over those 22 shells. The two holds add 5,784 collision triangles and 65,552 bytes. Combined room collision rises from 57,816 to 110,064 triangles. Each cell loads separately. Profile the cost and test simpler beads in game before accepting the additional bodies.

[File audit](meshes.json) · [333 stations and 32 lines in 52 cells](walk.json) · [Entrances](entrances.json) · [Envelope](envelope.json) · [Registered geometry](registration.json) · [Outdoor lines](thorn-walks.json) · [Returns](through.json)

The exterior atlas streams match the previous survey on provisional terrain. Both outdoor route reports match apart from source hashes. Retain the independent fort and city access, the provisional height qualification and all [previous switch questions](../bays/README.md). Next inspect returned roof ends, loose reed undersides and switch cost at West Forge and the Weir. Actual game timing, contact and closure checks remain outstanding.

## Reproduction

Use the [isolated writer and readback procedure](../sse/README.md) on both builds with the same pinned game readers. Keep each atlas beside its matching room.json. Use absolute paths. Retain assertions.

~~~sh
python cities/thorn/workshop/access/guard_trial.py "$CONTROL_STOCK" "$TRIAL/stock" work/Thorn/survey/plan.json "$COAT/Data" "$TRIAL/guard"
python cities/thorn/workshop/access/barracks_trial.py "$TRIAL/stock" "$TRIAL/bunks.json"
python cities/thorn/workshop/access/hold_trial.py "$CONTROL_STOCK" "$TRIAL/stock" "$COAT/Data" "$TRIAL/hold"
~~~

117 tests passed including the Thorn, terrain, hold, guard, Gideon curtain home and work-register tests. All eight SSE readback tests passed with the new exterior snapshot. Set CITY_SITE to the Gideon source directory for its curtain fixture when importing from Thorn's staged Python path. Use isolated diagnostic files only. The workshop writer retains legacy asset names.
