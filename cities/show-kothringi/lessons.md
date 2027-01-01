# Lessons of the Kothringi lane

| Date | Problem | What failed | What worked | File and function |
|---|---|---|---|---|
| 2026-12-30 | Glass beads in a wall read as floating, in four sittings | Setting them on the planned face; deeper; each in a cobble of its own | Pressing them into the triangles that were built, and drawing a pattern with them | `ko_stone.bead_on`, `ko_stone.beads` |
| 2026-12-30 | A fieldstone wall reads as crazy paving | Even stones, thin joints, relief under 2 cm in the sheet | Uneven sizes (`even=1`), joints 6 cm deep and nearly black, faces that swell and lean 4.5 cm, `depth=1`; and a real stone standing out here and there | `ko_paint.FIELD`, `ko_base.stick` |
| 2026-12-30 | A thatched dome shows a step from eave to crown | Two lengths laid edge to edge | Each length laps the next by a degree and lies 12 mm over it | `ko_stone.dome` |
| 2026-12-30 | A broken roof looks cut with a knife | Three large missing sectors | Twelve-degree sectors, each with its own height, the poles left standing | `hill.HGONE` |
| 2026-12-30 | A lamp hung in the air though its arm was built | Two scenes gave one name to two models: the first one won | A name of its own for each model | `site_.piece` |
| 2026-12-30 | A lashing went through the wood | One loop round post and lintel | Turns round the lintel on both sides, and round the post's head | `ko_gear.prop` |
| 2026-12-30 | Creepers on a bank stood off it like curtains | Climbers laid one beside another | Rock of every size, roots that hug the slope, a short spill from the brow | `under.bank` |
| 2026-12-30 | A figure's face could not be read | More triangles on speckled granite | A calm sheet, the head cut at 7.5 mm, hollows darkened from the solid | `ko_carve` |
| 2026-12-30 | `the walk: not made` at each hand-over check | `land.npz` with `height` only | `z` beside it: the walk reads that name | `build.records` |
| 2026-12-30 | A name decides what a check takes a model for | `DoorReed` was a plant, `DoorHide` a thing to take, `Kiln2` a fire without a fire | Plain names: `DoorFlap`, `KilnCold` | `build.py` |
| 2026-12-30 | A window in the gallery was half blind | Moving the camera, wider openings, a darker shaft behind | Joints of the five lengths only where no opening is cut: one ran through the window | `under.models` |
| 2026-12-30 | A round of small additions to every room moved no score | Doing it twice | One picture opened at full size, its one real fault found at its root | `bench/ask.txt` |
| 2027-01-01 | A stone wall is one flat sheet up close | Single stones stuck on it; a deeper painted joint | Its own sheet cut into a mesh: a ring of corners and a middle on each stone, joints between (`relief.tile`, `relief.lay`) | `kits/core/lite/relief.py` |
| 2027-01-01 | Relief read as torn shards and streaks at arm's length | Joints 13 cm deep, six corners to a stone, the sheet's grain drawn out over their sides | Half the depth, a corner every 10 cm of edge, and for rock a picture that runs on down each step (`wears=`) | `relief.lay(scale=, wears=)` |
| 2027-01-01 | Rock in the mine and the cave read as smeared | More blocks and ledges; a deeper relief of the same scan | Another scan with cracks in it (`marble_cliff_03`), painted at full contrast: look at all of them side by side first | `ko_paint.rock` |
| 2027-01-01 | A carved figure stayed a mannequin in the dark | More triangles; a deeper fold | Hollows of the fine work darkened in the sheet itself, as candle soot does | `ko_sculpt.granite` |
| 2027-01-01 | An edit during a build broke the build | Waiting | The build runs in a worktree of the last commit | `bench/full.sh` |
| 2027-01-01 | One picture of one room took two minutes | More processes, until the memory ran out | A model is made when it is first asked for: 24 seconds | `site_.Made` |
| 2027-01-01 | Walls read as smeared and torn in every room, in three readings | Half the depth; more corners to a stone | Sides of 50 degrees at most (a quarter of the painted depth), and no sliding of a picture whose joints are painted on it | `ko_base.skin` |
| 2027-01-01 | Rock in the mine: first a smeared sheet, then a stack of boards | Relief of a rock scan; slabs laid in beds | Lengths of wall carved as solids with beds and joints (`lite/rock.carve`), five of them, bent to the gallery: half the triangles of the slabs | `lite/rockwall.py` |
| 2027-01-01 | New pieces never showed in the rooms' pictures | Looking for a fault in the pieces | `rec.py` writes the rooms' records, `build.py` does not: both in every build | `bench/full.sh` |
| 2027-01-01 | Small striped tabs on far walls | Blaming the relief | A stone in a wall looks outward with its head: its picture is laid by the face's own sides, not by x and y | `ko_base.chips` |
| 2027-01-01 | Chimes hung at head height across the gallery | | The bar at 2.74 m, the longest tube .58: nothing under 1.9 m in a way | `under.gallery` |
| 2027-01-01 | Walls read as paper, whatever was done to their sheet | Relief of the painted sheet, at three depths | Every stone a body, laid out by plan and built (`lite/fieldwall.py`); joints narrow, corners barely worn | `ko_base.skin` |
| 2027-01-01 | A statue stayed blurred | Deeper folds, darker hollows | The slab behind it had most of the sheet: it is carved rock now, and the figure has the sheet to itself | `under.carved` |
| 2027-01-01 | Dressed stone beside a candle broke into black and white streaks | Darker and lighter stones | A calmer sheet: half the grain's depth, half the pits | `ko_paint.PLAIN` |
