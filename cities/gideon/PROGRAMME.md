# Gideon: what its buildings, rooms and streets are for

This page says who lives here, how the place is run and what its people and stories need of its buildings, rooms and streets. `programme.json` beside it holds the same facts for tools. Put the need's id in the `serves` list of each building, room and outdoor space that meets it.

**Firm** means a story, a service, the law or the lore depends on it. **Soft** means an estimate: what you build decides it and our papers follow. Where a size is given it is a guide, and room for the use is what matters. The approved pictures and plan stay in charge of how everything looks.

The state of each need was read from your branches at claude/peaceful-feynman-lbjgmr `94ea501`.

## Do these first


## Who lives here

- Gideon is the one city of Black Marsh that still keeps written law: a walled Imperial town of brick and ochre plaster on a harbour. It is the easiest city in the province for a foreigner.
- 55 people live in it: 34 Argonians, 13 Imperials, three Khajiit, two Redguards, a Bosmer, an Altmer and a Breton. Most of the Argonians here are Lukiul, families who took up Cyrodilic habits generations ago.
- What a room holds follows the building first, then the person. In the Imperial houses everyone, Argonians too, lives with Cyrodilic town furniture: beds on legs, tables and chairs, cupboards, pewter and glazed ware. Where someone comes from shows in a few of their own things: a hanging, a carved piece, a mat by the bed, a pot.
- The nine reed lodges across the water are the other Gideon. The people there are Saxhleel of the marsh and own Argonian things: mats, baskets, low tables, clay and reed. Hardly any town furniture reaches them: a bought pot, a lamp.
- The town is busy, civil and warm. It smells of bread, spice, tar and the harbour. Houses are lived in: work half done on the table, washing, the week's food, a mended chair.
- The Khajiit, the Altmer, the Breton, the Bosmer and the Redguards each rent a room somebody else built, and brought what they could carry.

## Who rules, and the law

- A civic council rules, with a Speaker. It sits in public in the Governor's Mansion. There is no governor any more.
- A judge hears cases in open court at the courthouse, and clerks keep every deed in the Hall of Records.
- The watch is a captain and twenty-one guards, two of them the warders of the custody house, which is the city's jail. A person who breaks the law goes to a cell there.
- The Topal Bay Company, a merchant house, has its hall on the harbour. It is rich and does not rule.
- The Ruction Ring is a fighting den under the arena. The council knows about it and looks away.

## What each part of the place must have

### Who rules

**The Hall of Records: every deed and ruling the city keeps** · `room-archive` · firm · partly met

Where: Archive.

- the intake counter where a paper is handed in
- two copyists' desks with ink, quills and light
- shelves full of rolls, folios and books, sorted
- the dry stacks reached by their aisle

To do, the interior session: The shell is built. The room is empty.

**The Governor's Mansion, where the city council sits in public** · `room-councilseat` · firm · partly met

Where: CouncilSeat.

- the petition hall: the Speaker's chair, seats for four councillors and a clerk's desk facing open floor
- standing room and benches for the public
- the merchant councillor's spot, where he teaches Speech, with a clear spot before him
- desks with papers in the minute room, at the dispatch desk and in the copy room
- a receiving room with good seats
- the stairs, galleries and all the marked spots stay clear
- nobody sleeps here
- the richest room in the city, and still a place of work

To do, the interior session: The shell is built. The room is empty.

### The law

**The courthouse: the judge hears cases in open court** · `room-hearinghall` · firm · partly met

Where: HearingHall.

- the judge's seat facing the hall
- spots for a witness and for an escorted prisoner, both clear
- benches for the public
- a clerk's desk and the case files
- the judge's chambers upstairs: a desk, a good seat and books
- later in the story the player hands a letter to the judge here: keep a clear spot before her seat

To do, the interior session: The shell is built. The room is empty.

**The custody house: two cells, the warders and the city's jail** · `room-custody` · firm · partly met

Where: Custody.

- one bed or bedroll in each cell, and nothing in a cell a prisoner could use
- one locked chest for a prisoner's own things and one for stolen goods, in the evidence cage, reached by its gate
- the warders' desk and seat facing the way in
- the two warders' bunks upstairs, a table, two seats and a chest
- the release spot and the sentence spot stay clear
- weapons on a rack out of a prisoner's reach

To do, the interior session: The shell is built. The room is empty.

### What the story needs

**The Ruction Ring: the fighting floor under the arena, and the fixer's counter** · `room-ructionhall` · firm · partly met

Where: RuctionHall.

- the fighting floor stays bare: nothing stands on it
- places where at least eight people stand or sit to watch, round the ring
- both fighters' waiting spots and the yield spot stay free
- the fixer behind his screened counter, with a customer's spot, and his locked goods behind him, stolen cargo from the quay among them
- bandages, water, a slop bucket and a betting table: rough, dark and used

To do, the interior session: The shell is built. The room is empty.

**The Topal Bay Company's house: the hall where the player signs on, the mage's counter and the strongroom** · `room-homecompany` · firm · partly met

Where: HomeCompany.

- a desk where the factor signs the player on, with a seat and a clear spot before it
- the Master's own room upstairs with a good bed, a desk and a chest: in one ending this bed becomes the player's
- the mage's counter with a buyer's spot, spell books behind her
- the strongroom stays locked, with a large chest for the Company's gold and letters
- the guard's spot at the strongroom door
- a long table where the Company meets

To do, the interior session: The shell is built. The room is empty.

**The vesting room, where the temple hides people it is helping to escape** · `room-vesting` · firm · partly met

Where: Vesting.

- temple linen and vestments in store
- bedding for two and some food, kept so that they pass for temple stores
- a clear spot where two people stand and talk to the player

To do, the interior session: The shell is built. The room is empty.

**The relic dealer's stall with the glass Eye** · `relic-stall` · firm · met by what you have built

Where: exterior.

- a counter the Eye lies on
- a standing spot for the dealer and one for the player

**The guard captain and guards at the gate, the Company's guards on Blackwood Way, and the quay stall and guard posts the Brethren take over** · `gate-and-quay-people` · firm · met by what you have built

