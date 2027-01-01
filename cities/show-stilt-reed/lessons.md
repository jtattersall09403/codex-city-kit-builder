# Lessons

| What failed at first | What works |
| --- | --- |
| A shell of bone laid cell by cell with `beasts.plate` showed every facet and a patch in each cell | `beasts.skin`: smooth normals, and the row turned back only where its width is used up |
| An inside window as one glowing pane read as a sticker | The pane a hand behind, and split reeds with two cords before it, not quite down |
| A dressing thing in the way of a held piece's front made it "nobody can stand at it" | Run the room after each thing; what hangs over a front hangs above 2.1 m |
| Goods laid on a stretch of floor stood at the height of the spot's box | The box of a floor spot is 0.02 high |
| A lower vault's brick closed over the stair that goes through it, and no check said so | Cast a ray down each stair well through the drawn shell |
| A light placed inside a post threw hard polygons | A light stands clear of every solid by 0.2 m |
| Lamps and fires close over pale clay burned it white | Coals keep their light 1.1 m up |
| A tint above 1 did nothing in the file | Vertex colours are cut to 1: lighten the sheet, darken with the tint |
| Words of a reader turned into item ids by a rule gave answers that passed the check and were false | Each answer is written by hand from the goods rows that lie in that very space |
| One reader's verdict moved by five pairs of 17 between two sittings of the same work | Score square by square with `tools/closeup.py` |
| Arch stones set by hand at even angles stood apart | `mason.arch` cuts every stone to its neighbour's joint and lays the mortar behind |
| A bust put together from balls stayed a lump at any count | `sculpt.py` lets a grid down onto one distance field, dense at the face |
| A net drawn as a flat lattice read as wire | `fittings.netting` lays its cords over a heap's own height field |
| Cut stone taken from the mottled band of its sheet read as camouflage | `mason.calm` cuts every block from the parts of the sheet with an even grain |
| A face carved in a pitted sheet had no features at a step away | `sculpt.SMOOTH`: what is seen close is cut in a sheet with no pits, its colour taken back by the tint |
| A painted band on a strip before the wall floated | `hang.frieze(wall=...)` takes the wall's own triangles: the paint keeps its cracks and is lost where the plaster is |
| A bust in a niche on a side wall was seen from behind its own frame | The eye stands at the far side of the room, so that the wall with the carving is seen from in front |
| A thrown net over a dark body read as a cushion | `fittings.netheap` lays a low heap in two nets with nothing under them: the boards are seen through |
| A dark sheet behind a hull's seams came through between them as smears, for it spans two strakes and they curve | `ship.hull(inside=True)` sets it deeper than the curve's own height |
| A small figure cut coarsely had no face and no folds | What must be cheap is turned, not carved: `sculpt.urn` |
| Thatch from below drawn with the sheet of the roof's top read as a smeared streak with a comb at each course | `cover.soffit`: a round bundle at a time over each lath, on a sheet of single stems (`strand.wattle`, `strand.shag`) |
| A fringe that hung free of the roof was seen on edge from the floor and broke into crumbs | It lies along the bundle, solid at its root, ragged at its end |
| Boards painted black with crossed cracks read as reptile scale | `weathered.burned` in three states (smoked brown, seared, coal): long splits along the grain first, cross cracks only where it burnt deepest. In a room most timber is plain dark wood, and about a quarter of the boards are burnt: the burnt sheet on every board read as camouflage |
| One pane behind a blind showed orange by day | A sheet of its own for the hour outside (`SrDay`); the lit pane stays for windows with a fire behind them |
| New models did not come, and the old ones were drawn again | `place.py` writes nothing while `tools/solved.py check` finds a fault: run that first |
| Rafters set closer together moved every hung lamp to the next one, and a seventh light reached a fire | What hangs is tied to the nearest pole: after a change of a roof's frame run `rooms.py` for every house that has it |
| A tie laid flat on two crossed poles read as a clip | `craft.wrap` both ways over the crossing (`house.cross`), fewest turns where nobody comes near |
| A raft of small cards for reed at a yard's foot filled the heaviest squares | A tussock with a few stalks, and the game's reed rooted in it |
| Shelves held as one piece with its goods could be neither emptied nor filled | `riverside.store` empty, goods rows at `store_levels` |
| A held mat set at the water's own height showed only its flower | What floats lies 0.045 m over the water line |
| A bed of coals stayed yellow-white however dark its vertex tint was set | The glow sheet does not take the tint: a sheet of its own painted at a lower heat (`SrCoals`, `embers.embers(heat=.56)`) for a fire burnt low |
| Lines of food, lamps and washing hung a hand's breadth under the roof and touched nothing | Measure from the line's ends up to what is over them, then `hang.cords` of that height, as a row beside the thing |
| Roots scattered in depth before a wall hung in the air | `shore.wallroots`: each starts inside the wall and follows `face(x)`, how far the wall stands out there |
| A stair to a roof ended in front of a parapet 0.75 m high | It goes as high as the parapet, a small deck lies over it, and steps go down behind |
| A ladder on a gallery's face had its foot over the edge and its head under the eaves | A stage on legs for the foot and a gap in the rail at both floors (`burnt.gallery(gates=)`); the last one goes up inside, where only the eave of the thatch is kept (`roof="eave"`), through a hole in the watch's floor |
| A flat cloth on four poles read as a board | `handworn.awning`: the cloth bellies between its corners, its edges draw in, creases run from each tie, patches show from below as well |
| A net slung from a regular lattice, or drawn in folds by a formula, read as a fence or a cloth | `handworn.seine` and `seineheap` over `lite/netting.py`: one swag between two masts, let go and settled |
| A net of true twine was gone from the picture thirty metres off | A sheet with twine twice as thick for its mesh (`SrSeine`, `net.fine(thick=.0092, mesh=.07)`), and the same for net bags seen across a room |
| Round piles with bark mirrored down the middle | `handworn.hewn`: each axe cut is a flat with its own piece of grain. `works.jetty(post=)` takes it |
| Mud laid with one tiled pebble sheet read as scales with a hard edge | `mire.bank` over a near-plain silt sheet: bent mapping, tint by height and wetness, one skin down under the water line |
| Rafters let into a bent roof of boards showed as stubs short of the wall | Their lower points follow the boards' own bend, and a plate proud of the wall takes their feet |
| Poles tied behind the rafters were hidden by the roof boards, and only their lashings showed | Under a boarded roof the poles run below the rafters, of a paler wood |
| Chain links of eight sides read as hexagons | `handworn.links`: straight sides, half-round ends, thin bar |
| A line of washing across the room was seen edge-on | Turned across the eye at the room's first view, each piece hung from two pegs |
| A shaft with the marsh's own water in it read as a pale plate | Peat-black water of its own just over the water line, split props afloat in it |
| A quay set on separate legs and vaults read as a deck with dark holes under it | One solid front of stone to the harbour floor, low arches cut through it, the ring set in the wall, a worn coping run along it |
| Weed made as strands at a wall's foot read as a green fringe on a clean wall | `tideline.wall` at the foot and over the feet of the arch rings; no proud stones within half a metre of the water, for they stand out of the film bare |
