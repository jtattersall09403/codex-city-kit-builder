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
