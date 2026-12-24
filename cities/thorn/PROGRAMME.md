# Thorn, with Fort Thornmoth: what its buildings, rooms and streets are for

This page says who lives here, how the place is run and what its people and stories need of its buildings, rooms and streets. `programme.json` beside it holds the same facts for tools. Put the need's id in the `serves` list of each building, room and outdoor space that meets it.

**Firm** means a story, a service, the law or the lore depends on it. **Soft** means an estimate: what you build decides it and our papers follow. Where a size is given it is a guide, and room for the use is what matters. The approved pictures and plan stay in charge of how everything looks.

The state of each need was read from your branches at exterior `2b81a4c`, interior `6022e00`.

## Do these first

- **The Saltrice Queen: a trading ship at the quay that two story lines end on** (`saltrice-queen`, both sessions). A berth is reserved and model ships are moored. No ship can be boarded and no inside exists. This is the largest gap in the city.
- **A smuggler on the quay who buys stolen goods** (`quay-fence`, both sessions). No spot or home is set aside.
- **Thorn Palace: reception and council house of the Vicecanons and field-owners** (`palace`, the interior session). The rooms are written as the seat of a ruler with the ruler's bed and household. Change those words and the furniture that follows from them: no throne, no single grand bedroom. The building itself can stay as it is.
- **Private homes, about three in four of them Argonian** (`homes`, the interior session). Of 99 beds in private homes, 53 are marked Dunmer, 38 Argonian, 7 mixed and 1 Imperial. With the shrine, the traders and the lodgings that makes Thorn a mostly Dunmer city. Leave Canal08, Canal11, Canal19, Canal21 and Canal22 Dunmer (12 beds). Mark the other Dunmer homes Argonian or mixed: they are the same rooms with other people's things in them.
- **Beds for the people below who have none set aside**: `boatman`, `ship-crew`, `enchanter`, `innkeeper`, `purse-cutter`, `fence`, `factor`, `field-owners`, `relic-dealer`, `grandmother`, `divers`. The table of people says where each could sleep.

## Who lives here

- Thorn is the richest city of the north-east. Its wealth is saltrice, the Tear road, tolls and smuggling. It is beautiful and dangerous: purses are cut in the market and the guards look away.
- About three residents in every four are Argonian. About one in five is Dunmer, many of them from mixed families. A few are Imperial by descent. The Dunmer built much of what stands and House Dres ruled here once. They lost the city long ago. So the buildings can be as Dunmer as the approved pictures show, and most of the people who sleep in them now are Argonian.
- Who sleeps in a room decides what is in it. An Argonian family in an old Dunmer house has reed mats, bright cloth, clay jars, nets, tools for the paddies and a sprig or charm from the Hist. A Dunmer family has an ancestor shelf, a few old good things from Morrowind and a table with chairs. Mixed families have both.
- The people are field-owners, saltrice gangs, porters, dock hands, brokers, weavers, tanners, boatmen, shopkeepers and smugglers. Many families are the children of people who worked these fields in chains. Some are the children of people who managed them. Who owns which field is the quarrel of the city.

## Who rules, and the law

- Thorn has no king, prince, governor or lord. One to three Vicecanons, chosen in the city, settle disputes, together with the families who own the saltrice fields.
- Thorn Palace is therefore a public building. It is where the Vicecanons and field-owners receive people, meet and give dinners. It has guest rooms and a steward. It is nobody's royal home.
- The law is the Argonian one. There is no jail or cell inside Thorn. A person who does wrong is set days of labour, called the Owing. It needs an outdoor work spot with a bedroll, a spot on a street where the person is let go, and one locked chest of stolen goods with the people who look after the law.
- The watch belongs to the Vicecanons and is easily bribed. Its people are Argonian and Dunmer, not Imperial, even where their building is an old Imperial keep.
- Fort Thornmoth is separate. The Archwardens hold it: Argonians of old land-managing families who keep Imperial ways. It has its own foreign law with a real cell, and it takes the toll on the road into Thorn.

## What each part of the place must have

### Who rules

**The Vicecanons' hall: field disputes are heard here and a ship's log is handed in** · `vicecanons-hall` · firm · met by what you have built

Where: Vicecanons, Hearing.

- a bench for one to three Vicecanons
- floor for two parties and seats for listeners
- a receiving desk where the player gives the log to the factor
- open to everyone in the day

**Thorn Palace: reception and council house of the Vicecanons and field-owners** · `palace` · firm · wrong as it is

Where: ThornPalace.

- a reception room
- a dining table for eight: the captain of Fort Thornmoth dines here some evenings
- a room of field maps and claims
- bedrooms for a Vicecanon, a steward and guests, all much alike in rank

To do, the interior session: The rooms are written as the seat of a ruler with the ruler's bed and household. Change those words and the furniture that follows from them: no throne, no single grand bedroom. The building itself can stay as it is.

### The law

**The watch: a bounty can be paid here** · `watch-house` · firm · partly met

Where: OldKeep, OldKeepReturn1.

- a desk with a guard at it at every hour
- beds for the watch
- no cell

To do, the interior session: The rooms are right. The people in the data are marked Imperial. The watch are Argonian and Dunmer.

**One locked chest of stolen goods** · `stolen-goods` · firm · met by what you have built

Where: Vicecanons.

- with the Vicecanons' evidence

**The labour the law sets, in the saltrice fields** · `owing-work` · firm · partly met

Where: Coldbrine, Hearing.

- a work spot at the edge of a paddy that is reached dry from the south (Coldbrine) gate
- a bedroll under a field shelter beside it
- the let-go spot at the Hearing

To do, the exterior session: The let-go court is there. Reserve the work spot and shelter by the nearest paddy. Ervyn Cardruhn is set to work there too in one ending, so leave room for two.

**Fort Thornmoth: the toll on the road** · `fort-toll` · firm · partly met

Where: fort-thornmoth.

- a toll post with a guard by day and by night
- room for a cart to stop
- a second guard's spot at the gate, where a cart is let through unsearched

To do, the exterior session: Record the toll guard's spots.

**Fort Thornmoth: cells for the fort and for two watch posts on the road** · `fort-cells` · firm · met by what you have built

Where: MothBond.

- one cell with a bed, a lock and an evidence chest outside it, and a let-go spot in the yard
- a store that locks, with goods taken from smugglers

### What the story needs

**The boatman's ferry bench on the island quay, where most players first set foot in Thorn** · `ferry-landing` · firm · partly met

Where: Arrival, ShipQuay, Bridge.

