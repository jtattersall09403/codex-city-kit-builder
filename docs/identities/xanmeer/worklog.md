# Work log: xanmeer

- **30 December 2026. The kit stands on the shared mesh (`kits/core/lite`), not on Tsonac's own.** Tsonac's exterior is built on `kits/core/lean.py` and its rooms on `roomcell`, both only on unmerged branches. Its quarry settings, carved bands, stair, cheek, crown and house proportions are carried over as settings and profiles. Nothing of Tsonac is changed.
- **Two peoples from one set of parts.** The Argonians before the Duskfall: bleached stone with traces of paint, great blocks, a tier with a battered foot. The Stone-Sleepers: the same tier, its joints filled with red clay, bands painted red and jade, flat roofs that are lived on.
- **Module 1.83 m (128 units), tier 1.83 or 2.44 m, storey 3.66 m.** It is Tsonac's grid, so a Tsonac house stands on a tier of this kit.
- **Four scenes** rather than seven: 36 of 38 parts. The drowned temple and the stair street are for review, one for each people.
- **The falling water is a stand-in sheet**, because the page for the owner shows no moving water and the fall is what the street is about. The intake puts the game's own there.
- **Handed over on the lead's order** (`orders.md`, 30 December): the brief now asks for a study of every scene and room and this session has no picture maker. `Finished` is not written, because it is not finished.
- **Second session, with the Fal tools.** Ten studies, each an edit of our own picture of the scene, so that the layout stays and only the finish differs. 0.54 dollars together (0.049 to 0.066 each; the price of each is in `studies/studies.json`). All were kept at the first try. With the two that came with the brief every scene and room has one.
- **Three kits.** The ruin's and the drowned pieces were moved out of `kits/xanmeer-stone` into folders of their own. What all three share (blocks, tier, flight, paving, walls, sheets) stays in the town kit, because the town kit is the one nearly every other place adds first. `look.py` became `xanlook.py`: another city has a `look.py`, and the register could not tell them apart.
- **The places:** three quarries of the old row (`mine-20-m70`, `mine-25-m68`, `quarry-m18-m109`) are not in `places.md`. They stay on the town kit's row until their designs say otherwise.
- **Carved hide** (`stone.hide`) went into the shared library: rounded scales over the joints of great blocks, for colossal heads and gods. The first try, square scutes, read as brickwork.
- **A thrown god is closed underneath.** An idol that stands has no underside; one that lies showed its hollow.
- **Street lamps, clay lamps and bowls are fires**, one row each, and stand 8.4 m apart. One bowl of the shrine's two is cold for that reason.
- **A light, a plant and a joint:** a tree that grows from a joint of old stone is now allowed by the shared plant check, when its row says why. It was refused as if it stood in a pot.
- **The tilted room is not made**: the one part of 38 with no scene. Two places ask for it, and `Place.put` turns a piece about the upright alone.
- **The explorer's fish, herbs and hanging baskets** were stretched from things that lie flat. They have shapes of their own now (`viewer/explorer/props.py`).
