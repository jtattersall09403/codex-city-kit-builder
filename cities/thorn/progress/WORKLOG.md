# Thorn inside: work log

At 90 or over: **22**. Under 90: **7**. Not yet marked by a reader: **173**. Furthest behind: Cardruhn (46); DockTavern (54); Nine (55).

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
| Every room at the middle of its kind: walls used | 96 | 63 of 91 rooms there; measured by interior/full.py |
| One clean picture of every room, recorded with tools/handover.py | 0 | none recorded yet |
| Every picture read cold, its findings cured and recorded | 0 | 16 rooms read before this rule, none by it |
| Reed, mat, thatch and glass sheets on the shared recipes | 95 | glass moved to the shared recipe; the two woven sheets kept, with the reason under 'decided' |
| Cost: the shell and the furnished room each held to its own limit | 70 | one test holds the furnished palace to the limit of a bare shell |
| Goods on every new table and shelf, no line twice | 95 | 954 rows told, none twice; 8,954 held things laid; what found no room on a top is left to the lead's code |
| Export, records, counts and tests after the furniture | 0 | follows the furniture |
| Hand-over written | 0 | last |

## Every item

The mark of a room or a made piece is a reader's, who has no brief and is shown one picture; the builder's own marks do not count. Parts that are checks are scored by the check. Lowest first. `interior/worklog.py` writes this from `interior/worklog.json`.