- a bench with a board or post showing the fares
- the boatman stands or sits there at every hour of the day and night, under a lamp
- a clear landing spot for arriving passengers within 10 metres
- a way from it over the bridge to the water gate that is never shut
- open level paving round it, so that an arrival is noticed on the quay and not from across the water

To do, the exterior session: The quay, bridge and lamps are built. There is no bench or fare board. Add them in the Arrival space and record the spots.

**The Saltrice Queen: a trading ship at the quay that two story lines end on** · `saltrice-queen` · firm · missing

Where: ShipQuay, QuestBerth.

- moored alongside the island quay with a gangplank a person can walk at any hour
- standing room on deck for four people and on the quay beside it for four more
- a cabin or hold door that locks with a master lock
- inside: a hold with barrels and room for a fight of five people, a strongbox, one large carved stone, a table or shelf for one satchel, bunks for a crew of three and a small master's cabin
- it can be shown as sailed or closed afterwards without leaving a hole in the quay

To do, both sessions: A berth is reserved and model ships are moored. No ship can be boarded and no inside exists. This is the largest gap in the city.

**House Cardruhn's rooms** · `cardruhn-house` · firm · met by what you have built

Where: Cardruhn.

- beds for Ervyn and one or two of the house
- a small ancestor shrine
- a shipping desk with letters

**Llaros Seloth's house, a safe house** · `two-lanterns` · firm · partly met

Where: TwoLanterns, TwoLanternsReturn1.

- a front door with exactly two iron lanterns and his name
- a bed and a chest the player may use, in a room away from the street
- a repair bench as its visible trade
- it can be shut up, or opened as a shop, later in the story

To do, the exterior session: The rooms are right. We could not find the two iron lanterns or the name at the door in the exterior's data: please fix both to the front.

**House Ulvarys' counting-house on the quay: the player breaks in at night** · `ulvarys` · firm · met by what you have built

Where: Ulvarys.

- the family's name at the door and a lock an expert picks
- two watchmen who walk it at night, each with a bed
- the factor's room with a letter chest
- a separate strongbox of 400 gold
- somewhere to hide and a second way out

To do, the interior session: One of the two buildings' bed notes speaks of a single watchman. Two beds must read as the two watchmen's, and the factor needs one of his own somewhere.

### Services a visitor uses

**Ervyn Cardruhn's stall in the market square: general goods, and the way into House Cardruhn** · `cardruhn-stall` · firm · partly met

Where: Market.

- a stall in the Market that can be told from its neighbours
- a counter, stock and a strongbox behind it that locks
- open standing room of at least 5 by 5 metres in front, in his sight, where the player shows him a spell
- he is there from 8 to 8

To do, the exterior session: Seven stalls stand in the Market. Say which one is his, give it a fixed strongbox place and leave the floor in front free.

**The smith by the west gate, with a second worker's place** · `smith` · firm · partly met

Where: WestForge, SmithYard.

- forge, anvil, grindstone, armour workbench and smelter, each with room to use it
- a counter
- a second standing place in the yard for Huzei, who comes to work here later
- beds for the smith and for Huzei

To do, both sessions: Forge, anvil and grindstone are marked. The armour workbench and the smelter are not. Put them in the yard or the forge room and record the spots.

**A tanning rack at the hide quay** · `tanner` · firm · met by what you have built

Where: HideYard, HideStore.

- a working rack outdoors with room in front

**The resin seller** · `apothecary` · firm · met by what you have built

Where: ResinShop, ResinShopReturn1.

- a counter
- an alchemy table a visitor can reach
- a home

**The enchanter and spell seller in the Conclave of the One** · `enchanter` · firm · partly met

Where: ConclaveOne.

- a counter
- an enchanting table a visitor can use freely
- a bed for the enchanter, here or in a house nearby

To do, the interior session: The trader has no bed anywhere. Give them a small room behind, or tell us which private house is theirs.

**The dock tavern: drink, food, a rented bed, and trouble** · `tavern` · firm · partly met

Where: DockTavern.

- a bar the innkeeper stands behind
- a hearth with a cooking pot a visitor can use
- seats for eight or more in the evening
- the innkeeper's own bed
- at least one bed let to a visitor, in a room of its own with a chest
- a quiet corner for the purse-cutter who teaches picking pockets

To do, the interior session: Both beds are let. The innkeeper has none. Mark the hearth as the cooking spot for visitors.

**A smuggler on the quay who buys stolen goods** · `quay-fence` · firm · missing

Where: ShipQuay, HideStore, PuntLane.

- a spot on the quay out of the lamps' light, or a back corner of the hide store
- a bed somewhere by the water

To do, both sessions: No spot or home is set aside.

**The Vicecanon's factor, who receives reports and teaches the art of talking people round** · `factor-teaches` · firm · partly met

Where: Vicecanons, Market.

- a bench or desk in the Vicecanons' hall by day
- a seat in the Market at some hours
- a bed

To do, the interior session: The bench in the hall is there. No bed is set aside: a guest room in Thorn Palace or a private house near the Hearing would do.

**Fort Thornmoth: the quartermaster sells arms and armour** · `fort-services` · firm · partly met

Where: MothArms, MothBarracks, MothCaptain.

- a counter
- a grindstone and an armour workbench in the yard
- a small Imperial shrine in the yard
- one bed lent to a visitor in the barracks
- the captain, who teaches Block, has a room

To do, both sessions: The grindstone is indoors, which is fine. No armour workbench or shrine is marked.

### Ways in, out and through

**The ways through the city** · `gates` · firm · met by what you have built

Where: WaterGate, Coldbrine, FortRoad.

- from the water gate to the Coldbrine gate, and from the west gate to the water gate, on foot at every hour
- no gate that shuts across either way

**The road from Fort Thornmoth to the west gate** · `fort-road` · firm · partly met

Where: FortRoad.

- one unbroken road or causeway a cart can use

To do, the exterior session: About 160 metres between the fort and the city still has no road in our world. Finish yours to the edge of your ground and record its end point. We join it.

**Fort Thornmoth: the watch boat's jetty and the north door** · `fort-jetty` · firm · partly met

Where: fort-thornmoth.

- a jetty for one boat, reached from the yard without passing the toll gates

To do, the exterior session: Record the jetty and its mooring as an outdoor space of the fort.

### Trade and work

**Saltrice to harvest, and people working it** · `paddies` · firm · partly met

Where: paddies.

- six plants or patches near a dry path
- work spots for a gang of four with a foreman

To do, the exterior session: Record the six harvest spots and the gang's spots.

**People in the market and halls who buy what the country round sends in** · `buyers` · firm · partly met

