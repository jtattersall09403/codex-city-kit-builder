---
name: build-with-gideon
description: Assemble and review buildings, interiors, streets, waterways and settlements with the Gideon kit. Use for measured layouts, functional fit, placement data and Skyrim SE handoff.
---

# Build with the Gideon kit

Use this guide for an existing city, a new place in these traditions, or one building, street, interior or boat. A new culture or a missing construction system starts with the companion skill **derive-architecture-kit**. Keep the application and the reusable kit separate.

**Work in broad parallel sweeps.** Start each level with a complete inventory and an illustrated comparison across its families. Use the [batch procedure](references/evidence.md) to generate many related pieces together, group failures by cause, repair shared operators and replay all affected cases. Include [furniture and wall dressing](references/interiors.md) from the first stock pass. Keep the ordered level gates and individual evidence requirements.

## Start a city with its streets

For a new city or a redesign, generate [overall views](references/evidence.md) showing joined housing runs, corner turns, deep blocks and the streets, alleys, courts and yards they enclose. Establish the purpose, focus and permanent dressing of those spaces at concept stage. Show the images and wait for any requested approval before a detailed plan or build. Then design each space at the level of the kept studies and [account for all urban ground](references/site.md). Reuse the tested parts that fit this composition. An earlier site layout carries no presumption of approval.

Keep the approved images in sight on every pass. Use [the evidence loop](references/evidence.md) to compare all twelve cells of the kept study with grey and textured renders, repair the source and verify again. Trace [terrain, ownership, banner permissions and working land](references/site.md) through to gameplay. For a furnished commission build all fixed dressing and author the placement of usable furniture and remaining items [inside and out](references/interiors.md). Update the dated [progress record](references/delivery.md) with each review.

For every substantive change, [inspect the enlarged matches](references/evidence.md) for A1 through D3. Choose actual rectangles by feature, including another camera when needed. Check grey and finished pairs and the same lens at the distance switch. [Measure the game cost](references/skyrim-se.md) of repeats and check actual lamp positions before relying on packed counts. Carry open defects and the next test into the register. Gate imported room or exterior atlases against their current source scope, measure actor support independently of furnishing surfaces, and keep material diagnostics separate from installed lighting. Use the corresponding detailed procedures in the technical chapters.

## Reuse engineering; select architecture from the brief

Reuse existing visible stock only where builder, period, construction, local resources, use and the approved visual brief support it. For a distinct culture or appearance requirement, invoke derive-architecture-kit for the affected physical and room families before placing them. Keep the tested engineering, but create the required culture-specific sections, profiles, finishes and fitout. Follow [cultural identity acceptance](references/evidence.md) with actual grey and textured views, a held-back use and an explicit comparison against earlier stock. A previous city's passing marks, inherited materials or generic room outline carry no automatic approval for a new culture. Continue to apply the site's actual measured geometry and clearances.

## Choose the scope and check its readiness

