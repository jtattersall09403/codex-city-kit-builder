# Level 2 · Build interiors around daily use and exploration

## Start with the people and the section

For each building, trace a visitor, a resident and a delivery from street to destination and back. Who may pass the keeper? Where does a wet cloak dry? Can someone reach a rented bed after the kitchen closes? Answer from the local dossier, quest beats, service records, measured plans and player-height studies of comparable buildings. Cite the source and date for each constraint. Mark proposed uses separately from confirmed occupations.

Turn cultural evidence into choices about rooms. A household that entertains at the threshold needs a sheltered reception bay and a screened family route. Communal cooking changes the hearth count, smoke path and distance to the eating area. In a floodplain, test a raised sleeping deck against the wet landing and roof pitch. Derive these choices afresh for each community. Keep the original builder, later adaptations, present users and possible encounters distinct.

As soon as the footprint is stable, develop the interior alongside the exterior. Draw each floor, its ceiling, openings, load paths and a section through the stairs. Graph public, private and service connections. Record which edges admit followers, require permission or change level. Keep open markets, outdoor rings, decks, courtyards and porches outside. Attach dependent wings to the parent interior. Schedule a separate cell only for an enclosed destination with a surveyed load door or hatch.

## Derive the inside of every visible building tradition

When starting a different architectural culture, compare the actual inherited room shell with a similar-use predecessor room. Identify dominant ceiling and floor construction, wall lining and openings, structural rhythm, circulation structure and fixed fitout. Reuse working room measurement, floor cuts, doors/teleports, stair and access engineering, lighting/activation reserves and geometry validators. Select or create culturally appropriate visible wall sections, supporting bays, spanning structures, overhead profiles, floor layouts, openings, built-in furniture and finish. A modest dwelling, public hall, shrine and workshop of the same culture should share appropriate techniques at different ranks and spans; similar use in another culture may call for different geometry. General-purpose rectangular room machinery is useful where its shape fits the exterior and tradition. An inherited room dressed with different paint or furnishings alone needs further cultural-identity review.

Make an actual section through wall, roof/ceiling, floor, stair and each opening from the exterior survey. Keep visible depth, structure and daylight corresponding across both sides of the envelope. Keep the existing room service/quest obligations, native forms and independent user/support datums while changing construction. Choose actual new room material and fixed fitting primitives at Level 1, prove a second room size, use or fit at Level 2, and author each installed room's character at Level 3. Review the human-height neutral grey section and finished counterpart in ordinary daylight against a fresh reference study and controlled predecessor comparison; check a held-back room or view. Reopen inherited visual evidence for altered construction. Apply [cultural identity acceptance](evidence.md), the whole-room measured checks below and the actual game export workflow; neither a sound route nor an attractive generated picture is a culture-specific pass.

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

## Batch furniture and wall dressing by use

Inventory the entire programme before detailing the first item. Use a row per place and activity, linked to family, occupant, authority, required items, intentionally bare surfaces, native exclusions and alternative host. Group by how the object is supported and used. Plan across rooms, courtyards, stalls, porches and working edges. Split fixed stock, native interactives and loose items into distinct outputs. An adjoining return inherits its host's constraints unless evidence establishes an independent room.

- Build counters, shelves, benches and work surfaces in width and load series. Assemble every variant in one trial library. Test against short walls, corners, raised floors, stairs, shutters and reach positions. Preserve different reading, serving, storing and crafting heights. Compare occupied and empty arrangements.
- Batch wall details by anchor and purpose. Try a cup rail, rain pegs, belt hooks, a ventilated drying bar, a protective skid and a sacrificial rub board together. Vary backing, profile, material, fasteners, handling and moisture by use. Add art, stone recesses, textiles, lighting, civic marks or repair scars only where the room justifies them. Leave deliberate quiet surfaces and protect focal views, fire clearances, windows, secrecy and circulation. Verify each host separately with its actual attachment depth and load.
- Check the entire usable prism above each support. Clip actual near, mid and collision triangles against the finite support footprint and required free height, including vertical faces and edges between ray samples. Use downward probes for bearing and flatness as well. Exclude side uprights, rear cleats, bevels and fasteners. Intersect the safe regions across all required streams, allow a measured margin and test the actual item footprint, retrieval and sweep in the installed frame. Repeat on exported geometry. A top grid alone can miss a narrow obstruction.
- For seats, beds, workstations and containers test the native record, ownership, user approach, animation, moving envelope, exit and adjacent occupants for every placement. Preserve locks, contents, keys, reset and persistence decisions. Keep offline and runtime results separate. Recheck loaded room routes after each shared repair. Rejected placements and unbound records remain explicit.

