# Tsonac's lessons

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | Painted friezes and carved panels look like stickers on a flat wall | A deeper normal map | Read the outlines of the raised shapes off the painter's own masks once, then stand those shapes off the wall as real geometry with the sheet's own texture coordinates. Paint and shape always agree | `kits/core/sheets/raised.py`; `kits/core/roomcell/mesh.py`, `Piece.relief` | 7 s once; 200 to 900 triangles a piece, no new sheet, no new draw | `cities/tsonac/progress/gallery/int-05-standing-relief.jpg` |
| 2026-12-23 | A masonry wall reads as wallpaper | Raising blocks at random places, which then disagree with the painted joints | The same outlines, taken from the masonry painter's own block map: the blocks painted proud are the ones that stand out, 1 to 3 cm | `raised.py`, `stones` | 10 to 40 triangles a stone | the same |
| 2026-12-23 | Black slots where two boxes meet end to end | Hiding a box's end face but still cutting its corner back | A hidden side keeps its neighbours full length | `kits/core/roomcell/mesh.py`, `Piece.box`, `skip` | none | `int-04`, `int-05` |
| 2026-12-23 | A hearth in a stone mouth lights only its own inside | The light where the flame is | The light stands a hand's breadth in front of the mouth, the flame stays inside | `cities/tsonac/interior/kit.py`, `oven` | none | `int-05` |
