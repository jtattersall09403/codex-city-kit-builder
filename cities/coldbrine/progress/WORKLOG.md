# Coldbrine Mine and Marshgate Watch: work log

At 90 or over: 6 of 6

(The six: Coldbrine's outside, its Hut, Mine, PanHouse and Shed, and Marshgate's outside.)

Per cent stands against 90, which is the mark for handing over. It is my own count. At their last reading the readers called 14 of the 51 pictures of both places good and 37 basic, none broken.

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
- **The gallery is for the reader alone.** The plain cream shapes in the rooms mark where the game's own pieces go, since no game file may be here; what the kit makes itself is drawn as it is; `furnish.json` and `held.json` say what each is. The pictures for people are drawn on the game's side.
- **Each room's inside is cut into models of 6,000 triangles at the most** (`cutup.py`), without the faces that nobody can see from inside.
- **The fire basket's coals lie .66 metres across, bar to bar**, so that the smallest flame of the game stands on them all round.
- **The roofs, the two rocks and the floors are solid where they are drawn.** Each roof slope has its own tilted slabs and a house four walls and no lid; the blocks of the hollow and the older shaft are read from the rock as it was cut. `python kits/core/lite/walked.py coldbrine` finds 0 faults.
- **The older shaft's rock was solid where nothing is drawn**, over a notch of 0.2 square metres, 0.7 metres up. Its blocks were read from the field that the rock is cut from, and the notch was cut afterwards. They are now read from the drawn triangles, by `columns` in `kits/core/lite/collide.py`, and so are the hollow's. The same check then found and we cured: the headframe's coaming and floor (`yard.py`), and the bed and roots of the hedge, whose blocks stood out past the curve (`hedge.py`, both places' walk).
- **The well's lid stays solid at 0.6 metres.** Water is drawn under it. Opened, it is a pit that a player cannot climb out of. So the solid there is meant.
- **The walk takes a place's own `LAND.npz` as the ground when it has one.** Before, it took `heights.json`, the ground before the digging, which fills every pit and hollow, so what stands in them was never walked.
- **No room is passed as bare by its use** (the owner, 25 December). The pan-house covered 10 per cent of its open floor and 27 of its walls; Skyrim's works cover 24 and 59, and 90 per cent of that is the mark. It now covers 22 and 72, the six pans left out of both sides of the sum. It got what a salt works has: a rack of draining cones over a gutter, a bench with moulds, a two-part bin, a settling vat, tubs under the drying shelves, a crib of the night's wood, and a corner to eat in under the loft. The hut (33 and 75), the shed (35 and 85) and the wardens' house (27) were over their marks and got nothing.
- **The mine got a bin at the landing, a bench at the face and timber at the bend**, and no more. The table has no figure for a mine. Most of its 380 square metres is water and broken rock; the walled gallery stays open because the nine get up there, and the lair because the crab needs it.
- **Seven pieces are the kit's own** (`joinery.py`): the table has shut casks, dining boards and herb frames, and nothing that holds wet or loose salt. Three also stand outside: wood by the pan-house, props by the shaft, tubs at the white pan. No study was bought for them: the rooms' own pictures already fix the timber, the iron and the salt, and the pieces are the plain gear of any open-pan works.
- **What two fresh readers of the new pictures found, and we cured:** loose salt lay in rods and lids; the props ran together; the shaft's paving hung open at the stair's head (it was so before); the salt lamp read as a block of wood, because a thumb's breadth of the rock picture was drawn over it; the salt seams and the crust under the beams ended in cut faces; the ash before the fires was a blank pale sheet.
- **The mine's ledges are rock.** Any level facet took the floor's material, so grey slabs lay in the wall. Floor is now what joins facet to facet over more than 4 square metres.
- **Salt seams grow on the rock.** They were one shelf at one radius, so they stood off the wall in hollows and showed as loose shards where the rock had swallowed them. Every row of the crust is now laid on the rock at its own height; it breaks off where the water found no hold, and ends where a line comes down to the floor.
- **No floor beside the steps.** The cut floor under the mine's stair showed through the treads in the floor's material. It is rock there now.
- **No squares in the rock salt.** The sheet `CbSalt` stamped 2,600 square steps, each a fifth lighter or darker than its neighbours, so every wall looked pasted together from scraps. A step now shows by its edge alone, and is half the size. This was the cause of what four readers had named "patches in squares".
- **The picture on the mine's rock breaks along an edge of the rock** (`calm` in `salt.lay`), since a facet asks its neighbours which side the picture comes from.
- **The edge of the mine's floor runs clean.** Single facets of rock lay on the floor like flaps, and teeth of floor stood in the rock. A facet now goes with its neighbours.
- **No thin blades in the mine's rock** (`dulled`). Cutting it down to few facets left fins that hung from the wall like loose boards; such points go back among their neighbours.
- **The view of the crab's lair stands further west,** so that it shows the ring, both ways in and the walled door.
- **Pit props crack, they do not bend** (`cracked`). They were swept along a curve, and every reader called them rubber. Each is now two straight lengths that meet in a torn break.
- **The ring in the crab's lair stands clear of the floor all round.** One side was so low that the floor came through it.
- **Crumbled rock lies along the foot of the mine's walls,** where the floor meets them. Every reader had missed it.
- **Loose stones lie a tenth of their size deeper.** They were set by the floor as it was cut, and the drawn floor lies a little under that.
- **The stack of props has its bearers near its ends,** and the barrow boards stop short of it.
- **Floor is only what lies level with the floor round it.** Lumps that stand up from it keep their rock on top.
- **The rubble keeps its throw** (`THROW`). The crust has its own dice now, and a second throw left a slab with a dead straight edge in the older shaft.
- **The view from the old opening stands 0.8 m further out,** where a player leans to look. From behind, the sides of the opening filled the picture at arm's length.
- **The loft's lamp stands 12 mm down,** since the boards under it lie a few millimetres uneven and light showed beneath it.
- **The loft is drawn without its beds and chests** in c22, and the pool from the opening and the nine's gallery without theirs in c26 and c33, as the close views are. The furniture check counts them.
- **Close views leave the game's own pieces out** (`MADE` in `seen.py`), so that a reader judges what the kit made. The wide views keep them as plain blocks, and the furniture check reads them all in both.
- **`mend.py` keeps its work by the shape and the places a person stands.** It used to go by the shape alone, so a new view was never looked at from behind.
- **The hedge's ribs run from one trunk into another, and each trunk has a root straight under it.** So no end is free and no trunk hangs. The channel's pictures are taken with the sun low, when it lies in slats on the water.

