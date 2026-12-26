# Ysan's insides: work log

At 90 or over: 7 of 7. Finished. The count is against the 90 per cent bar of `docs/when-to-stop.md`.

| Item | Per cent | What is missing | Commit |
|---|---|---|---|
| 1. Flooded stair and passage | 90 | | this one |
| 2. Sleepers' hall: figures, empty block, three lintels (6,970 triangles) | 90 | | this one |
| 3. Side cell with the reward's chest | 90 | | this one |
| 4. Dry upper chamber and the shaft's foot | 90 | | this one |
| 5. The two doors' inside halves | 90 | | this one |
| 6. The room in the giant's head | 90 | | this one |
| 7. Records, export, one reader sitting, handover | 90 | | this one |

## Choices, with reasons

- The hall's rooms are laid stone by stone on flat planes (`lay.py`). Tried first: `form.built`, 16,000 triangles a room against 7,000 allowed.
- The insides have a stone sheet of their own, YsaDeep. Tried first: YsaSea, whose thumb-wide holes read as spots at arm's length.
- The figures are lofted by hand from sections. Tried first: thinning a mass to 240 triangles, which lost the face.
- The dry side cell is where the place's reward stands, so the three lintels are over three ways worth taking.
- The head's shell belongs to the outside's files. The steps to the empty eye (`headroom.py`) are used, now that the shell has room for them.
- The divers laid boards of broken boats over the head's stone floor (`headroom.py`). The laid stones rise and dip by 5 cm, and furniture needs a level floor.
- The pottery and the chest in the drowned hall stand only on the two dry floors. Nothing loose is left in the water.

## The one reader sitting

A reader with no brief took the hall for a sunken temple with a dry chamber for offerings, and the head for a one-room home. Nothing was shown to stop a player.

- **Cured**: the stone sheet was smeared down the sloping edges of laid stones, worst in the shaft's stair. `lay.py` now runs the sheet on down the edge, in every room.
- **The head's shell**, as cured in the outside's files, was then checked from inside: no gap shows but the mouth and the eye (rays cast from seven views). The climb to the eye has steps of 0.3 m and at least 2.15 m of headroom.
- The basket and the rope stood where the steps go: they stand beside them now. The second bed is nearer the wall, clear of the steps' foot.

## The one check of 25 December

- Both of the head's pictures had been drawn bare. They are drawn with their furniture now, by its measured outlines.
- **Cured**: two pale steps among the dark ones; the board floor ended over a black gap at the mouth, and lies on a spar now; the loose things on the table are chosen by id (two cups, a cooked fish, a bone flute, opened oysters, a shell, raw amber); the drowned hall says why nothing loose lies in it.
- **Tried and dropped**: a second small table by a bed. No place in the room is free for it.
- **Readings**: two readers. The first called both finished cities less than good, so only its findings were taken. The second called the view out broken, for the open eye and the open mouth, and the view in basic, for the stand-in furniture and a gap that is closed since. The brief asks for both openings, and rays from five standing points find no other daylight. The lead is asked to rule on y36.

## The open space in the giant's mouth, 25 December

The divers' room is roofed, but it stands in the open world with its mouth to the shore, so it is held to the bar of a yard: dressing in at least .058 of a look, and at most .33 of the looks blank. `tools/open_space.py` is the measure, `inside/open.py` runs it here. The drowned hall is a cell of its own and holds no ground under the sky.

- **Before**: .029 to .052 dressed, .32 to .40 blank, by where the grid of people starts. Under the bar.
- **After**: .21 to .32 dressed, 0 to .12 blank. `inside/drying.py`: cloths behind both beds, kelp drying on three walls, and a cloth, net floats and kelp on cords tied from tooth to tooth. A test proves that nothing hangs in the way in, over the floor or over the steps.
- **Readings**: a reader who knew nothing called both views of the mouth broken, before and after, for dark slits in the palate and a loose slab on the tongue. Those are in the head's own model, the outside's. What it found in the new things is cured since: the cords' turns stood off the teeth, two pegs had no wall, and some kelp was as thin as a hair.

## The head's slits and slivers, 26 December

The head's own model, the haulway and the platform were given to this side for these faults.

- **The slits in the roof of the mouth** were no way out to the sky: rays from 21 standing points found no daylight through the stone, in the old model either. They were the near-black backing of the joints, up to 1.2% of what a player sees. `stone.lining` now lays stone 5 cm behind every face that looks into the mouth, the room or the eye. `tests/test_ysan_mouth.py` fails on the old model and passes on this one.
- **The slivers above the stair** were daylight: six specks beside the open eye in y41, where the wall ended in torn edges, and one sunlit stone seen through a gap in the wall. `stone.rim` lays a kerb of worn stones round the eye inside, and `stone.brow` lays one where it comes out through the hide. None is left.
- **The roof's folds** are of two or three stones each, butted with a small step. A first try with open joints was read as black slits again.
- **The floor** has no fresh pale slab among the dark ones.
- **The mat** at the throat is one hanging in round folds, drawn in where its cord goes round it. It was seven flat strips.
- **The cords on the teeth** (`life.headlife`) were square rings wider than the teeth. They follow each tooth's own outline.
- **The haulway** begins on the pier's paving. It ended two metres short.
- **The platform's solids** are its boards and its three beams, no more. Its posts go 3.4 m down: the outer one ended in the air over the water.
- **The walk** (`walked.py ysan`): no faults, for the first time.
- **Readings**: four readers who knew nothing, one after each round of cures, each shown only the pictures that had changed. The last to see the mouth (y43, y45, y46) called all three basic, with no slit or daylight. The last to see the eye found no sliver or gap either. It calls y41 basic and still calls y47 and y48 broken, for what shows outside through the eye: scales of the hide cut off in straight lines, and the angular edge of the brow. That is the head's old outside, and the brief asks for an open eye.

## Left at 90

- The figures' arms meet the chest in hard corners, and the lower jaw is a plain bar, seen from arm's length.
- Three figures stand twelve times, which the brief asks for.
- The doorways off the hall are black without a torch.
- Wide dark joints between the floor stones of the upper chamber and at the side cell's threshold.
- The opening over the empty block is burnt out to white in our pictures.
- The wall stones in the head's room are dark between the lamp and the mouth.

## What is seen through the open eye, 26 December

- **Cut scales:** the hide ran into the eye's hollow and was sliced there. The way through is now lined with courses of squared stone (`stone.passage`), from the room's edge to the kerb outside. The hide ends at that kerb.
- **Stretched stone:** `stone.unstretched` papers again every face whose picture is drawn out, square to itself, on the head and on the seated giant. From the 46 standing points outdoors .1% of the view was stretched stone; .01% is left, most of it carved bands and rubble.
- **Faces seen from behind:** the carved ring round the empty eye was an open shell. It is solid now.
- **y49's left edge:** the camera stood 44 cm inside the head's stone. It stands on the ground now.
- **The room's lantern:** its cord ended 6 cm under the ceiling. It goes into it now.
- **The raised block:** its ropes were square rings that stood clear of it and its weed hung in the air. Both lie on the stone.
- **Guards:** `tests/test_ysan_mouth.py` measures hide, stripes and backs from the stair and the eye, the ropes' distance from the block, and that no picture is taken from inside the head. The first two fail on the old models, the last on the old camera.
- **Readings:** three, each by a reader who knew nothing. The last still marks y47, y48, y49 and y51 broken and y41 basic. It names no cut hide. It calls the stone in y47 and y51 smeared; measured, no face there is drawn out by more than three to one.
