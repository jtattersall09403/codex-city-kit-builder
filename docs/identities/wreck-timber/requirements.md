# Wreck timber: what its places ask for

Written from all 37 places of [places.md](places.md). A row counts the places that ask for the part. `made here` is this kit, `library` is `kits/core/lite`, `held` is the game's or a mod's own piece.

| # | Part | Places | Which | From | How |
|---|---|---|---|---|---|
| 1 | **Hulls.** Upturned hull as a house, three sizes | 3 | acra-tiin, outlaw-camp-36-m80, olvani | made here | `hull.hull + pose(keel up)` |
| 2 | **Hulls.** Whole ship standing upright, decks on | 9 | yulca, mir-xal, chasepoint, outlaw-camp-38-m77, outpost-m15-m112, shipwreck-42-m78, shipwreck-25-m95, imperial-ruin-18-m112, soulrest | made here | `ship()` |
| 3 | **Hulls.** Hull stripped to ribs and keel | 6 | shipwreck-0-m111, khariton, shipwreck-m25-m113, natai, outpost-m20-m77, shipwreck-36-m82 | made here | `the same hull, `lost` set to 1 above a line` |
| 4 | **Hulls.** Broken hull: in halves, on her side, on her bow, down a slope | 8 | echo-deep, shipwreck-25-m111, shipwreck-32-m62, shipwreck-35-m71, shipwreck-36-m82, shipwreck-m36-m95, shipwreck-m30-m91, southwatch-keep | made here | `the same hull cut at a frame, laid by roll and pitch` |
| 5 | **Hulls.** Stern as a house, with its window front | 6 | seafalls, chasepoint, homestead-29-m88, outpost-m15-m112, yulca, shipwreck-42-m78 | made here | `stern()` |
| 6 | **Hulls.** Bow as a house or a forge | 2 | seafalls, chasepoint | made here | `hull cut at a frame with a face` |
| 7 | **Hulls.** Cut face, planked and glazed, with a door | 4 | chasepoint, seafalls, yulca, outlaw-camp-38-m77 | made here | `face()` |
| 8 | **Hulls.** Cabin alone, on runners, posts or a fork | 3 | homestead-29-m88, seafalls, ka-asei | made here | `a short hull or cabin() on any foot` |
| 9 | **Hulls.** Boat hung keel up on ropes | 3 | outlaw-camp-36-m80, ka-asei, kothringi-ruin-m17-m86 | made here | `hung()` |
| 10 | **Hulls.** Sunken flat barge with a broken deck | 5 | outpost-1-m67, outpost-m3-m60, tapauo, ovezza, olvani | made here | `lines of the kind flat` |
| 11 | **Hulls.** Open boats and punts, afloat or drawn up | 15 | acra-tiin, outlaw-camp-36-m80, olvani, outlaw-camp-38-m77, aphon-belvedere, ka-asei, outpost-m15-m112, outpost-1-m67, kothringi-ruin-m17-m86, yulca, bell-station, ovezza, mir-xal, shipwreck-35-m71, shipwreck-m30-m91 | library | `works.boat` |
| 12 | **Joints.** Ribs in rows, with sailcloth and reed for a roof | 5 | natai, khariton, seafalls, outpost-m20-m77, outlaw-camp-36-m80 | made here | `ribhouse()` |
| 13 | **Joints.** Plinth of ballast, sand or posts under a hull | 5 | acra-tiin, outlaw-camp-36-m80, seafalls, ka-asei, natai | made here | `plinth()` |
| 14 | **Openings.** Door in a round flank, with cheeks and a hood | 4 | acra-tiin, chasepoint, natai, seafalls | made here | `porch()` |
| 15 | **Openings.** Plank door and iron | 10 | acra-tiin, chasepoint, seafalls, yulca, outlaw-camp-38-m77, homestead-29-m88, natai, salaxul, ka-asei, kothringi-ruin-m17-m86 | made here | `door()` |
| 16 | **Openings.** Deck hatch and ladder below | 11 | khariton, outlaw-camp-38-m77, imperial-ruin-18-m112, chasepoint, yulca, mir-xal, shipwreck-25-m111, tapauo, outpost-1-m67, shipwreck-42-m78, shipwreck-25-m95 | made here | `hatch()` |
| 17 | **Openings.** Stern lights, side lights and ports | 8 | chasepoint, homestead-29-m88, seafalls, outlaw-camp-38-m77, yulca, outpost-m15-m112, shipwreck-42-m78, shipwreck-m36-m95 | made here | `lights set in any face` |
| 18 | **Openings.** Smoke hatch and stovepipe | 4 | acra-tiin, salaxul, homestead-29-m88, outlaw-camp-36-m80 | made here | `flue()` |
| 19 | **Rig.** Mast: whole, leaning, or a stump | 11 | yulca, mir-xal, chasepoint, olvani, outpost-m20-m77, outpost-m15-m112, shipwreck-m36-m95, outlaw-camp-38-m77, kothringi-ruin-m17-m86, shipwreck-25-m95, shipwreck-35-m71 | made here | `mast()` |
| 20 | **Rig.** Yard with a furled or hanging sail | 5 | yulca, mir-xal, outpost-m20-m77, kothringi-ruin-m17-m86, outlaw-camp-38-m77 | made here | `yard()` |
| 21 | **Rig.** Shrouds that can be climbed | 5 | yulca, mir-xal, chasepoint, outpost-m20-m77, shipwreck-m36-m95 | made here | `shrouds()` |
| 22 | **Rig.** Crow's nest | 3 | chasepoint, yulca, mir-xal | made here | `nest()` |
| 23 | **Rig.** Masthead lamp and stern lantern | 6 | yulca, bell-station, shipwreck-25-m111, outlaw-camp-36-m80, imperial-ruin-m17-m113, shipwreck-42-m78 | made here | `lamp heads on the library lantern` |
| 24 | **Rig.** Figurehead | 7 | yulca, aphon-belvedere, outlaw-camp-38-m77, shipwreck-42-m78, shipwreck-36-m82, shipwreck-m30-m91, shipwreck-0-m111 | made here | `figurehead(): heron, veiled woman` |
| 25 | **Rig.** Name board cut and painted | 7 | seafalls, outlaw-camp-38-m77, olvani, chasepoint, shipwreck-0-m111, shipwreck-m30-m91, shipwreck-35-m71 | made here | `nameboard()` |
| 26 | **Shore.** Plank walk with a rope rail, and its steps | 9 | seafalls, yulca, outlaw-camp-38-m77, chasepoint, natai, outpost-1-m67, ka-asei, outpost-m20-m77, acra-tiin | made here | `walk()` |
| 27 | **Shore.** Jetty of masts and piles | 9 | acra-tiin, olvani, salaxul, outlaw-camp-38-m77, yulca, outlaw-camp-36-m80, outpost-m15-m112, bell-station, soulrest | library | `works.jetty` |
| 28 | **Shore.** Capstan with its bars and rope | 4 | homestead-29-m88, mir-xal, yulca, kothringi-ruin-m17-m86 | made here | `capstan()` |
| 29 | **Shore.** Slip of logs, runners, and a cradle of props | 5 | mir-xal, homestead-29-m88, kothringi-ruin-m17-m86, chasepoint, ka-asei | made here | `slip(), cradle()` |
| 30 | **Shore.** Anchor, with chain or cable | 4 | yulca, homestead-29-m88, outlaw-camp-38-m77, mir-xal | made here | `anchor()` |
| 31 | **Shore.** Coils of heavy cable | 4 | mir-xal, yulca, kothringi-ruin-m17-m86, outlaw-camp-38-m77 | made here | `cable_coil()` |
| 32 | **Shore.** Mooring post and chain from hull to hull | 7 | outlaw-camp-38-m77, yulca, acra-tiin, ka-asei, khariton, mir-xal, aphon-belvedere | made here | `bollard(), craft.chain` |
| 33 | **Shore.** Nets slung between masts, spread or hung | 6 | olvani, homestead-29-m88, seafalls, acra-tiin, outpost-1-m67, outpost-m20-m77 | made here | `net()` |
| 34 | **Shore.** Patched sailcloth: awning, wall, tent | 7 | outlaw-camp-38-m77, outlaw-camp-36-m80, acra-tiin, khariton, chasepoint, kothringi-ruin-m17-m86, outpost-m20-m77 | made here | `sail() over wares.cloth` |
| 35 | **Shore.** Driftwood frame lashed with net rope | 3 | imperial-ruin-m17-m113, outlaw-camp-36-m80, outpost-m20-m77 | made here | `posts and lashings, walk()` |
| 36 | **Shore.** Fish rack and smoke | 4 | outlaw-camp-36-m80, outpost-1-m67, salaxul, acra-tiin | held | drying net, fish frame, hanging fish |
| 37 | **Shore.** Cask as a house, lying and standing | 1 | salaxul | made here | `cask()` |
| 38 | **Shore.** Barrel vault of staves | 1 | salaxul | made here | `cask() seen from inside` |
| 39 | **Inside.** Lining, ribs, beams and knees of any hull | 23 | acra-tiin, chasepoint, outlaw-camp-38-m77, yulca, mir-xal, shipwreck-42-m78, shipwreck-0-m111, shipwreck-25-m95, shipwreck-32-m62, shipwreck-35-m71, shipwreck-36-m82, shipwreck-m36-m95, shipwreck-m30-m91, shipwreck-25-m111, tapauo, khariton, seafalls, ka-asei, outpost-m3-m60, outpost-1-m67, shipwreck-m25-m113, outpost-m15-m112, kothringi-ruin-m17-m86 | made here | `inside()` |
| 40 | **Inside.** Sloping or flooded hold, bulkheads broken | 11 | chasepoint, shipwreck-36-m82, shipwreck-m36-m95, shipwreck-32-m62, shipwreck-35-m71, shipwreck-0-m111, shipwreck-m30-m91, tapauo, outpost-1-m67, shipwreck-25-m111, shipwreck-42-m78 | made here | `inside() laid by the same roll and pitch` |
| 41 | **Inside.** Bulkhead with a door | 8 | chasepoint, yulca, shipwreck-42-m78, shipwreck-25-m111, tapauo, shipwreck-36-m82, shipwreck-35-m71, shipwreck-25-m95 | made here | `face()` |
| 42 | **Inside.** Loft or deck slung in a hull | 5 | acra-tiin, mir-xal, yulca, shipwreck-42-m78, salaxul | made here | `deck()` |
| 43 | **Inside.** Ship's fittings fixed to what is now the ceiling | 1 | acra-tiin | made here | `fittings turned over` |
| 44 | **Inside.** Built bunk | 10 | acra-tiin, chasepoint, yulca, outlaw-camp-38-m77, natai, outpost-m15-m112, bell-station, seafalls, mir-xal, kothringi-ruin-m17-m86 | made here | `bunk()` |
| 45 | **Inside.** Hammock | 8 | acra-tiin, ka-asei, outpost-m15-m112, tapauo, outpost-1-m67, homestead-29-m88, outlaw-camp-36-m80, outlaw-camp-38-m77 | made here | `hammock(): only another mod's fixed one is held, too long for a frame space` |
| 46 | **Inside.** Ship's stove with a pipe | 4 | chasepoint, homestead-29-m88, acra-tiin, seafalls | made here | `stove()` |
| 47 | **Inside.** Chart table and captain's chest place | 9 | yulca, chasepoint, outlaw-camp-38-m77, shipwreck-42-m78, outpost-m15-m112, seafalls, aphon-belvedere, shipwreck-36-m82, shipwreck-32-m62 | made here | `chart_table(); the chest is held` |
| 48 | **Inside.** Fiddled shelf and locker sized to its goods | 8 | yulca, chasepoint, outlaw-camp-38-m77, seafalls, homestead-29-m88, outpost-m15-m112, acra-tiin, shipwreck-25-m111 | made here | `locker(), shelf()` |
| 49 | **Inside.** Bar or counter of hatch covers | 6 | yulca, chasepoint, outlaw-camp-38-m77, olvani, acra-tiin, aphon-belvedere | made here | `counter()` |
| 50 | **Inside.** Rack for cutlasses, axes and harpoons | 7 | chasepoint, outpost-m15-m112, outlaw-camp-38-m77, yulca, southwatch-keep, outpost-1-m67, bell-station | made here | `armrack()` |
| 51 | **Inside.** Irons on a rail; cage of a hulk | 3 | shipwreck-32-m62, outpost-1-m67, outlaw-camp-38-m77 | made here | `irons(), bars` |
| 52 | **Inside.** Jammed cargo, ballast, sand that has come in | 7 | shipwreck-36-m82, shipwreck-25-m95, shipwreck-m30-m91, khariton, chasepoint, salaxul, shipwreck-m36-m95 | made here | `drift(), and held crates and casks` |
| 53 | **Inside.** Sailors' shrine: knotted cords, cup, small figurehead | 7 | outlaw-camp-38-m77, yulca, seafalls, shipwreck-m36-m95, shipwreck-42-m78, aphon-belvedere, chasepoint | made here | `swag of cords; cup and coins held` |
| 54 | **Skins.** Weed, mussels and worm on what has been under water | 12 | shipwreck-0-m111, shipwreck-25-m111, shipwreck-32-m62, shipwreck-35-m71, shipwreck-42-m78, shipwreck-m25-m113, shipwreck-m30-m91, shipwreck-m36-m95, shipwreck-36-m82, echo-deep, natai, khariton | library | `cover.moss, vertex colour` |
| 55 | **Skins.** Two peoples' sets: tar and red sail; salt grey and blue | 9 | yulca, outlaw-camp-36-m80, outlaw-camp-38-m77, acra-tiin, natai, seafalls, homestead-29-m88, olvani, chasepoint | made here | `stock sets` |

