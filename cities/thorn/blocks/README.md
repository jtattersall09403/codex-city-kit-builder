# Thorn · the grain road

![Proposed ground plan on the measured coast](plan.png)

A first **two-dimensional reservation plan** for [the revised city](../CONCEPT.md). Reproduce from the checkout root with `python cities/thorn/blocks/blueprint.py` using Shapely 2 and Matplotlib. The script tests the proposals before writing [the plan data](blueprint.json) and drawing. Local coordinates are metres east and north from the game pin. The colour key records building traditions. Use [the occupancy register](../authority/assignments.json) to look up the people, operator and legal status by ID.

## The walk

- **From the island.** Keep the public boat by the tavern and the separate quest berth by Ulvarys. Cross to the stone weigh yard. The former Guild store stands between the dry lane and the wage desk. A porter can reach the market without climbing the palace hill.
- **Through the square.** The red rectangle holds the removable Cardruhn stall beside its household. The hall opposite presents a carved Tsonac market front. Keep the axial climb clear when the stall closes or the conjuration demonstration takes place. The tile-roofed merchants around the west cistern lead to the timber lane. Give TwoLanterns its pair of iron lamps.
- **Up the hill.** The stair takes the centre of the [market view](../concepts/market.png) between parallel party-wall ranges. Follow four flights of 24 rises, each 175 mm high with 325 mm going, across three 1.6 m landings. The approach and exit allow another 4 m combined. Over 40 m the town rises from 2.4 to 19.2 m above water. The Vicecanons hear disputes on the left at the head of the stair. Riana faces the other side of the terrace. Keep the public release marker and waiting space outside. The hall leads to the palace across the terrace. Test sight to the fields over the old quarter.
- **Down to the gate.** Return past the Nine, old keep and smithy to the fort road. Through the south gate leave the weighing queue to one side of Coldbrine traffic. Keep the west and south tie-ins free for [field access](../fields/).

## Coverage and limits

The assessed boundary combines the curtain polygon, bridge and the island warehouse strip. The 10,488.50 m² total comprises 5,637.72 m² of provisional plots, 675.14 m² of wall and 4,175.64 m² of public ground, rounded independently. The 48 plots form 15 blocks. Three occupy a block apiece. The rest share at least one edge longer than 1 m with another plot. All have at least 5 m of summed public frontage. The code checks direct joins, the 27 named public spaces, previous town IDs, the three gate contacts, and both inland footprints against the traced shore. The public ground stays connected after a 1.2 m inward offset. Overlap and boundary discrepancy each measure below 0.00001 m². These checks use planning outlines only.

The two berth reservations reach water independently beyond this accounting boundary. Validate depths, wind, hull clearances and approaches before building. Complete the southern reed walk, flood margins and outlying shore treatments separately. Named lanes crossing other streets can have multiple pieces. Review each approach. Reconcile changing heights along the flanking lanes and at the palace rear with the terrain trial. Fit the separate keep enclosure, roofs, deep rooms, shell transitions and ramps. Check all doors and through routes in collision with real permanent dressing and encounter positions. Each named space still needs its dedicated generated study, measured camera pair and walking tests. No construction or review score follows from these numbers.
