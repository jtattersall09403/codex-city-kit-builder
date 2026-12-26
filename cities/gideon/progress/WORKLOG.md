At 90 or over: 59 of 62

# Gideon interiors: where each room stands

61 of 62 rooms handed over, 62 without a fault. Furthest behind: Archive, BathInn, CoastHold.

Written by `furnish.py --worklog` from the rooms themselves. Every loose thing is a held one, asked for by a goods row; the furniture is held, or one of the made pieces listed below. A mark here is only ever one from the lead's sitting, where a reader with no brief sees our rooms beside Skyrim's own; at the bar means level with Skyrim's in that sitting. The builder's own mark does not count and is not given.

| For every room | How it stands |
|---|---|
| Beds and seats that can be reached and got into | 62 beds stand and every one has its clear side; the check asks it of each bed, seat, chest and work place. Ten beds were moved for it: those of the ten narrow houses |
| Bedding | every bed used is a held piece that brings its own; nothing is laid on it |
| What it gives the player | every room gives something; what, where and why is in WHAT-EACH-BUILDING-IS-FOR.md. A lock is what our row says: it is set when the room is taken in |
| Cost, by docs/cost.md | 47 made models, 192 to 3360 triangles, on six shared sheets, no bake but corner shade in the vertex colours; 4 are over 2,500 (the casks, the candle frame, the drawer cabinet). One light to a fixture; no spot is reached by more than six |
| Cost of the shells | the 62 rooms draw 65,000 triangles at the middle, their doors and parts with them, and the council mansion 456,000; from the master they drew 530,000 and 4.1 million. Each room is in ROOM-COST.md |

| Ruling we work to | How the rooms meet it |
|---|---|
| Every interior serves the player | all rooms give something to do or take; the uses were changed for it |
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
| Not one room like another | **was short:** small hanging stood in 46 rooms of the first 61, small rug in 41, chair in 39. The commonest now are the lamps (36 and 34), the peg shelf and the narrow bed (33 each), the small chest (32) and the tapestry (31); every other kind is in fewer than half |
| Every room dressed for its use | **was short:** the shops of one room had no counter, the offices no pigeonholes or high desk, the boats four kinds of thing. See the list below |
| A chair faces its table | met: a seat is placed by its table and turned to it; the new chairs took the same places |
| No fur on beds | the bed forms are held ones; the change of cover is made where the rooms are taken in |
| The simplest thing gives way | thirteen rows left for a made piece, among them no quest thing, no locked chest and nothing the table names |
| Not under-furnished | no room has fewer pieces than the range measured in the game's own rooms for the same floor; the boat holds are over it, and more would close the way past the mast |
| Locks by wealth | a door marked locked in the table takes its household's lock when the rooms are taken in |

## Whose room it is

The owners and their looks are the ones in `cities/gideon/PROGRAMME.md`. Each room file now says `whose` it is, read from there. No sign and no banner is ours: those are hung in the game. So the furniture has to say it, from the door.

| Owner | The room | What a stranger sees that says so |
|---|---|---|
| The civic council | `CouncilSeat` | the Speaker's chair under the heron, two seats on each side with a candelabrum before them, the register open on its lectern; the city's acts in rolls on both wings' walls |
| | `HearingHall` | the judge's bench, the clerk's desks, sentences and appeals in rolls downstairs and up |
| | `Archive` | the pigeonhole case with its survey rolls, the chained register, a candelabrum kept away from the paper |
| | `HomeCastleGateTollHouse` | the toll rolls over the counting desk, with a candelabrum |
| The council's watch | `Custody` | the register open on the high desk, the cells, the arms rack upstairs, a map of the rounds |
| | `Home32` | the arms rack, the map of the bay, a month's reports to a roll |
| The Topal Bay Company | `HomeCompany` | the contract desk, and past it through the arch the chart of the bay; the case of samples under the window; the iron door |
| | `HomeCastleBankFactors` | the same bay, wide, on the wall across from the door; the cargo ledger on the high desk |
| The Ruction Ring | `RuctionHall` | the ring of sand and its benches, a rack for the fighters, the betting ledger, the fixer behind the barred counter that is built there |
| | `Home40` | the betting ledger shut on the table, a skull with a silver tooth among other people's things |
| The temple of Dibella | `Dibellaseum` | the altar, with a stand of candles on each side of it under the lilies, flowers, a lute where the singer stands |
| | `Vesting`, `Retreat` | in the first, candles and a garland for the altar on the pegs' ledge; in the second, a stand of the temple's burnt-down candles facing her bed, a flower in a cup and a hymnbook |
| The smugglers | `WatchCellar` | hides and salt by the ladder, casks and crates in the bays, and at the far end a neat table and a locked chest on its step |

