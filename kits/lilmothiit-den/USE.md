# Lilmothiit den: how to use it

Two peoples' set. The **fox-folk** dug round rooms and roofed them with turf and leaves; the **lake people** of Blackrose build on stilts over what the fox-folk left in stone. Everything is made by a call, in metres, with its solids. Five worked places: `cities/show-lilmothiit/s_*.py`.

## The pieces

| File | Gives |
| --- | --- |
| `den_form.py` | `Chamber` (round room; earth, lime, shell, mould or stone), `Run` (passage along any line, its width free at each end), `ledge` (a ramp or balcony round a wall), `limb` |
| `den_turf.py` | `Hump` (turf dome, whole, sunk or fallen), `leaves` (spiral roof) and `curl`, `Bank` (a ridge along a line, whole or split) |
| `den_fit.py` | mouths, leaves of doors, ribs and props, hearth, nests, big jars, false wall, vents, kites, paper charms, paintings, lanterns |
| `den_room.py` | what fills a round room: niches, benches, pegs, mats, stools, garlands, hung herbs, jar mouths, carved bands, the shining coast |
| `den_lake.py` | `LakeHouse` (hooped house at any length and height), decks, flights, half fronts, stone doors, skins on hoops, nets, lamp poles |
| `den_wild.py` | shell cliff, pit lip, backbone roof, back-plates, a slide that shows bones, giant bamboo, shored door |
| `den_green.py` | swards of grass and fern, sods over ground, stones, fences, lily pads |
| `den_sets.py`, `furnish.json` | 16 furnishing groups, fox-folk and lake people apart, called whole |
| `items.json` | what a player takes that nobody held: three bunches of herbs, a smoked eel, a gourd, two paper masks |

## How they join

- One rule: an opening has a **width by name** (`kit`, `one`, `two`, `way`, `broad`), the same arch in chamber, passage and dome. `c.gate(turn, "two")` returns the end that a `Run` starts from. A `Run` may take another width at its far end.
- Chambers have the sizes of `ROUND`, or any radius and height. Leave 0.55 m of earth between two.
- A `Hump`'s mouth takes `den_fit.mouth` and `den_fit.door` at `hump.face(i)`; the room's own door stands at the same width.
- `c.cut` and `c.niche` make windows, shelves, sleeping-holes and lamp holes in any wall. Call them before `build`.
- Give a stone or shell chamber level beds (`bands`); over a crown hide the turn of the picture with `den_room.hoop`.
- A lake house stands on `legs` to any bed; its floor takes a hole at any place for a stair into a chamber below.

## Six outlines

1. **A dome field**: five or six humps of four sizes round a pool, leaf roofs with curled tips, charms between posts.
2. **A hill of kites**: one great hall under a bare hill, bent poles and paper on its crown, a hollow way to one door.
3. **A shell bank**: a grey-white cliff on a beach with pit lips along its top and one pit broken open.
4. **A tavern on stilts**: a long hooped house high over a sunken stone dome, a flight of stairs, lamps far apart.
5. **A half dome**: a stone round cut through, its flat side shut with planks and hides.
6. **A row of plates**: a long grassed ridge, black horn plates in its split top, bones out of its side, bamboo at its foot.

## What a place makes itself

The one thing its record names that no other place has: Rormasu-Tzel's skull, Brushmound's brambles and sword roof, Tailhollow's willow, the prison's split bastion (the Gideon fort set). Also the lie of its passages, who lives there now, and what its painted walls tell.

## Which places could borrow what

| Place | Parts |
| --- | --- |
| Ra'tal Den, Kitsa Burrow, Coiled Mound | dome field, warren, false wall, hidden kits' room; Coiled Mound also `Bank` as a coil |
| Kite Hollow | hall, ledge, sleeping-holes, kites, school and sickroom |
| White Pits, Shalaia | shell bank, pits, jar mouths, shell skin; Shalaia with a stone door |
| Bamboo Den, Rormasu-Tzel | mould skin, shining coast, bamboo; bone roof, plates, slides |
| Brushmound, Tailhollow | chambers and runs under their own outside |
| Blackrose, Lujei, Ka-asei, Amalaja | lake house, decks, lamp poles, half domes, skins |
| Any marsh or river place | `den_green.py`, hung herbs, stone banks, hide racks, nets |

## Taking it in

`python tools/export.py pull show-lilmothiit` brings the models. Each `ref` with an `item` is a thing the player takes: make it from `items.json`. Water is in `docs/identities/lilmothiit/water.json`. Run `python cities/show-lilmothiit/build.py export` to make it all again; it turns or doubles every face whose back can be seen (`backs.py`).
