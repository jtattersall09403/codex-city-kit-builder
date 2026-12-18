# South Watch

The [regional brief](https://github.com/jtattersall09403/skyrim-argonia/blob/main/story/design/world/regions/kotherra-mangroves.md#L167-L183) and [The Glass Eye](https://github.com/jtattersall09403/skyrim-argonia/blob/main/story/design/quests/lines/main-plot.md#L295-L307) define the abandoned watch used by smugglers. Keep their positions and loose objects available to the game. The haunted gaol and occupied lean-tos are at Giovesse.

## Outside

[southwatch.article](../kits/blackwood/southwatch.py) builds an open, leaning signal tower. The stone stair is level across each tread while the centre follows the 9° lean. Preserve the damaged upper lookout, the unlit shrine and the broken circuit of arches. The landing faces local west. The tower entrance faces local south. The separate concealed trap sits to the east. Swimming or approaching by boat is intentional.

~~~json
{"site":[{"id":"Lookout","pose":[0,0,7.16,0],"recipe":"south-watch","parameters":{"start":10.62,"bays":2,"shore":true,"cache":true,"distance":23,"depth":1.58}}]}
~~~

Set `bays` from 1 to 8 for the standing trestles. `wreck` adds the lost outer bays beyond the tip as leaning piles and one fallen stringer, with pile collision and no deck or route. Sound the channel first and keep the bed within reach of the piles. Gideon uses four standing bays and the wreck. The tip carries three planning sockets for separate objects, `stow.1` and `stow.2` outside the walked centre and `mooring` at the standing downstream pile for one small hull. Keep the water under the trestles open for swimmers.

For a new site, survey the bank first. Measure the crest setback, platform above water, path to the trap and depth of cover. Use world_routes with the generated layout to recover route samples in world coordinates. Keep one named group per tower and its own start node on the navigation graph. Include the approaches on both sides of every stair and the top of the spiral. Check their collision and visible surfaces independently.

## Below

The [room plan](../cities/gideon/southcellar.json) gives the shell, cell-facing hatch transform, bay order, sightlines and quest reserves. The [builder](../kits/blackwood/southcellar.py) assembles the ladder arrival, stair, crossing, post and strongroom. Match the length of the buried passage to the separation of trap and tower. Keep the floor above the water table and roof below the ground. Give the chest and sentry separate game references. Place the key, note and necklace in the downstream quest. Keep one reversible load connection at Watch/trap.1 and the tower itself open to the air.

After assembling the exterior and rooms, run this from the staged Gideon directory.

~~~sh
python src/watchproof.py atlas/rooms --terrain atlas --out Review/WatchProof.json
~~~

This samples cover on a 20 mm grid, tests occupied paths, and compares the crouched approach to an exposed crossing from a stationary eye. The two routes need distinct detection opportunities. Check actual stealth, pursuit, follower recovery, lock use and return in the game. Recheck after substituting real equipment, reshaping terrain or changing encounter positions.

### Aisle piers

The crossing and watch post use the same five-course pier as the inner room. The lower three courses flare towards the floor in both axes. Set `batter` per bay in the room plan, in metres per side. The accepted range is 0 through 0.078. At 0.076 the shaft is 610 × 630 mm above the flare and 762 × 782 mm at its foot. Both keep the same 824 mm square plinth. The lower collision boxes widen with the shaft. Keep the door jambs upright. See [the stock and wear functions](../kits/core/weathering.py).

The South Watch trial used 16 local losses on pier corners and staircase cheeks, each 21–37 mm deep at the most displaced vertex. Subtracting the cuts from the same dressed geometry saved 2,968 near triangles. The four affected meshes retained their material sets and section counts. This is an isolated cost comparison. The underlying dressed geometry has its own cost. Recheck the full export after changing a profile, clearance or silhouette.

## Differences from the place record

The build stands. Update `imperial-ruin-m25-m85` to these measured facts.

| Record | Built |
| --- | --- |
| Leans on a mud bank, half sunk in mud | The drum sits on a dry terrace 7.16 m above the datum with weed at the plinth. The bank falls 6.01 m to the pier in two flights. |
| Tower 8.2 m across | The shaft is 8.4 m across at the sill and leans 9°. |
| Chest room, cellar and the tower stair | One interior of landing, descent, crossing, post and strongroom. A broken flight ends in the strongroom under the tower. The tower and cellar do not connect. |
| Akatosh niche in the tower stair | The empty niche is below that broken flight in the strongroom. |
| Trapdoor about 45 m from the pier | The trap is 23.0 m east of the tower axis, 48.7 m from the pier root and 63.3 m from the tip. |
| Top room | An open lantern floor of about 21 m² at 7.22 m, a 2.45 m wide walk round 198° of the well inside ten bays, reached only by the 44-riser spiral. |
| Smugglers moor beneath it | One reserved mooring at the pier tip. No hull is placed. |
| Rotted pier | Four standing bays of 3.64 m, with two lost bays as leaning piles beyond. |
