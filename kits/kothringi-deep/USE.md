# Kothringi Deep: how to use it

**Not finished**: see [the handover](../../docs/identities/kothringi/handover.md) for how far each part is.

For what the Kothringi dug: galleries, tombs, cairn halls, mines. It stands on `kits/kothringi-stone` and uses its sheets, doors, cairns, lamps and figures. Look at "The gallery and the cairn hall" and the old mine in `cities/show-kothringi/` first.

## The pieces (`ko_deep.py`)

| Function | What it gives |
|---|---|
| `arc(r, a0, a1, z0, z1)`, `line(points)` | the way a gallery follows: a bend, a spiral, a run |
| `gallery(path, w, wall, holes, ...)` | a round-vaulted run in fieldstone, with ribs, or in raw rock (`mat=ROCK, ribs=False`). `holes` are windows, doors, niches and graves, `closed` or broken open; `fallen` is a stretch of vault that came down, with its heap |
| `rockface(path, ...)` | the sides of a cut gallery as carved rock, bedded and jointed, bent to the way; lay it over `gallery(mat=ROCK)` and leave niches out with `keep` |
| `lite/rockwall.over(f, s0, s1)` | the same carved lengths on any face: a cavern, the cave behind a house. `inset` sets it back where furniture stands |
| `shaft` | a round shaft with openings and a ledge |
| `cavern(r, h, holes)` | a round hall under a rough roof, its lower wall carved rock, with an eye for day; `cavefloor` is its floor, split into slabs with `slabs=1.35`, with a pool if wanted |
| `joint(w, h)` | the broken edge where this stone meets an older wall. The older wall itself is held |
| `claywall` | a wall of clay printed with palms, whole or broken through |

## How they join

- Two lengths of one gallery read the **same path** (`Part`): then their ends meet without a slit. Joint them only where nothing is cut in either wall, or half of a window is walled up.
- Give a hole its side, its distance along the path, width and height. Lay a second gallery from that point: its mouth covers the hole's reveal.
- Every door goes through a straight end: close a run with `wall` from `ko_stone`, .5 thick, with the door in it.
- The floor of a sloping run slopes. Anything that stands on it needs a levelled slab under it.
- Ribs stand only where both walls are whole, every 3 m. A candle stub or a lamp needs its own slab let into the wall.

## Six outlines

1. **Orestheia**: a spiral of galleries round one shaft, down to a cairn hall.
2. **Ring Cairn**: a level ring with small `corbel` rooms off it.
3. **Quarry of Faces**: a tall straight run in rock, `face` in every bay.
4. **Nacydes**: low bent rock galleries on props, ending at a clay wall.
5. **Aunike Crown**: one wide `cavern` with an eye, cairns in rings round a coffin.
6. **Boatbuilders' Slip**: one broad vault with `steps` down its middle into the water.

## Left for the place

Puzzles and machines are not settled: leave a plain socket. The Ayleid pieces beside a `joint`, ore to mine, spider webs, urns and every loose thing are held.

## Who could borrow

The mine and cave runs suit any people (`gallery` with `mat=ROCK`); `cavern` suits a sea cave or a lair; `claywall` is a cheap secret door for any tribe.
