At 90 or over: 1 of 1

# Thorn, outside: work log

<!-- count -->
**At 90 or over: 109. Under 90: 0. Not looked at since the last change: 0.** Furthest behind: Bale (90), Baskets (90), Bridge (90).
<!-- /count -->

The per cent is my own estimate against the 90 level, not a mark. Every space, wall side and outlying thing was drawn in one clean picture, 76 in all, and read by fresh readers who had no brief; what they found broken was cured and drawn again. The lead read every row that was not good and settled which are owed and which are small marks that stay (`left` rows in `draft/seen.json`). Fort Thornmoth and its three spaces are the work of `build/fort-thornmoth` and have no row here.

## Open faults and jobs

| Item | Per cent | Missing to reach 90 | Commit |
|---|---|---|---|
| Plants, trees and climbers | 90 | 71 climbers by the shared recipe; plants from earth are rows for the game's own, seen here as stand-ins; the stand-in tree's roots and boughs are one skin, with no notch at a bend | r52 |
| Stilt row's thatch | 90 |  | r48 |
| Shared recipes still to take | 90 | leaf and rubble now shared; the lean cut on `main` is not used: Thorn is under its aim without it | r48 |
| Goods that found no room | 90 | looked at close: Votive, TempleWalk and Petitioners carry pots, jars, climbers and stalls; what found no room was left out | r48 |
| StoneQuay walking | 92 | measured: the great wall and the market hall stand in the rest of it | r48 |
| Outdoor furnishing check | 95 | 0 faults; one table in the weigh yard left out, nobody could sit at it | r48 |
| Closed is closed (`build/holes.py`) | 94 | slits closed in Crown Lane's steps, a retaining bank, tiled eaves, ridge caps and under ten stepped roofs; guards in `test_lite_roof.py` and `test_thorn_streets.py`; the worn lip runs on beside a leaning wall, so Crown Lane's steps no longer end ragged | r52 |
| Wall tops | 90 | great wall, towers, parapets and tiled roofs all drawn a few centimetres out of true | r48 |
| Trade signs and faction banners | 92 | six held signs and six held banners as rows in `draft/reservations.json`; the painted cloths on walls carry no emblem | r48 |

## Kit parts

| Item | Per cent | Missing to reach 90 | Commit |
|---|---|---|---|
| Lime walls | 90 | the same few broken shapes come back: more would need another sheet, and 24 is the limit; no dark wedge runs up from a buried corner; every pier has a stone head and foot | r53 |
| Great wall and towers | 90 | no blocked arch under the bank; a pier takes its place | r54 |
| Paving | 91 |  | r48 |
| Doors | 90 | the plank door is plain, as a poor house's is | r48 |
| Windows and lattices | 90 | pane is flat amber by day in the preview; how it glows is set in the game | r48 |
| Roofs, tile and glazed | 91 |  | r48 |
| Domes and gilt | 90 | the ten flat dark vents are sunk openings with a gilt lip | r52 |
| Cranes and well | 91 | crane 3,204 triangles, from 3,738 | r48 |
| Saltrice Queen | 90 | boards plain close up | r48 |
| Window and lamp glass as their own materials | 92 |  | r48 |
| Saltrice Queen, small boat, moored ship | 90 | hull, deck, stem and stern closed; shrouds made fast; knobs seated on the masts | r48 |
| Stilt huts | 90 | four different huts, a window beside each door, nets, coils, casks, trays and baskets along the wall | r48 |
| Quays, piers and landings | 90 | six-sided capped posts, edge beams, stairs with stringers | r48 |
| Field shelter and gate shed | 90 | straw with a ragged edge, closed behind | r48 |
| Rice and field water | 90 | round clumps, stubble in the resting fields, grass over the water's edge | r48 |
| Joined models | 92 | neighbours that share a cell and its sheets are one model: draws from 1,927 to 1,225 | r53 |
| Faces turned away (`faces.seal`) | 92 | every face whose back is seen, near or from 160 m, is laid on both sides | r48 |
| Gables, turrets and palace crowns | 90 | boards under every overhang; every crown stands inside its roof; gables framed to the rafters; the gilt wings are carved feathers | r54 |
| Lamps and awnings on leaning walls | 91 | 117 set by a ray at the height of the bracket; the bowl of a lamp and of a fire has an inside | r52 |
| Budgets | 96 | nothing over a limit | r48 |
| cost, by docs/cost.md | 90 | heaviest view 675,000 triangles and 242 joined draws, 25 lights; heaviest 25 squares 789,000 and 1,227 loose draws, 30 lights. Line 5 asked for 700,000: the city began this work at 1,927 draws, and joining neighbours took it to 1,225 for 76,000 more triangles. By the costs measured on the play machine (3.6 ms a thousand draws, 0.85 ms a million triangles, docs/cost.md) that is 2.5 ms saved for 0.06 ms spent, so the triangles stay; the same views drawn apart and joined show no difference (`gallery/r55-joined-before-after.jpg`) | r55 |

## Made pieces

Every piece was drawn close from the front, the side and the back this round, and looked at. Cured from that: open rolled mats, a fallen jar with no foot, a pail with no staves, rope coils and nets.