Where: exterior.

- a post for each guard with a walk round it
- a stall on the quay a new seller can take

### Services a visitor uses

**The town smith: forge, grindstone and armour bench** · `room-smithyshop` · firm · partly met

Where: SmithyShop.

- the forge, the grindstone and the armour bench each usable by a visitor
- the smith at the sales rail, a customer before it
- iron, coal and finished arms in view
- a locked chest of stock
- nobody sleeps here

To do, the interior session: The shell is built. The room is empty.

**The herbalist and her alchemy bench** · `room-homeherbalist` · firm · partly met

Where: HomeHerbalist.

- the seller's counter with a customer's spot before it
- an alchemy set a visitor reaches without passing the counter
- herbs drying overhead and jars on the shelves
- her bed, table, seat and her own chest, apart from the shop

To do, the interior session: The shell is built. The room is empty.

**The inn: a counter, food, a rented bed and the warm mud pools** · `room-bathinn` · firm · partly met

Where: BathInn.

- the keeper behind her counter, a clear spot for a customer before it
- the cooking pot at the hearth, usable by a visitor
- tables and seats for at least six who eat here
- one rented bed a visitor sleeps in, with a chest at its foot
- the keeper's own bed and her main chest, out of the guests' way
- the pools stay open to walk into and get out of
- a spot for a musician

To do, the interior session: The shell is built. The room is empty.

**The general store: Leyawiin's goods and red-clay pottery** · `room-shopfloor` · firm · partly met

Where: Shopfloor.

- the keeper behind the counter, a customer before it
- the stock seen by whoever buys: tools, torches, cloth, pots, provisions
- one locked store chest behind the counter
- the keeper's bed, table, seat and main chest in the rooms above

To do, the interior session: The shell is built. The room is empty.

### Ways in, out and through

**The hold of the coaster to Soulrest** · `room-coasthold` · firm · partly met

Where: CoastHold.

- Soulrest cargo lashed along the sides, a clear way down the middle
- the ship's own stores: rope, water, sailcloth

To do, the interior session: The shell is built. The room is empty.

**The reed shelter on a visiting twin canoe** · `room-plaitcabin` · firm · partly met

Where: PlaitCabin.

- the family's dry baskets, mats and fishing gear, and nothing heavy: they carry it all
- it belongs to Argonians of the river people, and looks unlike the town

To do, the interior session: The shell is built. The room is empty.

**The stern cabin of the coaster to Soulrest** · `room-rivercabin` · firm · partly met

Where: RiverCabin.

- a chart table with a seat, the captain's strongbox, a berth
- everything stowed so that it would not slide
- no way out blocked: a passenger may be here

To do, the interior session: The shell is built. The room is empty.

**The hold of the salt lighter bound upriver** · `room-salthold` · firm · partly met

Where: SaltHold.

- salt in sacks and barrels and iron in bars, stowed low and even
- a clear way down the middle

To do, the interior session: The shell is built. The room is empty.

**The rootworm stop, the boatman at the quay and the carters at the Coach Gate** · `travel-stops` · firm · met by what you have built

Where: exterior.

- a caller at each stop, found at any hour
- a safe spot where a passenger arrives

### Trade and work

**The arcade eating house, with its keeper's bed above** · `room-home28` · firm · partly met

Where: Home28.

- shared tables with seats for eight
- the pot and the keeper's work table by the hearth
- bowls, cups, bread and barrels to hand
- a shelf that waits for the wine that never came: empty and dusted
- her bed, chest and seat above

To do, the interior session: The shell is built. The room is empty.

**The Castle Bank's counting house, with its master's rooms above** · `room-home25` · firm · partly met

Where: Home25.

- a counter or desk where a caller stands, three clerks' desks with ledgers
- a strongbox, locked, behind the counter
- her own good rooms above: a bed, a table, two seats and a chest

To do, the interior session: The shell is built. The room is empty.

**The fish cutting room** · `room-home39` · firm · partly met

Where: Home39.

- a cutting table with a clear spot at it, tubs, baskets and knives
- fish hung and laid out
- nobody sleeps here; it is wet, smelly and scrubbed

To do, the interior session: The shell is built. The room is empty.

**The water district's shared cookhouse** · `room-lodge5` · firm · partly met

Where: Lodge5.

- the pot over the fire, seats on the floor round it for six
- fish, roots and herbs hung and in baskets
- bowls stacked for everyone
- nobody sleeps here

To do, the interior session: The shell is built. The room is empty.

**The eel seller's stall in the Castle Gate court** · `castle-gate-eels` · firm · met by what you have built

Where: exterior.

- a standing spot for the seller and one for a customer

**The herb dryer's stall in the Castle Gate court** · `castle-gate-herbs` · firm · met by what you have built

Where: exterior.

- a standing spot for the seller and one for a customer

### Faith

**The temple of Dibella: altar, blessing, spells, training and music** · `room-dibellaseum` · firm · partly met

Where: Dibellaseum.

- the altar clear to walk up to and kneel at
- the priestess's spot by the tome case, where she sells spells and teaches
- benches for people who listen, and the singer's spot
- many candles, flowers and offerings, always lit
- the choir stair stays clear

To do, the interior session: The shell is built. The room is empty.

### Homes and beds

**Letter Writer's House: Ovinius Calo, relic dealer at the south arena yard's stall** · `room-home16` · soft · partly met

Where: Home16.

- a bed for Ovinius Calo
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: scribe seat, writing idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Nerva House: Cassius Nerva, spice broker and merchant councillor** · `room-home18` · soft · partly met

Where: Home18.

- a bed for Cassius Nerva
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: buyer seat, sample container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Tsaxi House: Heem-Tolu, keeper of the rootworm stop** · `room-home20` · soft · partly met

Where: Home20.

- a bed for Heem-Tolu
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: cupboard container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Arcade Bakery: Pullus Deeh, arcade baker** · `room-home21` · soft · partly met

Where: Home21.

