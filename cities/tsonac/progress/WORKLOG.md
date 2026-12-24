# Tsonac's rooms: work log

Kept by the session that builds the rooms (`build/tsonac-interior`). Each row is judged against the 90 per cent level: reads right to a stranger, walkable, lit, furnished to Skyrim's fullness, passes the checks.

At 90 or over: 13. Under 90: 35. Furthest behind: raft store (30), carvers' yard (38), tree-minders' hall (38).

Marks for whole rooms come from three readings on 24 December, each by a different reader with no brief, one picture a room, against a finished room in a released game. The second and third used the same 27 camera places: the average was 53 before the light, windows and stone were changed and 51 after. The change did not raise the marks. The cooler daylight was not part of that test: the preview drew window light in a fixed warm colour whatever the room asked for, found and mended after the reading. No room is near 90. What none of the readings can say is what one of Skyrim's own rooms would get, drawn the same way with stand-ins; that has been asked for on #4.

Marks for single made pieces are my own.

**Handed over on 24 December at 9bd71935, by `docs/when-to-stop.md`.** After those marks were given, the lowest 11 rooms had one pass and one last reading, which gave no marks: 9 of the 14 pictures had nothing broken, and the faults in the rest are cured. The marks below are left as the readers gave them. What was seen and not cured is under "Left at 90".

| Item | Per cent | What is missing to reach 90 | Commit |
| --- | --- | --- | --- |
| Room shells, all 27 | 65 | stone made calmer and corners darker, and the third reader still says: one grey stone on walls, piers and counters; blank piers; identical windows | d7bae9b |
| Paired doors, collision, bounds | 95 | nothing; until 24 December each leaf hung half off its opening, found by the lead's intake, now tested | d7bae9b |
| Lights and fires | 55 | read again after the change: windows now called flat and white, some rooms murky, some washed out, the smoke house still all orange | d7bae9b |
| Shared check level with main | 95 | nothing | dcad342 |
| Beds and bedding: 8 whole beds, 51 places | 90 | nothing | dcad342 |
| Reach: every bed, seat and work place on the walked floor | 95 | nothing; 10 beds brought down | 8a148d8 |
| Loom, cart wheel, soaking vat, drying rack, half carved stone | 90 | nothing | 8a148d8 |
| Grinding stone | 90 | nothing | dcad342 |
| Hide frame, record cords | 90 | nothing | dcad342 |
| Council seats: cloths, pads, the quarters' staffs | 90 | nothing | this one |
| Cradle, hung boards with folded weaving | 90 | nothing | this one |
| Faces met from behind | 95 | 87 m2 closed, under 0.25 m2 a room left, rims met edge on; tested in every room; the changed models are in `progress/changed-models.txt` | this commit |
| What each building gives the player | 92 | one table for all 27 (`GIVES.md`), the other agent's rows folded in; every give is tied to a thing in its room and the export fails if it is not there; the made furniture for the changed uses is built | this commit |
| Trade pieces: still, cart, wheel in the making, boards, fruit bins, banker, bales, sledge, drum, herb rack, gourds, net | 80 | my own mark; no study made for these; fruit too even, net used in no room yet | c4d4af3 |
| Counters, ovens, basins, screens | 90 | the pale front of the coals is the shared fire kit's | dcad342 |
| Raft poles | 85 | my own mark: remade crooked, two forked | 97e786b |
| Masons' templates | 80 | the cut edges are small at a distance | dcad342 |
| Stone benches | 85 | one shape for every room | dcad342 |
| Cost, by docs/cost.md | 88 | furthest over 1,500: cart 4,270, pole bed 2,810, staff 2,481; gourds and fruit bins cut by a third and a fifth | this one |
| Speed of the dressing tool | 95 | nothing: all rooms in 2 minutes, goes on where it stopped | 8a148d8 |
| Studies: 5 rooms or sets | 40 | one a room at most; done for the fittings, sap-seller, inn, council hall, market home | in hand |
| Cook row | 62 | was 62: little food; a pole ends in the air | 8ff296e |
| Western elder | 64 | was 55: plain counter; scrolls alike | 8ff296e |
| Council hall | 68 | was 65: large empty floor; seats read as orange blocks | 8ff296e |
| Mason west, home and workroom | 48 | was 45: workroom only; the block looks like a fault behind the table | 8ff296e |
| Quarry bunks | 40 | was 45: posts in the way; no beds seen | 8ff296e |
| Smoke house | 55 | was 60: all orange; flat floor; no racks of food | 8ff296e |
| Tree-minders' hall | 38 | was 50: blank pier and wall cover half the view | 8ff296e |
| Low watch | 50 | was 52: one table and one drum | 8ff296e |
| Mason east | 52 | was 46: hanging too large | 8ff296e |
| Eastern elder | 62 | was 52: pillar blocks the way in | 8ff296e |
| Apothecary | 55 | was 58: shelves nearly empty | 8ff296e |
| Listening room | 58 | was 58: cloths look stiff | 8ff296e |
| Wheelwright | 60 | was 62: no tools or working clutter | 8ff296e |
| High watch | 63 | was 60: sparse and evenly lit | 8ff296e |
| Quay house | 50 | was 55: pillar in the middle of the view | 8ff296e |
| Quarry house | 48 | was 45: wide empty dirt floor | 8ff296e |
| Raft store | 30 | was 35: stair wall fills half the view; net looks flat | 8ff296e |
| Fruit return | 55 | was 45: one grey stone on everything; long bare aisle | 8ff296e |
| Cart store | 50 | was 55: post hides the cart | 8ff296e |
| Caravan house | 45 | was 40: bare plaster; empty middle | 8ff296e |
| Sap-seller | 57 | was 55: dark and crowded at the right | 8ff296e |
| Carvers' yard | 38 | was 48: dark; no work in progress seen; broken edge at the niche | 8ff296e |
| Hunters' house | 45 | was 55: post right before the camera | 8ff296e |
| Market homes | 58 | was 62: screen stands alone; bare floor | 8ff296e |
| Carvers' homes | 47 | was 55: post hides the table | 8ff296e |
| Dream lodgings | 46 | was 52: no beds or belongings seen | 8ff296e |
| Gam-Meesh's house | 46 | was 55: windows too white; bare | 8ff296e |