Where: MerchantHall, StoneMarket, WeighYard, Market, StoneQuay.

- a buyer of stone and timber
- a buyer of pots, clay and dye
- a buyer of salt, hides and sap
- sellers of cloth, rope, iron and rice
- a Dunmer dealer in old Velothi things, with a small shop or stall

To do, the interior session: There is room for all of them. The dealer in old things has no shop: Canal25, a house with a small shop, or the Merchants' Hall would suit.

### Faith

**The shrine of Saint Roris** · `roris-shrine` · firm · met by what you have built

Where: SaintRoris, SaintRorisReturn1, ShrineCourt.

- one altar where a visitor is blessed
- standing or kneeling room for four
- priests' beds

**A few shrines of the Nine in the old Imperial quarter** · `nine` · firm · met by what you have built

Where: Nine, NineCourt.

- small, quiet and little used

**The Hist at the field edge, where the Argonians of Thorn worship** · `field-hist` · firm · partly met

Where: field-hist.

- reached dry on foot from the west gate or the Coldbrine gate
- standing room for ten and a place to leave small gifts
- in the evening it is the busiest place of worship in the city

To do, the exterior session: Its place is reserved. Record a ring of standing spots and an offering spot on its city side.

### Homes and beds

**Private homes, about three in four of them Argonian** · `homes` · firm · wrong as it is

Where: the Canal houses.

- each bed belongs to someone
- what is in each home follows who lives in it
- the watch families' house by the west gate stays

To do, the interior session: Of 99 beds in private homes, 53 are marked Dunmer, 38 Argonian, 7 mixed and 1 Imperial. With the shrine, the traders and the lodgings that makes Thorn a mostly Dunmer city. Leave Canal08, Canal11, Canal19, Canal21 and Canal22 Dunmer (12 beds). Mark the other Dunmer homes Argonian or mixed: they are the same rooms with other people's things in them.

### The day

**Water and washing** · `washing` · soft · met by what you have built

Where: Cistern, YardCut.

- the cistern, with room for three and seats
- a place to wash cloth

**Food in the open at midday** · `midday-food` · soft · partly met

Where: Market, WeighYard.

- one cook's stall with seats in the Market or the Weigh Yard

To do, the exterior session: Say which pitch serves food.

### Character

**The old Mages Guild hall, shut long ago, now a saltrice store** · `guild-store` · firm · met by what you have built

Where: GuildGranary.

- grain in rooms that were plainly once something finer

## What each room gives the player

Every door earns its opening. The room is furnished for the use in this table, with the thing it gives in its place: a shop's counter and goods, a locked chest, the book on its shelf, the spare bed. A room with an owner is furnished to look as if that owner furnished it, by the looks below the table.

