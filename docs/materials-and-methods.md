# Materials and methods every kit shares

Read this page before you paint a sheet, write a mesh helper or set up a render. It gives one recipe for each problem that every city has, the file that does it, and what it costs. **Use the file named here and give it your city's own settings. Do not write your own.** If yours looks better, put it here in place of the old one.

**Start at [solved materials](solved-materials.md).** It has one finished call for each surface, with its picture and cost. This page says how the painters behind them work and how to give them your city's look. A surface the library holds is called from there and never laid by hand: `python tools/solved.py check <city>` fails a kit that does.

**No kit is made for one place alone.** Before you model a part or paint a sheet, ask what its general case is, and make that: [use, extend or make new](light-kit.md#use-extend-or-make-new).

This page owns the craft. [Skyrim asset methods](skyrim-asset-methods.md) owns what Skyrim itself does and costs. [The light kit](light-kit.md) owns the order of work, the budgets and the hand-over to the mod.

[Every kit](kits.md) lists the kits there are and what each may take from the others. It was made on 23 December 2026 by painting every sheet of the four city sessions and Gideon side by side at the same scale, under the same light. The pictures are linked in each row.

## Sharing the code without sharing the look

Every place must look and feel unique, inside and out. A recipe here is a way of making a surface, not a surface. Each takes the kind of stone or wood, its colour, how it was worked, its age and its climate. Two cities that import the same file must still be told apart from one square metre of wall. Three timbers from one recipe prove it for wood: [Gideon, Thorn and Tsonac](images/materials/recipe-wood.jpg). The settings behind every picture on this page are in `tools/recipes_proof.py`: start from the nearest, then make it your own.

What must stay your own: the outline of the buildings, the wall's build-up from foot to roof, the ornament, the colours, the way stone and wood are worked, and what the place is weathered by.

## The recipes

| Problem | Use | Why this one | Cost |
| --- | --- | --- | --- |
| The piece a scene is known by: a figure, a hearth, a great root, a nest, a shell | `kits/core/lite/sculpt.py`: a study's thing, alone, made into a sculpt and baked down. See "A piece from a sculpt" below | Set beside the studies by a cold reader, drawn boxes, lathes and tubes stayed short however often they were refined; the first sculpts were called nearly as good | 2,000 to 6,400 triangles each, four to a sheet of 2048; about 5 minutes and $0.55 a piece, only within [an allowance](studies.md#credit) |
| Timber: boards, beams, cut ends | `kits/core/sheets/wood.py`, `timber(Wood(...))` | Gideon's growth rings, knots and drying cracks were the most convincing of five attempts ([compared](images/materials/compare-wood.jpg)). Here they share one sheet, so a timber house is one draw | 1 sheet of 1024, 6 to 17 s to paint |
| Stone walls and paving of any kind | `kits/core/sheets/masonry.py`, `stone(Stone(...))` | A real stone grain is cut afresh for every block, so no two match ([compared](images/materials/compare-stone.jpg)). You set the kind of stone, the size and lay of the blocks, the tool that dressed it, how flush the joints are, chips, moss, rain runs and wear. Courses or slabs. [Three cities](images/materials/recipe-stone.jpg) | 1 sheet of 2048, 14 to 21 s |
| Plaster, limewash, daub | `kits/core/sheets/plaster.py`, `plaster(Plaster(...))`, laid with `parts.walled(..., lay=Lay(face, mat))`; `decals(...)` for plaster that has fallen, laid with `parts.mark` | It builds the wall in the order a plasterer does (stone, brick, laths or mud, then a rough coat, then washes) and lets weather take it off again. You set each of those, the tool, the cracks, the rain and the damp. See "A plastered wall is painted as a wall" below. [Three cities](images/materials/recipe-plaster.jpg) | 1 sheet of 2048, 14 to 18 s, and 1 cut-out sheet of 1024 for the whole city |
| Iron, bronze, brass, lead | `kits/core/sheets/metal.py`, `pair(IRON, BRONZE)` (also `LEAD` and `GILT`, gold leaf), with `metal.LOOK` for the game's file | Metal is read by how it takes light. See "What makes metal read as metal" below. Two metals share one sheet, each with an open face, a strap and a bar whose edges are painted, and a rubbed strip for rivets and hooks. [Three cities](images/materials/recipe-metal.jpg) | 1 sheet of 1024, 2 to 4 s |
| Straps, strap hinges, rivets, drop rings | `kits/core/lite/ironwork.py` | Laid on the work with a thickness that shows, and ending in a shape you must give it. `tools/ironwork_proof.py` shows three doors, three lamps and their chains | 466 triangles a hinge with five rivets, most of them in its rolled eye |
| Thatch, reed, matting, wicker, rope, bark | The sheet: `kits/core/sheets/fibre.py`, `sheet(Fibre(...))`. The covering: `kits/core/lite/cover.py`, `thatch_roof`, `thatch`, `ridge`, `reed_wall`, `mat`, `wattle` | Every strand is its own, in one sheet with a row for each, and the thatch's loose ends are cut out for its ragged lips. [Three cities](images/materials/recipe-fibre.jpg) | 1 sheet of 1024, 1 to 3 s |
| Roof tiles, scales, slates | `kits/core/sheets/roof.py`, `roof(Roof(...))` | Four shapes, with glaze, broken tiles and moss in the laps. [Three cities](images/materials/recipe-roof.jpg) | 1 sheet of 1024, 1 to 2 s |
| Windows that glow | `kits/core/sheets/glass.py`, `window(Window(...))` | Six patterns of bars. The bars stay dark in the light sheet, so the pattern shows at night. `four(...)` puts four windows on one sheet. [Three cities](images/materials/recipe-glass.jpg) | 1 sheet with its light, 1 to 4 s |
| Banners, awnings, hides | `kits/core/sheets/cloth.py`, `cloth(Cloth(...))` | A real weave and a cut edge, bands of woven pattern (`rich`, from Thorn), with colour carried under the cut so no pale rim shows. Wool blankets, pelts and mattresses: `sheets/soft.py`; on a bed they are held down at every edge and hang straight past its side. [Three cities](images/materials/recipe-cloth.jpg) | 1 cut-out sheet, 1 to 2 s |
| Glazed pottery, sacking, heaps of goods | `kits/core/sheets/goods.py`, `goods(Goods(...))`, laid with `lite/wares.py` | Two wares in your people's clay, glaze and pattern, one sacking with its mark, three heaps chosen from fruit, roots, greens, grain, salt and shell. From Thorn's market ([two peoples](images/shared/jar.jpg)) | 1 sheet of 1024, 2 to 3 s |
| Leaves, ferns, creepers, grass | `kits/core/sheets/leaf.py`, `leaf(Leaf(...))` | Eight pictures on one sheet, chosen from fourteen with `plants`, so all of a street's green is one draw. `leaf.CLIMBER` is the four a climber needs. [Three cities](images/materials/recipe-leaf.jpg) | 1 cut-out sheet, 4 to 7 s |
| Cliffs, river banks, outcrops | `kits/core/lite/cliff.py` with `kits/core/sheets/cliff.py`, `face(Face(...))` and `cover()` | Say once how a country's rock breaks (`Country`: beds, joints, lean, foot), and every run, corner and end made from it meets every other at turns up to 20 degrees. The face sheet is a scan coloured by the country. **Choose the scan by looking:** lay nine side by side through `cliff.face` first, and take one with cracks in it. In the imperial workings another scan under the same settings brought the chalk rooms from 45 to 55 up to 68 to 70, after two rounds of relief and vertex colour had done nothing. Turf, rubble, pebbles, hanging turf, bark and wattle share one sheet | 60 to 900 triangles a boulder, up to 1,500 a run; 2 sheets of 2048 |
| Creepers, flowering climbers, green over a parapet | `kits/core/lite/climber.py`, `wall`, `climb`, `spill` | Built in depth from many small bent pieces, and shaped to your own wall, its lean, doors and windows. See "What makes a plant look grown" below | 900 to 2,600 triangles each, in the wall's own model |
| Anything of mud, clay or earth that swells: a house, a mound, a kiln, a room dug out | `kits/core/lite/clay.py`, `Clay` | Shapes are added and cut as one body and skinned once, so no joint shows, and its painted bands end where a line says. `hollows=.62, seams=.66` darken its corners and the edge between two coats, for nothing. `ragged_edge` lays a strip of a cut-out sheet over the line where one coat lies on another, so that a colour ends in crumbled plaster and not like cut paper: a hand wide, with a brushed end. A wider one reads as torn paper, and a floor meets its wall in the dirt of the corner, with no strip (its sheet: `kits/red-clay-mound/paint.py`, `edges`) | You name the triangles |
| Caves, shafts, drifts, holed cliffs | `kits/core/lite/hollow.py`, `Hollow`, `skin` | Rock keeps its own beds, joints and lost blocks in every wall. Any end is cut to a ring that every other piece of that width shares. Two floors one over the other each need a solid of their own | You name the triangles |
| Stains, hand prints, dye, a dried crust, moss in a patch, a painted band on a wall that is cracked or broken | `kits/core/sheets/stains.py`, laid with `Clay.mark` | A copy of the wall's own triangles a hair over it, so it bends with the wall and never floats. Keep each small and few: a large one reads as stuck on | 1 sheet of 1024, 10 to 60 triangles each |
| Clay laid in coils; ashlar with a carved course; silk lit from within | `plaster.coiled`, `masonry.curled`, `glass.silk` | Kiln walls and jars; fine halls; lanterns in three colours on one sheet | 1 sheet each |
| Bone, horn, shell, hide sewn in bands | `kits/core/sheets/beast.py` with `lite/beasts.py`; pale hide to paint and hide with a lamp behind it, `sheets/hide.py` with `cover.skin` | Rows for each on one sheet. The pale hide takes your people's paint from vertex colour | 1 sheet |
| Root, bark, heartwood, sap, fungus; shell banks, glowing mould, big leaves, river stone; sand; net | `kits/core/sheets/root.py`, `wild.py`, `sand.py`, `net.py` | One painter for each, coloured by you ([pictures](solved-materials.md)). Bark also from a scan turned so that its furrows run along the root: `sheets.cliff.Face(scans=(('bark_brown_02', 1.),), turned=True, deep=.018, metres=1.6)`; deeper than .02 on so small a sheet turns it black. A trunk has one hue, furrows at three sizes (the largest a hand apart, or it is smooth from across a yard), plates broken across them and moss that sits in the furrows; ridges in the mesh do not take their place | 1 sheet each |
| Ships and boats | `kits/core/lite/hull.py` | Outside, inside, decks and ribs are cut from one set of lines, so a hull can be sawn, holed or laid over | 1,600 to 4,100 triangles a hull |
| Potted plants, ferns, bushes, garden trees | `kits/core/lite/plants.py` | You say what grows where and how tall; the game's own plant goes there ([plants](plant-kit.md)) | None: no such plant is ever exported |
| Joints, bindings, ropes, chains | `kits/core/lite/craft.py` | See "What makes a made thing look made" below | 28 triangles a timber, 24 a band, 48 a turn of `lashing` for close work or 16 a turn of `turns` for the rest, 18 a pin's head |
| Awnings, canopies, screens, lanterns, full baskets and barrels, boats, jetties, ladders, stairs | `kits/core/lite/wares.py`, `works.py`, `rooms.py` | One call each, in your own sheets. [Which to call](light-kit.md#5-the-pieces-every-place-needs-call-them-do-not-model-them-again) | 165 to 3,140 triangles |
| Cranes, wells, winches, wheels, pulleys | `kits/core/lite/hoist.py` | A rope that meets each wheel at a tangent and runs round it ([the cranes](images/materials/cranes.jpg)) | 4,000 to 9,000 triangles a crane |
| Damp, rain runs, soot, moss, tide lines, sun | `kits/core/lite/weather.py`, `apply` | Written into vertex colour from your climate, so it adds no texture and no draw. `depth` makes the whole pass lighter or heavier. **Rooms too:** readers call a room bare and smooth, whatever stands in it, until its walls are damp at the foot, its hearth has soot and its floor is stained. Pass `indoors=True` with `salt` and `stains` in the climate, over a skin with a corner every half metre. [Three cities](images/materials/recipe-weather.jpg) | Seconds |
| Painted friezes, carved bands, fret | `kits/core/sheets/trim.py`, `trim` and `relief` | Paint worn off the raised edges, with the carving in the normal map. A whole city's bands fit on one sheet | 1 sheet of 2048 |
| Packing sheets for the game | `kits/core/lite/dds.py`, `pack` | A sheet laid by world metres runs far from nought, where the game's half precision turns it to stripes close to: pass the parts through `nif.near`. Averages colour in linear light, keeps leaves from thinning with distance, and turns the normal map the right way up | 16 s for a city of 11 sheets, 2048 mostly |
| Pieces as meshes with materials | `kits/core/lite/mesh.py`, `parts.py` | Metres, UVs, vertex colour, collision boxes and hulls in one type | None |
| Shade in corners and under eaves | `kits/core/lite/shade.py`, `place` | Written into vertex colour, so it adds no texture and no draw. It remembers its work and asks again only for pieces that changed | Seconds |
| Collision | `kits/core/lite/collide.py` | Convex solids made from the real shape, not from its bounding box. Rock and rubble: `follow(tris)` lays the solids under the drawn faces, patch by patch, so nobody walks on air past a broken edge | A few solids a piece |
| Tops goods lie on | `kits/core/lite/shelved.py` | A shelf, niche, sill, tray or basket is solid as its back, its sides and each board, out to the drawn edge; never one block over a recess, never nothing. `nif.write` does it and stops at a piece that would still drop its goods. A finished model is cured without drawing it again: `python kits/core/lite/goods_solids.py <models> <out> [prefix ...]` | About eight solids a niche |
| Looking at the work | `kits/core/lite/show.py` outside, `inside.py` in rooms, `zoom.py` for close tiles | One light and one exposure, so two cities can be judged together. Leaves and cloth let light through | Up to minutes a view at 2560 pixels. With `QUICK=1` before the same command (`lite/quick.py`) about a second for each million pixels, after some seconds of setting up: use it for every round |
| Fires, lamps and candles | `kits/core/lite/fire.py` | You say where a fire burns and how wide its bed is; the game's own flame goes there. `draw` puts a flame in your pictures ([fire](fire-kit.md)) | None: no flame is ever exported |
| Writing the game's models | `kits/core/lite/nif.py` | Owned by the light kit | None |

## What makes a made thing look made

Gideon's dock cranes are the best made things we have. We took them apart to see why. None of it depends on Gideon's shapes, so it works for any people's crane, gate, cart, loom or well. **Take the method and design your own machine.** [The picture](images/materials/cranes.jpg) shows Gideon's crane, Tsonac's before and after its session rebuilt it, and two made by this method in `tools/cranes_proof.py`: a stone lifter with a tread wheel for Tsonac, and a merchants' crane with a bent jib for Thorn. Gideon's costs 39,370 triangles. The two new ones cost 8,092 and 7,596.

1. **Design the work first.** Decide what is lifted and how high. Then draw the rope's whole way from the hook to the drum. Every turn needs a wheel, every wheel a pin, and every pin something to carry it. Then decide who turns the drum and where they stand. Then the frame that carries the pull to the ground, with a weight behind.
2. **Use real sizes.** Posts and arms that carry weight are 0.3 to 0.45 m thick, and braces a little less. Boards that only close a gap are 25 to 40 mm. Thin posts are what made the first Tsonac crane look like a toy.
3. **Round every edge a little.** 3 mm on wood, 6 mm on stone, 1.5 mm on iron, and up to 20 mm on rough old timber. The narrow face catches the light. `craft.member` does it for 16 more triangles than a plain box.
4. **Explain every joint.** Each place where two timbers meet has a band, a strap, a lashing or wedges. A pin goes through both, and its head shows on each side. Pick one way and make it the city's own: iron straps in Gideon, rope and wedges in Tsonac, bronze collars and chain in Thorn.
5. **Let metal stand proud.** A band is wider than the wood by about 6 % of its width, and never less than 8 mm. A pin's head is set 3 mm into what it holds, so no gap can show.
6. **Keep timber off wet stone.** It stands in a metal shoe or on a pad of harder stone, and the pad is wider than the post by a hand.
7. **Give the grain a direction and an end.** The grain runs along each timber and round each wheel, and cut ends show their rings.
8. **Never let a rope stop in the air.** It is tied, wrapped, hooked or runs out of sight. Rope on a drum lies in separate turns, side by side.
9. **Do not repeat exactly.** Slide the grain, lean a band by one degree, turn a beam end for end. The helpers do this from a seed.
10. **Put the wear where work happens.** Metal is bright where the rope rubs, stone is dark under a drip and pale where feet pass, and rust runs below each iron fixing.
11. **Spend triangles on the outline and at eye height.** A chain and its links cost more than every timber in the crane.

## A sculpt written in code

Where there is no picture maker, or the shape must be exact, carve it: `kits/core/lite/carving.py`. The piece is a function that gives the distance to its surface, joined from eggs, boxes and rods that flow into each other. Scales, eyes, signs and cracks are a second function, in metres in or out. The tool makes the light mesh and asks both functions at every texel, so the sheet is as sharp as it can be. A head takes 3,400 to 4,600 triangles, a god of four metres 7,600, and one to three minutes to bake. `CARVE=512` before the command bakes a quick one. The pattern is `kits/xanmeer-ruin/sculpts.py`: gods, a snake, a sun, roots and a torn wall. Lay it with `sculpt.place`, as below. Draw a sheet of the piece alone in daylight before it goes into a scene.

## A piece from a sculpt

For the few things that a scene is known by, and for any figure. Walls, roofs, floors and joinery stay code: they must fit a plan, and a sculpt fits nothing.

1. **One thing alone.** Give your study to the picture maker as its reference and ask for that one thing, whole, from the front, on a plain flat grey ground, in even light with no shadow. Say what it is made of and where it ends. Name what must not be there: flames, goods, people, the floor.
2. **The sculpt.** An image-to-model maker, medium detail, textured. Keep the file out of the repository.
3. **Bake it:** `python kits/core/lite/sculpt.py bake DIR kits/<kit>/made/<sheet> name=height:triangles ...`, four to a sheet. The tool keeps the outside alone (a sculpt is full of shells nobody sees, which would take half the triangles), then bakes colour, normals and the shade in the folds.
4. **Look at it from two sides** before you place it. It looks to -y. What was thin in the picture may have closed up: thin sticks want more triangles.
5. **Lay it with `sculpt.place`**, once as a stored model that you then turn and scale, so that many cost one. Sink its foot a little, and give it a simple block to walk into.
   * **A slab of rock is four slabs.** `roll` turns it by quarters in its own plane, `edge` bends its rim back into the wall so that no square shows, `lay` puts it on a floor or under a roof. Let it stand out of the wall by a hand: sunk to its middle, nothing of it is seen.
   * **What is higher than three metres wears a sheet at its own scale**: `tile=(material, metres)`. A quarter of a sheet is a blur on a tree of ten metres. The sculpt's light and dark stay, at the corners.
   * **A bank or a shore follows the floor**: `ground=` takes the carved space.
   * **What must carry a walker stays code.** Draw the sculpt over it, bent along the same line and a hand higher.
6. **Fire or lit glass in a sculpt** gets its glow sheet from its own colour: what is orange or red gives light, and nothing else (`made` in `kits/wild-deep/paint.py`).

`kits/wild-deep/growth.py`, `made`, is the pattern.

## What makes a plant look grown

Thorn's creepers were one flat picture on the plaster, its potted ferns three crossed cards and its roof trees round blobs. [The same street before and after](images/materials/plants-street.jpg). [Plants](plant-kit.md) has the numbers we measured in Skyrim and the code to call.

1. **Never one sheet.** Many pieces about half a metre across, each bent, laid two deep.
2. **Stand it off the wall.** The first leaves lie 5 cm out and nearly flat. The next stand 12 cm out and tilt 20 degrees. A few reach 20 to 30 cm and tilt 45 or more. Those few make the shadow on the wall and the outline from the side.
3. **Darken the inside.** Vertex colour is about half on the leaves next to the wall and full on the outermost.
4. **Show how it lives.** Stems from one root, bare at the foot, and leaf thickest near the top. Loose shoots hang from its head and are of uneven length.
5. **Flowers are things of their own.** Small round heads outside the leaf, gathered in drifts, never spread evenly.
6. **Keep the green dark.** Skyrim's ivy averages 70 72 22. A bright even green reads as plastic.
7. **Ask for whatever has a trunk or a pot.** The game's own ferns, bushes and trees are better than any we can make for the cost.

## Depth: why our surfaces looked flat, and the cure

We stood a wall and four posts of ours beside Skyrim's own, in one light. Ours were pale and flat. The numbers say why. They come from 178 of Skyrim's own sheets, and each figure is the middle one of its kind.

| Kind | Contrast, Skyrim | Contrast, ours before | Relief, Skyrim | Relief, ours before | Middle tone, Skyrim | Middle tone, ours before |
| --- | --- | --- | --- | --- | --- | --- |
| Stone | .41 | .13 to .15 | .28 | .19 to .24 | 65 | 72 to 162 |
| Wood | .40 | .21 to .26 | .27 | .08 to .12 | 70 | 50 to 102 |
| Plaster | .26 | .04 to .09 | .21 | .05 to .16 | 142 | 159 to 213 |

Contrast is how far the brightness strays from its average. Relief is how far the normals lean. The middle tone runs from 0 to 255.

**Every painter now ends in `field.develop`**, which brings a sheet to those depths. Hollows darken, high parts lift, relief is raised, pale sheets come down, and the shine follows the light. Your colours stay yours. You have nothing to change: merge main and paint your sheets again. A setting named `depth` makes a place smoother (.6) or rougher (1.3), and 0 turns it off: use 0 for flat paint, such as figures on a wall, which it would mottle. If you paint a sheet of your own, end it with `field.develop(colour, height, shine, metres, 'stone')`.

**Stone needs its depth at the size of a block, not of a grain.** We read 1,957 surfaces on Skyrim's walls. None uses parallax, and the walls have only 1.5 to 6 triangles a square metre, so nearly all the depth is in the normal map. It is strongest at 40 to 400 mm. This is how far those normals lean, by the size of the bump.

| Size of bump | Skyrim, middle of 30 sheets | Solitude's outer wall | Thorn's wall before | Thorn's wall now |
| --- | --- | --- | --- | --- |
| 12 to 40 mm | .21 | .33 | .25 | .36 |
| 40 to 120 mm | .30 | .78 | .22 | .33 |
| 120 to 400 mm | .32 | .82 | .16 | .32 |
| 400 to 1500 mm | .19 | .56 | .04 | .16 |

[Tsonac's and Thorn's walls, before and now](images/materials/depth-before-and-now.jpg). The recipe raises each size for you. What it cannot do for you is avoid a pattern, and a pattern is what made Thorn's old wall read as tiles. So:

- **Vary the blocks.** Let the courses differ by half (`high=(.24, .46)`), the lengths by more (`long=(.40, 1.05)`), and split some blocks in two (`split`).
- **Set the joints back and make them dark.** `deep` is at least 14 mm on an outside wall. `flush` stays near 0 unless the wall is meant to be smeared with lime.
- **Break the edges** (`chips` from .5) and let blocks swell unevenly (`belly`).
- **Do not tool every block.** `tooled=.45` leaves the drafted border on under half of them. A border on every one is a tile.
- **Let the weather cross the joints.** `stain` lays patches a metre or two wide straight across the blocks.

A pale city is still a pale city. Get its paleness from its hue and from its plaster, and let the game's sun do the rest.

## A plastered wall is painted as a wall

This holds for every sheet that covers a whole thing from edge to edge: **find out how much of the thing one sheet covers, and paint that much of it, with its top and its foot.** A sheet painted as a swatch, to be laid anyhow, can only hold what is true everywhere. That leaves grain and blotches, which is what made our plaster look basic.

We measured Skyrim's plaster sheets and the walls of 22 of its buildings.

| What | Skyrim | What our recipe does |
| --- | --- | --- |
| How a sheet lies | The top row is at the eaves and the last row at the foot, on 15 of 15 walls in Whiterun. 51 of 55 in Solitude start at the eaves | `Lay` does the same at any height. A tall wall repeats only the middle |
| Size of one repeat | 2.7 to 3.7 m | 4 m, stretched to at most 1.45 times |
| What is on it | Rain drawn down from the eaves, damp and moss at the foot, cracks, old coats | `runs`, `damp`, `moss`, `cracks`, `washes`, `flaked` |
| Plaster that has fallen | A second, cut-out sheet laid on the wall, 3 to 55 square metres on a building, on 4 of 7 in Whiterun | `decals` and `mark`: two triangles each, no hole cut in the wall |
| Triangles | 3 to 17 a square metre of wall | Thorn's city came out 11,000 lighter, because no loss is cut into the mesh |
| Slope of the bumps at 12 to 40, 40 to 120 and 120 to 400 mm | .24 to .28, .14 to .20, .05 to .10 | Raised to that by `develop` |

How to use it:

1. **Decide what the wall is made of first** (`beneath`), and give it the colours of your own stone or brick. It is what shows wherever the plaster fails, so it tells one city from another better than the colour of the wash does.
2. **Set the shares low.** Each is a share of the area. `flaked=.05` and `fallen=.003` is a well kept town and `flaked=.12` with `fallen=.04` a poor quarter. Fallen plaster in the main sheet comes round again on each repeat, so put most of it in the `decals`.
3. **Lay the marks where a wall is weak**: a `crack` from the corner of a window, a `foot` where the ground is wet, a `patch` or `scar` on about four walls in ten. Turn and scale each. Tint it as the wall behind it is tinted.
4. **A storey that stands on another has no foot, and one under a floor has no eaves**: `Lay(..., ground=False)` and `Lay(..., crest=False)`. Indoors set `runs` and `damp` to 0, and the sheet may then be laid anyhow.
5. **Vertex colour is for what belongs to one building**: the run below this sill, the soot over this hearth, the painted foot of this wall, the dark in this corner.
6. **Do not paint soft brown clouds.** Skyrim has none. They are what a wall gets when its painter had nothing to say, and from across a street they read as mould.
7. **Bare earth plaster** is broad and soft first, fine and sharp second: the swelling left by a palm, pits where straw fell out, then a few long cracks that gape in places and close to a hair in others, with curled lips (`cracked` in `kits/red-clay-mound/paint.py`). Many fine cracks read as stamped on, and arm-long sweeps as smears.

[Two of Thorn's walls, before and now](images/materials/plaster-before-and-now.jpg), in Thorn's own colours.

## What makes metal read as metal

Our first metal sheets had good hammer marks and still looked like stone with lichen on it. We measured 61 metal sheets on 1,324 of Skyrim's own models to find out why.

1. **It is dark.** The middle colour of Skyrim's Dwemer metal is 60 48 24, and of Markarth's iron door 33 28 24. Shine makes it look bright, never paint.
2. **It is dull nearly everywhere.** The shine sits at 10 to 60 out of 255 and climbs to 80 to 140 only where something rubs. The bright parts of the colour are the shiny parts. Even shine all over is what stone has.
3. **The highlight is small and sharp.** Gloss is 80 to 400 and specular .5 to 1. The light kit's usual 30 and .3 are for stone. Use `metal.LOOK`. For bronze, brass and polished iron add `env=('Bronze_e', 1.5)` in the piece's looks, as Skyrim does for Dwemer metal.
4. **Edges are the brightest part, and dirt lies just inside them.** The `strap` and `bar` rows are painted that way. Lay the whole row across the piece with `Stock(..., whole=metal.EDGED)`.
5. **Tools leave a direction.** A hammer leaves shallow dishes that meet in ridges. A file leaves lines along the bar. Cast bronze has a fine skin and no dishes.
6. **Water decides where it rusts.** Rust starts inside the edges and in the dishes, then runs down. Verdigris lies in the hollows. Neither is ever scattered evenly.
7. **Judge it on a piece, in low light from one side.** A flat sheet on a screen tells you nothing.

## What must never read as Nordic

Nothing that we make for Black Marsh may look as if Nords built it. It creeps in by habit, because so many pictures of old timber houses are northern. Thorn's quay houses grew gable boards that crossed at the top, and the whole quay read as Nordic. Look for these before each push, in the outline first:

- gable boards that cross above the ridge, or end in animal heads or horns
- steep roofs stacked one over another like a stave church, and turf on a roof
- knotwork and interlaced beasts, in carving, metal or cloth
- round shields, antlers and furs hung as decoration, and longhouses with a hearth down the middle
- square runes used as ornament

End a gable in your own people's way: a carved water bird, a stepped stone, a woven reed finial, a clay cap or a plain cut end. A piece from the game that is used as it stands follows its own rule, which is in the project's decision 0006.

## Lessons that cost somebody time

* **Wood grain runs along the member.** Up a post, along a beam, along a board. Wrapping boards round a post is the first thing an eye rejects. In `wood.py` the grain always runs along U. `craft.turned` does it for a round pole too: a wooden piece longer than two widths takes its grain up its length and its rings on its ends. A wheel or a collar takes the picture round it. A round pole wears planed grain: the strokes of an adze lie across a squared beam, and on a pole they read as the rings of bamboo. A prop as thick as a leg is a tree: bark, lobes and a sawn end (`log` in `lite/hand.py`).
* **Cut ends need their own picture.** Side grain on the end of a beam looks like cardboard. Use the `end` row.
* **Green runs down in the game's normal maps.** Measured on 271 of Skyrim's own: 242 run down, 23 up, and 6 could not be told. Blender wants the opposite. A sheet packed the wrong way is lit from below and every joint stands out like a ridge. `dds.pack` now measures which way your folder was painted and turns it for you. It stops if a folder mixes the two.
* **On a body with no flat side, choose how the sheet lies by neighbourhood, never by face.** Average the faces' directions over ten steps of neighbours, then choose. Chosen face by face, single triangles stand out as shards. `Clay.lay` does it. Run a chart's line well behind the face it lays: on the face, the sheet turns over at every bump and swirls.
* **Paint ends where a line says, not where a triangle ends.** Cut the triangles along the edge of the painted part first (`clay.cut` takes any true-or-false test of a point), and leave openings out of a painted band by their own shape.
* **Light a corner by the faces that turn less than 48 degrees from it.** A bend is then round and an edge is an edge. One smooth direction for every corner blurs the edges; one for each face shows every triangle.
* **Give small things a body of their own.** In one mass with a hill, a house's door comes out faceted, because the triangles go to the hill.
* **Set a small thing on the wall that was built, not on the wall that was planned.** A rough wall swells and falls by several centimetres, so a bead, a hook or a lamp set on the ideal face hangs before the hollows. Ask the built face by a ray, and press a bead into the triangles it finds there. Many beads that draw a pattern read as set; one alone reads as floating.
* **Rubble needs uneven stones and dark, deep joints.** Even stones with thin joints read as crazy paving from every distance. In `masonry.Stone`: `flat=1.7, even=1`, `deep` .06, `belly` and `proud` near .045, a joint nearly black, `depth=1` (`FIELD` in `kits/kothringi-stone/ko_paint.py`). Over the sheet, a real stone here and there stands 2 to 8 cm out of the wall (`ko_base.stick`).
* **Cut a figure's head finer than its robe.** Head and hands at a step of 7.5 mm, the robe at 17 mm, with the hollows darkened from the solid itself, on a sheet with a calm grain: on speckled granite or a pitted sheet a face cannot be seen. Under about 2,000 triangles a figure has no face at all: what must be cheaper is turned on a lathe, an urn and not a bust. What was made to stand has no underside: close it before you throw it down.
* **A window seen from inside needs its day.** A lit card a hand behind the opening, with a blind or bars before it, or it is a black hole; a glowing pane in the opening itself reads as a sticker. By day the card is a sheet with the view painted in it (`sky` in `sheets/glass.py`), since a sheet that gives light takes no colour from its corners; the lit pane is for a window with a fire behind it. A smoke hole shows the sky only through a roof an arm thick or less. A room seen from outside through an open door needs dark inner faces, or its far wall reads as a filled doorway.
* **Weed, sails, shell and hanging leaf are form, not a picture.** Flat cards were faulted in ten pictures of one kit. Make narrow straps, cloth in uneven folds with a hem, and dense clumps. A thrown net is two low nets over a heap with the boards seen through them: over a solid body it reads as a cushion, and as a flat lattice it reads as wire. And no two breaks alike: a plank ends in a slanting split, one splinter, or a few uneven teeth, with its thickness seen from within too.
* **A thing hung is seen to be carried.** Its cord ends on an iron, a peg or a beam, and that ends on something that bears. Look at the top end of every rope and chain.
* **A cut-out sheet is one face.** The explorer draws it from both sides, and so does the game where the look says `two=True`. A second face close behind the first, for the back of a blanket or a leaf, fights it for the same depth: square holes and a woven grid show through. Six readings of one kit named the holes before anyone saw the cause.
* **A tint darkens and never lightens.** The file cuts vertex colour at 1. Paint the sheet as light as its lightest use.
* **A sheet that gives light shows at full strength, whatever the corner's colour.** Coloured panes and tinted crystal need a glow of their own colour, or a sheet without one. Judge it in the explorer, not in Cycles.
* **Make the sheet's repeat equal to the kit's square,** and no joint between two pieces shows.
* **Rain runs go down the wall.** In `field.noise`, a `stretch` above 1 draws marks up and down, and one below 1 draws them sideways. `lo` and `hi` count waves across the sheet, along u; down it there are 1/`stretch` times as many, so furrows meant to be a hand apart need `lo` and `hi` worked out for the way they lie. Look at the sheet on an upright wall before you trust it.
* **An even dark outline round every stone reads as a cartoon.** Vary the joint's width, let some stones touch, and break the corners. Where arch and pier stones are modelled one by one: joints of about 17 mm, pale mortar 2 cm behind the face, and stones of three colours. At 6 mm they run together; at 25 mm over a dark ground they stand apart.
* **Put weather in the sheet if the sheet knows where it is, and in vertex colour if only the building knows.** Rain from the eaves and damp at the foot belong to every wall, so a sheet laid from eaves to foot carries them. Soot over a hearth and a run below a sill belong to one place. A sheet that repeats both ways holds only grain, pores and small chips. Dirt on a floor is in the floor's own vertex colour, with crumbs and straw over it: a dark patch laid on it shows a cut edge from every side.
* **Leaves that look black are lit from one side only.** Let the material pass light through in the render, and point leaf normals up and outward from the plant. Leave blades and fringes out of the corner shade. Straw, fringe and litter are flat blades that face up, cut from the palest row: thin rods read as black needles. A card is seen from both sides in one of two ways, never both at once, or two faces in one plane fight for the same depth: one face with a material that says `two` (what hangs, wool), or, where the far side would come out dark, a face to each side on a one-sided material, both of one outline (blades that stand).
* **What must be read from afar stands out from the wall.** A painted or shallow band is gone at the far shore. Bars or figures stand about 8 cm out of a darker ground, one to each height and a half of the band: 50 triangles a key.
* **What is woven, tied or thatched is built as it is made.** A withy is a bent ribbon that passes before one stake and behind the next, with dark a hand clear behind it (closer, it cuts off half of every withy) and no two of one tone (30,000 triangles a room, so where the eye is close). A hammock is cords laid both ways with every mesh open. A length of thatch laps the next by a degree and lies 12 mm over it. A sheet of wicker on a plain wall, or matting on a sagging grid, reads as print.
* **Nothing that grew or broke is even.** Roots in a bank: a few thick, many fine ones that wander and fork twice, stones between. Glowing caps and crystals: tight tufts, one great, a few middling, twenty small, shoulder to shoulder. Veins and gills wander and fork. A fallen roof: sectors of about twelve degrees, each with its own height, the poles left standing. A loose stone: the hull of 13 points thrown over a rounded block, never a box with its corners moved. Planks: several tones and one old paint, dealt out one by one. Broken pots: flat pieces of two to eight centimetres trodden into the floor, and a few curved ones.
* **Earth has no ruled edge.** The skin of turf, sand or a path sinks through the ground at its rim, moved a little at random, so that the ground's own lumps draw the line. A wall of turf is sods in courses, a lip of hanging grass and a little earth at every joint, stones at its foot. A door in a mound has a frame, trodden earth to its sill and a cheek of earth an arm thick on each side. However deep a made floor's troughs, it stays a hand above the land, or the grey land shows through.
* **Fit a thing by its widest part, and by the way it is used.** A pillar by its base and not its shaft, a chest with its lid open and somebody standing before it, a fern by its fronds over the walking line. A lip that water leaves lies clear of the fall: `f.through` of `lite/water.py` says so over the whole scene.
* **Read a sheet's own list of cells and rows before you cut from it.** The word can mean another thing: `end` in `sheets/cliff.py` is cut timber, and `cane` in `sheets/fibre.py` is woven chair caning. A rod wears `bark` (`strand.wand`): that one change raised three rooms of the root and canopy kit by 6 to 12 points. Cut stone that stands alone is taken from the parts of its sheet with an even grain; its mottled band reads as camouflage. The rows of a `craft.Stock` are written from the sheet's top, while v runs up from its foot.
* **Gilt, bronze and glaze look black in a preview that has no mirror.** Give the material's look its fifth item, the game's cube map and its strength, as the export has it (`skins` of `show.Stage`).
* **Merlons, finials and other small blocks are never cut from the field that makes the hill or the fort.** Stop that skin at the walk and set each as its own block.
* **Repeat shows at a distance before it shows up close.** Look at any sheet laid three by three before using it. One strong mark, such as a crack, a white stone or a great patch of bare earth, gives the repeat away: several small ones, none wider than two hands.
* **Do not judge brightness or window glow in our renders.** Judge shape, material and proportion here. Light is judged in the game.
* **A Hist tree is never made in a kit.** Leave a stand-in. The mod puts its own Hist there.
* **A wall's picture never goes on the ground.** Rain runs, drips and the beds of cut rock belong to upright faces. Laid flat, runs read as smears and beds as boards. Give what lies level its own sheet of the same stone, with `runs=0` and no beds. Nor does a sheet with joints go on a single stone or a fluted pier: it draws a false joint over every break. Lay that on one blank field of the carved sheet, turned without a break round its shoulders, its little flakes too.
* **Round a moulding or a step's nosing, the sheet's place is measured along the profile,** with another start for each block. Projected from the front, it is drawn into streaks where the profile turns.
* **Walk a carved cave bare, before you dress it.** `walked.walk(V.V[V.T], [arrival])` on the cut surface (`lite/walked.py`) takes seconds and says how far a walker gets from each arrival. The explorer's walk only opens doors: it lands on both sides of each and never sees that the way between is shut. Three of the Wild Deep's rooms were. Then walk the export with `tools/handover.py check`; a room written in metres must say `"ref_frame": "metres-ccw"` in its room.json, or its parts are all laid at the room's middle and the faults are false.
* **Walk it with the body, and look at the back of every fitting.** `python kits/core/lite/layout.py show-<lane> [space]` takes about a minute for a whole kit and a second or two after a change to one room. It walks every stair, ladder, door and passage of the export with the body of Skyrim's player (0.59 m wide, 1.85 m with room over the tallest head, a step of 0.46 m), and holds every frame and hung thing against what it should touch. Each line says the space, the spot in metres, the piece in the way and the cure; `tools/handover.py check` fails on any. A flight or a drop that a ruin has on purpose is answered in `cities/show-<lane>/layout.json`: `{"meant": [{"space": "...", "at": [x, y, z], "why": "..."}]}`. A low head, a narrow way and a loose frame cannot be meant.
* **Solids in courses close what slopes.** Walls taken from an outline at one height and made as high as the whole course reach down into a passage whose floor or vault slopes: a stair that looks open is shut by something nobody can see. Leave the floor's own faces out of the outline, and run `ways.clear` along each way before its floor is laid. Lower courses are no cure: each hump of the floor then becomes a block.
* **A frame goes on when the wall is finished.** Set on the plan of a round or leaning wall it stands off at its sides. Keep frames by, make the wall's surface, then `seat.frame` each on its triangles.
* **Look for parts drawn twice.** A checker that adds a back to every face seen from behind also hides a part that was modelled inside out: it then costs double and lights wrongly. Many added backs on one part mean its faces are turned the wrong way. Turn them; do not leave the backs. `winding.inward(mesh)` in `kits/core/lite/winding.py` names every root, pipe, log or cap that was drawn inside out: call it on your pieces as soon as they are made. In the game such a root shows its far wall, reads as a smooth pale tube, and Blender hides it from you.
* **Rope goes round the post as the post stands.** Take the post's two ends, not an upright box at its foot, and let each turn touch the wood between crests (`wrap` in `kits/arnesian/sleeper_kit.py`).
* **After trimming a model, look at it from arm's length as well as from the street.** A before-and-after pair at street distance hides a rope that has become a striped box.
* **A strip that stands out from a wall has a top when any street is higher than it is.** In a city on terraces that is most of them.
* **What places things reads fixed sizes, not the model's own.** Otherwise a rock with fewer triangles moves every rock scattered after it. What is tied to the nearest rafter, such as a lamp, moves when the rafters do: after a change of a roof's frame, run every room under it again.

## How a lesson gets here

The owner, 30 December 2026: "Keep getting the skills and reusable codebase stuff updated throughout ... having agents proactively update the stuff that is shareable and reusable (at the various levels of 'shareable' that are defined somewhere) within and between lanes". The levels are in [every kit](kits.md#what-is-shared-and-how-far). Whoever finds a thing shares it, at once:

1. **Look first.** Before you write a method, a painter or a check: [every kit](kits.md), this page, `python tools/register.py uptake <kit>`, and `git log --oneline -20 origin/main`. Merge main before each scene, so that you have what the others found.
2. **Say which level it is.** Would another kit want it with other settings? Then it is **a, b or c**: write it with settings from the start, in `kits/core/lite`, `kits/core/sheets` or the tool that owns it, with its test and one line on the page that owns the subject. Only for the kits of your family: **d**, in the family's folder `kits/<kit>`, named in its use page. What gives your place its character: **e**, and it stays yours.
3. **Send a, b and c to main the hour they work**: `python tools/shared.py send "what it is" FILE...`. A fault in shared code is cured there and sent, never patched on your branch alone: on 30 December ten branches each held their own cure of one fault. `python tools/shared.py owed` lists what you still hold back, and no hand-over passes while there is any. Where a session may not push to main, open a pull request to it titled `[shared] ...`.
4. **A way of working is shared too.** When a step of a recipe made you go wrong, or you found a better order, rewrite that step on the page or in `skills/authoring` where it stands, so that a follower cannot go wrong there. Never add a second recipe beside it.
5. **Keep `cities/<place>/lessons.md`**: a row the moment something works after it first failed.

   ~~~md
   | Date | Problem | What failed | What worked | File and function | Cost | Picture |
   ~~~

6. **The lesson keeper**, an agent of the lead's, reads every branch about once an hour while kits are built: it joins two versions of one thing into one, moves what is general out of the lessons and the kits onto main, and says on a branch's pull request what has changed for it. Where the same file was added on both sides, take main's copy and call it.
7. When a city is finished, its last commit empties its lessons file into this page.
