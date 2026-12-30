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

## Choosing the contents

Call `vs_furnish.furnish("HighHome", seed=17, groups=["window", "pantry"])` for part of a house. Omit groups for the whole space. A seed chooses optional bundles within each habit and preserves the shelf or table that each bundle needs. Use `complete=True` to inspect every choice. The plan contains measures, item references and colours. Place it around the actual door swings, windows and routes, then rerun the furnishing solver.

The driver's house offers a supper below, chests and a bed above. Balormaak can take the high threshold and stair together. At Kaochalit the upper floor alone can survive above a break in the lower courses. Use HarnessHall for the drivers' rigging, tally desk and disturbed burial, and StreetCamp for the hired men's stores and fire at Bala Karag. Supply each household's names, keys, locks, goods worth stealing and destinations locally.

## On the coast

At Bala Karag join a terrace with `head(w, "shells", gap="n")` to the next sill by `span(L)`. The deck runs along local +x and has no parapet. Carry the last approach into an open head with loose masonry. `V.tide(make, z, seed)` takes the maker and its origin above water. Use a different key for each salt line. The arches and catchers' pitch also suit the causeway to Ald Sethan. In a flooded vault substitute `H.well_bay()` for one plain bay. Its collision follows the lip and descends the full depth. Place the water independently. Keep the upper ledges dry for the offerings.