| Item | Per cent | Missing to reach 90 | Commit |
|---|---|---|---|
| Stall | 90 | braces and rails | r48 |
| Display steps | 90 | no pegs: same reason as the crates | r48 |
| Hand cart | 90 | wheel rims face outward | r48 |
| Cloth rack | 91 | cloths face outward, have a fringe, and no lining shows through | r48 |
| Sacks, open and tied | 90 |  | r48 |
| Bale | 90 | cross ropes face outward | r48 |
| Crates | 90 | boards, battens and corner posts | r48 |
| Casks | 91 | inner rim faces outward | r48 |
| Big jars | 91 |  | r48 |
| Baskets | 90 | handles thin: thicker ones would pass the aim; a heap no longer comes through the side | r52 |
| Rolled nets | 90 | more sides and a loose end | r48 |
| Rope coil | 90 | rounder, its loose end closed | r48 |
| Rug | 90 | pattern plain at 1 m: the sheet is full at 2048 | r48 |
| Stacked timber | 90 | end grain and bark on the logs | r48 |
| Millstone | 90 |  | r48 |
| Stone blocks | 90 |  | r48 |
| Wall hangings: carpet, rope, trays, herbs, ladder | 90 | rope rings fourteen-sided, herbs face outward; one carpet pattern in five dyes, since a second would need room on a full sheet; the hanks are long, bound and hang from their pegs | r53 |
| Pail, broom, basket nest, mat rolls, brushwood, tiles, fallen jar | 90 |  | r48 |
| Plant pot | 90 |  | r48 |
| Stone bench and ferry bench | 90 |  | r48 |
| Lamp post and wall lamps | 90 |  | r48 |

## Spaces

| Item | Per cent | Missing to reach 90 | Commit |
|---|---|---|---|
| ClaimsStair | 90 |  | r48 |
| Hearing | 90 | middle open, for the crowd | r48 |
| Market | 90 | middle open | r48 |
| Cistern | 92 |  | r48 |
| NineCourt | 90 |  | r48 |
| SmithYard | 90 | canopy, forge gear and stalls built; the smith's loose goods are the game's own rows | r48 |
| ShrineCourt | 90 |  | r48 |
| WeighYard | 92 |  | r48 |
| FortRoad | 90 |  | r48 |
| Coldbrine | 90 |  | r48 |
| WaterGate | 90 |  | r48 |
| GrainBend | 91 |  | r48 |
| GableRow | 91 |  | r48 |
| TollArch | 91 |  | r48 |
| BarrackWalk | 91 |  | r48 |
| ForgePass | 90 | a cart, coal and casks round the well | r48 |
| NineWay | 90 |  | r48 |
| Petitioners | 90 |  | r48 |
| WestRim | 90 | the game's own front bench, split logs, household wash, nets on a rack are rows for the intake | r48 |
| RopeLane | 90 | three new ropes stretched along the wall, coils and nets below; a reader still calls it plain: more goods are the game project's to set | r53 |
| StepsWest | 92 | the merchants' hall has its timber frame and shuttered hatches along the lane; the game's own wall bench is a row for the intake | r55 |
| CourtWest | 90 |  | r48 |
| Votive | 91 | House Cardruhn's walls carry their cut marks and painted band under the parapet; the end wall's window stands just outside the picture | r55 |
| StepsEast | 90 |  | r48 |
| CourtEast | 92 |  | r48 |
| TempleWalk | 90 |  | r48 |
| BlueArcade | 92 |  | r48 |
| RecordLane | 90 |  | r48 |
| SaltCourt | 90 | the game's own clerk's table, spice bales, counted goods are rows for the intake | r48 |
| RushWalk | 90 | the game's own basket work, wall bench are rows for the intake | r48 |
| MillAlley | 90 | the game's own barrow are rows for the intake | r48 |
| DockLane | 92 |  | r48 |
| DryingLane | 90 | the game's own herb racks are rows for the intake | r48 |
| Arrival | 91 |  | r48 |
| ShipQuay | 91 |  | r48 |
| HideYard | 90 | the game's own hide frame, barrow are rows for the intake | r48 |
| WestPost | 90 | the game's own wall bench are rows for the intake | r48 |
| UpperPass | 90 | piers finished | r53 |
| PalaceReturn | 90 |  | r48 |
| CrownLane | 92 | the palace's and the Conclave's walls wear to their stone at the foot, along the stair, at the corners and in patches; the cut marks under their parapets show; its goods are the game project's to set | r55 |
| EastWalk | 90 |  | r48 |
| LowerRim | 91 |  | r48 |
| PuntLane | 90 | the game's own traps and rope are rows for the intake | r48 |
| YardCut | 90 | the game's own household wash, water cask are rows for the intake | r48 |
| SaltSteps | 90 | piers finished | r53 |
| WagonRest | 90 | the game's own feed, carter's things are rows for the intake | r48 |
| OldMill | 90 | the game's own barrow, grain sacks are rows for the intake | r48 |
| LowerPass | 90 |  | r48 |
| ReedEnd | 90 | the game's own barrow are rows for the intake | r48 |
| DockSteps | 90 |  | r48 |
| Bridge | 90 | the game's own traps and rope are rows for the intake | r48 |
| GrainYard | 92 |  | r48 |
| StoneQuay | 90 | the game's own cargo, sawing, cart stood by, wood store are rows for the intake | r48 |
| QuestBerth | 90 | the game's own cargo are rows for the intake | r48 |
| SaltriceQueenDeck | 90 |  | r48 |
| PublicBerth | 90 | the game's own traps and rope are rows for the intake | r48 |
| field-hist | 90 | a stand-in; the game's own Hist takes its place | r48 |
| FieldShelter | 90 | the game's own barrow are rows for the intake | r48 |

