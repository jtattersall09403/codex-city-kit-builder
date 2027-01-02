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

## Working water

Use `hydraulics` with the stone and ruin folders on the import path. All dimensions are metres, rotations are right handed. A pose changes the model and its collision together. Water is a cell or a set of mutually exclusive game surfaces. Never duplicate visible water at coplanar heights.

* Set the bottom of `sluice(w,h,d)` at the sill. Closed z=0, open z=h+.08. Allow the whole height again above its frame. For a jammed door lift .035 and return. Place `grille(w,h,n)` the same way, z=0 to h+.04. For the tall shortcut in the well stair lift the 1.54 m screen by 2.42 m to clear a person. Set the fixed `guide(h=4.09)` channels at x=±.784, y=.029 from its foot. Hang the two chains at x=±.48. Bolt the wheel bearing to the fixed frame so a raised leaf passes behind it.
* The `trough` pivots around local x, through its two axle ends. Level at 0, poured towards negative y at +75 degrees. Leave a clear radius of half the diagonal of the end plus .08. Set `gutter` by its upper end below the throat of `collector`. The fixed bowl has an open centre.
* For a round tank put n copies of `cistern(r,h,n,i)` at its centre with yaw i times 360/n. A segment with gap=2.5 leaves a full-height outlet below the course. Leave enough chord width for the intended door. At r=7.8 and n=24 the inner span is 2.05. Hang a grille on the inner face and leave a dry return on the other side.
* Run `ridge` along positive y, repeating every L. Put its zero below the surface by less than rise for a line of separate humps that can be crossed on foot under water. `print_mark` lies flat along the same axis, 2 mm above the tread. It has no solid. `vessel`, `collar` and `nest` are loose forms placed by their undersides. A seat is the stone kit's bench, turned about the midpoint of its back edge (local y=0) by 180 degrees for the reverse view.
