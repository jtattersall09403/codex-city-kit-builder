# Gideon interiors: where each room stands

61 of 61 rooms handed over, 61 without a fault. Furthest behind: Archive, BathInn, CoastHold.

Written by `furnish.py --worklog` from the rooms themselves. Every loose thing is a held one, asked for by a goods row; the furniture is held, or one of the made pieces listed below. A mark here is only ever one from the lead's sitting, where a reader with no brief sees our rooms beside Skyrim's own; at the bar means level with Skyrim's in that sitting. The builder's own mark does not count and is not given.

| For every room | How it stands |
|---|---|
| Beds and seats that can be reached and got into | 61 beds stand and every one has its clear side; the check asks it of each bed, seat, chest and work place. Ten beds were moved for it: those of the ten narrow houses |
| Bedding | every bed used is a held piece that brings its own; nothing is laid on it |
| What it gives the player | every room gives something; what, where and why is in WHAT-EACH-BUILDING-IS-FOR.md. A lock is what our row says: it is set when the room is taken in |
| Cost, by docs/cost.md | 42 made models, 192 to 3360 triangles, on six shared sheets, no bake but corner shade in the vertex colours; 4 are over 2,500 (the casks, the candle frame, the drawer cabinet). One light to a fixture; no spot is reached by more than six |

| Ruling we work to | How the rooms meet it |
|---|---|
| Every interior serves the player | all 61 rooms give something to do or take; the uses were changed for it |
| A view is not a give | no row of the table counts a view or a trade only watched |
| Nobody new, no shell rebuilt | each new use belongs to a person who already lives or works there; made furniture now stands in 56 rooms |
| Wares on show are what the trader sells | the table points to the goods row in each shop; the stock lists must match those rows |
| Loose things are held ones | every loose thing a row asks for is on the held list; none is made |
| Placed by the real shapes, in one run | each thing stands by a wall, a corner or another thing, and is tested against the triangles of the room and of every other thing |
| Ways stay clear | 1.0 m is left to every part of every room |
| A pot hangs over its own fire, and nothing burns aboard a boat | short of it for an hour: two lanterns were hung in the boats and are out again; no fire, pot or lantern in the four boat rooms |
| Every interior serves the player, and a give is used | **was short:** nine rooms promised something locked whose chest had no lock, or no chest that opens. Each has a locked container now, and the writer sets the lock from the table |
| Every chest opens | **was short:** seven tables with a drawer had nothing in it. Each has contents now, and the writer adds them |
| Made furniture with the same care | **was short:** no piece was made. The made ones are listed below, each cut with real joints and looked at close up; four generated studies were used, and none is in the repository |
| Loose things are never remodelled | met: nothing a player could take was made; a book, weights and candles on a made piece are fixed to it |
| Not one room like another | **was short:** small hanging stood in 46 rooms of 61, small rug in 41, chair in 39. The commonest now are the lamps (36 and 34), the peg shelf and the narrow bed (33 each), the small chest (32) and the tapestry (31); every other kind is in fewer than half |
| Every room dressed for its use | **was short:** the shops of one room had no counter, the offices no pigeonholes or high desk, the boats four kinds of thing. See the list below |
| A chair faces its table | met: a seat is placed by its table and turned to it; the new chairs took the same places |
| No fur on beds | the bed forms are held ones; the change of cover is made where the rooms are taken in |
| The simplest thing gives way | thirteen rows left for a made piece, among them no quest thing, no locked chest and nothing the table names |
| Not under-furnished | no room has fewer pieces than the range measured in the game's own rooms for the same floor; the boat holds are over it, and more would close the way past the mast |
| Locks by wealth | a door marked locked in the table takes its household's lock when the rooms are taken in |

## Whose room it is

Read from `programme.json`, `motifs.json` and every furniture row. The question for each room is what a stranger sees from the door that says whose it is. A reason written beside a plain cloth does not count: the player sees the cloth and not the reason.

**What is allowed.** The programme lets three kinds of mark into the city: its own heron and reed, the Company's cog, and what a trade or a temple shows of its work. No other power's mark may hang.

**Marks that already exist** (`motifs.json`), so none has to be invented:

