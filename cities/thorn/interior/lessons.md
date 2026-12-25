# Lessons from the rooms of Thorn

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | Rooms looked right in renders but would have had holes in the game | Looking at pictures: the renderer draws the back of a surface, the game does not | Rays from inside each room, counting those that meet a back or nothing | `leaks.py` | 30 s for 91 cells | |
| 2026-12-23 | Every window and door reveal faced into the wall | Checking one by eye | The same rays, then the winding fixed once in the shared function | `kits/core/lite/rooms.py` `reveal` | None | |
| 2026-12-23 | Light showed over a stair where the wall above stands proud of the wall below | Closing the edge of the floor only | A strip under the foot of the wall above | `shells.py` `ceiling` | 2 triangles an edge | |
| 2026-12-23 | Rooms looked like boxes with pictures on them | More texture | Form at the edges: separate cut stones round openings, a real cornice section, worn step noses, eased box edges that carry both faces' normals | `form.py` | Cells went from 1,000 to 16,000 triangles up to about 32,000, still far under budget | `int-r4-nine-homes.jpg` |
| 2026-12-23 | Wide pointed arches looked like tents | The shared `pointed` outline, made for narrow openings | An arch set out from four centres, with round shoulders and a low point | `form.py` `arch` | None | `int-r4-public-rooms.jpg` |
| 2026-12-23 | The timber sheet repeated a row of dashes | A photograph of planks, recoloured | The shared timber recipe with our own colour, then its large dark patches flattened | `palette.py` `boards`, `grain` | One sheet serves floors and walls by tint | |
| 2026-12-23 | Twenty sheets for rooms alone | One sheet for each use | Uses share a sheet by vertex tint and scale | `palette.py` `ALIAS`, `build.py` `merge_sheets` | 5 sheets fewer | |
| 2026-12-23 | A door stood where nobody could walk 1.2 m wide past the stair | Any stair that fitted | Ask first for a stair that leaves 1.2 m to every door, then less | `kits/core/lite/rooms.py` `stairs(walk=, slack=)` | 5 s more in `plan.py`. Ways under 0.9 m fell from 25 rooms to 6 | |
| 2026-12-23 | Two homes of one style looked like copies | Changing the wall colour | Changing the band, ceiling and floor as well | `programme.py` `VARY` | None | `int-r4-nine-homes.jpg` |
| 2026-12-23 | Hipped roofs were bare or had one stray beam | A line 60 m long through the roof's middle | A line 900 m long: rooms keep city coordinates, so a short one misses rooms far from the centre | `shells.py` `roofed` | None | `int-r5-before-after.jpg` |
| 2026-12-23 | Light showed at the foot of upper walls beside stairs | A strip of one fixed width | Close exactly what the floor above leaves open, and the underside of its plinth | `shells.py` `ceiling` | About 100 triangles a stairwell | `leaks.py`: 439 rays to 33 |
| 2026-12-23 | A cornice ran across the point of an arch | Drawing the cornice whole | Break it at every arch that passes it, run the wall on behind, and cap the cut ends | `shells.py` `crowned`, `form.py` `cornice` | None worth counting | |
| 2026-12-23 | Brown blots repeated on every limewashed wall | Stains painted in the sheet | The shared plaster recipe, dark marks lifted, and the slow change of tone in vertex colour | `palette.py` `lime`, `even`; `shells.py` `slow` | None | |
| 2026-12-23 | The tests seemed to pass but had never run | Reading only the exit code of a script that hid the error | Count the tests that ran, and fail when none did | `python -m unittest discover -s tests` | | |
| 2026-12-23 | Rooms that pass every plan check could not be walked in their own collision: no floor under arches and doors, no step at the foot of some stairs, no landing at sharp corners, a parapet up through a flight | Checking the drawn plan | Walk the solids themselves, from each door to every point | `walk.py`, `build.py` `solid_room`, `kits/core/lite/rooms.py` `stairs` | 13 s | 39 interiors of 91 whole, then 91 |
| 2026-12-23 | The ship's stair came up under the main deck | A stair may end anywhere the two rooms overlap | The whole well lies inside the room above, and a head that touches its wall costs | `kits/core/lite/rooms.py` `_try` | None | |
| 2026-12-23 | Up to ten lights met at a spot | Counting the lights of one room | Count them through walls and floors, and draw in the one nearly out of reach | `build.py` `reach` | None | |
| 2026-12-23 | Stools attached themselves to nothing, and good rooms emptied | Furniture named like the room's own spots (`desk-1`) | Letters for furniture, numbers for spots | `furnishing.py` `Plan.id` | None | |
| 2026-12-23 | Upper storeys were never checked | Telling storeys apart by the heights of everything named, wall lamps too | Take the storeys from the room's zones | `kits/core/furnish/check.py` `storeys` | None | |
| 2026-12-23 | Two homes on one storey lost all their furniture | One set of ways for a whole storey | Each part that is joined in itself is judged by its own ways | `kits/core/furnish/check.py` `Floors` | None | 57 needed things missing, then 29 |
| 2026-12-23 | A needed thing stayed out after what blocked it had moved | One pass, each thing only ever moving on | A second search for each needed thing once the room is settled, kept if the room is better | `furnishing.py` `settle` | 20 s for 91 rooms | 34 missing, then 22 |
| 2026-12-24 | A bench was built 0.63 m high while its record said 0.45 | The seat's height was read at one point, which fell in the gap between two boards | Read it over a hand's breadth; a test holds the record to the model | `furniture.py` `surface` | None | |
| 2026-12-24 | Six rooms had places no lamp reached | Hangings went up before the lights and took their wall | Lights first, then what hangs; a wall candle, a candle on the table and a stand are each tried until the place is lit | `dress.py` `enrich` | None | 11 dark places, then none |
| 2026-12-24 | A bed was cut off by goods the last pass had added | Only what the plan had placed was moved | What the last pass added goes again where it stops the use of something | `furnishing.py` `settle` | 5 s a fault | |
| 2026-12-24 | Everything after two pews was refused with "shut a way" | Rows of benches stood closer than the 1.0 m a way needs | 1.75 m from row to row | `programme.py` `ROWS` | None | 26 left out, then 0 needed |
| 2026-12-24 | About 220 shelves, baskets and hangings overhung an arch, a window's recess or a corner | The shared check asks whether a hung thing covers a window, never whether there is wall behind it | Rays back from its face; under 0.92 wall it moves on | `kits/core/furnish/reach.py` `backed`, `furnishing.py` `wrong` | 1 s a room | 222, then 0 in the eight rooms first tried |
| 2026-12-24 | Table tops, parapets, beam bands and two whole attic floors faced away from the player: the game would have shown holes | The previews drew both sides of every face, and the leak check passes through a back to whatever lies behind it | The last step of making a piece or a room looks at it from where people stand and turns, or lays twice, what is met from behind | `backs.py` `dress`, `right` | 1 s a room | several hundred m2, then slivers |
| 2026-12-24 | No room held a pair of facing benches though the code asked for them | The piece was asked for by a name the choice does not know, and a refusal is silent | Named as the choice names it; refusals read before a rule is trusted | `dress.py` | None | 0, then 5 pairs |
| 2026-12-24 | Four places in the palace went dark | Freeing a shut way took hanging lamps too | What hangs is never taken to free a way | `furnishing.py` `finish` | None | 4, then 0 |

