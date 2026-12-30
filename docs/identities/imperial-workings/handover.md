# Imperial workings: handed over, 30 December 2026, evening

The kit is **not finished**. All four scenes and their seven rooms are built, furnished and walkable. The furnishing, the solved coverings, the loose things, the cost and the explorer's 16 doors pass. The look does not: the bar is 95 of 100 against each study, for the whole picture and for the mean of its squares, and no study reaches it. The last sitting of a cold reader is out of date, and the walk check of `tools/handover.py` finds places where a foot sinks. So nothing is exported, nothing is merged into main, and the register's row stays `in work`.

## Where each stands

Whole picture / mean of the squares that count, each by a fresh reader with `tools/closeup.py`. The same picture read twice can differ by 5 to 8, so a smaller change says little.

| Study | Scene or room | First scored reading | Last reading (the third) |
|---|---|---|---|
| cut-street | CutStreet | 45 / 37 | 63 / 54 |
| cut-fort | cut-fort, outside | 50 / 37 | 65 / 60 |
| broken-seal | MineLevels | 58 / 44 | 66 / 61 |
| cut-barracks | CutBarracks | 55 / 54 | 68 / 66 |
| burnt-mine | burnt-gold-mine, outside | 60 / 62 | 68 / 66 |
| burnt-gallery | MineLevels | 77 / 70 | 70 / 67 |
| watchtower-hearth | SunkenTower | 80 / 75 | 70 / 70 |
| sinking-fort | sunken-watchtower, outside | 56 / 57 | 71 / 73 |
| watchtower | sunken-watchtower, outside | 62 / 59 | 75 / 74 |
| buried-stable | SunkenStable | 85 / 78 | 76 / 76 |
| failing-prison | PrisonWard | 65 / 64 | 77 / 80 |
| winch-house | WinchHouse | 80 / 76 | 87 / 80 |
| prison-mess | PrisonWard | 84 / 81 | 90 / 88 |
| prison-gate | drowned-prison, outside | 76 / 77 | 90 / 92 |
| **Average** | | **67 / 62** | **74 / 72** |

Three went down: burnt-gallery, watchtower-hearth and buried-stable. Some of it is another reader. Some is real: the hearth's arch had been given gaps one could see through, and the tipped cart did not read as a cart.

**Changed after the last reading, and scored by nobody.** One whole round, `ed9` and `ed10` in the commits from 20:00 to 20:40 UTC, in every scene:

- another sheet for dressed stone (`DRESS`), and tight joints in the arches of the well stair
- fallen stone with knocked-off corners in place of sharp shards
- flints bedded in the chalk with a pale rind; soot on the street's roof; thin roots in place of the broad ones that hid the vault
- doors set back into the rock, worn thresholds, grit along the gutter
- a wider hole for the fort's gate, thicker growth on the pit's lip, ivy no longer black
- a mat of soil and root where roots break a vault; dark iron for the prison's pulleys; more pumps
- ragged brick at the broken seal, a net and tools in the winch house, a rock heap in the mine's yard

I looked at these pictures and think they are better. That is the builder's opinion and counts for nothing: read them first. A fourth reading was begun on them and stopped by the order to wrap up. Its forms in `work/close` were never kept.

## Start here

`work/` is not in the repository. A fresh machine needs:

```
uv venv -p 3.11 .venv-bpy && uv pip install -p .venv-bpy/bin/python bpy==4.3.0 numpy==1.26.4 scipy shapely==2.* mapbox_earcut embreex pillow scikit-image fast-simplification
git clone https://github.com/ousnius/nifly      # at 108d7d6, libnifly.a built as targets/skyrim-se/compile.sh does; link it at work/scratch/nifly, or export NIFLY=<nifly>
.venv-bpy/bin/python kits/imperial-workings/looks.py                                   # the seventeen sheets; build.py does it too
.venv-bpy/bin/python cities/show-imperial-workings/build.py [prison tower_ mine hill]  # two to four minutes; read "N models written" and "N faults"
```

The scripts are in `cities/show-imperial-workings/tools`:

| Command | What it does |
|---|---|
| `round.sh "hill" cut-fort` | builds these modules, packs and walks the scenes, draws them 2560 pixels wide into `work/wide/show/pictures`. Five minutes for one scene, ten to twelve for all. Module and scene: `prison` drowned-prison, `tower_` sunken-watchtower, `mine` burnt-gold-mine, `hill` cut-fort |
| `close.sh` | cuts every study against the newest wide pictures, a folder each in `work/close` |
| `reader.txt` | the whole message for a reader. Give each reader its folders, the names for `keep`, and a private folder: two readers once overwrote each other's scripts |
| `take.py FILE` | a reader's list of what it would take, matched to the items laid there: `takeable.json` |
| `backs.py` | which pieces show an eye their backs |

Never read or judge pictures while a build is running. I did it twice and judged the build before.

## What moved the scores, and what did not

- **The sheets most.** Another rock scan under the same settings took the chalk rooms from 45 to 55 up to 68 to 70 in one round, after two rounds of relief and vertex colour had done nothing.
- **Things that were simply broken.** Every root, log, cap and pipe was drawn inside out. No cell front had ever been laid, because an arch had already claimed its side. Two readers had put both down to poor modelling. Check what a piece draws before you restyle it.
- **The place the picture is taken from.** The fort from its south-east corner, the cistern from the south gallery.
- **What did not help:** more things strewn about, dirt laid as a patch (it has a cut edge from every side), hanging moss in short locks (green tongues), bigger ivy cards.