- a bed for Pullus Deeh
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: baking station, prep idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Spice Mill: Vibius Tsaxi, seed sorter of the garden ward** · `room-home26` · soft · partly met

Where: Home26.

- a bed for Vibius Tsaxi
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: grinding station, grain container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Pilgrim Mender's: Faustina Ree, mender of pilgrims' and fighters' gear** · `room-home29` · soft · partly met

Where: Home29.

- a bed for Faustina Ree
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: personal chest. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Lamp Repairer's House: Gaxeel Ironhand, the town smith by the arena, the Company's smith** · `room-home30` · soft · partly met

Where: Home30.

- a bed for Gaxeel Ironhand
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: oil container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Pilgrims' Wash Room: Drusus Faleria, a fixer of the Ruction Ring** · `room-home40` · soft · partly met

Where: Home40.

- a bed for Drusus Faleria
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: linen container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Fighters' Lodging: Khajiit-Who-Strikes, the Ruction Ring's novice fighter** · `room-home41` · soft · partly met

Where: Home41.

- a bed for Khajiit-Who-Strikes
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: wraps chest. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Carter's House: Ma'zahra, carter at the Coach Gate** · `room-home14` · soft · partly met

Where: Home14.

- a bed for Ma'zahra
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: harness idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Courier's House: Faendir, road courier** · `room-home23` · soft · partly met

Where: Home23.

- a bed for Faendir
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: dispatch container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Watch Lodging: Captain Severus Arrius, captain of the Gideon watch; leads the watch** · `room-home32` · soft · partly met

Where: Home32.

- a bed for Captain Severus Arrius
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: armour container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Packer's House: Hortensia Vel, judge of the civic court** · `room-home33` · soft · partly met

Where: Home33.

- a bed for Hortensia Vel
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: cargo container, packing marker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Cobbler's House: Uta-Meeh, cobbler of the east wall** · `room-home37` · soft · partly met

Where: Home37.

- a bed for Uta-Meeh
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stool, leatherworking idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Factor's House: Nuxal-Tei, factor of the Topal Bay Company and Varro Hixeet, harbour officer of the port customs** · `room-homecastlebankfactors` · soft · partly met

Where: HomeCastleBankFactors.

- a bed for Nuxal-Tei and one for Varro Hixeet
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: customs chest, ledger idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Tally House: Wets-the-Ink, tally clerk of the Castle Bank and Yusra at-Hadri, tally clerk of the Castle Bank** · `room-homecastlebanktallyhouse` · soft · partly met

Where: HomeCastleBankTallyHouse.

- a bed for Wets-the-Ink and one for Yusra at-Hadri
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: tally chest, writing idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Toll House: Teeka-Vel, toll clerk of the Coach Gate and Marcia Tullus, toll clerk of the Castle Gate** · `room-homecastlegatetollhouse` · soft · partly met

Where: HomeCastleGateTollHouse.

- a bed for Teeka-Vel and one for Marcia Tullus
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: tally chest, writing idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Herb Sorters' House: Oleen-Ta, herb sorter** · `room-home17` · soft · partly met

Where: Home17.

- a bed for Oleen-Ta
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: storage chest. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Book Stitcher's Room: Ri'shana, seller of Onkobra pottery** · `room-home22` · soft · partly met

Where: Home22.

- a bed for Ri'shana
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stitching marker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Copyist's House: Lucan Severinus, copyist and scholar of old inscriptions** · `room-home31` · soft · partly met

Where: Home31.

- a bed for Lucan Severinus
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: writing seats, scribe markers. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Basket Weavers' House: Neeta Kur, herb-basket weaver** · `room-home34` · soft · partly met

Where: Home34.

- a bed for Neeta Kur
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stool, weaving marker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Net Knotter's House: Hamid al-Tarik, the Company's sworn guard** · `room-home35` · soft · partly met

Where: Home35.

- a bed for Hamid al-Tarik
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: twine container, repair marker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Ink Maker's House: Aurelia Hul-Keeth, Speaker of the civic council** · `room-home36` · soft · partly met

Where: Home36.

- a bed for Aurelia Hul-Keeth
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: reader seat, study marker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Dye House: Dyes-Her-Hands, cloth dyer** · `room-homedyer` · soft · partly met

Where: HomeDyer.

- a bed for Dyes-Her-Hands
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stirring idle, ingredient container, kettle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Eel Seller's House: Okeel-Wan, eel fisher and Neetra-Ussa, eel seller from Giovesse** · `room-homeuppergateeelseller` · soft · partly met

Where: HomeUpperGateEelSeller.

- a bed for Okeel-Wan and one for Neetra-Ussa
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: family chest, work idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Herb Dryer's House: Hul-Xeeth, herb dryer and Tsalla-Mei, herb dryer** · `room-homeuppergateherbdryer` · soft · partly met

Where: HomeUpperGateHerbDryer.

- a bed for Hul-Xeeth and one for Tsalla-Mei
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: family chest, work idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Weaver's House: Gemma Ruso, linen weaver** · `room-homeweaver` · soft · partly met

Where: HomeWeaver.

- a bed for Gemma Ruso
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: weaving idle, stool, loom. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Chandler's House: Dips-the-Wick, chandler to the temple** · `room-home15` · soft · partly met

Where: Home15.

- a bed for Dips-the-Wick
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: candle dipping idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Quayside Laundry: Ysolde Marrec, the temple's bard and singer** · `room-home19` · soft · partly met

Where: Home19.

- a bed for Ysolde Marrec
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stool, needlework idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Fish Smokehouse: Smokes-the-Eel, fish smoker** · `room-home24` · soft · partly met

Where: Home24.

- a bed for Smokes-the-Eel
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: seat. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Rope Splicer's House: Earanwe, the Company's mage** · `room-home27` · soft · partly met

Where: Home27.

- a bed for Earanwe
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stool, splicing idle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Eel Dealer's House: Tavius Sharp-Tooth, quay eel dealer** · `room-home38` · soft · partly met

Where: Home38.

- a bed for Tavius Sharp-Tooth
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: food container. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**The priestess's own cell** · `room-retreat` · firm · partly met