| Room | What it is | Whose | What it gives the player |
|---|---|---|---|
| `Canal01` | shop |  | bows, arrows and staves from the river camps' timber; the yard's strongbox |
| `Canal01Return1` | watch |  | a teacher, Block, Journeyman: Dezhal, who trained at Fort Thornmoth; a free bed: a bunk for whoever trains here |
| `Canal02` | shop |  | buys and sells books, scrolls and old papers; a skill book, Speech: in the back room, not for sale |
| `Canal02Return1` | shop |  | picks, rope, torches, lockpicks and salves for going underground; a teacher, Lockpicking, Journeyman: Mehz-Ra, while her arm mends |
| `Canal03` | shop |  | an oven that bakes for anybody who brings flour; saltrice flour, flatbread and cakes |
| `Canal03Return1` | shop |  | buys hides, meat and animal parts from hunters; sells salt, leather and smoked fish |
| `Canal04` | store |  | to pick or buy: seed rice in jars; a box of old field deeds, an Apprentice lock |
| `Canal04_1` | home |  | a skill book, Two-Handed: about the day the Dres fell; the family chest, an Expert lock |
| `Canal04Return1` | workshop |  | the box of things found in pockets: coins, a ring, a key nobody has asked for |
| `Canal04Return1_1` | shop |  | clothes, boots and hoods that nobody came back for, cheap |
| `Canal04Return1_2` | hideout |  | his savings and three old bronze pieces, a Novice lock; his own map of the way down at Kharraluhl |
| `Canal04Return1_3` | hideout |  | a purse he does not dare to spend, an Apprentice lock |
| `Canal05` | home |  | a skill book, Lockpicking: with her notes in the margins; finds she has not sold, an Apprentice lock |
| `Canal05Return1` | home |  | sixteen years of lost property from the tavern, a Novice lock |
| `Canal06` | home |  | the grain money, an Adept lock; a skill book, Alteration: taken from the old guild hall |
| `Canal07` | home |  | the fort road's bribes, in a box with an Adept lock |
| `Canal08` | shop |  | iron and steel bars, tools, arrows, lamps and linen |
| `Canal08Return1` | shop |  | fine straw cloth, robes and dyed clothes |
| `Canal09` | home |  | a true set of the city weights: laid beside the ones at the balance they show which was filed; two bribes he never spent, an Adept lock |
| `Canal10` | shop |  | fresh herbs, seed and garden plants only: no potions; to pick or buy: the drying room's bunches |
| `Canal11` | inn |  | a rented room: she takes the money for the room upstairs; a skill book, Conjuration: among the ancestor things |
| `Canal11_1` | inn |  | a rented room: two beds, a hearth and a chest of the player's own for as long as it is paid |
| `Canal12` | home |  | the best private chest in the city, an Expert lock |
| `Canal12_1` | home |  | a skill book, Speech: a book of field law; her chest, an Expert lock |
| `Canal13` | shop |  | pearls, shell, brass and mended jewellery from the wrecks |
| `Canal13_1` | hideout | The smuggling rings of Thorn and Gideon South Watch (inner) | moon sugar, skooma and the ring's money, an Expert lock; a skill book, Sneak: beside the scales |
| `Canal14` | office | The saltrice gangs | saltrice and river crab for what a person can pay; a pot to cook at: the common pot; to pick or buy: Stands-To-Noon buys saltrice the player has cut |
| `Canal15` | home |  | a skill book, Archery: on taking fish with a bow; the fish money, a Novice lock |
| `Canal16` | home |  | the dead man's knife, for his daughter in Tsonac; a free bed: a mat for anybody who has worked a day |
| `Canal16Stilt` | workshop |  | smoked eel, fresh eel and broth; a pot to cook at: the smoking fire |
| `Canal17` | home |  | the pay he is about to send up the river, a Novice lock; a skill book, Block: propping a shutter |
| `Canal17Stilt` | workshop |  | mats and bedrolls; a free bed: she lets a tired stranger try a mat |
| `Canal18` | home |  | Mudreen's spare key to the Ulvarys counting-house |
| `Canal18Stilt` | home |  | a skill book, One-Handed: about Heita-Meen; a Dres overseer's ring he has never explained, a Novice lock |
| `Canal19` | shop |  | pots, glazed ware, dyes and clay; buys pottery at three times the river price |
| `Canal19_1` | store |  | the red dye recipe and her purse, in a chest with an Adept lock |
| `Canal20` | workshop |  | a tanning rack to use, by the door, for anybody with a hide; leather, strips and hide armour |
| `Canal21` | home |  | her family's grave goods, an Adept lock; a skill book, Restoration: a Temple prayer book |
| `Canal22` | hall |  | a teacher, Speech, Expert: Quen-Sulei, between hearings |
| `Canal22_1` | store |  | the Threeth and Vaxeel papers, and what each family left with them, behind an Adept lock |
| `Canal23` | home |  | brass and silver off the wreck, an Apprentice lock; a spell book, Waterbreathing, traded by a ship's mage for a brass lamp |
| `Canal23Stilt` | home |  | other people's purses, an Adept lock; a skill book, Pickpocket: under the bed |
| `Canal24` | home |  | the mate of the Pale Harvest's last letter home, among the Othril papers; his fare box, an Apprentice lock |
| `Canal24Return1` | workshop |  | baskets, sacks and straw goods; buys reed and straw |
| `Canal25` | shop |  | buys and sells old bronze, amulets and masks; the good pieces upstairs, behind an Adept lock |
| `Canal25Return1` | player home |  | a house to buy: bed, hearth, chests nobody else opens, a work room with space for a bench; an alchemy bench to use, in the work room |
| `Canal25Return2` | watch | The Vicecanons | a teacher, Sneak, Journeyman: Nuleesh, by day; torches and lanterns from the lamp store |
| `Canal25Return2_1` | hideout |  | soul gems and a purse set aside for a welkynd stone; a skill book, Enchanting: with the buyer's notes in it |
| `Canal26` | workshop |  | cloth off the loom, hoods and wraps |
| `Canal26_1` | workshop |  | a skill book, Light Armor: patterns for a quilted coat |
| `Canal27` | temple |  | a teacher, Restoration, Expert: Mirise Oren, once a battle healer; healing potions and bandages at cost |
| `Canal27_1` | temple |  | a free bed: for a player who is ill or hurt; the medicine chest, a Novice lock |
| `Canal28` | workshop |  | tools, nails, pitch and planks; a teacher, Smithing, Journeyman: Weema-Sul, on seams, rivets and leather |
| `Cardruhn` | home | House Cardruhn (front) | a skill book, Conjuration: under the ancestor shelf; the family chest, an Expert lock |
| `Cardruhn_1` | shop | House Cardruhn (front) | Morrowind goods and saltrice, when the market stall is shut |
| `ConclaveOne` | shop | The Conclave of the One | Illusion and Alteration tomes to Adept, soul gems, scrolls; an enchanting table to use, on the open side of the counter |
| `DockTavern` | inn |  | drink and food; a rented room: a room for the night; a pot to cook at: the back hearth; a teacher, Pickpocket, Journeyman: Never-Short, at the corner table by night |
| `GuildGranary` | store |  | saltrice by the sack, bought and sold; a spell book, Alteration, Apprentice: in the guild's last locked chest, behind the bins |
| `HideStore` | shop | The smuggling rings of Thorn and Gideon South Watch (front) | the fence buys stolen goods, once the player has done the ring a favour; moon sugar in a crate of hides |
| `MerchantHall` | hall |  | the brokers buy what the country sends in, whole loads at a time; the money room upstairs, behind an Adept lock |
| `MothArms` | shop | The Archwardens | arms and armour the fort does not need; a grindstone to use, upstairs |
| `MothBarracks` | watch | The Archwardens | a free bed: one guest's bed, for a traveller who has paid the toll |
| `MothBond` | watch | The Archwardens | the confiscation store: moon sugar, skooma and what was taken with them; a skill book, Lockpicking: taken from a prisoner |
| `MothCaptain` | watch | The Archwardens | the pay chest, an Expert lock; a teacher, Block, Journeyman: Captain Tullus Xoth-Mar |
| `Nine` | temple | The temples of the Nine | a blessing: five small shrines, each with its own blessing |
| `Nine_1` | temple | The temples of the Nine | the chapel's collection box and an old amulet in the locked chest |
| `NineReturn1` | inn |  | the lodging table: bread, broth and small beer; a pot to cook at: the lodgers' hearth |
| `NineReturn1_1` | inn |  | a rented room: the cheapest rented bed in the city; lodgers' chests, Novice and Apprentice locks |
| `OldKeep` | watch | The Vicecanons | a teacher, One-Handed, Expert: Captain Hresh-Vaan, once her watch trusts the player; the chest of seized weapons |
| `OldKeepReturn1` | watch | The Vicecanons | a grindstone to use, in the arms room; an armour bench to use, in the arms room |
| `OldKeepReturn1_1` | watch | The Vicecanons | a skill book, Block: beside the duty list; the card table's stake and the corporals' chests |
| `ResinShop` | shop |  | saltrice, sap resin and marsh ingredients; an alchemy bench to use, in the shop, on the visitor's side |
| `ResinShopReturn1` | store |  | a skill book, Alchemy: left open on the sorting table; to take: resin and dried roots on the racks, for whoever gets in |
| `Riana` | office |  | a skill book, Alteration: on the shelf the keeper lends from |
| `Riana_1` | office |  | the keeper's locked chest: the books too valuable to lend, a spell tome among them |
| `SaintRoris` | temple | The priests of Saint Roris | a blessing: cures disease and gives Resist Disease for eight hours |
| `SaintRorisReturn1` | temple | The priests of Saint Roris | a free bed: a pilgrim's bed, for anybody who has knelt at the shrine; a skill book, Restoration: on the vestry shelf |
| `SaltriceQueen` | ship | House Cardruhn | the strongbox in the hold, a Master lock; the fight in the hold |
| `StoneMarket` | hall |  | Weighs-Twice buys ore, ingots and gems at the city's weight |
| `TearFactors` | inn |  | Tear wine and a good dinner |
| `TearFactors_1` | inn |  | a rented room: the best rented bed in the city; two traders' chests, Adept locks |
| `ThornPalace` | hall | The Vicecanons | the steward Arvyn Telothri sells the key to the house on the west gallery (Canal25Return1); the good silver in the dining room, for a thief |
| `TollClerk` | hall |  | paper, ink, blank contracts and copied books |
| `TollClerkReturn1` | store |  | a skill book, Pickpocket: impounded from a cutpurse and filed under P; forty years of tolls, and the interest Publius Voren took, in a locked chest |
| `TwoLanterns` | hideout | The Chainbreakers (front) | a free bed: for a friend of the Chainbreakers; rope, cord and wax |
| `TwoLanternsReturn1` | home | The Chainbreakers (inner) | a free bed: behind the wall, once the player is trusted; a skill book, Sneak: read to the people who wait here |
| `Ulvarys` | store | House Ulvarys | the strongbox of 400 gold behind an Expert lock, two watchmen by night |
| `Vicecanons` | hall | The Vicecanons | the locked chest of stolen goods: what the watch took from the player is here |
| `Vicecanons_1` | hall | The Vicecanons | a skill book, Speech: a book of pleadings on the clerk's desk |
| `Votives` | shop |  | lamp oil, torches, candles, incense and offerings |
| `WestForge` | shop |  | iron, steel and Dunmer chitin; a forge to use, with its anvil; a grindstone to use, by the light; an armour bench to use, by the wall |

