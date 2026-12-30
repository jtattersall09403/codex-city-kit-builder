# Red-clay lane: what the places need, and the kit that gives it

*Read whole from [places.md](places.md), 27 places, on 30 December 2026. Short names: arx Aroxhu, sto Stormhold, aro Arorha, ino Inoja, mar Marzai, noo Noota Nara, bad Badal, cro Crooked Causeway, gaw Gaweja, jox Joxhi, khi Khiar, tur Turtle Gate, ren Renhu, ten Tenmal, vic Vicrium, arm Armanias, del Delta Ferry, rcw Redclay Watch, sur Surkina, tei Tei-Kur, cfm Clay-Face Mere, yal Yalugo, dau Daubed Hall, smo Smoking Byre, jul Julo, bla Black Mouths, red Red Wallow.*

## 1. The parts

"Shown" is the scene that has it: **P** the potters' hill, **W** the wall by the lake, **M** the mud mouth, **S** the foot of Stormhold.

| # | Part | Places | Which | From | Shown |
|---|---|---|---|---|---|
| 1 | Round clay house, thick wall, reed roof | 12 | arx sto noo bad jox tur ren ten sur jul yal arm | made: `houses.round_house` | P S |
| 2 | Low clay dome | 5 | noo ren cfm red arm | made: `houses.dome` | P M |
| 3 | House front dug into a bank or a terrace | 6 | arx aro jox mar khi gaw | made: `houses.front` | P |
| 4 | Heaped mound or terrace with its edge | 8 | arx aro ren sto sur rcw cro bla | made: `earth.terrace` | P S |
| 5 | Thick wall, straight or curved, of any number of floors | 6 | gaw khi aro ino dau jox | made: `earth.long_wall` | W |
| 6 | Fin or buttress | 4 | gaw khi mar dau | made: `earth.fin` | W |
| 7 | Stair cut in clay | 7 | arx mar gaw jox sto bla del | made: `earth.stair` | P W S |
| 8 | Stair that winds round a tower or down a shaft | 5 | bad jox del bla khi | made: `earth.stair` on a round path | P |
| 9 | Ramp | 4 | arx ten rcw aro | made: `earth.ramp` | P M |
| 10 | Pot kiln, one family's | 5 | arx bad jox noo aro | made: `fire_clay.kiln` | P |
| 11 | Kiln one can walk into, chamber on chamber | 4 | mar arx aro khi | made: `fire_clay.climbing_kiln`, room `rooms.chamber` | P |
| 12 | Fire-mouth | 5 | mar smo aro khi ino | made: `fire_clay.mouth` | P |
| 13 | Chimney or smoke hole | 8 | arx aro ino smo ten mar bla bad | made: `fire_clay.chimney` | P W S |
| 14 | Hollow tower or neck | 5 | bad bla ino del arm | made: `houses.tower` | P |
| 15 | Clay causeway | 4 | ren jox sur jul | made: `earth.causeway` | M |
| 16 | Arch, and a bridge on arches | 3 | ino noo jox | made: `earth.bridge` | W |
| 17 | Gallery dug in clay | 9 | mar cfm smo khi arm bad del vic red | made: `rooms.gallery` | P M |
| 18 | Round room under the ground | 7 | tei bad arm yal rcw red cfm | made: `rooms.chamber` | P M |
| 19 | Props and logs in a gallery | 3 | mar vic del | made: `rooms.props` | P |
| 20 | Flooded floor with a dry ledge | 7 | cfm red arm del bad vic jox | made: `rooms.gallery(water=)` | M |
| 21 | Egg pit against a warm wall | 2 | arx aro | made: `rooms.egg_pit` | P |
| 22 | Bread oven | 5 | arx bad jox gaw dau | made: `fire_clay.oven` | P W |
| 23 | Hearth with a hood, for a pot | 14 | every home | made: `fire_clay.hearth`; the pot is held | P W S M |
| 24 | Sleeping shelf or niche | 8 | khi gaw jox arm bad aro red mar | made: `rooms.bed_niche` | P W M S |
| 25 | Wall niche and shelf | 16 | every clay room | made: `rooms.niche` | P W S M |
| 26 | Clay bench and counter | 7 | arx ino jox mar gaw aro sto | made: `rooms.bench` | P W S |
| 27 | Painted band of slip, by family | 7 | arx aro bad ino ren mar sto | made: the sheet `RcBand`, twelve patterns | P W S |
| 28 | Glazed clay | 4 | arm ino khi aro | made: the glaze looks of `stock.py` | W |
| 29 | Pool with a thin clay wall, dye in it | 3 | bad arx aro | made: `yard.pool` | P |
| 30 | Drying rack with long wet cloth | 4 | arx bad mar arm | made: `yard.drying_rack`; cloth from `wares.cloth` | P |
| 31 | Rack or shelf of drying pots | 5 | arm mar aro khi arx | made: `yard.pot_rack` | P |
| 32 | Window and balcony | 5 | ino khi gaw aro sto | made: `houses.window`, `yard.balcony` | W P |
| 33 | Covered street | 3 | gaw ino jul | made: `rooms.gallery(street=)` | W |
| 34 | Broken edge that shows its coats | 6 | cfm jox dau arm khi ino | made: `earth.Broken`, a setting of every piece | M W |
| 35 | Heap or beach of shards | 3 | aro mar jox | made: `yard.shards` | P |
| 36 | Wide wet mud mouth | 2 | red cfm | made: `houses.mud_mouth` | M |
| 37 | Wall marked by fingers or spades | 2 | red cfm | made: the sheet `RcMud` | M |
| 38 | Clay figure or totem | 3 | cfm jox red | made: `yard.totem` | M |
| 39 | Door leaf for a round-topped opening | 20 | all with a room | made: `doors.leaf`, plank or reed | P W S M |
| 40 | Square dressed stone: hall, tower, footing | 4 | sto ten jul cro | made: `border.stone_block`; its stone is Thorn's recipe | S |
| 41 | Timber bridge at a height | 3 | sto noo khi | made: `border.span`, of library boards and rope | S |
| 42 | White elven arch | 2 | sto jox | the Ayleid lane's; `border.white_arch` holds its place | S |
| 43 | Store on posts | 3 | arx sto sur | made: `yard.granary` | P |
| 44 | Line of the last flood on a wall | 5 | gaw sur del mar ren | a setting: `stock.weather(flood=)` | W M |
| 45 | Landing | 12 | every place by water | library: `works.jetty` | W |
| 46 | Awning, basket, jar, lantern, sacks | 14 | every market | library: `lite/wares.py`; loose things held | P W S |
| 47 | Wall of mud brick, broken through | 2 | mar dau | made: `rooms.stopping` | P |
| 48 | Grate in a floor over a flue | 2 | smo mar | not made: two bars across a `rooms.gallery` | |
| 49 | Reed screen and fence | 6 | jul rcw tur sur noo red | library: `cover.reed_wall`, `works.screen` | M |
| 50 | Roots that break out of clay | 3 | arx tur aro | the root lane's; `yard.root` holds its place | P |

