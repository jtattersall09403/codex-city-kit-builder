# Work log of the red-clay lane

## 30 December 2026, second session

**Decisions, each with its reason**

- **Studies from our own first pictures.** Eleven, `google/nano-banana-3/edit`, one try each, 0.69 dollars in all (each price is in `studies/studies.json`). They keep our plan and angle, so each pair shows only what is poorer.
- **The skin of the clay was the cause of the shards**, in about 20 of the 24 broken pictures. How a sheet lies is now chosen by the neighbourhood of a face, corners are lit by the faces that turn less than 48 degrees, and paint is cut along its own edge. `tests/test_clay.py` holds all three.
- **The falling water is left out.** The game's own is better than sheets of ours; `USE.md` says where it goes.
- **Every hanging light has its lamp.** Rows that named a held lantern had none in the room. The clay peoples now have a pierced pot lamp, the Dunmer silk ones.
- **No metal pot in the burrow.** The study has one; `identities.json` gives the Paatru mud, reed and wet clay, so a clay pot hangs there.
- **The kiln's run glaze became dark scorched clay.** Three rounds of glaze read as cloth or snake skin; the study's belt of colour is made with tint on the coiled wall.
- **The stone hall has round piers** where the first one had plain walls, from the study.
- **The hill's leaning porch is gone.** It hid the best house and read as a slab. Three stores with limed arches are cut in the foot of the hill in its place, and four under the stair of the lake wall.
- **The broken dome is an eel smokehouse.** Empty, it read as a black hole. It has a pit, coals and a rack.
- **The Stormhold cliff is made of beds and joints** (`border_foot.beds`), not of one rounded mass: that read as a shell of flat triangles.
- **Small pots, bowls and hung bunches are things a player takes** (`kits/red-clay-mound/takes.py`, eleven rows in `items.json`). They are placed one by one, where a potter would put them, as rows with `item` in `room.json` and `refs.jsonl`. A `goods` row would have left the potters' own shelves bare until the game fills them, and what stands on a kiln shelf is this kit's own ware. What the households own besides stays in `goods` rows.
- **What stays part of the building:** the store jars (60 to 90 cm, too big to carry), the jars half buried in the silt, the heaps of broken ware, the cloth and yarn over poles, the hides laced up to dry, the pot on its cord over the Paatru fire, the shells pressed into the counters.
- **Water is a list, `water.json`, 13 rows.** The kit builds the cleft, the basins, the vats and the ledges.
- **No picture is judged by its light, sky, haze or water** (the owner, 30 December). Nothing in a scene was lit to look like its study.
- **Trees, ferns and grass in `plants.json` belong to the show** (`setting` marks the trees). A place gets the game's own.
- `goods.py`'s additions are folded into one table, `goods.json`.
- Four sheets went into the shared library: `stains.stains`, `plaster.coiled`, `masonry.curled`, `glass.silk`.

**A test that failed on main before this lane** (`test_a_bed_is_got_into_from_the_floor_it_stands_on`) was cured on main the same day; it passes here.

**Rounds against the studies** are in `studies/studies.json`, one line each, with the last pair in `cities/show-red-clay/progress/pairs/`.

## 30 December 2026, third session

- **The eight rooms were empty shells and are now lived in.** `living.py` and eight more things a player can take (`takes.py`). The furniture that is the game's own stays plain in our pictures.
- **Books are the game's own, by title** (`goods.json`): Ancestors and the Dunmer, the Emperor's Guide, The House of Troubles in the stone hall; Cuisine of the Murkmire with the herb woman. A book belongs to somebody who would read it, so the burrow and the kiln have none.
- **No new study was made after the owner's word on the evening of the 30th.** The eleven we have are the bar. None is shared between two rooms: every scene and every room has one of its own, the burrow two.
- **The plaster was painted three times.** Fine grain read as stamped, sweeps as smears; the third, a calm coat with a few real cracks, is the one that stays.
- **The lake shore's drying net and fish frame are ours.** The held ones stand in our pictures as a heap of thick rope and a white board.
- **What a mark cannot do:** run glaze as cut-out drips read as stencils in the kiln. The dark runs are in the tint of the coiled wall.