## Left at 90

Small marks that the readers named. None is a hole, a missing side, a floating piece or something that stops a player.

- **The mine:** rock pictures stretch over the largest facets; track pits read as post holes; the windlass has no crank; heaps of rock carry the crack picture; one stair's treads are hard to read; the crab's ring wall is smooth. The floor is smooth, with drawn cracks and no trodden track. The salt lamps show no flame in the preview. Salt at the props' feet is one shape. The lair's bed is plain, and the walled gallery is bare without the held pieces that stand in it.
- **The pans:** the paving's outer edge is straight.
- **The pan-house:** the salt under the beams repeats and has a straight upper edge; the salt on the rims is thick and faceted; the rivets are flat; the hearth's bed is smooth with little ash; the chimney's outline is smooth; the vault bends in flats; the floor shows no trodden track.
- **The adit:** the black of the passage is a flat plane, and the sun can lie on it.
- **The loft:** its roof bends in flats; its lamp has no flame in the preview.
- **The yard:** the ground carries no ruts, since the ground is the game's own; the props of the pan-house stand at one spacing.
- **The hedge:** from afar its top is even; the root arches are one kind, some with a hard bend; no wet band where roots stand in the water; its body shows between the sprays close to.
- **The wardens' stair:** its far rope runs into the leaves.