| Owner | Its mark | Where it is now |
|---|---|---|
| The city, its council and its court | forked madder cloth, gold stem, paired fronds; the heron in reeds | outdoors, the court's seal, the mansion's stone relief |
| The Temple of Dibella | a lily of folded bronze petals on madder | outdoors and in the temple's own rooms |
| The Topal Bay Company | a blue cog on three waves, on a pale round | made as a board, placed nowhere |
| The arena | pennons banded in madder | on the rim outdoors, and in the building of the Ring |

### The rooms

| Room | Owner | What says so today | Verdict |
|---|---|---|---|
| `CouncilSeat` | the council | the heron relief, the star floor, the Speaker's chair with two seats on each side | says it by its building; its cloths are plain |
| `HearingHall` | the court | the benches, the round for the witness, the rail | says court; nothing says whose court. One hanging is described as the Empire's dragon, which the programme does not allow |
| `Custody` | the watch | the cells, the desk, the weapon rack | says jail; nothing says the city's watch |
| `Home32` | the watch | armour stand, weapon rack, a wall map | says soldier; nothing says the city's watch. One hanging is described as the Empire's dragon |
| `HomeCastleGateTollHouse` | the city's toll | clerks' tables and chests | **nothing** |
| `HomeCastleBankFactors` | the harbour officer and the Company's factor | a high desk, a letter rack, a map | **nothing** of either |
| `HomeCompany` | the Topal Bay Company | a contract desk, maps, an iron door | says office; **nothing** of the Company |
| `Home27` | the Company's mage | scorched posts, books, a long table | says mage; nothing of the Company |
| `Home35` | the Company's guard | swords, a practice post | says fighter; nothing of the Company |
| `Home25` | the Castle Bank | a counter, a strongbox, ledgers | says office; little says bank |
| `HomeCastleBankTallyHouse` | the bank's clerks | a weigh beam, a tally board | says clerks; enough for a home |
| `Dibellaseum` | the temple | the altar, the flower in the floor, the lilies | says it |
| `Vesting` | the temple | robes, linen, the built lily | says it when the robes are up; the offering chest is plain |
| `Retreat` | the temple's priestess | the built lily, a kneeling chair, a plain bed | says it, quietly, which is right for a cell |
| `Home19` | the temple's singer | a stool and a stand | a home; nothing owed |
| `Home15` | the temple's chandler | the dipping frame, candles by the bundle | says his trade, which is what it should say |
| `RuctionHall` | the Ruction Ring | the pit, stools, buckets, the betting table | says it |
| `Home40` | the Ring's fixer | other people's things | rightly hides it |
| `Home41` | a fighter of the Ring | a practice post, wraps, a cup | says fighter; nothing of the Ring |
| `CoastHold`, `RiverCabin` | the Soulrest coaster | cargo, a pallet, a chart | say boat; nothing says one crew |
| `SaltHold` | the Salt lighter | salt and iron | says it by its load |

Castle Giovesse and Gideon South Watch have no room in this furniture file, so they wait for the list.

### What I propose, held pieces first

