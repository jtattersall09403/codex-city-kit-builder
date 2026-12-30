# Woven reed and floating villages: what the kits must hold

*Written by `python cities/show-woven-floating/needs.py`. Change that, not this page.*

The places ask for 64 parts that more than one place, or one of the owner's named set pieces, needs. The five scenes show 61 of them, **95 in 100**; counted by how often a place asks for one, 292 of 300, 97 in 100.

Scenes: **R** `reed-island` (29 parts), **B** `book-bells` (18 parts), **L** `leviathan-camp` (19 parts), **N** `lantern-inn` (19 parts), **T** `tower-and-shell` (20 parts).

## Building

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| long house of bent poles under thatch, in bays, straight | 8 | make | `woven.run` | R | hixinoag, luntoc, outpost-1-m67, outpost-m14-m89, outpost-m3-m60, seafalls, siluo, uluo |
| the same bent round a curve, or growing wider and taller along its length | 4 | make | `woven.run`, a path and a width at each point | L | amalaja, inoio, outpost-1-m67, siluo |
| round house: dome | 6 | make | `woven.round`, profile `dome` | R | korydon, outpost-7-m69, outpost-9-m85, siluo, tribal-camp-4-m91, uluo |
| round house: steep cone | 5 | make | profile `cone` | T | fort-gysilla, surkina, tapauo, uluo, xibcan |
| round house: upturned basket, wide at the shoulder | 4 | make | profile `basket` | T | korydon, outpost-7-m69, outpost-9-m85, outpost-m22-m98 |
| slender tower that flares or leans | 3 | make | profile `quill`, with a lean | B | icalca, outpost-m23-m80, uluo |
| round lantern of lit hide | 1 | make | profile `lantern`, skin `hide` | N | xi-inou |
| steep dome scaled with shell, going down into the water | 3 | make | profile `dome`, skin `shell` | T | sal-axan, seafalls, shalaia |
| low cone of thatch on a foot of stone, clay or stakes | 3 | make | profile `cone` on `woven.stakes` or the other lane's plinth | T | siluo, surkina, tribal-camp-4-m91 |
| thatch that runs down into the water, or a slumped mouth | 3 | make | `woven.run` with a half section and state `rotted` | L | fort-gysilla, outpost-m18-m84, siluo |
| skin of hide stretched over ribs, seams and lashings | 3 | make | skin `hide` | L N | inoio, tribal-camp-m16-m82, xi-inou |
| skin of turf over wattle, one side only | 2 | make | `woven.bank`, skin `turf` | L | farm-28-m89, tribal-camp-m16-m82 |
| skin of woven panels in two colours, folded or flat | 4 | make | skin `woven`, pleated by a setting | B | icalca, outpost-7-m69, outpost-m23-m80, tei-kur |
| ribs of giant bone in place of poles | 3 | make | `woven.run` with `ribs='bone'` | L | amalaja, inoio, karketa |
| frame of bundled reed or bent pole seen inside, with purlins and lining | 9 | make | `woven.inside` | R T L | amalaja, luntoc, outpost-1-m67, outpost-7-m69, outpost-m22-m98, sal-axan, siluo, surkina, uluo |
| ring of sleeping shelves or ledges up a round wall | 5 | make | `fittings.ring_shelf` | T | outpost-m22-m98, outpost-m23-m80, surkina, tapauo, xibcan |
| stair or ramp winding round a round wall, inside or outside | 6 | make | `fittings.round_stair` | T | fort-gysilla, korydon, outpost-9-m85, outpost-m23-m80, surkina, xibcan |
| door mouth: hood, jambs, woven leaf, round or square | 10 | make | `woven.mouth`, `woven.leaf` | R B L N T | icalca, luntoc, outpost-m22-m98, outpost-m23-m80, shalaia, siluo, surkina, tribal-camp-m16-m82, uluo, xibcan |
| window of open weave, a slit with a flap, a smoke hole with a cap | 7 | make | `woven.window`, `woven.cap` | R B T L | icalca, korydon, outpost-m18-m84, surkina, tapauo, tribal-camp-m16-m82, uluo |
| legs of slanting stakes under a house | 4 | make | `woven.stakes` | T | outpost-m18-m84, outpost-m22-m98, siluo, surkina |
| leaf-shaped vane or finial over a hall | 3 | make | `woven.vane` | R | siluo, surkina, uluo |
| open screen of cane, weave or painted hide | 6 | library | `works.screen`; painted: `paint.panel` | B R | icalca, karketa, seafalls, uluo, xibcan, yina |
| wall of standing sedge with corners, doorways, cut ends | 3 | make | `fields.sedge` | T | outpost-1-m67, outpost-m3-m60, uluo |
| curved fence or two arms of stakes and wattle in the water | 5 | library | `cover.wattle` along a curve, by `fields.weir` | T | amalaja, outpost-1-m67, outpost-m14-m89, outpost-m22-m98, sal-axan |

