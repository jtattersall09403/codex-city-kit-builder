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
