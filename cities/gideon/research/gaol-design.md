# Castle Giovesse undercroft

![Schematic from the chamber graph](Giovesse-plan.png)

The Kotherra dossier’s dangers entry separates the seven residents below the keep from the haunted castle. The gaol has no present staff. Ghosts or restless dead are possible future hostiles. Never infer a guard patrol from the former prison sight lines. Keep an unobstructed escape from the hatch and allow the player to see down each flight before committing. The water crossing and the bricked grille mark opposite ends of the circuit.

The gaol descends from the court hatch. Two stairs meet at the hatch landing. A person entering the prison from the east flight passes the abandoned post and looks into the remand cell through the gallery. The north flight returns from the cistern. Both routes work in reverse. They meet in the inspection hall in front of Tavia's cell, five bays from the hatch by either flight.

The [Kotherra dossier](https://github.com/jtattersall09403/skyrim-argonia/blob/main/story/design/world/regions/kotherra-mangroves.md) establishes the Imperial seat, the prison, the root-split stone and the later scavenging. The plan below is an interpretation of the lower prison. Tavia's old cell is the walled bay east of the inspection hall. The gaoler's chest reservation stands inside it in [the interior schedule](../interiors.json), keyed to `giovesse/0` in [place_give](https://github.com/jtattersall09403/skyrim-argonia/blob/main/newworld/story/data/db/place_give.jsonl). The surviving ward tower stays as built above ground. It holds no prison, door or reward. The barred cell south of it is for remand.

## Site and route

Metres, north up. Consecutive centres are 5.6 m apart. Empty gaps have no openings.

```text
Old sluice — Release court — Cistern walk — Inspection hall — Tavia's cell
                  |                               |
             Release stair                  Prison gallery  — Remand cell
                  |                               |
             Hatch landing — East stair  — Former post      — Records vault
```

| Section | Local Z | Site Z | Construction |
| --- | ---: | ---: | --- |
| Exterior Giovesse/trap.1 | 3.800 | 17.959 | Separate 2.326 × 1.949 m hatch at X 119.910, Y 77.494, yaw 0 |
| Hatch landing | 0 | 14.159 | Twelve bolted rungs on inclined stiles between stone shoes and oak coaming |
| Former post and release court | −2.880 | 11.279 | Each stair has 16 rises of 180 mm and 15 treads at 302 mm |
| Captive tank surface | −3.583 | 10.576 | Glazed surface inside lined tank with iron rails and two fixed grates |
| Tavia's cell | −2.880 | 11.279 | Brick blocking 418 mm thick in the east arch of the hall, doorway 1.2 × 2.33 m, stone bed place and strongbox seat |
| Deepest relief sample | −4.536 | 9.623 | Tank base, above exterior water at Z 0 |

The separate interior uses the landing as origin, with the hatch directly overhead. Arrival is 1.074 m south of the ladder, facing it. The hatch is a load transition. The ladder shows the entire rise. The stairs carry the player through the remaining 2.88 m. The nominal grid covers X 111.51–139.51 and Y 74.694–91.494 inside the measured bailey, X 105.8–144.2 and Y 69.38–95.78. The outer edges of stones extend slightly beyond the grid. A downward probe above every distinct vertex of each fixed part at both detail levels checked against the placed court land, plinth and hatch. The smallest cover was 25 mm at the oak frame under the plinth. The stair roofs have at least 110 mm cover.

## What informed the build

- [Creation Kit layout 1](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_1) and [layout 2](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_2) informed consistent pivots, same-size transitions and checking seams from both directions. The kit uses half walls meeting at bay boundaries, reciprocal opening masks and shared spring heights. Broad arch seats carry the masonry, while fixed jambs receive future gates.
- [Fort Hraggstad](https://en.uesp.net/wiki/Skyrim:Fort_Hraggstad) orders the guarded descent before the row of cells. [Fort Kastav](https://en.uesp.net/wiki/Skyrim:Fort_Kastav) offers another prison approach. Here the derelict post has a sight line through two arches toward inspection, and a second route bypasses it. The [nonlinear dungeon study](https://thealexandrian.net/wordpress/13085/roleplaying-games/jaquaying-the-dungeon) informed the closed circuit. The north route takes two additional bays to reach the first cell. Neither dead end is required.
- [Abandoned Prison](https://en.uesp.net/wiki/Skyrim:Abandoned_Prison) uses water, barriers, side views and vertical travel. A 4 × 3 comparison of its second interior view with the rendered Gallery showed rough low supports and dark masonry across the top row. Here the load runs through transverse ribs, stepped corbels and piers. In the middle row a small warm light beside a structural support draws attention through a darker space. At Giovesse that warm light would suggest occupation. A muted spill under the hatch opposes cool vent light behind the gate. Scavenged lamp brackets mark the former watch line. At floor level the reference is broken and hazy. The continuous follower lane here uses uneven, jointed flags and confines damp edges, grates and root growth to the walls and tank. There is less debris and mist, and the ashlar reads more regularly.
- [CK optimization](https://ck.uesp.net/wiki/Bethesda_Tutorial_Optimization) informs the turns and the placement of prospective room markers and portals at the openings. [CK navmesh](https://ck.uesp.net/wiki/Bethesda_Tutorial_Navmesh) informs clean stair landings and the checks for isolated routes. Review portal edges and navmesh in the Creation Kit after dressing. The source emits structure and sockets. The schedule keeps two rusted gates, the rusted door of Tavia's cell, a former pallet location and one container footprint for the gaoler's chest with its access position. No sentry or staff positions are assigned. The chest has no base object, contents or ownership here. There are no actors, interactive traps or loose props in this build.

## Reuse and inspection

Use [gaol.py](../../../kits/blackwood/gaol.py) with [gaol.json](../gaol.json). Pass the same edited specification to `register(lib,spec)` and `rooms(spec)`. Keep one shaft at (0,0). Use unique names and integral bay coordinates. Pair each exit with the opposite letter in its neighbour. Use a free wall for each lamp fixing. With state set to abandoned, only bolt holes and broken arms remain. A flight descends east or north from the shaft. The bridge carries east–west travel. Cells and archives use west-facing doors. Use one `state` bay for a walled cell with a door seat, a built bed place and a strongbox seat. Give `doorExtent`, `chestExtent` and the `chest` role under `allowances`. Use `vault` for an undressed lower chamber. Adjust inspection eyes after moving chambers.

For example, remove Old sluice, change Release court to exits `ES`, change Records vault to kind `vault` and remove the Sluice view. This eleven-bay trial closed all 131,072 rays. Tests also rejected duplicate names, doubled locations, wrong stair direction, blocked portals, an open edge and a lamp over a passage.

Run from Gideon with a current exterior atlas and the project dependencies. Choose fresh output and pass names.

```sh
python src/roomset.py GaolCheck --only Gaol
blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- GaolCheck --pass Inspection --only Gaol --raw
```

Before the lighting and salvage changes the twelve-bay trial produced 188,844 near and 33,220 distant triangles including the separate hatch. No rays escaped from the arrival or eight inspection eyes, 16,384 directions per eye. These samples check enclosure from the selected views.

For movement, the full loop and four spurs were sampled at 1,242 stations with centre and ±0.48 m lanes. Lanes converge to single file beside the ladder. A 0.458 m radius ring plus centre checked the space above the nominal floor at both detail levels. Minimum headroom above that profile was 2.477 m, with under 183 mm change between successive surface samples. No collision box entered the tested body space above step allowance.

Using the project's Recast compact spans, all 12 destinations belonged to one bidirectional component for both visible and collision meshes at the survey orientation and five trial rotations. Removing either flight in turn at survey yaw kept all 11 remaining targets connected in both streams. These are geometry checks. The in-game pass still needs a teleport pair, final navmesh, follower recovery near the ladder, gate swings and an actor test in each direction.
