# Thorn inside: work log

At 90 or over: 79 of 105 (13 not yet read)

Furthest behind: Canal04Return1.2 (60); Canal05Return1 (60); Canal08 (60); Canal08Return1 (60); Canal14 (60).

## The rules that bind this work

- Main furniture (floor covered, walls used) is ours; small stores, hangings and goods are added by the lead's code afterwards.
- Reach the middle figure of the kind with another working part of the same life, never by repeating a thing and never by blocking a way; at the middle a room is done and is not filled further.
- No loose thing is modelled. Every table and shelf keeps a goods row, and no line of what lies there is said twice.
- Shells, doors and signs stay as they are. No new people, quests, signs, banners or companions.
- Nothing Nordic. No plants modelled in pots, no modelled flames, no Hist.
- A front room never gives its owner away: TwoLanterns, HideStore, Cardruhn (and no bone, body or coffin in Cardruhn).
- MothCaptain keeps clear floor for two; Canal25Return1 stays empty and for sale.
- A made piece has real joinery, is inspected up close and stays within its limits; held pieces first where one of the right hand exists.
- Our own readers read, by the message tools/handover.py prints and nothing else. Broken and basic are both faults and are cured in form and material, worst first; basic is never left at 90. Enough is: no picture broken, every plainly wrong thing cured, and what remains is meant or taste; how many read good is no gate.
- Only the new pictures are read again. Marks are the readers', not the builder's. Small faults alone go under 'left at 90'.
- One clean picture of every room goes over, recorded with tools/handover.py; a picture shown to anyone else draws made pieces only (ONLY_MADE=1).
- Send what is ready: intake is room by room. Nobody waits for a verdict.
- The four rooms of Fort Thornmoth (Moth...) belong to the fort's session: not touched, not exported, not handed over from here.
- Rooms under the barest tenth of their kind come first, the bookshop first of all; hand over in batches of about fifteen with the commit named on the pull request.
- A room keeps inside Skyrim's nine in ten; nothing is left basic to save triangles (docs/cost.md).
- Fetch before every push, never force, one line on the pull request at each push; the work log is current in the same commit as the work.
- export/thorn-rooms is pushed after every batch and its commit named on the pull request; the intake takes the files by their hashes.

## Owed

| Item | Per cent | Missing |
| --- | --- | --- |
| Every room at the middle of its kind: floor covered | 92 | 49 of 91 rooms there; measured by interior/full.py |
| Every room at the middle of its kind: walls used | 97 | 66 of 91 rooms there; measured by interior/full.py |
| One clean picture of every room, recorded with tools/handover.py | 0 | none recorded yet |
| Every picture read cold, its findings cured and recorded | 0 | 16 rooms read before this rule, none by it |
| Reed, mat, thatch and glass sheets on the shared recipes | 95 | glass moved to the shared recipe; the two woven sheets kept, with the reason under 'decided' |
| Cost: the shell and the furnished room each held to its own limit | 70 | one test holds the furnished palace to the limit of a bare shell |
| Goods on every new table and shelf, no line twice | 95 | 954 rows told, none twice; 8,954 held things laid; what found no room on a top is left to the lead's code |
| Export, records, counts and tests after the furniture | 0 | follows the furniture |
| Hand-over written | 0 | last |

## Every item

The mark of a room is a reader's, who has no brief and is shown one picture; the builder's own marks do not count. Parts that are checks are scored by the check. Good stands at 92; basic at 80, and at 90 once it is cured and what is left is taste; broken at 60. Lowest first. `interior/worklog.py` writes this from `draft/seen.json` and `interior/worklog.json`.

