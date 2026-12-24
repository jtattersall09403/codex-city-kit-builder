# Tsonac's rooms: where they stand

This file covers the insides only. `cities/tsonac/STATUS.md` belongs to the outside.

## Built

- 27 rooms, one for every building a player can enter, with all 30 doorways paired. They are fitted to the exterior's `buildings.json` at 0a171e7.
- Shells, floors, stairs, windows, roof wells and fixed fittings. Collision, room bounds, light places and reserved spots for the furnishing.
- Every need `PROGRAMME.md` gives to a room, and whose each bed is, written in each `room.json`.
- The council hall, the old foundations below it, and the masons' cut in two states, open and closed.
- Soot at each hearth, carved piers, painted bands and bound posts.
- All rooms furnished from their own code: `furnish.py` holds the Sap-Seller and the elder's house. The other 25 are in `furnish_more.py`. All 27 are exported furnished, by the owner's word of 23 December.
- The trades' own fittings, in `fittings.py`: looms, record cords, hide frames, cart wheels, masons' templates, half carved stones, drying trays, raft poles, vats, a grinding stone and smoked hides. The furnishing table of held pieces has none of these, and they tell one trade from another. Each uses sheets the rooms already carry.
- Eight beds of our own, whole with their bedding (`beds.py`): pegged, lashed, stepped and stone frames. 51 stand in the rooms, all on the floor a person walks on, and no room has two alike side by side. The words for them are in `kits/core/furnish/made/tsonac.json`.
- What the room studies showed was missing: cloths and seat pads on the council's stone seats, the four quarters' staffs, a cradle, and boards hung on cords with folded weaving.
- A second layer of stores, hangings, mats and goods in every room. `dress.py` holds what each household would own and why. It finds each thing a place that passes the whole furnishing check, and writes the result to `dressing.json`, which can then be edited by hand.
- Loose items: a `goods` row on every top people would use, with what lies there. The items are always the game's own.
- Every hearth, fire bowl and lamp is a row of `fires` (`docs/fire-kit.md`). The kit models the fixture and leaves its bed bare.

## Checked

- `tests/test_tsonac_rooms.py`: every door has its room; every room can be walked; the furnishing rules are met; no spot is reached by more than 5 lights, fires included; no piece is over budget; every face is turned to the player.
- `interior/intake.py`: the mod's own intake reads all 27 rooms with their doors.
- The cost of each room is in [BUDGET.md](BUDGET.md).

Nothing has been loaded in the game.

## Remains

- The Dream Lodgings sleeps three, not four: its fourth sleeper had an upper bunk nobody could climb to.
- Pictures are still compared with the studies. Faults seen are written in `progress/gallery/captions.jsonl`.
- Fourteen lamps burn without lighting anything, because five lights already reach those spots. Each says so in its row (`light: false`, `why`).
- The Raft Store's east window is 2.2 m wide outside and 1.5 m inside, because the loft and its stair meet that wall.
- Answers needed on #4: whether the small carved and corded tree may stay; whether the masons' slab is exported as a door that locks.
- Proof of the furnished rooms on the game's real shapes, which skyrim-argonia runs. Its intake lays the loose items: always held ones, from the `goods` rows.

## What is ours and not the shared recipe's, and why

- The `slab` sheet (dressed stone with worn arrises) and the `rock` sheet of the old foundations: the shared recipes did not give this city's stone.
- Timber members, modelled with their own chamfers and cord bindings, and the few modelled rubble stones at openings and corners.
- Openings and gables, which follow the exterior's stepped lintels and lattice.

## Not possible here, without the game's files

- Judging light, brightness and frame time in the game.
- Seeing the rooms with the game's own furniture and loose things. The pictures show plain stand-ins (`standins.py`), which are never exported.
- Placing the Hist's root at the masons' cut. Its place is marked and left bare.

## Sources

The stone, wood and plaster grain comes from Poly Haven textures, CC0, listed in `kits/core/sheets/sources.json`. Stone, plaster and timber are painted by the shared recipes with the settings in `paint.py`. The carving, painted bands and weaving are drawn by code.
- After a maker or a room changes, run `python cities/tsonac/interior/backs.py --on`: it draws the second side of what a walker meets from behind (`backs.json`). A test fails otherwise.
- `GIVES.md` says what each building gives the player; `gives.py` is its source.
