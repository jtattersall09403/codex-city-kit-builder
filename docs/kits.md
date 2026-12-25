# Every kit, and what they share

*Written by `python tools/register.py page` from `kits/register.json` and from each branch. Change those, not this page.*

A kit is one set of parts that builds a place, a family of places, their furnishing or their roads. Before you start one, or make anything for one, read what is already shared here. Then follow "Starting a kit" in [the light kit](light-kit.md).

## What is shared, and how far

| Level | What it covers | Rule |
| --- | --- | --- |
| a. Code | Mesh, model writer, sheet packer, corner shade, collision, viewer: `kits/core/lite` | Every kit uses it. A second copy fails the check |
| b. Recipes | Timber, stone, plaster, metal, straw and rope, tiles, glass, cloth, leaves: `kits/core/sheets` | Every kit uses them with its own settings, so no two walls match |
| b. Solved coverings | Thatch, reed walls, mats, wattle, boards, shingles, rope, moss and the rest of [solved materials](solved-materials.md): one call each | Call it first, for every surface. A covering laid by hand fails the check |
| c. Methods | Joinery, cranes and gear, roofs, openings, rooms, weather: `kits/core/lite` and [materials and methods](materials-and-methods.md) | Call the shared method; the piece you make with it is your own |
| d. Family | Parts shared inside one family of kits | Only by the kits of that family |
| e. Own | What gives a place its outline and character | Never used by another kit. The check fails if it is |
| f. Held | Pieces of Skyrim and of the mods we depend on | Used as they are. Every Hist tree and every loose thing a player takes is held, never made |

## Families of buildings

| Kit | Look | State | Places | Its own |
| --- | --- | --- | --- | --- |
| ![Imperial frontier (the Gideon kit)](images/kits/imperial-frontier.jpg)<br>**Imperial frontier (the Gideon kit)** | Brick, ashlar and ochre plaster patched with reed; drains everywhere; an Argonian water district leaning on the walls | taken in | 48 | an Imperial city that has given up on the marsh |
| ![Argonian stilt and reed](images/kits/argonian-stilt-reed.jpg)<br>**Argonian stilt and reed** | Reed and thatch houses on tall stilts, joined by plank walks, ladders and boats at three heights | planned | 69 | a town that is never on the ground |
| ![Red-clay mound](images/kits/red-clay-mound.jpg)<br>**Red-clay mound** | Red clay houses shaped out of terraced mounds, bright against the green marsh | planned | 19 | buildings made from the ground they stand on |
| ![Xanmeer stone](images/kits/xanmeer-stone.jpg)<br>**Xanmeer stone** | Stepped pyramids and terraces of pale weathered stone with carved bands, moss and creepers | in work, `build/tsonac-exterior` | 19 | stepped pyramids that the Argonians built themselves |
| ![Kothringi stone](images/kits/kothringi-stone.jpg)<br>**Kothringi stone** | Round fieldstone towers, rings and ship halls hung with chimes | planned | 19 | a ruined town that is an instrument |
| ![Lilmothiit den](images/kits/lilmothiit-den.jpg)<br>**Lilmothiit den** | Low turf domes, spirals and leaf roofs over dug warrens | planned | 10 | rooms for a people smaller than the player |
| ![Root and Sap (the Root-Roads)](images/kits/root-and-sap.jpg)<br>**Root and Sap (the Root-Roads)** | Living and dead root tunnels, root arches and knots, amber sap | planned | 13 | a dungeon that is alive |
| ![Drowned Xanmeer](images/kits/drowned-xanmeer.jpg)<br>**Drowned Xanmeer** | Xanmeer halls under water, with stairs going down into the dark and rooms of trapped air | planned | 8 | a dungeon that is mostly swum |
| ![Kothringi Deep](images/kits/kothringi-deep.jpg)<br>**Kothringi Deep** | Fieldstone galleries wrapped round older white Ayleid halls, cairn vaults glittering with beads | planned | 8 | the building of two peoples in one wall |
| ![Imperial Workings](images/kits/imperial-workings.jpg)<br>**Imperial Workings** | Timbered mine drifts, brick vaults and cells with roots and water breaking in | planned | 20 | Imperial work losing to the marsh as you watch |
| ![Wild Deep](images/kits/wild-deep.jpg)<br>**Wild Deep** | Sinkholes, underground rivers, root cliffs, glowing fungus and fire veins | planned | 25 | a jungle under the ground, not grey rock |
| ![Spore Tree](images/kits/spore-tree.jpg)<br>**Spore Tree** | Halls and shelf stairs inside a tree as tall as a hill | planned | 1: outpost-2-m96 | a living tree that lets people in |
| ![Woven reed](images/kits/woven-reed.jpg)<br>**Woven reed** | Thatch over bent poles in domes, humps, cones and tunnels; open screens | planned | 28 | buildings as large as a hall and as light as a basket |
| ![Canopy and hung rooms](images/kits/canopy.jpg)<br>**Canopy and hung rooms** | Decks in the crowns of trees, hung ball and basket rooms, rope bridges, stick nests | planned | 13 | a village with nothing on the ground |
| ![Floating villages](images/kits/floating.jpg)<br>**Floating villages** | Rafts of reed and timber houses, rice beds and painted screens, lying still on the water | planned | 12 | a village that floats |
| ![Wreck timber](images/kits/wreck-timber.jpg)<br>**Wreck timber** | Upturned hulls, ship sterns and ribs lived in as houses, patched with sailcloth and reed | planned | 26 | houses that were ships |
| ![Velothi stone](images/kits/velothi-stone.jpg)<br>**Velothi stone** | Black stone keeps, stepped domes, scalloped tops and buttresses, whole and fallen | planned | 12 | twelve black ruins of twelve plans |
| ![Ayleid white stone](images/kits/ayleid-white.jpg)<br>**Ayleid white stone** | White arches, broken colonnades, curved seats and light wells | planned | 9 | an amphitheatre and a sunken court in white stone |

