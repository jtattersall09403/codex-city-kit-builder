# The explorer: handover

**Done, on main.** `tools/explore.py` (packs, `--pictures`, `--walk`), `viewer/explorer/explorer.js` (the page's one call, `open`), `try.html`, `props.py`, `goods.py`, `pack.py`, `shoot.js`, and [how a lane uses it](../../explorer.md). A scene is 3 to 5 files and 9 to 23 MB.

**Three lanes have run through clean**, on their own exports: Wreck Timber, Woven and Floating, Velothi. That is twelve scenes, every door walked both ways, no fault. So have Fort Thornmoth and Coldbrine (30 passages). Ysan and Teel Fen were packed to try other layouts of the files. **Ayleid**: three scenes are clean; the Vaults of Gemin have no light row, which is said on its pull request, and until it has one the visitor carries a lamp. Walking, dragging, doors, notes and going back to a note were tried in the page itself, and a phone's layout was looked at.

**The bar of 90 for looks is not shown to be met.** Cold readers gave the viewer 54, then 64, then, on the lanes' own scenes, 62. The faults named last (broken reflections of lamps, reeds through a jetty, burnt-out lamps, jagged leaves, fires) were cured afterwards and nobody has scored it since. Known to be left: grass in clumps with bare ground between, far hills with no cover between grass and trees, stand-in jugs with visible facets, blankets without folds.

**Not measured.** Frames a second on a real laptop, and touch on a real phone: this machine draws without a graphics card. The page lowers its own cost when it falls under 42 frames a second (the water's mirror first, then the picture's size). Nor has it been opened inside a claude.ai page.

**For the review page.** `import { open } from './explorer.js'`, then `open(element, '<folder of the scene>/', sceneId, { onSpot })`. A spot is `{scene, room, at, look, hour, flying, picture}`; give it back to `goTo` without the picture. three.js 0.170.0 comes from cdn.jsdelivr.net.

**Next.** Run each further lane as it exports: `python tools/explore.py show-<lane> --pictures --walk`, and open the pictures; the walk alone does not see a room whose pieces lie in the wrong place. Then what is left above.