## Afloat

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| ground of cut reed with a curled edge, any outline: new, old, wet | 4 | make | `afloat.ground` | R | luntoc, outpost-9-m85, tapauo, uluo |
| raft of poles or bundles in five sizes, round or square | 8 | make | `afloat.raft` | B N | hixinoag, icalca, inoio, lujei-ferry, tapauo, xi-inou, xibcan, yina |
| well through the floor, seen from above and below, with a lid and a ladder | 7 | make | `afloat.well` | R B | icalca, outpost-m14-m89, outpost-m22-m98, sal-axan, truowa, uluo, xi-inou |
| arched reed bridge, and planks from raft to raft | 5 | make | `afloat.bridge` | R B | icalca, korydon, nemeon, outpost-7-m69, uluo |
| landing or slip cut into the edge | 7 | library | `works.jetty`; `afloat.ground` with a notch | R N | inoio, lujei-ferry, outpost-m18-m84, sal-axan, truowa, uluo, xi-inou |
| mooring: stake, rope, stone anchor, long root | 6 | make | `afloat.moor` | R B N | icalca, nemeon, outpost-9-m85, uluo, xi-inou, yina |
| underside: ropes, hung nets and jars, trailing roots | 3 | make | `afloat.under` | R | outpost-9-m85, uluo, xibcan |
| floating bed of rice or herbs | 4 | make | `afloat.bed`, the plants by `plants` rows | R | surkina, tapauo, uluo, yina |
| reed boat with curled ends, whole and rotten | 6 | make | `afloat.boat` | R N | amalaja, hixinoag, nemeon, truowa, uluo, xi-inou |
| plank boat, punt, ferry raft | 5 | library | `works.boat`, `afloat.raft` with a sweep | N | hixinoag, inoio, lujei-ferry, truowa, xi-inou |
| house on a raft with a hooped cabin | 4 | make | `woven.run` on `afloat.raft` | N | hixinoag, nemeon, xi-inou, yina |
| lamp low on the water: on a float, a stake, a mast | 4 | make | `fittings.float_lamp` | R N | lujei-ferry, sal-axan, uluo, xi-inou |
| tall mark to steer by: a mast with hung shell and cloth | 3 | make | `fittings.mast` | R | lujei-ferry, luntoc, uluo |

## Under the water and the ground

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| clay bell full of air, outside and inside, one with an open foot | 1 | make | `bells.bell` | B | icalca |
| woven sleeve stair sealed with sap, whole and torn | 2 | make | `bells.sleeve` | B | icalca, outpost-m23-m80 |
| dry ledge round open water in a room | 4 | make | `fittings.ledge` | T | amalaja, outpost-9-m85, outpost-m14-m89, sal-axan |
| earth burrow or pit with a trodden floor | 6 | library | the wild-deep lane's cave; the joint is `woven.mouth` on a bank | L | inoio, outpost-m3-m60, siluo, tei-kur, tribal-camp-4-m91, tribal-camp-m16-m82 |

## Colour and marks

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| painted planes in a people's colours, on hide, reed or board | 5 | make | `paint.planes` | B | hixinoag, icalca, tei-kur, xibcan, yina |
| razor raft: a rider's painted blade, on the water or stood on end | 2 | make | `paint.blade` | B | xibcan, yina |
| painted figure panel, lit from behind | 2 | make | sheet `WrSkin`, five figures | N | tei-kur, xi-inou |
| strings of shell, bone, bells | 6 | make | `fittings.strings` | R B L | icalca, korydon, outpost-m18-m84, seafalls, shalaia, uluo |

## Work and living

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| fish rack, from a man's height to a tree's, in rows | 11 | make | `fittings.rack`; the held rack is 2 m and Nordic | R L | karketa, luntoc, outpost-1-m67, outpost-m14-m89, outpost-m18-m84, outpost-m22-m98, outpost-m25-m90, sal-axan, tribal-camp-4-m91, uluo, yina |
| hide rack and stretched hides | 4 | held | `tanning rack`, `hide frame`; hung hide `wares.cloth` | L | farm-28-m89, inoio, tribal-camp-4-m91, tribal-camp-m16-m82 |
| clay hearth in a reed floor, with its smoke hole | 9 | make | `fittings.hearth` | R L N T | inoio, luntoc, nemeon, outpost-1-m67, outpost-m22-m98, surkina, tei-kur, uluo, xi-inou |
| hammock between two poles | 5 | make | `fittings.hammock`; the held one is 3.84 m long and has its own frame | R N | nemeon, outpost-1-m67, outpost-7-m69, tapauo, yina |
| mat bed on a reed or cane bench; bunk between two ribs | 9 | make | `fittings.berth` | R L N T | inoio, luntoc, outpost-m14-m89, outpost-m22-m98, outpost-m3-m60, sal-axan, siluo, uluo, xi-inou |
| counter of bundled reed or cane | 6 | make | `fittings.counter` | R N | nemeon, outpost-m18-m84, siluo, uluo, xi-inou, yina |
| shelf hung on ropes, book shelf that fits a round wall | 4 | make | `fittings.hung_shelf`, `fittings.round_shelf` | B T | icalca, sal-axan, uluo, xibcan |
| reading seat and desk | 2 | make | `fittings.round_desk`; `woven chair` is held | B | icalca, yina |
| table low to the floor, seats on the floor | 5 | make | `fittings.low_table`; the held tables are 0.8 m | R N | luntoc, siluo, tei-kur, uluo, xi-inou |
| jars, baskets, sacks, nets, floats | 8 | held | `table.json`: murk jar, wicker basket, net basket, rope coil | R B L N T | inoio, luntoc, outpost-m22-m98, siluo, surkina, tapauo, uluo, xi-inou |
| loose things to take: darts, poisons, fish, shells, books, tools | 9 | held | `held.json`, `measures.jsonl` | R B L N T | icalca, luntoc, outpost-m22-m98, sal-axan, siluo, tribal-camp-4-m91, uluo, xi-inou, yina |
| eel trap, fish basket, creel | 5 | make | `fittings.creel` | R N T | outpost-9-m85, outpost-m22-m98, siluo, tapauo, xibcan |
| net hung to dry on poles | 5 | make | `fittings.net` | R T | outpost-1-m67, sal-axan, seafalls, truowa, uluo |
| curtain or partition of hide or mat | 3 | library | `wares.cloth`, `cover.mat_over` | L R | inoio, tribal-camp-m16-m82, uluo |
| leaning rack of whole trunks hung with meat; smoke pots | 1 | make | `fittings.rack`, kind `trunk` | L | tribal-camp-4-m91 |

