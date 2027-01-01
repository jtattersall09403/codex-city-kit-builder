# Build an independent settlement

The example runs from a clean source checkout with no prebuilt city. It makes a small cloth market, not a claim of completed Skyrim art. Read the [brief](../examples/madderbank.md) beside the [authored plan](../examples/madderbank.json). An agent identifies streets, inferred heights, uses, omissions and the authority of conflicting views. The compiler takes measured data. It does not hallucinate geometry from pixels.

**No kit is made for one place alone**: settle first which kits the settlement uses, extends or needs new ([use, extend or make new](light-kit.md#use-extend-or-make-new)).

## From reference to geometry

Install the repository's Python requirements, g++ with C++17 and Git. From the repository root run the following commands with fresh output paths.

~~~sh
python tools/reference.py --input examples/madderbank.md --output work/cloth-source
python tools/reference.py --verify work/cloth-source
python tools/city.py new-site --input examples/madderbank.json --reference work/cloth-source --output work/cloth --walk
~~~

For artwork or a map follow [measurement and reference intake](references.md). Use the annotated JSON form for multiple views, compass panels, scale controls and independent holdouts. Retain the archive beside the site. Do not publish private inputs. The build records the input manifest checksum, measured summaries and plan. Retain the site-specific reasoning, crop IDs and uncertainties as extra fields in the plan. Make the design explicit enough to rebuild without any image model.

The command stages source in an empty temporary directory and uses the material scale table from [kits/materials](../kits/materials/scales.json). An alternative material library may supply --scales PATH. The walk test uses the pinned Recast source or RECAST pointing to a verified checkout. Without --walk, direct and graph tests remain outstanding. Failure preserves the diagnostic site. Choose a fresh output for a new run.

## Set out the plan

Use a simple name and unique IDs containing letters, digits, underscores and hyphens. Units are metres, positive east, north and up. Set datum to the top of the carriageway. Streets take a two-endpoint axis, width and optional runs. Side +1 lies on the left travelling along the axis. Side −1 lies on the right. Offset measures from the first endpoint to the nearest end of the run. Omit offset to centre it. Plots advance along local +X, reversing world order on the opposite bank. Width counts 3.2 m bays, depth is one to three bays per run, levels count 3.4 m storeys. The entrance bay is zero-based from local left. Select a service and board in the shop field. The example shows shade, lighting, balcony and dormer arguments.

The street compiler fits adjacent plots, a 1.38 m rising footway, stoops and shared firebreaks. It rejects overhang, impingement, repeated addresses and reversed entrance alignment. Every run needs at least two plots. Use separate straight sections for a junction and end the runs before the junction. The present street solver supports a single level. Angled returns, court boundaries and waterfront bearings require explicit local assemblies and their own approach tests. For a road that leaves the streets, add a `roadway` site node with its trace, width and the ground along it. The node settles its own levels, spans water on stock arches or slabs, cuts each pier to its bed and walls a shoulder that stands above its bank. Start it at the end of a street with `start` set to the datum. The site survey then lists the route under `routes` and the walk covers its centre, both flanks and each landing in both directions. See [examples/fenward-road.json](../examples/fenward-road.json) and the road chapter of the assembly guide.

Add top-level site nodes with piece, recipe or use and optional definitions from [compose](../kits/core/compose.py). Pose is east, north, elevation and counterclockwise degrees. Never scale interactive objects to fit. Add views with an eye, aim and lens. A negative lens sets orthographic width. Separate assembly nodes do not automatically acquire street addresses or tested routes. Add equivalent sites, paths, cameras and review rows before shipping.

Finish every edge of a street before looking at it:

1. Lay the ground flat up to each wall, tower and house: sample its height just outside the masonry, never inside, or earth shows through the wall's foot and paving climbs its face.
2. Where a footway stands above the ground beside it, build a wall with a coping (`roadway.revet`). Start it at the point where the two part (`close=.05`) and turn it once at a bend. Never leave earth to take up the difference.
3. Where a street passes along the head of a wall, carry its footway level to the back of the wall. Two footways that meet side by side at different heights need a wall between them, not a slope.
4. Begin a climb after the fork. Both streets are level where they part.
5. Where a paving outline turns, draw the footway from the outline itself. A triangle left inside the turn shows as a hollow.
6. Where a footway ends over open ground 4.5 to 40 cm lower, with no wall between, lay edge stones: call `edging.install(lib,put,rows)` last, once every street and yard is placed. It finds those edges itself and leaves kerbs on a carriageway alone. Never leave the side of the paving bare: from the street it is a dark line.
7. Build the outside with `KIT_PROFILE=game SURFACE_DETAIL=assembly` from the first day, and look at it in that setting. The full setting draws relief of a few millimetres that the normal map already shows, at five times the triangles ([cost](cost.md)). Rooms keep the setting they were built with.

## Verify and view

* `python tools/look.py work/<City> --check` walks the finished city in about two minutes and fails on two faults: a walked surface with no solid under it, and ground of 40 to 70 degrees over 2.5 m² and a metre high that is not a stair. Export refuses a city that fails. Cure the ground, not the check: a bank becomes a stair, a wall or level ground.
* The local atlas stores both triangle streams, oriented collision, sockets, material references and grouped placements. The site survey contains the resolved plans, footprint polygons, roles, entrance normals, load slots, approach points, street axes and cameras.
* Review/collision.json and Review/render.json contain per-station paths, error, clearance and floor evidence. Investigate missing ground at every chunk edge, including exact world zero. A watertight collision proxy can hide a visible gap.
* The survey also holds district.json and catalogue.json in the Gideon shape. A plan that moors a hull with a `berth`, `slip` or `landing` node gets survey/fleet.json, and one `arena` node gets plans/arena.json, so the mooring and seat-reach checks run on it. Put any other site plan a check reads (for example `open-yards`) under a top-level `plans` object; each entry is written as plans/NAME.json. Review/checks.json lists every generic check as passed, failed or skipped with the missing subject.
* Review/pending.json enumerates required work. No entry is automatically accepted by a successful build. Use the full [authoring recipe](../skills/derive-architecture-kit/SKILL.md) for grey and colour, full study grids, functional and engine checks.
* [Stage the independent viewer](standalone.md) after building shared maps and assets. The example ends at the ends of the street, so views beyond it include open sky.

For stills with the shared materials installed, run from work/Gideon. Use Blender and the prerequisites in the rendering guide. Set RAW=1 if the optional denoiser is unavailable.

~~~sh
ASSEMBLY=../cloth/atlas VIEWS=Market,MarketReturn,Loom__DyersSill,Roof PASS=Market01 RES=1280 SPP=12 blender -b --python-exit-code 1 -P src/render.py
python src/grain.py --atlas ../cloth/atlas --output ../cloth/Review/grain.csv
~~~

Captures stay in the site's own Review directory. Measure real navigation, visible contact, scale and silhouette changes after substituting any new recipe. Check the actual transfer in game before claiming runtime quality.

## Keep improvements reusable

| Observed failure | Correct the producer | Protect a second case |
| --- | --- | --- |
| Smeared wood | Grain axis, local UV and material generator | Swept rail, endgrain, turned cap and curved hull |
| Faceted loop or arch | Sample the true section before tessellation | Small forged pull and broad elliptical opening |
| Street seam | World-space field with shared plan coordinates | Oblique route through a chunk corner |
| House faces away | Placement frame, entrance normal and approach | Opposite flank after rotation |
| Joined street cuts a doorway | Bay allocation and corner bearing | Unequal neighbours with return |
| Stair collides with a flue | Floor layout, reservations and clearance | Narrower shop, extra floor and opposite stair |
| Repeated work on unrelated edits | Object, placement and view dependencies | Change a remote room, a local light and the sun separately |

Fix source, run the old and new cases, and compare actual geometry and timings. Keep an unexplained outlier open. Rewrite both skills from their sources as complete documents after a verified change.

## Generate enclosed residential cells

Include --interiors in the new-site command to make matching rooms for the street plots. The command derives door, gallery and window positions from actual wall placements, assigns the service programme, builds room geometry, verifies enclosure and runs object clearance. Include --walk to run direct and Recast checks for both indoor and outdoor geometry. A known object collision fails the build. Advisory access volumes and untested cases remain open. No reserved actor pose, load record, lock, container or workstation is a tested in-game object.

The supported residential operator uses two or more bays across the street front. Use at least three bays if the house is only one bay deep and needs a standing hatch. An additional dining or alchemy area requires at least three bays by two. A joined house with a blind party face must have a viable light and entry strategy on the exposed sides. Check every room, window and flue after each change. Independent landmark interiors use function-specific operators with separate specifications.

For an independent changed-size test from work/Gideon after preparation, run the commands below with a Recast checkout.

~~~sh
python src/housing.py --regression ../sixpines --walk
python src/clearance.py ../sixpines --strict --out ../sixpines/Review/objects.json
~~~

## Separate cost and detail trials

Default assembly meshes use real bevels, worked profiles, grain and displacement with a reduced sampling density. Use SURFACE_DETAIL=edge for a high-density test based on 34 mm crease sampling. Use MASTER=Leaf for a single dense master of a named part, or a comma-separated list. The latter is expensive. Audit the resulting scaled geometry, not just nominal spacing. A dense mesh can still have long folds and nearly flat triangles. Untested or visibly inferior reductions fail art review. Never ship a whole dense settlement by assuming the machine can render it. Measure the visible and loaded sets after culling and verify the target in game.

## Reuse the construction rules

Fitted dormers are a window and a separate folded apron. Supply the opening position, actual roof kind, number of bays, depth and eave to roofing.dormer_pose. Preserve both placements. The Soaker key encodes the slope family, tile run and roll alignment. roofing.fitted reconstructs it after a clean process restart. Use fittings.bend for open bars, fittings.hoop for closed rings and fittings.wicket for a protected transaction counter with unequal sill heights. The same operators work inside and outside.

The packed near mesh omits triangles buried wholly within another closed opaque solid of the same static. Relative movement, a material outside the opaque list, an open shell or a doubtful margin disqualifies the **covering** geometry. Independent instances cannot hide one another in this calculation. The test assumes the camera stays outside solid material. Compare burial.json to a fresh build with KEEP_BURIED=1. Recheck tangent and shadow continuity in the target engine. Contact, first-hit and normal comparisons belong alongside the cost reduction.

Room fitting runs after geometry generation, before the room hash. Inspect each room.json bearing record. An adjustment keeps the proposed position in the report and resolves a supported finish contact within the bounded neighbourhood. Unconfirmed support needs author review. Door hinge datums remain fixed. Revisit the reservations after selecting actual game furniture.

New capture receipts include the relevant binary ranges, placements, exposure, light context, camera and material inputs. They keep an unaffected view when the scene is reassembled. The shadow selection is conservative but cannot certify every indirect reflection or distant source. For structural lighting changes reopen affected views manually. Provenance never awards artistic acceptance.
