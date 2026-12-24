# Tsonac's rooms: work log

Kept by the session that builds the rooms (`build/tsonac-interior`). Each row is judged against the 90 per cent level: reads right to a stranger, walkable, lit, furnished to Skyrim's fullness, passes the checks.

Whole rooms have no marks any more. Each has one clean picture, read by a reader who is told nothing but the kind of place, and `cities/tsonac/draft/seen.json` holds every picture, what the reader said and what was done about it. `python tools/handover.py check tsonac` counts them: nothing broken, and two in three read as good. The marks for made pieces are my own.

Readings on 24 December: 3 of 27 good at the first, 11 at the second, 22 at the third, 24 at the fourth. Each reader saw only the pictures drawn again since the last. Nothing is broken; three are basic: Low Watch, Mason West's workroom and the Wheelwright. After the fourth reading the screens of the Dream Lodgings were set back from their step and a hanging shelf moved clear of one; its picture was drawn again and not read again.

| Item | Per cent | What is missing to reach 90 | Commit |
| --- | --- | --- | --- |
| Paired doors, collision, bounds | 95 | nothing; until 24 December each leaf hung half off its opening, found by the lead's intake, now tested | d7bae9b |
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
| Room shells, all 27 | 90 | deep reveals laid in courses, stair treads with an edge, wedges and chisel strokes on the blocks, glass with uneven grime; the readings above speak for them | this commit |
| Lights and fires | 90 | charred split logs, coals and ash; the smokehouse is lit by its pits and stays orange at the middle | this commit |
| Studies: 5 rooms or sets | 90 | the lead's rule of 24 December: only where a reader calls a part basic; none is owed | - |
| Trade pieces: still, cart, wheel in the making, boards, fruit bins, banker, bales, sledge, drum, herb rack, gourds, net | 90 | fruit varied, with stalks and leaves; the net is in no room and is not owed | this commit |
| Counters, ovens, basins, screens | 90 | the pale front of the coals is the shared fire kit's | dcad342 |
| Raft poles | 85 | my own mark: remade crooked, two forked | 97e786b |
| Masons' templates | 80 | the cut edges are small at a distance | dcad342 |
| Stone benches | 85 | one shape for every room | dcad342 |
| Cost, by docs/cost.md | 88 | furthest over 1,500: cart 4,270, pole bed 2,810, staff 2,481; gourds and fruit bins cut by a third and a fifth | this one |
| Speed of the dressing tool | 95 | nothing: all rooms in 2 minutes, goes on where it stopped | 8a148d8 |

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
- **A weapon rack in the Low Watch.** It fits beside the table; earlier only the wall by the door was tried.
- **The pot of the western elder hangs under a tripod**, in an iron cradle over its own fire.
- **Things that cut into fittings were looked for in every room.** The shared check does not see a hung thing behind another. Found and moved: a shelf in front of the carvers' border templates, the big hide frames of the smokehouse (through a post) and of the hunters (into the hanging skins, taken out), a wheel against the wheelwright's bed, firewood in the sap-seller's oven, a bunch of roots in the caravan house's cord map.
- **A guest's bed has its blanket spread over the foot.** The folded stack that lay there read as books.
- **`backs.py` no longer wipes one room's closed faces when another room shares the model.**
- **Twelve kinds of small thing are no longer promised by a goods row**, since no loose piece of them exists: chalk, dice, combs, cloths and the like. The rows now name things that are held.

## Left at 90

From the last reading:

- Low Watch: the weapon rack stands close beside the drum; no other wall takes it without shutting a way.
- Mason West: few chips and little dust on the workroom floor. The room is the workshop; the family lives on the floor above.
- Wheelwright: few shavings on the floor; its street counter sells bows and arrows, as the room's text says.
- What the reader says of cloaks on pegs, hanging baskets, woven panels, herb bundles, tool pots and doors is about the preview's drawings of pieces the game already has. None of them is exported.
- Under the middle of their kind for floor covered, and over the barest tenth: Smokehouse 18 of 24, Hunters 24 of 28, Carvers' Homes 23 of 28, Mason West 23 of 28, council hall 14 of 16.

By `docs/when-to-stop.md`. Seen, and not cured now:

- the last rims met from behind and edge on, under 0.25 m2 in any room (the hides of the smokehouse most); the High Watch has no drum beside its practice post.
- the hunters' first view has a post in it; the tree-minder's has a carved pier. Both hold a beam and stay.
- the cart (4,270 triangles), the pole bed (2,810) and the standard (2,481) are inside the limit of a piece and are left.

- **What each building gives the player** (24 December): `GIVES.md`. Decided from the city's people, promises and programme; nobody new, no wall moved.
- **A slit under a few square centimetres is left.** The last 8 of 1,511 faces cost longer to find than all the rest and nobody would see one.
- **Rulings:** kept in a ledger outside this repository, as `docs/rulings-ledger.md` says.
