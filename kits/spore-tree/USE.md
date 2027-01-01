# Using spore-tree

Rooms sawn in a living fungus. It takes its trunk, its rooms and its passages from root-and-sap, cut in flesh.

| Piece | Call | You say |
|---|---|---|
| Stem, in any height | `t = fungus.stem(r, h, seed)`, then `t.door`, `t.window`, `t.gap`, `t.build()` | as for any trunk |
| Cap, with gills and a torn veil | `fungus.cap(mesh, t.axis(z), R, h)` | how wide, how much it sags |
| Bracket: a step, a landing, a lamp | `fungus.shelf(mesh, at, angle, wide, deep, lit=)` | the point on the bark; its foot grows to fit, with leaves of gill under it |
| Stair of brackets | `decks.winder(t, z0, z1, kind="shelf", shelf=fungus.shelf)` | |
| Sawn room | `cell.Cell(a, floors, flesh=True)` | |
| White hall | `road.chamber(..., STRAND set to FLESH)` with `fungus.ceiling(mesh, r, high)`: see `gill_hall` in `cities/show-root-canopy/rooms.py` | the hall's own r and height |
| What stands near enough to touch | `gills.py`: `leaf`, `rank`, `funnel` (`fine=True` near the way), `cap`, `drift`, `bush` | the line of the rank and the roof over it; the point on the bark; spots as (x, y, z, radius, how many) |
| Doorway grown shut, whole or sawn | `fungus.shut(w, h, open)` | |
| Glowing caps, threads over a floor | `fungus.bed(mesh, spots)`, `fungus.threads(mesh, spots)`, `fungus.twigs(mesh, spots)` | (x, y, z, how wide the drift) |

**Six outlines they make.** Three caps of three heights on one island (Three Caps). A crowd of ragged black caps lower than the trees, with `rk` tints of the cap (Blackdrift). One cap alone on a cut stem. Brackets up the rotten heart of a tree (Cutbank Camp). A fallen stem in rounds on a shore. A white hall with no tree over it, met from a cave.

**Who may borrow what.** Beds and brackets: any wet cave, Flintvine Halls, Wasp Comb's root hollow. Brackets as steps: any great trunk.

**Light.** Caps and the hem of the gills are lit by their own sheet; the light they throw is a row of `lights` each, green-blue `[.66, .92, .84]`, reach 4 to 6 m, strength .4 to .9. Stand none inside a pillar.

**Left to the place.** The dead trader (a posed body), the wreck and its cargo.
