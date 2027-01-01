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
| A model over 6,000 triangles, or a sheet whose painter is not listed in `solved.json`, stopped the whole export with no word, and the old pictures were shown | Count the triangles and run the solved check before every round |
| Hides stretched over a bumpy inside read as lumps of fat | Stretch them over the smoothed form, edges shared, and let `drape.seam` pull folds to each tie |
| A cloth laid on a closed tube was drawn from its back | Close the cloth itself into a tube |
| Teeth sunk in the jaw looked blunt, and a collar round each read as a block | Swell the jaw itself round the root and darken it there |
| A tint on a glowing sheet did nothing | Put the dark in the sheet, or a piece in front of it |
| A rolled mat drawn as a spiral showed its backs | A solid end with the groove in colour |
| A mat as a picture on a board read as printed | `bone.rushmat`: strands woven as shape, ends left ragged |
| Supper on a table of separate boards was offered one narrow board | `d.lay` a top reserved over the boards, at the boards' highest point |
| One lining of straw from below, however well painted, read as a flat print from the floor | `cover.locks`: ragged tufts row on row over a shaded bed; what says straw is a torn edge against the next lock's shadow |
| Locks laid straight under a round roof ran into it, and the bed showed through in patches like a jigsaw | Each lock follows the roof: its middle and its tips are measured on the surface |
| A chart of ink strips modelled on a hide was a few lines from a pace away | Paint it (`sheets/chart.py`): a coast is where a noise goes through a level, so it has bays at every size |
| The sheet's fine weave drawn twice its size on a wall was a grid of squares | A band of its own, splints a hand long (`house.wicker`), painted in the unused foot of a sheet the room has anyway |
| A band painted at the foot of a sheet drew what stands at its head | v counts from the foot: what is measured from the top is 1 less it |
| A binding with one ridge a turn is a saw against the light when it stands near | `craft.coils` near the eye, `craft.bind` farther off |
| Hung fish from one cell were copies | Cells by kind, and each fish its own length, tone and girth (`hang.CATCH`) |
| A ledge 1.7 m under a floor could be seen and not walked | `water.pool(lay=)`: 1.85 m from the ledge to the joists; a ladder wherever one can swim |
| Small black squares in a wattle, triangular holes in a cloth | The two faces were cut on opposite diagonals and passed through each other: `cover.withy(true=)`, and a cloth of one face on a two-sided sheet |
| Square dark patches of a finer weave on a plaited wall | Both faces lay in one plane and showed through each other: the back stands a splint's thickness behind (`house.wicker`, `house.plait`) |
| A wall's stains ended in straight edges at each sewn piece | The picture runs on from piece to piece, only the tone changes |
| Thatch from below was short tufts with pale torn patches | Long straws combed down the fall in courses (`cover.combed`), the coat behind them set well back and darker: where it pokes through is the pale patch |
| Roof ties read as tabs | `craft.crossing`, square to both its poles; fewer turns high up, or a big roof goes over its limit |
| A trunk's binding was a stack of discs | One wound rope (`house.lash`) |
| Weed at a pile's foot was a cone standing off the wood | The pile's real radius is read by ray (`riverside.girth`) and the growth is a skin of 1 to 3 cm on it (`growth(pile=)`) |
| Fish pens of one panel repeated | Stakes, and withies of a hand-laid length over and under them (`water.wattled`); inside a house `house.ribs` |
| Moss strands drew black | The triangles were wound against their normals: check winding before colour |
| A stove pipe shone like copper | A matt sheet darkened to soot, not the metal one |
| A bed's foot posts grew through its blanket | `lodge.blanket(posts=)`: the foot of it hangs between them, cut no wider than the post or the held bed's own sheet shows |
| Thatch from below read as twigs on a black board | The sheet lays its stems in packed layers, nearly parallel, the lowest already closed (`strand.Strand(packed=)`), and each course runs from lath to lath with its feet tucked behind the lower one (`cover.combed(bays=True)`): shade only under a lath |
| A two-sided piece over the room was near black | It was wound away from the room with its normal toward it, so it was lit from behind: wind it to face the room, then give it the roof's normal |
| Shells on a pile seen only at its edges | They were sunk in the moss: a shell stands on the skin at its own height (`tideline.pile`), in clusters spread round the whole pile |
| Mud had a hard rim on the boards | Closed but at its edge, and there it dries pale toward the boards' own tone: a dark film draws an outline |
| A net across a room thinned out to specks | Its twine is made (`netting.cords` on the knots `netting.slung` returns), the sheet kept for nets close by or heaped |
| A round wrote no models and said so only in its log | A new painter is listed in kits/core/solved.json before the sheet is used |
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
| Brick read as wallpaper: one sheet on a flat face, no joint a hand could go in | `mason.proud`: each brick cut out of the sheet along its own joint, dense by the eye and thinning away, 16 triangles a brick |
| Stone columns wore smeared bands: the sheet turns back at each quarter and 18 sides put no corner there | Sides in fours |
| A dropped net was a faint mat at two metres | `finery.netted`: one peak with folds running to a skirt, open pale meshes over two close dark folds |
| A board's rubbed edge was a smeared band: a hair of the sheet drawn over three centimetres | `joinery.plank(bevel=1.)`: the edge takes its own width of the grain |
| Three-cornered bites at the ends of boards | `joinery.plank(..., crack=True)`: a split is a thin dark wedge along the grain; `tone` wears the middle pale |
| Bricks that stand proud have smeared sides | Each side gets a uv of its own at true size; corners and faces are broken by seed, slivers left out (`mason.proud`) |
| A bust's face is mush on a sheet it shares | It gets a sheet to itself at 2048 (`carved.bake(only, sheet)`), and a mask that lays dirt in lids, nostrils, lips and folds; large pits read as camouflage, so pits stay under 3 mm |
| A dark stair whose treads do not read | `mason.stain` on the made stair: each tread pale where feet go, its nose brighter, all that stands up dark |
| Thatch seen from below was a tan board with scratches, after a sheet had been painted anew | `strand._packed`: five layers of stems from near black to pale, each stem of its own tone, one in eight across the fall. A sheet whose painter has changed is painted by name before the round (`paint.py SrWattle`): the round itself does not notice it |
| Loose straws in a shell took it over 40,000 | `house.straw(h, n, near)`: a model of its own in the same place, only where an eye comes near |
| A wall of rods with nothing that holds them | `house.ribs(stitch=)`: pairs of thin withies up through the rods, longer rods, less lean |
| Mud as a modelled sheet had an outline | `cover.mire` four times over each other, its sheet `SrMire` cut out soft, dark by vertex colour |
| Spear heads cut from flat plate | `riverside.forged`: a socket with a rim, a neck, a rib down the blade, barbs drawn out and bent (`riverside.drawn`) |
| A cloth thrown in a hammock stood up in spikes | `drape.throw` with folds no higher than .025 where what it lies on is itself curved |
| A stove of bricks was over 6,000 | `lodge.parted(make, sheets)`: one thing in two models, by its sheets |
