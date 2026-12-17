# Inspect the Gideon survey

Start at the repository root with CPython 3.12 and its standard SQLite module. The [inspector](../tools/inspect_city.py) reads the [bundled index](../cities/gideon/index) in memory. It needs no modelling software, game files, network connection or build. All results are JSON. The snapshot describes a **design draft**. Its measured routes, camera records and proposed activities have different meanings.

~~~sh
python tools/inspect_city.py
python tools/inspect_city.py --list
python tools/inspect_city.py Smithy
python tools/inspect_city.py 'West arena yard'
python tools/inspect_city.py --near -43 -40 3
python tools/inspect_city.py --schema
~~~

The first command shows the build revision, compressed database checksum, table sizes and review totals. Each run checks the database checksum and matches its build revision to the summary. For a text directory, open [hosts.tsv](../cities/gideon/index/hosts.tsv). Use an exact host key such as `building/smithy` or a case-insensitive label such as `Smithy`.

## Read a location

A **host** is a building, vessel, assembly, attached wing, open space or route. Its report includes the source description, recorded neighbours, door and hatch poses, public services, fitted emblems, fixture sockets, proposed activities, reserved interior connections, a parts count and review subjects. It also lists the ten closest destination records by straight-line distance from the host point. Each test mode can contribute a record. The reported walk distance starts at the test origin.

Distances are in metres from Gideon, with east along X, north along Y and water at Z = 0. Yaw in the index is counterclockwise in radians. A front faces local −Y. An assembly may use the position of its first piece and a road uses its first point. To find actual geometry, `--near E N RADIUS` intersects a square of that half-width with the horizontal bounds of placements at **all** elevations. A roof or long road can match even if its pivot lies outside the search. Inspect triangles before deciding a location is free.

Use `--sql` for one read-only query. Columns ending in `_json` contain encoded JSON. Check `--schema` for the tables and views in the exact build being used.

~~~sh
python tools/inspect_city.py --sql "SELECT neighbour,relation,via FROM neighbourhood WHERE host='assembly/arena'"
python tools/inspect_city.py --sql "SELECT piece,role,x,y,z,yaw FROM fixture WHERE host='building/smithy'"
python tools/inspect_city.py --sql "SELECT slot,signature,proxy,object_json,actor_json FROM reservation WHERE role IN ('smith','cloth','strongbox')"
python tools/inspect_city.py --sql "SELECT seq,service,policy,host,emblem FROM service ORDER BY seq"
~~~

* `placement.ordinal` points back into the exterior layout. `section` preserves the original group, while `host` identifies the owner used for queries. `piece` supplies triangle counts, materials and local collision. `socket` gives transformed positions. The `fixture` view selects common roles. A window or lamp socket still needs a lighting decision in game.
* `access` shows the independent door leaves, gallery doors and hatches. `reservation` describes future furniture or containers, including the object and actor envelopes in `details_json`. The seat and strongbox proxies are omitted from export. The smith and cloth bays retain their fixed structures and reserve space for equipment. The actual Skyrim bases, animation fit, ownership, stock and project IDs remain open. See [staging](argonia.md).
* `candidate` records suggestions and their basis. Check the approach, standing space, sightlines and traffic before assigning an actor. `service` follows the project audit when available. Check `meta` for availability. Hidden services have no public emblem. See [signs and services](services.md).

## Look up a motif

Read the [site choices](../cities/gideon/motifs.json) or query the prepared index. The following commands work without the lore repository.

~~~sh
python tools/inspect_city.py --motifs
python tools/inspect_city.py --motifs Watch
python tools/inspect_city.py --motifs Company
python tools/inspect_city.py --motifs Giovesse
~~~

Each entry separates the record from the artist's interpretation. Source paths are relative to the repository and revision in the result. Line numbers start at one and include both ends. A matching anchor establishes that the referenced passage was found. Check it in context before extending a claim. Entries cover a designed family of marks and can also explain a deliberate absence, such as the missing arms. An interior link identifies the shell, without implying a mark on every surface in the room.

Join `motif_placement` to `placement` for the exact exterior pieces. Join `motif_room` to `interior_trial` on `shell` for enclosed spaces. The optional `motif_attachment` gives a proposed game reference in survey metres and yaw radians. The original offset in `details_json` is relative to the named carrier. The Topal Bay Company retains a raised sail and star on the local shield. The alternate painted MarkTopal insert uses GuildBoard and has zero street placements. Its cloth has an independent candidate position for the project's existing mesh. Check the actual rod, cloth sweep, room openings, occlusion, overlap with the sign and game ownership before placing it. A placement proposal allocates no plugin records.

