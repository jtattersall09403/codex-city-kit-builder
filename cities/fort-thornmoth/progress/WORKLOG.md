# Fort Thornmoth: work log

At 90 or over: 6 of 6

(The outside and each of the five rooms.) Begun from `52fcc431` with `origin/main` merged. Pictures of every part: [seen](seen); older stages: [pictures](pictures). What our side needs: [the hand-over](../handover.md).

| # | Item | Per cent | What is missing, small faults only | Commit |
| --- | --- | --- | --- | --- |
| 1 | Own folder, the fort of 52fcc431 exported whole, eight stands drawn | 92 | nothing known | this one |
| 2 | River side: bluff, stair, gate, quay, shed | 90 | the crag is lower and less broken than in the study | this one |
| 3 | Walls, towers, two gates, the room over the east gate | 90 | the wall is more even than in the study | this one |
| 4 | The court and the four ranges | 90 | plain mud panels on the drill side | this one |
| 5 | The five rooms | 90 | floors show little wear | this one |
| 6 | Every outdoor space dressed | 90 | nothing known | this one |
| 7 | Hand-over | 90 | our side's intake | this one |

## The rules that bind this work

Checked again before every hand-over; the date of the last check stands at the foot of the list.

**The line**
- [x] Mine: the box x -292 to -176, y -92 to 24, and `cities/fort-thornmoth/`. Nothing in `cities/thorn/` changes. A Thorn function that must change is copied here.
- [x] A cure in `kits/core` is a small commit of its own on `main`.
- [x] The wall's outer foot x -265 to -225, y -55 to -15; the yard at 10.29; the outlines, floors and door ids of the four ranges; the road's line; the quay about 1.45; the mooring near (-181.5, -19.6). None of them moves.
- [x] A cart goes the whole road: 3.0 clear, no step in it.
- [x] Every spot of `fort-toll`, `fort-cells`, `fort-services`, `fort-road`, `fort-jetty`, `fort-garrison` keeps its id. New slot: `MothCaptain.gate.door`.
- [x] Models `ARGFtm...` in `Argonia\Thornmoth`; draft in `cities/fort-thornmoth/draft`.

**What may be used**
- [x] Levels a, b and c are shared. d: `imperial-frontier` parts, with the fort's own sheets. e: nobody else's. Gideon's towers, gates and wall are not copied.
- [x] Every Hist and every loose thing a player takes is held, never made. Furniture: the table first, and `made` says what was tried.
- [x] No game or mod file, no picture from the game, no private name or detail: the repository is public.
- [x] No emblem, no lettering, no banner of ours: `reservations.json` says where the garrison's hangs. No sign. No invented people.
- [x] Nothing Nordic (crossed gable boards, stacked steep roofs, knotwork, antlers, round shields).
- [x] Nothing moves: hoist, boat and water stand still.
- [x] Flames are rows of `fires`; plants from earth are rows of `plants`; only climbers are modelled.

