# South Watch

The [regional brief](https://github.com/jtattersall09403/skyrim-argonia/blob/main/story/design/world/regions/kotherra-mangroves.md#L167-L183) and [The Glass Eye](https://github.com/jtattersall09403/skyrim-argonia/blob/main/story/design/quests/lines/main-plot.md#L295-L307) define the abandoned watch used by smugglers. Keep their positions and loose objects available to the game. The haunted gaol and occupied lean-tos are at Giovesse.

## Outside

[southwatch.article](../kits/blackwood/southwatch.py) builds an open, leaning signal tower. The stone stair is level across each tread while the centre follows the 9° lean. Preserve the damaged upper lookout, the unlit shrine and the broken circuit of arches. The landing faces local west. The tower entrance faces local south. The separate concealed trap sits to the east. Swimming or approaching by boat is intentional.

~~~json
{"site":[{"id":"Lookout","pose":[0,0,7.16,0],"recipe":"south-watch","parameters":{"start":10.62,"bays":2,"shore":true,"cache":true,"distance":23,"depth":1.58}}]}
~~~

For a new site, survey the bank first. Measure the crest setback, platform above water, path to the trap and depth of cover. Use world_routes with the generated layout to recover route samples in world coordinates. Keep one named group per tower and its own start node on the navigation graph. Include the approaches on both sides of every stair and the top of the spiral. Check their collision and visible surfaces independently.

## Below

The [room plan](../cities/gideon/southcellar.json) gives the shell, cell-facing hatch transform, bay order, sightlines and quest reserves. The [builder](../kits/blackwood/southcellar.py) assembles the ladder arrival, stair, crossing, post and strongroom. Match the length of the buried passage to the separation of trap and tower. Keep the floor above the water table and roof below the ground. Give the chest and sentry separate game references. Place the key, note and necklace in the downstream quest. Keep one reversible load connection at Watch/trap.1 and the tower itself open to the air.

After assembling the exterior and rooms, run this from the staged Gideon directory.

~~~sh
python src/watchproof.py atlas/rooms --terrain atlas --out Review/WatchProof.json
~~~

This samples cover on a 20 mm grid, tests occupied paths, and compares the crouched approach to an exposed crossing from a stationary eye. The two routes need distinct detection opportunities. Check actual stealth, pursuit, follower recovery, lock use and return in the game. Recheck after substituting real equipment, reshaping terrain or changing encounter positions.
