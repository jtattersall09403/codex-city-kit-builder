# Drowned xanmeer: what is swum

The ruin kit under water. A room is laid with `kits/xanmeer-ruin` and `kits/xanmeer-stone`, given a height of water, and each piece that the water reaches is darkened below it, furred at the line and marked where the water stops.

## The pieces

| Piece | Use |
| --- | --- |
| `drowned.drown(mesh, z, tide)` | any piece after the water rose to z on it. `Place(name, water=0.)` in `cities/show-xanmeer/place.py` does it for every piece put into it |
| `drowned.silt(w, d, h, corner)` | a drift against a wall or in a corner, with stones in it |
| `drowned.egg_tier(L, h, rows)` | a wall of small niches, for a hatchery |
| `furnish.json` | urns on ledges, and what divers keep in a pocket of air |

## Four zones, and what they are laid from

1. **The stair down**: `flight(down=...)` into the water, `curtain` on the lip beside it.
2. **The flooded hall**: `vault` high above, ledges 3.6 m over the drowned floor, `serpent` piers on the ledges, a stair at each end. A doorway under water is a `wall` door with its sill on the lower floor.
3. **The air pocket**: a `chamber` whose floor is above the line, reached by `passage` and a flight that comes up inside it.
4. **The deep chamber**: `egg_tier` or `bier` walls, `star_table`, one `vakka` stone for light.

Light every way with something: day down a well, a glowing stone in a drowned niche, green day behind a doorway. Give a ledge out of the water every twenty metres, for whoever is not Argonian.

## Six outlines and insides

Teku-Sul (halls in a line to the great gate), Stone Claws (a shaft into a flooded hall), Drowned Tree (a stair tower down to two flooded rooms and three dry), Thtithil-Gah (`egg_tier` on four ledges round black water), Va-Seeth (emptied rooms on a shaft), The Open Hands (a hall crossed at the height of its statues' shoulders).

## Left for the place

Stone roots as thick as houses (`root-canopy`), coral, anchor chains, and rooms that stand at a slope.
