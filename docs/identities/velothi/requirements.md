# What the places ask of the Velothi kit

*Written by `python cities/show-velothi/requirements.py`. Change that, not this page.*

Read from all 18 records of [places.md](places.md). Coldbrine Mine is built already and is left out, so 17 places are counted.

## Parts

| Part | Places | Which | Where it comes from | Shown in | How |
| --- | --- | --- | --- | --- | --- |
| **Building, outside** | | | | | |
| Black tower in storeys that taper by one step, three to nine storeys high | 8 | Bala Karag, Balormaak, Kaochalit, Kornakim, Vorannuhl, Ald Sethan, Andalas Manor, Yina | make | High doors, Sea tombs, Silk courts | `tower.stack`: one series of storeys; a small tower is the upper part of a great one |
| Storey faces: plain, blind arch, slit, window, door, niche | 12 | Bala Karag, Balormaak, Kaochalit, Kornakim, Vorannuhl, Ald Sethan, Andalas Manor, Yina, Virtluush, Dralas Tomb, Maren Tomb, Tenmal | make | High doors, Sea tombs, Silk courts, Ash street | a letter for each side of a storey |
| Claw buttress at a corner or on a wall | 10 | Bala Karag, Balormaak, Kaochalit, Kornakim, Vorannuhl, Ald Sethan, Andalas Manor, Virtluush, Ovezza, Tenmal | make | High doors, Sea tombs, Silk courts | `tower.claw`, foot, run and hooked tip |
| Tower heads: stepped dome under claws, scalloped terrace, unfinished with stacked stone, fallen in | 7 | Bala Karag, Balormaak, Kaochalit, Kornakim, Vorannuhl, Ald Sethan, Andalas Manor | make | High doors, Sea tombs, Silk courts | `tower.head` |
| Egg-headed doorway with carved surround and bronze door | 15 | Bala Karag, Balormaak, Kaochalit, Kornakim, Ovezza, Tenmal, Vorannuhl, Dralas Tomb, Andalas Manor, Ald Sethan, Maren Tomb, Virtluush, Kharraluhl, Tselan, Luntoc | make | High doors, Sea tombs, Ash street, Silk courts | one opening shape in four widths; one leaf |
| Door high in a wall, with its lip, brackets and planks to it | 3 | Balormaak, Bala Karag, Ald Sethan | make | High doors, Sea tombs | `tower.lip` |
| Arch from a roof to a door, and the arch of a quay | 4 | Bala Karag, Ovezza, Ald Sethan, Tenmal | make | Sea tombs | `tower.span`: any span and fall |
| Free wall in runs, thick, coursed, with a cap: whole, worn, broken, stub | 12 | Bala Karag, Kaochalit, Ovezza, Tenmal, Vorannuhl, Andalas Manor, Virtluush, Yina, Kharraluhl, Tselan, Dralas Tomb, Luntoc | make | Silk courts, Sea tombs, High doors | `wall.run` with a top line you draw or that breaks from a seed |
| Gate in a free wall | 5 | Virtluush, Yina, Kharraluhl, Kaochalit, Vorannuhl | make | Silk courts | `wall.run` with a doorway |
| Stepped dome on the ground: whole, split, sunk, broken | 4 | Kornakim, Dralas Tomb, Kaochalit, Kharraluhl | make | Ash street, Silk courts | `dome.shell`, with a crack or a bite |
| House of stone ribs with a shell roof: whole, ribs alone | 3 | Kharraluhl, Kaochalit, Vorannuhl | make | Silk courts | `dome.ribs` |
| Low black tomb: upright, leaning, open | 6 | Dralas Tomb, Kaochalit, Maren Tomb, Bala Karag, Kornakim, Vorannuhl | make | Ash street, Sea tombs | `tomb.low` |
| Tomb front cut in a face, lintel for a name | 5 | Maren Tomb, Dralas Tomb, Bala Karag, Tselan, Kharraluhl | make | Ash street, Silk courts | `tomb.front`; stands on any cliff of the rocks kits |
| Black paving in slabs: court, street, causeway, kerb | 12 | Bala Karag, Balormaak, Crooked Causeway, Kaochalit, Kornakim, Ovezza, Tenmal, Virtluush, Kharraluhl, Tselan, Vorannuhl, Ald Sethan | make | High doors, Sea tombs, Netch farm, Silk courts | `wall.paving` over any outline, with stones missing |
| Outdoor stair and stepped block | 8 | Balormaak, Ovezza, Tenmal, Tselan, Yina, Maren Tomb, Virtluush, Ald Sethan | make | High doors, Sea tombs, Silk courts | `wall.stair`, `wall.stepped` |
| Rubble and fallen blocks | 10 | Kaochalit, Vorannuhl, Kharraluhl, Andalas Manor, Virtluush, Kornakim, Ovezza, Bala Karag, Maren Tomb, Tselan | make | High doors, Silk courts, Sea tombs | `wall.fall` |
| Chimney in black stone, any height | 4 | Yina, Luntoc, Andalas Manor, Balormaak | make | High doors | `tower.chimney` |
| Low-pitched slab roof, whole and holed | 5 | Yina, Luntoc, Kaochalit, Tselan, Crooked Causeway | make | Netch farm | `tower.barn` roof |
| Square stone barn or farmhouse | 3 | Crooked Causeway, Luntoc, Yina | make | Netch farm | `tower.barn` |
| Dome of netch hide sewn over hoops, three sizes, lit through | 1 | Crooked Causeway | make | Netch farm | Thorn's Dunmer have no light house in their kit; a farm and a camp both use it |
| Round pit with a ramp down its side | 4 | Virtluush, Kaochalit, Kharraluhl, Vorannuhl | make | Silk courts | `wall.pit` |
| Still plank bridge and gangplank | 5 | Balormaak, Maren Tomb, Kornakim, Ald Sethan, Ovezza | make | High doors, Sea tombs | `made.planks` |
| **Below ground and inside** | | | | | |
| Hall in bays of three metres, three widths, ribbed egg vault | 14 | Bala Karag, Balormaak, Kaochalit, Kornakim, Ovezza, Tenmal, Vorannuhl, Dralas Tomb, Ald Sethan, Virtluush, Kharraluhl, Maren Tomb, Andalas Manor, Tselan | make | High doors, Sea tombs, Ash street, Silk courts | `hall.build` |
| Bay sides: plain, urn shelves, tomb shelf, ash alcove, panelled, doorway, broken through | 12 | Bala Karag, Balormaak, Kaochalit, Ovezza, Vorannuhl, Dralas Tomb, Ald Sethan, Virtluush, Kharraluhl, Maren Tomb, Andalas Manor, Yina | make | High doors, Sea tombs, Ash street, Silk courts | a letter for each side of a bay |
| Tower room, square, with its stair to the next floor | 7 | Bala Karag, Balormaak, Kaochalit, Kornakim, Ald Sethan, Yina, Andalas Manor | make | High doors, Sea tombs | `hall.tower_room` |
| Round room under a dome | 4 | Kornakim, Andalas Manor, Crooked Causeway, Kaochalit | make | Ash street, Netch farm | `hall.round_room` |
| Ash pit with a name over it | 4 | Bala Karag, Kaochalit, Dralas Tomb, Vorannuhl | make | Sea tombs, Ash street | `tomb.ash_pit` |
| Ash drift: dry, deep, turned to mud; the same shape in sand or silt | 5 | Dralas Tomb, Kaochalit, Kornakim, Balormaak, Bala Karag | make | Ash street, High doors | `hall.drift` over any ground, any sheet |
| Water standing in a hall: ankle, knee, waist | 8 | Bala Karag, Ald Sethan, Ovezza, Yina, Dralas Tomb, Virtluush, Andalas Manor, Luntoc | make | Sea tombs, Ash street | a level given to `hall.build` |
| Bars and barred gate | 5 | Bala Karag, Ald Sethan, Virtluush, Tenmal, Vorannuhl | make | Sea tombs, Silk courts | `made.grille` |
| Bronze door, inside and out | 14 | Bala Karag, Balormaak, Kaochalit, Kornakim, Ovezza, Tenmal, Vorannuhl, Dralas Tomb, Andalas Manor, Ald Sethan, Maren Tomb, Virtluush, Kharraluhl, Tselan | make | High doors, Sea tombs, Ash street, Silk courts | `made.leaf` |
| Stone stair between levels | 13 | Bala Karag, Balormaak, Kaochalit, Kornakim, Ovezza, Dralas Tomb, Andalas Manor, Ald Sethan, Maren Tomb, Virtluush, Yina, Kharraluhl, Tselan | make | Sea tombs, High doors, Ash street | `hall.flight` |
| Roots through a crack or a wall | 4 | Dralas Tomb, Andalas Manor, Kharraluhl, Vorannuhl | root-and-sap's; a joint here | Ash street | the broken bay and the split dome leave the hole; a few plain roots stand in it |
| Raw rock passage and cave | 4 | Kornakim, Vorannuhl, Maren Tomb, Kharraluhl | wild-deep | none | the broken bay is the joint |
| Sloping floors of a tipped house | 1 | Andalas Manor | left for the place | none | the tower rooms, turned by the placing: a room is one unit |
| Painted crowd on plaster | 1 | Tenmal | left for the place | none | its one great thing; the plain bay takes any painted panel |
| **Furnishing and dressing** | | | | | |
| Shelves and niches sized for urns | 10 | Bala Karag, Kaochalit, Dralas Tomb, Maren Tomb, Ald Sethan, Andalas Manor, Kornakim, Vorannuhl, Kharraluhl, Virtluush | make | Sea tombs, Ash street | 0.92 m clear, for the held urn (0.73 wide) and jars |
| Burial urns, bowls, beakers | 8 | Bala Karag, Kaochalit, Dralas Tomb, Andalas Manor, Kornakim, Maren Tomb, Kharraluhl, Tselan | held | Sea tombs, Ash street | `dunmer urn`, `ashlander urn`, bowls and beakers of held.json |
| Ancestor altar with its web or ship, offering ledge | 7 | Kornakim, Virtluush, Kaochalit, Dralas Tomb, Ovezza, Kharraluhl, Ald Sethan | make | Ash street, Silk courts | `made.altar` |
| Hanging lamp of bronze and red glass; star lamp; bracket lamp; post lamp | 9 | Bala Karag, Balormaak, Kaochalit, Dralas Tomb, Tenmal, Ovezza, Virtluush, Tselan, Crooked Causeway | make | High doors, Sea tombs, Ash street, Silk courts, Netch farm | `made.lamp`; the held lanterns are paper and hide, not this people's |
| Fire bowl of stone or bronze | 5 | Bala Karag, Maren Tomb, Kornakim, Kaochalit, Virtluush | make | Sea tombs, Ash street | `made.bowl` |
| Dunmer beds, tables, chairs, shelves | 10 | Balormaak, Kaochalit, Kornakim, Andalas Manor, Crooked Causeway, Yina, Ovezza, Virtluush, Tenmal, Luntoc | held | High doors, Netch farm, Silk courts | the `dunmer` words of table.json |
| Stone bench and stone table of the hall | 7 | Bala Karag, Balormaak, Kaochalit, Dralas Tomb, Virtluush, Ald Sethan, Kornakim | make | High doors, Ash street, Silk courts | `made.bench`, `made.slab` |
| Arms rack and armour stand of bronze | 5 | Balormaak, Ovezza, Kornakim, Ald Sethan, Bala Karag | make | High doors | `made.rack`; held racks are Nordic timber |
| Hanging shell of a strider with benches | 1 | Balormaak | make | High doors | asked by one place, and used as a hung seat, a boat and a cradle for goods by others |
| Banner and hanging of red silk | 7 | Balormaak, Kaochalit, Virtluush, Ald Sethan, Kornakim, Vorannuhl, Tenmal | make | High doors, Ash street | plain cloth of the household: no faction's sign |
| Old spider silk: sheet between walls, ceiling, hanging | 4 | Virtluush, Vorannuhl, Kaochalit, Balormaak | make | Silk courts | `made.silk` |
| Hung cage | 3 | Virtluush, Tenmal, Kaochalit | make | Silk courts | `made.cage` |
| Frame with a pulley, and chain rings | 5 | Virtluush, Ald Sethan, Kaochalit, Ovezza, Tselan | make | Silk courts, Sea tombs | `made.gallows` by the library's hoist method |
| Tablets with names | 6 | Virtluush, Andalas Manor, Kornakim, Ald Sethan, Maren Tomb, Bala Karag | make | Sea tombs, Silk courts | a row of the carved sheet |
| Crates, sacks, chests and bedrolls of robbers and hired men | 10 | Balormaak, Kaochalit, Kornakim, Ovezza, Dralas Tomb, Maren Tomb, Virtluush, Kharraluhl, Vorannuhl, Bala Karag | held | High doors, Sea tombs, Ash street, Silk courts | table.json |
| Bronze armour, bonemold, ebony and elven blades | 9 | Balormaak, Kornakim, Ovezza, Kharraluhl, Dralas Tomb, Bala Karag, Ald Sethan, Virtluush, Maren Tomb | held | High doors, Sea tombs, Ash street | measures.jsonl |
| Hides on racks, vats of jelly, netch leather | 1 | Crooked Causeway | make | Netch farm | racks and vats made; hides, jelly and leather held |
| Farm things: saltrice, baskets, tools | 4 | Crooked Causeway, Tenmal, Luntoc, Tselan | held | Netch farm | table.json and the library's wares |
| Raft, reed ground, boats | 5 | Ovezza, Yina, Luntoc, Ald Sethan, Bala Karag | floating, wreck-timber | none | their kits; the tower's foot in water is the joint |

