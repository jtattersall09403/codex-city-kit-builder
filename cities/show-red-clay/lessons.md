# What worked after it first failed

| What failed | What worked | Where it lives |
| --- | --- | --- |
| A sheet laid face by face over a body with no flat side: single triangles stood out as shards | The way a sheet lies is chosen by the average direction of ten steps of neighbours, and a face that stands alone takes the lay of the two beside it | `kits/red-clay-mound/clay.py`, `lay`, `_together` |
| Slopes laid from the side or from above were drawn out into streaks: over arches, on the bellies of vaults | Eight more ways to lay a sheet, from half above and half below. No smear is left in eight rooms | `clay.py`, `_way`, `_look` |
| Plaster swirled on house fronts | The line a chart runs along lies half a metre behind the face. On the face, the sheet turned over at every bump | `clay.Along(first=True)` |
| Every coil round a window was inside out, in every scene, and looked like a thin dark hoop | A test that a coil's normals point away from its own middle. The eye took it for a shadow for six rounds | `tests/test_clay.py` |
| Painted bands ended in teeth and ran over doors | Triangles are cut along the band's edge, and openings are left out by their own shape | `clay.cut` |
| Rooms were called bare and smooth however much furniture stood in them | Damp, salt lines, soot and floor stains in the vertex colour of the finished skin. It costs nothing and lifted every room at once | `kits/red-clay-mound/age.py` |
| Bunches of herbs made of poles looked like black twigs | The cane and thatch rows of the reed sheet, on ropes of three sides, with an ear at each end | `rooms.bunch` |
| A cliff made as one rounded mass looked like a shell of flat triangles | Beds and joints in the solid itself, each block with its own setback, and a rock sheet of its own | `border_foot.beds`, `RcRock` |
| Shelf boards stood out into the room in front of their niches | A picture from the side. From the front they looked right | `rooms.niche` |
| Pictures were judged that a refused build had left from the day before | Read the build's last line before the pictures: over the cost, or a surface laid by hand, it writes nothing and the old models stay | `make.sh` |
| Every lit slit in the stone and every tall window was a black hole, in three scenes and two rooms. A reader said so each time; it was put down to the light | The glowing pane faced into the wall. Its corners had been turned about "to be safe". A test asks which way each pane looks | `border.slit`, `houses._tall`, `rooms.tall_window`; `tests/test_clay.py` |
| More triangles did not take the facets off lips, domes and arches | Each corner takes its light from the body it was cut from, not from the triangles about it. A lip of six triangles is lit as round | `kits/core/lite/clay.py`, `faces` |
| Rooms stayed flat, whatever the plaster | How much of the body stands about each corner darkens it: niches, lips, the foot of a wall. It costs nothing | `Clay.hollows`, `Clay.seams` |
| Plaster read as stamped on, then, painted with arm-long sweeps, as streaks and smears | Broad and soft first, fine and sharp second: swelling by the palm, pits where straw fell out, and a few long cracks that gape in places and close to a hair in others, their lips curled. Sweeps stay as a breath under it | `paint.cracked` |
| Shelves of one painted pot, flat mats, cloth like card | Eight more things a player can take, and mats, cushions, folded cloth, baskets and kettles made to be seen from an arm's length | `takes.py`, `living.py` |
| A yard was the game's bare land with things stood on it | A skin of trodden earth over it: troughs where people walk, clods, wet hollows, stones half sunk | `earth.apron` |
| Where two earths met, the edge was a cut polygon; then, with a wide ragged strip over it, torn paper | A strip a hand wide with a brushed end, only between coats that lie one on the other. A floor meets its wall in the dirt of the corner, with no strip | `Clay.ragged_edge`, `paint.edges` |
| A great patch of bare earth came round every four metres | Several small spalls with a dark lip on one sheet, none wider than two hands | `paint.SPALLS` |
| A smoke hole read as a closed knob in the vault | Its shaft was as deep as an arm is long, so nobody saw the sky. A roof is an arm thick at most, and the lip is fat and broken | `rooms.smoke_hole` |
| The day behind a window was a white card | A glowing sheet takes no colour from its corners: the view has to be painted in the sheet | `paint.view`, `RcView` |
| Every pole had rings like bamboo | The strokes of an adze lie across a squared beam. Round poles take planed grain | `paint.py`, `RcWood` |
| Grey land showed through a yard's trodden floor | Its troughs went deeper than the floor was thick. However deep a trough, the floor keeps a hand over the land | `earth.apron` |
| Broken pots in heaps read as folded card | Flat pieces, two to eight centimetres, trodden into the floor, a few curved ones among them | `yard.sherds` |
| A sheet was missing and nobody noticed | A painter stopped by a time limit writes nothing and says nothing. Give it none, and look for the file | |
