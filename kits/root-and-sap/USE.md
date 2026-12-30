# Using root-and-sap

Living and dead roots, trunks as thick as a house, the road inside a root, Hist sap. `import rootkit as rk` first: it finds the other two kits of the family (`canopy`, `spore-tree`), paints the sheets once (`rk.paint()`) and gives the stocks and the three states of a root, `rk.LIVE`, `rk.DEAD`, `rk.STONE`. Metres everywhere; z up.

| Piece | Call | You say |
|---|---|---|
| Trunk, standing, broken or in bough | `trunk.Trunk(r, h, seed, ...)`, then `.door`, `.window`, `.gap`, `.build()`, `.roots()`, `.wrap()` | thickness, height, flare, `top`, where nothing may bulge (`clear`) |
| The same, thrown down | `trunk.lay(mesh, at, turn, tilt)`; `trunk.porthole` for a round window | which way its head points |
| A root as a hill, an arch, a way up, legs, a cage, a plate on edge | `roots.great`, `roots.arch`, `roots.ramp`, `roots.stilts`, `roots.cage`, `roots.disc` | the line it takes, its thickness, its state, `grown=False` for a bare one |
| Roots through a wall, over a door | `roots.breach`, `roots.curtain` | where, how wide |
| The road inside a root | `road.road(line)`, `road.chamber(r, high, ways)`, `road.fallen()`, `road.mouth()` | the floor's line; a chamber's ways as angles, or (angle, height of its ledge) |
| A room in a trunk | `cell.Cell(a, floors, windows=, stair=)`, `cell.leaf()` | half its width, its storeys, which of the eight sides have a light |
| Sap | `sap.pool`, `sap.drips`, `sap.run`, `sap.glaze`, `sap.taps` | drips look for the wood over them: give the model that holds the roof |
| Furniture cut from the wood | `grown_furniture`: `shelf`, `bench`, `stump`, `bunk`, `nest` | the wall's face and the way it looks; each gives its reserve |
| What is hung and what lies about | `hang.py`: `charms`, `mobile`, `hammock`, `netbag`, `hanks`, `sheaf`, `zigzag`, `rolled`, `trap`, `hat`, `shavings`, `litter`, `creepers`, `hair`, `green` | two points, or one; colours by the name of a dye |
| A room furnished | `dress.Dress(people, seed).group(name, ...)` from `furnish.json` | the wall, the zone, who |

**How they join.** Every end of the road is one ring, 3.5 m wide and 3.05 m high, so any length follows any other. A trunk, a deck and a room are cut in eighths (45 degrees) at half widths of 2.4, 3.6 and 4.8 m, one storey 3.2 m. Climbs stay under 32 degrees. State is a tint and never a second model.

**Six outlines they make.** A root humping four times over water with lodges under it (Uxith-Tzel). A blunt root rearing from a bank (Bled Root). An arch hung with beds (Rootsling). A hollow trunk broken at the top (Snakeskin Hollow). A knot on wide-set roots with a sapling on it (Tum-Deek). A tree leaning on a hundred props (Leaning Tree).

**Who may borrow what.** Roots through stone: Orestheia, Dralas Tomb, Teku-Sul Spire (`rk.STONE`), Fort Willowmoth, Echo Deep. A chamber or a road: any cave of Murkwood. `hang.py` and `sap.py`: every place of Root-Folk, Helstrom's outlying ones too.

**Left to the place.** Hist trees (always the held model: leave a reservation), a dead hunter in gum, painted shadows of eggs, willow warriors, the clam instrument, lime-crusted dead.
The background cypresses of the show (`FarTrunk0`, `FarTrunk1`) are this kit's trunks standing for the marsh round a scene. In a real place the world's own trees stand there and these are not placed.
