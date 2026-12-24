At 90 or over: 0 of 15

# Work log of the shared pieces

Brief: `docs/briefs/shared-pieces.md`. Branch `build/shared-pieces`. The code is `kits/core/lite/wares.py`, `works.py`, `rooms.py` and
`kits/core/sheets/goods.py`; the pictures are made by `tools/shared_proof.py`; what to call is in `docs/light-kit.md`, section 5.

| Piece | Taken from | Per cent | What is left |
| --- | --- | --- | --- |
| cloth | Thorn's awnings, Highwater's stock | 80 | the reading |
| mat | Highwater, the fort | 80 | the reading |
| canopy | Thorn's cloth on Tsonac's yard posts | 80 | the reading |
| screen | the fort's carpentry | 80 | the reading |
| lantern | Gideon's cage, Thorn's box, Tsonac's gourd, Ysan's bowl | 80 | the reading |
| basket | Thorn's market | 80 | the reading |
| jar | Thorn's market | 80 | the reading |
| sack | Thorn's market | 80 | the reading |
| crate | Thorn's market | 80 | the reading |
| barrel | Thorn's market | 80 | the reading |
| pile | Thorn's market | 80 | the reading |
| boat | Thorn's loft, the fort's lapped skiff | 80 | the reading |
| jetty | the fort's river | 80 | the reading |
| ladder | the fort, Tsonac's rooms | 80 | the reading |
| stairs | Thorn's rooms, as they stand | 80 | the reading |

## Decided, and why

- **Nothing the game already has is made again.** `kits/core/furnish/table.json` lists a shut crate and barrel, a tied sack, an empty basket and a plain pot. So a basket, sack, crate or barrel here has to be told what fills it, `jar` is the people's own ware, and `pile` is a stack nobody carries off.
- **One new sheet, `sheets/goods.py`.** The library had no pottery, no sacking and no heaped goods. It is Thorn's painter with its colours as settings. Boards, wicker, rope, iron, cloth and glass come from the sheets the library has; none is painted a second way.
- **`rooms.py` is `build/thorn-interior`'s file, byte for byte**, headroom check and all, so that branch merges without a conflict.
- **A sheet is an argument, never a name in the code.** `tests/test_shared_pieces.py` calls every piece with the sheets of eight places and fails if any other sheet gets in.
- **Finished places are not pointed at these.** The brief says so; they look as they were handed over.
- **Left to each place:** the counter under a canopy, a boat's mast and cargo, the stone foot of a lamp post, every colour.
- **A round lashing for round posts, `craft.bind`.** The square sleeve of `craft.turns` stands off a pole and shows a gap at its corners.
- **`ironwork.ring` was inside out** and is turned round at its source: the game would have drawn only the far inner side of each drop ring. A place gets the cure when it next exports; its shape and sheet are the same.
- **A canopy, a boat, a big pile and a jetty are over 1,500 triangles** (at most 3,140). They are whole built things of several metres, under the 6,000 limit of `docs/cost.md`, on one to three sheets.
- **Pictures were made with Python 3.13 and Blender 5.1**, which is what this machine could install; the repository names 3.12 and 4.3. The code uses nothing that is new in them.
- **The solved library came to main while this was being built, so my own mats, boards and weave went into it.** `cover.mat_over` lays a mat over any outline, `cover.boards_over` boards over any outline, and the woven screen is `cover.wattle` with broken withies; `wares` and `works` call them. The slit at the top of each withy, which let the light through, is shut at its source.
- **Every function has its row in `kits/core/solved.json`.** I read the fifteen build branches with the new rows: none of them lays pottery, sacking or heaped goods by hand, so no place's check newly fails.
