# Imperial above ground: how to build with it

What the Empire built above the ground in the marsh, and what the marsh and its later owners have made of it: forts, watches, lights and drowned villas. Four scenes show it: `cities/show-imperial-above`. Below the ground, and for every leaning tower, go to [Imperial workings](../imperial-workings/USE.md): this kit calls it and lies on the same square of 4.2 m.

## The one rule

A wall is a mask with a thickness. You give its length, its height and what is open in it; a torn crown, a stump and a doorway are the same piece at other settings, and nothing is ever open at the back. Every size is an argument, in metres; the foot goes to 1.6 m under the ground or the water.

| File | Pieces |
| --- | --- |
| `stone.py` | `wall` with `hole`s (slit, window, casement, door, doorway, round arch of brick, gate of stone, niche); `tower`, square, whole, torn to its floors or a stump; `curtain` with its walk; `gatehouse` with passage, portcullis and a door from the wall walk; `range_` (barracks, shed, road-house); `covered`, a hipped roof in slate or round tile, whole or fallen; `leanto`, `stack`, `steps`, `rail`, `paving`, `milestone`, `shrine`; `drain`, `hoarding`, `stepped` buttress; and indoors `room`, `beams` on `brace`s, `boarded`, `fireplace`, a cushioned `seat`, `dentils`, `skirting`; for show `knotwork`, `roundel`, `hoodmould`, `seghead`; `rod`, an iron bar of any length; `corbel` under any beam or brace; `frame`, an oak frame across a room; `arcade`, blind arches for any plain wall, in or out; `passage`, a vaulted way with ribs, for depth behind any arch |
| `watch.py` | `cage` with its `cagegate`, `drumfoot` under it, `deckring` with a grate and a stair well, `ringpit` with `bench`, `pen`, `pengate` (shut, open, burst), a `parapet` round the sand, `pier`s and `roofbeams`; `roadchain`, `scaffold`; `greatring`, a mooring ring; `brazier` for a wall's head |
| `light.py` | `drum` with every stone set, whole or torn; `outerstair` round it, `roundroom` with a stair in its wall, `sealamp`, `sailhood`, `loft` of driftwood on a stump, `mole` |
| `villa.py` | `villa` in three fronts (loggia, plain, bow), rose or lime, with look-out, shutters, fallen roof or torn wall; `balcony`, `column`, `cornice`, `shutter`; `pipes`; `downstair` and `wetroom` for a house with water in its lower floor |
| `home.py` | `cot`, `bunkbed`, `seabed`, `mess` table, `gatewinch`; `washing`, `rug`, `banner`, `colours` (the Legion's boss and pikes), `panrail`, `hungnet`, `hungcage`, `shipwheel`, `pulley`, `wheel`; `shelf`, `chartboard`, `pot`; `strung`, cords of shells and floats; `boat` |
| `growth.py` | `creeper` on a wall as built, living `roots`, `tufts` on a broken head, `tide` weed |
| `looks.py` | the sheets; their colours are the settings at its head |
| `furnish.json`, `sets.py` | the furnishing set: nine groups (garrison mess and sleep, captain, keeper's kitchen and sleep, salvage, salon, betting, forge), laid by `sets.lay(space, zone, group, seed)` |

**Single stones and bricks.** `wall`, `room`, `drum` and `ringpit` lay real stones over the painted ones by themselves (`stone.faced`, `faced_round`): 40 triangles a square metre of stone, about 170 of brick. `real=False` leaves a wall painted, for what stands far off. The wall behind shows in the joints: when unseen faces are dropped, keep the sheets `iwstone`, `iwbrick` and `iwearth` whole, as the show's `build.py` does.

**Water.** Set `stone.WET[0]` to its height before you make a scene's walls: they go green and dark to a hand over it. Set it back to `None` after.

## How they join

- **Square on square.** A tower's plan is its outer size; set the next wall a hand inside its face. A curtain's face stands 1 m behind the gatehouse's. The walk on a curtain 5.2 m high meets the gatehouse's side door.
- **Round on square.** A curtain ends inside a drum: run it on to the drum's middle.
- **A villa's zero is the water.** `up` is how far its upper floor stands over it, `down` how deep its lower floor lies. The tide line is painted at that height.
- **Inside and outside agree.** A room takes the same `hole`s as its building, counted from the left of somebody who looks at that wall from inside.

## Eight outlines from the same pieces

- **Wrackmoth:** one `gatehouse`, two low `curtain`s, a square yard of water.
- **Fort Rustmoth:** four `tower`s on a square of `curtain`; the crust on the fourth is the place's own.
- **Southwatch Keep:** three `tower`s of falling height, touching, up a bluff.
- **Fort Shellmoth:** a `range_` on three `arch` holes over water, one `tower` at its end.
- **Fort Silvermoth:** five `tower`s as stumps of one height, a gate, a chain; the reed above is stilt-reed's, or `loft`.
- **Aphon Signal Tower:** one drum of 2.6 m radius and 20 m high with `outerstair` round it, `rope=False`.
- **Bramman's Watch:** one `villa` in lime with a loggia, over a drum in the water.
- **Blackrose Prison:** eight drums round one of twice their height, `curtain`s between.

## Who else could borrow what

Gideon's region: villas on dry ground (`down=0`), ranges, roofs, hearths. Soulrest and Stormhold: gatehouse, towers, villas. The stilt towns: `wetroom`, `downstair`, walks. Pirates and smugglers: `loft`, `sailhood`, `mole`. Anybody with beasts: `pen`, `pengate`, `cage` at any radius.

| Part | Anybody who has | Its case comes from |
| --- | --- | --- |
| `stone.faced`, `faced_round` | a painted wall of stone or brick, flat or round, that a player stands beside | the wall's own face; `high`, `long`, `brick` |
| `stone.arcade` | a long plain wall: quays, granaries, halls, cellars | `long`, `bays`, `spring`, `rise`, `deep` |
| `stone.passage` | a thick wall to go through: keeps, crypts, gates, mines with worked stone | `long`, `w`, `spring`, `ribs`, `end` |
| `stone.corbel`, `frame`, `brace` | a beamed ceiling on walls of stone | the size of the beam and the room |
| `light.outerstair` | any round tower, whole or torn: lights, windmills, silos | radius, height, `turn`, `taper` |
| `watch.greatring`, `brazier` | harbours, rings, wall walks | radius |
| `home.rug`, `hungnet`, `strung` | any home; nets and cords where people fish | size, colours, stripes, `seed` |

## Taking it in

- Rows of `refs.jsonl` whose `section` begins with `show:` are likenesses of the game's own trees, for the pictures. Leave them out and stand held trees at `draft/trees.json`.
- Water is only said, never modelled: `docs/identities/imperial-above/water.json`.
- The cage is open to the air: its sleeping floor is outdoors, and only the pit under it is a room.
- What each place must make for itself is in `docs/identities/imperial-above/requirements.md`, under "Left for the place".