**Coverage, as planned: the five scenes would show 51 of the 51 parts that are this kit's to make or to choose, 100 in 100.** What another kit owns and what is left for one place is not counted. One scene lists 26 of 51 parts (51%).

Still to show

- Arch from a roof to a door, and the arch of a quay
- Gate in a free wall
- Stepped dome on the ground: whole, split, sunk, broken
- House of stone ribs with a shell roof: whole, ribs alone
- Low black tomb: upright, leaning, open
- Tomb front cut in a face, lintel for a name
- Low-pitched slab roof, whole and holed
- Square stone barn or farmhouse
- Dome of netch hide sewn over hoops, three sizes, lit through
- Round pit with a ramp down its side
- Round room under a dome
- Ash pit with a name over it
- Water standing in a hall: ankle, knee, waist
- Bars and barred gate
- Roots through a crack or a wall
- Shelves and niches sized for urns
- Burial urns, bowls, beakers
- Ancestor altar with its web or ship, offering ledge
- Fire bowl of stone or bronze
- Old spider silk: sheet between walls, ceiling, hanging
- Hung cage
- Frame with a pulley, and chain rings
- Tablets with names
- Hides on racks, vats of jelly, netch leather
- Farm things: saltrice, baskets, tools

## Rooms and spaces

| Kind | Places | Who uses it | What makes it |
| --- | --- | --- | --- |
| Tomb hall, stair hall, vault of a founder | Bala Karag, Kaochalit, Dralas Tomb, Maren Tomb, Ald Sethan, Andalas Manor, Vorannuhl, Kharraluhl, Tselan | the dead; whoever robs them | ash pits, urns with a bowl before each, one chest worth the way |
| Family house in a tower | Balormaak, Kaochalit, Yina, Andalas Manor | hired men, squatters, the first household's things still there | bed, table, a high door with the wind in it |
| Work and store hall | Balormaak, Ovezza, Crooked Causeway, Luntoc, Virtluush | a harness maker once; packers now | racks, crates, a bench to work at |
| Shrine and ancestor room | Kornakim, Virtluush, Kaochalit, Kharraluhl, Tenmal | the family, a priestess | altar, tablets, offerings, red light |
| Den of a leader | Balormaak, Ovezza, Kaochalit, Dralas Tomb, Virtluush, Maren Tomb | a necromancer, a robbers' chief | desk or slab, bed, soul gems, a letter, a locked chest |
| Farmhouse, curing house, barn | Crooked Causeway, Luntoc | a Dunmer family and those who married in | hearth, vats, hides, stores |
| Flooded floor | Bala Karag, Ald Sethan, Yina, Ovezza, Dralas Tomb | slaughterfish, eels, crocodiles | what sank and what was put above the water |
| Street, court, causeway, tomb yard, landing | Balormaak, Bala Karag, Kaochalit, Kornakim, Ovezza, Virtluush, Vorannuhl, Kharraluhl, Tselan, Tenmal, Crooked Causeway, Dralas Tomb | guards, packers, visitors with offerings | lamps, planks, a fire, goods waiting |

## Left for the place

- Tenmal's painted crowd, its leader with amethyst eyes and its painted meadow.
- Andalas Manor's lean, and the heap of wedged furniture (held pieces, piled by the builder of the place).
- Kornakim's railed beam and fire basket at the tip of its hooked tower: `made.planks`, `made.bowl` and the hooked head are the parts.
- Tselan's houses of pale stone (the xanmeer kit) and its quay crane (the library's `hoist`).
- Ovezza's log raft and hulls (the wreck timber kit).
