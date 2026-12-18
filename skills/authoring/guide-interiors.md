# Level 2 · Build interiors around daily use and exploration

## Start with the people and the section

For each building, trace a visitor, a resident and a delivery from street to destination and back. Who may pass the keeper? Where does a wet cloak dry? Can someone reach a rented bed after the kitchen closes? Answer from the local dossier, quest beats, service records, measured plans and player-height studies of comparable buildings. Cite the source and date for each constraint. Mark proposed uses separately from confirmed occupations.

Turn cultural evidence into choices about rooms. A household that entertains at the threshold needs a sheltered reception bay and a screened family route. Communal cooking changes the hearth count, smoke path and distance to the eating area. In a floodplain, test a raised sleeping deck against the wet landing and roof pitch. Derive these choices afresh for each community. Keep the original builder, later adaptations, present users and possible encounters distinct.

As soon as the footprint is stable, develop the interior alongside the exterior. Draw each floor, its ceiling, openings, load paths and a section through the stairs. Graph public, private and service connections. Record which edges admit followers, require permission or change level. Keep open markets, outdoor rings, decks, courtyards and porches outside. Attach dependent wings to the parent interior. Schedule a separate cell only for an enclosed destination with a surveyed load door or hatch.

## Write the function table before placing partitions

Give every service its own row keyed by place and sequence, even when several trainers share a building. Include source, host, zone, floor, fixed work, game references, actor positions, swept space, access test and unresolved decisions. In Gideon, reconcile `plans/interiors.json` against `place_give.jsonl`, delivery records and sign policy. Preserve concealed services. Extend this table for the new brief.

| Use | Permanent construction | Reserve and test |
| --- | --- | --- |
| House, tenement | Privacy turn, cook vent, stair and gallery guards | Beds, pot, storage, night route past sleepers |
| Lodge, lean-to | Frame ties, high ledger, dry platform | Mats, communal work, low eaves and retreat |
| Merchant, guild, customs | Built-in counter, grille, staff gate, bonded recess | Till, stock, keeper, queue and delivery bypass |
| Apothecary, mage, trainer | Daylit sales ledge and separate study | Lab, pupil, teacher and confidential exchange |
| Smithy | Fireproof hearth bay, aligned flue, cold sales rail | Forge, anvil, quench, bench, grindstone and swing |
| Weaver, dyer | Overhead clearance, wet channel, drying court | Loom travel, vats, cloth haul and clean exit |
| Inn, kitchen | Reception, hearth surround, private guest stair | Pot, rented beds, serving and late return |
| Bathhouse | Tank lining, heat chase, changing threshold, drain | Bathers, attendants and dry circulation |
| Council, court | Petition hall, dais, clerk screen, custody entry | Hearing seats, speaker, witnesses and separate escort |
| Archive, jail | Dry vault, sight grille, intake and release routes | Records, gates, keys, lock access and cell recovery |
| Temple, retreat | Processional axis, sanctuary steps, vestry | Shrine, officiant, worshippers and private prayer |
| Arena, hidden ring | Separate spectator, staff and fighter routes | Combat circle, recovery and discreet fixer access |
| Cabin, hold | Hull sections, frames, mast foot, bilge and ladder | Bunks, cargo movement, headroom and deck return |
| Travel stop, common | Landing, raised approach or growing beds | Arrival, transport activation, harvest and bypass |
| Tower, cellar, ruin | Shaft, ladder feet, vault, drainage and cover | Cache, encounter space, follower recovery and escape |

## Fit reusable rooms to real openings

Vary bay count, aspect ratio, stair hand, corner returns, floor levels and partition openings independently of stock dimensions. Test a short plan and a longer rotated one with a reversed stair. Keep tread rise, handholds and headroom consistent. A rectangular reed outshut can take width, depth and rise from its backing. A twelve-sided lodge needs perimeter stations. Fit ships at every floor elevation against the actual hull.

