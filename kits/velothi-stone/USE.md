# Building in Velothi stone

Put this directory on the Python path. Work in metres, Z up, angles counterclockwise in radians. A single maker returns a mesh. A tower or hall returns a dictionary of makers and a list of placements (key, x, y, turn, z). Give a changed finish a distinct prefix when sharing a dictionary.

```python
import vs_stock as S, vs_tower as T, vs_hall as H, vs_made as M, vs_set as V

house = T.stack("West", 8., ["AAAA", "SSSS", "WDAA", "SASA"], "shells")
makers, refs = V.finish("Wet", house, {S.WALL: (.68, .76, .70)})
cloth = V.part(M.banner, 1.25, 6.8, torn=True, colours={S.CLOTH: (.9, .72, .6)})
passage = H.hall("Urns", "pu tt ap", 7.4, "open", "altar")
```

## Joining the parts

* Read tower letters south, east, north, west. A is blind, S a slit, W a window, D a door, N a niche, P plain. Each 4 m rise costs .4 m of width. At the third floor of an 8 m tower the lip sits 3.6 m from the centre. Add the leaf and its paired destination yourself. Check both approaches to the opening. Use a landing before a sagging plank or stone span.
* Hall pairs read west then east, advancing 3 m north. Widths are 5, 7.4 and 9 m. Use p for blind, u for urns, t for tombs, a for ash, w for panels, d for a door, o for open, b for a breach and g for glass. Call H.shelf_tops before filling a ledge. Its closed neighbour can look inviting on plan.
* Use the maker's dimensions for occupied parts. V.part also scales a fragment, including its collision. Keep steps and doorways at walking scale. Bound drifts within the paving and run their edges below the support. Give a hanging lamp its measured M.LIGHT offset, a single flame row and the glass colour.