## Cities

| Kit | Look | State | Places | Cost, measured |
| --- | --- | --- | --- | --- |
| ![Gideon](images/kits/gideon.jpg)<br>**Gideon** | A walled Imperial river city of brick, ochre plaster and pale ashlar, with a harbour, an arena and a reed water district | taken in | 1: gideon | in the game, after our cut, at e1af918: 1.65 million triangles in the heaviest 25 cells, limit 1.6 million; 62 street blocks |
| **Giovesse** | An Imperial castle over its own hamlet and undercroft, half fallen on one side | taken in | 1: giovesse | counted with Gideon |
| **Gideon South Watch** | A leaning signal tower on its own landing, with a cellar under it | taken in | 1: gideon | counted with Gideon |
| ![Tsonac, outside](images/kits/tsonac.jpg)<br>**Tsonac, outside** | Terraces of pale mossy stone climbing to a stepped pyramid, red and green carved bands, creepers and a carvers’ quay | exported, `build/tsonac-exterior` | 1: tsonac | in the game, with its rooms' dressing outdoors: 585,860 triangles, 137 shapes in the heaviest 25 cells, limit 700,000 |
| **Tsonac, inside** | Stone rooms with carved bands, light wells and smoked ceilings, floors worn by feet and water | in work, `build/tsonac-interior` | 1: tsonac | 734 to 6,711 triangles and 31 to 251 draws a room, 17 sheets of 49 MB |
| ![Thorn, outside](images/kits/thorn.jpg)<br>**Thorn, outside** | A pale walled harbour city climbing to gilded towers, with flared red and blue roofs, banners, covered streets and a reed stilt row, under a hill fort | exported, `build/thorn-exterior` | 2: thorn, fort-thornmoth | 381,104 triangles, 1,681 draws and 24 sheets in the heaviest 25 cells without plants; 487,337 triangles in all |
| **Thorn, inside** | Limewashed rooms with dark red timber, bronze lamps, fretwork screens and woven reed | in work, `build/thorn-interior` | 2: thorn, fort-thornmoth |  |
| **Ysan** | A stone giant lying on the shore with a landing round it: his head and hand are rooms, a last arch and its scaffold stand over him | in work, `build/ysan` | 1: ysan |  |
| **Highwater** | A lake's lilies left standing in the air: nine great leaves on stalks, joined by planks, with moss hanging under them and one flower | in work, `build/highwater` | 1: outpost-m11-m63 | 71,114 triangles, 75 draws outside; flower 4,329, floating house 5,110, cavern 11,592 |
| **Teel-Fen** | A line of crooked figures of living root goes out from a young tree and an egg of root, worse and worse, to a hollow beast by the water | in work, `build/teel-fen` | 1: outpost-m13-m65 |  |
| **Fort Thornmoth** | A broken crown of four unlike tiled towers over battlements on a river bluff, mended in reed by the Argonians who hold it | in work, `build/fort-thornmoth` | 1: fort-thornmoth | 148,733 triangles, 66 draws and 12 sheets in the heaviest 25 cells; four room shells (five rooms), no sheet more |

## Furnishing and dressing

