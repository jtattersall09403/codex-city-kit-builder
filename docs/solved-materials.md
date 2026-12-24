# Solved materials

*Written by `python tools/solved.py page` from `kits/core/solved.json`. Change that, not this page.*

**The first step for any surface is to call one of these.** Each is the best that any city has made, with one call that lays it finished. There is no rough version to put down first and improve later: the first thing you lay is the finished one, in your own colours. Your shapes, colours, wear and patterns are yours, and they are what makes your place unlike the others.

```python
from lite import cover, craft
from sheets import fibre, wood
S = fibre.stock('CbFibre')                               # your sheet, painted by fibre.sheet(Fibre(your colours))
W = craft.Stock('CbWood', wood.rows(), wood.METRES)      # painted by wood.timber(Wood(your timber))
cover.thatch_roof(m, plan, z, lambda d: d*1.05, S, wood=W)
```

| | Material | Call | Painter | Cost | From |
| --- | --- | --- | --- | --- | --- |
| ![thatch](images/solved/thatch.jpg) | **thatch**<br>Thatch and any reed roof: straight, hipped, curved, domed or a hull | `cover.thatch_roof(m, plan, z, lambda d: d*1.05, S, gables=(1, 3), wood=W)` | `fibre.sheet` | 35 triangles a square metre of roof | Fort Thornmoth, carpentry.thatched (19f9c7e2, c19b6346) |
| ![thatch on a curve](images/solved/hull.jpg) | **thatch on a curve**<br>The same thatch where the roof bends: give any function that says where a point of the roof is | `cover.thatch(m, lambda u, t: point, S, out=way)` | `fibre.sheet` | 40 triangles a square metre of roof | Fort Thornmoth, carpentry.thatched |
| ![ridge](images/solved/hull.jpg) | **ridge**<br>The rolled ridge of a reed roof, bound to its pole | `cover.ridge(m, points, S, r=.21)` | `fibre.sheet` | 60 triangles a metre | Fort Thornmoth, carpentry.roll |
| ![shingles](images/solved/shingles.jpg) | **shingles**<br>Split shingles on any roof shape: a tarred hull, a turret, a lean-to | `cover.shingles(m, lambda u, t: point, W, out=way)` | `wood.timber` | 77 triangles a square metre: for small roofs near an eye | Coldbrine, yard.hull_roof |
| ![reed wall](images/solved/reed.jpg) | **reed wall**<br>Upright reed sewn between withies: a wall, a screen, a fence, a lining | `cover.reed_wall(m, (0, 0), (3.6, 0), z, 2.1, S)` | `fibre.sheet` | 31 triangles a metre of wall | Fort Thornmoth, carpentry.canes |
| ![woven mat](images/solved/mat.jpg) | **woven mat**<br>Mats on a wall, in a doorway, over a frame | `cover.mat(m, (0, 0), (2.6, 0), z, 1.32, S, sag=.1)` | `fibre.sheet` | 14 triangles a square metre, 4 a width laid flat | Fort Thornmoth, carpentry.matting |
| ![wattle](images/solved/wattle.jpg) | **wattle**<br>Withies woven round stakes: a fence, a hurdle, a pen, the core of a broken daub wall | `cover.wattle(m, (0, 0), (2.4, 0), z0, z1, S, W)` | `fibre.sheet` | 470 triangles a square metre: for what stands within 5 m of an eye | Tsonac, ts_street.wattle |
| ![boards](images/solved/boards.jpg) | **boards**<br>Split boards laid side by side: a floor, a deck, a stage, a table top | `cover.boards(m, (0, 0), (1, 0), (0, 1), 3.4, 2.6, z, W)` | `wood.timber` | 15 triangles a square metre | Fort Thornmoth, carpentry.boards |
| ![timber](images/solved/timber.jpg) | **timber**<br>Posts, beams, braces, single planks: worn edges, cut ends | `craft.member(m, a, b, .20, .24, W, 'beam0')` | `wood.timber` | 28 triangles a timber | Gideon's cranes, in lite/craft.py |
| ![rope and lashing](images/solved/rope.jpg) | **rope and lashing**<br>Rope, bindings, a tie round a post | `craft.lashing(m, at, axis, w, h, 5, .022, S)` | `fibre.sheet` | 48 triangles a turn close by, 16 elsewhere | Gideon and Tsonac, in lite/craft.py |
| ![hanging moss](images/solved/moss.jpg) | **hanging moss**<br>Grey moss in locks from a branch, an eave or a rope | `cover.moss(m, points, 'Moss')` | `moss.moss` | 4 triangles a lock | Highwater, sheet.moss |
| ![stone wall and paving](images/materials/recipe-stone.jpg) | **stone wall and paving**<br>Coursed stone, rubble, slabs, brick, mud brick | `parts.walled(m, face, 'stone', holes=...)` | `masonry.stone` | no triangles of its own beyond the wall's | Thorn, in sheets/masonry.py |
| ![plaster and daub](images/materials/plaster-before-and-now.jpg) | **plaster and daub**<br>Lime, daub, mud render, and what lies under where it fell | `parts.walled(m, face, 'plaster', lay=parts.Lay(face, 'plaster'))` | `plaster.plaster` | 2 triangles a fallen patch | Thorn, in sheets/plaster.py |
| ![roof tile](images/materials/recipe-roof.jpg) | **roof tile**<br>Tiles, slates, scales, shingles | `parts.roof(m, plan, z, section, 'tiles')` | `roof.roof` | about 4 triangles a square metre | Thorn, in sheets/roof.py |
| ![cliff, bank and mud](images/kits/tsonac-rocks.jpg) | **cliff, bank and mud**<br>Rock faces, river banks, boulders, turf edges | `cliff.run(country, seed, 12., 5.)` | `cliff.face` | 60 to 90 triangles a metre of bank | the rocks lane, in lite/cliff.py |
| ![metal](images/materials/recipe-metal.jpg) | **metal**<br>Iron, bronze, lead, gold leaf: bands, straps, pins, hinges | `craft.hoop(m, at, axis, .20, .24, .09, IRON, 'strap')` | `metal.pair` | 24 triangles a band, 18 a pin's head | Gideon, in sheets/metal.py and lite/ironwork.py |
| ![cloth](images/materials/recipe-cloth.jpg) | **cloth**<br>Banners, awnings, hangings, hides | `cloth.cloth(cloth.Cloth(...)); lay each cell whole` | `cloth.cloth` | 8 to 30 triangles a cloth | Thorn, in sheets/cloth.py |
| ![window glass](images/materials/recipe-glass.jpg) | **window glass**<br>Lit panes behind bars | `glass.four([...])` | `glass.window` | 2 triangles a window | the kits lane, in sheets/glass.py |
| ![leaves](images/materials/recipe-leaf.jpg) | **leaves**<br>Climbers and hanging green on a wall | `climber.wall(...)` | `leaf.leaf` | 900 to 2,600 triangles a creeper | the kits lane, in lite/climber.py |

## Your list

Write `cities/<city>/materials.json` before your first model: one row for each sheet you will use, with the library painter that makes it (`by`). `python tools/solved.py check <city>` reads your code and that list. The export runs the same check and writes nothing while it finds a fault, and so do the hand-over and the game side when it takes the kit in.

## When the library has nothing that will do

1. Lay the nearest library material first and look at it on your piece.
2. If a setting is missing, add the setting to the library, for everyone, in a small push to main.
3. If it is truly another material, make it and give it a row with `new`, `tried` and `since`. `tried` says which library material you laid and what was wrong with it.
4. The day it reads well, move it into the library with a row in `kits/core/solved.json` and a picture, and call it from there. A material no other place could want stays with you, with the reason in `only_here`.

## Cities from before 25 December 2026

`kits/core/solved_owed.json` counts what the older cities still lay by hand. A count may fall and never rise, and nothing there is remade for its own sake. When you mend such a piece for another reason, call the library then.