Read README.md, CLAUDE.md and docs/layout.md in [City Kit Builder](https://github.com/jtattersall09403/codex-city-kit-builder). Inspect the relevant lore, place and service files in the target project. Map each requested element to a kit role, a room function if enclosed, an approach and a review subject. Distinguish the requested site from Gideon’s example decisions below.

From the checkout root run the following in a clean work area.

Use CPython 3.12 in a virtual environment. Install the pinned Python dependencies. The walking example also uses Git, Bash, a C++17 compiler (g++) and the project’s pinned Recast source. Set RECAST to an existing verified checkout for offline use.

~~~sh
python -m pip install -r requirements.txt
python tools/city.py prepare
python tools/inspect_city.py Smithy
~~~

The prepared site is work/Gideon. It contains generated copies of the authored source. Use sources.json to find the owning files in the repository. Edit the originals and prepare again. Preserve evidence, original plans and generated survey IDs before replacing a build. Commands beginning with tools/ run from the checkout root. Commands beginning with src/ run inside a prepared site. Every city task takes `--site cities/<name>` and `--out work/<Name>` for another city; the defaults are Gideon. A site folder supplies plan.json, views.json and its site modules (the build, district, land, survey camera and almanac scripts Gideon has) plus optional data files, each of which switches on its checks. A single-street or terrace layout needs no site folder: use `tools/city.py new-site`.

**Work at three levels.** Read [delivery and the register](references/delivery.md) first. In a prepared city run `python src/work.py --publish`. Check the recorded phase and the revision of each required family. An empty plan needs its own register. Where parallel work is authorised, split independent families, fixtures or districts inside the round and refill those assignments as they finish. Share labelled stills and measured findings at regular intervals.

| Level | What its author owns | Finished when |
| --- | --- | --- |
| 1 · Physical materials and pieces | Fabrication, fitted sections, surface fields, calibrated relief, geometry reduction, baking and export | Each exposed construction family has grey, textured and measured evidence. A new use inherits the treatment automatically. |
| 2 · Flexible modular kits | Parametric combinations, sockets, bearings, structural transitions, functional clearances and interior types | Each combination works in varied dimensions and an independent plan without custom mesh surgery. |
| 3 · Site authorship | Layout, density, sightlines, authored spaces, use, access, permanent dressing and place records | Every individual subject has a coherent installation and inspected views and journeys. |

Begin with the whole place set out coarse, walked and costed, and then raise the three levels together in rounds (docs/light-kit.md, The order of work). Each in-scope subject must reach 90% at its own level before the place is finished, and no level waits for another. Carry valid prior reviews forward. Changing a neighbour may require a new contact view while leaving a finial’s construction proof intact. Route a recurring fault to the shared producer, add a regression that exercises another use, and rebuild dependent outputs. No test or past mark certifies a new installation.

## Measure before assigning modules

Use [the visual procedure](references/evidence.md) on every supplied view and on new contextual studies. Fix scale and resolve contradictions in a single plan. For this project work in metres, +X east, +Y north, +Z up. A local front faces −Y. JSON poses give counterclockwise yaw in degrees. The low-level put function uses radians. Snap to the bearing and opening planes. Give each occupied volume a public approach and a section through street, threshold, floors, eaves, rear boundary and ground.

For the supplied 600 m square, the illustrated map places Gideon around pixel (663,542). The source is 1280 × 1259. Start at east = (px − 663) × 600 / 1280 and north = (542 − py) × 600 / 1259. Check controls independently of map buttons and labels. Treat a deliberate relocation as a separate surveyed decision. The simple height field in src/land.py decodes to 40 × value / 65535 − 12 metres. Keep authored paving, drainage, approaches and treatments separately transferable to the destination terrain.

## Select the physical stock

Use [construction](references/construction.md) and [Skyrim SE export](references/skyrim-se.md). Set the builder, period, role, exposure, finish and soil before requesting the part. Warm oak is the normal city timber. Use weathered grey selectively. Build the first visible cut with real joinery and relief. Check the exact 2K or 4K sources, compressed mip chains, near and far silhouettes, shape counts, collision, lighting and repeated cost. Pay particular attention to the smallest visible ends, caps, ridges, signs, fixings, leaves and cut returns. Reject long perfect runs, faceting, uniform curvature and blurred grain. One convincing showcase piece is insufficient.

## Assemble by use

Read [the assembly grammar](references/assemblies.md) and [site authorship](references/site.md). Lay out frontage, complete rear depth, corners and the ground in the same operation. Test disconnected, attached and host-built variants at both ends of a row. When changing scale, vary bay count, hand, returns and construction depth. Keep existing interaction and circulation gauges.

For a new project, begin with docs/site-kit.md. Run the Saffron Hook demonstration to test an independent kit and four matched rooms. Verify against the current checkout, then use a clean destination and the new brief. The full workshop supports a separate measured street example in examples/madderbank.md and examples/madderbank.json. Substitute an authored reference and layout in the latter workflow.

~~~sh
python -B tools/site_kit.py demo ../Hook
python -B tools/site_kit.py verify ../Hook --current
python tools/reference.py --input examples/madderbank.md --output work/cloth-source
python tools/reference.py --verify work/cloth-source
python tools/city.py new-site --input examples/madderbank.json --reference work/cloth-source --output work/cloth --walk --interiors
~~~

Use docs/new-settlement.md and docs/standalone.md to choose a compiler. For an independent transfer use docs/site-kit.md. The portable bundle covers geometry, walking tests and optional Skyrim SE meshes. Keep native paints, game textures, renders and scene costing in the full workshop. Compare placement addresses and collision after moving the origin across a cell. Inspect entryClearance for both sides of each loading door. Supply the actual teleport markers, game records and engine tests at integration.

Use docs/compose-preview.md for one courtyard and docs/streaming-build.md for a second district. For the latter, keep the original atlas, supply the same terrain, scales and native textures, and run python -B src/web_build.py --source . --output ../Trial --leafcards. Verify ../Trial/atlas with --verify before serving it under the shared atlas. Reuse identical chunks by digest. This is an exterior inspection build. Keep rooms, navigation, survey acceptance and exported models versioned independently.

Serve the atlas over HTTP. Compare the approach, returns and upper floors at both distances. Confirm textures and geometry have finished loading and inspect the requested map sizes. Compare paving tone, lane ownership and roof rhythm from the same camera at a forced distance change. For sign and frontage trials use [the complete trade fixture](references/trades.json). Take service IDs from the active project. Keep signs, emblem designs, holders and banner records independent.

For any dungeon, cellar, hideout or quest-linked interior, first follow [dungeons and quest places](references/dungeons.md): run scripts/quest_brief.py on the place and design to its records. Use [water and vessels](references/water.md) to fit water gates, the quay, decks, trestles, huts and moored craft. Use [functional interiors](references/interiors.md) for the places enclosed by load doors. Once a footprint is fixed, match the shell, apertures, circulation, activity space and local history in its own cell. Leave movable furnishings and gameplay objects to Skyrim. Provide fixed counters, built-in structures and clearly identified reservations.

## Apply the Gideon brief only to Gideon

* Keep the walled hill city, southern approach, southwest fighting ring, western stone quay and the separate reed settlement across water. Resolve the four conflicting compass views with the map, road connections and a consistent physical skyline. The governor’s U-shaped house and the pedimented court have grounds of their own. Ordinary plots share continuous corners and occupy the depth to the curtain, hill or arena. Plan and dress any deliberate exceptions.
* Fit 6.4 m Curtain spans around the approach to Throat. Start with flanking towers at ±7.27 m. Check the arch key, layered archivolts, gallery above the opening, parapet and roof profile at eye height. Keep existing banner artwork replaceable. Record every actual banner, attachment and outward bearing. Match the civic approach, stairs and side landings to the hill without exposed voids.
* Use one road to northeastern Castle Giovesse. Preserve its dominance over a single huddle of thatched lean-tos with a shared common. Keep at least one substantial tower, distinct collapse histories, weathering and attached growth. The castle and its hatch dungeon are abandoned and haunted. Keep the hamlet’s use separate. Include the southeastern South Watch, its approach, cellar descent and local materials.
* Include the temple, Twyllbek and gardens, bathhouse, smith, shops, residences, working quays and all mapped open areas. The arena bowl stays outdoors. Inspect fully enclosed auxiliary spaces separately. Include attached moss, creepers and hanging growth. Keep people, loose props, trees and bushes out of the delivered geometry.

## Deliver a reproducible build

Compile in a fresh work area following the project README. Use the exact matched atlas for the 3D explorer, review stills and surveys. Verify at street and aerial scales and in both directions of travel. Compare render and collision navigation. Inspect every ground polygon, contact, transition, host, deck and enclosed space. Emit the placement and room data, candidate assets, links and unresolved gameplay assignments. `python tools/city.py transfer` packs nearby fixed pieces into shared meshes and reads the result back against the modular export by default, as the Skyrim SE chapter describes. Run it on the final integrated build and keep `--modular` for editing. Check the game import and actual performance before final approval.

Whenever a new lesson changes how to build, regenerate the two complete skills and their shared chapters through the authoring procedure in [delivery](references/delivery.md). Keep each guide readable from the beginning without session history.