Use the [sweep and replay procedure](evidence.md) for every revision. Count proposed, generated, placed, independently checked and accepted cases separately. A useful variant may fail in a second context. Record the reason and change its mount, choose a different piece or leave that wall clear.

## Furnish the place and preserve usable objects

For a furnished commission author the entire permanent installation at each site, indoors and outdoors. Check every visible item against the gameplay record before combining geometry.

- Build inert fixed stock and trim, including fittings, shelving, benches without use, mounted decoration and permanently attached goods. Keep each supporting face's local frame, usable polygon, holes, thickness, free height and permitted load. For an authored still life record the remaining clear top as well as the occupied area.
- Place usable seats, beds and workstations through tested functional bases. Keep their own record, model origin, markers, enabled sides, animation, workbench data, effects and links. Build custom surrounds around the full movement envelope. For a custom look verify a compatible donor or paired marker in game before reuse. Keep the visible object unique. Never bake an openable container, activator, harvest, pickup, physics item or working station into the fixed mesh.
- For each remaining reference provide stable space and item IDs, intended user and owner, reason, allowed exact record choices, a measured relation and follow-up actions. Give each reserve a unique role. For tops record the specific support and height interval. Resolve against current local game and mod records. Prior uses can suggest combinations. Measure real geometry and marker transforms in the current room. Solve all contents together. A changed surface, owner, winner, session or model requires a fresh check.
- For Argonia use the kit checkout's tools/finish_items.py and its city manifest when present. Read cities/thorn/ITEMS.md for the contract and its limits. Keep local catalogues private. Require every requested placement, open walk and distinct user position and review the complete batch before applying. Reconcile deletions and existing edits individually. Bind ownership, state, inventory, reset and scripts on the game side. Test every enabled place individually with the player and intended NPC, including access, prompts, entry, action, correct recipe or reward, exit, follower routes and reload. Keep unobserved behaviour pending.

## Follow the light

Check the window pattern on both faces. Register room and street frames to the same entrance. Cast paired rays perpendicular to each plate, starting outside each reveal. Record the first material, horizontal and vertical runs of bars, centre hit and lateral offsets on both mesh cuts. Two coincident sockets can conceal incompatible grids. Measure the distance of every disagreeing ray from the nearest intended bar edge. Separate bevel and wear differences from missing or shifted members and confirm the coverage again after native packing. Sample blind bays and fixed shutters too. Keep blocked axes visible in the handoff. A geometrically paired opening still needs a lighting decision.

Match each daylight socket to a pane on its own exterior host. Transform through both door frames. Record shell, slot, inward direction, local and exterior points, receiving piece and state. Survey sill to head, bars, shutters, adjoining walls and roof blockage. Distinguish water surfaces from glass. Leave unmatched openings disabled. Cast outward from each one on the exterior and note the first surface, its owner and distance. Record the decision, the game light and that measured basis in `plans/daylight-decisions.json` under the opening id without its millimetre tail, with the reviewed local position. An opening that moves more than 25 mm invalidates its note. Switch off direct shaft light with the opaque hatch. Keep sealed holds on fixture lighting.

In Skyrim separate pane glow, light spill and time control. Resolve actual `LIGH` records and radii independently of render watts. Argonia targets at most six overlapping lights including four shadow casters at a point. Check walking and work heights, shared meshes, weather, waiting, reload and re-entry from dawn through midnight. See `docs/daylight-skyrim.md`.

## Design a dungeon that players can read backwards

