# What each lane takes from the surfaces lane

Merge main, make the changes below, paint the sheets again, build, draw. Most are a word or a line, and `python tools/solved.py check show-<lane>` names every place that still lacks one, by file and line; the export stops on it too. What stays as it is on purpose says why under `plain` in `materials.json`. Pictures and costs: [solved materials](../../solved-materials.md).

| Surface | You have | Change it to |
|---|---|---|
| **Timber and boards** | `craft.Stock(NAME, wood.rows(), wood.METRES)` | `craft.Stock(NAME, wood.rows(), wood.METRES, hewn=1.)`: .6 for house work and furniture, 1 for frames and decks, 1.5 for wrecks. Every beam, board and deck you already lay changes with it. Paint the sheet at `n=2048`; squared posts want `wood.Wood(tool='hewn')`, not `'adze'`, whose marks read as rings |
| **Joinery** | Posts, rails, gables, newels, bed legs, shelf edges that just stop | `joinery.finial`, `balustrade`, `bracket`, `moulding`, `tenon`, `peg`. Choose one family of outlines for each people, or give your own: an outline is a list of (height, radius) |
| **Thatch** | `fibre.stock(NAME)` | `fibre.stock(NAME, coat=True)`, its sheet painted at 2048 through `strand.shag(c, h, s, a, straw, hem=strand.FINE)`. `thatch_roof` lays the ridge and the gables' rolls by itself. Age, mending and moss are arguments of `reed.coat`; `fine=False` for a roof nobody comes within 15 m of |
| **Sacking** | `wares.sack`, `wares.pile`, bags of your own | `drape.sack`, `laid`, `stack`, over one sheet of `sheets/weave.py` |
| **Beds, blankets, curtains, throws, cushions** | Functions of your own, slabs | `drape.bed`, `curtain`, `over`, `cushion`, in your people's dyes (`col=`, `stripes=`). It is the same sheet as the sacks: one draw |
| **A throw on a bed** | A blanket laid square | `drape.throw(m, drape.lying(top, yaw, wide), S, (1.05, 1.15), col, turn=.7)`: askew, a corner hanging |
| **Rope on a thick post** | Turns as thick as a wrist, one tie over another | Rope of a tenth of the post's radius or less (.013 on a post of .15), four to six turns, and only one tie in a place |
| **Hides** | A rectangle; a seam drawn as a flat zigzag | `drape.hide` with a row of `sheets/beast.py`; `drape.seam` where two are sewn together; `beasts.hide` stays right for a wall of bands |
| **Lit hide** | `hide.laced()`, whose painted seams show as a blurred double beside made ones | `hide.laced(2048, seams=False, stain=1.)` with `drape.seam` where the skins meet: amber clouded to brown, dark forked veins |
| **Furs** | A flat card with a spiked edge | `drape.fur(m, drape.lying(top, yaw, wide), F, ...)`, `F = pelt.stock(NAME)`, the sheet `pelt.pelt()` at 2048, two sided and cut out. Its colours are lit hard by a lamp: start at a quarter of what the hair should look like. Over cushions or sacks: `drape.resting(drape.lying(...), cushions)`, a Mesh of them, or they come through it |
| **Poles that cross** | `craft.wrap` both ways, which stands off the joint | `craft.crossing(m, at, a, b, see, ra, rb, FIBRE)`: as small as the joint, for what `wrap` costs |
| **Thatch from below, far from the eye** | One bright straw colour | `cover.soffit(..., age=.9, shag=1.3, loose=.2)`: each bundle its own brown, blacker behind the laths and up to the ridge, tufts hanging from every course, for what the loose stalks cost. Its sheet from `strand.wattle(strand.Strand(twig=.7))`: straw as thick as a pencil, tumbled, black between |
| **Nets** | A lattice over a smooth curve, a bag of thick cords, a cushion under a net | `N = netting.stock(NAME)`, its sheet `net.fine()` at 1024, two sided and cut out. `netting.slung` from hooks, `hammock` under a roof, `thrown` over a catch or a cask (give it the height of what is under it), `heap` on a floor with its corks. It is let go and settled, so it sags and folds by itself |
| **Piles and walls that stand in water** | Bare wood down to the water, a green band of vertex colour, a green relief with an outline, which reads as a sleeve | `T = tide.stock(NAME)`, its sheet `tide.tide()` at 2048, two sided and cut out (`gloss=45, spec=.35`). `tideline.pile(m, (x, y, 0), on, .45, crust=T, leaf=FIBRE, seed=)` with `on = tideline.girth([(pier, at)], (x, y))`, which reads the pile's own thickness; `tideline.wall(m, foot, along, out, long, .30, crust=T, leaf=FIBRE)`. z = 0 is the water. All of it near a deck or a boat, `shells=.3, weed=0` for the far ones |
| **Roots, creepers, overgrowth** | Tubes laid on a wall, `hand.root_mass` | `grown.overgrow` for a stretch of wall, `grip` for one root, `spread` for a tree's foot, `hang` under a roof. Bark is `root.strand()`; `climber.Look(deep=.55)` keeps leaf close to the stone |
| **Baskets** | `wares.basket`, lathed cones | `basketry.figured` in the pattern of your people's mat, `basketry.basket` for the coarse ones, with `wares.heap` in them |
| **Ropes and ties** | `craft.bind`, as sleeves | Nothing to change: with `coat=True` on the rope's stock each tie slants, rides up and ends in a knot |
| **Hearths** | A ring of your own, no embers, no irons | `hearth.fire` or `ring`, or `ring(..., bed=CLAY)` for one set in clay indoors, then `crane`, `spit` or `trivet`, and `hearth.soot` for the hood and the wall. What they return is the row for `fire.py` |
| **Wicker walls, wattle, great baskets** | `root.wicker()`, small and even | `root.withies()` at 2048, 1.6 metres a repeat: every rod laid by itself over and under upright stakes. `wild=0` for a fine basket, 1.6 for an old wall; `pitch` is the distance from one rod to the next. Lay it a little larger than true where it is seen from across water |
| **Wicker a player stands beside** | One fat rod at a time, or a drawn weave | `cover.osiers(m, at, X, z0, z1, OSIER, out, skip=..., stakes=(FIBRE, colour))`, the sheet `root.osiers()` at 2048, two sided and cut out. Loose bunches of thin withies with real gaps, bent round each stake, for a fifth of the triangles. Put something dark .03 m behind. `root.withies()` stays for walls seen from farther off |
| **Rush mats on a floor** | A bordered mat as flat as a place mat | `cover.rushes(m, at, yaw, w, l, OSIER, FIBRE)`, on the same sheet as the wicker: thin reeds side by side, tied with cord, ragged at both ends |
| **A thatch ceiling near the eye** | A flat coat of straw between laths | `cover.soffit(..., step=.055, sheaf=.22, hang=.012, belly=.055, rolls=.8)`: each bundle round, the dark between it and the next. 320 triangles a square metre: make it a model of its own where a room is near its limit |
| **Mud trodden over a floor** | A dark decal with an outline | `cover.mire(m, at, w, d, M, yaw, seed, high=.008, n=18, clods=.010, clear=[hatch])`, its sheet `mire.mire(2048, gloss=.3, ragged=1.)`: it thins grain by grain and stops at a hatch. Lay mats over it, never under |
| **A built-up hearth** | Cobbles on a disc | `hearth.ring(..., size=.175, bed=CLAY, bed_col=..., boulders=True)`: field stones two thirds into a thick rim of clay. Give the clay its own colour, grey rather than orange |
| **Woven mats** | The painted twill of `fibre.sheet` | After `fibre.sheet(...)`, `strand.plaited(c, h, s, pale, dark)`: a herringbone with a body, in two tones that should be far apart. Then `strand.trodden(..., wear=.35)`. The mats you lay stay as they are |
| **Painted boards** | A paint's colour over hide or plaster | `wood.painted()`, white: the vertex colour is the paint, the grain stands through it and bare wood shows where it has gone |
| **Skins and papers that hang** | An outline cut from triangles | `vellum.vellum()`: six small skins with torn edges, written and painted |
| **Lamp-lit hide near the eye** | `hide.panels`, six to a sheet | `across=4`, four tall panels to a sheet, `Hide(laced=True)`, and `drawn` so that a figure is not stretched |

