# Velothi stone

Put this directory on the Python path. Use metres, Z up and counterclockwise radians. A single piece returns a mesh. A stack or hall returns makers by key and placements in the order key, x, y, turn, z. Give each finish a distinct prefix.

```python
import vs_stock as S, vs_tower as T, vs_hall as H, vs_made as M
import vs_set as V, vs_wall as W, vs_tomb as B, vs_root as R
from vs_furnish import furnish, furnish_many

house = T.stack("West", 8., ["AAAA", "SSSS", "WDAA", "SASA"], "shells")
makers, refs = V.finish("Wet", house, {S.WALL: (.68, .76, .70)})
cloth = V.part(M.banner, 1.25, 6.8, torn=True, colours={S.CLOTH: (.9, .72, .6)})
passage = H.hall("Urns", "pu tt ap", 7.4, "open", "altar")
houses = furnish_many("HighHome", 100)
supper = furnish("HighHome", seed=17, groups=["window", "pantry"])
```

## Joints

* Tower letters run south, east, north, west. A is blind, S a slit, W a window, D a door, N a niche, P plain. Each 4 m rise costs .4 m of width. At the third floor of an 8 m tower the lip sits 3.6 m from the centre. Pair up and down flights at the same inside width. Match entered windows to glass bays.
* Hall pairs read west then east, advancing 3 m north. Widths are 5, 7.4 and 9 m. Use p for blind, u for urns, t for tombs, a for ash, w for panels, d for a door, o for open, b for a breach and g for glass. Check H.shelf_tops before filling a ledge.
* Start walls at their left end facing −y. For a stepped return use W.run with two top points per level and coping=True. V.part scales a fragment and its collision. V.section splits long paving between pools of light. Call twice at one origin with the same seed and cut, once with far=False and once with far=True. Preserve walking dimensions. Give each lamp its M.LIGHT offset and a flame row. Use upright=True for stars seen along an aisle.

## Outlines to borrow

* **Balormaak** faces two files of towers across a stepped block. Allow a landing between a tower lip and the sloping planks. Take HighHome above, HarnessHall below and StreetCamp for the hired men.
* **Bala Karag** rises from roof to door across the sea. At 17.5 m centres start T.span 3.5 m beyond the first centre and run it 10.15 m, seating .15 m into the threshold. Use an open terrace head. The path has no parapet. Take FirstTomb for an ash pit, SecondTomb for a shrine and Catchers at the foot.
* **Ald Sethan** has a river tower on each bank. Give each salt line its own V.tide maker with z measured above water. Carry BarredHall below the river with H.well_bay under a separate water level. Ovezza can repeat short spans on W.pier along a quay.
* **Dralas Tomb** sinks B.shell and R.crown on one centre with the same crack angle. Set B.niche beside the ship front, with gifts at .82 m. Raise H.drift above the water in a nine-metre hall. Put R.breach halfway along a broken bay. B.leaning takes the measures of B.low. Turn the lamp centre with the grave. Use V.tide with inland=True on submerged burials to keep the masonry free from marine crust. Use Mound, AshWalk and Founders in succession.
* **Maren Tomb** stacks four lines of B.front on cliff ledges. Break the ledges between storeys. Borrow the offerings and plank crossings. The cliff and the route up it belong to the place.
* **Crooked Causeway** sets three hide domes on the straight part of a hooked path of W.paving. Use vs_hide.hide_dome outside and hide_room with .25 m less radius and .2 m less rise inside. Set the leaves .16 m behind porch faces at −r−1.10 outside and −r−1.00 inside. Use FarmHouse, CuringHouse and CalfShed. The last takes vs_farm.loft at the centre, with the bed at 2.4 m. Fit M.hide_rack and M.vat in the workshop or at RiceBank. Vary the cut by seed. Use empty=True between batches and wet=True for hides still draining on the washing rack.
* **Luntoc** can borrow the square barn above the fields. Match vs_hide.barn and vs_farm.barn_room at 8 m square and 4.2 m to the eaves. Keep the StoneBarn rails or bring in the farm stores. Yina can lose two courses on a roof pitch with holes=1.
* **Kharraluhl** fans B.ribs north from each slanting street. Give roof a fraction from 0 to 1 for the part still tiled from the far end. Pass down a list of pairs of rib number and side (−1 or 1). Seat vs_green.fringe along a broken edge with its leafy side facing −y.
* **Virtluush** turns each gate through a right angle. Give M.silk four corners clockwise from top left, sag in metres and burnt=True at the breach. The archer takes ReedGate. Put M.gallows over B.front. Use vs_pit.well below with the door on the south at the depth above the floor and vs_pit.captive on each hoist station. Take FeedingPit at the foot. Kaochalit can borrow the ramp and the urns under its well.