Where: Retreat.

- a narrow bed, a prayer bench, her books and her chest, and very little else

To do, the interior session: The shell is built. The room is empty.

**Jeela-Ruus's Lodge: Jeela-Ruus, landing guide and Paxa, the landing guide's child** · `room-lodge1` · soft · partly met

Where: Lodge1.

- a bed for Jeela-Ruus and one for Paxa
- a table with a seat for each of them and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: routeMarker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Hixal's Lodge: Hixal, net-needle maker** · `room-lodge2` · soft · partly met

Where: Lodge2.

- a bed for Hixal
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: needleWork. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Weesha-Tel's Lodge: Weesha-Tel, canoe-cloth mender** · `room-lodge3` · soft · partly met

Where: Lodge3.

- a bed for Weesha-Tel
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: stitchIdle. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Seeks-Kesh's Lodge: Seeks-Kesh, channel pilot and the Soulrest coaster's pilot** · `room-lodge4` · soft · partly met

Where: Lodge4.

- a bed for Seeks-Kesh
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: seat, watchMarker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one

To do, the interior session: The shell is built. The room is empty.

**Tsux-Nei's Lodge: Tsux-Nei, fibre dresser** · `room-lodge6` · soft · partly met

Where: Lodge6.

- a bed for Tsux-Nei
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: splicingIdle, cordageContainer. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Ree-Sheeh's Lodge: Ree-Sheeh, herb-boat keeper** · `room-lodge7` · soft · partly met

Where: Lodge7.

- a bed for Ree-Sheeh
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: ingredientContainer. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Moon-Shell's Lodge: Moon-Shell, paddle maker** · `room-lodge8` · soft · partly met

Where: Lodge8.

- a bed for Moon-Shell
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: shavingIdle, stool. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

**Uxith-Tal's Lodge: Uxith-Tal, tide watcher** · `room-lodge9` · soft · partly met

Where: Lodge9.

- a bed for Uxith-Tal
- a table with a seat for its owner and one for a visitor
- one main chest
- somewhere to cook, or plain signs of eating elsewhere
- built with spots for: watchMarker. Keep that use where it fits whoever lives here now. Where the trade has changed, a few things are left of the old one
- the trade's work in view: a visitor sees what is made here and how

To do, the interior session: The shell is built. The room is empty.

## What each room gives the player

Every door earns its opening. The room is furnished for the use in this table, with the thing it gives in its place: a shop's counter and goods, a locked chest, the book on its shelf, the spare bed. A room with an owner is furnished to look as if that owner furnished it, by the looks below the table.