**The bar of each material** is the study that shows it best. Hold yours against it in the squares named, whatever your own study shows.

| Material | Study (on the lane's branch, `docs/identities/<lane>/studies/`) |
|---|---|
| Thatch | `stilt-reed/weir.jpg` outside, `stilt-reed/WeirHouse.jpg` from below |
| Timber, boards | `velothi/CalfShed.jpg`, `velothi/StoneBarn.jpg` |
| Joinery | `velothi/FarmHouse.jpg` (chairs, table), `velothi/FirstTomb.jpg` (the stair's rail) |
| Sacks | `velothi/CalfShed.jpg` |
| Beds, throws, cloth | `velothi/FarmHouse.jpg`, `root-canopy/hung-family.jpg` |
| Hides | `velothi/netch-farm.jpg`, `root-canopy/trunk-house.jpg` |
| Roots, overgrowth | `velothi/ash-street.jpg`, `root-canopy/egg-gallery.jpg` |
| Baskets, mats | `velothi/FarmHouse.jpg`, `root-canopy/sedge-lodge.jpg` |
| Hearths | `velothi/FarmHouse.jpg`, `stilt-reed/WeirHouse.jpg` |

**What it costs.** A hut's roof of 41 square metres goes from about 1,400 to 9,700 triangles, a beam of three metres from 28 to 64, a board from 10 to about 22, a made bed is about 2,000. Ties cost what they did. **A room near its limit:** in the trial, stilt-reed's rooms stood within two per cent of 40,000 before. They took all of this after the roof's lining was made a little coarser (`cover.soffit(step=.18, loose=1.2)`), and a wall of many small ties was given `replace(FIBRE, coat=False)`. Count the view afterwards (`python kits/core/lite/cost.py show-<lane>`), and turn far roofs to `fine=False` first.

**Velothi and Ayleid (built in Codex)** take the same: timber and joinery, cloth and bedding, hearths, and for Velothi roots and hides.

**What caught the trial out, so that it does not catch you.** Look at `stock.py` for a name you already use before you add a stock. A blanket over the game's own pallet lies on that piece's real top, from `kits/core/furnish/table.json`, not on the boards. A glowing sheet (`embers`) goes in the list of sheets that give light where your painter saves them.

**Stilt-reed and root-canopy can start from the trial itself.** All that was changed in their kits is in [trial/stilt-reed.diff](trial/stilt-reed.diff) and [trial/root-canopy.diff](trial/root-canopy.diff): merge main, `git apply --3way` the file, paint the sheets it names, build. Both built inside the cost limits. A few waivers in `materials.json` are marked as the trial's own; replace those with the cure or with your own reason.

## What each surface reaches, and what would raise it (1 January 2027, 18:30Z)

**No trial room is at 95.** The lane ended by the orders of 17:25Z: two batches running brought nothing that both of two fresh readers preferred. The weir house as it stands reads 83 as a whole (the middle of eight readings, 79 to 88); the hung house 86 and 89 (two readings). Readers differ by up to ten points on one picture, so the figures below are a middle and a spread, never a pass. They are for the squares each surface leads, and light and goods weigh on them too.

| Surface | Reaches | Would raise it |
|---|---|---|
| Woven floor mats (herringbone) | 95, 95 | At the bar in the hung house |
| Floor boards, tables | 90 (87 to 93) | Chipped edges, split ends, boards at uneven heights; rings and cracks in the end of a log table. Seams laid tight lost: keep them open. Open seams with a narrow edge split the readers |
| Pelts | 86 to 92 | A thicker roll at the rim; clumps across the back as well as at the edge |
| Wicker near the eye (`cover.osiers`) | 78 to 93 in the hung house, 82 to 88 in the weir house | Rods with a true round section, at about four times the triangles: one wall would then be two or three models. Rod ends tucked behind the posts at a corner |
| Hearths | 84 (80 to 87) | Broken stones close together, a deep bed of ash and charred sticks. Rougher stones alone changed nothing |
| Thatch from below | 75 to 87 by square, best near the eye | Nearly parallel stems in stepped courses, carried to the far slopes, no torn edge in a bay. Finer straw lost; courses stepping out 4 cm split the readers; `cover.combed` at stilt-reed's settings lost to `soffit(rolls=.8)` in this room, 79 to 83 and 80 to 84, its stems called too broad and pale |
| Mud | 72 to 79 (63 to 85) | The weakest. A body of 1 to 3 cm with no cut edge. A cut-out sheet always shows its edge near the eye, and a modelled one read as a hide. It probably wants a sheet that fades, which the library does not lay: measure what Skyrim does first |
| Hide seams, cloth, nets | No square of their own | Seams closer and puckered; bedding that folds over the bed's edge |
