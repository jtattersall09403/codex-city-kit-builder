# The stilt and reed kit

Houses on piles, bone posts and hides, drowned villas, brick quays, ship houses and burnt galleries, for the peoples of the coast and the river mouths. Everything is a function that returns a mesh in metres. Its sizes, its people and its seed are arguments, so a place combines the parts anew and copies no scene of ours.

## The rule that joins them

- Plans sit on a grid of **2.4 m**; floors are **2.4 m** apart. Walks and decks come in 2.4 lengths and meet end to end with no gap and no overlap.
- Give `who=` a people of `stock.py`: `RIVER` (Naka-Desh), `SPIKE` (Hutan-Tzel), `COAST` (Murkmire), `NAGA`, `SOUL` (Soulrest), `ARCHON`, `OUTLAW`, `BURNER`. It sets the colours, the walls and the roof.
- `worn=`, `cut=`, `broken=` and `seed=` make the worn and the broken state; no second model is needed.
- A house is written once, `house.House(who, plan, openings, …)`, and made twice: `house.outside(h)` and `house.inside(h)`. The two agree at every door and window.

## The pieces

| File | What it gives |
|---|---|
| `lake.py` | whole trees in three states, a braced floor bay, tiled hips, five shopfronts, shell rail, crane and drinking house |
| `frame.py` | piles, rails, decks, ring decks, walks, stairs, rope walks, a spiral stair, mooring posts |
| `house.py` | the house: square, round or chamfered plan; reed, plank, plaster, hide walls; flared, backed, cone, tent or flat roof; leaves, smoke caps, open shelters |
| `bone.py` | storm mast, bone post, stakes, totems, gate, ribs, backbone joints, skull house (outside and as a room), jaw, lean-to, hide wall, hide frame, spears, trophies, small skulls, bone pile, cloak, stool, logs, rush mat, dipped hands, roots through a roof, wound rope, living willow |
| `leviathan.py` | the great head's form and its own picture (`SrSkull`): change an opening or a tooth there and mesh, stain and socket all follow |
| `water.py` | weir, fish maze, traps, rack, nets, floats, chimes, the pool under a floor, a boat (`deep=` lets a laden one down and keeps her dry) |
| `gear.py` | hammock, sling bed, bunk, hearth, counter, tables, seats, rails for spears, pegs and nets, benches, lamps |
| `old.py` | the drowned villa, columns, the quay's vaulted bay, quay, water stair, lamp stone, bench, vault |
| `ship.py` | hull house, hull roof, hull wall, mast, slip, capstan |
| `burnt.py` | leaning props, gallery, woven hurdle panels, shaft casing, fire basket, fire box, chimney, a line of charred pales, headframe with its wheel and chain, peat on fire |
| `riverside.py` | what a river house works with: creels, a stone fire ring, a clay fire basin, a pulley, floats, a drying tray, harpoons, hooks, a tub, sticks, driftwood, a tussock of last year's reed, caked mud at a water hole, weed and shell on a pile, a goods shelf (`store`, with the height of each board in `store_levels`) |
| `hang.py` | what dresses a room and is fixed there: hung coils, net bags, gaffs, a tool lath, shelves, curtains, hangings, blankets, a stove with its pipe, a niche and a bust, a mosaic floor, painted hide faces, dipped hands, strung charms, a hoist, scorched clay; and the hung fish, herbs, bulbs and gourds that a player harvests |
| `weave.py` | cloth in relief with folds, hem and stripes, rolled bedding, lashings, field stones, coals and embers, split wood, knots, feathers, herbs, fish, skulls |
| `mason.py` | dressed blocks, a course of bars, an arch of wedge stones on one radius with its joint behind, brick laid one by one where the render has fallen, a torn coat of render; `rock` a stone rounded by the water with its true normals, `footing` a stump of wall in level courses that break joint, `weed` the fronds at its tide line |
| `sculpt.py` | carved heads, a bust and a standing figure from distance fields, a fluted urn: `fine=` sets the triangles, `tide=` the line where the water stood |
| `fittings.py` | riveted pipe and collar, a brick stove, an open ship's hearth with its kettle and irons, iron pots, a strapped chest, a niche, a hoist, stuffed pads, carpets flat and rolled, heaped and spread netting with corks, shells, a catch, jars, packed crates, knee braces, rope hanks, lashed cases, a furled sail |
| `handworn.py` | what is seen from a step away and has been used for years: old brick with soot and gone mortar, rusted stove iron, patched curtains, clothes on a line, a trodden hearth apron, cargo nets with their load, strings of onions, awnings, wedges and links |
| `lodge.py` | what fills a river people's house: a net in its frame, a hammock, a pilot's chart, a cooking range, rumpled blankets, cane mats, moss nests, hanks of rope |
| `finery.py` | carpets knot by knot, flat and rolled, worn velvet, figured curtains, webs, picture frames with a gilt moulding, turned scales, cages, strings of shells |
| `trove.py` | an oiled hide lamp, a striped mattress, pitted stone, dried poppies, rushes and garlic, packing cases, trays |
| `carved.py` | a Roman's bust, a robed figure without head or arms, a carved counter front: each a solid baked to one sheet |
| `pelt.py` | worked skins with their sewn seams: a spotted fur, tanned leather, leather gone dark |
| `mire.py`, `slough.py` | trodden ground: a silt landing in swells and tongues, and a wet path with prints, ruts and puddles; both lie over any height you give them |
| `shore.py` | what lies where water meets ground: lily pads, snags, rushes, the line the last flood left, roots down a wall, rungs of a slip |
| `items.json` | the kit's own six items: four hung bunches, a toy sailboat and the sheet of raw rubber |
| `room.py`, `assemble.py` | one furnished room; one outdoor scene with its doors, fires and lights |
| `sets.py`, `furnish.json` | the furnishing sets of the eight peoples |