**A sparse room lacks standing furniture, and small things do not hide it.** 131 of 186 storeys had less floor covered than the barest tenth of
Skyrim's rooms of their kind, though each had its shelves, hangings and goods. `fuller.py` asks what goes on in each part of the house and adds the
next working part of it. Where the list ran out, homes stopped at four fifths of the middle: slighter things for the places between a door and a window
(a bench, a coffer, a loom, a narrow bookcase) took them on.

**A camera that knows only the shell stands behind the furniture.** The eye is now chosen by rays in the furnished room (`pictures.py`, `views`).

**A script named like a shared package hides it.** `sheets.py` in this folder and `kits/core/sheets` cannot both be imported; it is `pictures.py` now.

**A reader sees what repeats, not what is wrong with one room.** The first fourteen pictures gave forty findings and twelve causes: a beam that ended in the
air, a pointed arch closed by two stones that met in a slit, a board that showed the seams of four, a corner without a trim. Each was drawn in one place and
seen in fifty. Cure first, draw all rooms again once, then read.

| Fault | Cause | Cure | Where |
| --- | --- | --- | --- |
| Main beams stopped in the open | A beam was clipped to the ceiling and nothing carried it | A stepped corbel or a braced bracket under each end, cut short over a window's head | `shells.py` `held` |
| A slit of light round arches between rooms | Two half linings, drawn from two walls a little askew and two floors a little apart | A lip behind each half | `shells.py` `hole` |
| Dark slit at the point of steep arches | The rule for one closing stone asked for an angle under a right angle | It asks only that the arch has a point | `form.py` `stones` |
| Patches that flickered inside door arches | The lining and the inner side of the arch stones lay in one plane | The lining starts behind the stones | `shells.py` `hole` |
| A stair that turns showed the hollow under its corner, and a hole at the floor's edge | Only straight flights had an underside | Steps of a turn have one too; the wall is carried up to the flight where no parapet fits | `shells.py` `stair`, `guard` |
| One board looked like four | A wide sheet of boards laid across a narrow piece | Each piece of wood takes one board of the sheet, clear of its joints | `furniture.py` `plank` |
| Every bookcase held the same books | One model | Four fillings of one size, dealt out so that no two in a house are alike | `furniture.py` `CASES`, `furnishing.py` `cases` |
| Racks across doorways and stairheads | Only walking room was checked | A tall thing keeps out of the frame of a way through, and off the parapet of a stairwell | `furnishing.py` `across` |
| Arches cut off flat by the ceiling | A way through on raised ground reached above the springing of the vault | The vault springs from above it, or the room has a flat ceiling | `shells.py` `vault` |
| Ribs and corbels that came down on a window's point | Ribs were spaced from the middle of the room alone | No rib over an opening; a corner's corbel there is one low stone | `shells.py` `vault`, `fittings.py` `corbel` |
| Two posts jammed together at a stairhead | The stair and the parapet each set their own | The parapet leaves out the post that stands there | `shells.py` `guard` |
| A lamp inside a corbel | Lamps looked for free wall and corbels are not on it | Lamps keep half a metre from every corbel | `fittings.py` `lights` |
| Rooms that read as empty in a picture and are not | The goods are the game's own, and were left out | Our own readers get them as stand-ins | `pictures.py` |
| Furniture that went into the foot of its wall, a parapet or the stones of an arch (465 of 4,217 pieces, by 3 cm or more) | The solids held the flat wall only; what stands proud of it was drawn and not known | The wall's foot, arch stones, parapets, their posts, corbels and carved wall signs are solids too, so every rule that places a thing keeps out of them | `build.py` `solid_room`, `signs.py` `solid`, `fittings.py` `corbel` |
| Hammers on their heads, carrots on their tips, saws on edge | A few of the game's pieces rest upright in their own files | They are laid: a quarter turn first, and the row says about which axis | `goods.py` `LAID` |
| A pile of cloth through the upright of a cabinet | The shelf was one top from side to side | It is two, one each side of the upright | `goods.py` `tops` |
| Plates hung across a window | Goods that hang did not ask what is on the wall | They keep off windows and their stones, corbels and whatever hangs there | `goods.py` `walls` |
| Posts of stairs that looked like loose rubble | A coursed sheet laid across a post 25 cm wide, and two posts a hand apart where parapets meet | Smooth stone with a foot, a collar and a pointed cap; one post where the middles cross | `shells.py` `newel`, `guard` |
| Slits between the staves of a barrel | Each stave was drawn a hair narrow | Staves meet; their tone tells them apart | `furniture.py` |
| The open hearth was a smooth box | One quad a side | Fourteen laid stones, no two alike, and heaped ash | `fittings.py` `firepit` |
| A table stood half under a stair that is walled in below | The stair's solid was only its sloping slab, so the hollow below counted as free floor | A stair walled in below is solid to the floor (`build.py`) |
| Nobody could walk up two houses' stairs, and no check said so until the stair was solid | Its foot stood 35 cm from a slanting wall; the way led under the flight, through its drawn side | `lite.rooms.stairs(clear=)` keeps a body's width up to the foot; a foot close to a wall has three open steps (`plan.FOOT`, `build.py`) |
| After a change to walls or stairs hundreds of pieces stood 3 cm to half a metre in stone | A room was fitted once and only asked for faults the check knows | `fuller.py --nudge` moves what goes over 3 cm into the drawn stone, `--heal` sets down anew or takes out what has a fault and hangs a wall left blank, `--more` adds what is then wanting |
| Three houses let a person in with his back in the stone foot of a wall, and four had a way 58 cm wide | The solids got the walls' stone feet and arches after the walker had last been run, and its result was cut off by `tail` | `build.landing` finds clear floor for the arrival; `programme.CLOSE` takes the foot or thins the parapet where a way is only a body wide; a low arch is 20 cm wider; `walk.py` and `walk.py --used` run after every change of a shell, their last line read |
