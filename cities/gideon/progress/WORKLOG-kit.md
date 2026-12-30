# Gideon's kit: work log

**No item is shown to be at 90.** The per cents in the table are my own marks. What counts is a reading beside Skyrim's own places in one sitting, which the lead runs (pull request 9, 02:33). It is asked for and not yet done.

A first reader here, on 24 December, marked ten pictures: the three yard pieces 17 to 34, buildings and streets 56 to 71. What it named, and where that stands:

| Named | Now |
|---|---|
| Cargo cover a faceted shell; mat a flat sheet; stones like clean boxes; ropes like strips | all three yard pieces made again |
| Ivy in identical clumps that hang from nothing | it grows from a stem; three more forms, no two neighbours alike |
| Black corner beside North Rise, dark cube on the pier | cured |
| Lumpy drainpipe with tufts | a plain clay pipe |
| Bare streets | 41 pots and tubs by the doors and 15 stone troughs under blank walls, 71 plants, a row for each in `draft/plants.json`; people and goods are the game's |
| The arena's wall repeats one bay | walled-up windows, rainspouts and tie bars on 16 of its bays |
| Nothing in use on the lodge's deck | eel traps, cut reed or rope on two corners of each |
| Streaks on the retaining walls | four kinds of bay already; not changed again |
| Thatch in regular rings | **open**: left, because thatch is laid in courses |
| Marks repeat in the plaster | three coats for the six plastered bays, never the same on two that touch (`coats.py`, 288 walls renamed with the lead's leave). Door bays keep one coat; brick and stone bays still repeat |

From the second walk: F018, F019, F024, F025 closed by the lead. F027 cured: edge stones begin where a kerb stops, so the bathhouse kerb no longer ends in a dark piece. F028 cured: the arch was the cloister's, in bare ivory; every ivory face outdoors is now the city's freestone. F029: the lead looks for the spot. F030 left as it is: a pier of corner stones stands between the tower's courses and the wall's, as where one is built against the other.

Found and cured since the second walk:

- The bath gallery's end wall stood 25 cm over the pavement. A wall bay in a passage now has a foot (`kits/core/returns.py`). All 800 ground-floor bays were measured: no other one hangs.
- The side faces of the roads looked inward, so the game drew nothing there (found by the lead). They look out now (`kits/core/lanes.py`), and seven open spots have an underside (`road-edges.json`). All 261 m of road edge a person can see faces outward.
- Six kinds of piece faced the wrong way, so the game drew nothing there: the mats of the shelter and the covered cargo, the yam ridges, the eel traps and reed bundles, the back of the ring wall's coping and the smoke hole of the thatched halls. Cured where they are made, with tests (`tests/test_wound_outward.py`).
- The shared check named 34,957 faces, nearly all of closed things: a ray can slip along the joint of two triangles. It now looks again from three spots close by. 12,006 are left, 115 m² in the whole city, slivers of thatch, moss and tile ends.
- The ivy and creepers are see-through leaf cards (`KIT_LEAFCARDS=1`), as Skyrim makes them: the green goes from 855,000 triangles to about half.

**Open, from the lead (07:14 to 07:27):** Gideon's cost against `docs/cost.md`. Roofs first, then the wall towers, the window bays, thatch, wall, paving and port.

Tried and dropped: leaving out the triangles of the largest roofs that nobody can see from outside. It is 7 to 14 per cent of a piece, at about 25 seconds a piece to find them. Three coats for stone and brick bays, as the plaster has: beside the city as it is, from four streets and the courthouse yard, the difference could hardly be seen, and it renamed 160 more walls.

**A claim of mine that was wrong:** commit 93f486e says 963 m of edge stones were laid. It laid 9.5 m. About 961 m are laid since 24 December, 28 pieces, and 15 m more where kerbs stop short.

Per cent below is my own mark, not a reader's.

| Item | Per cent | What is missing | Commit |
|---|---:|---|---|
| 8 Watch: pier, landing, lantern floor, hatch | 80 | held pieces only; must be laid beside what the game already has there, and looked at with the real models, which this side does not hold | this one |
| 8 Watch: ground floor and terrace | 85 | not yet looked at with the real models of the held pieces | this one |
| 8 Castle: common, yam beds, stair foot | 85 | held pieces only; the same look is owed | this one |
| 8 Castle: the ward | 85 | the same look is owed | this one |
| Cost, by docs/cost.md | 70 | all placements together 11.41 to 4.00 million triangles before the lead's own cut; 43 models still over 6,000; the paving, wall and port limits are not measured here; a blind reading is owed | this one |
| 7 Second look at everything | 80 | the open rows above, and a reading beside Skyrim's own places | this one |
| 5 Glass and candles of the great halls' lamps | 90 | the glass is a material of its own; the rooms' session writes the `kind` in its rows (pull request 8, 00:38) | 17c7f97 |
| Furniture: beds, seats and work places outdoors | 90 | no beds outdoors; every seat and work place is reached and used in the check | this one |
| 4 Small banks | 90 | North Rise's coping is now laid in single stones | this one |
| 6d Repeated drips on the retaining walls | 90 | four bays in place of one; a faint rhythm on the long north wall | 17c7f97 |
| 6b Heron plaque | 90 | carved again; it hangs indoors, not in a street | 17c7f97 |
| 6e, 6f, 6g Gate brick courses, blind arches, crossbar | 90 | blind arches seen from Pilgrim Lane | 17c7f97 |
| Check: every walked surface is solid | 90 | | 28f4fb3 |
| Check: no bank where people walk | 90 | | 28f4fb3 |
| 1 Windows that can be lit | 90 | | 17c7f97 |
| 2 Raised footways | 90 | | 7de11e2 |
| 2b Gideon's plaster | 90 | | 17c7f97 |
| 3 Paving in the curtain wall, Coach Gate | 90 | | 05cded2 |
| 6a Leaning brick patch | 90 | | 17c7f97 |
| 6c `damp` used as ground | 90 | | 17c7f97 |
| Flue moved in Home24 and Home29 | 90 | | see log |

## 24 December, morning: cost, first part

The outside of the city is cut the way `docs/cost.md` asks. Rooms, doors, door frames and collision are untouched: the cut is made only on the game export of the outside.

- **Roofs:** a slope is one flat face with a picture taken from the real tiles. Real tiles stay at the eaves, ridges and hips.
- **Thatch and the reed houses' court:** the same, with a picture taken from the real reed and the real stones. The fringe under the eaves is a see-through picture.
- **Everything else:** a worn edge narrower than 3 cm, a nail or a bead is no longer modelled by itself. Steps and the castle's ruins keep their worn edges, because without them the steps and courses could not be read.
- **Undone after looking:** steps without their edge at South Watch, a fringe of cut points on the reed halls, gutters with a dark comb between the stones, flat stones in the reed houses' court.
- **Still visible:** roofs seen from close above have less depth; the coping beside the castle stair reads as one ramp where it was single stones.

The rulings read on 24 December that bear on this work, one line each:
- Cost by Skyrim's own methods, the look the bar: this part.
- No long bakes: each picture takes under a minute to paint, once.
- No plain single colour: every flat face carries a picture of the real thing.
- Doors as designed, Hist trees, nothing Nordic, signs as they stand: nothing of these is changed.
- Spice market stalls and the three serpents: the serpents are creatures the lead places; the stalls are looked at after the cost list.

**A reader who was not told which was which looked at 15 pairs.** Seen by them: the tile roofs from close (flat above the eaves), the thatch and the paving of the reed houses, the low walls beside the castle's stair, the arch piers of the ruins. Not seen: streets, kerbs, the bank, the piers, the South Watch stair. The new stone trim on Tenement28 read better than the old. What was seen is being cured and is marked "wait" in `CHANGED-cost-1.md`.

## 24 December, noon: cost, what the reader saw is cured

- **Tile roofs:** the flat face now follows the rows of tiles up the slope, about eight triangles a row. The picture lies on it.
- **Thatch:** loose reeds hang over the lip of every course.
- **Castle stair:** the stones of its low walls have their worn edges again.
- **Reed court:** the shade between the stones is lighter.
- **Gutters on sloping streets:** the dark slits were end faces standing up in the hollow. They are gone.
- **Long steps:** the stone's picture runs along each step. Across, a whole stair showed upright stripes.
- **Gate arches:** the joints are drawn on both sides, not only the outer one.
- **Crane quay:** the slabs had lost their joints. They have them again, over a dark bed.
- **Cut further:** arches, tiles and ridge tiles more than nine metres up, balusters, the boats' bronze waves, ivy stems, nails in the walkways, the harbour crane.

## 24 December: the Spice market's two stalls, and the last of the cost

- **Two stalls made from the kit's own pieces** (`cities/gideon/yardwares.py`, where they stand: `cities/gideon/market-stalls.json`). The herb stall takes the market arcade's counter and striped cloth. The pottery stall is three steps of boards under reed mats. Both leave the street and every door clear, and hold no goods.
- **Striped cloths:** half the triangles, the same sag.
- **A third reader compared nine pairs without being told which was which.** Cured, because they were plainly wrong: gutters on level streets had lost their joints, the boats' window arches had corners and a stone's keystone, wet slabs in the reed court had an edge that flashed white.
- **The lead's rule from now on:** one reading per piece of work, and only what is plainly broken is cured.
- **Left at 90:** the thatch is a little coarser up close; the balls on the garden posts show their facets up close; the paving of the reed court is more even than before; ivy, moss and cord have small bare backs that show only from under them.
- **Checks:** both walked checks find nothing over 4,346 things. The full tests: 1,462 pass, and the four that fail are the four that fail on `main`.

## 24 December: the second look at the whole city (item 7)

One reader with no brief looked at fifteen street pictures of the city. It reads as one real port town.

**Cured, because it was plainly broken**
- **The marsh west of the reed houses** ended in a straight cut face five metres high, where the dug harbour stopped. It is now a bank (`cities/gideon/land.py`). 2,470 square metres of ground moved, all of it west of -113.
- **Pale fins at house corners:** the end of a pilaster shared a plane with the end of the plinth. The pilaster now stands on the plinth's string course. This came with the cost work.
- **Leaves hanging in the air at the South Watch tower:** the stem was too thin to see and stood edge-on. It is wider and set askew. This came with the cost work too.

**Left at 90**
- The courthouse's portico is plain pale stone where the houses have tile.
- The brick laid bare in the Governor's wall has a stepped edge.
- The corner stones of the gates stand out unevenly, with a dark line under the lowest.
- The turtle spout at Castle Giovesse shows no pipe behind it.
- The wooden trough at Castle Giovesse lies on the paving before the hut's steps.
- The east road's parapet has a stepped return beside the post.
- Thatch seen from less than two metres shows long straight straws.

**Checks:** both walked checks find nothing over 4,346 things; all 62 street doors can be seen from the step (looked at before these last three cures). The full tests: 1,463 pass, and the four that fail are the four that fail on `main`.

## 24 December, afternoon: the heaviest view, from the south field

The lead measured 1.78 million triangles there after the cut, on `916f0bd`; the limit is 1.6. In my export the whole city went from 4.01 to 3.61 million. Only the lead's own count can say what that is after the cut.

- **Wall turrets:** 7,959 to 6,717 each. Tiles and ridges fourteen metres up are cut simpler.
- **Reed huts:** 10,144 to about 8,400. The cords on the roof have three sides.
- **Reed cabin:** 24,016 to about 9,700. Each bunch of reeds is one five-sided sheaf with a pointed end.
- **Overgrown footway:** 20,485 to about 12,500. The moss between the stones has fewer strips.
- **Doorways:** the wall around a door is cut as the wall beside it is. The door, its frame, its place and its turn are as they were (`Fabric.AROUND`).
- **Backs inside the stone:** a triangle that lies wholly inside one of a piece's own solid blocks is dropped (`Fabric.unseen`).
- **Sills, steps and corbels:** the long edges are cut, because they catch the light. The ends are square.
- **Drains, covers, spout pipes, lamps, eaves of houses, balusters, shutter pins, ivy stems:** each cut by its own maker.

**Cured on the way**
- The raised portcullis lost its cross bars: the gate's wall is raised after it is made, and its solid blocks were not. They are raised with it now, and a test holds it (`tests/test_lean.py`). 2,123 blocks in 354 kinds were then checked against the faces they stand for.
- The iron scroll of the wall lamp showed corners with fewer sides. It has its sides back.

**Checks:** the walked checks find nothing over 4,346 things. The full tests: 1,465 pass, and the four that fail are the four that fail on `main`. No door leaf, casement, hatch or gate model changed.

**The one sitting:** a reader compared eleven views before and after, without being told which was which. Cured, because they were plainly worse: the corner stones of the wall towers had lost their steps, and the collars of the spout pipes had gone soft.

**Left at 90**
- The loose straw ends of the reed cabin's eave are a little blunter.
- The end tile of a ridge shows its corners from very close.
- The brick laid bare on the wall towers has blocky edges.
- A straight dark line crosses the reed cabin's roof where its two layers meet.

## 24 December, evening: the last 50,000 triangles of the heaviest view

The count at `e1af918` was 1,649,750 in the view, against 1,600,000. Cut from the list given with it:

| Model | Before | Now | Asked |
|---|---|---|---|
| Belvedere | 6,717 | 5,134 | 4,700 |
| Pan1, Pan2 | 988 | 720 | 760 |
| ashlarlight | 680 | 542 | 560 |
| Davit | 12,313 | 8,890 | 8,000 |
| WallLamp | 644 | 545 | 540 |
| Loggia | 2,490 | 1,976 | not asked |

- **Roofs:** a cover tile at the eave has three sides on the narrow roofs and two on the turrets. The turrets' tiles above the first row are drawn by the tile sheet. Rafter feet have only the faces that show.
- **Turrets:** the narrow corner stones have no top or bed, because the wide ones cover them. Spout pipes, slits, posts and the finial are cut simpler.
- **Windows and lamps:** glazing bars, jamb stones and lamp stays have no back.
- **Quay crane:** small pins have six sides, wound rope shows its outer half, and salt and moss are single faces.
- **Tried and put back:** simpler leaves on the Loggia's capitals. They read as plain grooves.
- **Two faults found and cured:** the spout pipes were inside out, and a thin line ran out past the turret roofs.

**Checks:** the walked checks find nothing over 4,346 things. The full tests: 1,465 pass, and the four that fail are the four that fail on `main`. No door leaf, casement, hatch or gate model changed.

**Nine pictures with the lighter models**, asked for by the lead: the harbour front, the arena, the bathhouse, South Watch and Castle Giovesse from its road (`final-*.jpg`).

**Left at 90:** from the air right beside a turret, the tiles of its roof look flat. Nobody can stand there: the wall walk is below the roof.

## The stranger's reading

A reader who was told only "a walled marsh-river town" read 21 clean pictures, one or more of every quarter and outlying place, and named what looked wrong. The rows are in `cities/gideon/draft/seen.json`, in the reader's terms. The pictures are `final-*.jpg`.

**Cured, each in the shared code:**
- **Castle Giovesse:** the buttresses had a dark slit down the middle, and dark green blocks at their feet. The two halves now meet, and the feet are the wall's own stone.
- **The road walls:** at the inside of a bend one run of edge stones overshot the next, with a black gap under it. The wall now turns the bend in one piece, on every road.
- **The small roofs at street bends:** black slits showed above the eave. The underside of the first course came up through it. The game's model has no underside there now.
- **The quay:** an open slot stood between two lengths of wall beside each landing stair. The piers now meet.

**Read as faults, looked at close, and sound:** the landing stairs (the first picture hid the steps, so it is taken again); the road's joint with the south bridge; the ivy at the castle's corner, which hangs on the wall's far face; the brace under the jetty, whose foot is under water.

**Left at 90:**
- (Cured since: see "The wall, walked all the way round".) The wall walk ended at a tower with no doorway.
- Lean-to roofs below the terrace: they end against its wall, across the arches, under a strip of lead. They are whole.
- A flat dark shard on the water west of the reed houses: it is the tip of a mud bank in the marsh, which breaks the water by a few centimetres.
- Bathhouse: nothing on its front says bath. It has its inn's cup sign. Steam, which is the game's own, would say it best.
- Reed moorings and houses: few boats and nets, and the houses share a model.
- Arena: the plaster panels repeat, and the sand is flat.
- South Watch: it leans, by design, and the stair looks buried from the water. It is whole.
- Castle Giovesse: the rubble on the wall tops is all of one size, and the court is bare ground.
- South bridge: a plain flat deck on square piers.
- Dark damp bands on the terrace walls have hard edges.
- Back of the long house by the gate: blank brick. The gate court and the wide street have few goods.
- Furled sails in the harbour: their folds look alike.

**Checks:** the walked checks find nothing over 4,345 things. The full tests: 1,473 pass, and the four that fail are the four that fail on `main`.

## The wall, walked all the way round

The owner saw a wall walk that ended at the side of a tower, and asked for a wall that can be walked all round, through every tower.

- **Towers:** 18 of the 20 are now hollow at the height of the walk, with a room, a doorway on each side the wall comes in, arrow loops, and a stair to the tower top. They are open rooms and load nothing. The two towers beside the harbour watch have no room, because the watch's own steps come down on their tops.
- **Gates:** the way over each gate is from tower top to tower top, across the arch. The parapet or arcade is open toward it, with one step down.
- **Sharp turns:** where the wall turns hard at a tower, the doorway is in the tower's town face or low in its side, so that it opens on the walk and not on a corner. The code reads this from the plan (`kits/blackwood/towerwalk.py`).
- **The way up from the street** is the harbour stair, up to the watch gallery and from there both ways.
- **The walk's own floor** was solid only over the middle 1.7 m, ten centimetres below what is drawn. It is now solid out to its edge, at the drawn height.
- **Rain spouts** that would have hung over a doorway are left out.

**How it was proved:** a body 0.6 m wide and 1.75 m tall was swept over everything drawn and everything solid, from the harbour gallery. It reaches every length of wall, every tower room, every tower top and every gate top. `tests/test_wall_walk.py` keeps the doors, both flights and the gate openings clear.

**No lamps in the tower rooms.** They have daylight from two doors, the loops and the stair's well. The city already has more lit lamps than its limit.

## One sheet to a door

- **Doors:** a leaf was four shapes and is now one. A casement that opens was six and is now two: its glass keeps a material of its own so that it can glow. The woods, iron and bronze stand side by side on one painted sheet (`kits/materials/doorsheet.py`). No outline, hinge, place or turn changed. Only faces that ran past the end of the sheet are cut in two, in the same plane.
- **Bridge spans** (`Viaduct`): six shapes to four. The coursed parapet stays. The pale posts and the arch are one stone now, and the lighter bands across the deck are gone. Three stones were tried and put back, because the parapet lost its courses.
- **Procession seats:** three shapes to one.

**Checks:** the walked checks find nothing over 4,345 things. The full tests: 1,477 pass, and the four that fail are the four that fail on `main`.

## Fewer draws, and 35 lit lamps

- **Small materials:** the iron, bronze, timber ends and dark recesses of every outdoor piece are drawn from the door sheet too. Each had cost a draw of its own in almost every street. Large sheets of iron keep their own material.
- **Street lamps:** three shapes to two. Terrace lamps: seven to three, with the pedestal of one stone. The glass keeps its own material so that it can glow.
- **Counted** with the shared counter (`kits/core/lite/cost.py`), doors and lamps never joined: the heaviest view goes from 1,047 draws to 736, against the kit's limit of 750. It uses 272 materials where it used 555, counting each loose door's own.
- **Lit lamps:** `cities/gideon/lamps.json` says for each of the 102 outdoor lamps whether it casts a light. 35 do, never nearer than 13.9 m to each other. The others keep their lantern and glowing glass. `tools/lamps.py` chooses them for any city: of each closest pair, the lamp with more light left round it goes dark.
- **Compared close up**, before and after: a door, a casement, a street lamp and the quay's ironwork. They look the same.

## The export of this branch, made and counted locally

- **Whole city exported** (`tools/change.sh ... "*"`): 2,036 models, 86 textures. The last export lacked the leaf cards' texture because their finish is only known inside `leaf_transfer.bindings`. `tools/textures.py` now makes or copies every texture the models name, and fails when one is missing.
- **Shapes read back from the models:** door leaf 1, casement 2 (the glass apart), wall lamp 2 (the glass apart), hatch 3, wicket leaves 1.
- **Draws in the heaviest 25 squares,** kit alone, doors and lamps never joined, 40 m blocks: 1,273 before, 860 now (door leaves, casements, hatches and lamps 546 to 227).
- **A fault found by a stranger's reading, and cured:** each small face of a knob had been slid onto the sheet by itself, which drew a pinwheel on it. Faces that hang together now move together. In our own previews the metal of the sheet looks a little chalky, because one preview material cannot be both wood and metal; the game's file carries each material's own highlight.
- **The chimney hood of the rooms** is on `build/gideon-hood` (`670a6d0a`): brick courses, black over the fire, a lip, bands at the bends, and a foot and collar upstairs. A stranger's reading of its last form is owed before it is merged.
- **`tools/change.sh` works on a true copy.** Given a built city through links, it copied the links and wrote this branch's code and plans over the built city. It now copies what a link points to; `tests/test_change_stage.py` proves it.

## Floors that were solid and drawn nowhere

With the world's places set, and before any cure, the check told of three pieces only: `IvyPlotTipped`, `Wherry` and `LaneE3N2`. The rest of the list came from the mixed places below, or was under what the check tells of.

- **`LaneE6S6`, `LaneE6S7` and the joined wall `Fixed23c46ee1a894a171`:** one cause. The last export was made without `PROJECT_SITE`, so its road floors ran to the plan's South Watch. The game's list holds those floors beside the bridge pier, `LaneE6S8` and some walls of the world's road, and other walls of the plan's: `LaneE6S6` there is within 0.01 m of the plan's shape and 8.6 m off the world's. `tools/change.sh` now asks for the world's places by itself, and says so plainly when it cannot. The joined wall is two lengths of road wall beside that road, and the check does not tell of it once the road is in its place.
- **Streets, `LaneE1S1` among them:** the boxes under a street stood square to the map, so a road at an angle had a stair of corners outside its edge. `bed()` in `kits/core/lite/collide.py` now turns its boxes the way the floor's outline runs, and halves a box with a strip or a corner that has nothing drawn on it. This is shared code: every kit that lays its floors with `bed` or `carry` gets it at its next export.
- **`Precinct480000G3`:** the wall was solid to its full height where its top stones have fallen. Its solid now steps down with the stones, at every height of that wall.
- **Found besides:** the oval ivy beds had an oblong solid with corners outside the kerb, and the floors of the two ferry boats stood out at the bow. Both cured.
- **The check** now counts moss as something to see, so a planted bed is not told of as an unseen floor.
- **`lamps.json`** was chosen again with the world's places: the same 35 of 102 lamps are lit, so the file is unchanged.

**Measured on the export with the world's places:** solid street tops with nothing drawn near them, wherever a person could stand, 34.8 m2 before and 7.7 after, all of it rims narrower than the check tells of. The walk check finds nothing, from the doors or from 1,165 points spread over every street and yard. Solids: 17,890 boxes before, 19,087 after.
