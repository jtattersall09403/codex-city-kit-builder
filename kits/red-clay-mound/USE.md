# Red clay: how to build with this kit

Everything of clay is one operator. You make a body, add parts to it, cut openings from it, and it is skinned once, so no joint is ever seen and any part meets any other at any turn. Look at `cities/show-red-clay`: four scenes and eight rooms made only of these calls.

```python
s = earth.Site('Hill', seed=1)                                   # one mass outside; rooms.Room('Home', 21) is the same thing hollowed out
earth.terrace(s, (0, 0), 13, 0, 2.); earth.stair(s, *earth.climb((0, 0), 13, 2., a0=-1.4, way=-1))
houses.round_house(s, (-7, -6), 3.9, 2., door=-1., windows=(-2., 0.), band='steps', shag=1.)
pieces = s.finish(24000)                                         # models no wider than 18 m, weathered and shaded, with their solids
```

## The pieces

| For | Call | What you set |
| --- | --- | --- |
| The ground | `earth.terrace`, `ramp`, `causeway`, `stair` with `climb`, `bridge(level=)`, `apron` | radius and heights, its own clay, a painted band, a rolled edge (`lip`) and ribbed flank (`ribs`), a line of points for a way; `logs` along a stair or under a causeway. `apron` is the trodden floor of a yard over the game's land, with troughs on its ways and wet hollows |
| A great wall | `earth.long_wall`, `fin` | any line, any number of floors, where it steps down, fins, ledges at each floor, `yard.log_ends` |
| A house | `houses.round_house`, `dome`, `front`, `tower`, `mud_mouth(eye=)` | radius, height, door, windows, band, how deep and ragged the reed hangs (`shag`, `over`) |
| Openings | `houses.opening`, `window(tall=)`, `leaf` | plank or reed door; a round window, or a tall one with a blind; `houses.rim` is the fat coil round any opening you cut yourself |
| Fire | `kilns.kiln`, `climbing_kiln`, `oven`, `hearth(pot=)`, `chimney`, `mouth`, `arch_of_bricks`; `living.embers`, `kettle`, `spit` | size, lit, cold or `'embers'` |
| Work | `yard.pool`, `drying_rack`, `pot_rack`, `kiln_shelf`, `granary`, `shards`, `balcony`, `rail`, `pegs`, `bedding`, `shutter`, `lath`, `sunk_jar`, `totem`, `root`, `hurdle`, `herb_rack`, `eel_rack`, `net_rack`, `laced` (a hide in its frame), `sherds` | colour, length, how full, seed |
| A room | `rooms.chamber`, `gallery`, `home`, `way_out` | any radius, height, line and slope |
| In its wall | `rooms.bed`, `niche`, `bench`, `window`, `tall_window`, `smoke_hole`, `egg_pit`, `wheel`, `apart` for a thing with a finer skin of its own, `dry_pole` with `bunch` and `yard.skein` | an angle, a height |
| What makes it lived in | `living.lay_mat`, `rug`, `hanging`, `screen`, `cushion`, `folded`, `throw`, `basket`, `bucket`, `plaster_board`, `firewood`, `litter`, `stock` (fills a niche), `stand`; `rooms.herb_rail`, `tool_shelf` | size, colours, what is in it, seed. They go in `s.fit`, a model of their own beside the shell |
| Its roof | `rooms.thatch_inside`, `roof_light`, `props`, `ribs` | reed on poles, a mine's props, bent reed under mud |
| A street underground | `rooms.street_front`, `silt`, `stopping` | two earths, doors, windows, beam ends, drifts |
| Old Dunmer stone | `border.stone_block`, `stone_stair`, `stone_door`, `span`; inside `hall`, `pier`, `hood_hearth`, `shrine`, `silk_lantern` | sizes, horns, colours of silk |
| Paint and stains | `b.band`, `b.rule`, `b.mark`, `s.flooded`, `s.tint` | eight friezes; a second earth, cut along any edge; hands, dye, moss and dried mud laid on the skin itself; flood lines |
| State | `earth.broken`, `earth.glaze`, the climate, `s.age` (`age.py`) | a bite with its coats showing; fired and glazed; damp, moss, dust; how far damp climbs, soot, stains, wear |

## How they join

Floors 2.8 apart, a door 1.5 by 2.3 in a wall .55 to 1.1 thick, a stair .2 up and .32 along, a wall that leans in 1 in 12. Give two shapes a fillet (`k`) of .25 to .5 where people heaped one on the other, and none where stone meets stone. **Stone and mud never share a wall:** end the stone on its own plinth, and heap the clay before it.

A window outside and the window inside are two calls: give both the same place and height.

A front inside a wider way needs its own chart, `clay.Along([...], reach, first=True)`, its line half a metre behind the face. On the face, the sheet turns over at every bump and the paint swirls.

## Six outlines

| Place | From | Reads as |
| --- | --- | --- |
| Aroxhu | seven terraces, each smaller and in its own clay (`stock.CLAYS`), a front all round each | a stepped cone |
| Gaweja | one long wall of five floors, a fin at each room | a comb on the shore |
| Inoja | a bridge on five arches, windows both sides, a chimney at each end | a hump over water |
| Marzai | a climbing kiln of twelve humps, fronts leaning on its flanks | a caterpillar |
| Badal | three towers with cloth, a round house at each foot | three fingers |
| Armanias | eight glazed towers of eight heights, no roofs | a nest of bottles |

## What a player takes

Small pots, bowls and hung bunches are never cast into a shelf or a pole. `takes.lay` and `takes.pot` say where each stands, `takes.stand` brings a shelf's own along with it, and the record writes a row for each with its `item` from `items.json`. Everything else loose is a held thing in a `goods` row.

## Whose it is

`stock.PEOPLES` and `furnish.json` say what tells the three peoples apart. Clay-Mound: red, white slip, painted bands, deep reed, kiln light. Paatru: brown on brown, nothing over a man's height, no light outside, no metal. The northern border: ochre mud below, dark square stone above, silk lanterns. `furnish.json` has 29 groups for 12 kinds of room: take the ones a room must have, some of the rest, and give the rows to `freewall.fill`, which finds the free wall. Change `furnishing.py`, never the file it writes.

## Who else could borrow

- Any people of the marsh with a pot to fire: the kilns, the oven, the shards, the pot racks.
- Delta Ferry, Tei-Kur, Redclay Watch, Surkina: `rooms.gallery`, `chamber` and `earth.terrace` in `RcMud`.
- Thorn's country and Tenmal: `border.hall`, `pier`, `hood_hearth`, `shrine`, `silk_lantern`.
- A root town: `rooms.bunch`, `yard.skein` and `rooms.thatch_inside`.

## What a place makes for itself

The clay ship (Khiar), the glass trench (Noota Nara), the eggshells (Yalugo), the hide drum (Redclay Watch), the netch domes (Crooked Causeway), the headframe (Vicrium), the great face (Clay-Face Mere: start from `houses.dome`, `yard.totem` and `earth.broken`), the carved door heads (Daubed Hall), the painted crowd (Tenmal). Falling water is the game's own: at Stormhold it goes between the shelves, down the cliff before the white arch. A Hist, its pool, and every loose thing are the game's own too.