From the prepared Gideon working directory run `python src/motifs.py --project /path/to/skyrim-argonia` against the cited checkout. Run `python src/almanac.py` to rebuild the query index after the normal survey and daylight steps. Each assigned exterior piece or prefix has an exact distribution by section. Check every new service, patron-specific carrier, unmarked variant and placement. Test that moving the design to an unrelated host fails. The art brief, user direction, in-world account and extrapolation may have different authority. Record that distinction and never present a local design as established series heraldry.

## Follow the road

The castle anchor moved **21 m east and 45.38 m north** from the design point (104, 34) to (125, 79.38). Follow the single northern approach along Castle Road, then Giovesse, through the hamlet and up the stair. The original northern trace supplies the departure from the gate. There is no second parallel approach. Compare the last Castle Road endpoint with the first Giovesse endpoint.

~~~sh
python tools/inspect_city.py --sql "SELECT route,step,ax,ay,az,bx,by,bz,length,grade FROM segment WHERE route IN ('road/route-castle-road','road/route-giovesse') ORDER BY route,step"
python tools/inspect_city.py --sql "SELECT name,mode,origin,walkable,error,metres FROM destination WHERE name LIKE 'Giovesse%'"
python tools/inspect_city.py --sql "SELECT name,mode,continuous,worst_offset FROM corridor WHERE name LIKE 'Giovesse%'"
~~~

`segment` gives ordered design lines with three-dimensional length and grade as rise over horizontal run. Compare the collision and rendered geometry results. Inspect `destination.path_json` for the sampled route and `corridor.details_json` for local continuity. A route can reach an endpoint by going around a blocked segment. Recheck both directions with actors in game.

## Trace a door to a room

Interior work can proceed alongside exterior review once that host's footprint, levels, entry and return have stabilised. Start with `enclosed_programme` to find the intended destination. Read `interior_access` for the exterior anchor and `interior_trial` for any registered shell, local return pose, arrival and cameras. Revalidate the pair whenever the host moves. A brief may cover an open craft or linked wing. A reserved connection alone supplies no playable room.

~~~sh
python tools/inspect_city.py --sql "SELECT brief,slot,shell,return_json,arrival_json,status FROM interior_trial ORDER BY brief"
python tools/inspect_city.py --sql "SELECT f.brief,f.zone,a.fixed,a.game_references_json,a.actor_positions_json,a.fit FROM interior_function f JOIN interior_allowance a USING(place,seq) WHERE f.place='gideon' AND f.seq=15"
python tools/inspect_city.py --sql "SELECT exterior,required_test,status FROM interior_review WHERE brief='Ruction Ring'"
~~~

The public **Arena** has its own street gates. The underground **Ruction Ring** uses `West arena yard/entry.1`. Its trial shell opens at street level (+2.616 m). A 29-riser flight drops 5.220 m to the gallery. The fighting floor lies another 0.680 m below. Check both gallery routes to the screened fixer and both fighter approaches. Keep the transaction off public signs. The Giovesse hatch leads to a separate underground brief.

`interior_brief` holds the programme. `interior_furnishing` and `interior_allowance` reserve room and activity space. Read their sweep and pending fit fields before selecting a game object. Empty `room`, `passage` or `marker` tables mean that surveyed boundaries, traversals or activity points have yet to be recorded there. Check the trial and review records independently.

## Review and refresh

~~~sh
python tools/inspect_city.py --sql "SELECT subject,view,status,issues_json FROM unresolved WHERE subject='West-arena-yard-district' ORDER BY view LIMIT 10"
python tools/inspect_city.py --sql "SELECT view,near_shapes,near_triangles FROM cost ORDER BY near_shapes DESC LIMIT 10"
~~~

A camera can belong to multiple subjects through the inspection records. Use `membership` to trace a subject to its pieces. Consult the [field register](register.md) for current and stale evidence and the [performance guide](performance.md) for what the cost estimates measure. Only an explicit review decision can approve a subject.

After the [build and review](../README.md), inspect your regenerated snapshot with the same tool.

~~~sh
python tools/inspect_city.py --index work/Gideon/survey/index Smithy
python tools/inspect_city.py --index work/Gideon/survey/index --sql "PRAGMA integrity_check"
python tools/inspect_city.py --index work/Gideon/survey/index --sql "PRAGMA foreign_key_check"
~~~

Expect `ok` and an empty list respectively. Compare revision, counts, service availability, changed placements, slot identities and outstanding checks before publishing. Reconcile role and ordinal changes against downstream assignments. Keep `summary.json`, `hosts.tsv` and `city.sqlite.gz` from one generation together. Edit the [authoring source](layout.md) and rebuild to correct a record.

### Exposed paving

Use the measured layer table to identify which pieces can receive static dressing and which are buried foundations. The 25 cm probe grid estimates coverage. It does not certify gaps narrower than the spacing. Every zone also has a separate approach probe. The host description retains the design point and geometry.

