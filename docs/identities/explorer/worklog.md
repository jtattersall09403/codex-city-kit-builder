# Explorer: work log

- **The meter works** in a cloud session (first push of the branch).
- **Four files a scene**: `scene.json`, `world.bin`, `rooms.bin`, `sheets.bin` (a fifth when one passes 24 MB). A space is one gzipped block, so a room is opened by its part of `rooms.bin`. Fetched whole at the start: byte ranges are not promised by the page's server.
- **Bounced light is a small lattice, not baked into corners.** Kit walls have few corners, so light baked there would be blotched. Each space has a lattice of what reaches a point by way of the walls (fires in colour, day apart), worked out with rays in the pack. The nearest six lamps are real, four of them with shadows inside. So nothing is black, and day can fade by itself.
- **The eye adapts**, so that a tarred shed and a plastered hall both read.
- **Props come from the dressing kit's own parts** (`cities/dressing/make.py`) and wear its one sheet, so a scene pays for one sheet for all its props.
- **Marsh water mirrors the scene** (a second drawing at half size). It is the first thing given up when a machine is slow, then the picture's size.
- The scenes for the proof are in `proof/`. Coldbrine's city folder is not on main, so its file is there and not under `cities/`.
- **First cold reading, 54 in 100.** Cured: folded leaves that leave their stem, haze too near at dusk, nothing dark at the foot of things (a picture of contact shade on the land), no far edge to the world (a line of trees and hills in the sky), rooms lit evenly (less bounce, the eye adapts), candles unlit, one red wood for all a Dunmer scene's casks, reeds by salt pans, spaced grass. Not mine: the fort's rock and its spikes, the mine's wet rock.
- **Two pushes to main went up without its check** (13:00 and after): the hook is switched on by the export tool, which this session had not run. Switched on since, and the check run on what was there. Its own test ran it again without end in a clone cut to one commit; the test no longer asks how deep the clone is.
- Tried on Ysan and Teel Fen too, whose files are laid out otherwise: a view of a room that is not packed no longer stops the page, water in a room is waded, a way out overhead is offered.
- **Second cold reading, 64.** Cured since: contact shade that stained the ground under flat floors, hard grass clumps (ground is green where a tuft stands, tufts of every height), distant ridges, the sun's disc, lamp pools at night and in rooms, leaves, water, wet glints. A fen with no water row stays dry: that is the scene's to say.
- A scene may give `at`, where its own metres begin; two scenes on one spot are a complaint. Told Wreck Timber.
- **First lane through clean: Wreck Timber**, four scenes, five insides, ten passages, no fault, 11 to 12 MB each. Cured in the tool: the water's mirror was read upside down, so nothing showed in it; a step in the far trees; pictures drawn two scenes at a time.
- **Second lane through clean: Woven and Floating**, four scenes, nine insides, 18 passages, no fault, 9 to 11 MB each. Cured: sap by the crock was drawn as a huge gem; rice grows as grass.
