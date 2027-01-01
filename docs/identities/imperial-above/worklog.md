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