| Room | What it is | Whose | What it gives the player |
|---|---|---|---|
| `Archive` | shop | The Gideon civic council | books and copied potion recipes, bought or sold, from Lucan Severinus; a skill book, Illusion: one book on the stacks; the old registers say where Dorianth stands |
| `BathInn` | inn |  | food, wine and ale from Junia Seeleesh; a bed for the night; a pot to cook at; her locked takings, in the chest in her room |
| `CoastHold` | ship |  | a locked crate somebody paid extra to hide, among Soulrest cargo a thief can take |
| `CouncilSeat` | hall | The Gideon civic council | Cassius Nerva teaches Speech up to Expert; the Speaker tells of the dead knights at Eurydike, the hall where the main story later leads; the Speaker's locked letters |
| `Custody` | watch | The Gideon civic council | the jail: a sentence served, or broken out of; stolen goods and a prisoner's own things, both locked |
| `Dibellaseum` | temple | The temples of the Nine | a blessing at Dibella's altar, which also cures disease; spell books of Restoration and Illusion from Calvia Ennodius; Calvia Ennodius teaches Restoration up to Journeyman |
| `HearingHall` | hall | The Gideon civic council | sealed orders in the judge's locked strongbox; the judge tells anyone who asks that the court wants the smuggler who sits in Fort Silvermoth brought before it |
| `Home14` | store |  | Ma'zahra's road map marks Nine Reeds Waystation, where bandits have a chest in the upper room |
| `Home15` | shop |  | torches, lanterns, honeycomb and offerings from Dips-the-Wick |
| `Home16` | shop |  | old arms, jewellery and burial masks, bought and sold by Ovinius Calo; a locked case, and a locked chest of maps and money; his maps mark the slip at Pelaxis and the shrine at Calyphe, where the diggers find carved stone |
| `Home17` | shop |  | alchemy ingredients by the basket from Oleen-Ta; a locked chest of seed, its key on the nail above |
| `Home18` | shop |  | spice, wine, silver and jewellery from Cassius Nerva; Cassius Nerva teaches Speech here too, up to Expert; the bribes he turned down, in a locked chest |
| `Home19` | home |  | a skill book, Speech: beside her stool |
| `Home20` | lodging |  | a bed for anyone waiting for the rootworm; the deed to the Hist garden, in a locked cupboard |
| `Home21` | shop |  | bread, flat bread and flour over the counter from Pullus Deeh |
| `Home22` | store |  | moon sugar, hackle-lo leaf, theilul and Khajiiti goods from Ri'shana; her takings, in a locked chest |
| `Home23` | home |  | a dead courier's last letter tells where his strongbox stands, at the Half-Tower |
| `Home24` | workshop |  | smoked eel and river fish from Smokes-the-Eel, where he smokes them |
| `Home25` | office |  | the bank's locked strongbox, the hardest lock in the city; the open ledger shows who in Gideon owes most and where the coin is stored |
| `Home26` | workshop |  | salt, flour, spice, greens and seed from Vibius Tsaxi |
| `Home27` | hall |  | Earanwe teaches Destruction up to Journeyman, on her practice floor in the evening; her warded chest, locked; a skill book, Conjuration: on the shelf her pupils use |
| `Home28` | shop |  | hot food and drink at the shared tables, from Sabina Hissel; her share of the takings, in a locked chest |
| `Home29` | shop |  | patched boots, robes, hats and light armour, cheap, from Faustina Ree |
| `Home30` | home |  | a skill book, Smithing: with his tools |
| `Home31` | home |  | his plan of Dorianth marks the family's strongroom, where the chest is |
| `Home32` | office | The Gideon civic council | his map and the day's report lead to the smugglers at Gideon South Watch |
| `Home33` | home |  | the judge's private letters, in a locked drawer |
| `Home34` | lodging |  | a pilgrim's bed to let, cheaper than the baths, from Neeta Kur; swamp herbs by the basket from Neeta Kur |
| `Home35` | hall |  | Hamid al-Tarik teaches One-Handed up to Journeyman, at the straw post in the net loft in the evening; his pay and a spare key to the Company's strongroom, locked |
| `Home36` | home |  | the Speaker's family things, in a locked cabinet |
| `Home37` | shop |  | boots, gloves and leather from Uta-Meeh, who also buys hides |
| `Home38` | store |  | salt fish and eel by the barrel from Tavius Sharp-Tooth; the toll receipts and the money with them, locked |
| `Home39` | workshop |  | raw fish, roe and scales from Okeel-Wan, to cook or to brew |
| `Home40` | hideout | The Ruction Ring | the fixer's two locked chests, one of them what he is owed |
| `Home41` | home |  | her stake for the next fight, in a locked chest |
| `HomeCastleBankFactors` | home | The Topal Bay Company | customs seals and what was taken at the quay, locked |
| `HomeCastleBankTallyHouse` | home |  | the bank's tallies of who owes what, in a locked chest with coin |
| `HomeCastleGateTollHouse` | office | The Gideon civic council | the toll money, locked |
| `HomeCompany` | office | The Topal Bay Company | spell books of Destruction and Conjuration from Earanwe; the Company's locked strongroom |
| `HomeDyer` | shop |  | dyed tunics, robes and fine clothes from Dyes-Her-Hands |
| `HomeHerbalist` | shop |  | herbs and potions from Meeh-Sei; a bench to make potions at |
| `HomeUpperGateEelSeller` | home |  | a letter from her family at Giovesse tells of the gaoler's chest under the old castle |
| `HomeUpperGateHerbDryer` | shop |  | dried herbs for potions, sold off the drying beams |
| `HomeWeaver` | workshop |  | plain linen clothes from Gemma Ruso, who buys linen and cloth from anyone; her fine linen, in a locked chest |
| `Lodge1` | home |  | pearls and old coins the boy has dived up, in the basket of floats |
| `Lodge2` | workshop |  | bone-headed arrows from Hixal |
| `Lodge3` | workshop |  | hats, wraps, shoes and clothes of canoe cloth from Weesha-Tel |
| `Lodge4` | home |  | his channel chart shows where the bay's wrecks lie; the ferry money, in a locked chest |
| `Lodge5` | hall |  | the shared pot, which anyone may cook at; roots, fish and herbs free to whoever eats there |
| `Lodge6` | workshop |  | finished cord and the roper's money, in a locked chest |
| `Lodge7` | hall |  | Ree-Sheeh teaches Alchemy up to Journeyman; remedies and river herbs from Ree-Sheeh; a skill book, Alchemy: on her rack |
| `Lodge8` | workshop |  | bows and staves from Moon-Shell; his drawings show the slip at Pelaxis |
| `Lodge9` | workshop |  | her teacher's ledgers of every ship lost in the bay, in a locked chest; the tide ledger says which boats lie loaded in the harbour tonight |
| `PlaitCabin` | ship |  | river pearls and shells for trade, in a lidded basket |
| `Retreat` | home | The temples of the Nine | a skill book, Restoration: among her eleven; her letters, in a locked chest |
| `RiverCabin` | ship |  | the captain's locked strongbox; the captain's charts mark wrecks in the bay |
| `RuctionHall` | hall | The Ruction Ring | Drusus Faleria buys stolen goods and sells what others will not; his locked goods behind the screened counter |
| `SaltHold` | ship |  | iron bars by the ladder, light enough to steal |
| `Shopfloor` | shop |  | lockpicks, torches, tools and potions from Titus Faenius; his locked takings |
| `SmithyShop` | shop |  | weapons, armour and ingots from Gaxeel Ironhand; a forge and anvil to work at; a grindstone to sharpen a weapon on; a bench to improve armour at |
| `Vesting` | store | The temples of the Nine | the temple's locked offering chest |
| `Gaol` | ruin |  | the gaoler's chest in Tavia's old cell |
| `Outshut1` | lodging |  | a squatter's bedroll nobody minds a stranger using |
| `Outshut2` | home |  | Neetra-Lai says how to open the hatch at Gideon South Watch |
| `Outshut3` | home |  | yams from her hut beds |
| `WatchCellar` | hideout | The smuggling rings of Thorn and Gideon South Watch (inner) | the smugglers' strongroom chest |

### The Gideon civic council

`gideon-council`

**Shows.** The Imperial order kept up without an Empire: a speaker's chair, records on every wall, a court that writes things down.

**Hides.** Its debts, and the council letters about the Company.

**Colours and materials.** Red brick, cream plaster, oak, council red.

**Light.** Tall windows, chandeliers, a candelabrum at each seat. **Sound.** A gavel, pages, echo.

**Mark.** The kit's own signs and flags, left as the owner placed them; no banner of ours is made for the council.

**The private or secret room.** The locked letters and sealed orders are in the seat, not in a hidden room.

**For the player.** Speech teaching, the archive's books, the law, the strongbox.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| record shelves and rolls | any room | `PIANOScrollPile`, `01scrolls`, `PaperRoll`, `Book0ArgonianAccountBook1`, `Book0ArgonianAccountBook3` |
| Imperial chandeliers and candelabra | any room | `ImpChandellierCandle01`, `ImpChandellierCandle02`, `ImpCandelabraCandle01`, `ImpCandelabraCandle02` |
| the speaker's lectern | any room | `NobleLectern01` |
| noble desks and chairs | any room | `NobleDesk01`, `NobleDesk02`, `NobleChair01`, `NobleChair02Front`, `NobleChair02L` |
| the city register, open | any room | `TGDummyLedger`, `TGTQ03Ledger` |
| the watch's racked arms | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |

