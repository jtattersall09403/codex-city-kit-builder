# The explorer: handover

**Done, on main.** `tools/explore.py` (packs, `--pictures`, `--walk`), `viewer/explorer/explorer.js` (the page's one call, `open`), `try.html`, `props.py`, `goods.py`, `pack.py`, `shoot.js`, and [how a lane uses it](../../explorer.md). A scene is 3 to 5 files and 14 to 23 MB.

**Proved on** Fort Thornmoth (four insides, 18 doors) and Coldbrine (three sheds and a mine, 12 doors): every door walked both ways by script with no fault. Ysan and Teel Fen were packed too, to try other layouts of the files. Walking, dragging, doors, notes and going back to a note were tried in the page itself, and a phone's layout was looked at.

**How it looks.** A cold reader gave the pictures 54, then 64 of 100. The faults it named the second time were worked on afterwards and it has not read them again, so the bar of 90 is not shown to be met.

**Not measured.** Frames a second on a real laptop, and touch on a real phone: this machine draws without a graphics card. The page lowers its own cost when it falls under 42 frames a second (the water's mirror first, then the picture's size). Nor has it been opened inside a claude.ai page.

**For the review page.** `import { open } from './explorer.js'`, then `open(element, '<folder of the scene>/', sceneId, { onSpot })`. A spot is `{scene, room, at, look, hour, flying, picture}`; give it back to `goTo` without the picture. three.js 0.170.0 comes from cdn.jsdelivr.net.

**Next, in this order.** Run each lane's export through it as it arrives. Then grass that covers the ground without clumps, blankets with folds, and a fen's wet ground where a scene gives no water.
