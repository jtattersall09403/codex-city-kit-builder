# imperial-above: work log

Decisions, with their reasons. Newest last.

| When (UTC) | Decision | Why |
| --- | --- | --- |
| 1 January 2027, 12:30 | Four scenes: a cage watch of Thornway's kind, a flooded fort, a light on a reef, a street of drowned villas; five rooms | The fewest that show the parts asked for; the count is in requirements.md |
| 12:30 | The iron cage is open to the air and stands outdoors with its bunks; only the pit under it is a room | One sees through bars. A cage as a room of its own would show no road, no trees and no snakes |
| 12:30 | `kits/imperial-workings` is taken from its branch as it is, unchanged, and called; this kit's pieces are in `kits/imperial-above` | The brief: take its parts, never make them again |
| 12:30 | No study is made. Each scene and room is read against the nearest existing one; the row says which | The owner: no Fal credit now |
| 12:45 | The studies each scene and room is held against are borrowed: cage watch from the workings' prison gate, beast pit from the swamp's feeding pit, flooded fort from the sinking fort, gate room from the arched house, gate barracks from the prison's mess, reef light and its lamp room from the watchtower and its hearth, drowned street from the harbour, villa rooms from the Rose House | No new study may be made. Each is the nearest held one in kind and in how rich it is |
| 12:50 | The workings' code is called through `scenekit.py` under the prefix ARGIa with this kit's own `looks.py` in front | Two kits' sheets and model names never meet, and the workings' files stay untouched |
| 13:00 | Creeper is this kit's own (`growth.creeper`) | The workings' spray is cut from the square head of its leaf picture and stood on the wall in square patches |
| 13:00 | Cots, bunk beds and the sea bed are made by the kit, built in | The owner's rule on beds: a place's own bed is part of the set; the spot is still kept for the game's furniture |
| 13:10 | Floors of flags are laid in relief (`lite/relief.py`), not painted | Flat flags were the plainest thing in the first round |
| 13:15 | No goods are laid on a model over 4.6 m | It is split when packed, and its shelf would be lost |
| 13:20 | Lamps thinned to one in 8.4 m | The register's check on lamps, and Skyrim's own limit on lights that reach one spot |
| 13:25 | A shutter's slats (rungs under 0.15 m apart) are no ladder to the walk check; cured in the shared `lite/layout.py` with a test | No foot goes between them; every shuttered house would be reported |
| 13:40 | `cities/show-imperial-workings` taken off this branch | It is another lane's to land; only its kit code is called |
| 14:05 | Round 3 was read by three fresh readers: levels 45 to 82. Their faults were cured in the makers, not in the scenes: arch stones shaped singly (`stone.voussoir`), bars and rungs drawn whole (`stone.rod`; `craft.pin` draws only a pin's heads), merlons bedded, hoods with one worked corner and mouldings, bricks creeping as bricks, old panes of several tints | One cure in a maker reaches every place it is used |
| 14:05 | The lamp tower's outer stair now ends at the open side of the sail, over the door | It ended against the sail, where nobody could go on |
| 14:05 | The bronze pipes stand in the plinth of their sunken shrine, between its two piers | A reader could not tell what they were for; the place's own words call them the shrine's |
| 14:05 | Cloak pegs, tool board and drying net of the held list are not used | The kit's own pegs and net are there, and the plain stand-ins read as broken walls |
| 14:10 | Round 4 measured against the studies: whole 65 to 90, squares 64 to 90. The method was changed from curing single faults to giving each maker more depth: arched hearths, kneed beams on stones, piers of whole courses, niches with a light, roots that grip, rugs and colours and washing that hang in folds, slates laid singly, a wattle hoarding, weed at the water line, the cage drum's piers, teeth, grilles and battlements | What was short was richness, the same kinds of it in every room |
| 14:10 | Torn-looking jambs came from stones whose inner face lay in one plane with the reveal behind: in thin walls a jamb stone now goes right through, elsewhere it stands 22 mm clear | Two faces in one plane flicker and poke through each other |
| 14:10 | Two saves of triangles are not taken from looks: the fort and the cage have over 100,000 to spare, the street is the heavy view | docs/cost.md: a thing that reads as basic is never left so |
| 14:25 | Round 5: the drowned street equal at 96/96.5; the others 68 to 86. What was left was surface: painted stones and bricks read as flat. `stone.faced` and `faced_round` now lay every stone (40 triangles a square metre) and, in rooms, every brick (about 250) over the painted wall, cut to its openings and its torn crown; dressed stone, earth and sand carry their sheet twice as fine | docs/studies.md, 5: start at the surface that is worn most. Velothi's and Ayleid's lanes passed the same way |
| 14:25 | Rooms whose bricks are laid singly pass 40,000 triangles and are written as kind `hall` | A room is drawn alone; what a player sees at arm's length all round him is worth it, and the limit for a hall's shell is 190,000 |
| 14:25 | The lamp room is now looked at toward its open side, with the sea and the head of the stair | The old view showed the lining and no way in |
| 15:05 | Round 6 moved no score (72 to 83), so the cause was looked for at full size. Four plain ones were found: the saving of unseen faces took the wall behind the single stones, so sky showed in the joints; the treads and outer faces of both tower stairs were wound inside out (240 of 240 measured); ivy sprays were wound against their normals and drew black; a niche had no back. All cured in the makers and in build.py | docs/studies.md: where two rounds bring no gain, the cause is mostly one plain thing that the whole picture hides |
| 15:05 | The readers are given the study's picture by name, not the list | Two of them said the list had shown them the earlier verdicts before they scored |