## What stays local

Omit groups for a whole furnishing set. Use complete=True for all its choices. Keep each bundle on its support and fit the stated clear paths around it. Supply the family names, owners, locks, goods worth stealing and door destinations. Run the furnishing solver and check that the preview places every bundle with cities/show-velothi/check_goods.py.

### Carving, salt and the way down

* `vs_mound.crossing(w)` gives the pilot's ship for a shrine, lintel or altar, seen from negative Y. Seat the origin .055w behind the face and allow .38w above the bottom. For the larger Dralas lintel add `vs_mound.whitecaps(w)` on the same origin and rotation. Its arch and spray need 1.12w of width and .42w above the bottom. `plinth()` puts a pair under the founders' table. `tide_ring(r,n)` sets out its processional inlay.
* `vs_mound.drum(r,base,h)` follows the six courses of a breached `vs_tomb.shell` opening east. Plant the ledges with `vs_green.fringe`. Put a cage in each `light_house()` with its hook at 1.82 m, .22 m into the hood.
* `vs_relief.stele(w,h,seed)` and `crest(w)` are carved fittings for the captain's household. `vs_relief.frame` follows an existing outline in face metres. Use the open bottom on a door.
* `vs_tide.bay`, `grate` and `pendant` belong to the sea graves. The large lidded shrines are secured to the ledges. Small burial gifts still need goods rows. The stair and home can borrow the pendant where the cage has room to swing.

* The street of riders in `vs_rider` and `vs_captain` has the paired bridge fittings, riding gear and the silt left on the floor of a long hall. Use `silt(length)` down the nave with the clear aisle between the racks.
* For a second sea grave, combine `vs_island.chamber` with `tier`, `chart` or `basin`. Check the working space under the stair. The shore uses `vs_shore.batter` on each face about the foot, `causeway` along its outer edges, and `stumps` at the sites of lost arches. Seat the posts of `net` in the rock.
* Set `vs_green.seam` into the wall beside a fractured bed joint. `vs_mound.reach` spreads along the base. The capital and cornice in the same file fit the eight-sided chamber of the founders.

### At walking height

* Use `vs_wall.stair(2.45, 27, .25, .30, seed=2, worn=True)` at a busy landing. The twin scuffs leave the back edge level and the collision ramp unchanged. A new flight can leave out `worn`.
* In the captain's hall, centre `vs_relief.chipped_pier(seed)` .17 m in from the wall with local +Y into the room. Its taper fits the rib of the 7.4 m section. Three neighbouring seeds give different breaks.
* Put `vs_shore.wrack(seed)` at the water plane on an old quay. For the fowler's line lay `hawser()` .71 m to the right and .37 m behind the foot of the left post of `net()`, in the same axes. The free end turns back to that post.
* On a slumped bank use `vs_mound.talus(level)` in the same coordinates as the Dralas entrance apron. Give it the same height function as the drift, relative to the flags. Its chips have no collision. Keep ankle-high rubble separate and solid.
* Lay the cracked crust of the captain's hall over the bed with a second call to `vs_captain.silt(length, cracked=True)` at the same origin. Keep the bed alone for a swept passage.
* The sea keeper's well is a separate paving and shaft. Set `vs_hall.well_bay(lip=.78, seed=45, shell=Mesh())` at the origin of a `vs_tide.bay(floor=False, split=True)`. The arcade provides the walls. Use only one copy of the paving and leave four metres clear below for the shaft.
* At the mouth of a damp grave put `vs_bank.drying_boards(w=1.97, depth=1.83)` on level ash. Set goods .082 m higher. The peg heads mark the two bearers under the planks. Dralas uses one board on each side of the door.
* A banner in a sheltered niche takes `vs_dralas.cloth(w=1.03, h=2.19)`. The same wet hem appears on the altar runner. Use `vs_rider.pennon` only in an exposed position with space for the tails to lift out.
* For close rubble at a tomb entry use `vs_wall.fall(.9, 9, 10, spalled=True)`. The blocks have damp faces, variable arris chips and a separate rubbed top. Each large block carries its own tilted hull. Keep the heap clear of the entrance and low enough to step around.
* Put `vs_wall.shoulder(span, h)` at the centre of the back of a high lintel where the mound has slipped away. It fills the gap between the shell and the carving. The door's own lintel carries the collision.
* Centre `vs_dralas.crossing_tiles(radius=2.045, count=60)` on `vs_mound.tide_ring(r=1.81)` at floor height. For another size add .235 m to the ring radius. Use an even number of wedges to carry the alternating wave across the last joint. Both parts need solid paving beneath them.
* Spread `vs_dralas.wrap(width=.84, length=.55)` under a sorting place on a dry vault floor. Its centre lies .008 m above the floor. Leave the outer tenth clear where the edges turn up. Lay any salvage as goods on the flat part.
* A street of riders uses `vs_rider.landing()` at the centre of the nine tiers. Set `stair()` 9.70 m south of it, both at the same foot level. Fit `lip()` at each upper opening. Its bronze tusks go to either side of the clear 1.5 m door. On a tower left open after four storeys, add `broken_coping(w)` at the crown's origin with the same top width as `vs_tower.head(w, "open")`.
* In the drivers' hall use `vs_relief.chipped_pier(seed)` with seeds 0 to 2 on the 7.4 m rib. Place it .17 m in from the wall, local positive Y towards the centre of the hall. Keep the rib. It supplies the solid behind the chipped surface.

