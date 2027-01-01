---
name: derive-architecture-kit
description: Derive reusable modular architecture for a new culture from artwork, a map or a written brief. Use for physical stock, flexible kit design, settlement planning and Skyrim SE validation.
---

# Derive an architecture kit for a new culture

Start with an illustration, a map, a written brief or a combination. Produce a family of reusable building and interior generators, a settlement assembled from them and evidence that both work at player scale. The new culture supplies the construction methods and visual language. The reference implementation supplies tools and tested engineering approaches.

**Work in broad parallel sweeps.** Start each level with a complete inventory and an illustrated comparison across its families. Use the [batch procedure](references/evidence.md) to generate many related pieces together, group failures by cause, repair shared operators and replay all affected cases. Include [furniture and wall dressing](references/interiors.md) from the first stock pass. Keep the ordered level gates and individual evidence requirements.

## Start from what every kit shares

Before anything else follow "Starting a kit" in [the light kit](https://github.com/jtattersall09403/codex-city-kit-builder/blob/main/docs/light-kit.md): find or add the kit's row in the register, take the shared code, recipes and methods with this culture's own settings, and declare what is its own. Read [materials and methods](https://github.com/jtattersall09403/codex-city-kit-builder/blob/main/docs/materials-and-methods.md) before painting a surface or joining two pieces. Write what you learn in the city's `lessons.md` as it happens.

## Start a city with its streets

From the first brief and generated panorama, design the ordinary joined houses and the outdoor spaces together. Show continuous runs turning corners around full blocks, a readable hierarchy of streets, occupied backs and deliberate openings. Give each open space its own use, focal feature and dressing, down to the rear lanes. Derive kit roles for making these joins and spaces as well as for the landmarks. Follow [concept review](references/evidence.md) before committing to a plan. Where the client requests approval, present the overall views first and wait before dimensioning or building.

Keep the approved images in sight on every pass. Use [the evidence loop](references/evidence.md) to compare all twelve cells of the kept study with grey and textured renders, repair the source and verify again. Trace [terrain, ownership, banner permissions and working land](references/site.md) through to gameplay. For a furnished commission build all fixed dressing and author the placement of usable furniture and remaining items [inside and out](references/interiors.md). Update the dated [progress record](references/delivery.md) with each review.

For every substantive change, [inspect the enlarged matches](references/evidence.md) for A1 through D3. Choose actual rectangles by feature, including another camera when needed. Check grey and finished pairs and the same lens at the distance switch. [Measure the game cost](references/skyrim-se.md) of repeats and check actual lamp positions before relying on packed counts. Carry open defects and the next test into the register. Gate imported room or exterior atlases against their current source scope, measure actor support independently of furnishing surfaces, and keep material diagnostics separate from installed lighting. Use the corresponding detailed procedures in the technical chapters.

## Design the new culture through its construction

Reuse the reference implementation's engineering: reliable geometric primitives, materials and wear operators, measurements, collision, movement tests, export, native interfaces and review. Derive the new culture's visible sections, proportions, structural systems, joins, openings, surfaces and daily-use fixed furnishings from its own sources. Give each building family a specific exterior and matching interior; map documented, inherited, mixed and proposed construction separately. For each new visible family establish and test the [cultural identity acceptance](references/evidence.md) before relying on it. An inherited skin, trim change or passing fit check does not demonstrate a new cultural result. Use culture-specific construction hooks and test that the proven reference defaults remain unchanged.

## Establish the brief

1. Record the client’s goals, game and renderer, period, geographic frame, camera reach, required places, exclusions, integration format and target machine. Separate fixed requirements from choices that may adapt. If the only input is prose, draw a dimensioned plan and generate independent views to test the interpretation.
2. Open the project’s lore, place, service, settlement and gameplay records. Find real visual references for each tradition, time layer, construction method, building use and interior. Include ordinary homes, street edges, roofs, foundations, loading infrastructure and neglected places. Keep sources, dates, captions and the specific decisions they inform. Label extrapolation. Keep private references out of distributed assets.
3. Preserve the source views and map. Use the [evidence procedure](references/evidence.md) to calibrate scale, reconcile conflicts and compare every part of each view. Infer the settlement’s topology, major works, silhouettes, proportions, street hierarchy and density of detail. Record which views support each decision. Use the authority of the map for location and the artwork for built form unless the brief changes that order.
4. Create an independent namespace, origin, material registry, catalogue, task register and place graph. Build a table of occupants or builders by era, available materials, load path, openings, joints, roof drainage, adaptive reuse, decoration and characteristic damage. A river market built inside an older fortress may inherit stone piers, insert timber shopfronts, then gain fibre shutters and a tide line. Give the layers distinct owners. Do not assume this particular history elsewhere.
5. List the smallest useful set of construction roles. Map every visible requirement and inferred hidden counterpart to an owner. Include ground, boats, interiors, crossings and transitions when called for. Record access and structural constraints before drawing the profiles. Dimensioned plans and test fixtures are useful from the start. Build the first visible asset with its intended construction, finish, wear, scale and game representation.

The implementation lives in [City Kit Builder](https://github.com/jtattersall09403/codex-city-kit-builder). Read its README, docs/layout.md, docs/references.md and docs/new-settlement.md. From the checkout root, these commands exercise the reference intake with a written example.

Use CPython 3.12 in a virtual environment. Install the pinned Python dependencies. The walking example also uses Git, Bash, a C++17 compiler (g++) and the project’s pinned Recast source. Set RECAST to an existing verified checkout for offline use.

~~~sh
python -m pip install -r requirements.txt
python tools/reference.py --input examples/madderbank.md --output work/cloth-source
python tools/reference.py --verify work/cloth-source
~~~

Replace the example with the new brief or annotated manifest. Measure the references and author the plan. The compiler accepts explicit geometry and placement data. Do not inherit the example’s dimensions, service symbols, street system, place names or review results by accident.

## Work at three levels

Set out the whole settlement coarse before finishing anything: every mass, street, opening, stair and door at its true size, painted from the shared sheets, walked and costed (docs/light-kit.md, The order of work). It finds plan faults while they cost minutes, and it says which materials and parts the place needs, how often and how near. Then raise all three levels together in rounds. The levels say who owns a fault. They are not gates.

A wall that leans carries its bands, courses and wear in its own plane: ask each one for its distance from the wall at the height where it stands (`ringstrip(..., lean=...)`), since a band set off from the wall's top line is inside the wall a metre lower. Wear at a wall's foot starts from the street beside it, asked again at the height where the wall meets it, so that it climbs with a stair. Give the great buildings every step of finish the houses get, from the same functions.

Before every export run `python kits/core/lite/walked.py <city>`. It walks the made game files from each standing point and door, outside and then in each room whose models are in the export, and lists three faults that pictures miss: a foot that falls through (a drawn step whose solid lies lower or elsewhere), a solid that hangs where the air is drawn clear (a flat block at the eaves under a pitched roof, a wall's block wider than its stones), and a floor nobody can see (a solid to stand on with nothing drawn over it). Make each solid from the same numbers as what is drawn over it: a roof's blocks follow its slope, a stair's ramp starts and ends at its own first and last step, never at a height or a loop's leftover of its own, and a wall's block starts from the outline of the stone foot that stands out before it and leans back to the wall (`collide.prism(..., foot=(outline, top))`, both from the one function that draws the foot), which costs no block more. An opening through a wall is as deep as the wall: with the hole, draw its sill from the floor of one side to the floor of the other, both jambs and the underside of its head, and make the sill's solid from that same sill. Two rooms made as two models meet at such a sill, and one of them owns it. Every way keeps 2.1 m clear under the solids. Wall panelling, rails and skirtings end at the door jamb and at the face of a column, and none is made on the bay a column fills: two things in the same space show through each other from every side.

Keep one ordered register. Start each round with separate parallel assignments when authorised. Give each agent a construction family or investigation, private outputs, shared coordinates, required measurements, visual comparisons and one regression to prevent recurrence. Keep one integrator. Refill free assignments with independent work from the round's list. Send the user useful stills from each lane regularly. Share the most informative failures as well as successful changes.

**Finish only when every in-scope subject at every level has an evidenced review of at least 90%, seen in its street or room.** A strong average cannot compensate for a missing family. Work on a level never waits for another level to reach its mark. A new defect goes to the lowest level that can prevent it everywhere. Preserve achieved milestones and recheck the actual affected outputs. Follow [review and handoff](references/delivery.md) throughout.

### Level 1 · Physical materials and pieces

Own the fabrication process, indoors and outdoors. Read [construction](references/construction.md) and [Skyrim SE delivery](references/skyrim-se.md) before implementing geometry. Build the shared tools for stock sections, bearings, profiles, joints, directional wear, geometric relief, native textures, coating and dirt. Make the proper finish automatic for a newly generated piece, including a small fixing or motif. Keep colour, weathering, staining and dirt separately controllable.

Reject perfect planes, straight runs longer than a few centimetres, uniform curves, faceted highlights, random noise and generic bevels on exposed work. Keep hidden registration surfaces reliable. Put contact, silhouette, shadow and major losses in geometry. Bake subordinate relief from calibrated full-detail masters into 2K or 4K sources with appropriate game shading. Generate efficient near and distant representations, collision and material batches through the same code path. Verify actual compressed maps, exported meshes and lighting response before handing a family to kit authors.

Inspect one of every distinct detail in grey, colour and raking light. Test multiple sizes, materials, finishes, orientations, wear states, returns, underside, repeats and distances. Test assemblies only as fixtures for the stock under examination. At 90% the next author can request a part by dimensions, material, fabrication, contact and exposure without writing mesh or shader corrections.

### Level 2 · Flexible modular kits

For any dungeon, cellar, hideout or quest-linked interior, first follow [dungeons and quest places](references/dungeons.md): run scripts/quest_brief.py on the place and design to its records. Read [assemblies](references/assemblies.md), [interiors](references/interiors.md) and, for a waterfront, [water and vessels](references/water.md). Define the dimensional grammar, pivots, faces, sockets, bearing and clearance envelopes, attachment choices, lengths and termination rules. Generate variants through parameters. Keep site coordinates and unique scenes outside kit constructors.

Prove a small home, a long run, a corner, a multi-storey workplace and a constrained host junction appropriate to the new tradition. Include alternative elevations, mixed-era joins, occupied backs, working interiors and functional routes. For every specialised domain supply at least two meaningfully different examples. Remove or merge a part if doing so preserves all required fits, silhouette, variation, interaction and performance. Measure the result.

Move only the kit, the brief and the new design to a blank workspace. Leave out the first city, its imports, placements, cached meshes and images. Build an independent settlement that exercises previously unseen combinations of use, frontage, turns, density, slope, service signs and interior access. Keep a written design, separately sourced visual evidence and a measured plan. A diagram drawn from the plan tests calibration only.

In this repository run the portable demonstration from the root with fresh destinations. It packages the shared source, builds Saffron Hook, records source and output hashes and checks passage travel. Use docs/site-kit.md for dependencies, the pinned walker and the recipient command.

~~~sh
python -B tools/site_kit.py demo ../Hook
python -B tools/site_kit.py verify ../Hook --current
python -B tools/site_kit.py pack ../Starter
~~~

Have a recipient rebuild from the independent copy. Keep geometry, surface production and game installation as distinct deliverables. The portable kit can emit placed meshes and an optional Skyrim SE geometry transfer. Use the full workshop for native textures, painted variants, rendering and scene budgets. Follow docs/site-kit.md through the transfer readback. The new site's review check and its exporter pack fixed pieces with the kit defaults and read them back against the modular meshes. Add `plans/pack.json` only to change a measured value. Translate the whole site across a cell boundary, then compare addresses, paired doors, arrival bearings, reserved volumes, sockets, collision and decoded meshes. Verify that moving one door, reassigning one reservation and obstructing either approach all prevent delivery. Explain every legitimate difference, including timestamps and origins.

Test the useful range of the kit before a site depends on it. Give different agents ownership of independent families when authorised. Reserve a separate review of how they interact. Take a second hand, width and grade. Remove one bearing piece at the same camera and identify the lost function. Place every recipe at the design origin and in four rotated and translated poses. Reconcile labels, host frames, ownership, physical apertures, transformed sockets and reserved objects. Require deliberate absences to have reasons. A raised handle is a poor way to locate a hatch sill. A mirror test without working clearances can miss a blocked forge.

Find the most expensive repeats at near and far distances. Check both individual pieces and the assemblies using them. Review the heaviest use of each family independently. Keep a stable control run. Match each altered result to that control, including every unchanged placement that shares a mesh. Check the player’s approach from above and below. Only a site survey can establish where a cheaper high or hidden variant is safe.

Take one dense public assembly into neighbouring rooms. Inspect transitions, frame cost, lighting, sightlines and the joined street at the real viewing distance. Publish a secondary exterior using docs/streaming-build.md when there is an existing survey. A fresh-site build proves portability for the combinations exercised. Repair shared failures at their owning level and rerun both settlements. Before crossing 90%, a place author should be able to specify the required variations through recipes and site data.

### Level 3 · The actual place

Use [site authorship](references/site.md) and [review and handoff](references/delivery.md) to compile the whole settlement. Plan the entire occupied and open area together. Resolve the backs, streets, passages, water and terrain before freezing the frontage. Build all required exteriors and matched enclosed rooms. Give every alley, plot, crossing, hut, room, deck and fixed attachment an identity, purpose, designed surface, route and review obligation. Inspect the full working plan and all requested views against the original sources and independent studies. Test the player’s journey through the world in both directions.

Keep the explorer, survey, stills and register tied to the build they describe. At 90% every site subject is credibly realised, the layout and required journeys work and any remaining issues are bounded and recorded.

### Finish

Resolve the remaining defects at their owners, replay affected instances, check the second site and repeat the target-game tests. A release requires independent review of the exact delivered build. State what was measured, what was visually accepted and what remains unverified.

## Preserve the method

For each lesson, make the generator, fixture or build check enforce the corrected behaviour on future inputs. Rewrite the relevant skill and technical chapters as complete instructions whenever a method, requirement, failure rule or acceptance procedure changes. Rebuild both skill packages from their clean sources, verify their scripts, links and examples, and test the unfamiliar route with an agent who has no project history. Keep revision notes in version control.