| Owner | Piece | Held pieces looked at | Rooms |
|---|---|---|---|
| Council and court | **Council cloth**: the madder cloth with the gold stem and fronds, cut for a wall behind a chair | tapestry, small hanging: both plain | `CouncilSeat`, `HearingHall` (in place of the dragon) |
| | **Seal board**: a framed board with the city's bronze seal over a row of hung writs | wall map, painting: neither carries a mark | `HearingHall`, `CouncilSeat`, `HomeCastleGateTollHouse` |
| Watch | **Key board**: numbered hooks with the iron keys fixed to it, the heron painted above | cloak pegs: the right shape, but pegs | `Custody` |
| | **Watch shields**: three of a pattern on a rail, heron and reed painted | shield stand: 2.2 m tall, and it stands on the floor | `Custody`, `Home32` (in place of the dragon) |
| Toll and harbour | **Toll chest-table**: a counting table with a coin slot, three hasps and the city's seal burnt in | desk, strongbox: private furniture | `HomeCastleGateTollHouse`, `HomeCastleBankFactors` |
| The Company | the Company's **held banner**, from the game side, first of all | - | `HomeCompany`, one place |
| | **Cog roundel**: the board that is already made, for a chimney breast | none carries the cog | `HomeCompany`, `HomeCastleBankFactors` on her side only |
| | **Half ship**: a hull cut down its length on a board, as builders and owners hang them | painting, wall map: say sea, not ship owner | `HomeCompany` |
| | **Sample case**: a shallow case of small boxes, one to a hold | crate, low shelf: say store | `HomeCompany` |
| Castle Bank | **Iron-bound press**: a tall cupboard strapped with iron, three locks in a row | cupboard, fine chest: any house has them | `Home25` |
| | **Coin table**: a table top with cut channels for counting | square table: says dinner | `Home25`, `HomeCastleBankTallyHouse` |
| Temple | **Lily panel**: a kneeling rail with the bronze lily over it | offering table, already made: no mark on it | `Vesting`, `Retreat` |
| The Ring | **Bout board**: names in two columns with a peg to each, banded in the arena's madder | tally board, already made: says a clerk | `RuctionHall`, `Home41` |
| Soulrest coaster | **Name board**: the painted band the hull has, on a plank | none | `CoastHold`, `RiverCabin` |

The mage's and the guard's homes, the singer's and the clerks' need no made piece: a small thing of the Company's or the bank's, already held, is enough. Nothing here is built until the list for Gideon arrives.

## Left at 90

- Three places that sell have no counter with a side for the buyer, because none fits with a way past it: Archive (over the desk), Home29 (12 square metres and a stair) and HomeUpperGateHerbDryer (off the drying rack). SmithyShop sells from the rail and the wall of blades.
- Wall candle, table candle, peg shelf, narrow bed, small chest and tapestry are each in about half the rooms.
- The four boat rooms have 7 to 17 kinds of thing. More would close the way through them.
- Two cask pieces, the candle frame and the drawer cabinet are 3,016 to 3,360 triangles, over the 2,500 we aim at.
- The folding screen shows a narrow gap beside its cloth, and the made pieces have slivers at some joints.
- In fourteen rooms some built cloth, cord or glass has one side only. The list is below; the cure is in the building, not in its furniture.