### The Archwardens

`archwardens`

**Shows.** An Imperial fort lived in by Argonian soldiers: a toll table, racks of arms in order, mats beside old Imperial bunks.

**Hides.** What is let through the gate for money, and in some forts who is in the cellar.

**Colours and materials.** Grey stone, marsh green, bone-white, iron.

**Light.** Braziers and torches, few and well placed; the toll table is lit all night. **Sound.** Boots, a chain hoist, a card game.

**Mark.** The arch and toll chain on green, at the gate, the keep door and the captain's wall.

**The private or secret room.** The bond store and the cells are shut to travellers.

**For the player.** A bed for whoever pays the toll, a smith, a trainer, the pay chest, seized goods.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| weapon racks, full and in order | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |
| the toll table: ledger, coin and strongbox | any room | `TGDummyLedger`, `CoinPurseMedium`, `DLC2TreasStrongBox`, `SafewithLock` |
| seized goods in the bond store | any room | `01skooma`, `patMoonSugarBarrel01`, `patMoonSugarBarrel02` |
| Argonian baskets and mats in a stone barrack | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `ALPAClutterRugs` |
| a practice target | any room | `ArcheryTarget`, `ArcheryTargetTripod` |
| their banner | any room | `ArgoniaBannerArchwardens` |

Sources: story/lore/extrapolation/argonia-4e201-state.md sections 1 and 2.5; story/design/quests/lines/consistency.md section 1; newworld/sources/research/cultures.json (crimson-red).

### The Chainbreakers

`chainbreakers`

**Shows.** A plain house with two lanterns by the door, more beds than family and a pot that is always too big. The Well-Room shows its work openly.

**Hides.** The people sleeping behind the wall, the rolls taken, the boats.

**Colours and materials.** Undyed ochre and brown cloth, rope, old Ayleid white stone in the Well-Room.

**Light.** Two lanterns side by side wherever they live, Skyrim's iron lantern. The room behind the wall has one shaded candle. **Sound.** Low voices, a kettle, someone listening at the door.

**Mark.** Two lanterns outside. The banner (a broken chain scratched into ochre cloth) hangs only inside a hidden room.

**The private or secret room.** The front is a lampwick maker's, a chandler's, a farm. The hidden room is mats edge to edge, packed bundles, cut shackles and a way out.

**For the player.** A bed for a friend, a chest that fills as rank rises, rope, lockpicks, a password that works in the next town.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| the two lanterns, always a pair | front and inner | `CandleLanternwithCandle01` |
| cut shackles, saved | front and inner | `ImperialWallShackle01`, `dunRiftenJailLooseBrickActivator` |
| stolen work rolls, some half burnt | front and inner | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `RuinedBook`, `RuinedBook02`, `PaperRoll` |
| spare beds and bundles | front and inner | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `SOMRHammock`, `SOMRHammockLeft`, `SOMRHammockLegs`, `SOMRHammockRight` |
| lockpicks and a practice lock | front and inner | `Lockpick`, `SkillLockpicking3` |
| their banner | inner rooms only | `ArgoniaBannerChainbreakers` |

Sources: story/design/quests/lines/chainbreakers-newworld.md sections 1, 2 and 7; story/lore/topics/loading-facts.md:724.

### The Conclave of the One

`conclave-of-the-one`

**Shows.** A shrunken foreign chapel that sells spells to pay for its roof.

**Hides.** How few still come to pray.

**Colours and materials.** Faded blue, chalk, brass.

**Light.** Candles in clusters, more than the congregation needs. **Sound.** One voice where there was a choir.

**Mark.** None made.

**The private or secret room.** No secret room is recorded.

**For the player.** Spell tomes, soul gems, scrolls, an enchanter to use.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| candles in clusters | any room | `GlazedCandles01`, `GlazedCandlesStatic`, `GlazedCandlesStatic02`, `CandlePlateSilver`, `CandleBowlSilver01` |
| an arcane enchanter | any room | `CraftingEnchantingWorkbench`, `CraftingEnchantingWorkbenchTabletop` |
| scroll racks and tomes | any room | `01scrolls`, `PIANOScrollPile`, `ALPAClutterScrolls01`, `ALPAClutterScrolls02`, `ALPAClutterScrolls03`, `ALPAClutterScrolls04`, `ALPAClutterScrolls05`, `ALPAClutterScrolls06`, `ALPAClutterScrolls07`, `ALPAClutterScrolls08` |
| soul gems for sale | any room | `MorrClutterSoulgemBowl`, `MorrClutterSoulgemBasket01`, `SoulGemHolder` |

Sources: story/lore/topics/guilds-and-orders.md, The Conclaves and the cult of Seth; story/lore/thorn.md:16.

### House Cardruhn

`house-cardruhn`

**Shows.** In Thorn, a respectable Dunmer trading family: good chests, plain food, an ancestor shelf, bills of lading squared on a desk. At Ovezza and Kaochalit nothing is pretended: this is where the dead are brought in, raised, bound, counted and sold.

**Hides.** That its goods are corpses. The front shows two or three small wrong things and never a bone, a body, a black gem in plain sight or a stake.

**Colours and materials.** Front: lime plaster, dark timber, muted purple and ash-white cloth. Halls: black Velothi stone, ash-grey, bone, tarnished silver, the purple banner and the violet of soul gems. No red gore: bodies are stock here, handled cleanly.

