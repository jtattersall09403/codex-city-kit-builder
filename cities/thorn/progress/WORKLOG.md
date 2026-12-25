# Thorn inside: work log

At 90 or over: 29 of 105 (53 not yet read)

Furthest behind: Canal02 (60); Canal02Return1 (60); Canal03 (60); Canal03Return1 (60); Canal04.1 (60).

## The rules that bind this work

- Main furniture (floor covered, walls used) is ours; small stores, hangings and goods are added by the lead's code afterwards.
- Reach the middle figure of the kind with another working part of the same life, never by repeating a thing and never by blocking a way; at the middle a room is done and is not filled further.
- No loose thing is modelled. Every table and shelf keeps a goods row, and no line of what lies there is said twice.
- Shells, doors and signs stay as they are. No new people, quests, signs, banners or companions.
- Nothing Nordic. No plants modelled in pots, no modelled flames, no Hist.
- A front room never gives its owner away: TwoLanterns, HideStore, Cardruhn (and no bone, body or coffin in Cardruhn).
- MothCaptain keeps clear floor for two; Canal25Return1 stays empty and for sale.
- A made piece has real joinery, is inspected up close and stays within its limits; held pieces first where one of the right hand exists.
- Our own readers read, by the message tools/handover.py prints and nothing else. Broken and basic are both faults and are cured in form and material, worst first; basic is never left at 90. Enough is: nothing broken, two pictures in three good.
- Only the new pictures are read again. Marks are the readers', not the builder's. Small faults alone go under 'left at 90'.
- One clean picture of every room goes over, recorded with tools/handover.py; a picture shown to anyone else draws made pieces only (ONLY_MADE=1).
- Send what is ready: intake is room by room. Nobody waits for a verdict.
- The four rooms of Fort Thornmoth (Moth...) belong to the fort's session: not touched, not exported, not handed over from here.
- Rooms under the barest tenth of their kind come first, the bookshop first of all; hand over in batches of about fifteen with the commit named on the pull request.
- A room keeps inside Skyrim's nine in ten; nothing is left basic to save triangles (docs/cost.md).
- Fetch before every push, never force, one line on the pull request at each push; the work log is current in the same commit as the work.

## Owed

