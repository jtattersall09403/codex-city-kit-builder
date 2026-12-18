# Dungeons and quest places

Use this for every dungeon, cellar, cave, crypt, vault, hideout or other hostile or quest-linked interior. Follow [functional interiors](interiors.md) for rooms, joinery, light and reservations. This guide adds the brief and the play.

## Read the records before drawing

Run the bundled brief on the place before any plan. It reads the project's place tables, region notes and quest lines without changing them.

~~~sh
python scripts/quest_brief.py "Gideon South Watch" --out Review/Briefs/SouthWatch.md
python src/quest_brief.py giovesse --project ../project
~~~

In a prepared site the script is src/quest_brief.py. It searches ./project, ../project and work/project. Pass --project for another checkout. It reads the skyrim-argonia layout, tables in newworld/story/data/db and design notes in story/design; pass --tables and --design for a project that keeps them elsewhere. Keep the brief with the review evidence and out of the kit.

List every promise the records make: who holds the place, each fight and where it happens, each container and its lock, each named object, each entrance with its measured position, each route the quest allows such as force and stealth, wildlife, hazards, the approach and what the player is told. Turn each into a room, a route, a sight line or a reserved footprint. Report a promise the build cannot keep or that two records contradict. Never settle it silently. Where the script finds no quest, say so in the report and design from the place records. Where it finds no project, say that no records were read.

Reserve space only. Leave project IDs, inventories, lock levels, keys, actors, traps and quest logic unset.

## Plan the play

Draw the chamber graph before geometry. Mark the entrance, the goal, every lock and its key, each fight and each reward.

* Give the place a loop or a second approach. Compare the cost of the way in and the way out separately. A long descent earns a short return near the goal that is closed from the entrance side.
* Show the next flight or drop before the player commits. Reveal the goal early through a grille, a gap or across water, then make the player travel to it.
* Give each side chamber a purpose the structure explains. No dead end is required to finish.
* Where the records allow stealth, give a second line past each watch position with cover, shadow and a different height. Where they promise a fight, give the room width, cover at two ranges and a way for either side to fall back.
* Put the boss where the records say. Give that room one clear approach, room to move and a view of its door.
* Keep the cache beyond the hardest point. A hidden room needs a visible cause: a draught, a floor change, a sealed arch, a stain or a misaligned wall.
* Let fixed structure show function and history. Use drainage, repair, soot, scavenging and the builders' order of rooms as route cues. Never rely on loose props.
* Pace by contrast. Follow a tight passage with a tall or wet room. Vary light, sound of water and floor.

Use the Creation Kit [first](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_1) and [second layout tutorials](https://ck.uesp.net/wiki/Bethesda_Tutorial_Layout_Part_2) for the walkable sequence and reversible seams, [optimization](https://ck.uesp.net/wiki/Bethesda_Tutorial_Optimization) for bends and room portals at physical openings, [clutter](https://ck.uesp.net/wiki/Bethesda_Tutorial_Clutter) for route cues, [traps and prefabs](https://ck.uesp.net/wiki/Bethesda_Tutorial_Traps_and_Prefabs) for pacing and safe reach of exits, and [navmesh](https://ck.uesp.net/wiki/Bethesda_Tutorial_Navmesh) for landings. Use [nonlinear dungeon design](https://thealexandrian.net/wordpress/13085/roleplaying-games/jaquaying-the-dungeon) for loops, vertical links and alternate approaches. Compare a built Skyrim place of the same kind before fixing the plan, such as [Fort Hraggstad](https://en.uesp.net/wiki/Skyrim:Fort_Hraggstad) for a guarded descent or [Abandoned Prison](https://en.uesp.net/wiki/Skyrim:Abandoned_Prison) for water, barriers and side views.

## Fix it to the exterior

Draw the descent from the exterior datum to the lowest footing with shaft length, landings, vault thickness, water level and neighbouring foundations. Hold every recorded entrance at its measured exterior position. Measure cover against terrain, foundations and adjacent cellars. Drain it above or below the water table. Inspect the return approach from below before fixing a teleport marker. Make the short return recognisable from either side.

At **Castle Giovesse**, seven residents live below the keep. Ghosts and restless dead haunt the ruin. See `story/design/world/regions/kotherra-mangroves.md` lines 113–125. In Gideon’s interpretation, scavenged lamp arms and cool vent light mark an abandoned prison. Leave encounters unassigned and the hatch escape clear. Place Tavia’s former cell behind its rusted door and the gaoler’s chest reservation in the walled bay east of the inspection hall, where both routes meet. Keep the ward tower as an exterior only. In the lower gaol the ladder covers the full 3.8 m shaft to the court hatch. Two flights each descend sixteen 180 mm rises. Walk past the former post toward remand and return via the cistern. Test each route with the other blocked.

Pass the same `plans/gaol.json` specification to `gaol.register(lib, spec)` and `gaol.rooms(spec)`. Use unique 5.6 m bays, shaft at (0,0), reciprocal exits at matching levels and free walls for brackets. This kit takes east or north descents, east–west bridges, west-facing cells and archives and one walled `state` cell with a door seat and a strongbox seat.

## Prove it

Walk every route in both directions and with each alternative blocked in turn. In a prepared site `python tools/city.py interiors` does this for every shell whose record gives a quiet and a direct route: `src/watchproof.py` tests sight from each watch position along each lane with the other lane blocked, a control with both blocked, the goal seen from the arrival and the cover below terrain. It also runs `src/door_pairs.py --strict` on every load door and hatch from both sides and, for shells named in `plans/occupancy-states.json`, `src/room_occupancy.py --states` with gates open, seats taken and secondary origins. Sample headroom, step height and body clearance along the lanes and at each fight. Close the enclosure from the arrival and every inspection eye. Confirm all destinations share one bidirectional navigation component on visible and collision meshes. Check each reserved container, actor position and animation sweep for access. Render grey and textured views from the arrival, each decision point, each watch position looking along its sight line, and the return.

State in the report which records were read, which promises are met and where, which are open, and the in-game checks still required: teleport pair, final navmesh, follower recovery, door and gate swings and an actor test in each direction.
