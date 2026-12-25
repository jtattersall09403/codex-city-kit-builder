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
