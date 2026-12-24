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
