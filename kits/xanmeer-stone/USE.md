# Xanmeer stone: towns that are lived in

For places where the Stone-Sleepers keep house. Pale or black squared stone, red clay in the joints, bands painted red and jade, flat roofs that are streets. `kits/xanmeer-ruin` and `kits/drowned-xanmeer` stand on the same grid and call the same stones: a piece of any of the three meets a piece of the others.

## How it joins

- **The grid is 1.83 m** (`U`, 128 game units), Tsonac's own. A tier is any height; 1.22, 2.44 and 3.66 m are the ones that match a stair of 0.20 m risers. One storey is 3.66 m, so `house(h=storey(crown))` has its roof at the next street.
- **A tier lies along the line of its top edge**, and its foot stands out by 0.13 of its height. Runs end square on the grid; `corner='out'` and `'in'` turn them.
- **A flight is placed by its foot**, on the same line as the tier it climbs. `down` runs it on under water.
- A room is `inside.chamber(...)`, or `inside.wall` pieces that each look to the right of the way they run. The door is Tsonac's: 1.24 by 2.36 m clear.
- Sizes, colours, bands and the stone itself are arguments. `xanlook.quarry('black')` gives the whole kit in black stone.

## The pieces

| File | Pieces |
| --- | --- |
| `outside.py` | tier, frieze, flight (`dish`: steps trodden hollow), newel, paving (one painted skin, for far floors), flags (flagstones laid one by one, for floors seen from close by: size, wear, joint and sheet are arguments), parapet (`gone`: how much of its coping is split or fallen), sill, kerb, house, leaf, pier, loggia, quay, mooring, crane, channel, crossing, flue, lamp, bed, wall_creeper, drape, ramp, blocks, quarry, washing, rack, weeds (tufts in the joints) |
| `inside.py` | wall (doors, niches, windows, bays; `lean` in a niche's numbers leans its jambs in; `kind='rock'` is a wall cut in the hill, its niches rounded hollows with a thick sill), ceiling, rock_roof (the underside of the hill, sooted where fires stand), chamber |
| `fittings.py` | firebowl, cold_brazier, oil_lamp, bed_ledge, bench, counter, hearth, oven, coil, shelf, basin, joists (`lines`: where each lies, when piers carry them), boarded, peg_rail, workpiece, arch, low_table, drying_line, board (a long table), stock (sacks, bales, jars, crates, casks, baskets or wood, n together), hung_tools, garments, drawn_curtain (`up`: cords to the ceiling), shutter, reed_mat (`press` under furniture), leaning, lamp_hook (plate and chain for a hanging lamp) |
| `groups.py`, `furnish.json` | the people's furnishing set: `group('xanmeer-stone', 'dried food', over='zone:A', x=.4, y=.5)` |
| `stones.py`, `xanlook.py` | the blocks, courses and mouldings all three kits are laid from, and their sheets |

`cities/show-xanmeer/street.py` is the worked example; `place.py` there has the helpers a scene needs (`put`, `chamber`, `door`, `seam` for what grows at a wall's foot, `jungle` for the forest round it).

A rock chamber returns its walls 8 cm into the flag bedding. Use `inside.rock_roof` at the wall height less 3 cm. Its outer edge lies below the wall head while the interior keeps the uneven cut of the rock.

For fixed stores, centre `fittings.shelf_stack(kind="bowls", count=4)` or `kind="cloth"` on the shelf surface. Allow 36 cm of shelf width and 38 cm of depth. Shorten the area reserved for loose goods where these stand. A `drying_rail(L)` runs along local x between joist centres at their underside. Place the bunches under that rail and check the lowest tips against the walking route.

## Six outlines

1. **Tselan**: `house` and `loggia` rows, each on the roof of the last, and `crane` on the `quay`: one broad stair with a crane against the sky.
2. **Ayiin**: four `tier` steps on every side, `channel` with a spout to each edge, `house` fronts behind the water: a black pyramid in a white cloud.
3. **Oxayo**: `kits/xanmeer-ruin`'s `drum`, seven high, with this kit's `house` doors and windows and `quay` below: a round tower on a rise.
4. **Undercut Hill**: `quarry` benches, `ramp` and `blocks` under a lid of rock: daylight under a wooded hill.
5. **A terrace farm**: `tier` at 1.22 m, `bed` along each, one `house` at the top, `channel` down the middle: a green stair with a small square head.
6. **A river market**: one long `loggia` on a `quay` with `drape` and `lamp`, and a `flight` at each end: a low black line of piers.

## Who can borrow

Soulrest takes tier, flight and black stone for the bare sides of its pyramid. Sunstone Spire and Turtle Gate take `house` and `lamp` for whoever tends them. Any wet town can take `channel`, `basin`, `crossing` and `lamp`.

## Left for the place

Undercut Hill's lid and four legs; Oxayo's pointed tie-stones and horn; Ayiin's bronze gates; Tselan's buried Velothi street; Soulrest's Palace, avenue and ministries. No water is in the kit: `channel` with a spout, `basin` and `carved.head` hold it, and each spot where it falls or runs is a row of `docs/identities/xanmeer/water.json`, which the water lane fills.
