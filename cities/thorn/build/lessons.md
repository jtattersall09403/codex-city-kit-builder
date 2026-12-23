# Lessons from Thorn's outside

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | Surfaces facing away from the player are holes in the game but look right in our renders | Judging by picture; checking each helper by hand | Rays from eye points all over the streets; turn what is only seen from behind, double what is seen from both sides. Backs met fell from 1.8 to 0.12 percent | `kits/core/lite/faces.py`, `repair` and `check` | 6 s, about 13,000 triangles | |
| 2026-12-23 | Door and window reveals were wound backwards | | Corrected at the source | `kits/core/lite/parts.py`, `opening` | None | |
| 2026-12-23 | Shared stone looked like every other city's | Using `ashlar` as it stands | `_masonry` with Thorn's own course heights, a second bed of stone for a third of the blocks, lime and earth in the joints, then the mean set to Thorn's colour | `cities/thorn/build/paint.py`, `_blocks` and `keep` | 12 s for five sheets | `progress/gallery/r16-Sheets.jpg` |
| 2026-12-23 | One odd mark in the paving gave the repeat away | The `rock_05` source: it has holes | The `rock_08` source | the same file, `flags` | None | |
| 2026-12-23 | Finding a market pitch with clear floor | Distance from building outlines misses arcades, awnings and branches | Upward rays over the stall and the floor in front | `cities/thorn/build/uses.py`, `pitch` | 1 s | |
| 2026-12-23 | Harbour crane looked like a toy | Plain boxes and a rope that stopped in the air | Frame drawn from the rope back, two bent bows, collars, a caged stone, a hand winch | `cities/thorn/build/rig.py`, `crane`, on `lite/craft.py` and `lite/hoist.py` | 4,106 triangles, 6 shapes | `progress/gallery/r17-Crane.jpg` |
| 2026-12-23 | Walls were one flat plane of tan | Tint over height on a wall with corners only at top and bottom: nothing shows | Cut the wall at the heights where the tint turns, node every line so pieces share corners | `kits/core/lite/parts.py`, `walled` | About 50,000 triangles for the city, no draws | `progress/gallery/r18-streets-after.jpg` |
| 2026-12-23 | Tour stands were black | Stands picked by plan outline: one stood inside the west gate | Drop an eye that sees the backs of surfaces | `cities/thorn/build/tour.py`, `seen` | None | |
| 2026-12-23 | A window niche came out through the far side | Niches cut in a wing 1 m thick | Cut a niche only where the body is 1.3 m deep behind it | `cities/thorn/build/landmarks.py`, `grand` | None | |
| 2026-12-23 | Dark slots between treads | Each tread simplified on its own | Run each tread a third of a rise under the next | `cities/thorn/build/streets.py`, `steps` | None | |