| Item | Kind | Stands at | Missing | Commit |
| --- | --- | --- | --- | --- |
| Cardruhn | room | 46 | empty middle of the floor; hood and headboard large in the view | this commit |
| DockTavern | room | 54 | this view shows no bar; middle table with plain shapes for goods | this commit |
| Nine | room | 55 | read cold as a chapel, no plain fault; benches still loose, side niches alike | this commit |
| MerchantHall | room | 57 | dark, one brown; marked before its table lanterns | this commit |
| Canal19 | room | 62 | long plain walls, bedding a little stiff | this commit |
| SaintRoris | room | 63 | overlit, no focal object in this view | this commit |
| ThornPalace | room | 66 | one table and chairs many times over (facing benches added since); zigzag everywhere | this commit |
| every owner's look in the owner's rooms | part | 90 | 25 rooms carry `whose`; the owners' things are listed in the pull request; small wrong things in the front rooms are goods rows | this commit |
| Canal01 | room | 90 | read cold on 24 December as a workroom with a hearth | this commit |
| Canal01Return1 | room | 90 | read cold on 24 December as a training room and a weapon store | this commit |
| Canal02 | room | 90 | read cold on 24 December as a study or library | this commit |
| Canal02Return1 | room | 90 | read cold on 24 December as a planning or map room | this commit |
| Canal14 | room | 90 | read cold on 24 December as taken for a laundry or cellar kitchen | this commit |
| ConclaveOne | room | 90 | read cold on 24 December as a scholar's chamber; the richest of the eleven | this commit |
| HideStore | room | 90 | read cold on 24 December as a shop with a tanner's side | this commit |
| SaltriceQueen | room | 90 | read cold on 24 December as a cellar storeroom | this commit |
| Ulvarys | room | 90 | read cold on 24 December as a warehouse or trading hall | this commit |
| beds | part | 92 | none; a bed or a bunk place for each of the 98 people where their day says they sleep | this commit |
| doors and ways | part | 92 | none; walked in the rooms' collision | f03a15cc |
| fires and lamps | part | 92 | none | f03a15cc |
| hearths, all of them | part | 92 | logs now rest on each other and on the bed; before, two of three stood in the air | this commit |
| reed, mat, thatch, glass sheets | part | 92 | Glass is on the shared recipe; the woven sheets are photographs that repeat both ways, which the shared atlas does not | 44fe9192 |
| cost, by docs/cost.md | part | 93 | none over a limit. Furthest over the 1,500 aim: the walls of Canal14 (3,924), Canal09 (3,922) and GuildGranary (3,781), one shape a room wide; two beds at 2,220 | this commit |
| every bed, seat and work place reached on foot | part | 95 | 1,239 checked, 0 out of reach | this commit |
| furnishing check, all 91 | part | 95 | 0 faults in 91 rooms; no hung thing over another (205 pairs were) or over a window (31 were) | this commit |
| furniture as game models | part | 95 | none; 84 pieces, both sides of every panel drawn, measured by backs.py | this commit |
| goods rows that name what lies there | part | 95 | none; 788 rows of 881 name their household's own things, no two the same | this commit |
| repository tests | part | 95 | 391 files, 1,547 tests, none failing | this commit |
| what every interior gives the player | part | 95 | none; 91 of 91 give something to use, 24 changed use, homes 22 per cent, 50 of 72 buildings open by day (USES.md) | 23c02b77 |
| dres bed | made piece | not marked | no reader has marked it | this commit |
| dres bench | made piece | not marked | no reader has marked it | this commit |
| dres bookcase | made piece | not marked | no reader has marked it | this commit |
| dres carved chest | made piece | not marked | no reader has marked it | this commit |
| dres chair | made piece | not marked | no reader has marked it | this commit |
| dres day bed | made piece | not marked | no reader has marked it | this commit |
| dres desk | made piece | not marked | no reader has marked it | this commit |
| dres drawer shelf | made piece | not marked | no reader has marked it | this commit |
| dres dresser | made piece | not marked | no reader has marked it | this commit |
| dres lattice shelf | made piece | not marked | no reader has marked it | this commit |
| dres long table | made piece | not marked | no reader has marked it | this commit |
| dres low bed | made piece | not marked | no reader has marked it | this commit |
| dres narrow bookcase | made piece | not marked | no reader has marked it | this commit |
| dres pantry | made piece | not marked | no reader has marked it | this commit |
| dres pegs | made piece | not marked | no reader has marked it | this commit |
| dres roll rack | made piece | not marked | no reader has marked it | this commit |
| dres round table | made piece | not marked | no reader has marked it | this commit |
| dres settle | made piece | not marked | no reader has marked it | this commit |
| dres sideboard | made piece | not marked | no reader has marked it | this commit |
| dres small table | made piece | not marked | no reader has marked it | this commit |
| dres stool | made piece | not marked | no reader has marked it | this commit |
| dres strapped chest | made piece | not marked | no reader has marked it | this commit |
| dres wall shelf | made piece | not marked | no reader has marked it | this commit |
| dres wine bed | made piece | not marked | no reader has marked it | this commit |
| dres work table | made piece | not marked | no reader has marked it | this commit |
| hall chair | made piece | not marked | no reader has marked it | this commit |
| hall chest | made piece | not marked | no reader has marked it | this commit |
| hall hanging | made piece | not marked | no reader has marked it | this commit |
| hall long table | made piece | not marked | no reader has marked it | this commit |
| hall round table | made piece | not marked | no reader has marked it | this commit |
| hall rug | made piece | not marked | no reader has marked it | this commit |
| hall settle | made piece | not marked | no reader has marked it | this commit |
| hall small table | made piece | not marked | no reader has marked it | this commit |
| hall work table | made piece | not marked | no reader has marked it | this commit |
| loom | made piece | not marked | no reader has marked it | this commit |
| reed bed | made piece | not marked | no reader has marked it | this commit |
| reed cupboard | made piece | not marked | no reader has marked it | this commit |
| reed long shelf | made piece | not marked | no reader has marked it | this commit |
| reed long table | made piece | not marked | no reader has marked it | this commit |
| reed painted chest | made piece | not marked | no reader has marked it | this commit |
| reed pegs | made piece | not marked | no reader has marked it | this commit |
| reed round table | made piece | not marked | no reader has marked it | this commit |
| reed rug | made piece | not marked | no reader has marked it | this commit |
| reed shelf | made piece | not marked | no reader has marked it | this commit |
| reed small table | made piece | not marked | no reader has marked it | this commit |
| reed star | made piece | not marked | no reader has marked it | this commit |
| reed stool | made piece | not marked | no reader has marked it | this commit |
| reed striped bed | made piece | not marked | no reader has marked it | this commit |
| reed wall shelf | made piece | not marked | no reader has marked it | this commit |
| reed wine bed | made piece | not marked | no reader has marked it | this commit |
| reed work table | made piece | not marked | no reader has marked it | this commit |
| reed woven panel | made piece | not marked | no reader has marked it | this commit |
| thorn arms rack | made piece | not marked | no reader has marked it | this commit |
| thorn bales | made piece | not marked | no reader has marked it | this commit |
| thorn candle bank | made piece | not marked | no reader has marked it | this commit |
| thorn cask cradle | made piece | not marked | no reader has marked it | this commit |
| thorn climbing gear | made piece | not marked | no reader has marked it | this commit |
| thorn coffer | made piece | not marked | no reader has marked it | this commit |
| thorn cook table | made piece | not marked | no reader has marked it | this commit |
| thorn craft board | made piece | not marked | no reader has marked it | this commit |
| thorn drying rack | made piece | not marked | no reader has marked it | this commit |
| thorn great pot | made piece | not marked | no reader has marked it | this commit |
| thorn great rug | made piece | not marked | no reader has marked it | this commit |
| thorn hanging | made piece | not marked | no reader has marked it | this commit |
| thorn leather frame | made piece | not marked | no reader has marked it | this commit |
| thorn leather pile | made piece | not marked | no reader has marked it | this commit |
| thorn long crate | made piece | not marked | no reader has marked it | this commit |
| thorn map table | made piece | not marked | no reader has marked it | this commit |
| thorn measuring bench | made piece | not marked | no reader has marked it | this commit |
| thorn practice post | made piece | not marked | no reader has marked it | this commit |
| thorn practice wall | made piece | not marked | no reader has marked it | this commit |
| thorn rice bin | made piece | not marked | no reader has marked it | this commit |
| thorn rubbings | made piece | not marked | no reader has marked it | this commit |
| thorn rug | made piece | not marked | no reader has marked it | this commit |
| thorn sack pile | made piece | not marked | no reader has marked it | this commit |
| thorn screen | made piece | not marked | no reader has marked it | this commit |
| thorn sickle rack | made piece | not marked | no reader has marked it | this commit |
| thorn small hanging | made piece | not marked | no reader has marked it | this commit |
| thorn store rack | made piece | not marked | no reader has marked it | this commit |
| thorn timber rack | made piece | not marked | no reader has marked it | this commit |
| thorn vat | made piece | not marked | no reader has marked it | this commit |
| thorn wardrobe | made piece | not marked | no reader has marked it | this commit |
| thorn washstand | made piece | not marked | no reader has marked it | this commit |
| thorn work bench | made piece | not marked | no reader has marked it | this commit |
| watch bench | made piece | not marked | no reader has marked it | this commit |
| watch bunk | made piece | not marked | no reader has marked it | this commit |
| watch locker | made piece | not marked | no reader has marked it | this commit |
| watch long table | made piece | not marked | no reader has marked it | this commit |
| watch open shelf | made piece | not marked | no reader has marked it | this commit |
| watch pegs | made piece | not marked | no reader has marked it | this commit |
| watch press | made piece | not marked | no reader has marked it | this commit |
| watch settle | made piece | not marked | no reader has marked it | this commit |
| watch shelf | made piece | not marked | no reader has marked it | this commit |
| watch small table | made piece | not marked | no reader has marked it | this commit |
| watch stool | made piece | not marked | no reader has marked it | this commit |
| watch wall shelf | made piece | not marked | no reader has marked it | this commit |
| watch work table | made piece | not marked | no reader has marked it | this commit |
| plaster | part | not marked | quiet limewash; no reader marks a sheet by itself | this commit |
| Canal03 | room | not marked | no reader has marked it | this commit |
| Canal03Return1 | room | not marked | no reader has marked it | this commit |
| Canal04 | room | not marked | no reader has marked it | this commit |
| Canal04.1 | room | not marked | no reader has marked it | this commit |
| Canal04Return1 | room | not marked | no reader has marked it | this commit |
| Canal04Return1.1 | room | not marked | no reader has marked it | this commit |
| Canal04Return1.2 | room | not marked | no reader has marked it | this commit |
| Canal04Return1.3 | room | not marked | cured since it was read at 44: now has a chest, a desk with label-copying on it and a lamp | 23c02b77 |
| Canal05 | room | not marked | no reader has marked it | this commit |
| Canal05Return1 | room | not marked | no reader has marked it | this commit |
| Canal06 | room | not marked | no reader has marked it | this commit |
| Canal07 | room | not marked | no reader has marked it | this commit |
| Canal08 | room | not marked | no reader has marked it | this commit |
| Canal08Return1 | room | not marked | no reader has marked it | this commit |
| Canal09 | room | not marked | no reader has marked it | this commit |
| Canal10 | room | not marked | no reader has marked it | this commit |
| Canal11 | room | not marked | no reader has marked it | this commit |
| Canal11.1 | room | not marked | no reader has marked it | this commit |
| Canal12 | room | not marked | no reader has marked it | this commit |
| Canal12.1 | room | not marked | no reader has marked it | this commit |
| Canal13 | room | not marked | no reader has marked it | this commit |
| Canal13.1 | room | not marked | no reader has marked it | this commit |
| Canal15 | room | not marked | no reader has marked it | this commit |
| Canal16 | room | not marked | no reader has marked it | this commit |
| Canal16Stilt | room | not marked | no reader has marked it | this commit |
| Canal17 | room | not marked | no reader has marked it | this commit |
| Canal17Stilt | room | not marked | no reader has marked it | this commit |
| Canal18 | room | not marked | no reader has marked it | this commit |
| Canal18Stilt | room | not marked | no reader has marked it | this commit |
| Canal19.1 | room | not marked | no reader has marked it | this commit |
| Canal20 | room | not marked | no reader has marked it | this commit |
| Canal21 | room | not marked | no reader has marked it | this commit |
| Canal22 | room | not marked | no reader has marked it | this commit |
| Canal22.1 | room | not marked | no reader has marked it | this commit |
| Canal23 | room | not marked | no reader has marked it | this commit |
| Canal23Stilt | room | not marked | no reader has marked it | this commit |
| Canal24 | room | not marked | no reader has marked it | this commit |
| Canal24Return1 | room | not marked | no reader has marked it | this commit |
| Canal25 | room | not marked | no reader has marked it | this commit |
| Canal25Return1 | room | not marked | no reader has marked it | this commit |
| Canal25Return2 | room | not marked | no reader has marked it | this commit |
| Canal25Return2.1 | room | not marked | no reader has marked it | this commit |
| Canal26 | room | not marked | no reader has marked it | this commit |
| Canal26.1 | room | not marked | no reader has marked it | this commit |
| Canal27 | room | not marked | no reader has marked it | this commit |
| Canal27.1 | room | not marked | no reader has marked it | this commit |
| Canal28 | room | not marked | no reader has marked it | this commit |
| Cardruhn.1 | room | not marked | no reader has marked it | this commit |
| GuildGranary | room | not marked | no reader has marked it | this commit |
| MothArms | room | not marked | no reader has marked it | this commit |
| MothBarracks | room | not marked | no reader has marked it | this commit |
| MothBond | room | not marked | no reader has marked it | this commit |
| MothCaptain | room | not marked | no reader has marked it | this commit |
| Nine.1 | room | not marked | no reader has marked it | this commit |
| NineReturn1 | room | not marked | no reader has marked it | this commit |
| NineReturn1.1 | room | not marked | cured since it was read at 40: a hanging, a bench and a lantern in the stair hall | this commit |
| OldKeep | room | not marked | no reader has marked it | this commit |
| OldKeepReturn1 | room | not marked | no reader has marked it | this commit |
| OldKeepReturn1.1 | room | not marked | no reader has marked it | this commit |
| ResinShop | room | not marked | cured since it was read at 35: its stair wall has arches and its stove soot | this commit |
| ResinShopReturn1 | room | not marked | no reader has marked it | this commit |
| Riana | room | not marked | no reader has marked it | this commit |
| Riana.1 | room | not marked | no reader has marked it | this commit |
| SaintRorisReturn1 | room | not marked | no reader has marked it | this commit |
| StoneMarket | room | not marked | no reader has marked it | this commit |
| TearFactors | room | not marked | no reader has marked it | this commit |
| TearFactors.1 | room | not marked | no reader has marked it | this commit |
| TollClerk | room | not marked | no reader has marked it | this commit |
| TollClerkReturn1 | room | not marked | no reader has marked it | this commit |
| TwoLanterns | room | not marked | no reader has marked it | this commit |
| TwoLanternsReturn1 | room | not marked | no reader has marked it | this commit |
| Vicecanons | room | not marked | no reader has marked it | this commit |
| Vicecanons.1 | room | not marked | no reader has marked it | this commit |
| Votives | room | not marked | no reader has marked it | this commit |
| WestForge | room | not marked | no reader has marked it | this commit |