Sources: story/lore/gideon.md:10, 68-70, 106; newworld/sources/programmes/gideon.json; story/lore/extrapolation/argonia-4e201-state.md (Gideon).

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

### The Ruction Ring

`ruction-ring`

**Shows.** Nothing above ground but a door the council looks away from.

**Hides.** The fights, the bets and whose stolen cargo pays for them.

**Colours and materials.** Sand, sweat-dark timber, brass coin.

**Light.** A ring of light on the floor and dark benches round it. **Sound.** A crowd, then nothing.

**Mark.** None; it is told by word of mouth.

**The private or secret room.** The whole hall is the secret room, and the fixer's screened counter is the secret inside it.

**For the player.** Bets and bouts, a fence, the fixer's two chests.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| weapon racks for the fighters | any room | `WeaponRackMid`, `01weaponrack2` |
| coin purses and the betting book | any room | `CoinPurseSmall`, `CoinPurseMedium`, `CoinPurseLarge`, `TGDummyLedger`, `TGRFOBusinessLedger` |
| a champion's skull or trophy | any room | `00GV_TrollSkullStatic`, `BoneTrollSkull01` |
| the fixer's strongbox | any room | `SG1ArenaStrongBox`, `patStrongBox`, `SafewithLock` |

Sources: newworld/sources/programmes/gideon.json:21, 326; story/design/quests/lines/merchants.md.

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

### The Topal Bay Company

`topal-bay-company`

**Shows.** A rich Cyrodilic merchant house that wants to be taken for older than it is: a sign-on hall, polished desks, a sea chart on the wall, samples of cargo.

**Hides.** The letter that proves its founder sold the Brethren to the Archwardens.

**Colours and materials.** Blue-grey, pale oak, brass, good silver.

**Light.** Daylight from the harbour, candelabra at dusk. **Sound.** Gulls, a clerk calling weights.

**Mark.** The cog on three waves at its own house, ships and warehouses; never in a town it does not own.

**The private or secret room.** The strongroom is the private side: the gold, the letters, the founder's things.

**For the player.** Joining and pay, a mage's counter, the Company's recipes at its forge, the strongroom for a thief.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| shipping charts | any room | `TGLT04EastEmpireShippingRoutes`, `MapofCyrodiil`, `MapofTamriel` |
| Imperial desks and chairs of the good kind | any room | `NobleDesk01`, `NobleDesk02`, `NobleChair01`, `NobleChair02Front`, `NobleChair02L` |
| the strongbox and safe | any room | `SafewithLock`, `DLC2RRF05Strongbox`, `DLC2TreasStrongBox` |
| candelabra and silver | any room | `ImpCandelabraCandle01`, `ImpCandelabraCandle02`, `SilverCandleStick01` |
| the cargo ledger | any room | `TGDummyLedger`, `TGRFOBusinessLedger` |
| banner | any room | `ArgoniaBannerTopalBayCompany` |

Sources: story/design/quests/lines/merchants.md sections 1 and 2; newworld/sources/programmes/gideon.json (HomeCompany).

## The people who need a bed and a place to work