Plan every dungeon, cellar, hideout and quest-linked interior with [the dungeon guide](dungeons.md): run the quest brief first, then plan the play, fix it to the exterior and prove it. This chapter still governs its rooms, joinery, light and reservations.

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

`roomset.py` builds every room from the game's light cut by itself, for a trial and for `--export`. Judge its pictures on that cut, since it is what the player sees. The master, which `KIT_PROFILE=source` gives, is for editing a piece and carries four to twelve times the triangles; the exporter refuses it. A tool of your own that builds rooms calls `roomkit.light_cut()` before its first piece. When you model a fitted piece, give triangles to its outline and to what a hand or foot meets, and leave what stands out under 3 cm to the normal map. Read the triangle count `roomset.py` prints for each room: a home's shell stays under 140,000, a hall or temple under 500,000 with everything in it. If a room is over, cut lean the ceilings, lamps and ironwork first (`roomkit.LEAN`), measure how far their faces moved, and leave the walls and floors that furniture stands against. Join a room of many small pieces with `roomkit.joined`.

The door check sweeps an actor from 2.25 m outside each leaf on the exterior and from the arrival back to the same leaf inside. It stands beside each hatch and at each gallery casement and reports facing, sill step and scale. Check for escapes among 16,384 enclosure rays per eye, then independently check bidirectional connectivity and swept paths on visible and collision geometry. Separate 3 mm floor contacts from deeper intrusions. Flag spaces without declared volumes as untested. Separately exercise routes with every reservation occupied and doors partway open. Repeat at several rotations to expose navigation grid alignment failures. Inspect ceilings, returns, corners and each landing from both directions.

With a current `atlas/rooms`, archive a trial using `python src/room_review.py --source TrialRooms`. Append `--comparison Gaol Review/Compare/Gaol01` for an existing verified comparison. Check image hashes and review each named view. After installation regenerate `survey/daylight.json` with `python src/daylight.py`, rebuild the almanac and check `python tools/inspect_city.py --daylight Shopfloor` from the repository root. Deliver the shell index, local transforms, daylight survey, unresolved services, route failures and camera evidence. Verify teleport pairs, follower recovery, ownership, activation, collision and animations with the actual game references before sign-off.

### Measured multi-fixture handoff

Give every fixed geometry fixture a stable authored instance identity and a
model-local support polygon, surface elevation and orientation, an explicit
placement transform and actual exported-model digest. For multiple stocks
in an atlas identify the exact stock piece, not only the whole atlas file.
Hand over user reach/approach reserves and the named native record obligation
separately. Resolve every requested loose item against the current measured
geometry and all nominated fixtures in a single room context. Validate
contact at the chosen support, overlap, route clearance and exact intended
item IDs; refuse stale or moved supports, silent omissions and partial
staging. Compare one multi-fixture cold solve against earlier independent
measured support cases, with deliberate overlap and stale-input failures.
Keep runtime pickup, activation, settling, containers and animation markers
explicitly unverified until tested with the actual native records.

### Measure actor support independently of the fixture

Resolve each user point with rays down through both actual render and collision geometry over the actor's foot-support footprint. Select the connected walkable floor near the intended level, check centre and perimeter height variation, riser/step limits, headroom, approach and return. Require both streams to provide continuous bearing and a clear personal reserve. If there is a different level, stepped floor or pedestal, keep that difference explicit: the standing datum belongs to the floor actually carrying the actor. The fixture origin and individual board or worktop support heights belong to the object. Do not compute the standing Z from the board height, model bounding box or fixture base. In the placement record preserve independent room-local actor XYZ/yaw, fixture transform, exact board ID and support_z_m, with the measured host digest. Check the actual native marker transform separately after binding a usable form.

Before a room or exterior fixture solve, apply the imported-atlas freshness gate in [the evidence chapter](evidence.md). Freeze the host, compare full source and atlas receipts and actual decoded geometry, then solve the complete set of items and user reserves against the current geometry. Test several floors, boards and approaches together; include a deliberately displaced or stale fixture, wrong-height board and obstructed standing point. A synthetic asset placement establishes a geometric relation only. Preserve unresolved real native item forms, ownership, activation and runtime checks.