* Add `vs_pilgrim.sill()` directly to `vs_tomb.niche(3.5,4.12)`. The feet and relief share the support of the recess. Set offerings at .82 m and place `vs_pilgrim.brazier()` on the same plane, .36 m behind the opening. Its fire bed lies .68 m above the foot and takes a .70 m fire.
* Set `vs_scarp.bank(91)` on the origin of the 7.1 m stepped cheek in `ash.py`. Pass `reverse=True` for the returning wall and reverse its step profile too. The stone face starts on local Y zero and leans back .018 m for every metre of rise. Root `vs_overgrowth.foot` there on the paving and `cascade` at the projecting coping. The wall thickness runs behind the face.
* Plant `vs_root.wedges()` with the crown and fork at the origin of a seven metre radius split dome. The masonry carried by those roots belongs on the exposed side of the split.

* Run `vs_scarp.tangle(103)` and its return `tangle(104, True)` on the same origins as the two banks. Add a second call with `roots=True` at each origin for the twisting bark. The roots bend over the stones from `vs_wall.fall(.9,9,10+i,spalled=True)` on the two low steps. A change of seed on the stones also needs a change to the surface sampled by the moss. `vs_scarp.ivy(178)` climbs each step and `vs_overgrowth.locks(w,drop,seed)` turns over a single straight edge. Both take their cells from the shared climber sheet. Seat `vs_scarp.threshold()` at the centre of the ship door, right on the paving.
* Set `vs_mound.spill(h, grains=True)` at exactly the origin and height of `spill(h)`. Moving one alone will leave its cinders hanging. For the high break, set `vs_root.crown_break()` with the crown and wedges.
* On `VsLittoral` use three metres per repeat and put the still water at v = .24. Run u around the stone and increase v with height. Above 2.2 m switch to the dry face.
* On `VsLeaf` each blade runs horizontally through one cell of a four by four grid. Keep the coordinates .04 of a cell in from each end to leave room for the small maps. `VsBrine` has its high tide at V .25. Follow the water level with that line and let the rest wrap over the coping. The two metre sheet also fits the ends of a shelf in the flood zone.

### Drawing a room

After building the scene and furnishing it, this draws one review view at the size used for comparison.

```sh
QUICK=1 SIZE=2560x1440 python cities/show-velothi/look.py work/drawings street HarnessHall --review riders --views 'Reins waiting for bronze'
```

The view group comes from `cities/show-velothi/review.json`. Omit both optional switches to draw just the room's own views. The explorer supplies its measured stand-ins in memory. They stay out of the kit. Check the approach, distant plants, sky and water in the explorer.


### Reusing the wet and dry returns

