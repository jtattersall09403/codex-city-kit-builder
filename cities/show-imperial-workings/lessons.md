# Lessons of the Imperial Workings lane

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 30 Dec | Roots read as smooth pale tubes in three readings | More bumps, darker colours | They were drawn inside out: Blender shows both sides, the explorer and the game one. Turn them, and let `winding.inward` look at every round piece | `kits/core/lite/winding.py` | a second | burnt-gold-mine-7 |
| 30 Dec | Bark | The withy row of the fibre sheet; the grain of the timber sheet | `cliff.Face(scans=(('bark_brown_02', 1.),), turned=True, deep=.018, metres=1.6)`: a scan turned so its furrows run along the root. `deep` over .02 on a sheet this small turns it black | `looks.py` BARK | one sheet | sunken-watchtower-8 |
| 30 Dec | Cut chalk looked like boards | Beds in the one chalk sheet, on floors and roofs too | Beds only on upright faces; what lies level goes to a second sheet of the same chalk without them | `cut.level` | one sheet | cut-fort-4 |
| 30 Dec | Arch and pier stones ran together, then stood apart over black slots | Joints of 6 mm; then of 25 mm with dark behind | 17 mm, with pale mortar 2 cm behind the face, and stones of three colours | `vault.rib`, `vault.column` | none | drowned-prison-4 |
| 30 Dec | Ivy read as a picture stuck on the wall | Bigger cards set off the wall | Many sprays of 16 to 36 cm, each of two cards bent out and down, dark at the stalk | `dress.creeper` | 4 triangles a spray | drowned-prison-3 |
| 30 Dec | Growth on a ledge | The hanging moss sheet in short locks: it reads as green tongues | Clumps of fern and grass of unlike size, bent over the edge, with gaps | `dress.ledgegreen` | 8 triangles a blade | sunken-watchtower-3 |
| 30 Dec | Rubble was one block again and again | A box with its corners moved | The hull of 13 points thrown over a rounded block | `drift.stone` | 22 triangles | burnt-gold-mine-5 |
| 30 Dec | Battlements of a fort carved from one skin came out as blobs | Cutting the gaps in the same field at 36 cm | Stop the skin at the walk and set each merlon as a block of two stones | `cut.fort` | 70 triangles each | cut-fort-2 |
| 30 Dec | Reeds grew through decks and boats | Boxes to keep clear, by hand | Ask all that is built whether anything lies over the root | `land.roofed` | a second | drowned-prison-2 |
| 30 Dec | A second reading judged old pictures | Reading while a build was still writing | Draw only when the build has ended, and look at the time of the pictures before a reader is started | | | |