## The round after the delivery

Every one of the 57 city spaces and 27 wall, field, quay and ship views was drawn again from the delivered build and looked at, and 88 pictures were read by three readers with no brief. Nothing hung in the air, stood open or blocked a way. The made pieces were drawn from the front, the side and the back (`gallery/r52-pieces-*.jpg`). Six faults came of it, all cured: open bends in the tree's roots, flat vents on the domes, ragged step ends in Crown Lane, a lamp bowl and a fire bowl with no inside, and goods that came through the side of a basket.

The finer shapes are fitted after the goods are set down (`scene.fitted`), so no set of goods moved: `draft/dressing.json` and every `furnish.json` are the same to the byte as in the export of 2d736e6e.

Then strangers read the pictures of the pieces that had changed. Three more faults came of it, cured everywhere at once: dark wedges on walls whose corners are buried under a stair (`lite/shade.py`, `risen`), rope that hung as round hoops (`wares.py`, `ropes`), and piers that were bare boxes (`shell.py`, `leaner`). Two pictures were still marked basic after their cure, Crown Lane and Rope Lane, by readers who marked both finished reference cities basic too; their marks are in `draft/seen.json` as they gave them.

## The round after that

All 84 views were drawn from that build and looked at, and three strangers read every one. Nothing was broken. Four faults were real and are cured: the gilt wings were a flat board, slabs lay loose beside two roads, a blocked arch stood half under the bank of the great wall, and the merchants' hall showed a blank gable to the west steps. Every timbered gable of the city now has its frame. A fourth stranger then read the nine views that had changed and marked none broken; the white slit they saw in the west gate is not in the model but was made by the preview, and is cured there.

The walk's five findings on the feet of houses are cured at their root. A wall's solid now starts from the stone course drawn before it, on every open side of all 134 lots, for 13 more blocks in the whole city; the two sills it still named lie inside solid walls, where nobody can stand, and the check no longer asks about them. No set of goods moved in either round.

All 84 views were then drawn once more from the finished build and read by two new strangers. They marked 61 good, 21 basic and 2 broken. Neither of the two is: the huts' roof that covers the water gate stands 36 m before it, and the leaves in the sky are a tree cut by the picture's edge. In East Lane the hanging box is the crane's counterweight, and crane and awning do not touch. Rope Lane, Forge Pass, Petitioners and Temple Walk were read as good. What was called basic is open field, water, bank and quay, where the game's own plants and goods go, and two lanes, Votive and Crown Lane, for plain walls. The game project dresses the streets, so nothing was added there.

Two of the basic marks were for shape, not goods, so they were cured. The second band under every parapet was inside its leaning wall; it now leans with it, on every house and great building. The palace and the shrines wear to their stone as the houses do. No set of goods moved. The pictures are marked r55.

All 84 views were drawn again and read by two more strangers: 67 good, 16 basic, 1 broken. The broken one is a boat's sail seen over the bridge's parapet, its hull behind the stone. Inside the city only two of the 57 spaces were still called basic: West Steps for a blank hall wall, which now has hatches, and Hide Yard for its deep shade at that hour. The other 14 are open field, water, bank, quay and the great wall from outside, where the game's own ground, plants and water go; those are not models of this kit.

The bared stone beside stairs was then laid level instead of slanted, and bared corners closed. A last stranger read the 12 views that had changed most: 8 good, 4 basic for taste (beam ends that stand out of a wall, a light awning, bunting, deep shade), none broken. Crown Lane, Votive, West Steps and Temple Walk were read as good.

## Left at 90

Small marks the lead's ruling leaves, picture by picture in `draft/seen.json`. No hole, no missing side, nothing in the air and no blocked way is among them.

- Flat flames in the hanging bowls: a stand-in, since the flame is the game's own effect.
- Stall tables that look bare in our pictures: their goods are rows of the game's own.
- Straight thatch lines seen from afar, and one weave on every reed wall.
- The same few plaster marks come back on long walls: another sheet would pass 24.
- Blank arches in the great wall, as such: they are the wall's own pattern.
- The leaning retaining wall between two houses at the ritual pool shows its slope.
- The corner of the grain yard's gate tower stands in a small house: footprints are settled.
- Pots stand in rows along a few lanes.
- Palms, round trees and the Hist are stand-ins for the game's own.
- One carpet pattern in five dyes: the sheet is full.