**Light.** Front: daylight, one lantern at the desk, one candle always lit at the ancestor shelf. Halls: Dunmer lanterns only where somebody works, ash pits glowing low, candles at the binding table and the shrine, soul gems giving their own faint light, the rows of the dead left at the edge of the dark. **Sound.** Front: the canal and the street. Halls: dripping water, a low hum by the gems, the small shifting sounds of the bound dead, and no talk.

**Mark.** The banner (a hand with a ring in a spiked shield, ash-white on purple) hangs on the market stall and, once, at the head of each hall. The spider in a circle is the inner mark: on Ovezza's cellar door, the key's bow and the silver token. It is never shown in Thorn.

**The private or secret room.** The front could be any careful merchant's house until a player reads the bills, the bookshelf and the shrine together. Behind the spider door every thing in the room has to do with the dead.

**For the player.** Thorn: Morrowind goods at the desk, a Conjuration book, the family chest. Ovezza: spells and soul gems from Dalvela, an arcane enchanter, robes, a bed for a member, tomes on the shelf and urns to rob. Kaochalit: Morvayn's table and papers, the enchanter, his chest, and at the end the hall itself as a home.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a Conjuration book lying where a prayer book should | front | `SkillConjuration1`, `SkillConjuration2`, `SkillConjuration3`, `SkillConjuration4`, `SkillConjuration5`, `Book2ReligiousAncestorsandtheDunmer` |
| a small shrine of Mephala set among the ancestors' things | front | `MephalaShrineSmall`, `DLC2ShrineMephala02` |
| soul gems offered as Morrowind curios, in a bowl by the ledger | front | `MorrClutterSoulgemBowl`, `MorrClutterSoulgemBasket01`, `MorrClutterSoulgemPile01` |
| Dunmer ash urns: one too many at home, whole ranks of them in the halls, some lidless and empty | front and inner | `DLC2DarkElfUrn`, `DLC2DarkElfUrnLidless`, `DLC2DarkElfUrn01AshSalts`, `DLC2DarkElfUrn01Loot`, `AshlanderUrn01`, `AshlanderUrn02` |
| black soul gems, empty and filled, on stands at the binding table | inner rooms only | `SoulGemBlack`, `SoulGemBlackFilled`, `SoulGemHolder`, `SoulGemHolderWithStand`, `MorrClutterSoulgemPile02`, `MorrClutterSoulgemPile03`, `MorrClutterSoulgemChest` |
| pulled grave-stakes, stacked like timber and tagged, one lying by each body | inner rooms only | `CIPHTBMRuinsXanGraveStake1`, `CIPHTBMRuinsXanGraveStake2`, `CIPHTBMRuinsXanGraveStake3`, `CIPHTBMRuinsXanGraveStake4`, `CIPHTBMRuinsXanGraveStake5` |
| coffins used as shipping crates, open and waiting | inner rooms only | `CommonCoffin01`, `CommonCoffinOpen01`, `CommonCoffinOpen02`, `SOMRCoffin01`, `SOMRCoffin02`, `SOMRCoffin03` |
| a working table of blades, picks and linen for making a body fit to stand | inner rooms only | `RuinsScalpel`, `RuinsScrewTool`, `RuinsEmbalmingPick`, `RuinsScissor`, `RuinsLinenPile01` |
| Argonian skulls and bones, sorted, never scattered | inner rooms only | `BoneArgSkull`, `BoneArgSkullFull`, `BoneArgSkullFullStatic`, `BoneArgSkullStatic`, `BoneArgTail`, `BoneArgTailStatic`, `CIPHTBMRuinsXanBonePile1`, `CIPHTBMRuinsXanBonePile2`, `CIPHTBMRuinsXanBonePile3` |
| ash pits with the old dead of the house in them | inner rooms only | `RedoranAshPit01`, `RedoranAshPit02`, `RedoranAshPit03`, `RedoranAshPit01Light`, `RedoranAshPit02Light` |
| Mephala's altar, webs left on it on purpose | inner rooms only | `DLC2ShrineMephala` |
| the purple banner | front and inner | `ArgoniaBannerHouseCardruhn` |
| an arcane enchanter that is used every night | inner rooms only | `CraftingEnchantingWorkbench` |

Sources: story/design/quests/lines/house-cardruhn.md sections 1, 2, 5 (quests 8 and 13), 8; newworld/story/data/db/place_note.jsonl (ovezza, kaochalit); story/lore/topics/sithis-nisswo-shadowscales.md, Other Argonian religion; docs/decisions/0006 point 7 and docs/design/ecology.md, The walking dead.

### House Ulvarys

`house-ulvarys`

**Shows.** A Dunmer counting-house that is proud of being lawful: rolls in racks, a clerk's desk, silver on the scales, a strongbox nobody tries to hide.

**Hides.** What the rolls are. Each is a person, with days added in a second ink.

**Colours and materials.** Lime plaster, dark polished timber, saltrice gold, brown ledger leather, a little silver.

**Light.** A good lantern over the desk, the rest of the room in shade; two watchmen's lights by night. **Sound.** A pen, a lock, someone waiting outside.

**Mark.** No banner is made for it (it cannot be joined). Its mark is its own paper.

**The private or secret room.** No secret room: what is wrong is on the open shelf for anyone who reads it. The strongroom behind is iron, with shackles on a nail that nobody has a use for any longer.

