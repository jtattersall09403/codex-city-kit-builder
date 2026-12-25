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

Last checked: 25 December 2026, before the hand-over.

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

## Studies

Five pictures, 0.307 dollars of 0.50; three pictures left unused. What each asked for and what still falls short is in [the hand-over](../handover.md).

## Left at 90

- **Cliffs and land**: small triangles of turf show at the foot of the rock; the cut edge of the road is too straight in places.
- **Quay and shed**: the slip timbers stop just short of the rollers; the mud panels are plain.
- **Thatch**: the lips of the courses are even, seen close.
- **Beams**: the adze marks repeat at one step along the longest ties, and the beam beside each stair opening ends in a plain cut.
- **Racks**: the swords and spears hang in one pose, as an issue rack does; the blades look dull in the preview's light.
- **Floors**: clean, with no worn track where people walk or drill, and wide stretches stay open in the lofts.
- **Lanterns**: the panes and the base are blank white in the preview; the game's own lamp is meant to stand there.
- **Arches between the rooms**: the inside face is flat beside the deep-cut ring.
- **Beds**: the drop of a blanket is straight, with no hem.
