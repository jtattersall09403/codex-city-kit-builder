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
| A bust, a robed figure and a carved front moulded by pressing a grid of points stayed faceless lumps | `carved`: the solid written as one field and baked to one sheet (`lite/carving`), so a few thousand triangles carry the fine cut |
| A net of cords cost its triangles and still looked like wire | `finery.net`: a cloth of knotted twine, cut out, laid double where it has fallen |
| A rug of coloured quads showed blocks | `finery.carpet`: each knot painted in the sheet, the cloth itself only waves and frays |
| Hewn facets on old dark timber read as tiled steps near at hand | `finery.dark`: the same timbers in a planed oak sheet with the same rows |
| A lamp's light set inside it drew a hard disc of its foot on the floor | `light_at` a hand under the foot |
| A rib that stood .14 m and more out of a wall shut the whole wall to furniture | Ribs of `mason.stones` .115 m deep |
| A rope laid round a figure by its widest reach each way stood off in the air | The rope follows the hull of the slice at its height, where a ray that way leaves it |
| A float of glass tinted over stone was a green ball | `SrFloat`: the light in its foot, the seeds and the lamps on its shoulder painted once round and up |
| Footings of rounded rock in the water's skin read as floating bars | `mason.footing(cut=True)`: squared stones laid close, their top a hand over the water |
| A stair whose well ended at the wall had headroom and no landing | A steeper flight begun farther back: well over the whole flight, 0.65 m of floor at its head |
| Two models whose names differ only by a capital were one file to the game, and the older was drawn | Names that differ by more than a capital |
| A polygon turned by its first three corners vanished where those stood in a line | Turn it by the area of all its corners |
| Footings with their tops a hand over opaque water read as floating bars, three times over | `mason.sunken`: coursed walls from the bed to a hand under the water, one broken corner out of it, judged in a picture from below (`wide.py` UNDER) |
| Ribbons of a wall of slats stayed flat in a broad hall | `finery.twill`: widths of broad plaited cane between laths, on a sheet of its own (`SrTwill`) |
| A net lying over a catch or folded in a heap read as a flat veil | `finery.shroud`: the cloth takes its height from each thing under it; `finery.netpile`: folds run down from a crown over a dense dark core |
| Hoops of a cage turned as bands came closed, and were plates with the light on them | `craft.turned(cap=False)` for whatever is seen through |
| Green leaf cards for damp on brick | `mason.stain`: the wall's own colour goes dark and green from its foot up; a few low tufts besides |
| A bust's curls and folds vanished at four paces | Cut deeper than true, darkened in their hollows (`marble(deep=)`), and the bust a third larger than life |
| Two lamps of our own beside the game's hung lamps lit a cook eight times | Our lamp takes the held one's place: count what reaches each fire with `rooms.py` |
| A net shaped by a formula over what lay under it, and a heap of folded cloths, both read as wire or a veil | `lite/netting.py`: let go and settled (`thrown` over the boards and each shell, nothing past the edge; `heap`; `trove.floats` tied at eight points under a roof, or it bellies to half its width) |
| A lantern's hide from a sheet of many pieces read as painted squiggles | `SrAmber`: one round of hide, clouds and three laced seams, the lamp's own light in the sheet |
| Frames of plain brass moulding with leaves stuck on were bent bars | `SrGilt` with `finery.gilt`: the carving is in the sheet, the profile in the moulding, a leaf over each mitre |
| A rolled carpet drawn as a cylinder was a printed tube | `finery.roll`: the last turn lifted with its fringe, drawn in at its cords, pale warp ends and dark gaps in the spiral |
| Straw on cards was a yellow cloth | `trove.straw`: 250 crossed stalks, dark at the bottom, over a dark bed |
| Pitted stone with black pits was spotted like a leopard at six metres | Pits half as dark and deep in the relief: the light draws them |
| The chamfer of a bent timber drew one hair of grain across its whole width | `craft.bent(fine=True)` |
| Brick read as wallpaper: one sheet on a flat face, no joint a hand could go in | `mason.proud`: each brick cut out of the sheet along its own joint, dense by the eye and thinning away, 16 triangles a brick |
| Stone columns wore smeared bands: the sheet turns back at each quarter and 18 sides put no corner there | Sides in fours |
| A dropped net was a faint mat at two metres | `finery.netted`: one peak with folds running to a skirt, open pale meshes over two close dark folds |
| A board's rubbed edge was a smeared band: a hair of the sheet drawn over three centimetres | `joinery.plank(bevel=1.)`: the edge takes its own width of the grain |
