# Tsonac · The climb from the inlet

[Discovery image](../concepts/Tsonac-Discovery.png) · [East](../concepts/compass/east.png) · [South](../concepts/compass/south.png) · [West](../concepts/compass/west.png) · [North](../concepts/compass/north.png) · [Measured proposal](district.json)

![The image-led plan showing attached homes, covered lanes, courts, split market ascent and quay](district.png)

**Concept allocation · 21 December 2026.** Start on the log raft. The carvers work to the right and the sap seller occupies the shop on the left. The rootworm stop is just off the quay. Beyond it, the turn between the inn and the arcade opens onto the Hist. The council portal sits to the left of the tree. A lane at the forge runs beneath an inhabited room, between the stone yard and the hearth court, then opens onto the upper terraces.

## What the images determine

The discovery view and east enlargement establish the composition. The scale, boundaries, rear access and bearing widths below are proposed. The town can move and the grading can change during terrain fitting. Each numbered shape is a parcel with room for door returns, stair cheeks and service areas. A single family can occupy several levels or parcels.

| Evidence | Decision | Test that remains |
|---|---|---|
| [East view](../concepts/compass/east.png) | The 1,536 × 1,024 image places the Hist step ring at roughly x 605–905. The figures at x 615 and 636 span about 30–35 pixels vertically. A 1.83 m adult suggests roughly 16–18 m across before perspective correction. The working 12 m outer ring leaves room to enlarge it within the 32 × 26 m square when the owned Hist model arrives. | Repeat at the matched lens with an adult gauge. Check crowns, prayer approach and the door reveal. |
| [Civic square](../concepts/studies/05-Hist-Square.png) | Broad terrace, paired stair runs flanking a carved entrance and open shrine. A 32 m square podium rises 18 m from the +10 m terrace. The doorway faces east at (−17, −10). | Fit the four stairways, summit, portal and rooms. Resolve the taper of the return into the minders’ hall. |
| [North](../concepts/compass/north.png) and [south](../concepts/compass/south.png) | The inlet changes sides. Keep the forge above the landing, a single crane on the cargo apron and one shared working frontage. | Check the clearances from the winch to the public berth and cargo route. |
| [Rear view](../concepts/compass/west.png) | Lower streets descend toward the eastern water. The cascade is a landscape suggestion. | Survey the existing wet edge, feed and drop before authoring water. |
| [Masons’ lane](../concepts/studies/06-Masons-Lane.png) and [roof courts](../concepts/studies/13-Roofs-and-Courts.png) | An occupied link crosses the lane with a room on either side, a work yard to the west and communal cooking to the east. | Build the soffit and bearing returns, provide an accessible upper floor, measure drainage, light and headroom. |
| [Low arch](../concepts/studies/01-Thorn-Causeway.png) and [ground reconstruction](../terrain/Ground.png) | The picture places the low arch on the southern approach. Road 344 arrives from the north-east. Bank Walk takes the southern bend to the eastern quay. | Survey a continuation from the cargo end to 344. The high post also needs its link to road 343. |

## What the allocation proves

| Check | Measured in plan |
|---|---:|
| Width × depth | 104 × 92 m |
| Ground assigned | 8,251.500 m² |
| Parcels including pyramid plinth | 4,453.681 m² |
| Named outdoor ground, including two protected edges | 3,797.819 m² |
| Occupied and structural parcels / ground blocks | 30 / 9 |
| Shared boundaries / total length | 22 / 241.065 m |
| Cross-lane upper links / smallest bearing reservation | 8 / 2 m² |
| Public station tests / principal threshold tests | 27 / 29 |
| Connected centre region after 1 m clearance | 2,162.267 m² |

The plots and named spaces partition the boundary within 0.000001 m². Every parcel shares at least 2 m of boundary with another. Eight hatched overhead connections tie all nine ground blocks into one network. These include the occupied bridge room and sheltered load passage. Each end has a reserved bearing. The intended minimum clear height under each span is 3.2 m.

The clearance test excludes both rings, the bank apron and the rain garden. It moves the remaining public boundary inwards by 1 m and checks for one continuous polygon containing all four arrivals, every public station and every door approach. Each principal entry reserves a 1.8 m wide bay. Blocking Tool Pass separates the stone yard in the negative test.

## Work still open

1. Fit the local frame to the pinned ground. The blue margin is a berth proposal. Keep the two working water envelopes clear of shore and confirm dry paths. The Hist and ordinary planting use existing game assets through integration.
2. Resolve every change in level. Space elevations give working targets along sloping streets. The root stop to square climb gains 8 m. Test intermediate landings against the inn entry, market bend and shop access. Verify level landings on both sides of each door.
3. Check each building as a usable shell with interior, exterior fixture, service and ownership records. The narrow Caravan House return needs a room fit. Retest covered lanes with lights, goods, fittings and active furniture in place. Run separate visual and collision walks in both directions.
4. Each space’s reference number identifies its nearest study. Prepare its own focused views, matched cameras and detail comparisons as the work advances. This drawing supplies layout evidence only. Physical, kit and site reviews are open.

## Rebuild

Run from this folder with the repository Python requirements. The chart also uses Matplotlib. The tests check both original image hashes, reproducibility, the complete partition, narrow geometry, joins and passage isolation.

~~~sh
python -B district.py
python -B test_district.py
python -B chart.py
~~~