| Item | Per cent | Missing |
| --- | --- | --- |
| Every room at the middle of its kind: floor covered | 93 | 48 of 91 rooms there; measured by interior/full.py |
| Every room at the middle of its kind: walls used | 97 | 70 of 91 rooms there; measured by interior/full.py |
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
| Canal02 | room | 60 | Bottom right, in the stairwell: a stone rib is cut off square and hangs with a free end across the open well, carrying nothing. Top left: the cornice of the first bookcase is pushed into the stone corbel, whose lower ste... | first reading |
| Canal02Return1 | room | 60 | Top, centre right: the three stone steps to the arched doorway stop short, and a strip of frieze and green wall still stands between the top step and the threshold; the steps should reach the sill. Top: a ceiling joist e... | first reading |
| Canal03 | room | 60 | Middle right: the stair runs up across a window, and only the tip of its stone arch shows above the balustrade; the window should be moved or left out. Top right: the stone pilasters on the wall stop in the air above the... | first reading |
| Canal03Return1 | room | 60 | Top left, behind the stair: a wall shelf with its bracket is fixed across the lower part of the window opening. Top left, ceiling: the great cross beam stops square just at the right-hand window's keystone with no corbel... | first reading |
| Canal04.1 | room | 60 | Bottom left: the large clay jar goes through the cane table, with neck and shoulders above the top and the body below it. Top centre: the towel rail stands at the table front with its thin post in the open space under th... | first reading |
| Canal04Return1.1 | room | 60 | Top left: the lattice window is stuck on a whole wall, since the yellow paint line runs on behind the lattice; it needs an opening with depth. A pot rack also stands across it. Top right: at the stair opening the joists ... | first reading |
| Canal05 | room | 60 | Left: the cleaver over the wall shelf floats, with a clear gap of wall between it and the board. Left, right edge: the hanging's rod runs into the stone corbel and lies across the cornice. Right: the palm bunch hangs in ... | first reading |
| Canal05Return1 | room | 60 | (1) Bottom left view, right wall: the yellow wall rail comes through the middle of the round wall basket as a bright bar. (2) Bottom left view, left front: the legs of the cloth-drying rack stand in the bed; one goes dow... | first reading |
| Canal06 | room | 60 | Middle right: a pure black triangle and a small black scrap lie on the cane table, a thing with its material or faces missing. Bottom right: the feather rail hangs across the stones of the door arch, partly in front of t... | first reading |
| Canal08 | room | 60 | Top, centre right: two arched frames on the stair wall are blocked with plain grey plaster, and the second is cut off by the stair so that only a splinter of its arch shows; they need to be real openings or go. Top right... | first reading |
| Canal08Return1 | room | 60 | Top left: a stone corbel is driven through the small barred wall opening in the corner, which also cuts into the cornice. Top left, right side: the back of the great cabinet stops short under its top, and the wall and pa... | first reading |
| Canal09 | room | 60 | Floating: a basket sits against the vault at upper right of the left view with no cord, hook or beam to hold it. Floating: the green bottle on the dresser in the back wall stands at head height with no shelf board to be ... | first reading |
| Canal10 | room | 60 | Lying down though made to hang: the bundles of dark leaves lie flat as pure black wedges on the wall shelf (top right view), on the pole table behind it and on the counter (top left view), with no leaf, stem or colour to... | first reading |
| Canal14 | room | 60 | Through each other: on the back wall of the first view a peg rail is fixed across the stone cornice and the foot of the vault, with a second bar hanging under it, far too high for anyone to reach. Through each other: in ... | first reading |
| Canal18 | room | 60 | Through each other: in the big top view a row of rough upright boards, like a garden fence, stands against the wall over the bench; the key-pattern band cuts across it and the boards do not come out below. Half of it is ... | first reading |
| Canal20 | room | 60 | Through each other: in the big top view a fence of rough upright boards stands against the left wall and runs on in front of the window; its tops cover the lower panes and the window sill cuts through its middle. Broken:... | first reading |
| Canal01Return1 | room | 80 | Bottom left, stairhead corner: the tall plank door is a bare slab jammed under a corbel and behind the parapet, with no frame, hinges, handle or landing in view; it needs a stone or timber surround like the other doors. ... | first reading |
| Canal04 | room | 80 | Left: the fire bed is one flat dark rectangle on the hearth top, with no rim, depth, coals, ash or grate, and no soot on the stone. Left: the hood is a smooth tapered block that comes straight down on the slab with no mo... | first reading |
| Canal04Return1.2 | room | 80 | Right of centre: the wall ornament is four thin strips, two straight and two waved, laid on the plaster; it has no frame, ends or carved ground, and its right end is cut off at the chimney hood. Centre: the hung basket i... | first reading |
| Canal12 | room | 80 | Empty: the wall shelf at left holds only one thin stick, and the whole right half of the long wall is bare plaster and painted band; one woven blind, one lamp and one shelf are all that is hung. Empty: no chest, table, r... | first reading |
| Canal13 | room | 80 | The same thing again: almost all the stock on the left shelf and the counter is one round gourd in one flat tan, only turned or sized differently; a finished store would have sacks, jars, tools, cloth and food. Empty: th... | first reading |
| Canal19 | room | 80 | The same thing again: two dressers of one make stand side by side with nearly the same rows of the same three cups (green goblet, pale beaker, wooden mug), upright and evenly spaced, down to the row on top; a finished sh... | first reading |
| Canal22.1 | room | 80 | Right, cabinet: a single book lies on top, the open shelf in the middle is empty and the lattice shows only black behind it. Left half: bare plaster from corner to window, no shelf, desk, chart or seat. A finished study ... | first reading |
| every owner's look in the owner's rooms | part | 90 | 25 rooms carry `whose`; the owners' things are listed in the pull request; small wrong things in the front rooms are goods rows | this commit |
| beds | part | 92 | none; a bed or a bunk place for each of the 98 people where their day says they sleep | this commit |
| doors and ways | part | 92 | none; walked in the rooms' collision | f03a15cc |
| fires and lamps | part | 92 | none | f03a15cc |
| hearths, all of them | part | 92 | logs now rest on each other and on the bed; before, two of three stood in the air | this commit |
| reed, mat, thatch, glass sheets | part | 92 | Glass is on the shared recipe; the woven sheets are photographs that repeat both ways, which the shared atlas does not | 44fe9192 |
| Canal01 | room | 92 | Small faults only. Top, right of the door: the three curved staves beside the hung saw frame sit on bare plaster with no peg or cord. Bottom right: the two corbels on the long orange wall carry no rib or beam; a finished... | first reading |
| Canal04Return1 | room | 92 | Small faults: far left, the hung feathers fade into the plaster as smeared, half see-through streaks. The long wall over the table is bare between the lamp and the two plates, where a store would have shelves or hooks. | first reading |
| Canal04Return1.3 | room | 92 | Small faults: the walls on both sides of the window are bare but for one lamp, where a home would have a shelf, cloth or hung things. Right: a loaf lies straight on the cane top with no dish or board. | first reading |
| Canal07 | room | 92 | Small faults: top right, the cooking pot sits half off the hearth edge while the pot crane over the fire hangs empty. Top right: the cane rack stands in front of the framed wall recess and hides it. Bottom left: the hung... | first reading |
| Canal11 | room | 92 | Basic material: the rolls stacked on the left table are speckled noise with a dark D-shaped patch on each end; a finished one would show the wound edge. Basic form: the wardrobe's hinges at right are flat plain gold stri... | first reading |
| Canal11.1 | room | 92 | Through each other: the point stones of the window arches run up over the stone cornice in place of stopping under it or being cut into it. Basic material: the grain in the bin at lower left is a smooth yellow sheet with... | first reading |
| Canal12.1 | room | 92 | Basic form: the wooden thing on the left wall is two flat plank squares with two pins under them, and its use cannot be told. Empty: the upper wall at left, from the window to the door, is a large bare field of orange pl... | first reading |
| Canal13.1 | room | 92 | Not itself: nothing here is a store or a workplace, there are no goods, tools, bins or work bench. Through each other: the point stones of the window arches run over the cornice, most plainly at the right window. Basic f... | first reading |
| Canal15 | room | 92 | Basic form: the reed roof meets the wall in one straight cut line and the bamboo rafters stop blunt at it, with no wall plate, lashing or overhang. Basic form: the grid of wall panels repeats the same woven square with t... | first reading |
| Canal16 | room | 92 | Through each other: the firewood rack stands so tight on the right corner of the fire pit that its thin posts and rail cross the kerb stones. Basic form: the deep board lining of the opening in the right view is one plai... | first reading |
| Canal16Stilt | room | 92 | Not clear: the rack over the bench in the right corner is layers of short slats between posts that lean out, like a piece of furniture hung on the wall, and its use cannot be told. Empty: the long shelf left of the windo... | first reading |
| Canal17 | room | 92 | Basic material: the pointed trim round the niche at right is a smooth tube in one flat yellow, with no joints, brush marks or chips. Basic form: the niche holds only one small pale ball, and the wall's key-pattern band r... | first reading |
| Canal17Stilt | room | 92 | Broken: behind the striped hanging left of the loom a short piece of rope band crosses the wall and stops dead on the left, joined to nothing, over a patch of wall of a different colour. Empty: for a shop the counter car... | first reading |
| Canal18Stilt | room | 92 | Basic form: the small wooden things on the right wall are flat plank squares with pins, and their use cannot be told. Basic form: the reed roof meets the wall in a straight cut line and the rafters end blunt, with no wal... | first reading |
| Canal19.1 | room | 92 | Basic material: the rolls in the cabinet are speckled noise with a slit for an end, with no wound edge. Empty: the wide wall over the stone bench and the desk has nothing hung on it. Through each other: the point stones ... | first reading |
| Canal21 | room | 92 | Floating: the bunch of dark herbs at top centre of the left view hangs by its point against the vault, with no cord, hook or beam seen. Lying down though made to hang: a like bundle lies flat on the table in the right vi... | first reading |
| cost, by docs/cost.md | part | 93 | none over a limit. Furthest over the 1,500 aim: the walls of Canal14 (3,924), Canal09 (3,922) and GuildGranary (3,781), one shape a room wide; two beds at 2,220 | this commit |
| every bed, seat and work place reached on foot | part | 95 | 1,239 checked, 0 out of reach | this commit |
| furnishing check, all 91 | part | 95 | 0 faults in 91 rooms; no hung thing over another (205 pairs were) or over a window (31 were) | this commit |
| furniture as game models | part | 95 | none; 84 pieces, both sides of every panel drawn, measured by backs.py | this commit |
| goods rows that name what lies there | part | 95 | none; 788 rows of 881 name their household's own things, no two the same | this commit |
| repository tests | part | 95 | 391 files, 1,547 tests, none failing | this commit |
| what every interior gives the player | part | 95 | none; 91 of 91 give something to use, 24 changed use, homes 22 per cent, 50 of 72 buildings open by day (USES.md) | 23c02b77 |
| plaster | part | not marked | quiet limewash; no reader marks a sheet by itself | this commit |
| Canal22 | room | not marked | its new picture is not read yet |  |
| Canal23 | room | not marked | its new picture is not read yet |  |
| Canal23Stilt | room | not marked | its new picture is not read yet |  |
| Canal24 | room | not marked | its new picture is not read yet |  |
| Canal24Return1 | room | not marked | its new picture is not read yet |  |
| Canal25 | room | not marked | its new picture is not read yet |  |
| Canal25Return1 | room | not marked | its new picture is not read yet |  |
| Canal25Return2 | room | not marked | its new picture is not read yet |  |
| Canal25Return2.1 | room | not marked | its new picture is not read yet |  |
| Canal26 | room | not marked | its new picture is not read yet |  |
| Canal26.1 | room | not marked | its new picture is not read yet |  |
| Canal27 | room | not marked | its new picture is not read yet |  |
| Canal27.1 | room | not marked | its new picture is not read yet |  |
| Canal28 | room | not marked | its new picture is not read yet |  |
| Cardruhn | room | not marked | its new picture is not read yet |  |
| Cardruhn.1 | room | not marked | its new picture is not read yet |  |
| ConclaveOne | room | not marked | its new picture is not read yet |  |
| DockTavern | room | not marked | its new picture is not read yet |  |
| GuildGranary | room | not marked | its new picture is not read yet |  |
| HideStore | room | not marked | its new picture is not read yet |  |
| MerchantHall | room | not marked | its new picture is not read yet |  |
| MothArms | room | not marked | its new picture is not read yet |  |
| MothBarracks | room | not marked | its new picture is not read yet |  |
| MothBond | room | not marked | its new picture is not read yet |  |
| MothCaptain | room | not marked | its new picture is not read yet |  |
| Nine | room | not marked | its new picture is not read yet |  |
| Nine.1 | room | not marked | its new picture is not read yet |  |
| NineReturn1 | room | not marked | its new picture is not read yet |  |
| NineReturn1.1 | room | not marked | its new picture is not read yet |  |
| OldKeep | room | not marked | its new picture is not read yet |  |
| OldKeepReturn1 | room | not marked | its new picture is not read yet |  |
| OldKeepReturn1.1 | room | not marked | its new picture is not read yet |  |
| ResinShop | room | not marked | its new picture is not read yet |  |
| ResinShopReturn1 | room | not marked | its new picture is not read yet |  |
| Riana | room | not marked | its new picture is not read yet |  |
| Riana.1 | room | not marked | its new picture is not read yet |  |
| SaintRoris | room | not marked | its new picture is not read yet |  |
| SaintRorisReturn1 | room | not marked | its new picture is not read yet |  |
| SaltriceQueen | room | not marked | its new picture is not read yet |  |
| StoneMarket | room | not marked | its new picture is not read yet |  |
| TearFactors | room | not marked | its new picture is not read yet |  |
| TearFactors.1 | room | not marked | its new picture is not read yet |  |
| ThornPalace | room | not marked | its new picture is not read yet |  |
| TollClerk | room | not marked | its new picture is not read yet |  |
| TollClerkReturn1 | room | not marked | its new picture is not read yet |  |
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
| Canal23 | home | 17% of 28% | 48% of 73% | 62% |
| ResinShop | apothecary | 15% of 23% | 43% of 60% | 64% |
| Canal25Return1 | home | 18% of 28% | 70% of 73% | 64% |
| Canal04Return1.2 | home | 19% of 28% | 68% of 73% | 69% |
| MothArms | general store | 14% of 20% | 54% of 62% | 69% |
| MothCaptain | guard room | 16% of 23% | 68% of 65% | 70% |
| TwoLanternsReturn1 | home | 21% of 28% | 72% of 73% | 75% |
| Canal18 | home | 21% of 28% | 61% of 73% | 76% |
| GuildGranary | store or works | 26% of 24% | 46% of 59% | 78% |
| Canal05Return1 | home | 22% of 28% | 72% of 73% | 79% |
| Vicecanons | guard room | 18% of 23% | 69% of 65% | 79% |
| TwoLanterns | home | 23% of 28% | 72% of 73% | 82% |
| Canal04 | store or works | 22% of 24% | 49% of 59% | 83% |
| Canal21 | home | 23% of 28% | 73% of 73% | 83% |
| Canal15 | home | 23% of 28% | 72% of 73% | 84% |
| Canal24 | home | 23% of 28% | 80% of 73% | 84% |
| Nine.1 | home | 24% of 28% | 86% of 73% | 84% |
| Canal26.1 | store or works | 20% of 24% | 57% of 59% | 85% |
| ThornPalace | hall | 16% of 19% | 67% of 57% | 86% |
| Canal25Return2 | store or works | 21% of 24% | 76% of 59% | 87% |
| Canal10 | apothecary | 20% of 23% | 68% of 60% | 87% |
| Canal03Return1 | store or works | 21% of 24% | 75% of 59% | 88% |
| OldKeep | guard room | 20% of 23% | 59% of 65% | 88% |
| Canal03 | store or works | 21% of 24% | 62% of 59% | 89% |
| Canal04Return1.3 | home | 25% of 28% | 65% of 73% | 89% |
| Canal17 | home | 25% of 28% | 78% of 73% | 89% |
| Canal01 | store or works | 22% of 24% | 59% of 59% | 90% |
| Canal07 | home | 26% of 28% | 66% of 73% | 90% |
| Canal27 | bunkhouse | 26% of 24% | 60% of 66% | 91% |
| Canal05 | home | 25% of 28% | 69% of 73% | 91% |
| OldKeepReturn1.1 | bunkhouse | 22% of 24% | 63% of 66% | 91% |
| Ulvarys | store or works | 22% of 24% | 78% of 59% | 91% |
| Canal27.1 | bunkhouse | 24% of 24% | 60% of 66% | 91% |
| Canal20 | store or works | 22% of 24% | 68% of 59% | 92% |
| Canal28 | store or works | 22% of 24% | 71% of 59% | 92% |
| MothBarracks | bunkhouse | 22% of 24% | 67% of 66% | 92% |
| Canal16Stilt | home | 34% of 28% | 67% of 73% | 92% |
| Canal14 | inn | 23% of 25% | 66% of 61% | 94% |
| NineReturn1.1 | bunkhouse | 22% of 24% | 70% of 66% | 94% |
| Canal16 | home | 26% of 28% | 84% of 73% | 94% |
| DockTavern | inn | 24% of 25% | 70% of 61% | 94% |
| Canal06 | rich house | 20% of 21% | 66% of 54% | 94% |
| Canal25Return2.1 | home | 26% of 28% | 81% of 73% | 95% |
| Canal09 | home | 27% of 28% | 79% of 73% | 95% |
| SaintRoris | temple | 22% of 16% | 52% of 55% | 95% |
| ResinShopReturn1 | store or works | 23% of 24% | 67% of 59% | 96% |
| Canal08 | general store | 23% of 20% | 60% of 62% | 96% |
| Canal19 | general store | 19% of 20% | 61% of 62% | 96% |
| NineReturn1 | inn | 25% of 25% | 59% of 61% | 97% |
| Canal13 | general store | 22% of 20% | 60% of 62% | 97% |
| Canal01Return1 | bunkhouse | 23% of 24% | 70% of 66% | 98% |
| Canal04.1 | rich house | 20% of 21% | 60% of 54% | 98% |
| SaintRorisReturn1 | home | 27% of 28% | 87% of 73% | 98% |
| Riana.1 | books and learning | 17% of 12% | 42% of 43% | 98% |
| Canal11.1 | home | 28% of 28% | 74% of 73% | 99% |
| SaltriceQueen | store or works | 24% of 24% | 72% of 59% | 99% |
| Canal12 | rich house | 23% of 21% | 53% of 54% | 99% |
| Canal04Return1.1 | general store | 20% of 20% | 66% of 62% | 99% |
| Canal24Return1 | general store | 20% of 20% | 62% of 62% | 99% |
| WestForge | smith | 22% of 21% | 63% of 64% | 99% |
| TollClerk | hall | 19% of 19% | 62% of 57% | 99% |
| Canal02Return1 | general store | 20% of 20% | 65% of 62% | 100% |
| Canal08Return1 | general store | 20% of 20% | 62% of 62% | 100% |
| Canal12.1 | rich house | 21% of 21% | 57% of 54% | 100% |
| Canal26 | general store | 21% of 20% | 62% of 62% | 100% |
| Canal02 | books and learning | 16% of 12% | 53% of 43% | 100% |
| Canal04Return1 | store or works | 29% of 24% | 59% of 59% | 100% |
| Canal11 | rich house | 22% of 21% | 55% of 54% | 100% |
| Canal13.1 | store or works | 24% of 24% | 64% of 59% | 100% |
| Canal17Stilt | general store | 27% of 20% | 70% of 62% | 100% |
| Canal18Stilt | home | 33% of 28% | 78% of 73% | 100% |
| Canal19.1 | store or works | 26% of 24% | 72% of 59% | 100% |
| Canal22 | books and learning | 31% of 12% | 57% of 43% | 100% |
| Canal22.1 | books and learning | 25% of 12% | 74% of 43% | 100% |
| Canal23Stilt | home | 36% of 28% | 78% of 73% | 100% |
| Canal25 | general store | 20% of 20% | 62% of 62% | 100% |
| Cardruhn | rich house | 25% of 21% | 58% of 54% | 100% |
| Cardruhn.1 | rich house | 22% of 21% | 78% of 54% | 100% |
| ConclaveOne | general store | 22% of 20% | 63% of 62% | 100% |
| HideStore | general store | 20% of 20% | 65% of 62% | 100% |
| MerchantHall | general store | 20% of 20% | 73% of 62% | 100% |
| Nine | temple | 19% of 16% | 64% of 55% | 100% |
| OldKeepReturn1 | bunkhouse | 24% of 24% | 70% of 66% | 100% |
| Riana | books and learning | 17% of 12% | 52% of 43% | 100% |
| StoneMarket | general store | 26% of 20% | 63% of 62% | 100% |
| TearFactors | inn | 26% of 25% | 64% of 61% | 100% |
| TearFactors.1 | home | 29% of 28% | 81% of 73% | 100% |
| TollClerkReturn1 | books and learning | 12% of 12% | 53% of 43% | 100% |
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