| Made piece | Model | Triangles | Rooms | Made for | Held pieces tried first |
|---|---|---|---|---|---|
| bakery counter | `GidFurnBakeryCounter` | 1003 | Home21 | a baker who sells from the front room | tried: small low shelf (open front, nothing to show the wares on), counter (too long) |
| cloth counter | `GidFurnClothCounter` | 1078 | HomeDyer | a clothier or a weaver; folded lengths lie in the bays | tried: small low shelf (no bays), cloth rack (no top to cut on) |
| drawer cabinet | `GidFurnDrawerCabinet` | 3016 | Home17, HomeHerbalist | an apothecary, a spice or a relic dealer | tried: chest of drawers (three great drawers), cupboard (doors) |
| grain bins | `GidFurnGrainBins` | 1556 | Home20, Home26 | meal, seed, spice or salt sold by the scoop | tried: low shelf, store barrel (what is in it cannot be seen from the front) |
| cooling rack | `GidFurnCoolingRack` | 1228 | Home28, Home34 | a bakehouse or a smokehouse: air goes through every shelf | tried: mid shelf, open shelf (solid boards hold the damp) |
| crockery rack | `GidFurnCrockeryRack` | 460 | 11 rooms | a kitchen that has plates enough to show | tried: wall shelf (one board) |
| letter rack | `GidFurnLetterRack` | 730 | 15 rooms | a clerk, a courier, a copyist: a hole for each name | tried: wall shelf (papers slide off it) |
| peg shelf | `GidFurnPegShelf` | 388 | 33 rooms | by a door or a bed: a ledge over a row of turned pegs | tried: wall shelf, cloak pegs (one or the other) |
| price board | `GidFurnPriceBoard` | 326 | 12 rooms | whoever sells over a counter | tried: painting, small hanging (neither can be written on) |
| tally board | `GidFurnTallyBoard` | 1698 | 20 rooms | a store, a hold, a watch: a peg moved for each load | tried: small hanging, wall map (nothing on them counts) |
| red wall cloth | `GidFurnRedWallCloth` | 922 | 20 rooms | a household with some money | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| striped wall cloth | `GidFurnStripedWallCloth` | 922 | 19 rooms | anyone by the water: it was an awning once | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| ochre wall cloth | `GidFurnOchreWallCloth` | 922 | 25 rooms | marsh dye on town wool | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| rush wall mat | `GidFurnRushWallMat` | 480 | 23 rooms | poor or plain rooms: it keeps the damp off the bed | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| red floor rug | `GidFurnRedFloorRug` | 192 | 9 rooms | beside a bed or before a hearth, in a house with some money | tried: small rug, woven rug (the same two in every house of the town) |
| ochre floor rug | `GidFurnOchreFloorRug` | 192 | 13 rooms | marsh dye on town wool, before a bed | tried: small rug, woven rug (the same two in every house of the town) |
| rush floor mat | `GidFurnRushFloorMat` | 320 | 11 rooms | poor or working rooms: three strips of plaited rush sewn side by side | tried: small rug, woven rug (the same two in every house of the town) |
| pot frame | `GidFurnPotFrame` | 708 | 27 rooms | a hearth: the pot hangs from its two hooks, over the fire | tried: none is held: the iron pot has two ears to hang by and nothing to hang from |
| pigeonhole case | `GidFurnPigeonholeCase` | 2110 | Archive, CouncilSeat, Home25 | rolls, bonds, bills of lading: a hole to a ship or a family | tried: bookcase, mid shelf (rolls roll out of them) |
| clerk's high desk | `GidFurnClerksHighDesk` | 672 | 8 rooms | a counting house: he stands to it all day | tried: desk (a sitter's) |
| lectern | `GidFurnLectern` | 1012 | 7 rooms | one book kept open: a temple, a court, a singer, a copyist | tried: desk, end table (flat, and a sitter's) |
| panelled settle | `GidFurnPanelledSettle` | 692 | 8 rooms | an inn, a waiting room, a guild: its back keeps the draught off | tried: long bench, back bench (no back, or a low one) |
| panelled screen | `GidFurnPanelledScreen` | 1280 | BathInn, Home19, Home20, Home27, Home33, RuctionHall | a bed in a room others walk through, a bath, a vestry | tried: cloth rack, tapestry (one can be seen through, one needs a wall) |
| offering table | `GidFurnOfferingTable` | 1590 | Dibellaseum | a shrine room or a vestry | tried: end table, narrow table (kitchen tables) |
| court rail | `GidFurnCourtRail` | 2000 | HearingHall, Home25 | where the public must stop: a court, a bank | tried: long bench, counter (it must be seen through) |
| chart table | `GidFurnChartTable` | 1132 | HomeCompany | a master or a pilot; the rim holds things in a swell | tried: desk (things slide off it at sea) |
| bench locker | `GidFurnBenchLocker` | 706 | Home32 | a cabin or a hold: he sits on what he owns | tried: long bench, household chest (one shuts nothing away, one is not a seat) |
| lashed casks | `GidFurnLashedCasks` | 3360 | RuctionHall | a hold, a wharf store: two casks chocked and roped for sea | tried: store barrel (stands on end; nobody ships one so) |
| net frame | `GidFurnNetFrame` | 1866 | Home35 | whoever knots or mends nets | tried: drying net, hide frame (a net hung up, not one being made) |
| dye vat | `GidFurnDyeVat` | 1098 | HomeDyer | a dyer: cloth steeps in it and is wrung on the post | tried: store barrel, great urn (too narrow to work cloth in) |
| weigh beam | `GidFurnWeighBeam` | 1158 | HomeCastleBankTallyHouse, HomeCastleGateTollHouse | a toll house, a tally house, a fish store: nothing passes unweighed | tried: hanging scales (for a pinch, not for a sack) |
| rush chair | `GidFurnRushChair` | 1054 | 20 rooms | a kitchen, a poor room, a workshop | tried: chair (thirty-nine rooms had the same one) |
| panel chair | `GidFurnPanelChair` | 897 | 12 rooms | the head of a house, an office, whoever is being waited for | tried: chair (thirty-nine rooms had the same one), fine chair |
| turned stool | `GidFurnTurnedStool` | 534 | 14 rooms | a workbench or a counter | tried: high stool (twenty-seven rooms had it), stool (a marsh stump) |
| low bookrest table | `GidFurnLowBookrestTable` | 926 | 11 rooms | a sitter who reads or mends by one lamp | tried: end table (twenty-six rooms had it) |
| short cargo rack | `GidFurnShortCargoRack` | 1536 | Shopfloor | a narrow hold | tried: mid shelf, open shelf (nothing holds the load) |
| small casks | `GidFurnSmallCasks` | 3360 | CoastHold | a narrow hold: two half casks | tried: store barrel (stands on end; nobody ships one so) |
| small cutting slab | `GidFurnSmallCuttingSlab` | 404 | Home39, HomeUpperGateEelSeller | a shed or a stair foot, where fish is cut | tried: work table, small table (wood stays wet) |
| small candle frame | `GidFurnSmallCandleFrame` | 3086 | Home15 | a chandler with one room | tried: cloth rack, resin strings (nothing shows how a candle is made) |
| small cooling rack | `GidFurnSmallCoolingRack` | 1228 | Home21, Home39, HomeUpperGateHerbDryer | a kitchen or a smokehouse with little wall | tried: mid shelf, open shelf (solid boards hold the damp) |
| short counter | `GidFurnShortCounter` | 1204 | Home15, Home16, Home17, Home18, Home37 | a shop of one room: the seller behind it, the buyer before it | tried: counter (plain boards on both sides, the same in every shop) |
| small linen press | `GidFurnSmallLinenPress` | 1430 |  | a weaver or a dyer with one room | tried: cloth rack, crate (weight without a screw) |

Surfaces seen from behind, by `backcheck.py` (lite.faces.backs): 61 rooms looked at, 40 have none. It looks at the built shells only, and these are the rest. The made furniture has its own check, `furniture.py --backs`, which finds only slivers at joints:

| Room | Faces | Square metres | Built of |
|---|---|---|---|
| Dibellaseum | 112 | 0.953 | madder, patina |
| HearingHall | 137 | 0.804 | patina, brocade |
| RuctionHall | 132 | 0.638 | oak, basalt, madder, oldstone |
| Lodge7 | 17 | 0.224 | madder, cord, straw |
| Lodge4 | 20 | 0.209 | straw, cord, madder |
| Lodge8 | 19 | 0.2 | cord, madder, lozenge |
| Lodge3 | 14 | 0.193 | drift, cord, madder |
| Retreat | 33 | 0.186 | madder |
| Lodge2 | 15 | 0.176 | lozenge, cord, madder, straw |
| Lodge5 | 13 | 0.162 | lozenge, cord, madder |
| Lodge1 | 12 | 0.156 | cord, straw, madder |
| Lodge9 | 13 | 0.147 | straw, cord, madder |
| CouncilSeat | 27 | 0.14 | basalt, glaze |
| Lodge6 | 3 | 0.03 | cord, straw |
| HomeCastleBankFactors | 3 | 0.015 | ochre, worn, freestone |
| Home41 | 2 | 0.012 | cedar |
| HomeCastleGateTollHouse | 1 | 0.005 | oldstone |
| Archive | 1 | 0.004 | basalt |
| Home35 | 1 | 0.004 | freestone |
| HomeUpperGateEelSeller | 1 | 0.004 | worn |
| SmithyShop | 1 | 0.004 | brick |

| Room | State | Gives the player | Reader's mark | Still missing | Commit |
|---|---|---|---|---|---|
| Archive | handed over | buy or read books and copies of old deeds; a skill book on the stacks | - | the lead's sitting | 14a129d1 |
| BathInn | handed over | food and drink, a rented bed, a cooking pot; her locked takings | - | the lead's sitting | 2c728fd0 |
| CoastHold | handed over | a locked chest somebody paid extra to hide; Soulrest cargo a thief can take | - | the lead's sitting | 4186cb8b |
| CouncilSeat | handed over | a trainer: Cassius Nerva, Speech; the Speaker's locked letters | - | the lead's sitting | 4186cb8b |
| Custody | handed over | the jail: a sentence served, or broken out of; stolen goods and a prisoner's own things, both locked | - | the lead's sitting | 14a129d1 |
| Dibellaseum | handed over | a blessing at the altar; Restoration and Illusion spells for sale; a trainer: Calvia Ennodius, Restoration | - | the lead's sitting | 14a129d1 |
| HearingHall | handed over | a quest: a letter is handed to the judge at her seat; sealed orders, locked | - | the lead's sitting | 4186cb8b |
| Home14 | handed over | a way on: her road map marks the waystation where bandits hold a carter and their chest | - | the lead's sitting | 2c728fd0 |
| Home15 | handed over | candles, torches and lamp oil for the ruins, and offerings, for sale | - | the lead's sitting | 3334d721 |
| Home16 | handed over | relics, old silver and carved stone bought and sold; a locked case; a locked chest of maps and money | - | the lead's sitting | 3334d721 |
| Home17 | handed over | alchemy ingredients by the basket, more than her stall has; a locked chest of seed, its key on the nail above | - | the lead's sitting | 3334d721 |
| Home18 | handed over | a dealer in costly things: spice, wine, silver, jewellery; he also teaches Speech here; bribes he turned down, locked | - | the lead's sitting | 3334d721 |
| Home19 | handed over | a Speech skill book beside her stool | - | the lead's sitting | 2c728fd0 |
| Home20 | handed over | a free bed for anyone waiting for the rootworm; the deed to the Hist garden, locked | - | the lead's sitting | 2c728fd0 |
| Home21 | handed over | a bakery: bread, flat bread and flour over the counter | - | the lead's sitting | 3334d721 |
| Home22 | handed over | Khajiit goods with her pots: sugar, spice, red clay flasks; a locked chest, her takings | - | the lead's sitting | 2c728fd0 |
| Home23 | handed over | a way on: a dead courier's last letter, which tells where his strongbox stands | - | the lead's sitting | 2c728fd0 |
| Home24 | handed over | smoked eel and fish for sale where they are smoked | - | the lead's sitting | 14a129d1 |
| Home25 | handed over | the bank's locked strongbox, the hardest lock in the city | - | the lead's sitting | 14a129d1 |
| Home26 | handed over | the spice mill sells what a cook needs: salt, flour, spice, greens and seed | - | the lead's sitting | 2c728fd0 |
| Home27 | handed over | a trainer: Earanwe, Destruction, on her practice floor; a warded chest, locked; a Conjuration skill book on the shelf that pupils may use | - | the lead's sitting | 2c728fd0 |
| Home28 | handed over | hot food and drink at the shared tables; a locked chest, her share | - | the lead's sitting | 2c728fd0 |
| Home29 | handed over | patched boots, cloaks and light armour sold cheap; robes pilgrims never fetched | - | the lead's sitting | 14a129d1 |
| Home30 | handed over | a Smithing skill book with his tools | - | the lead's sitting | 2c728fd0 |
| Home31 | handed over | a way on: his rubbing of the lintel at Dorianth, with the family's strongroom marked on his plan | - | the lead's sitting | 2c728fd0 |
| Home32 | handed over | the watch's report room: a way on to the smugglers at Gideon South Watch, pinned on his map and written in the day's report | - | the lead's sitting | 14a129d1 |
| Home33 | handed over | the judge's private letters, in a locked chest of drawers | - | the lead's sitting | 4186cb8b |
| Home34 | handed over | a pilgrim's bed to let; baskets of herbs for sale | - | the lead's sitting | 2c728fd0 |
| Home35 | handed over | a trainer: Hamid al-Tarik, One-handed, at the straw post in the net loft; his pay and a spare key to the Company's strongroom, locked | - | the lead's sitting | 2c728fd0 |
| Home36 | handed over | the Speaker's family things, in a locked cabinet | - | the lead's sitting | 2c728fd0 |
| Home37 | handed over | boots, gloves and leather for sale; she buys hides | - | the lead's sitting | 3334d721 |
| Home38 | handed over | salt fish and eel by the barrel, for the road; the toll receipts and the money with them, locked | - | the lead's sitting | 2c728fd0 |
| Home39 | handed over | raw fish, roe and scales for sale, to cook or to brew | - | the lead's sitting | 2c728fd0 |
| Home40 | handed over | the fixer's own store: two locked chests, one of them what he is owed | - | the lead's sitting | 2c728fd0 |
| Home41 | handed over | her stake for the next fight, in a locked chest | - | the lead's sitting | 2c728fd0 |
| HomeCastleBankFactors | handed over | customs seals and what was taken at the quay, locked | - | the lead's sitting | 14a129d1 |
| HomeCastleBankTallyHouse | handed over | the bank's tallies of who owes what, locked | - | the lead's sitting | 14a129d1 |
| HomeCastleGateTollHouse | handed over | the toll money, locked, one floor below where they sleep | - | the lead's sitting | 14a129d1 |
| HomeCompany | handed over | a quest: the player signs on with the Company; Destruction and Conjuration spells for sale; the locked strongroom | - | the lead's sitting | 14a129d1 |
| HomeDyer | handed over | a clothier: dyed shirts, gowns, hoods and cloaks | - | the lead's sitting | 3334d721 |
| HomeHerbalist | handed over | potions and herbs for sale; an alchemy bench anyone may use | - | the lead's sitting | 2c728fd0 |
| HomeUpperGateEelSeller | handed over | a way on: a letter from her family at Giovesse about the gaoler's chest under the old castle | - | the lead's sitting | 14a129d1 |
| HomeUpperGateHerbDryer | handed over | dried herbs for potions, sold off the drying beams | - | the lead's sitting | 14a129d1 |
| HomeWeaver | handed over | she buys linen, flax and cloth from anyone; her fine linen, in a locked chest | - | the lead's sitting | 2c728fd0 |
| Lodge1 | handed over | pearls and old coins the boy has dived up, in the basket of floats | - | the lead's sitting | 5f8376ea |
| Lodge2 | handed over | arrows for sale: bone heads on reed shafts | - | the lead's sitting | 5f8376ea |
| Lodge3 | handed over | waxed hoods, cloaks and gloves of canoe cloth for sale | - | the lead's sitting | 14a129d1 |
| Lodge4 | handed over | his channel chart, which shows where the bay's wrecks lie; the ferry money, locked | - | the lead's sitting | 4186cb8b |
| Lodge5 | handed over | a cooking pot anyone may use, with fish and roots there for the taking | - | the lead's sitting | 14a129d1 |
| Lodge6 | handed over | finished cord and the roper's money, in a locked chest | - | the lead's sitting | 4186cb8b |
| Lodge7 | handed over | a trainer: Ree-Sheeh, Alchemy; remedies for sale; an Alchemy skill book | - | the lead's sitting | 5f8376ea |
| Lodge8 | handed over | bows and staves for sale; a way on: his drawings of the slip at Pelaxis | - | the lead's sitting | 5f8376ea |
| Lodge9 | handed over | her teacher's ledgers of every ship lost in the bay, in a locked chest | - | the lead's sitting | 4186cb8b |
| PlaitCabin | handed over | river pearls and shells for trade, in a lidded basket | - | the lead's sitting | 14a129d1 |
| Retreat | handed over | a Restoration skill book among her eleven; her letters, locked | - | the lead's sitting | 4186cb8b |
| RiverCabin | handed over | the captain's locked strongbox | - | the lead's sitting | 4186cb8b |
| RuctionHall | handed over | a quest: the fights; Drusus Faleria buys stolen goods; his locked goods | - | the lead's sitting | 14a129d1 |
| SaltHold | handed over | iron bars by the ladder, light enough to steal | - | the lead's sitting | 14a129d1 |
| Shopfloor | handed over | general goods for sale; his locked takings | - | the lead's sitting | 4186cb8b |
| SmithyShop | handed over | arms, armour and iron for sale; a forge, a grindstone and an armour bench | - | the lead's sitting | 14a129d1 |
| Vesting | handed over | a quest: two people in hiding stand and talk to the player; the temple's offering chest, locked | - | the lead's sitting | 4186cb8b |
