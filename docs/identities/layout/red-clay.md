# red-clay: what stopped a player, and how it was cured

Nothing is left: 0 findings on 1 January 2027, where the export of 30 December (`782339dc`) had 32. The cures are on `kits/id-layout`, which holds red-clay's branch whole: merge it into `kits/id-red-clay` before you build. The export is yours to push, with the surfaces lane's cures in it, which `tools/solved.py` now asks for.

| What was wrong | Where | Cured in |
|---|---|---|
| Stairs that look open and are shut: a course of the walls' solids, 0.8 m high, stood across every floor and vault that slopes | Kiln, BuriedStreet, Burrow: none could be walked past its first hollow | `Room._solid` in `kits/red-clay-mound/rooms.py`: no floor in the outline, `ways.clear` along every way and through every door |
| A hollow's floor that ran on over the head of the next stair, a sill as high as a knee | the same three | the same: a floor ends where a way falls from it, or a deeper hollow opens |
| Window frames off the wall, by up to 29 cm | 15 windows, 13 of them on the lake wall, four niches and hearths inside, and the door cases | `Site.framed`, `Site.press`: a frame is kept until the clay is shaped, then bent to it by `seat.frame` |
| A rail across the upper door of the back stair | lake-wall | `lakewall.py`: on the open side |
| A way down at 49 degrees, and one 1.75 m high | Burrow | `insides.py`: longer and higher |
| Two stools, a basket and a heap of silt in the way | Burrow, BuriedStreet | `goods.json`, `insides.py`. The furniture check had said nothing, since a room that is shut has no way to keep |
| Islands of clay in the air, a fallen beam that lay on nothing, beam ends where the wall is gone, jars and a lamp over a bank | every scene | `seat.crumbs` on each skin, and the rows themselves |