For a prepared kit, register mesh makers with `register(lib)` and return destination records from `rooms()`. Connect each operator in `roomset.register` for independent manufacture. Match actual exterior entrances in `roomset.rooms`. Give each shell a unique key, local frame, primary door, local transform, arrival, inspection views and additional parts. Match each exterior slot by host, role and sequence. Preserve the explicit slot when one host has several entrances. Pair `Leaf` or `Hatch` and every subsidiary gallery `Casement` as independent `DOOR` references. Check opposite facing, pivot, scale, sill, landing, rail returns and safe activation both ways. Preserve both teleport destinations. Preview ordinal-only changes with `python src/relink.py old/city.json atlas/city.json`. Supply `--game` with the game index directory if present. Add `--apply` only when every slot, pose and scale agrees. Rebuild any changed fit.

## Reserve the action

Build the counter where it ties into the building. Test the turn behind it at both ends and along the full stock reserve. In a shallow smithy the rail, till, cabinet and associated approach markers may need to move together. Keep usable equipment, containers, shrines, loose goods, actors and controlled lights separate. Exclude all planning proxies from exported meshes, collision and placed references.

Run python src/room_occupancy.py atlas/rooms --output Review/occupancy.json in the prepared workspace. Inspect visual mesh and collision, then rerun with --states plans/occupancy-states.json and authored interactions. Keep one reviewed condition per shell in that file, such as the gates to open, the standing point before a seat or a second start for duellists. Include both hands, a short plan and a narrow plan. Probe a flue rising beyond the work bay, a mirrored service station and a low lintel. Reserve a seat independently of its usable approach. Test closed and open gates by removing only the moving leaf. Give each access class its own route origins and targets. Verify disputed passages at two raster scales and with a direct sweep. Substitute measured game object bounds at integration.

Test an occupied room as a visual space as well as a route. Follow docs/cell-planning.md and run python src/cell_rehearsal.py ROOM_ROOT PLAN.json --out NEW.json on a seated room. At proposed room boundaries test sightlines between route eyes, stair openings, atria and overlooks, including the space between floors. Subdivide only where the shape and its ownership support culling. Keep two-storey shells visible from both levels until safely split. Compare paired preview lights with actual planned game lights. Omit the paired preview glow when testing one emitter per window. Probe points and complete shapes for overlap and shadow conflicts.

Where a house needs an individual placement, use occupancyFit.places for the complete position and yaw of a reserved role and occupancyFit.checks for the actor approach. Retain extents, paired doors and structural parts. Test full support under every shifted footprint and access in each legal state. Rotate a second assembly and pair glazing again. An opaque transom painted like glass does not transmit daylight.

Give each reservation a stable ID, intended class such as `FURN` or `CONT`, object envelope, facing, independent user position, approach, animation sweep and exit. A room’s `reserves` entries use `role`, `position` as [x, y, base Z, yaw] and `extent` as full width, depth and height in metres. Use radians for yaw. Keep base IDs unset until verified. Gideon allows 32 units of actor radius and 128 of height at 70 units per metre. Before hashing, run `roomset.seat` on actual floors and collision. Check centre and perimeter support, preserve hinges and move associated sockets and route endpoints together.

## Follow the light

Match each daylight socket to a pane on its own exterior host. Transform through both door frames. Record shell, slot, inward direction, local and exterior points, receiving piece and state. Survey sill to head, bars, shutters, adjoining walls and roof blockage. Distinguish water surfaces from glass. Leave unmatched openings disabled. Cast outward from each one on the exterior and note the first surface, its owner and distance. Record the decision, the game light and that measured basis in `plans/daylight-decisions.json` under the opening id without its millimetre tail, with the reviewed local position. An opening that moves more than 25 mm invalidates its note. Switch off direct shaft light with the opaque hatch. Keep sealed holds on fixture lighting.

In Skyrim separate pane glow, light spill and time control. Resolve actual `LIGH` records and radii independently of render watts. Argonia targets at most six overlapping lights including four shadow casters at a point. Check walking and work heights, shared meshes, weather, waiting, reload and re-entry from dawn through midnight. See `docs/daylight-skyrim.md`.

## Design a dungeon that players can read backwards