| Kit | Look | State | Places | Cost, measured |
| --- | --- | --- | --- | --- |
| **Room furnishing** | Held furniture and goods set out as level designers set them out, with made pieces for what nobody has | in work | 0 |  |
| ![Town ware](images/kits/ware.jpg)<br>**Town ware** | Plain oak, clay and wicker furniture and kitchen goods for the houses of the Gideon frontier | in work | 1: gideon | 36 pieces of 36 to 2,500 triangles |
| **Outdoor and half-open dressing** | Yards, quays, markets, arcades and stalls dressed for the people who use them | in work | 0 |  |
| **Posed bodies** | The still body of a dead person, posed from the held body and clothes of their own people, for a place whose story has one | in work | 1: outpost-m13-m65 |  |
| ![The pieces rooms and streets still lack](images/kits/dressing.jpg)<br>**The pieces rooms and streets still lack** | Narrow furniture, fixed sets and trade shelves in four makes: Argonian, marsh Imperial, Dunmer, and poor and patched | taken in, `build/dressing` | 0 | 465,254 triangles in 332 models, 70 to 3,822 a piece, most of them 600 to 2,000; one sheet each, four sheets of 1024 in all |
| ![The pieces every place needs](images/shared/lantern.jpg)<br>**The pieces every place needs** | Awning, canopy, screen, lantern, full baskets, jars, sacks, crates and barrels, boat, jetty, ladder and stair: one call each, in the caller's own sheets, colours and measures | taken in, `build/shared-pieces` | 0 | measured: baskets, jars, sacks, crates and barrels 320 to 1,480 triangles, the goods on them one by one; cloth and mats 240 to 630; lanterns 420 to 1,070; screens 810 to 1,660; ladders and stairs 290 to 1,340; piles 820 to 1,910; canopies 1,540 to 2,660; boats 1,670 to 1,960; jetties 2,370 to 3,140 for 7 to 9 m; one to three sheets each, all the caller's own |

## Roads and bridges

| Kit | Look | State | Places | Cost, measured |
| --- | --- | --- | --- | --- |
| ![Imperial roads and bridges](images/kits/roads.jpg)<br>**Imperial roads and bridges** | Set stones, kerbs, low walls and causeway spans, more broken the further they are from a living Imperial town | taken in | 0 | 8,147 models, one for each stretch of road; their triangles are still to be counted |
| **Tracks, boardwalks and root roads** | Trodden mud, planks on posts and living root, by whoever made the road | planned | 0 |  |

## Rocks and cliffs

Any place may use these. Look here first. Make a new one only where none looks right for the country, by Skyrim's methods (`kits/core/lite/rock.py` sculpts one in a second), and add its row the same day.

| Kit | Look | Pieces | Cost, measured | Used by | How to take it |
| --- | --- | --- | --- | --- | --- |
| ![Thornmoth river bluff rock](images/kits/thornmoth-rocks.jpg)<br>**Thornmoth river bluff rock** | Grey-green bedded outcrops that break out of a turf hill, with worn tops, split ledges and moss; fallen blocks, slabs, boulders and heaps to lie under them; one leaning marker stone | 7: outcrop (6.6 m long), ledge (5 m), block, slab, boulder, heap, marker stone | 61 to 249 triangles a rock, one shape each, all on the fort's `rock` sheet | fort-thornmoth | In a kit: the seven shapes are the lines of `stones()` in rocks.py, by `carve` in kits/core/lite/rock.py with the seeds and beds given there. Every carved face is kept, so a piece may be turned and sunk any way. They are drawn up to 1.3 times their size. |
| ![Tsonac river and hill rock](images/kits/tsonac-rocks.jpg)<br>**Tsonac river and hill rock** | Grey-brown bedded stone with split joints and moss on every top: rounded boulders for a river bank, ledged crags for a hill, one face sawn in steps by quarrymen | 10 outside: cobble, three boulders, split block, ledge, two crags, a face 10 m wide and 6.7 m high, a quarried face; and 5 wall panels of cut rock for a room, 64 to 256 units wide | 258 to 1,500 triangles a rock, one shape each; 64 to 250 a wall panel; one sheet of 2,048 (rock.dds and rock_n.dds, 8.4 MB) | tsonac | In the game now: place the pieces by their ids in skyrim-argonia (`python -m tools.newworld.place_designs register tsonac-rocks` lists them). In a kit: the ten shapes are ten lines of ts_rocks.py. For another country's rock call `carve` in kits/core/lite/rock.py with its own wear, beds, joints and moss, and `rock` in kits/core/sheets/stone.py for its sheet. |

## What each kit takes, read from its code