**Cost**
- [x] Looks first. The outside under 150,000 triangles, 12 sheets of which at most 6 its own, 12 lamps, each door leaf on one sheet (the lead's figures on the pull request, which took the place of 60,000 and 4); one model 6,000 triangles and 9 sheets; a far model for every piece over 7 m.
- [x] `cost.py` on each piece before the next, and on the whole before each push. Lights 8.4 m apart or more, 6 to a spot, 4 to a shape.
- [x] No long bakes.

**Form**
- [x] Three masons to be read: the Legion's squared stone with tile courses, the settlers' rough patching, the Argonians' reed, rope, bone and mud.
- [x] Deep reveals, voussoirs, worn thresholds, hinges, drains with their stain, moss where water runs. Every wall foot meets rock, rubble or growth.
- [x] Each door is one design with its building and has its partner inside.
- [x] Things are placed by finding the free space from the real triangles first. Walks, stairs and doors stay clear.
- [x] One side: no back to be seen. Closed is closed.
- [x] Rooms: each gives the player something to do, learn or take; aim at the middle of "How full a room is".

**Working**
- [x] Fetch before every push; never force. One line on the pull request at every push, and `[lead]` messages read and acted on.
- [x] Stop: `docs/when-to-stop.md`, one sitting by a reader who is told nothing; the rest under "left at 90".

Last checked: 25 December 2026, evening, before the second hand-over.

## Choices of my own

| Choice | Why |
| --- | --- |
| Reed, mats, cord and mud brick are one sheet of the fort's own (`reed`), and timber another (`spar`), both by the shared recipes `sheets/fibre.py` and `sheets/wood.py` | The owner, on seeing the first quay: the timber and thatch needed the shared approaches. They were Thorn's older sheets, and poles had the grain running round them |
| `build/carpentry.py`: split boards pegged side by side, poles with their grain along them and rings at the cut, a reed roof laid in courses with a ragged lip, upright reed bound with withies | The ways are Highwater's planks, Gideon's thatchers and `lite/craft.py`; the sections and the hooped roof are the fort's |
| Own sheets: `bond, court, reed, spar`; Thorn's `wood` is no longer used. `rock` is offered to every kit of this river | One timber in the whole fort; six is the limit |
| The bluff is a few long bedded outcrops that break out of the hill, with the land laid to them, and fallen blocks at their feet | Single rocks read as rocks on a lawn and cost 36,000 triangles; one cut face read as a quarry |
| The reed hive stands on the north-east tower, beside the toll | It is the fort's outline from the river and from Thorn, as in the study |
| The captain's house and the room over the gate are one cell, joined inside by a passage in the wall, and `MothCaptain.gate.door` leads to the wall walk | The captain sleeps over the road and need not cross the yard |
| Every dressed block shows one stone of the sheet (`masons.onestone`) | A block with painted joints across it read as wallpaper |
| Leaf-shaped shields | Round ones are Nordic by the brief's ruling |
| The mended bay follows the line of the lost vault, its poles let into the ribs | Straight poles went through the ribs |
| The smithy's picture is drawn with more exposure | The forge stands in deep shade under its roof; the game's own fire lights it |
| Creepers root on the outer lip of the wall | Rooted behind it, they hung over the walk in the way |

## Round of 25 December, evening: solids, doors, built-in pieces

**1. Eight pieces whose solid was broader than what is drawn.** `walked.py fort-thornmoth` on the export of 7a2c6ab3 found the eight named, and a ninth: a foot fell through at the mended tower. Each was cut in section at a quarter, a half and three quarters of its length, solids over drawn faces. Now: 8,715 walked points outside, 0 faults; 1,644 in the four cells, 0 faults.

| Piece | Cause | Cure, in its maker |
| --- | --- | --- |
| CliffToll, CliffShoreN, CliffCragN, CragNW, CragS, TollS | a few broad hulls laid over a whole run of broken rock | `rockface.py`: `collide.follow` lays the solids under the drawn faces, patch by patch |
| BoatShed | one box over the open slip, one round the skiff and one round the sawhorses | `river.py`: the slip has no box; skiff, windlass and sawhorse each their own |
| Mending | one box over a heap with gaps in it | `yard.py`: each block, tile pile and basket is solid by itself |
| TowerBroken | a solid of no height, and one hull over many crown stones | `crown.py`: such a solid is skipped, each stone has its own |

The same fault was in the shared code: `kits/core/lite/cliff.py` made broad hulls for every country of rock, and `cities/rocks/parts.py` for its fallen stones. Cured there with `follow` and a test, as a commit of its own on `main` (12935beb). Of about 40 faulty pieces a country a handful is left, in overhangs and hollows: banks-river Run10High, Scree10 and Landmark, black-coast Landmark, red-clay Hollow, a step of StepsBank15. **`export/rocks` was made before this cure.** It is the rocks' own hand-over, so I left it: it wants a rebuild with `cities/rocks/build.py`; no drawn face moved.

**A second fault, under the first.** Drawing the cured toll rock from its road showed what the broad solids had covered: the crest ended in the air, .3 to 1 m over the grass, and behind TollS lay a slit a person falls into. A face is drawn from one side, so from the hill the rock was a hole. `rockface.py` now gives each rock its back and its two ends, down into the ground, and the crests of TollS, ShoreS and ShoreN reach back to the hill (`top` in `bluff.py`); the hill itself is untouched. `backs.py` is the check: it looks from 2 m steps over the open ground for rock seen from behind. Before, CragS 81 m2, TollS 36, CragSW 32, Toll 24, River 18; now under .6 m2 on any, slivers. It saved 1,100 triangles, because `faces.repair` has fewer faces to draw on both sides. The solids leave the buried back out, and a long rock may have more of them (three a metre). The stakes east of the gate had square blocks a foot could stand on from the new crest: they lean and come to a point now, as the poles do.

The walk then found four smaller ones of the same kind: ends of CragNW, CragSW and CragS, and the fallen stones (`rocks.py`), whose solids now come from the shared `collide.follow` too. `bluff.py` levels a lone spike of turf where it stood through a rock. `test_no_rock_ends_in_the_air` holds all of it.

**2. Two tests that left the fort out.** `buildings.py` writes `cities/fort-thornmoth/buildings.json` in Thorn's own form, with all nine outside doors, the captain's from where its leaf hangs. `tests/test_fort_thornmoth.py` asks Thorn's two questions of the fort's own files: every outside door opens on one room, and every room (and yard) is furnished without a fault against today's table. The table the rooms name is checked too, so an older one fails. Nothing in `cities/thorn/` changed: that branch's session has said it takes its own two tests.

**3. Nothing is bare by its use.** New pieces in `interior/joinery.py`, all in the table and in the furnishing rows:

| Piece | Where |
| --- | --- |
| `fort hearth`, `fort narrow hearth`, each with its fire | one in every house: the watch's mess, the captain's office, the lofts of the arms store and the bond |
| `fort cask rack` (casks below, sacks and blankets above) | arms store, bond, over the gate |
| `fort shield stand` | arms store; two on the captain's drill floor |
| `fort pike stand` under its strip of mat | toll and west gate |
| `fort oar rack` | the quay |
| `Flue`, a chimney with its smoke | over each of the four hearths |

| Room | Floor covered, before and now (middle of its kind; barest tenth) | Walls used |
| --- | --- | --- |
| MothArms | 17, 22 (20; 16) | 48, 57 (62; 46) |
| MothBarracks | 28, 29 (24; 21) | 53, 56 (66; 49) |
| MothBond | 16, 18 (23; 17) | 49, 54 (65; 53) |
| MothCaptain | 15, 18 (23; 17) | 50, 57 (65; 53) |

Decisions:
- **No rack stands on the wall walk.** It is .75 m clear between battlement and coping. Its shields, spears, coils and mat already hang flat behind the battlement.
- **The walls stay under the middle.** What is left is doors, windows, stairs and the ways to them; a further piece took somebody's place to stand.
- **The swords in the issue racks are ours** and nobody can take them: an iron bar is locked through the guards, and the rooms' `fixed` says so. Loose ones lie on the counter and the bench as held goods.
- **The bench at the west gate** moved south beside the guard's supper barrel, to give the pikes the level ground.
- **Fewer stones beside the roads** (one draw in six, not one in three): they paid for the chimneys and the yards' pieces.

**4. Strangers' readings.** Six readers, each new, with only the message of `handover.py reader`. The first called 19 of 36 pictures basic or broken; cured from it: the back of each firebox showed a wall post through it, the mantel had an open seam, the loft rail had no lower rail, the oars were flat boards, the firewood was one repeated bundle, the dressed stones had no chips, and the loft of the arms store was bare (a table, a basket, a crate and a mat stand there now).

The second called the oar rack broken for half an arch over it. The arch is the river gate's, at the foot of the stair; from the quay the stair's own parapet stands before it. It is whole from the stair (`seen/gatefoot.jpg`). The oars' blades were also laid by hand, against the rule of solved materials; they are cut from the library's board now.

The third found the river stair itself broken: its treads were laid over the joints of the stone sheet, so black joints ran across them drawn out, and tread and riser were one fold. `masons.steps` now gives each half of a tread one stone and each step a lip over its riser: river stair, water steps, court stair and gate steps alike. The coping in `masons.revet` follows the wall's slope with one course of the sheet's stones, so its joints run over edge and top, and the stair's west wall ends at the gate, with its cap under the brackets it ran into.

The fourth saw water between the treads of the water steps, a drain frame that stood off its opening, and two boulders over the stair wall with grass under them. The risers now run behind the lip and below the tread, the lowest step lies clear under water (it lay in the water's own plane), the frame is closed to the wall and the boulders are bedded. It also read the level courses beside the stair as sheared; that is the steep look down, so the picture is drawn from higher up.

The fifth found nothing broken, but three in a row took the oars for brooms; the blades are flat now, with broad grain and an end limed red, and the sixth names them oars.

Ten pictures still stand as basic: `court`, `mending`, `tollbank`, `tollside`, `tollface`, `tollsface`, `shore`, `MothBond_hearth`, `oars` and `gatefoot`. They are written with their findings in `draft/seen.json`; the main ones are under "Left at 90". They were not taken further: the round was for the solids, the tests and the built-in pieces, and the fort has 280 triangles left for the rest.

**5. The ten faults read on the export of 7a2c6ab3, settled on 25 December.** Each was tested on the drawn triangles of the built scene (edges through faces, and rays from where a person stands) before and after.

| Fault | What it was | Now |
| --- | --- | --- |
| Toll: the two roofs meet, roots in both | not so: 0 crossings, the roofs are half a metre apart | as it was |
| Toll: the north bowl in the booth | true | the booth stands 0.9 m north, the bowl 1 m nearer the gate, clear of booth, gate and root: 0 crossings |
| Gate and wall: sky through slits | true: a walled-up hole ended on the line of its wall, and a surround stood 4 to 10 cm off it | the filling laps the wall by 4 cm (`fill`), and an opening's reveal begins at its surround's face (`opening`, `proud`): 0 of 41,766 rays |
| Muster roof: posts through the thatch | true | lower post heads, narrower lashings, a thicker first course: 0 of 688 parts bare |
| Forge: the neighbours' roofs in its roof | true | its roof ends on its posts (`leanto`, `verge`) and the two eaves stop short there: 0 crossings |
| Walk: struts in the air and in the gate's opening | true | each springs from the face of the wall or gatehouse, none over the opening |
| Hitching rail: no first post | true, in every `rail` | the first post stands |
| Smeared stone in the gate and the forge | not so: no stone face is drawn out more than two to one | as it was |
| The bowl's far side not drawn | not so: the bowl is closed | as it was |
| The niche open behind | not so: 0 of 7,520 rays | as it was |

## Studies

Five pictures, 0.307 dollars of 0.50; three pictures left unused. What each asked for and what still falls short is in [the hand-over](../handover.md).

## Left at 90

- **Cliffs and land**: small triangles of turf show at the foot of the rock; the ledges have knife-straight lips, and the long toll rock has one flat top; the shore has no mud or wet edge; the cut edge of the road is too straight in places.
- **River gate**: seen from above, its cover tiles are folded strips and its window arches show their corners.
- **Quay**: the oar rack has no tie rail, and the right half of its yard is open paving.
- **Yards**: the drying fish are all alike and have no fins; the mender's stones have straight edges and little dust lies round them.
- **Loft of the bond**: the paper is a flat cut-out and the scrolls repeat.
- **Quay and shed**: the slip timbers stop just short of the rollers; the mud panels are plain.
- **Thatch**: the lips of the courses are even, seen close.
- **Beams**: the adze marks repeat at one step along the longest ties, and the beam beside each stair opening ends in a plain cut.
- **Racks**: the swords and spears hang in one pose, as an issue rack does; the blades look dull in the preview's light.
- **Floors**: clean, with no worn track where people walk or drill, and wide stretches stay open in the lofts.
- **Lanterns**: the panes and the base are blank white in the preview; the game's own lamp is meant to stand there.
- **Arches between the rooms**: the inside face is flat beside the deep-cut ring.
- **Beds**: the drop of a blanket is straight, with no hem.