Draw the descent from exterior datum to lowest footing including shaft length, landings, vault thickness, water level and neighbouring foundations. Measure cover against terrain, foundations and adjacent cellars. Provide drainage above or below the water table. Show the next flight before commitment. Reveal a later destination early. Give side chambers a purpose and make the short return recognisable from either side.

Use the Creation Kit [first](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_1) and [second layout tutorials](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_2) for pivots and reversible seams. Compare prison approaches at [Fort Hraggstad](https://en.uesp.net/wiki/Skyrim:Fort_Hraggstad) and [Fort Kastav](https://en.uesp.net/wiki/Skyrim:Fort_Kastav). Study water, barriers and side views in [Abandoned Prison](https://en.uesp.net/wiki/Skyrim:Abandoned_Prison). Test an alternate circuit using [nonlinear dungeon design](https://thealexandrian.net/wordpress/13085/roleplaying-games/jaquaying-the-dungeon). Place bends for [room portals](https://ck.uesp.net/wiki/Bethesda_Tutorial_Optimization) and preserve [navmesh](https://ck.uesp.net/wiki/Bethesda_Tutorial_Navmesh) across landings.

At **Castle Giovesse**, seven residents live below the keep. Ghosts and restless dead haunt the ruin. See `story/design/world/regions/kotherra-mangroves.md` lines 113–125. In Gideon’s interpretation, scavenged lamp arms and cool vent light mark an abandoned prison. Leave encounters unassigned and the hatch escape clear. Place Tavia’s former cell behind its rusted door and the gaoler’s chest reservation in the walled bay east of the inspection hall, where both routes meet. Keep the ward tower as an exterior only. In the lower gaol the ladder covers the full 3.8 m shaft to the court hatch. Two flights each descend sixteen 180 mm rises. Walk past the former post toward remand and return via the cistern. Test each route with the other blocked.

Pass the same `plans/gaol.json` specification to `gaol.register(lib, spec)` and `gaol.rooms(spec)`. Use unique 5.6 m bays, shaft at (0,0), reciprocal exits at matching levels and free walls for brackets. This kit takes east or north descents, east–west bridges, west-facing cells and archives and one walled `state` cell with a door seat and a strongbox seat.

## Prove and hand off

For supported independent terraces use `--interiors --walk` with `tools/city.py new-site`. From a prepared Gideon site with current maps, `embreex` and `RECAST` pointing to the Recast checkout, choose a fresh room directory and pass name.

~~~sh
python src/interiors.py
python src/roomset.py TrialRooms
python src/roomcheck.py TrialRooms --strict
python src/clearance.py TrialRooms --out Review/objects.json --strict
python src/door_pairs.py TrialRooms --out Review/door-pairs.json --strict
python src/daylight.py --rooms TrialRooms --output Review/trial-daylight.json
blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- TrialRooms --pass Walk01 --raw
~~~

The door check sweeps an actor from 2.25 m outside each leaf on the exterior and from the arrival back to the same leaf inside. It stands beside each hatch and at each gallery casement and reports facing, sill step and scale. Check for escapes among 16,384 enclosure rays per eye, then independently check bidirectional connectivity and swept paths on visible and collision geometry. Separate 3 mm floor contacts from deeper intrusions. Flag spaces without declared volumes as untested. Separately exercise routes with every reservation occupied and doors partway open. Repeat at several rotations to expose navigation grid alignment failures. Inspect ceilings, returns, corners and each landing from both directions.

With a current `atlas/rooms`, archive a trial using `python src/room_review.py --source TrialRooms`. Append `--comparison Gaol Review/Compare/Gaol01` for an existing verified comparison. Check image hashes and review each named view. After installation regenerate `survey/daylight.json` with `python src/daylight.py`, rebuild the almanac and check `python tools/inspect_city.py --daylight Shopfloor` from the repository root. Deliver the shell index, local transforms, daylight survey, unresolved services, route failures and camera evidence. Verify teleport pairs, follower recovery, ownership, activation, collision and animations with the actual game references before sign-off.
