# Ysan: work log

At 90 or over: 3 of 3 (the outside, the drowned hall, the divers' room). By the lead's method: read cold, the plainly wrong cured in one round, nothing broken.

| Item | Per cent | What is missing | Commit |
|---|---|---|---|
| 1. The outline | 92 | from the south, face on, the giant is the least plain | this one |
| 2. The jetty, its spots and the shore | 92 | nothing known | this one |
| 3. The figure | 90 | see left at 90 | this one |
| 4. The head | 90 | the shell is done; the room is furnished on `build/ysan-interior` | this one |
| 5. Piles, kiln, shed, hoist, scaffold, cook fire | 92 | nothing known | this one |
| 6. The drowned hall | | made on `build/ysan-interior` | |
| 7. Outdoor spaces furnished | 90 | nothing known: nine spaces, no faults | this one |
| 8. Handover | 95 | nothing known | this one |

## Choices, with reasons

- **Where the giant stands.** It sits on the south lobe of the spit and the piles stand north of the road. Tried first: the middle of the spit. From the island and the jetty's end the head then stood right in front of the giant, and there was no gap.
- **Which way it faces.** South over the water, so its side (knees up, straight back) is what the jetty, the sea and the island see. A seated figure is plainest from its side.
- Its finished arm rests on its knee and comes down to a hand on the ground on the jetty's side. The stump, the scaffold and the ramp are on the road's side, so a stranger sees the work first.
- **The road's first view** is from 46 metres west of the giant (`arrive.road`), on the line where the head and the kiln show past the piles.
- **The ground** is made level in three places only: under the hand, the feet and the lid behind the seat.
- **Far models** are meshed again from the giant's own form. Tried first: thinning the near model, which is a thousand separate stones and falls to splinters.
- **No painted marks.** The ring marks on the piles and the band on the lintel were paint; the marks are gone and the lintel is carved.
- **Five piles, one for each size of block.** A sixth on the south point hid the giant's legs from the water.
- **The empty eye** is cut taller so that the steps inside reach it, as the insides session asked.
- **The insides** belong to `build/ysan-interior`. A drowned hall begun here was set aside for theirs.

## One round, and what it costs

Change a form or a place, then `plan.py`, `scene.py` (the giant 45 seconds, the head 10, only when their files changed), `yards.py` (4 seconds) and six pictures (about 2 minutes). `build.py` writes the models once at the end, under a minute.

## The reader's sitting

Cured, each with what stops a repeat:

- Daylight beside the jaw's pillars and along the lip: a dark skin of its own close behind each thin part (`stone.py`).
- Teeth hanging clear of the lip: a tooth's root is set by the roof of the mouth all round it, and its top is closed (`head.fangs`).
- Day behind the table inside, at the corner of the jaw: the hinge is one solid corner now (`head.solid`, tested).
- Mouth steps hanging over the sand: they run down below the sea bed (`rig.tongue`).
- Stones with a sheet drawn out into stripes: the last sheet tried lies square to the face, which cannot be drawn out (`form.built`, `form.even`, tested).
- Sky behind the edges of slabs on arm, leg and hand: each flattened slab's rim is brought back to the form, and the dark skin lies closer (`form.built`).

Looked at again and not faults: the bollard and the cord rack stand four metres apart, one on each side of the jetty; the neck has no hole (rays cast through it all meet stone); the empty eye is meant.

Left at 90: the list in `draft/handover.md`.

After a reader who was told nothing looked at the sixteen pictures of the hand-over: the neck's next course is laid in long stones instead of cubes, the hand has the giant's scales, the kiln is laid in rough stone, the blocks of the piles differ in colour, the new stones inside the head are browned by smoke, and three pinholes in the walls of that room are backed (a test now looks for them). The rest is written beside each picture in `draft/seen.json`.

The four things the lead sent back on 24 December are cured:

- **Teeth:** each has a swollen root, a curve, and a length and lean of its own; five are broken.
- **The mouth's roof:** seven carved folds run from side to side, and no pale slab is left in it.
- **The open neck:** its top course is fourteen thick blocks round the hole.
- **The steps:** they are worn hollow in the middle and rounded at the edge.

Then, from the south, the belly has pale plates, so that the body stands apart from the knees. The backing behind the stones has fewer triangles; a test sends rays at the giant and the head from all round and finds no sky. One of the shed's two lanterns glows without a light, because the other hangs 4.9 m away.

The two rooms were measured against `docs/rooms-for-furnishing.md`. The divers' home: 27% of its floor is covered by furniture and 62% of its wall used; with the steps built into it, 37% and 86%. The middle for a home is 28% and 73%, so nothing is added. In the drowned temple the benches with the figures take both long walls of the hall, and the block and jars stand in the dry room.

## 24 December, the four studies and the last round

- **Built from the studies:** the giant's body, the head, the drowned hall and the shop in the hand. The choices are in the files of each piece.
- **First cold reading, 26 pictures:** 14 good, 12 basic, none broken. Cured: the back of the head was a flat wall, and now ends in a broken neck with its packing showing; the awning hangs in folds with a loose hem; the mat in the mouth is the library's `cover.mat`; the haulway has a bed of trodden stone; three pictures have a new viewpoint.
- **Answered as meant:** the rooms' furniture, the shop's goods and the ground are the game's own and are left out of the pictures; the piles are a stone yard, not houses.
- **Second reading of the nine changed pictures:** six good. The back of the head was cured once more and read once more; what is left is in `draft/handover.md`.

## 25 December, what a walker meets

- `main` now has a check of the walk. It found solids in the way at the giant's shins, feet and leaning arm: straight blocks, wider than the curved stone they stood for. They are now cut from the form itself (`giant.within`), so they cannot stand outside it, and each toe has its own.
- The tent platforms' solid is as deep as their beams, no deeper. The check still lists one, because its rays pass between the boards.
- No drawn stone changed.

## 25 December, floors nobody can see

- `main`'s new check found solid with nothing drawn at the giant's lap, both feet and both shoulders. The shoulders are now cut from the finished form by the shared `collide.follow`; the lap ends at its stone; the shin's solid stops where the toes begin.
- `walked.py ysan` finds no such floor. Pictures: y38 to y40 in the gallery. No drawn stone changed.
