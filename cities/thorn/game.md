# Thorn • the Jewel of the East

**Design brief for the kit and its game handoff, 4E 201.** This inventory uses the [Skyrim Argonia main snapshot of 20 December 2026][rev]. It records requirements, scene reservations and acceptance tests. It gives no credit for implementing them. The game database at that revision marks all 21 Thorn services [open][delivery].

**The place in one sentence.** Two families can point to the same saltrice field from the city wall and each tell the Vicecanons that their grandmother owned it on the day Dres fell.

The [research record][research], [place notes][notes] and [regional brief][region] put access to land at the centre of civic life. Give a visitor the evidence in walking order. Start with a quay full of grain going out and stone coming in. Pass the house that buys people's days, a square where a trader offers work, and a hall where the field boundaries are decided. Continue through a gate into the fields themselves. The sequence is a design proposal.

## What governs this build

| Evidence | Consequence |
| --- | --- |
| [Decisions 0040][d40] and [0042][d42] | The project uses its own world. Preserve the map site, the main quest and the services. Treat the old Black Marsh North actors, dialogue bearings, cage doors and population as historical source data. |
| [Owner's December 14 ruling][sources] and [building style][style] | The carried-source plan chose Baan Malur for civic massing and Cormaris for the separately walled Imperial keep quarter. Lilmoth supplied interior precedents for the tavern, apothecary and ironworks. The earlier BM&V Thorn source was retired. Counts in these donor descriptions differ between audits. Neither count sets the city's capacity. |
| [Decision 0043][d43], [December 20 ruling][method] and this commission | Build Thorn whole with its own kit. Keep the functions and regional references in the donor plan. Author new geometry around real approaches, field courts and the two kinds of quay traffic. This accommodates Thorn's distinct architecture and quest topology. Document discrepancies for the game-side design and intake. |
| [Main quest record][mn], [slice order][slice] and [quest consistency][consistency] | MN07 uses Thorn for travel. Protect the landing and southbound departure through changes of faction state. The faction texts are design promises. The older side-quest list gives optional future uses. |
| [Town character][town] and [kit intake][intake] | The kit supplies fitted rooms, paired portals, measured use regions, outdoor pitches, sightlines and routes. In the game, bind households, named people, schedules, doors, orders, interactables, quest states, signs and light to those spaces. Reconcile records on intake. |

## Ground and neighbours

[Place 225][place] means the 225th line of the current place table. The ID is `thorn`, importance 5, region `arnesian-jungle`, culture `crimson-red` (the Warden Marches). The [terrain record][pad] asks for a nominal 220 m flat pad and shore access within 120 m, with the bay east. The project estimates about 70 inhabitants. Both figures are planning guides. Derive actual extent from dry building land, roads, sailing room, drainage, adjacent sites and the housing schedule. Count sleepers per room, resident beds, shift workers and visitors separately. Leave the Hist in the field outside a gate.

**First spatial conflict.** Fort Thornmoth's centre lies about 159 m west by the place records, with its own nominal 60 m radius. A full 220 m disc would engulf that site. Hold its approach open and agree the western seam against registered terrain. The fort is a separate Archwarden toll jurisdiction. Keep its gate, detention facilities and services in the fort's plan. Do the same neighbour check with every terrain edit and field reach. See [Fort Thornmoth][fort], [the place table][place] and the [approach table][approach].

| Connection | Game requirement and test |
| --- | --- |
| [Sea-coaster hub][stop] | Small-draft sailing coaster or lighter. Put arrival, departure, boatman and waiting area on a public landing with a dry route to the market. Reserve navigable water, turning space, mooring and a follower landing. Keep this route independent of the quest ship. |
| [Reciprocal routes][routes] | Archon 4,148 m / 45 gold / 3 h, Seafalls 3,164 m / 35 gold / 2 h, Tsonac 819 m / 15 gold / 1 h. These are data values. Verify each operator, arrival heading, return and fare in game. |
| [The Pale Harvest][main] | Helstrom to Tsonac by rootworm, then Tsonac to Thorn by river boat. Walk about 540 m down the coast to Ysan's jetty, swim about 240 m to the wreck. The written phase shorthand calls the whole sequence a rootworm route. The travel table and quest detail put the transfer at Tsonac. Provide a legible pedestrian exit to Ysan even with markers hidden. |
| Regional roads | The registered link goes towards Coldbrine Mine SW, with Marshgate Watch on the southern approach. Preserve westward access toward Fort Thornmoth and the northern Tear trade direction. Keep lore bearings distinct from surveyed road endpoints. Test a cart and an actor at gates, bends and thresholds. Follow the [road ruling][roads] for continuous finished grades, spans, piers and recorded land corrections. |
| Water and field paths | The [approach table][approach] gives Coldbrine 377 m by road, Marshgate 449 m by road, Ysan 539 m on foot, Kharraluhl 531 m via marsh, Bala Karag 314 m over water and the Silt Bride 300 m by dive. These are route-planning values. Verify actual path lengths separately. Allow a swimmer to re-enter safely. |

## The cultural layers

| Evidence | Required reading at city, street and room scale |
| --- | --- |
| [Thorn history][lore] and [eastern seaboard][east] | The founders were Barsaebic Ayleids. Show old load-bearing masonry under newer work, including at an opening or a water cut where the change of fabric is visible. The extinct Cantemiric Velothi left regional ruin sites. Let recovered fragments appear in the relic market. Thorn's living Dunmer have later ties to Dres and the coastal plain of Tear. |
| [Dres history][east] and the project's [local construction study][marsh] | Give former estate compounds an enclosing yard, gate, raised watch position, crop-drying shed and a working connection to the field or water. Local stone feet, timber, mud brick, limewash, rounded plaster returns, shuttered arches, a curved roof with lifted ridge, reed or fired tile, covered timber ways and canal steps supply the regional material vocabulary. The specific profiles are design inferences. The study's Hlaalu donor suggestions concern usable parts. Avoid importing a whole Vvardenfell house style, ash landscape, shell town or fungal tower. Chitin and netch leather have a place on market counters. |
| [4E 201 city account][state], [Marches][march] and [population method][population] | Three in four residents are described as Argonian. The north-east demographic prior suggests roughly one in five Dunmer and a small group of Imperial descendants and other travellers. Use mixed households and businesses, with Argonian timber and reed quarters around the walls. Give ordinary households dry thresholds, sleeping rooms, storage, paths to their work and places to receive kin. Building age and occupation can differ. The demographic prior sets no building percentages. |
| [Current city notes][notes] | Thorn Palace and both Conclaves survive. Distinguish Riana from the One by entry, silhouette and room. Keep the former Mages Guild hall legible as a converted saltrice store. Put shrines to the Nine within the old Imperial quarter. Give the Dunmer Temple a distinct Saint Roris shrine. Give the field Hist a public approach free of the toll and cargo queues. If there is a pool, it contains sap. |
| [City government][consistency] and [local history][lore] | One to three locally chosen Vicecanons decide field claims. Ex-Archein managers' descendants and freed labourers' descendants both hold land. The old Imperial quarter records an earlier government. The current watch is local. Fort Thornmoth and the Xeech-Leel's Archwardens keep the frontier. Distinguish an old emblem cut into stone from a present office sign. |
| [Avumar and Heita-Meen][lore] | A buried burnt course or damaged old service passage can recall Avumar's destruction of Thorn. Field boundaries and a sightline from the Vicecanons' hall can convey the history of Heita-Meen's escape and the fall of Glathis Dres in 2E 572. An alcove could accommodate the Slave-Coffles painting. These are proposals for historical evidence. The current city is intact and prosperous. |

## Service matrix

Sequence numbers follow [place_give][gives]. Each reservation needs an approach, usable side and a return to circulation. Demonstrate those with the actual asset and its interaction volume on intake. A seller needs space for both the person serving and the customer.

| Seq | Place and fixture | Acceptance condition |
| ---: | --- | --- |
| 0 | Public quay | Dunmer boatman can give all three journeys. A shore arrival can find him without entering ship combat. |
| 1 | Market square | Dunmer general trader Ervyn Cardruhn has chitin, netch leather, iron tools, lockpicks, Tear potions and saltrice. Provide the separate strongbox and demonstration space below. |
| 2 | West gate smithy | Argonian smith trades iron, steel and Dunmer chitin. Allow a second actor in the yard if Huzei arrives. |
| 3 | Smith's forge | Hearth, fuel, ventilation and an operator position. |
| 4 | Smith's anvil | Check its working side and animation against the forge and passing route. Reconcile any combined forge/anvil asset. |
| 5 | Smith's yard | Grindstone with operating and entry clearance. |
| 6 | Smith's yard | Armour workbench with unobstructed access. |
| 7 | Beside smithy | Smelter with heat clearance and material delivery space outside the west gate throat. |
| 8 | Hide-sellers' quay | Tanning rack and user stay clear of the gangway. |
| 9 | Apothecary | Saltrice, Hist-sap resin and swamp ingredients at the counter. |
| 10 | Inside apothecary | Working alchemy lab. |
| 11 | Conclave of the One | Dunmer enchanter, soul gems, scrolls, Illusion, Alteration and classic Destruction through Adept, Mark and Recall with scrolls, Bone Spirit. See [magic sheet][magic]. |
| 12 | Same Conclave | Arcane enchanter accessible for the Resist Frost exercise in House Cardruhn 5. |
| 13 | Dockside tavern | Innkeeper serves food and drink. Check the entrance from the quay. |
| 14 | Same tavern | Rentable room with a guest bed and a clear overnight route. |
| 15 | Same tavern | Working cooking pot at the hearth. |
| 16 | Quay | Smuggler buys stolen goods after the ring's job. Preserve independently of the conditional safe-house fence. |
| 17 | Market | Vicecanon's factor teaches Expert Speech. Allow movement to the hall for the log handover. Reconcile identity and schedule before casting. |
| 18 | Dockside tavern | Purse-cutter teaches Journeyman Pickpocket. Provide a social position separate from the service queue. |
| 19 | Temple | Saint Roris shrine maintained by Dunmer families. Activation cures disease and grants eight hours of Resist Disease. |
| 20 | Paddies around city | Provide six reachable saltrice harvests alongside the larger planted fields. Verify ingredients and activation individually. |

## Quests that change the plan

All states below are design obligations for the handoff. Keep the pre-quest city friendly. Stage conflicts locally. Check returns after every door, patrol, schedule or trading-state change.

| Story | Spaces and state tests |
| --- | --- |
| [House Cardruhn][card] • joining and 1–6 | Mark the stall in the square. Give Ervyn sight of a player demonstrating any conjuration at Conjuration 20. Keep stall crates, a strongbox and a clear approach for recruitment. The household's trade is visible. Its necromancy hall is at Ovezza. The Walled Gallery in the opposing line ends recruitment. |
| [The Sisei-Xul][sisei] • 6–7 | If liberated, Huzei can give Coldbrine salt at the west smithy. Bring the Silt Bride log to the Vicecanon's factor inside the hall. Close the stall independently, with its goods and merchant switched off. Keep normal square circulation and a site for the Cardruhn household. |
| [The Saltrice Queen][ship] • Cardruhn 12 | Moor a distinct boardable vessel. Ervyn first addresses the player at the quay. Provide a Master-locked door and an interior hold, barrels, strongbox, satchel and space to fight through three crew to Ervyn. With Ervyn, the player gains the stall strongbox with 2,000 gold and its trade. With Dalvela, trade closes and Thorn sets a 2,000-gold bounty. |
| [The Thrall Ship][thrall] • Sisei-Xul 12 | Same vessel in a different state. Reserve positions for Ervyn carrying the key and two crew on the quay. Test lockpick, immobilisation and theft, and combat entry. In the hold allow the bound dead to rise around the binding-stone and leave orders. On return, allow Neeja to approach the player first if alive, including the urn/key exchange. Keep passage to the public boat. |
| [Chainbreakers][chain] • joining, 1, 7 and 11 | Their second house is Llaros Seloth's safe house in the Argonian timber quarter. Name his door and show exactly two iron lanterns by it or in a window. Reserve a member bed, chest and keeper, and a route to Coldbrine. Enable the later confrontation. In the legal ending this house closes. In the Fire ending Llaros becomes a fence. |
| [The Counting-House][count] • Chainbreakers 11 | Give House Ulvarys its own raised timber saltrice warehouse on the quay. Separate it from the former Guild store. Front door open by day, Expert lock at night. A visitor can hide until closing. Two watchmen patrol the stacks. Preserve a concealed path and escape, a partitioned factor's room, letter chest with three readings, and a distinct 400-gold strongbox. The great roll is at Julo. |
| [Consistency across lines][consistency] | Keep the stall, Seloth's door, Ulvarys warehouse and ship distinct. Keep access to a guard post for paying a city bounty. Do not repurpose the ordinary boatman as crew. The main journey survives either faction ending. |
| [Older standalone ideas][older] | Optional future capacity for a movable memorial with three sites, witnesses and archives, a physician's clinic with secure records, and a family archive over a flooded cellar. Their imported MQ12/LQ19/LQ20 identifiers are historical proposals. Keep the current main quest authoritative. |

## Daily life, law and evidence for review

- **The Owing.** [Native law][law] requires an outdoor work marker, a release marker near the hall or landing, a waiting spot for a follower and a locked council stolen-goods chest in the lawkeeper's room. A field channel gives a plausible work site. Preserve a clear return from it. Thorn has no prison cell or formal courthouse. The city's [friendly D0 standing][danger] coexists with bribery and theft. Its [P4 wealth][wealth] permits T4 private goods while its open tier is T1.
- **Market and cargo.** [Trading ties][ties] support Guxal hides, sap and smoked fish, Arorha fired pots and ochre, Aroxhu madder, Cutbank logs and boards, Coldbrine salt, Ysan stone and lime, and carved goods from Tsonac. Use distinct wet unloading, dry grain storage, curing, packing, repair and retail spaces. Provide a quieter route past the guards for the moon-sugar ring. The old East Empire Company export trade belongs to the city's history.
- **Local hooks.** [Thorn's outgoing ties][out] give a smith buying Velothi bronze from Balormaak, relic buyers for Bala Karag, Kharraluhl and Virtluush, a grandmother seeking an ancestor mask, families leaving food and incense, a ferryman searching for a lost boat, a missing barge of pots, divers and several claimants to the Silt Bride's log. Reserve a relic stall and a route to the water. Keep the Silt Bride, Pale Harvest and Saltrice Queen distinct.
- **First sight.** A proposed daytime arrival encounter puts a field worker and a tally keeper in dispute at the weigh point, in sight of the public landing. Leave the actor names and hours to the game cast. Preserve the sightline through loaded and unloaded states. Default [marker settings][markers] make the skyline, gate silhouettes, service signs, paired lamps and unobstructed coastal path important for directions.
- **Review before claiming delivery.** Walk each arrival both ways, visit all 21 service rows, test six harvests, test both shipside encounter layouts separately, and follow the stealth route after closing. Compare paths through dry and wet ground, verify bedroom capacity and exits, test the Owing return, and repeat the journey toward Ysan with the stall and safe house closed. Record actual collision, load doors, navmesh and use tests separately from geometric evidence.

[rev]: https://github.com/jtattersall09403/skyrim-argonia/tree/ba5dc3afb28ac248a4a1ccd096787cce285bf86b
[delivery]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/give_delivery.jsonl#L1312-L1332
[research]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/sources/research/places/northeast.json#L4
[notes]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_note.jsonl#L2253-L2262
[region]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/world/regions/arnesian-jungle.md#L41-L57
[d40]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/decisions/0040-records-fit-the-story-and-the-ground.md
[d42]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/decisions/0042-the-new-world-is-the-project.md
[sources]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/owner-rulings.md#L2039-L2055
[style]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/building_style.jsonl#L32
[d43]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/decisions/0043-a-place-may-be-built-whole-by-the-owners-city-kit.md
[method]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/owner-rulings.md#L2309
[mn]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/quests/main/mn07.yaml#L1-L52
[slice]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/phases/nw-08-build-slice-2-places.md#L39-L49
[consistency]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/consistency.md#L20-L85
[town]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/design/town-character.md
[intake]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/design/kit-built-places.md
[place]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl#L225
[pad]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_terrain_need.jsonl#L318-L319
[fort]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place.jsonl#L49
[approach]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/travel_approach.jsonl
[stop]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/travel_stop.jsonl#L37
[routes]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/travel_route.jsonl#L80-L82
[main]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/main-plot.md#L696-L710
[roads]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/owner-rulings.md#L2325
[lore]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/lore/thorn.md
[east]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/lore/regions/thornmarsh-and-east.md#L7-L65
[marsh]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/research/new-art/foreign-and-remnant.md#L142-L153
[state]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/lore/extrapolation/argonia-4e201-state.md#L499-L516
[march]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/culture.jsonl#L1
[population]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/world/92-demographics.md#L1-L58
[gives]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_give.jsonl#L1312-L1332
[magic]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/sources/magic/magic.json#L747-L752
[card]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/house-cardruhn.md#L92-L116
[sisei]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/sisei-xul.md#L239-L260
[ship]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/house-cardruhn.md#L326-L375
[thrall]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/sisei-xul.md#L331-L387
[chain]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L197-L206
[count]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/lines/chainbreakers-newworld.md#L435-L448
[older]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/story/design/quests/50-side-quests.md#L56-L82
[law]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/design/law.md#L49-L75
[danger]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_danger.jsonl#L225
[wealth]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_wealth.jsonl#L225
[ties]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl
[out]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/newworld/story/data/db/place_tie.jsonl#L368-L384
[markers]: https://github.com/jtattersall09403/skyrim-argonia/blob/ba5dc3afb28ac248a4a1ccd096787cce285bf86b/docs/owner-rulings.md#L1823