A line or a rack with food or herbs on it keeps them apart in `mesh.hung`. `Site.put` hangs each one as a model of its own with its `item`; a place that lays the mesh another way has to do the same.

Walls of `house.House(wall=...)` also come as `matband` (a mat with dyed bands) and `charred` (split burnt timber, sheet `SrChar`, with scorched mats between the boards). A reed wall is woven withy (`cover.withy`, sheet `SrWattle`); `wet=(z, h)` greens the part of it the water reaches. An inside window has its reed blind before it, not quite down, and the hour outside under it: `House(sky='day')` or `'dusk'`, sheet `SrDay`. The roof from below is bundles on lashed laths (`cover.soffit`), or boards (`cover.sarking`). Two poles that cross are tied by `house.cross`, rope round both; a round wattle that is seen near to is `water.withies`.

`sets.lay(room, 'cook', RIVER, seed=4, hearth='hearth')` lays one group; `rooms` in `furnish.json` says which groups each kind of room takes. Run `kits/core/furnish/check.py` on the room afterwards.

## Outlines they make

The first six stand in `cities/show-stilt-reed`; the last two are combinations nobody has built.

1. A round house on one great post over a ring weir, with a long house beside it (`weir.py`).
2. Dark huts on bone posts under a hooked mast (`spike.py`).
3. A rib vault with a skull at its end (`spike.py`, the far bank).
4. A rose tower and a broad tavern on tall legs over a drowned villa (`steps.py`).
5. A long arcaded brick quay with one small house on its roof (`harbour.py`).
6. A burnt gallery two floors high beside an open headframe (`gallery.py`).
7. A line of open shelters joined by rope walks, with no house at all: `house.shelter`, `frame.ropewalk`.
8. Upturned hulls on slips in a ring round a mast: `ship.hullroof`, `ship.slip`, `ship.mast`.

## Who could borrow what

- `frame.py` and `water.py`: any place that stands in water.
- `old.py`: Imperial coast towns that have sunk. `burnt.py`: any mine or burnt town.
- `ship.py`: wreckers' and pirates' places.
- `carved.py`, `finery.py`, `trove.py`: the rooms of anyone who trades in old or costly things: Blackrose, Soulrest, Lilmoth, an estate.
- `mire.py`, `slough.py`, `shore.py`: every landing, ford and camp on wet ground, whoever lives there.
- `handworn.py`, `lodge.py`: poor and working houses of any river people; give them another people of `stock.py`.
- `bone.py`, `pelt.py`: the Naga's camps and any place that lives off great beasts.

Nets, growth at the water line, thatch from below and hung fish and herbs are in the shared library (`kits/core/lite/netting.py`, `tideline.py`, `cover.combed`, `kits/core/sheets/hung.py`).

## Left for a place to make

The parts marked "left for the place" in [requirements](../../docs/identities/stilt-reed/requirements.md), every Hist tree (the held one is used), every loose thing (held ones are chosen by id), and the puzzles, which are not settled.

## A floor over a harbour

Set out centres on the 4.8 m grid. Each `lake.bay()` has a walking plane at zero and bearers on the two edges parallel to X. Put `lake.trunk(top=street-.55, foot=bed)` at the corners in metres above water. Use `state="wormed"` for a pitted bole. A fallen one starts at the cut end and lies along +X. Leave a bay out for the turning stair. A smaller lifting well uses `opening=(west,south,east,north)` in local coordinates.

Use `lake.narrow(0)` through `lake.narrow(4)` at 4.8 m intervals. Keep the stair to the right. Use `lake.taproom()` at a mid-landing and `lake.crane_house()` with its hatch cut in the deck too. Each returns a House for both `outside` and `inside`. Turn the hatch with its house. `lake.jib()` projects along X. See `lakefront.py` for the bearings and `lakerooms.py` for the fitted rooms.
