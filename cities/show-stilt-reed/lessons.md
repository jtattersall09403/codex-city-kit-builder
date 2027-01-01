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
| Boards painted black with crossed cracks read as reptile scale | `strand.char`: long splits along the grain first, short cracks between them, brown wood where the coal fell off |
| One pane behind a blind showed orange by day | A sheet of its own for the hour outside (`SrDay`); the lit pane stays for windows with a fire behind them |
| New models did not come, and the old ones were drawn again | `place.py` writes nothing while `tools/solved.py check` finds a fault: run that first |
| Rafters set closer together moved every hung lamp to the next one, and a seventh light reached a fire | What hangs is tied to the nearest pole: after a change of a roof's frame run `rooms.py` for every house that has it |
| A tie laid flat on two crossed poles read as a clip | `craft.wrap` both ways over the crossing (`house.cross`), fewest turns where nobody comes near |
| A raft of small cards for reed at a yard's foot filled the heaviest squares | A tussock with a few stalks, and the game's reed rooted in it |
| Shelves held as one piece with its goods could be neither emptied nor filled | `riverside.store` empty, goods rows at `store_levels` |
| A held mat set at the water's own height showed only its flower | What floats lies 0.045 m over the water line |
| A model over 6,000 triangles, or a sheet whose painter is not listed in `solved.json`, stopped the whole export with no word, and the old pictures were shown | Count the triangles and run the solved check before every round |
| Hides stretched over a bumpy inside read as lumps of fat | Stretch them over the smoothed form, edges shared, and let `drape.seam` pull folds to each tie |
| A cloth laid on a closed tube was drawn from its back | Close the cloth itself into a tube |
| Teeth sunk in the jaw looked blunt, and a collar round each read as a block | Swell the jaw itself round the root and darken it there |
| Noise stretched along one way made bone look like fur, in the tint as much as in the sheet | Noise as wide as it is long for broad bone, grain only on shafts |
| Skins laid with the mean spacing of their points drew the picture out where the points were far apart | `beasts.skin(even=True)`: lengths measured on the blurred form |
| A tint on a glowing sheet did nothing | Put the dark in the sheet, or a piece in front of it |
| A rolled mat drawn as a spiral showed its backs | A solid end with the groove in colour |
| A mat as a picture on a board read as printed | `bone.rushmat`: strands woven as shape, ends left ragged |
| Supper on a table of separate boards was offered one narrow board | `d.lay` a top reserved over the boards, at the boards' highest point |
