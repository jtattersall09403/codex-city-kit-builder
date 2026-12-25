# Work log: rocks, cliffs and banks of Black Marsh

**At 90 or over: 7 of 7.** Brief: `docs/briefs/rocks.md`.

## Where each item stands

| Item | Per cent | Missing against 90 |
| --- | --- | --- |
| rocks-mesa | 90 | handed over; left at 90: outcrops a little soft, a stair's side plain, no damp line at the foot of its banks |
| banks-mud | 90 | handed over; left at 90: a smooth turf edge, crab holes without depth, the wattle's ends not turned back |
| rocks-black-coast | 90 | handed over; left at 90: no foam or wet edge on boulders where the sea meets them, stair treads a little even, the smooth turf edge |
| banks-river | 90 | handed over; left at 90: a smooth turf edge, the stair's head stands a little proud, the shore has no wet margin |
| rocks-root-bank | 90 | handed over; left at 90: the side roots of the arch end in plain points; a smooth turf edge between its tufts, corners of the Held Rock too straight, small stones by the water all alike |
| rocks-red-clay | 90 | handed over; left at 90: the sheet comes round again on its 3 m bank, a smooth turf edge between its tufts, streaks where the cliff bends in |
| rocks-ridge | 90 | handed over; left at 90: a smooth turf edge between its tufts, two dark slots on the long slope, stair treads a little even |

## The rules that bind this work, checked again before each hand-over

1. A player knows the country from the rock alone. No two kits may be taken for each other in one light.
2. Looks first; cost is met by Skyrim's methods and never by a plainer thing. Small boulder 60 to 260 triangles, big one to 900, run or outcrop to 1,500, landmark to 4,000.
3. One pair of 2048 sheets a country, and one pair shared by all seven. 450 to 650 texture pixels a metre. A far model for anything over 7 metres.
4. Count each piece with `kits/core/lite/cost.py` before the next one is made. Read `docs/cost.md` again when main changes it.
5. No flat face of one colour, no noise in place of form: rock breaks along beds and joints.
6. No long bake. A step takes seconds or a few minutes.
7. Collision by convex hulls that follow the shape, no lip that catches a walker, no crack where a body sticks. A face over 3 metres has ledges for a hand and a foot.
8. A run's two ends have one outline; any two pieces meet at any turn up to 20 degrees with no gap and no floating foot. No two neighbours alike.
9. No step over 0.4 metre. Every piece says its `seat`.
10. Nothing Nordic, no snow, no frost, no grey tundra stone. No game or mod file, no picture from the game, no private name or detail.
11. No water, no tree, no Hist tree, no plant from earth. A plant's spot is `grows`. Turf, moss, fern and root of the rock's own surface are ours.
12. One mesh, one writer, one packer, one shade, one viewer: `kits/core/lite`. Extensions go in the shared files with a test, on main, in a small commit of their own.
13. Tsonac's boulders serve the Arnesian river country and are not made again.
14. Never force-push. Fetch before every push. One line on the pull request at every push. Messages signed [lead] are read at every push.
15. Each kit is in `kits/register.json` in the commit of its first good piece. Each hand-over has its row, its pieces, its sheet pair, `use.md` with three pictures, and one clean picture of every piece in use, read once by a stranger; `python tools/handover.py check rocks` passes.
16. One sitting by a reader with no brief a country; cure what is broken, basic, stops a player or breaks a rule; the rest is "left at 90".

## What each country's rock is, in words, before modelling

* **Mesa (chalk and hard limestone).** Breaks along level beds and upright joints into blocks; whole columns fall, and leave a fresh pale scar with a square corner. A hard cap stands out over soft chalk that crumbles back. At the foot lies a white fan of small sharp pieces with a few whole blocks on it. Water runs over the lip and leaves dark streaks below it; sheltered faces stay clean and yellow.
* **Mud banks.** No joints. The tide cuts a small step at each stand of the water, the lower half shines, the upper half dries and cracks. Roots stand out where the mud has gone.
* **Black coast.** Dark, hard, upright pillars and square ribs; the sea opens the joints into gullies and cuts a shelf at the tide line. Below that line it is black, with weed and barnacles; above it, grey-green with pale lichen.
* **River banks.** Layers of silt, sand and pebbles, cut straight and undercut on the outside of a bend, turf hanging over the top. Low gravel on the inside. The stone in the bed is dark and water-worn.
* **Root banks.** Dark earth and soft stone held by living roots as thick as a leg, which run down the face, fork and go in again. Wet, moss on every shelf, fern under every overhang.
* **Red clay.** No blocks. Rain cuts flutes that join as they go down; a harder red band stands out and throws a shadow; the foot is a smooth fan, the top edge breaks off in slumps.
* **Ridge.** Beds of grey rock tipped up: the broken ends make a steep, stepped side, the bed's own face a long smooth slope. Lichen in pale and orange patches.