Ship models are held (`ArgoniaOwn.esp`: a galleon, a navy ship, a rowing boat), but they are closed shells: they cannot be sawn, turned over, stripped or entered, and their insides do not match. A distant ship at anchor stays the held one. Every hull a player enters, climbs or sees broken is made here.

## Left for the place

Asked by one place, and nothing else will use them:

- the diving bell in its frame: bell-station
- the great bow: southwatch-keep
- the log-lined casing round a mast, with its stair: outpost-m15-m112
- the salvage crane on a barge: shipwreck-25-m111 (from lite/hoist.py)
- beached trunks and root discs: natai (with the root-canopy lane)
- the two winding-wheels for beasts: mir-xal (from lite/hoist.py)
- the painted sail of hides: outpost-m20-m77
- the straw figure: tapauo
- Kynareth in moonstone, sunken lanterns: olvani
- the Kothringi red ship with oars: kothringi-ruin-m17-m86 (this hull, in the Kothringi set)

## Rooms and spaces, and who uses them

| Kind | Who | Places |
|---|---|---|
| Boat family's one room under a keel | two to five people who fish | acra-tiin, natai, seafalls, ka-asei |
| Hall in a ship's hold: drink, trade, berths | a crew, the captain of the port, guests | yulca, mir-xal, outlaw-camp-38-m77, chasepoint |
| Captain's cabin in a stern | captain or pilot | yulca, chasepoint, seafalls, homestead-29-m88, outpost-m15-m112, most wrecks |
| Store and shop in a cut length of ship | salvagers, a fence | chasepoint, seafalls, salaxul |
| Hulk with one trade: bunks, sails, prisoners | pirates | outlaw-camp-38-m77, khariton |
| Wrecked hold, sloping, flooded or full of sand | nobody; crabs, dreugh, divers | 15 wrecks, tapauo, chasepoint |
| Camp under hung boats | smugglers | outlaw-camp-36-m80 |
| Working beach: nets, racks, boats, jetty | families | acra-tiin, olvani, natai, homestead-29-m88 |
| Mooring and plank street | freebooters | yulca, outlaw-camp-38-m77 |