## Set pieces

| Part | Places | From | How | Shown in | Which |
| --- | --- | --- | --- | --- | --- |
| leviathan's or serpent's skull | 2 | make | `bones.skull` | L | inoio, tribal-camp-m16-m82 |
| whale's jaw set up as an arch; street-long wet cloth | 2 | make | `bones.jaw`; cloth `wares.cloth` | none | inoio, karketa |
| rack or arm in twelve rows round a hearth | 2 | make | `fittings.rack` set in a ring | none | luntoc, tapauo |
| drowned house of another people used by this one | 4 | library | velothi, kothringi and Imperial lanes; ours is the raft over it | none | luntoc, nemeon, outpost-m22-m98, yina |

## Left for the place

Asked by one place, and nothing else will use it.

- Seafalls: ship's stern, bow and cabin as houses (wreck-timber); giant clam house in three sizes.
- Shalaia: the hill of shell itself and its striped wall; its rooms are a dome with skin `shell` seen from inside.
- Lujei Ferry: the seventeen carved oars.
- Tapauo: the straw figure's hat, arms and coat of a hundred garments; its body is `woven.round`.
- Ropewalk: the wall of coiled cable.
- Siluo: the centipede's head with its lamps and feelers.
- Hixinoag: half houses of four other towns.
- Tei-Kur: the standing loom with a wall growing from it.
- Basket Willow: the living willow (root-canopy).
- Fort Gysilla: the mountain of thatch: many coats of `woven.round`, and the ramps through it.
- Truowa: the wooden table over the harbour (stilt-reed).
- Korydon: the pillars, the metal rope and the hung decks (kothringi).
- Fly Racks: the red haze (an effect of the game's side).
- Amalaja: the three rings of inward poles.

## Rooms and spaces

| Kind | Where | Who | What it holds |
| --- | --- | --- | --- |
| hall where a people meets | Uluo's moot hall, Thatched Reach, Xibcan, Creel Ford | elder, council, whoever comes | tunnel or cone; open middle, hearth, seats along both walls, a well |
| home of one family | Uluo, Siluo, Sunken Grove, Surkina, Fly Racks, Luntoc | 2 to 6 sleepers | dome or hump; berths along the wall, hearth or lamp, a low table, stores |
| inn or travellers' house | Xi-Inou, Uluo, Surkina, Seafalls | keeper, cook, guests | bunks round a lamp, counter, pot |
| reading room and library | Icalca, Yina, Xibcan's loft | one scholar | round shelves, one seat, one lamp |
| shop at a door or a landing | Uluo, Yina, Nemeon, Shellcutters' Landing | one trader | counter of reed, wares behind |
| workshop over or in the water | Sal-Axan, Shellcutters' Landing, Gar Pens | jewellers, cutters, fishers | ledge round open water, benches, clam baskets |
| hunters' long gallery | Long Blind, Inoio, Fly Racks | a family of hunters | berths between ribs, curtains, racks, hides |
| cook-house | Uluo, Amalaja, Tall Sedge | a cook | hearth under a smoke hole, racks, jars |
| landing | Uluo, Xi-Inou, Lujei Ferry | raft-masters, fishers | boats, mooring stakes, nets, creels, a stall |
| drying yard | Luntoc, Tall Sedge, Uluo | the whole people | racks, stooks, mats, smoke |
| garden afloat | Uluo, Tapauo | the whole people | beds, planks between them, a seat |
| under the town | Uluo, Icalca, Basket Willow | swimmers | ropes, anchors, hung jars and nets |
