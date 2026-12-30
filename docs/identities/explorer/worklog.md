# Explorer: work log

- **The meter works** in a cloud session (first push of the branch).
- **Four files a scene**: `scene.json`, `world.bin`, `rooms.bin`, `sheets.bin` (a fifth when one passes 24 MB). A space is one gzipped block, so a room is opened by its part of `rooms.bin`. Fetched whole at the start: byte ranges are not promised by the page's server.
- **Bounced light is a small lattice, not baked into corners.** Kit walls have few corners, so light baked there would be blotched. Each space has a lattice of what reaches a point by way of the walls (fires in colour, day apart), worked out with rays in the pack. The nearest six lamps are real, four of them with shadows inside. So nothing is black, and day can fade by itself.
- **The eye adapts**, so that a tarred shed and a plastered hall both read.
- **Props come from the dressing kit's own parts** (`cities/dressing/make.py`) and wear its one sheet, so a scene pays for one sheet for all its props.
- **Marsh water mirrors the scene** (a second drawing at half size). It is the first thing given up when a machine is slow, then the picture's size.
- The scenes for the proof are in `proof/`. Coldbrine's city folder is not on main, so its file is there and not under `cities/`.
- **First cold reading, 54 in 100.** Cured: folded leaves that leave their stem, haze too near at dusk, nothing dark at the foot of things (a picture of contact shade on the land), no far edge to the world (a line of trees and hills in the sky), rooms lit evenly (less bounce, the eye adapts), candles unlit, one red wood for all a Dunmer scene's casks, reeds by salt pans, spaced grass. Not mine: the fort's rock and its spikes, the mine's wet rock.