| Item | Kind | Stands at | Missing | Commit |
| --- | --- | --- | --- | --- |
| Canal04Return1.2 | room | 60 | Left view, left: the stone niche block is built over the window, burying the left half of its stone surround and part of the glass. Left view, above the bench: a vault rib ends on the timber wall band with no corbel unde... | cured once |
| Canal05Return1 | room | 60 | Bottom left view: the drying rack stands inside the slatted table, and its near pair of poles goes through the table top and comes out below. Same view, far right corner: the robes and their peg rail are pushed into the ... | cured once |
| Canal08 | room | 60 | Bottom left: the chimney hood is built over a window, and only the left edge of the window's stone surround shows beside it. Top view, right, at the head of the stair: the vault ribs end above the parapet on a broken-loo... | cured once |
| Canal08Return1 | room | 60 | Top left, on the tall dresser: the stack of folded cloth is too high and goes into the vault and the foot of the rib. Same dresser: all its open shelves are empty, in a room meant to sell goods. Bottom left, right side: ... | cured once |
| Canal14 | room | 60 | Top right, upper right corner: a ceiling beam runs straight into the top of the window arch, through its keystone and across the reveal. Bottom left, middle: a wall shelf is fixed across the cane shutter, its brackets on... | cured once |
| GuildGranary | room | 60 | Top view, right: a plank wall shelf runs across the lower part of the lattice window, its end and bracket standing in front of the glass with no wall behind to hold them. Top view, bottom right: the grain in the bin is a... | cured once |
| NineReturn1.1 | room | 60 | Middle right view: the big woven mat hangs partly past the end of its wall, so its left side and lower rod hang in the open doorway beside the pier with nothing behind them. Top view: the wall over chest and bench is a w... | cured once |
| Canal26 | room | 80 | Broken: first view, right, the round pot by the door seems to hover above the tiles, with no shadow or contact under it; the same at the two jars in the lower left view. Blocked: second view, the loom stands straight acr... | first reading |
| Canal28 | room | 80 | Basic material: walls, floor, ceiling, door, stair and furniture all have the same brown streaked grain in the same tone, so door, clothes rail and shelves sink into the wall; a finished room would part them by wood, pai... | first reading |
| ConclaveOne | room | 80 | Not itself: no counter, goods or scales, only scrolls, a chest and a bed. Basic form: the scrolls are six-sided bars with a six-sided hole and hard edges, dozens of them in full view; finished ones would be round, with w... | first reading |
| HideStore | room | 80 | Roof, middle right and bottom right: the boards sweep in a curve towards the gable and their grain bends and smears with them; a finished roof has straight boards on straight rafters, with a board or batten where they me... | first reading |
| NineReturn1 | room | 80 | Dresser, left picture: some fifteen cups of only two models stand upright in even rows, and the wooden ones are coarse facetted tubes with plank grain and no rim, hoop or handle; plates, jugs and gaps are missing. Left p... | first reading |
| ResinShopReturn1 | room | 80 | Vault ribs, top picture: they are thin bands that bend at a hard angle in the middle of the ceiling and run into each other without a keystone or boss; a finished vault has ribs in a true curve that meet at a carved ston... | first reading |
| every owner's look in the owner's rooms | part | 90 | 25 rooms carry `whose`; the owners' things are listed in the pull request; small wrong things in the front rooms are goods rows | this commit |
| Canal03 | room | 90 | Third row right: the stair hall is empty, with bare floor and bare walls under and beside the flight and only a jar and two baskets at the far end; a store would have goods, tools or racks there. Same view: the stair fli... | cured once |
| Canal04 | room | 90 | Top view: almost the whole picture is bare plaster with one lamp and one woven disc; a store or works would have racks, tools or stock on it. Top view, right: the wall end is a plain square edge from top to bottom, its p... | cured once |
| Canal04Return1.1 | room | 90 | Top left: the dark table is pushed end-on against the display rack in the middle of the floor, and the herb bunch at its far end looks sunk in the table top; there is no counter to show where one buys. Top right: the upp... | cured once |
| Canal10 | room | 90 | All views: at every door and window a strip of bare wall plaster shows between the face casing and the inner lining (clearest round the door, top right, where the blue wall band also shows in the gap); a finished frame w... | cured once |
| Canal13 | room | 90 | Left view: the shelf unit at the far left is all but empty, with one bottle on top. Both views: stock is very thin, the same pointed cone and orange gourd repeated on the counter, side table and rack; a general store wou... | cured once |
| Canal19 | room | 90 | Left view, bottom middle: a row of plank crates stands on the hearth slab right against the fire mouth and hides part of the fire; nobody would store wood boxes there, the hearth should be clear. Both views, middle: the ... | cured once |
| Canal22 | room | 90 | Left view, centre: the wall end beside the door is closed by a thin, flat, pale strip that steps in and out with the dado like a cut section, with no corner post, quoin or rounded plaster edge. Right view, right: the bra... | cured once |
| Canal25Return1 | room | 90 | All views, ceiling: the vault ribs do not run in clean curves; they kink where they meet, and small boss blocks sit beside or part way along the ribs and not on the crossings (top view upper left and centre, bottom right... | cured once |
| Canal25Return2 | room | 90 | Right view, left: five identical tall teal strips stand on small round feet at equal spacing on a stone shelf; they are plain flat bars and cannot be recognised as any object. The same stone shelf is a bare slab with no ... | cured once |
| TearFactors | room | 90 | Right view, right half: the wall beside the hearth is a wide blank red and cream field with one jar at its foot. Left view, middle: two identical strings of white bulbs are the only things on the wall. Left view, table: ... | cured once |
| beds | part | 92 | none; a bed or a bunk place for each of the 98 people where their day says they sleep | this commit |
| doors and ways | part | 92 | none; walked in the rooms' collision | f03a15cc |
| fires and lamps | part | 92 | none | f03a15cc |
| hearths, all of them | part | 92 | logs now rest on each other and on the bed; before, two of three stood in the air | this commit |
| reed, mat, thatch, glass sheets | part | 92 | Glass is on the shared recipe; the woven sheets are photographs that repeat both ways, which the shared atlas does not | 44fe9192 |
| Canal01 | room | 92 | Small faults only. Top, right of the door: the three curved staves beside the hung saw frame sit on bare plaster with no peg or cord. Bottom right: the two corbels on the long orange wall carry no rib or beam; a finished... | first reading |
| Canal01Return1 | room | 92 | Beds, all views: one two-tier bunk is seen for a large house of several rooms, so sleeping reads weaker than eating. Lower right view: long bare plaster with two shelves that hold one cup and one loaf between them; cloth... | cured once |
| Canal02 | room | 92 | Upper landing, lower right view: the long right wall and the floor beside the rail hold only a hanging, a rug and a few jars, and there are no books near the desk. Scroll piles in the cases, top view: the same scroll wit... | cured once |
| Canal02Return1 | room | 92 | Middle right view: the store room has a wide bare wall with one nearly empty shelf, a line of small boxes at its foot and an open bare floor; stacked goods or racks are missing. Lower left view: chests and boxes stand si... | cured once |
| Canal03Return1 | room | 92 | Upper right view: the middle of the large tiled floor is empty and the long bench holds only a tub and pegs, so the work done is not told. Lower right view: two wall shelves carry one or two small things each. Sacks, bot... | cured once |
| Canal04.1 | room | 92 | Top view, far end by the robes: the top of the door arch runs into the cornice, the vault rib and the corbel, so three stone pieces cross with no clean join. Top view, right: the open rack stands in front of a window. Bo... | cured once |
| Canal04Return1 | room | 92 | Small faults: far left, the hung feathers fade into the plaster as smeared, half see-through streaks. The long wall over the table is bare between the lamp and the two plates, where a store would have shelves or hooks. | first reading |
| Canal04Return1.3 | room | 92 | Small faults: the walls on both sides of the window are bare but for one lamp, where a home would have a shelf, cloth or hung things. Right: a loaf lies straight on the cane top with no dish or board. | first reading |
| Canal05 | room | 92 | Left view: the wall shelf holds only a thin flat thing and the bench only a cup and a few tools, with a wide bare wall above. Palm bunch, right view at the top: it hangs in front of the chimney with no hook or cord in th... | cured once |
| Canal06 | room | 92 | Bottom right: the feather hanging is hung half across the stones of the door arch, and its rod runs from the arch into the corbel, so it has no clear piece of wall. Top left: the wall shelf by the door is empty. Bottom l... | cured once |
| Canal07 | room | 92 | Small faults: top right, the cooking pot sits half off the hearth edge while the pot crane over the fire hangs empty. Top right: the cane rack stands in front of the framed wall recess and hides it. Bottom left: the hung... | first reading |
| Canal09 | room | 92 | Top view, upper right, and bottom left, above the left window: the corbels over the windows are cut down to one flat slab of stone, while the others have three steps, so the ribs seem to rest on a broken piece. Bottom le... | cured once |
| Canal11 | room | 92 | Basic material: the rolls stacked on the left table are speckled noise with a dark D-shaped patch on each end; a finished one would show the wound edge. Basic form: the wardrobe's hinges at right are flat plain gold stri... | first reading |
| Canal11.1 | room | 92 | Through each other: the point stones of the window arches run up over the stone cornice in place of stopping under it or being cut into it. Basic material: the grain in the bin at lower left is a smooth yellow sheet with... | first reading |
| Canal12 | room | 92 | Left view: the open rack stands in front of the right-hand window and hides part of it. Right view, middle: the stone niche is a square block set against the plaster with no cap or moulding at its top, and a chair is pus... | cured once |
| Canal12.1 | room | 92 | Basic form: the wooden thing on the left wall is two flat plank squares with two pins under them, and its use cannot be told. Empty: the upper wall at left, from the window to the door, is a large bare field of orange pl... | first reading |
| Canal13.1 | room | 92 | Not itself: nothing here is a store or a workplace, there are no goods, tools, bins or work bench. Through each other: the point stones of the window arches run over the cornice, most plainly at the right window. Basic f... | first reading |
| Canal15 | room | 92 | Basic form: the reed roof meets the wall in one straight cut line and the bamboo rafters stop blunt at it, with no wall plate, lashing or overhang. Basic form: the grid of wall panels repeats the same woven square with t... | first reading |
| Canal16 | room | 92 | Through each other: the firewood rack stands so tight on the right corner of the fire pit that its thin posts and rail cross the kerb stones. Basic form: the deep board lining of the opening in the right view is one plai... | first reading |
| Canal16Stilt | room | 92 | Not clear: the rack over the bench in the right corner is layers of short slats between posts that lean out, like a piece of furniture hung on the wall, and its use cannot be told. Empty: the long shelf left of the windo... | first reading |
| Canal17 | room | 92 | Basic material: the pointed trim round the niche at right is a smooth tube in one flat yellow, with no joints, brush marks or chips. Basic form: the niche holds only one small pale ball, and the wall's key-pattern band r... | first reading |
| Canal17Stilt | room | 92 | Broken: behind the striped hanging left of the loom a short piece of rope band crosses the wall and stops dead on the left, joined to nothing, over a patch of wall of a different colour. Empty: for a shop the counter car... | first reading |
| Canal18 | room | 92 | Long wall right of the hearth, top view: bare plaster above a boarded counter that has nothing on it. Lower right view: a bare plaster wall with a window and the end of a stair rail, with nothing hung. Lower left view: t... | cured once |
| Canal18Stilt | room | 92 | Basic form: the small wooden things on the right wall are flat plank squares with pins, and their use cannot be told. Basic form: the reed roof meets the wall in a straight cut line and the rafters end blunt, with no wal... | first reading |
| Canal19.1 | room | 92 | Basic material: the rolls in the cabinet are speckled noise with a slit for an end, with no wound edge. Empty: the wide wall over the stone bench and the desk has nothing hung on it. Through each other: the point stones ... | first reading |
| Canal20 | room | 92 | Wall rail, lower right view at the left: the dark rail turns bright white behind the hanging tray, as if it were polished metal; it should stay dark wood. Gable plaster, top view: the grey upper field meets the yellow wa... | cured once |
| Canal21 | room | 92 | Floating: the bunch of dark herbs at top centre of the left view hangs by its point against the vault, with no cord, hook or beam seen. Lying down though made to hang: a like bundle lies flat on the table in the right vi... | first reading |
| Canal22.1 | room | 92 | Books, whole room: one book on the table, one or two on top of the cabinet and a few scrolls; the lattice doors show only dark behind them, so the place of learning has almost no books to see. Red stepped band, left abov... | cured once |
| Canal23 | room | 92 | Top view, middle: the slatted wall rack over the sacks is empty. Top view and middle right: the sack piles are the same smooth pillow laid in the same pose, with no slump, tie or spill. Middle left: the long upper wall b... | cured once |
| Canal23Stilt | room | 92 | Small: the reed ceiling meets the plank wall in a raw straight line with no wall plate or lashing. Small: the wall lamp sits hard down on the shelf at right, its base touching the board, so the two read as one collided t... | first reading |
| Canal24 | room | 92 | Basic form: top left view, the two under-stair panels (dark green and dark red) are flat boards with no handle, hinge or latch, so they do not read as doors. Repeated: the woven wall panel shows the same weave and same s... | first reading |
| Canal24Return1 | room | 92 | Top view, front table: the lower diagonal brace ends in the air under the table top, short of the right leg; it should be let into a leg or rail. Top view, left half: the floor between door and counter is empty and the c... | cured once |
| Canal25 | room | 92 | Not quite itself: tables, stools and beds outweigh the goods, and no counter is in view, so it reads as a tavern or home before a shop. Small: top right view, the stack of four bales stands in the middle of the floor in ... | first reading |
| Canal25Return2.1 | room | 92 | Not quite itself: nothing marks it as a home, no bed, hearth or cupboard in view. Basic form: the big rolls on the right table have flat ends with a D-shaped mark in place of a wound spiral. Small: painted frieze pattern... | first reading |
| Canal26.1 | room | 92 | Basic form: the warp threads on the loom are few, thick and evenly spaced like bars, far too open for the dense cloth below; a finished loom has close fine threads. Small: the bamboo panel behind the wall shelf has a pal... | first reading |
| Canal27 | room | 92 | Right view, right of the bed: the stone basin's rim has long streaks that look like wood grain, and it stands dry with no spout, drain or wet mark, tight against the bed head. Both views: the bottles are a few plain shap... | cured once |
| Canal27.1 | room | 92 | Empty: the whole upper left wall is bare plaster but for one lamp. Basic form: the yellow blanket in front is a smooth slab without fold or sag. Small: only two beds are in view, so it reads as a private room as much as ... | first reading |
| Cardruhn | room | 92 | Basic form: the chimney hood is one bare tapering plane with sharp edges, no corner stones, joints or cap where it meets the cornice. Basic material: the inside of the hearth is a flat orange-brown face with no brick, so... | first reading |
| Cardruhn.1 | room | 92 | Small: the framed red panel at right is a painted wall pattern crossed by stray pale dashes, so it reads neither as cloth nor as mural. Small: a pale smudge sits on the red dado band above the chest. Small: the chest and... | first reading |
| DockTavern | room | 92 | Small: top right view, a carved strip on the far wall is a bare board with nothing hung on it. Small: top left view, the bale stack fills the room in front of the door and leaves little way to it. Repeated: the same diam... | first reading |
| MerchantHall | room | 92 | Basic form: the pillar's foot at left is a plain dark block of three or four stones with sharp edges, no moulding or collar where the timber stands on it, and its dark stone matches nothing else in the room. Small: the c... | first reading |
| Nine | room | 92 | Candle rack, right: none of the candles burns, though it stands beside a shrine in use. Pews: the same settle with the same two red cushions is used at least four times in view. | first reading |
| Nine.1 | room | 92 | Floor, middle: a bowl and a cup lie in the walkway beside the mat, with no table or stool to have come from. Both long walls: above the lamps the plaster is bare for the whole length, with one shelf on the left. | first reading |
| OldKeep | room | 92 | Not clearly a guard room: one armour stand (middle right) is all there is; no weapon rack, shields or weapons are in view, while melons, scrolls and herbs are. Middle left: a green goblet stands alone on the open floor b... | first reading |
| OldKeepReturn1 | room | 92 | Bunks, second row and bottom left: the upper beds have no ladder or step in view. Top left: the long wall over the two beds is bare plaster, with no peg, shelf or hanging. Tables: nearly every one carries the same few me... | first reading |
| OldKeepReturn1.1 | room | 92 | Hangings: the same red diamond rug hangs in four of the five pictures. Middle left: the upper bunk has no ladder or step in view. Bottom left: the wall above the beds is bare but for one rug; pegs, shelves and the sleepe... | first reading |
| ResinShop | room | 92 | Craft is thin: bottles, gourds and a drawer cupboard are there, but no mortar, still, scales or resin is seen, so it could be a grocer's. Bottom right and third row left: whole walls of large blocks are bare, with nothin... | first reading |
| Riana | room | 92 | Left view, middle: the large sloping plank desk is empty, with no sheet, ink or book on it, and its base is a plain rendered block with one key band and no foot moulding. Right view, top: the window's peak stone runs up ... | cured once |
| Riana.1 | room | 92 | Right picture: the wall shelf beside the door is empty. Racks in both pictures: only a few books, all lying flat, with most of each board bare; standing books, scrolls and writing things are missing. Left picture: the sh... | first reading |
| SaintRoris | room | 92 | Neither view shows an altar, image or offering place, so only the candles and the basin say what is done here. Walls behind the arches: large bare blocks, with one shelf of cups in the right picture and one hanging in th... | first reading |
| SaintRorisReturn1 | room | 92 | All views, ceiling: the ribs bend in straight steps at the crossings and do not flow into one another. All views: the high pointed chair is one model used everywhere, mostly without a sign of use. Walls and vault use ver... | cured once |
| SaltriceQueen | room | 92 | Wood: walls, barrels, chests, racks and benches all carry the same coarse dark grain at much the same scale, so the furniture sinks into the walls; planed, worn or paler wood is missing on the used pieces. Bottom left: t... | first reading |
| StoneMarket | room | 92 | Left picture, centre: a large stepped round pedestal carries only a bare stone top; water, a figure, goods or wear that would tell its use are missing. Left picture: no stall or price board marks a seller's place, and th... | first reading |
| TearFactors.1 | room | 92 | Right picture: the same pointed window three times above a row of chests, with nothing hung or set between them. Left picture, wall shelves: only a scroll, a candle and two cups on two long boards. | first reading |
| TollClerk | room | 92 | Top left: wide bare plaster left of the door and a bare tile floor before it. Toll work: scrolls are there, but no coin box, scales or counter for those who pay is seen. Scroll bundles: the same tied pair lies on the cup... | first reading |
| TollClerkReturn1 | room | 92 | Bottom right, right of the desk: a bookcase stands across half of the window and blocks its light and sill. Same window: its arch stones run up into the cornice with no return in the moulding. Bottom left, left of the st... | cured once |
| cost, by docs/cost.md | part | 93 | none over a limit. Furthest over the 1,500 aim: the walls of Canal14 (3,924), Canal09 (3,922) and GuildGranary (3,781), one shape a room wide; two beds at 2,220 | this commit |
| every bed, seat and work place reached on foot | part | 95 | 1,239 checked, 0 out of reach | this commit |
| furnishing check, all 91 | part | 95 | 0 faults in 91 rooms; no hung thing over another (205 pairs were) or over a window (31 were) | this commit |
| furniture as game models | part | 95 | none; 84 pieces, both sides of every panel drawn, measured by backs.py | this commit |
| goods rows that name what lies there | part | 95 | none; 788 rows of 881 name their household's own things, no two the same | this commit |
| repository tests | part | 95 | 391 files, 1,547 tests, none failing | this commit |
| what every interior gives the player | part | 95 | none; 91 of 91 give something to use, 24 changed use, homes 22 per cent, 50 of 72 buildings open by day (USES.md) | 23c02b77 |
| plaster | part | not marked | quiet limewash; no reader marks a sheet by itself | this commit |
| MothArms | room | not marked | its new picture is not read yet |  |
| MothBarracks | room | not marked | its new picture is not read yet |  |
| MothBond | room | not marked | its new picture is not read yet |  |
| MothCaptain | room | not marked | its new picture is not read yet |  |
| ThornPalace | room | not marked | its new picture is not read yet |  |
| TwoLanterns | room | not marked | its new picture is not read yet |  |
| TwoLanternsReturn1 | room | not marked | its new picture is not read yet |  |
| Ulvarys | room | not marked | its new picture is not read yet |  |
| Vicecanons | room | not marked | its new picture is not read yet |  |
| Vicecanons.1 | room | not marked | its new picture is not read yet |  |
| Votives | room | not marked | its new picture is not read yet |  |
| WestForge | room | not marked | its new picture is not read yet |  |

## How full each room is

Floor covered and walls used, each beside the middle of its kind (docs/rooms-for-furnishing.md), from `interior/full.py`. Furthest first.

| Room | Kind | Floor | Walls | Per cent |
| --- | --- | --- | --- | --- |
| MothBond | guard room | 12% of 23% | 46% of 65% | 53% |
| Canal04 | store or works | 13% of 24% | 32% of 59% | 53% |
| Canal25Return1 | home | 18% of 28% | 70% of 73% | 64% |
| Canal23 | home | 19% of 28% | 58% of 73% | 66% |
| MothArms | general store | 14% of 20% | 54% of 62% | 69% |
| MothCaptain | guard room | 16% of 23% | 68% of 65% | 70% |
| TwoLanternsReturn1 | home | 20% of 28% | 71% of 73% | 72% |
| Canal18 | home | 21% of 28% | 57% of 73% | 74% |
| Canal04Return1.2 | home | 21% of 28% | 72% of 73% | 74% |
| ResinShop | apothecary | 17% of 23% | 52% of 60% | 75% |
| Canal21 | home | 22% of 28% | 67% of 73% | 79% |
| GuildGranary | store or works | 25% of 24% | 46% of 59% | 79% |
| Vicecanons | guard room | 18% of 23% | 70% of 65% | 79% |
| Canal05Return1 | home | 22% of 28% | 70% of 73% | 79% |
| TwoLanterns | home | 23% of 28% | 72% of 73% | 81% |
| Canal27 | bunkhouse | 24% of 24% | 54% of 66% | 81% |
| Canal24 | home | 23% of 28% | 79% of 73% | 82% |
| Nine.1 | home | 24% of 28% | 86% of 73% | 84% |
| Canal26.1 | store or works | 20% of 24% | 57% of 59% | 85% |
| ThornPalace | hall | 16% of 19% | 66% of 57% | 85% |
| Canal03Return1 | store or works | 21% of 24% | 76% of 59% | 87% |
| Canal15 | home | 24% of 28% | 76% of 73% | 87% |
| OldKeep | guard room | 20% of 23% | 58% of 65% | 87% |
| Canal05 | home | 24% of 28% | 68% of 73% | 87% |
| Canal28 | store or works | 21% of 24% | 68% of 59% | 88% |
| Canal01 | store or works | 21% of 24% | 57% of 59% | 88% |
| Canal10 | apothecary | 20% of 23% | 68% of 60% | 89% |
| Canal03 | store or works | 21% of 24% | 60% of 59% | 89% |
| Canal04Return1.3 | home | 25% of 28% | 65% of 73% | 89% |
| Canal17 | home | 25% of 28% | 78% of 73% | 89% |
| Ulvarys | store or works | 22% of 24% | 77% of 59% | 90% |
| Canal07 | home | 25% of 28% | 66% of 73% | 90% |
| Canal19 | general store | 21% of 20% | 56% of 62% | 90% |
| Canal04Return1 | store or works | 25% of 24% | 53% of 59% | 91% |
| OldKeepReturn1.1 | bunkhouse | 22% of 24% | 62% of 66% | 91% |
| Canal27.1 | bunkhouse | 24% of 24% | 60% of 66% | 91% |
| Canal20 | store or works | 22% of 24% | 68% of 59% | 92% |
| MothBarracks | bunkhouse | 22% of 24% | 67% of 66% | 92% |
| NineReturn1.1 | bunkhouse | 22% of 24% | 70% of 66% | 92% |
| Canal16 | home | 26% of 28% | 85% of 73% | 92% |
| Canal14 | inn | 23% of 25% | 64% of 61% | 93% |
| Canal16Stilt | home | 34% of 28% | 68% of 73% | 93% |
| SaintRoris | temple | 21% of 16% | 51% of 55% | 93% |
| ResinShopReturn1 | store or works | 22% of 24% | 65% of 59% | 93% |
| DockTavern | inn | 24% of 25% | 70% of 61% | 94% |
| Canal25Return2 | store or works | 23% of 24% | 77% of 59% | 94% |
| Canal08 | general store | 22% of 20% | 59% of 62% | 95% |
| Canal04Return1.1 | general store | 19% of 20% | 65% of 62% | 95% |
| Canal25Return2.1 | home | 27% of 28% | 80% of 73% | 95% |
| Canal01Return1 | bunkhouse | 23% of 24% | 70% of 66% | 96% |
| NineReturn1 | inn | 26% of 25% | 59% of 61% | 97% |
| Canal04.1 | rich house | 20% of 21% | 59% of 54% | 97% |
| Canal13 | general store | 22% of 20% | 60% of 62% | 97% |
| Canal02Return1 | general store | 20% of 20% | 63% of 62% | 98% |
| Canal09 | home | 27% of 28% | 82% of 73% | 98% |
| SaintRorisReturn1 | home | 27% of 28% | 87% of 73% | 98% |
| Canal06 | rich house | 21% of 21% | 65% of 54% | 98% |
| OldKeepReturn1 | bunkhouse | 24% of 24% | 69% of 66% | 98% |
| Riana.1 | books and learning | 17% of 12% | 42% of 43% | 98% |
| SaltriceQueen | store or works | 24% of 24% | 70% of 59% | 99% |
| Canal11.1 | home | 28% of 28% | 74% of 73% | 99% |
| WestForge | smith | 22% of 21% | 64% of 64% | 99% |
| TollClerk | hall | 19% of 19% | 62% of 57% | 99% |
| Canal02 | books and learning | 14% of 12% | 46% of 43% | 100% |
| Canal08Return1 | general store | 21% of 20% | 63% of 62% | 100% |
| Canal11 | rich house | 22% of 21% | 55% of 54% | 100% |
| Canal12 | rich house | 23% of 21% | 54% of 54% | 100% |
| Canal12.1 | rich house | 21% of 21% | 57% of 54% | 100% |
| Canal13.1 | store or works | 24% of 24% | 64% of 59% | 100% |
| Canal17Stilt | general store | 27% of 20% | 70% of 62% | 100% |
| Canal18Stilt | home | 32% of 28% | 74% of 73% | 100% |
| Canal19.1 | store or works | 25% of 24% | 62% of 59% | 100% |
| Canal22 | books and learning | 31% of 12% | 57% of 43% | 100% |
| Canal22.1 | books and learning | 21% of 12% | 61% of 43% | 100% |
| Canal23Stilt | home | 36% of 28% | 78% of 73% | 100% |
| Canal24Return1 | general store | 22% of 20% | 67% of 62% | 100% |
| Canal25 | general store | 20% of 20% | 62% of 62% | 100% |
| Canal26 | general store | 21% of 20% | 64% of 62% | 100% |
| Cardruhn | rich house | 24% of 21% | 54% of 54% | 100% |
| Cardruhn.1 | rich house | 22% of 21% | 78% of 54% | 100% |
| ConclaveOne | general store | 22% of 20% | 64% of 62% | 100% |
| HideStore | general store | 20% of 20% | 65% of 62% | 100% |
| MerchantHall | general store | 20% of 20% | 73% of 62% | 100% |
| Nine | temple | 19% of 16% | 64% of 55% | 100% |
| Riana | books and learning | 17% of 12% | 52% of 43% | 100% |
| StoneMarket | general store | 26% of 20% | 63% of 62% | 100% |
| TearFactors | inn | 26% of 25% | 64% of 61% | 100% |
| TearFactors.1 | home | 29% of 28% | 81% of 73% | 100% |
| TollClerkReturn1 | books and learning | 13% of 12% | 60% of 43% | 100% |
| Vicecanons.1 | rich house | 21% of 21% | 79% of 54% | 100% |
| Votives | general store | 23% of 20% | 65% of 62% | 100% |

## Left at 90

Seen, written down, and not cured now.

- Nine: three pews in a large nave; more would shut the way to its side shrines
- ThornPalace: one table and one chair many times over, and the zigzag band in most of its rooms
- DockTavern: the bar is not in the first view from the door
- Cardruhn: the hood and a headboard are large in the first view
- SaintRoris: evenly lit, no one thing leads the eye in the first view
- MerchantHall: one brown through the hall
- Canal19: long plain walls between the shelves
- TwoLanterns: dark away from its lamps
- Bed pillows a little sharp at their edges
- The walls of Canal14, Canal09 and GuildGranary are one shape a room wide (3,781 to 3,924 triangles, under the limit of 6,000)
- 27 to 48 models a room, where Skyrim rooms run to about 80
- Canal01Return1: one plain wall of 8 m beside the practice floor
- TwoLanternsReturn1: its first room is plain; the sleepers' mats are in the rooms behind it
- About 90 hangings came down where two shared one place or one covered a window; six walls now have a window and no cloth
- Ulvarys and the Saltrice Queen: dark between their lamps
- Canal14: bright and sparse for its size
- Canal01: the blades by the peg rail have pegs too small to see from the door
- Nine: its five side niches are the same
- HideStore: two crates in the middle of the floor

## Decided here

- House uses: the 25 houses with none of the cast in them became a shop, a workroom, a store or a room to let of a person already in the records (USES.md has each reason).
- House Threeth: Galyn and Shaleen on the street floor, Cuts-Her-Own-Row and Paalu above, as the cast has them.
- Canal18: a spare key in place of a hireling.
- Canal25Return1 stays empty and for sale.
- The five homes short of a bed got one each; bunks count as two places.
- A part export puts its own rows into the shared files; the full one is no longer needed for a change to some rooms.
- Goods in bulk (bales, sacks by the pile, a rice bin) are modelled, because held sacks come one at a time and forty are forty draws. No loose thing is.
- No fire burns aboard the Saltrice Queen; every cooking pot hangs over a fire of its own (checked in the records of all 91).
- An owner's signature things get a place of their own in a room's plan, or are put in by `interior/hand.py`, where only what fills a wall gives way.
- Vicecanons: the benches that face one seat stand in the council hall; the officers' own rooms have the clerk's desk and the lanterns.
- The woven and reed walls keep their photographed sheets: a wall 6 m long needs a sheet that repeats both ways, and the shared fibre sheet is an atlas of rows. The window and lamp glass is on the shared recipe.
- The palace is held to two limits: its bare shell to the limit of a shell, and the furnished whole to Skyrim's nine in ten (tests/test_thorn_interior.py).
- interior/full.py measures how full a room is, one row an interior; the second counter (fullness.py, one row a storey) went, so that there is one.
- A held piece with no fair stand-in is left out of the pictures: such a room is a little barer on its sheet than in the game.
- Canal23 stands at the barest tenth of a home and not at the middle: its five rooms are of 19 to 28 m2, two flights go through them and every long wall has a window or a door in it.
- The hole of a stairwell counts neither as bare floor nor as bare wall in interior/full.py: nothing can stand there.
- The sheets for our own readers draw the goods of rooms/loose as stand-ins at their measured size: without them the first reader called 14 of 17 rooms basic for bare tops alone, which no player will see. A held piece that would be a block is still left out (progress/rooms/README.md).
