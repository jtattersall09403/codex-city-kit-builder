# Coldbrine Mine and Marshgate Watch: work log

At 90 or over: 6 of 6

(The six: Coldbrine's outside, its Hut, Mine, PanHouse and Shed, and Marshgate's outside.)

Per cent stands against 90, which is the mark for handing over. It is my own count. At their last reading the reader called 14 of the 45 pictures good and 31 basic, none broken.

| Item | Per cent | What is missing | Commit |
|---|---|---|---|
| 1. Key studies and both outlines | 90 | nothing known | this push |
| 2. The one layout, the road, the spots | 90 | nothing known | this push |
| 3. The hedge, gap, bridge, house | 90 | small marks, below | this push |
| 4. The pans | 90 | small marks, below | this push |
| 5. The yard | 90 | small marks, below | this push |
| 6. The mine | 90 | small marks, below | this push |
| 7. Outdoor spaces furnished | 90 | every space furnished, goods by id, 0 faults | this push |
| 8. Handover, both places | 90 | the lead's rulings on small marks, if any come | this push |

## Studies: money spent

None: 0 pictures, 0.00 dollars, both places.

## Choices, with reasons

- **The pans' east ends keep 6 metres from the road's middle.** Close to the road a walker looks down on them; further up the hill their floors would lie above his eye.
- **A second rock stands west of the road at (2, 14), 8 metres high.** The proposal does not name it. The sixth pan is narrowed to pass it, and the white pan ends at x -6.
- **The pans run from y 92 down to y 1**, about 12 metres each and the white one 15, so that the last wall stands over the yard and not in the hill.
- **The older shaft's mouth is at (-55, 31)**, a cut into the west slope. The hill is nowhere steep enough for a mouth without a cut.
- **An old stone well stands above the top pan** with a trough into it. The brine has to come in at the top, and the brief says that the place's well gave it.
- **The pit of the main shaft goes down to 7 centimetres over the water's height.** Its portal had 1.7 metres of headroom; a door wants 2.2. Lower still would put the world's water over its floor.
- **The long bar, the basket and the warden's seat stand 3.5 metres and more from the road's middle**, so that the road keeps its width and a metre and a half each side right up to the hedge.
- **The pans' far floors take their colour from one sheet of their own, `CbPans`.** A far model has no vertex colour in the game, and the seven tints are what is seen of this place from a distance.
- **`mend.py` runs last on every model.** It gives a second side to each face whose back a walker can see. That adds about 4 per cent of triangles.
- **The hearth in the wardens' house has a flame and no light of its own.** The lamp hangs 4.4 metres from it, and two lights stand 8.4 metres apart at the least.
- **The gallery is for the reader alone.** The plain cream shapes in the rooms mark where the game's own pieces go, since no game file may be here; `furnish.json` and `held.json` say what each is. The pictures for people are drawn on the game's side.
- **Each room's inside is cut into models of 6,000 triangles at the most** (`cutup.py`), without the faces that nobody can see from inside.
- **The fire basket's coals lie .66 metres across, bar to bar**, so that the smallest flame of the game stands on them all round.
- **The roofs, the two rocks and the floors are solid where they are drawn.** Each roof slope has its own tilted slabs and a house four walls and no lid; the blocks of the hollow and the older shaft are read from the rock as it was cut. `python kits/core/lite/walked.py coldbrine` finds 0 faults.
- **The hedge's ribs run from one trunk into another, and each trunk has a root straight under it.** So no end is free and no trunk hangs. The channel's pictures are taken with the sun low, when it lies in slats on the water.

## Left at 90

Small marks that the readers named. None is a hole, a missing side, a floating piece or something that stops a player.

- **The mine:** the walls are patched in squares where two rock pictures meet; rock pictures stretch over the largest facets; track pits read as post holes; the windlass has no crank; heaps of rock carry the crack picture; one stair's treads are hard to read; the crab's ring wall is smooth.
- **The pans:** the paving's outer edge is straight.
- **The pan-house:** the salt under the beams repeats and has a straight upper edge; the salt on the rims is thick and faceted; the rivets are flat; the hearth's bed is smooth with little ash; the chimney's outline is smooth; the vault bends in flats; the floor shows no trodden track.
- **The yard:** the ground carries no ruts, since the ground is the game's own; the props of the pan-house stand at one spacing.
- **The hedge:** from afar its top is even; the root arches are one kind, some with a hard bend; no wet band where roots stand in the water; its body shows between the sprays close to.
- **The wardens' stair:** its far rope runs into the leaves.