| Who | What they do | People | Sleeps in | Works at | Their day | Firm | State |
|---|---|---|---|---|---|---|---|
| Aurelia Hul-Keeth (`aurelia-hul-keeth`) | Speaker of the civic council | Argonian, a woman | Home36 | CouncilSeat | sleep 23 to 6; eat 6 to 8; wander 18 to 23 | firm | met by what you have built |
| Calvia Ennodius (`calvia-ennodius`) | priestess of Dibella | Imperial, a woman | Retreat | Dibellaseum | work 8 to 14; eat 14 to 15; work 15 to 20 | firm | met by what you have built |
| Captain Severus Arrius (`captain-severus-arrius`) | captain of the Gideon watch; leads the watch | Imperial, a man | Home32 | outdoors | sleep 23 to 7; eat 7 to 8; wander 20 to 23 | firm | met by what you have built |
| Cassius Nerva (`cassius-nerva`) | spice broker and merchant councillor | Imperial, a man | Home18 | CouncilSeat | sleep 21 to 6; eat 6 to 8; wander 20 to 21 | firm | met by what you have built |
| Dips-the-Wick (`dips-the-wick`) | chandler to the temple | Argonian, a man | Home15 | outdoors | sleep 0 to 6; eat 6 to 7; wander 17 to 0 | firm | met by what you have built |
| Drusus Faleria (`drusus-faleria`) | a fixer of the Ruction Ring | Imperial, a man | Home40 | RuctionHall | work 14 to 20; eat 20 to 21; work 21 to 2 | firm | met by what you have built |
| Dyes-Her-Hands (`dyes-her-hands`) | cloth dyer | Argonian, a woman | HomeDyer | HomeDyer | sleep 21 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 21 | firm | met by what you have built |
| Earanwe (`earanwe`) | the Company's mage | Altmer, a woman | Home27 | HomeCompany | sleep 22 to 6; eat 6 to 8; wander 20 to 22 | firm | met by what you have built |
| Faendir (`faendir`) | road courier | Bosmer, a man | Home23 | outdoors | sleep 0 to 7; eat 7 to 8; wander 18 to 0 | firm | met by what you have built |
| Faustina Ree (`faustina-ree`) | mender of pilgrims' and fighters' gear | Argonian, a woman | Home29 | outdoors | sleep 0 to 7; eat 7 to 8; wander 18 to 0 | firm | met by what you have built |
| Flavia Castellan (`flavia-castellan`) | master of the Castle Bank counting house | Imperial, a woman | Home25 | Home25 | sleep 22 to 6; eat 6 to 8; work 8 to 13; eat 13 to 14; work 14 to 18; wander 18 to 22 | firm | met by what you have built |
| Gaius Torquis (`gaius-torquis`) | warder of the Gideon watch at the custody house; keeps the cells by day | Imperial, a man | Custody | Custody | sleep 21 to 5; eat 5 to 6; work 6 to 12; eat 12 to 13; work 13 to 18; wander 18 to 21 | firm | met by what you have built |
| Gaxeel Ironhand (`gaxeel-ironhand`) | the town smith by the arena, the Company's smith | Argonian, a man | Home30 | SmithyShop | work 8 to 14; eat 14 to 15; work 15 to 20 | firm | met by what you have built |
| Gemma Ruso (`gemma-ruso`) | linen weaver | Imperial, a woman | HomeWeaver | HomeWeaver | sleep 22 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 22 | firm | met by what you have built |
| Hamid al-Tarik (`hamid-al-tarik`) | the Company's sworn guard | Redguard, a man | Home35 | HomeCompany | work 8 to 14; eat 14 to 15; work 15 to 20 | firm | met by what you have built |
| Heem-Tolu (`heem-tolu`) | keeper of the rootworm stop | Argonian, a woman | Home20 | outdoors | sleep 0 to 7; eat 7 to 8; wander 20 to 0 | firm | met by what you have built |
| Hixal (`hixal`) | net-needle maker | Argonian, a man | Lodge2 | Lodge2 | sleep 21 to 6; eat 6 to 8; work 8 to 13; eat 13 to 14; work 14 to 18; wander 18 to 21 | firm | met by what you have built |
| Hortensia Vel (`hortensia-vel`) | judge of the civic court | Imperial, a woman | Home33 | HearingHall | sleep 23 to 6; eat 6 to 8; wander 18 to 23 | firm | met by what you have built |
| Hul-Xeeth (`hul-xeeth`) | herb dryer | Argonian, a man | HomeUpperGateHerbDryer | HomeUpperGateHerbDryer | sleep 22 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; wander 17 to 22 | firm | met by what you have built |
| Jeela-Ruus (`jeela-ruus`) | landing guide | Argonian, a woman | Lodge1 | outdoors | sleep 0 to 7; eat 7 to 8; wander 18 to 0 | firm | met by what you have built |
| Junia Seeleesh (`junia-seeleesh`) | keeper of the Blackwood Baths | Argonian, a woman | BathInn | BathInn | work 0 to 0 | firm | met by what you have built |
| Khajiit-Who-Strikes (`khajiit-who-strikes`) | the Ruction Ring's novice fighter | Khajiit, a woman | Home41 | outdoors | sleep 3 to 11; eat 11 to 12; wander 22 to 3 | firm | met by what you have built |
| Lucan Severinus (`lucan-severinus`) | copyist and scholar of old inscriptions | Imperial, a man | Home31 | Archive | sleep 23 to 8; eat 8 to 9; wander 17 to 23 | firm | met by what you have built |
| Ma'zahra (`ma-zahra`) | carter at the Coach Gate | Khajiit, a woman | Home14 | outdoors | sleep 22 to 6; eat 6 to 8; wander 20 to 22 | firm | met by what you have built |
| Marcia Tullus (`marcia-tullus`) | toll clerk of the Castle Gate | Imperial, a woman | HomeCastleGateTollHouse | outdoors | sleep 0 to 6; eat 6 to 7; wander 17 to 0 | firm | met by what you have built |
| Meeh-Sei (`meeh-sei`) | herbalist of Marsh Physic | Argonian, a woman | HomeHerbalist | HomeHerbalist | sleep 21 to 6; eat 6 to 8; work 8 to 14; eat 14 to 15; work 15 to 20; wander 20 to 21 | firm | met by what you have built |
| Moon-Shell (`moon-shell`) | paddle maker | Argonian, a man | Lodge8 | Lodge8 | sleep 23 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 23 | firm | met by what you have built |
| Neeta Kur (`neeta-kur`) | herb-basket weaver | Argonian, a woman | Home34 | outdoors | sleep 21 to 6; eat 6 to 7; wander 17 to 21 | firm | met by what you have built |
| Neetra-Ussa (`neetra-ussa`) | eel seller from Giovesse | Argonian, a woman | HomeUpperGateEelSeller | outdoors | sleep 0 to 6; eat 6 to 7; wander 17 to 0 | firm | met by what you have built |
| Nuxal-Tei (`nuxal-tei`) | factor of the Topal Bay Company | Argonian, a woman | HomeCastleBankFactors | HomeCompany | work 8 to 13; eat 13 to 14; work 14 to 18 | firm | met by what you have built |
| Okeel-Wan (`okeel-wan`) | eel fisher | Argonian, a man | HomeUpperGateEelSeller | outdoors | work 13 to 17 | firm | met by what you have built |
| Oleen-Ta (`oleen-ta`) | herb sorter | Argonian, a woman | Home17 | outdoors | sleep 0 to 7; eat 7 to 8; wander 18 to 0 | firm | met by what you have built |
| Opilia Cassena (`opilia-cassena`) | Master of the Topal Bay Company | Imperial, a woman | HomeCompany | HomeCompany | sleep 22 to 7; eat 7 to 8; work 8 to 14; eat 14 to 15; work 15 to 20; wander 20 to 22 | firm | met by what you have built |
| Ovinius Calo (`ovinius-calo`) | relic dealer at the south arena yard's stall | Imperial, a man | Home16 | outdoors | sleep 23 to 5; eat 5 to 6; wander 20 to 23 | firm | met by what you have built |
| Paxa (`paxa`) | the landing guide's child | Argonian, a boy | Lodge1 | Lodge1 | sleep 21 to 5; eat 5 to 6; work 6 to 11; eat 11 to 12; work 12 to 16; wander 16 to 21 | firm | met by what you have built |
| Pullus Deeh (`pullus-deeh`) | arcade baker | Argonian, a man | Home21 | outdoors | sleep 21 to 4; eat 4 to 5; work 5 to 8; eat 8 to 9; work 9 to 12; wander 17 to 21 | firm | met by what you have built |
| Ree-Sheeh (`ree-sheeh`) | herb-boat keeper | Argonian, a woman | Lodge7 | Lodge7 | sleep 23 to 5; eat 5 to 6; eat 11 to 12; work 12 to 16; wander 16 to 23 | firm | met by what you have built |
| Ri'shana (`ri-shana`) | seller of Onkobra pottery | Khajiit, a woman | Home22 | outdoors | sleep 0 to 7; eat 7 to 8; wander 18 to 0 | firm | met by what you have built |
| Sabina Hissel (`sabina-hissel`) | keeper of the arcade eating house | Argonian, a woman | Home28 | Home28 | sleep 23 to 7; eat 7 to 10; work 10 to 15; eat 15 to 16; work 16 to 21; wander 21 to 23 | firm | met by what you have built |
| Seeka-Neth (`seeka-neth`) | warder of the Gideon watch at the custody house; keeps the cells by night | Argonian, a woman | Custody | Custody | work 18 to 6; eat 6 to 7; wander 7 to 8; sleep 8 to 16; wander 16 to 18 | firm | met by what you have built |
| Seeks-Kesh (`seeks-kesh`) | channel pilot and the Soulrest coaster's pilot | Argonian, a man | Lodge4 | outdoors | sleep 22 to 7; eat 7 to 8; wander 20 to 22 | firm | met by what you have built |
| Smokes-the-Eel (`smokes-the-eel`) | fish smoker | Argonian, a man | Home24 | outdoors | sleep 21 to 5; eat 5 to 6; wander 16 to 21 | firm | met by what you have built |
| Tavius Sharp-Tooth (`tavius-sharp-tooth`) | quay eel dealer | Argonian, a man | Home38 | outdoors | sleep 22 to 5; eat 5 to 6; wander 16 to 22 | firm | met by what you have built |
| Teeka-Vel (`teeka-vel`) | toll clerk of the Coach Gate | Argonian, a man | HomeCastleGateTollHouse | outdoors | sleep 22 to 6; eat 6 to 7; wander 17 to 22 | firm | met by what you have built |
| Titus Faenius (`titus-faenius`) | keeper of Blackwood Way Provisions | Imperial, a man | Shopfloor | Shopfloor | sleep 22 to 6; eat 6 to 8; work 8 to 14; eat 14 to 15; work 15 to 20; wander 20 to 22 | firm | met by what you have built |
| Tsalla-Mei (`tsalla-mei`) | herb dryer | Argonian, a woman | HomeUpperGateHerbDryer | outdoors | sleep 21 to 6; eat 6 to 7; wander 17 to 21 | firm | met by what you have built |
| Tsux-Nei (`tsux-nei`) | fibre dresser | Argonian, a man | Lodge6 | Lodge6 | sleep 21 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 21 | firm | met by what you have built |
| Uta-Meeh (`uta-meeh`) | cobbler of the east wall | Argonian, a woman | Home37 | Home37 | sleep 0 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 0 | firm | met by what you have built |
| Uxith-Tal (`uxith-tal`) | tide watcher | Argonian, a woman | Lodge9 | Lodge9 | sleep 23 to 5; eat 5 to 6; work 6 to 13; eat 13 to 14; work 14 to 20; wander 20 to 23 | firm | met by what you have built |
| Varro Hixeet (`varro-hixeet`) | harbour officer of the port customs | Argonian, a man | HomeCastleBankFactors | outdoors | sleep 23 to 6; eat 6 to 8; wander 18 to 23 | firm | met by what you have built |
| Vibius Tsaxi (`vibius-tsaxi`) | seed sorter of the garden ward | Argonian, a man | Home26 | outdoors | sleep 0 to 6; eat 6 to 8; wander 18 to 0 | firm | met by what you have built |
| Weesha-Tel (`weesha-tel`) | canoe-cloth mender | Argonian, a woman | Lodge3 | Lodge3 | sleep 23 to 6; eat 6 to 7; work 7 to 12; eat 12 to 13; work 13 to 17; wander 17 to 23 | firm | met by what you have built |
| Wets-the-Ink (`wets-the-ink`) | tally clerk of the Castle Bank | Argonian, a woman | HomeCastleBankTallyHouse | Home25 | sleep 23 to 6; eat 6 to 8; wander 18 to 23 | firm | met by what you have built |
| Ysolde Marrec (`ysolde-marrec`) | the temple's bard and singer | Breton, a woman | Home19 | Dibellaseum | work 10 to 14; eat 14 to 15; work 15 to 18 | firm | met by what you have built |
| Yusra at-Hadri (`yusra-at-hadri`) | tally clerk of the Castle Bank | Redguard, a woman | HomeCastleBankTallyHouse | Home25 | sleep 22 to 6; eat 6 to 8; wander 18 to 22 | firm | met by what you have built |

