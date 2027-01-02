# Woven reed: how to build with it

Houses of bent poles under a skin, as large as a hall and as light as a basket. Look at all of it in `cities/show-woven-floating` (five scenes, [requirements](../../docs/identities/woven-floating/requirements.md)); what floats is in [floating](../floating/USE.md).

```python
import folk, woven as W, fittings as F            # kits/woven-reed on sys.path, kits/core before it
P = folk.three_waters(fibre=..., wood=..., skin=..., ...)      # your sheets; cities/show-woven-floating/stock.py has every one to copy
hall = W.run(P, [(0, -6), (0, 6)], 6.0, 4.6, ends=('door', 'wall'), windows=((.3, 1),), hole=.44, age=.16)
room = W.run_inside(P, [(0, -6), (0, 6)], 6.0, 4.6, ends=('door', 'wall'), windows=((.3, 1),), hole=.44, age=.16)
```

**The outside and the inside take the same arguments**, so a window, a door and a smoke hole are in both by themselves. A house with doors has no hole outside: its hood stands out from the skin and the leaf closes it.

## The pieces

| Piece | Call | What you set |
| --- | --- | --- |
| Long house | `W.run`, `run_inside` | a path; a width and a height, or one a point; section `round`, `loaf`, `ogive`, `slope` (one side: a bank, a lean-to); ends `door`, `wall`, `open` |
| Round house | `W.round_`, `round_inside` | foot radius, height, profile `dome`, `hump`, `cone`, `basket`, `quill`, `lantern`; a lean; a door at each angle |
| Skin of either | `skin=` | `thatch`, `woven` (mats in two tones), `wicker` (courses of cane in relief, with a mended patch), `painted` (hides sewn and patched), `hide` (many hides, stitched), `lit` (figures, a lamp behind), `shell`, `turf`, `reed` (bundles), `plank` (a hull), `none` |
| The same skins on a surface of your own | `woven_skins.bundled`, `wicker`, `pelts`, `planks`, `band` | any `S(u, t)`; they darken at a damp foot and a smoked roof by themselves; `flood=` draws the river's line |
| What holds it | `ribs=` | `reed` (bundles), `pole`, `bone` |
| Door, window, smoke hole, tops | `W.leaf`, `mouth`, `window`, `smoke_cap`, `finial`, `vane`, `token` | one door size fits every house |
| Legs | `W.stakes` | an outline, the floor's height and the mud's |
| Built furniture | `F.hearth`, `berth`, `bench`, `low_table`, `counter`, `hung_shelf`, `round_shelf`, `old_books` and `laid_books` (past reading, part of the shelf; real ones lie beside them), `round_desk`, `hammock`, `curtain` | each gives back the tops where goods lie |
| Up a round wall | `F.ring_shelf`, `round_stair`, `ledge` | the wall’s own radius at a height. For a gallery of reed mats use `splints=True` on the ring shelf to cover their radial joints |
| What makes it somebody's | `lived.blanket`, `pelt`, `cluster` (stores along a wall), `pegs`, `line`, `swag`, `trestle`, `rolls`, `scraped`, `smoker`, `shell_heap`, `clams`, `rope_ladder`, `pearled`, `drum`, `litter` (cards of strewn straw with a few stems) | what hangs on a rail or a line is a list of words: `coil`, `bag`, `teeth`, `gourd`, `net`, `shell`; `fish`, `herb`, `leaves`, `cloth`, `bell` |
| What fills a corner or a deck | `dress.DRESS`: `Jars` (in rope), `Crate` (a net hauled over it), `Baskets`, `Sacks`, `Coils`, `Mats` (rolled on their pole), `Netting`, `Rugs` (two, fringed), `Shells` | a model each, set by a hook, so no room's shell pays for it; in a show, `r.dress(what, at, turn)`, `r.fill`, `sc.dress` |
| What a player takes where it hangs | `things.hang(m, key, at, yaw)`, `hooks`, `TAKEN`, [items.json](items.json) | fish, meat, herbs, rice in the sheaf, carved faces: small models of their own, never cast into a rack or a room |
| Floors and feet | `W.torn_mat`, `mud_foot`, `rafters`; `floor='earth'` | mats laid askew over each other, mud daubed against the wet, the poles a low roof rests on |
| Fire and wet edges | `things.cauldron` (on every `F.hearth`), `moss_on`, `valve` (a scallop) | |
| Yard | `F.rack` (`reed`, `trunk`), `net`, `creel`, `drying_mat`, `shade`, `strings`, `mast`, `float_lamp`; `fields.blades` (variable stems in a clump), `fields.sedge`, `weir`, `stook`, `sheaves`, `turf` | |
| Friezes and carved faces | `sheets/painted.py` `border`, `face`; `lived.mask` | a people whose stocks hold `painted=` |
| Paint | `paint.planes`, `panel`, `blade`, `lit_wall` | a people's colours, a pattern `sails`, `steps`, `shards` |
| Bone | `bones.rib`, `spine`, `skull`, `jaw` | |
| Ties and single withies | `fittings._tie`, `things.hug`, `things.rod`, `things.tides` | rope wound turn by turn round poles that cross; rope drawn tight round poles that lie side by side; one withy along a line; moss, shells and weed on every pile a mesh has standing in water |
| Under a round or a long roof | `W.battens` | withies course by course under the skin. Make it a model of its own in a small room |
| Under water | `bells.stopped` (a sleeve lashed shut), `bells.bell`, `bell_inside`, `sleeve`, `tether` | a foot shut or open, a sleeve whole or torn |