| Kit | a. Code it uses | a. Copies still its own | b. Recipes it uses | c. Methods it uses | Still makes for itself |
| --- | --- | --- | --- | --- | --- |
| Imperial frontier (the Gideon kit) | collide | none | none | none | cloth (3); fibre (4); leaves (6); relief (1); stone (8); tiles (2); timber (2); gear (5); joinery (6); openings (3); roofs (6); weather (1) |
| Gideon | none | shade | none | none | nothing |
| Tsonac, outside | dds, mesh, nif | mesh, shade, viewer | field, leaf, masonry, metal, trim, wood | climber, craft, faces, fire, hoist | cloth (4); fibre (1); glass (1); leaves (3); noise (1); stone (4); tiles (2); timber (2); gear (1); joinery (2); openings (1); roofs (1); weather (2) |
| Tsonac, inside | dds, nif | viewer | field, glass, masonry, metal, trim, wood | faces, fire, weather | stone (1); tiles (1); timber (1); gear (1); joinery (1); openings (1); roofs (1) |
| Thorn, outside | collide, dds, mesh, nif, shade, show | none | cloth, fibre, field, leaf, masonry, metal, plaster, roof, stone, wood | climber, craft, faces, fire, hoist, leaves, parts, plants, rock, unseen | cloth (1); metal (1); noise (2); relief (1); timber (2); gear (1); joinery (2); weather (1) |
| Thorn, inside | dds, inside, mesh, nif, show | none | glass, masonry, metal, plaster, stone, wood | faces, fire, parts, rooms | cloth (2); fibre (3); glass (1); noise (1); stone (1); timber (3); joinery (1); openings (1) |
| Ysan | dds, inside, mesh, nif, show | none | cloth, fibre, field | cover, craft, plants | cloth (2); noise (2); plaster (1); stone (1); timber (4); gear (1); joinery (2); openings (1) |
| Highwater | collide, dds, inside, mesh, nif, show | none | cliff, fibre, field | craft, faces, rock, walked | stone (1); timber (1); weather (1) |
| Teel-Fen | dds, inside, mesh, nif, shade, show | none | none | faces, weather | joinery (1); roofs (1) |
| Thornmoth river bluff rock | none | none | none | rock | nothing |
| Tsonac river and hill rock | none | none | none | none | nothing |
| Fort Thornmoth | collide, dds, inside, mesh, nif, shade, show | none | fibre, field, masonry, metal, stone, wood | climber, cost, craft, faces, fire, hoist, ironwork, leaves, parts, plants, rock, unseen | cloth (1); leaves (1); metal (1); noise (1); stone (1); timber (1); joinery (2); openings (2); roofs (1); weather (1) |
| The pieces rooms and streets still lack | dds, inside, mesh, nif, shade | none | fibre, field, masonry, metal, plaster, wood | craft | cloth (1); fibre (2); timber (2); openings (3) |
| The pieces every place needs | none | none | cloth, goods | none | fibre (1); joinery (1) |

The last column counts functions whose names say they do a job a shared file does. `python tools/register.py uptake <kit>` lists them with their lines and the file to use.

## What is each kit's own, and never used elsewhere

* **Gideon**: its cranes and boats; the carved lotus arch and water spouts of the castle gate; the arena; the East Bridge; its 21 sign emblems and banners.
* **Giovesse**: the breached keep and its undercroft.
* **Gideon South Watch**: the lean of the tower and its bell.
* **Tsonac, outside**: the wave and glyph carving; the twelve carved months; the masons’ crane; the great steps and the council entrance.
* **Tsonac, inside**: the carved room bands and corner heads; the forge vault.
* **Thorn, outside**: the flared roofs and their fins; the merchants’ hall; the covered streets; the reed stilt row; the harbour crane whose jib is a pointed arch laid on its side; the Saltrice Queen; the hall of dark carved stone on the quay.
* **Thorn, inside**: the fretwork screens; the bronze lamps; the house signs.
* **Room furnishing**: the arrangement of each room, written for that household.
* **Town ware**: its turned legs and hooped barrels, in the houses’ own oak.
* **Outdoor and half-open dressing**: the use of each yard, quay and stall.
* **Imperial roads and bridges**: the wear along each road.
* **Tracks, boardwalks and root roads**: the maker of each road shows in how it is made.
* **Ysan**: the giant, his head and his hand.
* **Highwater**: the leaves in the air and the flower.
* **Teel-Fen**: the figures, the egg and the beast.
* **Posed bodies**: each pose, made for its one story.
* **Fort Thornmoth**: the bluff's outcrops and the river stair; the four towers, one broken and roofed as a reed hive; the covered wall walk on struts; the low vault on red ribs, mended with poles and reed; the Legion furniture cut down and laced with reed.
* **The pieces rooms and streets still lack**: its own shapes only; the made furniture of each city stays that city's.
* **The pieces every place needs**: nothing: it is everybody's; the counter, the rig, the lamp foot and the colours are each place's own.