Where two sleeping places are given, choose one and write it in the data. Everyone else who lives here belongs to an unnamed household. Each bed is one person's.

## A usual day

- **Before dawn**: the baker and the fishers work.
- **Morning, 7 to 12**: shops open at 8; the council, the court and the bank sit.
- **Midday**: a meal at the inn, at the eating house or at home.
- **Afternoon, 1 to 8**: work and the stalls; bouts are practised in the Ring.
- **Evening, 8 to 11**: the inn, the temple's music, the Ring, home.
- **Night**: everyone is in a bed of their own apart from the night warder.

So the place needs, besides beds: somewhere to eat at midday, somewhere to drink at night, somewhere to pray, somewhere to trade, somewhere to wash and somewhere to sit.

## What must not be here

- Anything Nordic: no Nordic carving, dragon heads, longhouse benches, mead hall ware or Skyrim hold banners.
- The banner or mark of any power but the city's own heron and reed and the Company's. Nothing of the Xeech-Leel.
- A made model of the Hist or of a Hist cutting.
- A bed for a person who is not in the table: 55 people, one bed each, the inn's one rented bed and the two cells.
- Beggars' camps, cobwebs, skeletons and ruin dressing in lived rooms.
- The look of Tsonac (stone ledges, dyed Argonian cloth, sunken floors) or of Thorn (Dunmer urns, shrines, red lamps and banners).

## Estimates you may overwrite

- Where in a room each thing stands.
- Which old trade a house was built for: several people live in rooms made for somebody else.
- The names on the doors. If what you furnish says something better, tell us.
