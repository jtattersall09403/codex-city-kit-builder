# Work log: rocks, cliffs and banks of Black Marsh

**At 90 or over: 0 of 7 countries.** Brief: `docs/briefs/rocks.md`.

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
| Shared sheet | turf, rubble, pebbles, hanging turf, ferns and weed, bark, wattle | one more pair for all seven; its colours are neutral and tinted by vertex colour |

## Progress

| Country | Stands at | Missing | Commit |
| --- | --- | --- | --- |
| rocks-mesa | 30 | method proved on a run, a corner, an end and boulders; cap, foot and the rest | first |
| banks-mud, rocks-black-coast, banks-river, rocks-root-bank, rocks-red-clay, rocks-ridge | 0 | everything | |