## How they join

- Bays are 2.4 m. Widths 2.4, 3.6, 4.8, 6.0; heights 2.6, 3.6, 4.8. Foot radii 1.6, 2.2, 3.0, 4.2. Anything between works; these leave no odd bay.
- Every door is 1.16 wide and 2.12 high. `W.door_at(r, h, kind, angle, skin=skin)` says where a round house's leaf stands outside, and `round_inside` gives it back for the room.
- Everything stands on z = 0: on a raft, on reed ground, on stakes, on another lane's plinth.
- **Age is one number**, 0 new to 1 rotten: tone, and past .7 also a slump. Do not make a second model of an old house.
- A people is `folk.Folk`: stocks, tones, colours, a top, a rib, a door. A new people is a new function there.

## Eight outlines from the same parts

| Place | How |
| --- | --- |
| Siluo, a centipede of thatch | `run` along a ring of points with `bulge=.25`, one bay a hump, `stakes` down both sides, age by the ring |
| Amalaja, a trap as long as a street | `run`, open ends, widths 3 to 14 and heights to match, skin `woven`, twice, one inside the other |
| Thatched Reach, a roof over a river | `run`, both ends `open`, a height at each end, on `stakes` from bank to bank |
| Surkina, a flood tower | `round_` cone 4.2 by 11, `round_stair(inside=False)`, two `ring_shelf` inside |
| Creel Ford, an upturned basket | `round_` basket, skin `woven`, on `stakes`, `weir` for the two arms |
| Xal-Jum, a woven tower round a Hist | `round_` quill, skin `woven`, `cut=.84` so that it is open to the sky, the root lane's ribs |
| Tei-Kur, one folded mat | `run` in short lengths at a sharp angle each to the next, section `ogive`, skin `painted` |
| Fort Gysilla, a mountain of thatch | three `round_` cones one over another at ages .2, .6 and .9, `round_stair` between the coats |

## Wear

`cities/show-woven-floating/place.py` lays `lite.weather` over every model and room when they are whole: damp at the foot, rain and moss outside, soot over each fire, trodden dirt within. Do the same: without it all of this looks new. Floors and walls have a row of points every half metre so that it shows.

## Furnishing

`furnish.json` holds, for each people and kind of room, what always stands there and what may; `sets.room('tumnatu', 'home', 'any name')` draws one. The same name gives the same room. Poses come from the room's free floor: `place.Room.stand` in the show finds it before it puts anything down.

## Left for a place to make

The centipede's head, the straw man's hat and coat, the wall of cable, the shell hill, the loom with a wall growing from it, and anything else [requirements](../../docs/identities/woven-floating/requirements.md) lists as left for the place. A Hist is always the held tree.