## What the scenes cover

Five scenes use 55 of the 55 parts, which is all of them. The cask lies on its side here; the one that stands upright, three floors high, is Salaxul's alone and is left for it.

| Scene | Parts | Its rooms |
|---|---|---|
| The keel beach | 1, 11, 13, 14, 15, 17, 18, 19, 24, 25, 26, 27, 28, 29, 30, 31, 33, 34, 36, 37, 38, 39, 42, 43, 44, 45, 46, 48, 49, 53, 55 | KeelHouse, CaskShop |
| The freebooters' berth | 2, 5, 11, 12, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 30, 31, 32, 34, 39, 41, 44, 45, 46, 47, 48, 49, 50, 53, 55 | ShipHall |
| The hung boats | 9, 11, 12, 16, 17, 19, 23, 26, 30, 31, 32, 34, 35, 39, 44, 45, 48, 50, 51, 53, 55 | HulkHold |
| The sawn street | 6, 7, 8, 15, 17, 18, 19, 21, 22, 23, 24, 25, 28, 29, 30, 31, 33, 39, 41, 42, 44, 45, 46, 48, 49, 50, 55 | SawnStore, SternHouse |
| The broken ship | 3, 4, 10, 16, 19, 20, 21, 24, 26, 30, 31, 39, 40, 41, 44, 45, 47, 51, 52, 53, 54 | BrokenHold |

## Six places from the same parts

Their outlines are in `kits/wreck-timber/USE.md`: keels in a row (Acra-Tiin), a tall ship in a cradle (Alten Corimont), a chain of hulks (Marque Landing), stacked sterns (Seafalls), a stern on runners (Capstan House), and a comb of ribs in the sea (the Salt Heron).