## Decisions

| What | Decision | Why |
| --- | --- | --- |
| Two sculptors | `lite/cliff.py` beside `lite/rock.py` | `carve` makes a lump and cannot give two ends one outline; what others made with it must not change |
| Beds | belong to the country and not to the piece | they run on from piece to piece |
| Joins | one end outline, and a lap of 0.5 m behind it | shut at any turn to 20 degrees without a joint piece |
| Corners | 60 degrees, out and in | with 20 degrees at each end one corner covers 20 to 100 |
| Arches, pinnacles, sod, root arch | made, though the brief names no such part | the studies show them, and each tells its country at a glance |
| Landmark | 5,800 to 14,100 triangles, with a ledge wide enough to walk that winds to a lookout at 10 to 13 m | `docs/cost.md` now lets the few great things carry more; the tip above the lookout stays slender, as the studies draw it |
| Ways up are walked by a test | `cities/rocks/walk.py` finds floors, headroom and steps over the solids alone; `tests/test_rocks.py` keeps it so | the first solids filled the space over every ledge and half of the steps, which no picture shows |
| Mesa cap | a second rock, 1.9 m thick, a metre out | the study: the dark cap is what makes the mesa |
| The ramp | climbs along the bank's face, not into it | it is how feet wear a way, and it needs no cut in the place's own ground |
| Two grounds on one sheet | the river's soil and its black stone share one pair | one pair a country |
| The fall is drawn dry | no stand-in for its water | water is not ours, and a stranger took the strips for a broken piece |
| Studies | seven taken from the lead, 0.357 dollars; this session has no Fal tools and asked for none | `cities/rocks/studies` |
| Pictures of the large pieces | wide views of each stretch, chosen by the code until every large piece stands in one | a sheet of loose pieces on a lawn showed their open backs, which no place shows |
| One picture on a long face | between its ends a piece moves its sheet along the beds | one mark came again every 8 metres |
| Shared sheet | turf, rubble, pebbles, hanging turf, ferns and weed, bark, wattle | one more pair for all seven; its colours are neutral and tinted by vertex colour |

## The seven side by side

One light, one eye, the same piece of each where it has one, and no two alike: chalk in square joints, brown mud, black pillars, banded silt, roots over mossed rock, red fluted clay, grey beds tipped one way.

![The seven side by side](../pictures/seven.jpg)

## Each part, in every country that has it

Stands at, after each country's one cold reading and its round of cures. The commit is the one this line stands in.

| Part | mesa | mud | coast | river | root | clay | ridge | Missing against 90 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cliff runs | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: the sheet comes round again on a very long face |
| Corners and ends | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: streaks in the sheet at an inner bend |
| Caps | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: a smooth turf edge between its tufts |
| Foot: scree, slab, talus | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: little fine rubble between the large blocks |
| Outcrops | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: a little soft in mesa |
| Boulders | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: no wet edge where water meets them |
| Slab and ledge | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: plain sides |
| Banks | 90 | 90 | 90 | 90 | 90 | 90 | 90 | left at 90: a smooth turf edge; no wet margin on the shore |
| Held banks | 90 | 90 | 90 | 90 | 90 | 90 | 90 | left at 90: the wattle's ends are not turned back |
| Ways up | 90 | 90 | 90 | 90 | 90 | 90 | 90 | left at 90: treads a little even; a plain side on the cut stair |
| Landmark | 90 | none | 90 | 90 | 90 | 90 | 90 | left at 90: corners too straight on the Held Rock |
| Hollow | 90 | none | 90 | 90 | 90 | 90 | 90 | none known |

Left out, because the country has none: mud has no cliff, cap, scree, outcrop, boulder, slab, hollow, laid stone or landmark; red clay has no laid stone.

## What others have

* **tsonac-rocks**: ten rocks and five wall panels, 258 to 1,500 triangles, one sheet; looked at in the game's own light (gallery r22). Sound; its boulders serve the Arnesian river country and are not made again.
* **Highwater** has one cave and carved lily stone, **Ysan** a giant and quarried blocks: both belong to one place. Neither is a country's rock, and nothing of theirs is copied.
