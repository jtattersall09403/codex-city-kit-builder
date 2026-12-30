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

At Bala Karag join a terrace with `head(w, "shells", gap="n")` to the next sill by `span(L)`. The deck runs along local +x and has no parapet. Carry the last approach into an open head with loose masonry. `V.tide(make, z, seed)` takes the maker and its origin above water. Use a different key for each salt line. At Ald Sethan put the tide finish on the river tower and carry the passage below the water between the two banks. In a flooded vault substitute `H.well_bay()` for one plain bay. Its collision follows the lip and descends the full depth. Place the water independently. Keep the upper ledges dry for the offerings.

For a run of graves let each new sill meet the previous terrace. In the sea example the foot is at −6.4 m, the first terrace at 9.6 m. Four storeys give the first roof and four submerged or blind storeys carry the second threshold. With centres 17.5 m apart, start the arch 3.5 m beyond the first centre and run it 10.15 m. It seats 15 cm into the next threshold. A flight in a square room rises 4 m. Pair `up=True` below with `down=True` above at the same inside width. Give each glass face in the entered floors a corresponding glazed bay. Use `T.glass` to inventory the glowing material and keep the projected light at the door.

Take `FirstTomb` for a family ash pit and `SecondTomb` for a shrine. At Dralas Tomb pick individual family groups for a chamber half lost in ash. At Ald Sethan take `BarredHall` for the upper offerings and drowned plate. `Catchers` fits a small camp in the footings of a house. Reserve a clear 84 × 64 cm between bowls for the long horn. Run `cities/show-velothi/loose.py` after furnishing to catch an offering that the preview cannot place.

For a low crossing use `W.pier(width=4.55, depth=1.18, height=5.4)` across a 3.8 m walk. Put the crown of a 4.8 m span .10 m above the pier cap, with `rise=1.18, walk=False`. A .31 m paving bed starts .07 m below the arch crown. Carry its own paving over the kerb. At Ovezza short spans can run under a quay in the same way.

## The ash street

At Dralas Tomb combine `vs_tomb.shell(r,h,crack=a)` and `vs_root.crown(r,h,a)` on the same centre. Sink the drum into the mound. Put `front(mark="ship")` in the cut and `niche()` beside it, facing outwards. The niche takes gifts at .82 m. Turn the opening and roots together. Maren Tomb can take the front by itself. The simple bark at the opening gives root-and-sap a joint for longer roots.

Set `hall("Street","pp bp uu",9.)` on a level floor. Centre `vs_root.breach()` on the west wall of the second bay, 4.5 m along. Carry the floor up out of the water with `drift`, whose colour and height can both be functions of x and y. Let a bank turn to mud where it meets the one water level. Keep the standing places of tools level. `leaning(angle)` takes the same measures as `low()`. At Kornakim use the split dome and the ash bank separately. Give the names and offerings to the local family. The fittings for the return through a dry round vault are in `Founders`.

`low(dressed=True, lantern=1)` gives a deep burial a band of names and hangs a light at the positive end. Use −1 for the other end. Take its centre from the maker's note, tilt about local x by the grave angle and then carry it to the room. For lamps seen along an aisle use `M.lamp("star", drop=2.4, upright=True)`. Leave upright off to see the points from below.