Fifty parts, 49 of them shown: **98 in 100**. Clay cliffs, slumps and banks are the rock kit's (`rocks-red-clay`), in the game already.

**Left for the place**, asked for once: the clay ship and boats (Khiar), the glass trench, spears and jaws (Noota Nara), the eggshells (Yalugo), the drumhead of hide (Redclay Watch), the netch domes (Crooked Causeway), the headframe (Vicrium), the great face (Clay-Face Mere, from `houses.dome` and `earth.Broken`), the carved door heads (Daubed Hall), the diving jar and the blue ware (Arorha), the painted crowd (Tenmal), the turtle (Turtle Gate).

## 2. The rooms

| Room | Who | Where | Made by |
|---|---|---|---|
| Home of one round room | a potter's or dyer's family, three to five | every village | `rooms.home`, 5.5, 7 or 9 m across |
| Shop in a home | potion-seller, dyer, brewer, armourer | arx ino mar jox gaw aro sto bad | the same with `rooms.bench` as a counter |
| Guest room | strangers | ren arm bad gaw mar ten | `rooms.home`, or `rooms.long_room` in a wall |
| Kiln chamber | the stokers, at work | mar arx aro khi | `rooms.chamber` in a row up a slope |
| Diggings, flues, fire-tunnels | diggers once; now worms, robbers | mar khi smo vic bad cfm | `rooms.gallery` and `rooms.chamber` |
| Egg pit and root pool | the tree-minder | arx aro | `rooms.egg_pit` |
| Buried street | nobody | gaw, and Inoja's under-floor | `rooms.gallery(street=)` |
| Burrow | a Paatru family | red cfm | `rooms.chamber` in a line, each lower and wetter |
| Square stone hall | Dunmer of the border | sto ten jul | `border.hall` |

## 3. The pieces, and how they join

**The rule.** Everything is one operator: a body of clay to which parts are added and from which openings are cut, then skinned once. So a joint is never seen, and any part may meet any other at any turn. What must still agree:

- Floors stand 2.8 m apart; a house of one floor has its eave at 2.6.
- A door is 1.5 wide and 2.3 high to its crown, in a wall .55 to 1.1 thick; a gateway 2.6 by 3.
- A stair rises .2 and goes .32; it is 1.6 wide on a hill and 1.2 in a wall.
- Ground, terraces and causeways have a lip of .25 and fall outward by 1 in 5.
- A wall leans in by 1 in 12; its foot swells by .25.
- State is a setting: `whole`, `worn` (washed edges, the flood line) or `broken` (a bite out of it, with its coats showing).

**Six places, six outlines, from the same calls**

1. Aroxhu: `terrace` seven times, each smaller and in its own colour; `front` round each; `stair` up through all of them. A stepped cone.
2. Gaweja: one `long_wall` of five floors that steps down at one end; a `fin` at every room. A comb on the shore.
3. Inoja: `bridge` on five arches with a `chimney` at each end and windows both sides. A hump over water.
4. Marzai: `climbing_kiln` of twelve chambers up a bare hill, `front` leaning on its flanks. A caterpillar.
5. Badal: three `tower`s with cloth from two of them, a `round_house` at each foot. Three fingers.
6. Renhu: three `terrace`s with a `dome` on each, on one long `causeway` that goes under the sea. Beads on a string.
7. Armanias: eight glazed `tower`s of eight heights with no roofs. A nest of bottles.
8. Black Mouths: one `terrace` with two open `tower`s. A bull's head.

## 4. The scenes

| Scene | People | What it proves | Rooms |
|---|---|---|---|
| The potters' hill (for the owner) | Clay-Mound | the mound, the kilns, the dye works | a potter's house; the kiln from inside and the diggings under it |
| The wall by the lake (for the owner) | Clay-Mound, a second village unlike the first | one great wall, a fired bridge, a flood line | a guest room in the wall; the street buried under it |
| The mud mouth (for the owner) | Paatru | a place with nothing on the skyline | the burrow, dry to drowned |
| The foot of Stormhold (for the owner) | Stormhold and the border | square stone above, round mud below, white arches behind | a herbalist's round house; the Dunmer guard-merchant's stone hall |
