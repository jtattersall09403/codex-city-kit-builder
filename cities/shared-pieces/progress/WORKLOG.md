At 90 or over: 10 of 15

# Work log of the shared pieces

Brief: `docs/briefs/shared-pieces.md`. Branch `build/shared-pieces`. The code is `kits/core/lite/wares.py`, `works.py`, `rooms.py` and
`kits/core/sheets/goods.py`; the pictures are made by `tools/shared_proof.py`; what to call is in `docs/light-kit.md`, section 5.

| Piece | Taken from | Per cent | Left |
| --- | --- | --- | --- |
| cloth | Thorn's awnings, Highwater's stock | 90 | the plain tops show no weave: that is the cloth sheet's, not this call's |
| mat | Highwater, the fort | 90 | hangs flat between its loops |
| canopy | Thorn's cloth on Tsonac's yard posts | 90 | the feet stand on the paving; a place gives them their pads |
| screen | the fort's carpentry | 90 | the cane rails are not bound at every crossing |
| lantern | Gideon's cage, Thorn's box, Tsonac's gourd, Ysan's bowl | 90 | the rings are ten sided |
| basket | Thorn's market | 85 | the fruit are eight sided with no stalks, and the painted mound shows between them |
| jar | Thorn's market | 90 | the handles turn in straight pieces |
| sack | Thorn's market | 85 | the same mound, worst under the salt; the leaves are plain kites; no side seam |
| crate | Thorn's market | 85 | the same mound; no nail heads on the battens |
| barrel | Thorn's market | 85 | the same mound; the hoops have no rivet |
| pile | Thorn's market | 85 | the bottoms are crisp as paper, with no stitched seam |
| boat | Thorn's loft, the fort's lapped skiff | 90 | no weed at the waterline |
| jetty | the fort's river | 90 | no nail heads; little weed on the piles |
| ladder | the fort, Tsonac's rooms | 90 | the rungs are evenly clean |
| stairs | Thorn's rooms, as they stand | 90 | nothing under the post feet |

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
- **The heaps have real goods on them now.** Thorn's were a picture laid on a dome, and the stranger read them so four times over. Each heap's sheet has six skins beside it, and `wares.heap` stands up to 44 fruit, eggs, roots or 88 leaves on the mound at 16 or 8 triangles each. A grain or a powder is the mound alone. Thorn keeps its own as it is.
- **`Mesh.grid` can face the other way along the same cuts (`back=True`).** `flip` cuts each panel along its other diagonal, and the two skins of a boat crossed at the stem. Every other caller is as it was.
- **Two flights of a stair share one post at their turn,** as tall as the higher rail needs. Before, the upper rail ended in the air beside it.
- **Eight pictures were cured and five of them twice.** The second time was for the barrel, whose joints still let goods through at the rim, and broken is always cured. The other four had the same mound, basket handle or sack neck at fault, so they were drawn with it. The reader finds nothing broken now, and still calls those five basic: they stand at 85. The brief allows no further round, so it stops here. **What would lift them:** a darker picture for the mound, or more goods on it (about 20 triangles each), and a seam row on the sacking.
- **The barrel's lining was carried up to the rim after its last reading.** A fleck of the goods still showed in a joint; its picture is the one the stranger read.
- **Tests that fail here fail on `main` too:** the ones that need `uvpack`, `consolidate` or `stock_trace`, and `test_city_libraries` on Thorn's workshop list.
