# Work log of the layout lane

**1 January 2027**

- The branch holds red-clay's branch too: its stairs and frames are the proof, and they are cured here.
- **The body** is skyrim-argonia's measurement of the game's walking capsule (`tools/places/reach.py`, `docs/research/skyrim/minor-place-promises.md`): 41.2 units wide, 116 high times the race's height. I take the tallest race, a High Elf at 125, and six centimetres over it: 0.59 m by 1.85 m. The step is 32 units, 0.46 m (`tools/navmesh/params.py` there). `walked.py` had 1.85 already; the explorer's visitor has the same step and a radius of 0.28.
- **Solids, not pictures, stop a player**, so ways are walked over the collision alone. What is drawn and not solid is `walked.py`'s work.
- Nine lanes are judged on their last pushed export, at the commit that made it. Kothringi, root-canopy and imperial-workings have none: their models were made here from their branches, without paint or shade, which the check does not read.
- **Red-clay's stairs were shut by what nobody could see.** Its rooms take their solids from the drawn outline in courses 0.8 m high. Where a floor or a vault slopes, a course stood across its own stair, and each chamber's floor reached out over the head of the next flight as a sill. Three rooms of eight could not be walked past the first. Cured in `kits/red-clay-mound/rooms.py`: floors are left out of the outline, `ways.clear` cuts each way free, and a floor ends where a way falls from it.
- **Its window frames** were set on the wall's plan before the clay was shaped. They are kept by now and bent to the finished skin (`seat.frame`): eleven lines of the check, all gone.
- At the lake wall the back stair's rail stood on the wall's side, across the upper door. It is on the open side.
- **Opening the burrow showed that its furniture was in the way**: two stools on the path. `furnish/check.py` asks only for ways that the bare room has, so a shut room passes it. Run the walk first.
- **No new export of red-clay is pushed from here.** `solved.py` now holds the lane to the surfaces lane's cures, which are the lane's own work. The models were built without that gate to be walked, and only to be walked.
- **What may be meant:** a ruin's stair into nothing, a drop, a ladder's end, by a row in `layout.json` with its reason. Never a low head, a narrow way or a loose frame.
- **What is told and what is not.** Judged by eye against the real shapes, kind by kind, until each line left was true: inner doors stand open; lily pads and what swims are at rest; a cap whose hidden underside was never made sits on its post; coils and hoops are no frames; a tomb's top, an oven or a tiered plinth is no storey and no stair; what a visitor cannot see from the walk is not told; a roof that is reached by a door from the storey below is reached.
- A gap is told from 8 cm for what hangs, and from 4.5 cm for a frame: smaller ones nobody sees from a walk.
- **Ladders join floors**, since the game has FreeClimb. They are found by their rungs, whatever the piece is called.
- Red-clay's furniture check still says that three beds lie in the flame of a niche lamp (PotterHouse, WallRoom). That was so before this lane and is the red-clay lane's to settle.
