# Lessons from the rooms of Thorn

| Date | Problem | What failed | What worked | File and function | Cost | Picture |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23 | Rooms looked right in renders but would have had holes in the game | Looking at pictures: the renderer draws the back of a surface, the game does not | Rays from inside each room, counting those that meet a back or nothing | `leaks.py` | 30 s for 91 cells | |
| 2026-12-23 | Every window and door reveal faced into the wall | Checking one by eye | The same rays, then the winding fixed once in the shared function | `kits/core/lite/rooms.py` `reveal` | None | |
| 2026-12-23 | Light showed over a stair where the wall above stands proud of the wall below | Closing the edge of the floor only | A strip under the foot of the wall above | `shells.py` `ceiling` | 2 triangles an edge | |
| 2026-12-23 | Rooms looked like boxes with pictures on them | More texture | Form at the edges: separate cut stones round openings, a real cornice section, worn step noses, eased box edges that carry both faces' normals | `form.py` | Cells went from 1,000 to 16,000 triangles up to about 32,000, still far under budget | `int-r4-nine-homes.jpg` |
| 2026-12-23 | Wide pointed arches looked like tents | The shared `pointed` outline, made for narrow openings | An arch set out from four centres, with round shoulders and a low point | `form.py` `arch` | None | `int-r4-public-rooms.jpg` |
| 2026-12-23 | The timber sheet repeated a row of dashes | A photograph of planks, recoloured | The shared timber recipe with our own colour, then its large dark patches flattened | `palette.py` `boards`, `grain` | One sheet serves floors and walls by tint | |
| 2026-12-23 | Twenty sheets for rooms alone | One sheet for each use | Uses share a sheet by vertex tint and scale | `palette.py` `ALIAS`, `build.py` `merge_sheets` | 5 sheets fewer | |
| 2026-12-23 | A door stood where nobody could walk 1.2 m wide past the stair | Any stair that fitted | Ask first for a stair that leaves 1.2 m to every door, then less | `kits/core/lite/rooms.py` `stairs(walk=, slack=)` | 5 s more in `plan.py`. Ways under 0.9 m fell from 25 rooms to 6 | |
| 2026-12-23 | Two homes of one style looked like copies | Changing the wall colour | Changing the band, ceiling and floor as well | `programme.py` `VARY` | None | `int-r4-nine-homes.jpg` |