All of it is in `cities/show-imperial-workings/lessons.md`.

## What is left, worst first

Squares and scores are of the last reading, so what the later round touched is marked *changed since*.

| Where, and its lowest squares | What the readers name | The cure to try | What already failed |
|---|---|---|---|
| CutStreet: A1 40, A4 40, A3 45 | flints hung off the wall; roots like ribbons; frames proud of the rock | *all changed since.* Next: an open door with a lit room behind it near the eye, iron straps on `cut.leaf`, candles with run wax in a niche | flints as sharp hulls |
| cut-fort: C1 30, C4 35, B2 50 | bare straight-edged slab at the pit's lip; the gate cut off by rock | *gate and lip changed since.* The lip itself is still a sheet with a ruled edge: in `hill.outside` give it a rolled earth edge of its own mesh, and hang roots from that | one row of ferns along it |
| CutBarracks: B1 35, B2 55, C4 55 | window a flat pane with no deep reveal; niches plain; bunks in a shallow bay; short bench | in `cut.chamber`: finer `cell` round windows, a sill with moss, bunks 0.9 m deep; run wax; one long bench with a worn top | timber frames before the bunks: they made the bay look shallower |
| MineLevels, gallery: C3 40, B4 45, C2 60 | the tipped cart reads as loose planks; the gold vein is flakes; rails thin | a cart of heavier boards with its tub whole and ore spilling from its mouth; the vein as one band in the rock's own mesh and colour, with gold set in it; one rail bent up | tipping the old cart further; smaller flakes |
| SunkenTower, hearth: A1 45, B1 52, B2 55 | arch of the stair in thin plates | *arch changed since.* A candle niche and roots on the wall left of the hearth, moulded blocks round the hearth (`tower.storey`) | wider joints: one saw through them |
| SunkenStable: B1 45, C3 68, A3 70 | no plank door in the picture; pier base one skin | move the view so that the street door stands at its left; a two-step plinth of separate blocks in `vault.pier` | |
| MineLevels, seal: B3 50, C4 50, C1 55 | cavern box-like, caps smooth, cones plain | a sheet or stronger colour for the toadstools; ledges in the cavern's wall; flags before the seal | ferns on the cavern floor: they draw nearly black |
| PrisonWard, cistern: A4 55, A2 70, B3 80 | roots like straws; pulley a flat disc | *both changed since.* Two cells to a bay, a deeper mossy ledge | |
| burnt-gold-mine: B3 55, C1 55, B1 65 | cliff under the headframe streaked; chute bare | cover the steep land with rock of the cut (`terraces`); a hopper on the chute; spoil against it | |
| sunken-watchtower: A2 63, A3 65, C2 66 | roof of the gatehouse printed, its hole neat; thin half portcullis with a stray pale cross; tower crown smooth | single slates and snapped rafters round the hole in `tower.roof`; a whole portcullis; stepped stones on the crown in `tower.drum` | |
| WinchHouse: B4 60, A4 65 | right wall bare; ropes end at the beam | *net and tools added since.* A grooved wheel in sight at the beam | |

## What `tools/handover.py check` still finds

Run at 20:41 UTC. After it only the tower was built once more, to stand its strongbox. None of what follows is cured.

- **Studies:** all fourteen are short.
- **Readings:** no stranger has read the 32 pictures as they stand. The last cold sitting, three hours older, called 29 broken and 3 basic. Its shared faults were cured; nobody has confirmed it.
- **The walk, outdoors:** a foot sinks into the growth on the pit's lip (`PitGreen0` to `3`, leaves that want no solid check or none to stand on), and into `MineCut` and `HillPit`, whose boxes do not follow the skin. `MineCut` also has a solid that hangs in the way at (159.0, 10.5, 0.6), and both have floor boxes with nothing drawn on them.
- **The walk, indoors:** it finds no floor to stand on in CutStreet, MineLevels and PrisonWard, and a foot sinks in CutBarracks, SunkenStable and SunkenTower. The explorer walks all of these through their doors without a fault, so one of the two is wrong. I did not find out which.
- **Pieces in no picture:** the ivy and heaps on the far sides of the fort and the mine, and the trees, which are only there for the show.

## What others owe, or should know

- **The lead:** whether 95 is meant for a picture drawn in the browser against a generated one. Three readings moved the average from 67 to 74.
- **The branch's history holds built models** (commits d0607f80 and d29971a0: our own work, no game file). Bring it into main as one squashed commit, or that weight goes in for good.
- **The intake:** nothing is exported. Rows of `refs.jsonl` whose `section` begins with `show:` are likenesses of trees: leave them out. The arms racks are empty for held arms.
- **The water lane:** `water.json` holds eleven rows. No falling water is built.
- **`takeable.json`** answers the list of a reader who saw the rooms several rounds ago. Every row passes the check, but have the list read again once the rooms stand still.
- **A step that was undone by mistake cannot be told from the pictures alone:** the furnishing leaves out what does not fit and prints it ("left out: ..."). Read those lines after every build. Three promised chests went missing that way, and all three stand again. The ale cask by the tower's hearth is still left out: nobody has room to stand at it.
- Everything shared is on main or listed by `tools/shared.py owed`.

## Decisions, and why

They are in `worklog.md`, a row each. The kit's plan and how to build with it: `kits/imperial-workings/USE.md`.