## Decisions made here, and why

- **Two tables of gives became one.** The branch `takeover/tsonac-interior` had its own (`uses.py`). Its locked chests, beds, counters and the proof that each give is really there are kept; the rows of `GIVES.md` stay where the two differed, since the records already follow them.
- **The way to its faces is mine, its shared check is kept.** Both had closed the same faces.
- **First views of the 11 rooms marked lowest.** One pass, one cure each where a room did not say what it is: paddles and floats on the raft store's stair wall, bellows in the smith's house, herbs and roots on the bare drying poles of the inn and Cook Row. No post, pier or stair moved, so no room changed shape.
- **The High Watch has two beds.** Two more were asked for and taken out the same hour: the count was redone and the watch is not short.
- **Pictures in the gallery carry no names.** The names that were drawn on int-42 and int-43 are gone.
- **One reader's sitting on 14 first views; five faults named, one cure each.** Cured: a shelf over the foot of the masons' stair, and with it cloaks over the stair in the smith's house and the inn, which the new check found; the raft store's gourds had no cord to be seen; the carvers' cut boards read as stone coming through them, and a carved panel stands there now; small black squares in every raised painted band. Not a fault: the grey patch beside the caravan's mat is the mat's shadow.
- **No hired companion, and two skill books.** The quarry crew's lodge gives its locked chest of shared pay. The books are in the Listening Room (Alteration) and the resin stores (Alchemy); the other five are gone from `GIVES.md`.
- **Decided on #4.** The corded and carved trees stay and are called carved or corded trees. The masons' slab is a door that locks: hung in a frame of its own, shut in its row, its slot in `draft/rooms/interactions.json`. Both its sides are in the one room, so it has no partner elsewhere.
- **The preview lied.** It drew both sides of every face, so the new second sides showed as black triangles that the game would not draw. Cured in `kits/core/roomcell/look.py`.
- **No spear rack in the Low Watch.** The held rack fits nowhere there without shutting a way.
- **Twelve kinds of small thing are no longer promised by a goods row**, since no loose piece of them exists: chalk, dice, combs, cloths and the like. The rows now name things that are held.

## Left at 90

By `docs/when-to-stop.md`. Seen, and not cured now:

- the last rims met from behind and edge on, under 0.25 m2 in any room (the hides of the smokehouse most); the High Watch has no drum beside its practice post.
- the hunters' first view has a post in it; the tree-minder's has a carved pier. Both hold a beam and stay.
- the Caravan House is dim and its goods stand behind whoever comes in.
- the Smokehouse is all one orange; the stone of walls and counters is still close to one grey in the stone rooms.
- the cart's wheel rim is plain: no joints, no iron edge.
- the cart (4,270 triangles), the pole bed (2,810) and the standard (2,481) are inside the limit of a piece and are left.

- **What each building gives the player** (24 December): `GIVES.md`. Decided from the city's people, promises and programme; nobody new, no wall moved.
- **A slit under a few square centimetres is left.** The last 8 of 1,511 faces cost longer to find than all the rest and nobody would see one.
- **Rulings:** kept in a ledger outside this repository, as `docs/rulings-ledger.md` says.