**For the player.** The strongbox, the great roll to steal, a debt to read about and act on.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| racks and piles of work rolls | any room | `ALPAClutterScrolls01`, `ALPAClutterScrolls02`, `ALPAClutterScrolls03`, `ALPAClutterScrolls04`, `ALPAClutterScrolls05`, `ALPAClutterScrolls06`, `ALPAClutterScrolls07`, `ALPAClutterScrolls08`, `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `01scrolls`, `PIANOScrollPile` |
| the business ledger, open | any room | `TGDummyLedger`, `TGRFOBusinessLedger` |
| the strongbox | any room | `DLC2TreasStrongBox`, `DLC2RRF05Strongbox`, `SafewithLock` |
| Dunmer hangings and rugs of the good kind | any room | `Tapestry01`, `Tapestry02`, `Tapestry03`, `TapestryRug01`, `TapestryRug02` |
| Dunmer urns and a family shrine, dusted | any room | `DLC2DarkElfUrn`, `DunmerShrineVeloth`, `DLC2ShrineBoethiah02` |
| old shackles | any room | `ImperialWallShackle01` |

Sources: story/design/quests/lines/owing-house.md; story/lore/topics/labour-and-bondage.md; newworld/sources/programmes/thorn.json (Ulvarys).

### The temples of the Nine

`nine-divines`

**Shows.** Cyrodilic temple rooms: altar, benches, flowers for Dibella in Gideon, five small shrines in Thorn.

**Hides.** Nothing but an empty collection box.

**Colours and materials.** Cream, rose, gilt.

**Light.** Many candles and one tall window. **Sound.** Bells are not used; a lute in Dibella's house.

**Mark.** The divine's own statue or shrine.

**The private or secret room.** None.

**For the player.** Blessings, Restoration and Illusion spells, music, teaching.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| the divine's shrine or statue | any room | `StatueDibella`, `StatueDibellaFlower`, `StatueDibellaGold`, `BYOHHouseInteriorPart206ShrineDibella`, `ShrineOfZenithar`, `BYOHHouseInteriorPart191ShrineArkay`, `BYOHHouseInteriorPart193ShrineMara`, `BYOHHouseInteriorPart195ShrineZenithar` |
| banks of candles | any room | `GlazedCandles01`, `GlazedCandlesStatic`, `ImpCandelabraCandle01`, `ImpCandelabraCandle02`, `SilverCandleStick01` |
| a lute in Dibella's house | any room | `Lute` |

Sources: newworld/sources/programmes/gideon.json (Dibellaseum); newworld/sources/programmes/thorn.json (Nine); story/lore/topics/foreign-powers.md, The Empire.

### The priests of Saint Roris

`saint-roris`

**Shows.** A Dunmer saint's shrine in a mainly Argonian town: careful, scrubbed and open to all.

**Hides.** That Roris died at the hands of an Argonian revolt, and what people here think of that.

**Colours and materials.** Ash-white, saffron, dark timber.

**Light.** Hanging censers, lanterns, a bank of candles before the saint. **Sound.** Chanting in Dunmeris.

**Mark.** None made; the saint himself is the sign.

**The private or secret room.** The vestry has the old Dres gifts, put away.

**For the player.** A blessing, a pilgrim's bed, a Restoration book.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a Dunmer saint's shrine | any room | `DunmerShrineVeloth`, `DunmerShrineNerevar`, `DunmerShrineAralor01`, `DunmerShrineDelyn`, `DunmerShrineFelms01`, `DunmerShrineJiub` |
| censers | any room | `DDRCenserHanging`, `DDRCenserFloor` |
| ash urns of the faithful | any room | `DLC2DarkElfUrn`, `AshlanderUrn01` |
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLantern03`, `DLC2DarkElfLanternGlow01` |
| Dunmer temple hangings | any room | `Tapestry04`, `Tapestry05`, `Tapestry06`, `DLC2BannerTemple01` |

Sources: story/lore/topics/history-timeline.md:66; story/lore/loading-facts.json:5868; newworld/sources/programmes/thorn.json (SaintRoris).

### The saltrice gangs

`saltrice-gangs`

**Shows.** Field labourers' common hall: one great pot, a board of day work, sickles by the door.

**Hides.** Who has run from an Owing and is asleep in the loft.

**Colours and materials.** Rice gold, mud, washed-out blue.

**Light.** The cooking fire and the open door. **Sound.** A work song, bowls.

**Mark.** None.

**The private or secret room.** No hidden room, only a loft nobody mentions.

**For the player.** Cheap food, the common pot, rice to sell to the foreman.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| saltrice, sheaved, cooked and baked | any room | `ArgoniaPackHarvCITSSaltrice`, `ArgoniaPackHarvCITSSaltriceINGR`, `ArgoniaPackHarvCITSSaltriceLeaf`, `SaltriceNoodles`, `SaltriceFlatbread`, `SOMRSaltricePorridge` |
| baskets, stacked | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket` |
| a drum and a bone flute | any room | `InstrumentDrumSTATIC`, `00GV_Drum`, `SaxhleelBoneFlute` |

Sources: newworld/sources/programmes/thorn.json (Canal14); story/lore/topics/labour-and-bondage.md.

### The smuggling rings of Thorn and Gideon South Watch

`smugglers`

**Shows.** A hide store: skins, salt, a smell that ends most searches.

**Hides.** Moon sugar in the hides, a counting room over the shop, the nights the fort gate is left open.

**Colours and materials.** Raw hide, salt white, sugar crystal.

**Light.** Shuttered. One lamp on the scales. **Sound.** Scraping, a barge knocking.

**Mark.** None.

**The private or secret room.** The counting room is as neat as the shop is foul.

**For the player.** A fence, moon sugar and skooma, the tally that says which night.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| hides over everything | front | `CrocodilePelt`, `SwampStalkerHide`, `mihailcrocodileleatherSALT`, `SwampLeviathanHide` |
| moon sugar and skooma | inner rooms only | `01skooma`, `patMoonSugarBarrel01`, `patMoonSugarBarrel02`, `DwaSpMoonSugar`, `patSkoomaChest` |
| the ring's tally and money | inner rooms only | `TGDummyLedger`, `CoinPurseLarge`, `patStrongBox`, `SafewithLock` |

Sources: newworld/sources/research/places/northeast.json:274; newworld/sources/programmes/thorn.json (HideStore, Canal13_1).

### The Vicecanons

`vicecanons`

**Shows.** A magistrate's room in a Dunmer-built house: evidence on a table, benches facing one seat, tea.

**Hides.** The gifts that arrived this month.

**Colours and materials.** Lime white, dark timber, one good rug.

**Light.** Lanterns over the hearing table. **Sound.** People waiting their turn.

**Mark.** None made; the room is known by its board and its bench.

**The private or secret room.** The locked chest of stolen goods and the log the captives were written in.

**For the player.** Pay a bounty, hand in evidence, a Speech book, the stolen-goods chest.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| evidence set out and labelled | any room | `Lockpick`, `CoinPurseSmall`, `01skooma` |
| case papers | any room | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `PaperRoll`, `PIANOScrollPile` |
| the clerk's desk and lectern | any room | `DLC2CommonDesk01`, `NobleLectern01`, `NobleDesk01` |
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLanternGlow01`, `DLC2DarkElfLanternGlow04` |
| a Dunmer rug or hanging | any room | `TapestryRug01`, `TapestryRug02`, `Tapestry01` |
| the watch's racked arms | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |

Sources: story/lore/thorn.md:6-8; story/lore/extrapolation/argonia-4e201-state.md sections 1, 2.2 and 4; newworld/sources/programmes/thorn.json (rule).

## The people who need a bed and a place to work

