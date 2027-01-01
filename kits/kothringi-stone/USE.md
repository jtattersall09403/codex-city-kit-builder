# Kothringi stone: how to use it

**Not finished**: see [the handover](../../docs/identities/kothringi/handover.md) for how far each part is.

For anything the Kothringi built above ground, and for the Chime-Keepers who live in it now. Look at the five scenes of `cities/show-kothringi/` in the explorer first. Every function gives a `Mesh` in metres with its collision and its foot at z 0; add one mesh to another with `m.add(part, (x, y, z), turn)`.

## The pieces

| File | What it gives |
|---|---|
| `ko_stone.py` | `drum` round wall in any size, with doors, windows, a broken head, a waterline, glass; `wall` the same made straight; `dome` reed roof, whole, `gone` in part or to its poles; `corbel` dry-stone dome; `shaft`, `tower`, `fallen_tower`, `chimney`, `column`, `pillar` (leaning, a stair up it), `blade`; `terrace`, `steps`, `way`, `disc` (floors), `bench`, `string` (a dressed course); `menhir`, `boulder`, `altar`, `cairn`, `kiln`, `pit`, `leaf` (doors); `disc_cut` any carving on any face; `beads` (a drawn spiral), `bead_on` (glass pressed into what is built), `frieze` |
| `ko_metal.py` | `wire`, `tie`, `tube`, `cluster`, `rail`, `frame`, `string` and `curtain` of beads, `deck` (hung street or bridge), `bell`, `lamp`, `gate`, `belltree` (small bells on cords), `targe` (a bronze shield fixed to a wall), `hawser` (rope of fibre for the hung street) |
| `ko_carve.py` | `figure` in seven poses, free or half in the rock; `face`, `face_stone`; `effigy` |
| `ko_gear.py` | `hearth`, `forge`, `moulds`, `bunk`, `bier`, `rack`, `shelf`, `curved_shelf`, `workbench`, `stall`, `prop`, `hoist` |
| `ko_dress.py` | `herbs` (a bar; the bunches are `herb`, items to pick), `pegs` with coils of rope, `drape`, `washing`, `shutter`, `lattice`, `day` (light behind a window), `basket_house`, `wax`, `claylamp`, `web`, `sheaf` (canes tied and stood in a corner), `woodpile`, `mossy`, `hanging_cloth`, `hanks`, `net`, `creel`, `straw`, `litter`, `sprout`, `bracket_lamp` |
| `ko_green.py` | `climb` and `spill` creepers on a wall, `over` roots of a tree above, `hanging` roots under a roof |
| `ko_furnish.py`, `furnish.json` | `dress(kind, people, seed)`: what stands in a home, shop, inn, barracks, tomb, mine or cellar of either people |
| `ko_paint.py` | the sheets; run it once into the place's `draft/maps` |

## How they join

- One radius joins a round house: `drum(r, h)`, then `dome(r, h, rise)` or `corbel(r, h, rise)` on its head, `disc(m, r)` for its floor. The roof's foot covers the wall's head by itself.
- Openings are rows: `dict(a=degrees, w=, h=, z=)` in a drum, `dict(x=, w=, h=, z=)` in a wall. The ring of dressed stones comes with them. A leaf 5 cm narrower than its opening hangs in it.
- `terrace(r, h, a0, a1)` and `steps` share their rise: a flight of n steps climbs a terrace of n × rise.
- `deck` takes its length and its sag; its ends lie on a terrace or on a ring of brackets on a `pillar`.
- Two people, one stone: for the Kothringi leave `moss` at .3 or more, roofs `gone`, metal green, no cloth. For the Chime-Keepers `moss` under .15, whole roofs, `drape`, `washing`, lamps lit.
- Copper bands, string courses and carvings lie on the wall as built. Set anything of your own on it with `flatten`, or it floats before the hollows.

## Six outlines

1. **Orestheia**: terraces curling round a hill, thin towers with arms, a great dome broken at its crown.
2. **Toklea**: low reed domes round a pool, two leaning pillars, a street hung between them.
3. **Eurydike**: pairs of `blade` that meet overhead in a long nave.
4. **Nacydes**: a cliff with a slanting slot, house fronts of `wall` one above another in it.
5. **Kyrenos**: a ring of `column` with wire from eye to eye and `cluster` chimes over a wide drum floor.
6. **Four Smokes**: four free `chimney` of different heights over one low drum.

More: Aunike Crown is a ring of `menhir` over a `corbel`; Creel Ford is one drowned `drum` with its roof gone.

## Left for the place

The planted copper gutter (Myroleon), the cone of glazed shards (Shard Hills), the stair of harpoons (Tydeos), the silver-blue horn (Orestheia). Every Hist, every loose thing and all other furniture is held: never model them. A door of chimes, a frame of chimes and an empty socket are left plain where a puzzle may go.

## Who could borrow

Any Black Marsh place with metal rope (`ko_metal.wire`, `tie`), hung decks (`deck`), fieldstone terraces, or roots and creepers on stone (`ko_green`). `ko_carve` gives a figure or a face for any people: change its head and its sheet.

## The stone

`skin(..., FIELD, near=...)`, `drum`, `wall`, `corbel` and `disc` lay it; `lite/fieldwall.py` makes it. Every stone within a player's reach is a body: nothing flat with a joint painted on it.

| Where | `near` | What it is |
|---|---|---|
| a room's wall, a front beside a street | `True` | stones of .37 m, 11 corners, joints of 22 mm |
| a narrow bent way | `"far"` | stones of .36 m, calmer: a tight bend shows their sides |
| a vault over it | `"over"` | .44 m |
| an outer wall, a tower | `"afar"` | .80 m, 7 corners |
| one of many in a wide view | `False` | the painted sheet with single stones standing out |
| a floor walked on | `disc(..., near="body")` | flags of .62 m sunk level in earth, moss and grit between |

The lessons: stones unlike in size (`unlike=.4`), corners barely worn, joints narrow. Wide joints and round corners read as cobbles set in mud.
