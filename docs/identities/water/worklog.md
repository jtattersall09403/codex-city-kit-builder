# Work log: water

Decisions with their reasons. What a builder needs is in [docs/water.md](../../water.md).

- **The hole is worked out, not tabulated.** `water.fall` picks the held piece, its scale and its hole from the measured outlines, so that a builder says a drop, a depth and a width. It never offers one whose foot would come out under the floor.
- **The shut six.** Our game's copies of the churn, the slope body and the sloping skirt ask for a sheet nobody ships. None is placed. A boil is a wide ring with spray; a slope is a chute of our own. Asked in `questions.md`.
- **Brown and green water is a held fall recoloured** by the intake (`tint` on the row), not a model of ours: its shape, its drops and its cost are then the game's. The own coloured fall was made first and taken out.
- **Small scales slow the water.** A piece's speed shrinks with it: a thin 512 at half size falls at 1.7 m/s. The picker counts a scale under 0.7 against a piece, so a 3.5 m fall is 1.3 m wide and runs at 3.2 m/s, and the kits' 0.9 m channels should widen at the spout.
- **A channel's sheet** copies Whiterun's: the water shader with the depth in the corners' alpha, and one foam sheet over it. A chute is the same line steeper: the length of a tile grows down the slope, so it quickens as one sheet in one loop.
- **What the explorer leaves out**: mist, skirts and spray as sheets (their outlines in the table are not their shape). Their drops are drawn.
- **0 and T in a strip** are taken with every sheet at the end of its own loop, because sheets in one view have loops of different lengths. Then the two pictures must be the same, and are.
- **The scene** stands on the xanmeer kit's stone and the root kit's root, read at one commit of each lane's branch by `cities/show-water/kits.py`, since neither is on main yet.

- **Four sittings of readers over the strips.** None ever saw a jump, a wrong direction or an unknown substance twice. What they refused led to rules, now in the page and the code: a fall rises out of its feeding water, a trickle lands in a basin, race and sluice are one sheet, a wide foot has spray along all of it, foam drifts from where the water lands, a film darkens its wall. The third and fourth were told not to count colour and shine, as the owner ruled for the explorer.

- **Six more sittings, fifth to tenth.** From the seventh on the reader answered the brief's own questions and said of each fault whether a player standing there would see it. The faults were mostly in our drawing or in the stone, not in the rows: a trickle was drawn from in front of its lip, a drop fell without its measured first speed and so missed its ring, the sap's way in was never turned into the scene's own metres, a crossing stream made a crease at the lip of the great fall. Each is cured in the shared code, and three have a test.
- **A small spout runs too slowly** when its piece is shrunk to its drop. Over solid ground a larger one is used and its end stays in the stone (`solid=`).
- **The foam on a rising level** is a held ring that the same script moves (`rides`). Whether it stays on the surface is in trial 5.
- **The great fall runs at about 5 metres a second**, the held piece's own measured speed. One reader of a distant view called it slow. It stays: the numbers are the game's.
- **The quarry's face** is the rock of `lite/cliff.py` in the xanmeer kit's rock sheet, with cut stone only behind the terraces.

- **Where the strips stand.** All 18 views passed in their newest form, over three readers: ten in the full sitting, four in the next and four in the last. No single reader has passed all 18 at once: a view was drawn and read again only after a cure.
- **A trickle fades over its last tenth**, so `water.leak` now puts that tenth under the water. Before, it ended at the surface and could not be seen to land. A kit that placed one earlier gets a slightly larger scale at its next build.

## Short, and why

- One lane, xanmeer, calls the water code. The brief asks for two. Stilt-reed's list has a drip, a puddle and flooded rooms that the page now covers.
- A stranger who was shown the two quarry pictures called them broken: the great fall without a river to be seen from below, its foot without spray, the sap like plastic. Mist and the look of the water are outside the bar, by the owner's word. The hidden river, the plain cheeks and the clean, dry stone beside the water are true of this scene and are not cured. Two later pictures of the brow have had no reader.

- The two pictures are held against studies that Fal drew, and both are short of them. This scene proves how water moves; its stone is two other lanes' stone. More carving, moss and a stair into the cistern would bring it nearer.
- Nothing is drawn under water in the explorer.