| Who | What they do | People | Sleeps in | Works at | Their day | Firm | State |
|---|---|---|---|---|---|---|---|
| Faldren Othril (`boatman`) | ferryman; also wants his father's sunk boat found | Dunmer, a man | Canal24, DockTavern | ferry-landing | at the ferry bench day and night | firm | missing. Give him a home by the quay. Canal24 opens on the arrival quay. |
| Ervyn Cardruhn (`ervyn`) | general trader; head of House Cardruhn's trade here | Dunmer, a man | Cardruhn | cardruhn-stall | stall 8 to 8, home at night | firm | met by what you have built |
| three of the Saltrice Queen's crew (`ship-crew`) | sailors | Dunmer and Argonian | saltrice-queen | ShipQuay | on the quay and deck by day, aboard at night | firm | missing. They sleep aboard, so they need the ship. |
| not yet given a name (`smith`) | smith | Argonian | WestForge | WestForge, SmithYard | forge 8 to 7 | firm | met by what you have built |
| Huzei (`huzei`) | works in the smith's yard later in the story | Argonian | WestForge | SmithYard | yard 8 to 7 | firm | met by what you have built. The bed starts empty. |
| not yet given a name (`resin-seller`) | apothecary | Dunmer | ResinShop | ResinShop | counter 8 to 8 | firm | met by what you have built |
| not yet given a name (`enchanter`) | enchanter and spell seller | Dunmer | ConclaveOne | ConclaveOne | counter 8 to 8 | firm | missing. No bed. |
| not yet given a name (`innkeeper`) | runs the dock tavern | Argonian or Dunmer | DockTavern | DockTavern | bar from 8 to 2 at night | firm | missing. No bed. |
| not yet given a name (`purse-cutter`) | teaches picking pockets | any | Canal23Stilt, DockTavern | DockTavern, Market | market by day, tavern by night | firm | missing. No bed set aside. |
| not yet given a name (`fence`) | smuggler who buys stolen goods | any | HideStore | quay-fence | quay from dusk | firm | missing. No bed set aside. |
| one to three Vicecanons, not yet given names (`vicecanons`) | settle disputes, mostly over fields | mostly Argonian, one may be Dunmer | ThornPalace, Canal12 | Vicecanons, Hearing, ThornPalace | hearings 10 to 4, dinner at the palace | firm | partly met. Mark their beds as theirs. |
| not yet given a name (`factor`) | the Vicecanon's factor | Argonian or Dunmer | ThornPalace, Canal27 | Vicecanons, Market | hall by day | firm | missing. No bed set aside. |
| two or three field-owning families (`field-owners`) | own paddies; quarrel over them | Argonian | Canal12, Canal11 | Hearing, WeighYard | weigh yard in the morning, hearings later | firm | missing. Give at least two of the better houses to them. |
| the watch, up to ten (`watch`) | guards who look away | Argonian and Dunmer | OldKeep, OldKeepReturn1, Canal07 | FortRoad, Coldbrine, WaterGate, OldKeep | by day and by night in turn | firm | partly met. Change Imperial to Argonian and Dunmer. |
| Llaros Seloth (`llaros`) | mends rope and cord | Dunmer, a man | TwoLanterns | TwoLanterns | at his bench 8 to 8 | firm | met by what you have built |
| the Ulvarys factor and two watchmen (`ulvarys-factor`) | run the counting-house | Dunmer, watchmen any | Ulvarys | Ulvarys | factor by day, watchmen by night | firm | partly met. A bed for the factor. |
| not yet given a name (`relic-dealer`) | buys old Velothi things | Dunmer | Canal25 | Canal25 | shop 8 to 6 | firm | missing. No shop or bed set aside. |
| not yet given a name (`grandmother`) | wants an ancestor mask brought back | Dunmer | Canal21 | ShrineCourt | shrine court in the morning | firm | missing. One old woman's bed near the shrine. |
| two divers (`divers`) | dive on a wreck up the coast | Argonian | Canal23 | ShipQuay | quay | firm | missing. One dock home with diving gear. |
| a saltrice gang and its foreman (`gang`) | work the paddies | Argonian | Canal14, Canal16, Canal17 | paddies | paddies 7 to 6 | firm | partly met. Say which homes are theirs. |
| Temple priests (`priests`) | tend Saint Roris | Dunmer | SaintRorisReturn1 | SaintRoris | shrine by day | firm | met by what you have built. Six beds is generous. Two or three may be for pilgrims. |
| the captain, the Dunmer quartermaster and the garrison (`fort-garrison`) | hold Fort Thornmoth for the Archwardens; eight of them take turns at two posts on the road | Argonian, the quartermaster Dunmer | MothBarracks, MothCaptain, MothArms | fort-thornmoth | by day and by night in turn; the captain is away some evenings | firm | met by what you have built |

Where two sleeping places are given, choose one and write it in the data. Everyone else who lives here belongs to an unnamed household. Each bed is one person's.

## A usual day

- **Morning, 7 to 12**: work at the spots below; stalls and shops open at 8.
- **Midday, 12 to 1**: a meal: at the inn's tables, at a cook's fire or bench in the open, or at home.
- **Afternoon, 1 to 7**: work.
- **Evening, 7 to 10**: the inn, a shrine or the Hist, a seat in a court, or home.
- **Night, 10 to 7**: every resident is asleep in a bed of their own, apart from the watch on duty and the people marked as there day and night.

So the place needs, besides beds: somewhere to eat at midday, somewhere to drink at night, somewhere to pray, somewhere to trade, somewhere to wash and somewhere to sit.

## What must not be here

- A ruler, a throne, a royal bedroom or a royal household anywhere in Thorn.
- A cell or prisoner inside the city. The only cells are at Fort Thornmoth.
- A Hist inside the walls. The city's one Hist stands at the edge of the fields outside, and it is always the finished tree we already own.
- New flags or marks of a power. Use only the approved signs.
- Slave pens, chains for show or an auction block. That trade is over here. What is left of it is hidden.
- A sign, a note or an open display that shows what Llaros Seloth's house is for. From the street it is a quiet house with two lanterns.
- Anything Nordic.
- Loose things a visitor could pick up, modelled into a room. They are put in later from the game's own things.

## Estimates you may overwrite

- The number of people. Earlier papers say 70 for Thorn and 10 for the fort. Build for the people and trades listed here and we will take the count from what you build.
- The size of the city. Earlier papers give a radius of 440 metres. The approved plan decides it.
- Earlier papers describe Fort Thornmoth as two towers with an arch across the road. The approved plan puts it on its own hill to the west. The plan is right and our papers change.
- Which private house belongs to which unnamed household. The share between peoples is firm. The choice of house is yours.
