# Work log of the layout lane

**1 January 2027**

- The branch holds red-clay's branch too: its stairs and frames are the proof, and they are cured here.
- **The body** is skyrim-argonia's measurement of the game's walking capsule (`tools/places/reach.py`, `docs/research/skyrim/minor-place-promises.md`): 41.2 units wide, 116 high times the race's height. I take the tallest race, a High Elf at 125, and six centimetres over it: 0.59 m by 1.85 m. The step is 32 units, 0.46 m (`tools/navmesh/params.py` there). `walked.py` had 1.85 already; the explorer's visitor has the same step and a radius of 0.28.
- **Solids, not pictures, stop a player**, so ways are walked over the collision alone. What is drawn and not solid is `walked.py`'s work.
- Nine lanes are judged on their last pushed export, at the commit that made it. Kothringi, root-canopy and imperial-workings have none: their models were made here from their branches, without paint or shade, which the check does not read.