~~~sql
SELECT h.label, p.piece, p.id, v.x, v.y, v.z
FROM paving AS v JOIN host AS h ON h.id=v.space
JOIN placement AS p ON p.id=v.placement
WHERE v.arrival=1 ORDER BY h.label
~~~

Check the arrival against the final game collision after terrain substitution. A crossing at a different height can share these plan coordinates.

### Bearing measurements

`python tools/inspect_city.py Company` returns `sign_supports` alongside the patron and mark. The [mounting check](services.md#fit-and-inspect-the-ironwork) is repeated from the packed triangles at index time. Join `sign_fit.mark` to `sign.placement` and `sign_fit.board` to `placement.id`. Offsets are signed millimetres. The first four readings correspond to the bolt sockets in order. The other fifteen traverse three rows from bottom to top and left to right in the local frame. Missing support yields a null worst distance. Check `valid` and `obstructions_json` as well as the offsets.

### Trace an image back to a placement

Use the original uncropped Blender district frame and the exact pose file used to render it. Coordinates are integer pixel indices from the upper left. In the workspace run the following, substituting your real raster size and camera key.

    python src/screenray.py BadgeSail --size 920 690 --pixel 375 366 --pixel 200 250

The [pixel tracer](../review/screenray.py) intersects the full assembly, using two-sided triangles and positive depth. It returns the nearest piece, owner, packed group offset and local triangle, side, position and distance per pixel. Supply `--level 1` for a distant render, `--poses path.json` for an archived pose set, or repeat `--skip ORDINAL` to investigate the surface behind a foreground object. A null hit can mean sky. Reproduce the lens, image aspect, version and placements before interpreting a miss. The tool assumes the district camera and a horizontal sensor fit. Browser captures, room cameras, depth effects and refracted or transparent surfaces require separate checks. A visible roof below a chimney still needs a physical bearing test.

### A street can pass a route test and still have a lip

Run `python src/aproncheck.py plans/toll-walk.json` in the prepared Gideon directory. The selector lists every ground layer under the crossing. Set the ray ceiling above the highest paving and below any overhead structure. This measures vertical support at discrete samples on the selected meshes. It cannot replace collision inspection in the Creation Kit or a swept test of obstacles above ground.

Compare [before](../cities/gideon/research/toll-before.json) and [after](../cities/gideon/research/toll-after.json) over 40,461 points. Worst absolute changes northward over 20 mm fell from 218.321 to 2.158 mm. Eastward over 40 mm they fell from 104.258 to 1.794 mm. The number of samples without a kit collision proxy fell from 39,291 to zero. Terrain and proxy coverage are reported separately so terrain cannot conceal a missing ramp.

The 95th percentile absolute visible to combined collision difference is 14.54 mm. At the yard end (-70.76, 17.49 m) the positive offset reaches 40.551 mm. Recheck that corner against final LAND and final collision in the project. The current terrain is provisional. These values describe this crossing only.

The optional `limitsMM` fields define a regression check for a continuous ramp at these pitches. Build and survey enforce it. The 42 mm ceiling guards the existing worst offset while its final LAND fit is outstanding. It does not approve that offset for gameplay. Respecify limits on changes of pitch, and split the sampled area at deliberate stair risers.

## Banner review for place drafting

Run `python tools/inspect_city.py --banners` for counts and coordinates. Add a host label such as `Courthouse` to narrow the results. Each panel has its own row. Count installed banners with `state='installed' AND motif IS NOT NULL`. For separate references use the placement ID to find the carrier pose. A panel's hanging rail can be several metres from its mesh origin, especially on curved arena seating. All lengths are in metres. Angles are radians counterclockwise, with the default front facing south.

| Mount | How to handle it |
| --- | --- |
| Separate | Check the existing art at its surveyed rail centre. Use the recorded placement for a replacement. Check its sweep, origin, scale and adjacent windows. |
| Embedded | Coordinates belong to the named interior cell. Edit or suppress the panel in its source operator and rebuild before adding replacement art. |
| Socket | This is an empty position. Exclude it from replacement orders. |
| Proposal | This is a potential location only. No reference is allocated. |
| Other cloth | Awnings and the seven swatches of one shared valance are tracked separately. |

The first survey covers 47 separate references and 38 panels embedded in 17 interior shells. The 22 empty sockets and one proposed Company banner are outside that total. The observed panel count does not assign a faction, require replacement or nominate a political outcome.

### Records Court

The stair, pediment and landing form one support. Do not add the normal entrance pad here. Six empty notice slots on WritFrame serve later readable objects. The session bell is a separate assembly with pull and sound markers. No script, sound record or readable item is included. Check the bell approach, reading position, sideways passage and entrance independently in both route graphs. The stripped plinth in the Giovesse ward is not another white Twyllbek column. Its empty holes describe lost work without identifying the missing object.