* In a three-metre run of the flooded hall, put `vs_tide.underside(seed,w)` at the origin of `vs_tide.bay(w)`. It grows over both shelf undersides. Change the seed from bay to bay. The two pieces share no collision. Keep the bay's collision when the deposits are omitted.
* For a broken spring at the east end, set `split=True` in that bay and add `vs_tide.broken_spring(w,seed)` at its origin. The fluted support on the far joint belongs to the **next** bay. Set `broken_pier=True` there. The second bay may itself be split. The causeway tomb uses two adjacent breaks followed by one sound vault with a damaged pier.
* Use `vs_pilgrim.sill()` inside the 3.5 m offering recess. Plant `garland()` and `lip()` at the same origin. Keep the top plane at .82 m and the two side heaps at least .5 m from the centre of the fire pan. The fruit, cakes and drinking vessels belong to the visitors group in Mound.
* The apron of the ash slope has three loose layers. Give `vs_mound.apron`, `talus` and `dust` the same height function in metres and the same origin. Lay the drift itself 12 mm higher. Keep the lower ends of the stones below the paving and the nearer walk clear.

### Rain hoods and flooded paths

* For a Thornmarsh house set `vs_hide.flue_collar()` on the axis of the bent horn at wall plus rise. Use one `vs_crook.stitches(radius, rise, wall)` per spar. Its axis runs toward positive Y. The first turn is −π−π/14 and successive turns add π/7. A leather worker's camp can use the same lacing on a shelter of the same curvature.
* Set `vs_crook.hood(width, reach, seed)` at the outer face of the door, on the ground, with its poles toward negative Y. Allow a further 21 cm for the splay. `threshold()` takes the same origin. Keep the working passage between the braces clear.
* The hook at Crooked Causeway and the paved banks at Kornakim can use `verge(seed, count, pitch)`. Run its X axis along the bank at paving height, with the water on the negative Y side. Place ditch leaves and rice with plant records at the local soil height. Run `flags(seed)` along positive Y on a 2.79 m wide road bed in 2.72 m lengths.

### Lacing a netch hide

At a house close enough to touch, place three `vs_hide.joins(radius, rise, wall, course, inside)` at the shell origin with the same turn and seed as the shell. Courses 0 and 1 leave the porch clear. Course 2 meets the first continuous band above the door. Use the smaller room dimensions and `inside=True` for the lining. The plain shell works alone at a distance. Repaint `VsHide` when updating an older build so the printed stitches meet the raised laps. The Thornmarsh plots can use `vs_crook.paddy_mark(seed)` at soil level at the head of each row. The crop itself belongs in the planting records.

## Where the parts travel

| Another builder | What to borrow | What to set on site |
| --- | --- | --- |
| A Dunmer household or an occupied ruin at Balormaak | Stack the storeys in `vs_tower`, close the room in `vs_hall` and set `vs_wall` bays between openings. Use `vs_relief` on lintels and `vs_captain` for a large domestic hall. | Measure the bay, door side and height first. Choose a fresh prefix and finish in `vs_set`. |
| A caravan stop, camp or caravanserai at Kornakim | Borrow riding gear from `vs_rider`, fittings from `vs_made` and the paved approaches in `vs_crook`. A post lamp takes `lantern_sleeve()` at its foot with the same axis and turn. | Keep the gangway clear of saddle racks. Fit the sleeve only to the cast post profile. |
| Builders of tidal vaults and quay shrines | Combine `vs_tide` and `vs_island` with `vs_shore` at the waterline and `vs_bank` along settled edges. | Choose a local tide height, clear landing and drainage direction. Set loose offerings on measured supports. |
| Builders of a family tomb, ash garden or robbers’ refuge | Take grave bays from `vs_tomb`, broken returns from `vs_dralas`, an apron from `vs_mound` and offering recesses from `vs_pilgrim`. | Use the same elevation function for the apron and `vs_scarp`. Seat `vs_root`, `vs_green` and `vs_overgrowth` on masonry faces and in open joints. |
| Hide workers, animal keepers and rice farmers at Luntoc or Thornmarsh | Pair `vs_hide.hide_room(..., clear=True)` with visible sewn laps in a light domestic room. Use `vs_farm` for a loft, pens and barn. A tanner can use the `vs_home` scraping jaw, trestle and thongs together. | Give all three bench fittings the same measured length, depth and height, origin and turn. The two bearers under the jaw connect it to the legs. Shorten the pen to clear window piers. |
| A silk yard, disused cistern or captive pit | Take gates and cloth from `vs_made`, suspended work from `vs_loom` and the shaft fittings from `vs_pit`. | Set spans between actual supports, then check the dry route and the drop separately. |
| Any of these builders | Use `vs_stock` and `vs_sheets` for shared surface names and scale, and `vs_furnish` for the 17 sets. | Keep each held object’s measured pose, support and approach together. Pick new goods and owners for the new household. |