**Corrected.** Two hangings were described as the Empire's dragon, one as the Company's flag and one as an old banner of the gate. A cloth of ours carries no mark, so each is now a rack of rolls, or a plain hanging that says nothing of an owner.

**Made for this:** the roll rack, the sea chart in two shapes, the sample case and the votive stand. A barred counter was made and taken out again, because the Ring has one built in.

**Cloth.** Hanging cloths and mats of ours are laid once, and their material is to be drawn from both sides (`two` in the export's looks). A wall cloth has 922 triangles: it hangs in folds. A few hangings moved along or to another wall to fit again, in `Lodge5`, `PlaitCabin` and `SmithyShop`.

**Read cold.** A reader given only the furniture lists, with no owners, placed eleven of the fourteen rooms rightly, took `WatchCellar` for a trader's store and could not say whose (the contraband is meant to pass for that), took `HomeCastleBankFactors` for a harbour master's home, and took `Retreat` for a poor herb seller's. The chalk board, the herbs and the letter rack that said so are out of `Retreat`, and the candles are in.

**Fuller rooms.** `full.py` measured all 62 rooms before and after another working part was put into each that had space for it: 33 rooms changed. The middle room went from 16 to 18 % of its floor covered and from 63 to 64 % of its walls used. The largest changes on floor covered:

| Room | Before | After |
|---|---|---|
| `Home26` | 15 % | 22 % |
| `Home21` | 13 % | 19 % |
| `Lodge4` | 12 % | 18 % |
| `Home34` | 15 % | 20 % |
| `Home35` | 10 % | 15 % |
| `HomeHerbalist` | 15 % | 20 % |
| `RuctionHall` | 3 % | 7 % (the sand of the ring stays bare) |
| `WatchCellar` | 5 % | 9 % |

Some homes are still under the barest tenth of Skyrim's (19 % of the floor). A search over every wall and every open spot of `Home23`, `Home24`, `Home37`, `Home41` and `Shopfloor` found no place 0.6 m square that leaves the way through the room open, so nothing was added there.

**Hung clear.** The rooms' files did not say where the glass is, so shelves and cloths had been hung across windows, and some hung things hung before others. `pack.py --windows` now writes each room's panes from its drawn walls into `windows.json`, and the shared check refuses both faults. 40 rooms had one: 54 things moved along their wall, and what fitted nowhere came down. In `Archive` that is the roll rack and the letter rack: no wall there has 1.2 m free of its windows and its door.

**What the pictures show.** `draw.py` paints the shells with the kit's own sheets, made once by `kits/materials` into `work/kit-sheets`. A room is drawn as its kit builds it, to the exact measure, with timber and stone laid on the sheets as the kit lays them. The packed room is rounded to a centimetre: drawn from that, a band 5 mm proud lost a face and timber looked wavy. The five castle houses, which no kit module registers by name, are still drawn from the packed room. Held furniture is a plain pale shape.

**A stair is never built across a window.** In the homes with a loft the stair climbs the back wall, and in 27 of them it crossed a window there. `kits/blackwood/homestead.py` now builds that bay as plain wall (`crossed`). Its daylight went with it, and nothing else in the building changed. Over the stair, eleven lofts have something hung on a wall that was bare. The other windows stand. Outside, the back wall still has its window.

**The temples' lattice.** The iron lattice in `Vesting`, `Retreat` and the 22 windows of `Dibellaseum` stood clear of the window, with its bars ending in the air. It now sits in the opening, a hand in front of the casement, and every bar ends in jamb, sill or head (`kits/blackwood/sanctuary.py`).

**The cellar's stair.** The cheeks beside the steps in `WatchCellar` were a row of stepped blocks; each side now has raking kerbs with a cap (`kits/blackwood/southcellar.py`). The timber braces foot in the wall, and none stands over the way through.

**The red plaster.** Readers took it for leather: seen at a slant, its brush strokes lit up as folds. It is brushed thin now, with half as many fallen patches (`kits/materials/plasterwork.py`, for the whole city).

**The armour bench** is worked from its long side, as the shared table now says. In `SmithyShop` it stands with its back to the partition and is worked from the aisle. In `HomeCompany` the firewood came to the fire and the sealed boxes went to the far wall; in `Home41` the stool changed sides of its table.

**Built into the rooms, and cured in the kit** (each in the piece's own maker, so every room and city that uses it has it)

- **Ring, `RuctionHall`** (`kits/blackwood/pitworks.py`, new): two-tier plank stands in three of the watchers' bays, where there was a flat bench; a plank step behind the rail in five, so a second row sees; the bell that starts a bout, on the challenger's pier. Which bays is said in `undercroft.json`. The rail, the fighters' hooks and the barred counter were there before; the straw post, the weapon rack and the tally board are held furniture or already made, so none was built in.
- **Hold, `SaltHold`** (`kits/blackwood/hold.py`): an empty stowage stall aft, past the mast, its posts grooved and its boards lifting out, and a rack slung under the beams with two spare poles lashed to it. A hold asks for them with `stowage` in `holds.json`; no other boat does yet. The knees of the salt lighter are grown ones now, bolted under the beam and down the frame, and its hanging posts reach them; they were straight sticks that ended in the air. The coaster keeps its longer sawn braces, since its load is stowed against them. His dinner basket hangs a little further along the same load, clear of the new knee. In every hold the iron collars of the mast are shut against it.
- **Forge, `SmithyShop`** (`smithy.py`): the hood is laid brick on a stone kerb, hollow and black inside, with two iron straps. It was one flat-sided block.
- **Hearths of all the homes** (`homestead.py`): a firebox with a black back, splayed cheeks and an iron plate. The back was clean brick near the face of the arch and read as a doorway bricked up. A folded strip in eight chimney hoods is gone.
- **Back walls of 27 homes** (`district.py`): the rear bay a stair climbs across is solid inside, and now outside too.
- **The five houses by the castle** (`shopfloor.py`, `wardrooms.py`): the window sill rests on the fitted desk, which is as long as the stone; it came through it. The arcade's glass stands near the room, leaded, with no brick seen behind it.
- **Hangings of the Lodges** (`reedrooms.py`): the worked lozenges are sewn to the cloth; they floated off it, with one side, and are cut at each crease so none sinks in.

| Built in | Held piece tried first | Why it did not serve |
|---|---|---|
| plank stand, two tiers | long bench, bench, back bench | all are one row at one height, 0.43 to 0.45 m; two rows of them put the second behind the heads of the first |
| step at the rail | none is held | no low platform is in the held furniture list |
| bout bell | none is held | the only bell in the held lists is a flower |
| stowage stall | stack of crates, open crate | both stand loose on the floor; neither holds sacks against a ship's side |
| rack under the beams | drying net on its pole, saxhleel wall rack | one is a net, the other is 0.96 m long; the poles are over two metres |

They were judged by the shape and size in the held list, which has no pictures.

**Left at 90**

- In `RuctionHall` the plaster strips beside the arches are smooth and flat, and the bays' brick is bare of soot and damp.
- The rope lashings of the Lodges are flat strips with gaps between the turns, seen close by.
- In 16 rooms a stretch of wall 2.4 to 5.3 m long is bare at eye height, and the check passes over it: it counts a window on the floor above or below as if it were in that wall. `CouncilSeat`, `HearingHall` and 14 homes; the longest are in `HearingHall` (5.3 m), `Home25` and `Home26` (4.1 m).
- The forge in `SmithyShop` has no bed of coals.
- In `RuctionHall` the fighters' rack stands by the foot of the stairs, partly behind the rail from some seats.
- The sample case is in `HomeCompany` alone. In the factor's house it would close the way to the store boards, which already show a basket from each hold.
- `Custody` has its arms upstairs only; no wall by the desk is wide enough for a rack.
- The Company's banner belongs in `HomeCompany` and is hung by the game side.
- `WatchCellar` is furnished against the solid shapes of its shell, and drawn as the kit builds it, without its hatch.
- Fallen plaster is the same few patches over every wall of the homes, with no broken edge. They are painted in `kits/materials/plasterwork.py`, for the whole city.
- `HomeCompany`'s long counter is bare in the picture and the wall under its barred window is empty.
- `Custody` looks empty in its picture: the bunk, a cupboard and little else are in view.
- The gold lily behind the shrine in `Dibellaseum` is a flat shape on the wall.

## Left at 90

- Three places that sell have no counter with a side for the buyer, because none fits with a way past it: Archive (over the desk), Home29 (12 square metres and a stair) and HomeUpperGateHerbDryer (off the drying rack). SmithyShop sells from the rail and the wall of blades.
- Wall candle, table candle, peg shelf, narrow bed, small chest and tapestry are each in about half the rooms.
- The four boat rooms have 7 to 17 kinds of thing. More would close the way through them.
- Two cask pieces, the candle frame and the drawer cabinet are 3,016 to 3,360 triangles, over the 2,500 we aim at.
- The folding screen shows a narrow gap beside its cloth, and the made pieces have slivers at some joints.
- In some rooms built cloth, cord or glass measures as one-sided in the list below. The list reads shells rounded to a centimetre, so cloth thinner than that shows there though it has both sides; measured from the kit itself, none is left that shows.

| Made piece | Model | Triangles | Rooms | Made for | Held pieces tried first |
|---|---|---|---|---|---|
| bakery counter | `GidFurnBakeryCounter` | 1003 | Home21 | a baker who sells from the front room | tried: small low shelf (open front, nothing to show the wares on), counter (too long) |
| cloth counter | `GidFurnClothCounter` | 1078 | HomeDyer | a clothier or a weaver; folded lengths lie in the bays | tried: small low shelf (no bays), cloth rack (no top to cut on) |
| drawer cabinet | `GidFurnDrawerCabinet` | 3016 | 7 rooms | an apothecary, a spice or a relic dealer | tried: chest of drawers (three great drawers), cupboard (doors) |
| grain bins | `GidFurnGrainBins` | 1556 | Home20, Home26 | meal, seed, spice or salt sold by the scoop | tried: low shelf, store barrel (what is in it cannot be seen from the front) |
| cooling rack | `GidFurnCoolingRack` | 1228 | Home28, Home34 | a bakehouse or a smokehouse: air goes through every shelf | tried: mid shelf, open shelf (solid boards hold the damp) |
| crockery rack | `GidFurnCrockeryRack` | 460 | 10 rooms | a kitchen that has plates enough to show | tried: wall shelf (one board) |
| letter rack | `GidFurnLetterRack` | 730 | 11 rooms | a clerk, a courier, a copyist: a hole for each name | tried: wall shelf (papers slide off it) |
| peg shelf | `GidFurnPegShelf` | 388 | 30 rooms | by a door or a bed: a ledge over a row of turned pegs | tried: wall shelf, cloak pegs (one or the other) |
| price board | `GidFurnPriceBoard` | 392 | 11 rooms | whoever sells over a counter | tried: painting, small hanging (neither can be written on) |
| tally board | `GidFurnTallyBoard` | 1454 | 20 rooms | a store, a hold, a watch: a peg moved for each load | tried: small hanging, wall map (nothing on them counts) |
| red wall cloth | `GidFurnRedWallCloth` | 922 | 20 rooms | a household with some money | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| striped wall cloth | `GidFurnStripedWallCloth` | 922 | 18 rooms | anyone by the water: it was an awning once | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| ochre wall cloth | `GidFurnOchreWallCloth` | 922 | 25 rooms | marsh dye on town wool | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| rush wall mat | `GidFurnRushWallMat` | 420 | 24 rooms | poor or plain rooms: it keeps the damp off the bed | tried: small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows) |
| red floor rug | `GidFurnRedFloorRug` | 192 | 9 rooms | beside a bed or before a hearth, in a house with some money | tried: small rug, woven rug (the same two in every house of the town) |
| ochre floor rug | `GidFurnOchreFloorRug` | 192 | 13 rooms | marsh dye on town wool, before a bed | tried: small rug, woven rug (the same two in every house of the town) |
| rush floor mat | `GidFurnRushFloorMat` | 320 | 11 rooms | poor or working rooms: three strips of plaited rush sewn side by side | tried: small rug, woven rug (the same two in every house of the town) |
| pot frame | `GidFurnPotFrame` | 708 | 27 rooms | a hearth: the pot hangs from its two hooks, over the fire | tried: none is held: the iron pot has two ears to hang by and nothing to hang from |
| pigeonhole case | `GidFurnPigeonholeCase` | 2110 | Archive, CouncilSeat, Home25 | rolls, bonds, bills of lading: a hole to a ship or a family | tried: bookcase, mid shelf (rolls roll out of them) |
| clerk's high desk | `GidFurnClerksHighDesk` | 672 | 7 rooms | a counting house: he stands to it all day | tried: desk (a sitter's) |
| lectern | `GidFurnLectern` | 1012 | 7 rooms | one book kept open: a temple, a court, a singer, a copyist | tried: desk, end table (flat, and a sitter's) |
| panelled settle | `GidFurnPanelledSettle` | 694 | 12 rooms | an inn, a waiting room, a guild: its back keeps the draught off | tried: long bench, back bench (no back, or a low one) |
| panelled screen | `GidFurnPanelledScreen` | 1141 | 7 rooms | a bed in a room others walk through, a bath, a vestry | tried: cloth rack, tapestry (one can be seen through, one needs a wall) |
| offering table | `GidFurnOfferingTable` | 1590 | Dibellaseum | a shrine room or a vestry | tried: end table, narrow table (kitchen tables) |
| court rail | `GidFurnCourtRail` | 2000 | HearingHall, Home25 | where the public must stop: a court, a bank | tried: long bench, counter (it must be seen through) |
| roll rack | `GidFurnRollRack` | 1192 | CouncilSeat, HearingHall, Home32, HomeCastleGateTollHouse | the council and its court: what was decided, rolled, tied and kept in sight | tried: letter rack, pigeonhole case (letters, not records; the case stands on the floor) |
| sea chart | `GidFurnSeaChart` | 520 | Home18, HomeCastleBankFactors | a house that lives by ships: its own water, drawn large | tried: wall map (all of Tamriel and no harbour in it), painting (a ship and no course) |
| narrow sea chart | `GidFurnNarrowSeaChart` | 520 | Home32, HomeCompany | the same house, where the wall seen from the door is a narrow one | tried: tapestry, small hanging (cloth, and nothing on them says ships) |
| sample case | `GidFurnSampleCase` | 1026 | HomeCompany | a merchant house: a box from each hold, open for a buyer's hand | tried: low shelf, crate (nothing on them shows what the house sells) |
| votive stand | `GidFurnVotiveStand` | 2312 | Dibellaseum, Retreat | a temple: a light for everyone who asked for something | tried: candle stand, table candle (one person's light) |
| chart table | `GidFurnChartTable` | 1132 | Home32, HomeCompany | a master or a pilot; the rim holds things in a swell | tried: desk (things slide off it at sea) |
| bench locker | `GidFurnBenchLocker` | 706 | CouncilSeat, HearingHall, Home14, Home20, Home32, Home34 | a cabin or a hold: he sits on what he owns | tried: long bench, household chest (one shuts nothing away, one is not a seat) |
| lashed casks | `GidFurnLashedCasks` | 3360 | RuctionHall | a hold, a wharf store: two casks chocked and roped for sea | tried: store barrel (stands on end; nobody ships one so) |
| net frame | `GidFurnNetFrame` | 1866 | Home35 | whoever knots or mends nets | tried: drying net, hide frame (a net hung up, not one being made) |
| dye vat | `GidFurnDyeVat` | 978 | HomeDyer | a dyer: cloth steeps in it and is wrung on the post | tried: store barrel, great urn (too narrow to work cloth in) |
| weigh beam | `GidFurnWeighBeam` | 1158 | HomeCastleBankTallyHouse, HomeCastleGateTollHouse | a toll house, a tally house, a fish store: nothing passes unweighed | tried: hanging scales (for a pinch, not for a sack) |
| rush chair | `GidFurnRushChair` | 1054 | 24 rooms | a kitchen, a poor room, a workshop | tried: chair (thirty-nine rooms had the same one) |
| panel chair | `GidFurnPanelChair` | 897 | 15 rooms | the head of a house, an office, whoever is being waited for | tried: chair (thirty-nine rooms had the same one), fine chair |
| turned stool | `GidFurnTurnedStool` | 534 | 15 rooms | a workbench or a counter | tried: high stool (twenty-seven rooms had it), stool (a marsh stump) |
| low bookrest table | `GidFurnLowBookrestTable` | 926 | 13 rooms | a sitter who reads or mends by one lamp | tried: end table (twenty-six rooms had it) |
| short cargo rack | `GidFurnShortCargoRack` | 1536 | Shopfloor, WatchCellar | a narrow hold | tried: mid shelf, open shelf (nothing holds the load) |
| small casks | `GidFurnSmallCasks` | 3360 | CoastHold, WatchCellar | a narrow hold: two half casks | tried: store barrel (stands on end; nobody ships one so) |
| small cutting slab | `GidFurnSmallCuttingSlab` | 404 | Home39, HomeUpperGateEelSeller | a shed or a stair foot, where fish is cut | tried: work table, small table (wood stays wet) |
| small candle frame | `GidFurnSmallCandleFrame` | 3086 | Home15 | a chandler with one room | tried: cloth rack, resin strings (nothing shows how a candle is made) |
| small cooling rack | `GidFurnSmallCoolingRack` | 1228 | Home21, Home39, HomeUpperGateHerbDryer | a kitchen or a smokehouse with little wall | tried: mid shelf, open shelf (solid boards hold the damp) |
| short counter | `GidFurnShortCounter` | 1204 | Home15, Home16, Home17, Home18, Home37 | a shop of one room: the seller behind it, the buyer before it | tried: counter (plain boards on both sides, the same in every shop) |
| small linen press | `GidFurnSmallLinenPress` | 1430 | BathInn | a weaver or a dyer with one room | tried: cloth rack, crate (weight without a screw) |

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

| Room | Per cent | State | Gives the player | Reader's mark | Still missing | Commit |
|---|---|---|---|---|---|---|
| Archive | 90 | handed over | buy or read books and copies of old deeds; a skill book on the stacks | - | the lead's sitting | 6abeed0d |
| BathInn | 90 | handed over | food and drink, a rented bed, a cooking pot; her locked takings | - | the lead's sitting | 6abeed0d |
| CoastHold | 90 | handed over | a locked chest somebody paid extra to hide; Soulrest cargo a thief can take | - | the lead's sitting | 6abeed0d |
| CouncilSeat | 90 | handed over | a trainer: Cassius Nerva, Speech; the Speaker's locked letters | - | the lead's sitting | 6abeed0d |
| Custody | 75 | handed over | the jail: a sentence served, or broken out of; stolen goods and a prisoner's own things, both locked | - | the lead's sitting | d536e8e2 |
| Dibellaseum | 90 | handed over | a blessing at the altar; Restoration and Illusion spells for sale; a trainer: Calvia Ennodius, Restoration | - | the lead's sitting | d536e8e2 |
| HearingHall | 90 | handed over | a quest: a letter is handed to the judge at her seat; sealed orders, locked | - | the lead's sitting | 6abeed0d |
| Home14 | 90 | handed over | a way on: her road map marks the waystation where bandits hold a carter and their chest | - | the lead's sitting | 6abeed0d |
| Home15 | 90 | handed over | candles, torches and lamp oil for the ruins, and offerings, for sale | - | the lead's sitting | d536e8e2 |
| Home16 | 90 | handed over | relics, old silver and carved stone bought and sold; a locked case; a locked chest of maps and money | - | the lead's sitting | d536e8e2 |
| Home17 | 90 | handed over | alchemy ingredients by the basket, more than her stall has; a locked chest of seed, its key on the nail above | - | the lead's sitting | d536e8e2 |
| Home18 | 90 | handed over | a dealer in costly things: spice, wine, silver, jewellery; he also teaches Speech here; bribes he turned down, locked | - | the lead's sitting | d536e8e2 |
| Home19 | 90 | handed over | a Speech skill book beside her stool | - | the lead's sitting | d536e8e2 |
| Home20 | 90 | handed over | a free bed for anyone waiting for the rootworm; the deed to the Hist garden, locked | - | the lead's sitting | d536e8e2 |
| Home21 | 90 | handed over | a bakery: bread, flat bread and flour over the counter | - | the lead's sitting | d536e8e2 |
| Home22 | 90 | handed over | Khajiit goods with her pots: sugar, spice, red clay flasks; a locked chest, her takings | - | the lead's sitting | 6abeed0d |
| Home23 | 90 | handed over | a way on: a dead courier's last letter, which tells where his strongbox stands | - | the lead's sitting | d536e8e2 |
| Home24 | 90 | handed over | smoked eel and fish for sale where they are smoked | - | the lead's sitting | 6abeed0d |
| Home25 | 90 | handed over | the bank's locked strongbox, the hardest lock in the city | - | the lead's sitting | d536e8e2 |
| Home26 | 90 | handed over | the spice mill sells what a cook needs: salt, flour, spice, greens and seed | - | the lead's sitting | d536e8e2 |
| Home27 | 90 | handed over | a trainer: Earanwe, Destruction, on her practice floor; a warded chest, locked; a Conjuration skill book on the shelf that pupils may use | - | the lead's sitting | d536e8e2 |
| Home28 | 90 | handed over | hot food and drink at the shared tables; a locked chest, her share | - | the lead's sitting | d536e8e2 |
| Home29 | 90 | handed over | patched boots, cloaks and light armour sold cheap; robes pilgrims never fetched | - | the lead's sitting | d536e8e2 |
| Home30 | 90 | handed over | a Smithing skill book with his tools | - | the lead's sitting | d536e8e2 |
| Home31 | 90 | handed over | a way on: his rubbing of the lintel at Dorianth, with the family's strongroom marked on his plan | - | the lead's sitting | d536e8e2 |
| Home32 | 90 | handed over | the watch's report room: a way on to the smugglers at Gideon South Watch, pinned on his map and written in the day's report | - | the lead's sitting | d536e8e2 |
| Home33 | 90 | handed over | the judge's private letters, in a locked chest of drawers | - | the lead's sitting | d536e8e2 |
| Home34 | 90 | handed over | a pilgrim's bed to let; baskets of herbs for sale | - | the lead's sitting | d536e8e2 |
| Home35 | 90 | handed over | a trainer: Hamid al-Tarik, One-handed, at the straw post in the net loft; his pay and a spare key to the Company's strongroom, locked | - | the lead's sitting | d536e8e2 |
| Home36 | 90 | handed over | the Speaker's family things, in a locked cabinet | - | the lead's sitting | d536e8e2 |
| Home37 | 90 | handed over | boots, gloves and leather for sale; she buys hides | - | the lead's sitting | d536e8e2 |
| Home38 | 90 | handed over | salt fish and eel by the barrel, for the road; the toll receipts and the money with them, locked | - | the lead's sitting | d536e8e2 |
| Home39 | 90 | handed over | raw fish, roe and scales for sale, to cook or to brew | - | the lead's sitting | 6abeed0d |
| Home40 | 90 | handed over | the fixer's own store: two locked chests, one of them what he is owed | - | the lead's sitting | 6abeed0d |
| Home41 | 90 | handed over | her stake for the next fight, in a locked chest | - | the lead's sitting | d536e8e2 |
| HomeCastleBankFactors | 90 | handed over | customs seals and what was taken at the quay, locked | - | the lead's sitting | 6abeed0d |
| HomeCastleBankTallyHouse | 90 | handed over | the bank's tallies of who owes what, locked | - | the lead's sitting | 6abeed0d |
| HomeCastleGateTollHouse | 90 | handed over | the toll money, locked, one floor below where they sleep | - | the lead's sitting | 6abeed0d |
| HomeCompany | 75 | handed over | a quest: the player signs on with the Company; Destruction and Conjuration spells for sale; the locked strongroom | - | the lead's sitting | d536e8e2 |
| HomeDyer | 90 | handed over | a clothier: dyed shirts, gowns, hoods and cloaks | - | the lead's sitting | d536e8e2 |
| HomeHerbalist | 90 | handed over | potions and herbs for sale; an alchemy bench anyone may use | - | the lead's sitting | d536e8e2 |
| HomeUpperGateEelSeller | 90 | handed over | a way on: a letter from her family at Giovesse about the gaoler's chest under the old castle | - | the lead's sitting | 6abeed0d |
| HomeUpperGateHerbDryer | 90 | handed over | dried herbs for potions, sold off the drying beams | - | the lead's sitting | 6abeed0d |
| HomeWeaver | 90 | handed over | she buys linen, flax and cloth from anyone; her fine linen, in a locked chest | - | the lead's sitting | d536e8e2 |
| Lodge1 | 90 | handed over | pearls and old coins the boy has dived up, in the basket of floats | - | the lead's sitting | 6abeed0d |
| Lodge2 | 90 | handed over | arrows for sale: bone heads on reed shafts | - | the lead's sitting | 6abeed0d |
| Lodge3 | 90 | handed over | waxed hoods, cloaks and gloves of canoe cloth for sale | - | the lead's sitting | 6abeed0d |
| Lodge4 | 90 | handed over | his channel chart, which shows where the bay's wrecks lie; the ferry money, locked | - | the lead's sitting | 6abeed0d |
| Lodge5 | 90 | handed over | a cooking pot anyone may use, with fish and roots there for the taking | - | the lead's sitting | 6abeed0d |
| Lodge6 | 90 | handed over | finished cord and the roper's money, in a locked chest | - | the lead's sitting | 6abeed0d |
| Lodge7 | 90 | handed over | a trainer: Ree-Sheeh, Alchemy; remedies for sale; an Alchemy skill book | - | the lead's sitting | 6abeed0d |
| Lodge8 | 90 | handed over | bows and staves for sale; a way on: his drawings of the slip at Pelaxis | - | the lead's sitting | 6abeed0d |
| Lodge9 | 90 | handed over | her teacher's ledgers of every ship lost in the bay, in a locked chest | - | the lead's sitting | 6abeed0d |
| PlaitCabin | 90 | handed over | river pearls and shells for trade, in a lidded basket | - | the lead's sitting | 6abeed0d |
| Retreat | 90 | handed over | a Restoration skill book among her eleven; her letters, locked | - | the lead's sitting | b8fb031b |
| RiverCabin | 90 | handed over | the captain's locked strongbox | - | the lead's sitting | 6abeed0d |
| RuctionHall | 90 | handed over | a quest: the fights; Drusus Faleria buys stolen goods; his locked goods | - | the lead's sitting | 6abeed0d |
| SaltHold | 90 | handed over | iron bars by the ladder, light enough to steal | - | the lead's sitting | 6abeed0d |
| Shopfloor | 90 | handed over | general goods for sale; his locked takings | - | the lead's sitting | e637c5ef |
| SmithyShop | 90 | handed over | arms, armour and iron for sale; a forge, a grindstone and an armour bench | - | the lead's sitting | 6abeed0d |
| Vesting | 90 | handed over | a quest: two people in hiding stand and talk to the player; the temple's offering chest, locked | - | the lead's sitting | e637c5ef |
| WatchCellar | 75 | no fault | the smugglers' strongroom chest, locked; the tally that says which night | - | to be looked at from its views; the lead's sitting | 6abeed0d |