## How full each room is

Floor covered and walls used, each beside the middle of its kind (docs/rooms-for-furnishing.md), from `interior/full.py`. Furthest first.

| Room | Kind | Floor | Walls | Per cent |
| --- | --- | --- | --- | --- |
| MothBond | guard room | 12% of 23% | 44% of 65% | 51% |
| Canal23 | home | 17% of 28% | 43% of 73% | 59% |
| MothArms | general store | 13% of 20% | 51% of 62% | 66% |
| MothCaptain | guard room | 16% of 23% | 64% of 65% | 68% |
| TearFactors | inn | 19% of 25% | 42% of 61% | 69% |
| Canal25Return1 | home | 20% of 28% | 76% of 73% | 70% |
| Canal18 | home | 20% of 28% | 58% of 73% | 73% |
| Canal24 | home | 21% of 28% | 62% of 73% | 74% |
| Canal25Return2 | home | 21% of 28% | 72% of 73% | 74% |
| Ulvarys | store or works | 18% of 24% | 72% of 59% | 75% |
| TwoLanternsReturn1 | home | 22% of 28% | 73% of 73% | 80% |
| Canal17 | home | 23% of 28% | 74% of 73% | 81% |
| TwoLanterns | home | 23% of 28% | 68% of 73% | 81% |
| Canal15 | home | 23% of 28% | 70% of 73% | 81% |
| Canal04Return1.1 | store or works | 20% of 24% | 60% of 59% | 82% |
| Canal25Return2.1 | home | 23% of 28% | 75% of 73% | 83% |
| Canal27.1 | guard room | 25% of 23% | 55% of 65% | 84% |
| Canal05Return1 | home | 24% of 28% | 67% of 73% | 85% |
| Canal16 | home | 24% of 28% | 63% of 73% | 85% |
| GuildGranary | store or works | 27% of 24% | 50% of 59% | 85% |
| ResinShopReturn1 | home | 24% of 28% | 88% of 73% | 85% |
| Canal04 | store or works | 20% of 24% | 54% of 59% | 85% |
| Canal05 | home | 24% of 28% | 63% of 73% | 86% |
| Canal23Stilt | home | 28% of 28% | 63% of 73% | 86% |
| Canal12 | rich house | 21% of 21% | 47% of 54% | 88% |
| Canal16Stilt | home | 33% of 28% | 64% of 73% | 88% |
| MothBarracks | bunkhouse | 21% of 24% | 64% of 66% | 89% |
| NineReturn1.1 | bunkhouse | 21% of 24% | 65% of 66% | 89% |
| Cardruhn.1 | rich house | 19% of 21% | 70% of 54% | 89% |
| Canal10 | apothecary | 21% of 23% | 64% of 60% | 90% |
| Canal07 | home | 27% of 28% | 65% of 73% | 90% |
| ThornPalace | hall | 17% of 19% | 68% of 57% | 91% |
| Canal27 | general store | 24% of 20% | 56% of 62% | 91% |
| Canal03 | store or works | 22% of 24% | 55% of 59% | 92% |
| OldKeep | guard room | 21% of 23% | 63% of 65% | 92% |
| DockTavern | inn | 23% of 25% | 66% of 61% | 93% |
| Canal21 | home | 26% of 28% | 72% of 73% | 93% |
| Canal28 | store or works | 22% of 24% | 69% of 59% | 93% |
| Canal09 | home | 26% of 28% | 78% of 73% | 94% |
| NineReturn1 | general store | 25% of 20% | 58% of 62% | 94% |
| OldKeepReturn1.1 | bunkhouse | 23% of 24% | 64% of 66% | 94% |
| Canal20 | store or works | 23% of 24% | 65% of 59% | 95% |
| WestForge | smith | 22% of 21% | 61% of 64% | 95% |
| Canal12.1 | rich house | 20% of 21% | 54% of 54% | 95% |
| Canal13 | general store | 21% of 20% | 59% of 62% | 95% |
| SaintRoris | temple | 22% of 16% | 52% of 55% | 95% |
| Vicecanons.1 | rich house | 20% of 21% | 75% of 54% | 95% |
| Canal11.1 | home | 27% of 28% | 71% of 73% | 95% |
| Canal03Return1 | store or works | 23% of 24% | 67% of 59% | 95% |
| Canal26.1 | store or works | 23% of 24% | 78% of 59% | 95% |
| Canal06 | rich house | 20% of 21% | 62% of 54% | 96% |
| Canal04Return1 | store or works | 29% of 24% | 56% of 59% | 96% |
| Nine.1 | home | 27% of 28% | 88% of 73% | 96% |
| Canal02Return1 | guard room | 22% of 23% | 69% of 65% | 96% |
| Canal14 | inn | 24% of 25% | 62% of 61% | 96% |
| Vicecanons | guard room | 24% of 23% | 63% of 65% | 97% |
| Canal01Return1 | bunkhouse | 23% of 24% | 65% of 66% | 97% |
| MerchantHall | general store | 20% of 20% | 82% of 62% | 98% |
| SaintRorisReturn1 | home | 27% of 28% | 86% of 73% | 98% |
| ResinShop | apothecary | 23% of 23% | 59% of 60% | 98% |
| Canal08Return1 | general store | 21% of 20% | 61% of 62% | 98% |
| Canal04.1 | rich house | 21% of 21% | 57% of 54% | 98% |
| Canal02 | books and learning | 13% of 12% | 42% of 43% | 98% |
| Riana.1 | books and learning | 17% of 12% | 42% of 43% | 98% |
| Canal17Stilt | general store | 24% of 20% | 61% of 62% | 99% |
| TearFactors.1 | home | 34% of 28% | 72% of 73% | 99% |
| Canal01 | store or works | 24% of 24% | 62% of 59% | 99% |
| OldKeepReturn1 | bunkhouse | 24% of 24% | 70% of 66% | 99% |
| SaltriceQueen | store or works | 24% of 24% | 76% of 59% | 99% |
| TollClerk | hall | 19% of 19% | 62% of 57% | 99% |
| Canal25 | general store | 20% of 20% | 62% of 62% | 100% |
| Canal04Return1.2 | books and learning | 17% of 12% | 61% of 43% | 100% |
| Canal04Return1.3 | store or works | 32% of 24% | 72% of 59% | 100% |
| Canal08 | general store | 23% of 20% | 63% of 62% | 100% |
| Canal11 | rich house | 22% of 21% | 61% of 54% | 100% |
| Canal13.1 | store or works | 27% of 24% | 60% of 59% | 100% |
| Canal18Stilt | home | 32% of 28% | 74% of 73% | 100% |
| Canal19 | general store | 20% of 20% | 66% of 62% | 100% |
| Canal19.1 | store or works | 29% of 24% | 63% of 59% | 100% |
| Canal22 | books and learning | 31% of 12% | 56% of 43% | 100% |
| Canal22.1 | books and learning | 26% of 12% | 76% of 43% | 100% |
| Canal24Return1 | general store | 21% of 20% | 62% of 62% | 100% |
| Canal26 | general store | 23% of 20% | 63% of 62% | 100% |
| Cardruhn | rich house | 22% of 21% | 56% of 54% | 100% |
| ConclaveOne | general store | 25% of 20% | 63% of 62% | 100% |
| HideStore | general store | 20% of 20% | 67% of 62% | 100% |
| Nine | temple | 17% of 16% | 56% of 55% | 100% |
| Riana | books and learning | 17% of 12% | 47% of 43% | 100% |
| StoneMarket | general store | 27% of 20% | 64% of 62% | 100% |
| TollClerkReturn1 | books and learning | 12% of 12% | 45% of 43% | 100% |
| Votives | general store | 24% of 20% | 62% of 62% | 100% |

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
- A window and lamp of the game's or a mod's own make are left out of the pictures, for a stand-in is not what a player sees: such a room is a little darker and barer on its sheet than in the game.
- Canal23 stays under the barest tenth of a home: its five rooms are of 22 to 28 m2, the stair takes the floor of one and every long wall has a window or a door in it.
- Goods on the shelves and tables are not drawn on the sheets: our rows say what lies there (rooms/loose), and the lead's code lays the held pieces.
