# Deliver a reviewed, queryable settlement

## Set the work order

Create a fresh work plan for each commission. Assign every acceptance criterion to a stable issue ID. Keep finding, next action, acceptance test, evidence, dependencies in `requires`, criteria in `gates` and links to individual subjects. Log a failure where the shared correction belongs. Link its consequences at other levels. Update after every test, repair and handoff. Preserve closed rows. A tested item can still need work.

For a new culture, run `python tools/new_work.py --out work/River/plans/work.json --place River` from the repository root. Use a fresh path. Replace the starter tasks with the actual construction families, combinations and site inventory. Give each subject its own acceptance criteria and prerequisites. Develop project gates for the survey, anchors, probes and game. Track unsupported checks explicitly. From that site run the checkout’s review/work.py and create atlas before publishing.

For Gideon, edit `cities/gideon/work.json` in the repository. From the root run `python tools/city.py prepare` to stage it as `work/Gideon/plans/work.json`. Unless marked otherwise, run the commands below from `work/Gideon`. Before restaging, save the reviewed plan back to the authored file and carry its complete `Review/Physical` tree into `cities/gideon/research/Physical`. Preserve historical filenames and directory structure. Staging uses these attachments for the register and publishes the inspection images. Audit both copies.

Run `python src/work.py --publish` and read phase, belowTarget and achievements in atlas/work.json. Inspect each row’s earned mark, reviewReason and recheck field separately. A recheck can accompany a retained achievement. Check for the key even when its list is empty. Examine the actual inputs before deciding what evidence to repeat.

| Phase | Required scope |
| --- | --- |
| 1 | Physical stock, finishes and joint details indoors and out, including repeated and exported variants |
| 2 | Modular combinations, fitted contacts, endpoints, rotations, sizes, handedness and reuse on another site |
| 3 | The actual place, each installation, route, open space, room, atmosphere and historical assignment |
| 4 | Finish outstanding work across all levels and verify the complete delivery |

Bring each level to 90% in order. A row waits only for unfinished lower-level work that it requires, so an unrelated new row holds nothing back. The owner may accept a named remaining limit and set a row to 90. Record that decision and the limit in the milestone. Where parallel work is authorised, give each worker a distinct scope, evidence destination and integration point within the active phase. Revisit an earlier level when a regression affects its result.

Inspect the exact measurements and matched images before assigning a score. At 90% every representative near and distant variation must show the intended character, with no major defect in scope. Name the remaining polish and checks. Never average away a weak family. Keep unreviewed work ungraded.

Get the scope hash with `python src/work.py --item L1-01`, substituting the actual ID. Mark the plan item tested only after running its check. Describe the result in its evidence list. Preserve each original image, data file and comparison with `work.attach(root, row, file)`. It returns a workspace-relative path containing the SHA-256 digest. A repeated filename from another build must never replace earlier evidence.

Pass the resolved site root, plan item and explicit review to `work.record(root, row, review)`. Supply reviewer, result, scope and nonempty inputs and evidence dictionaries mapping relative files to SHA-256. Use an integer score from 0 through 99. At 90 or above include measured and visual evidence in at least two files, nonempty measurement, comparison, remaining and boolean majorOpen=false. Save the mutated plan. Run `python src/work.py --audit-archive` to verify the current and historical evidence files, then republish.

Keep the earned milestone, current assessment and final verification separate. Preserve a milestone through unrelated changes. Compare a changed dependency against its latest substantiated result, including earlier replays. Compare packed faces, materials, normals, UVs, construction signatures, sockets, interaction bounds and hulls separately at both distances. If only collision changed, retain the visual evidence and rerun support and travel. Reinspect an altered appearance, view or socket. Explicitly reopen a verified regression and keep reviewHistory. Restore a missing original only with an exact hash match.

For an equivalent result or a successful focused retest use work.replay(root, row, reviewer, comparison, [relative_path]) with the complete supporting evidence. When extracting a generator, add its new file via dependencies=['src/arena_parts.py'] or its equivalent. Include the owner and the extracted implementation in future checks. Save the plan, publish and assert that touching just that implementation queues exactly the affected rows. Verify both the earned and current counts in the public register.

For a new source-only assembly use stock_trial.py with the trusted design function, a plan, a key and the actual host. In a prepared workshop run the following with the Huddle fixture and a fresh output directory.

~~~sh
python src/stock_trial.py reed_set:design plans/Huddle.json ReedVent --host Middle --maps materials --out WindowTrial --replace ReedSide --eye .2 -3.48 1.67 --aim 0 0 1.52 --lens 29
~~~

Compare isolated, assembled, removed and substituted views from the same pose. Examine first-hit depths, occlusion, reverse faces, missing sockets and shifted support in report.json and both images. Treat depths within one millimetre as ambiguous. A cheaper solid panel may keep its collision yet lose a window. Use --use to identify a repeated occurrence and --include for nearby hosts. Repeat on other scales and on the actual finished installation. Portable comparisons earn no automatic review credit.

## Register every view

After baking, run `python src/register_review.py`, then `python src/sight.py`, `python src/budget.py` and `python src/scrutiny.py`. Reconcile `Review/register.json` against the entire layout. Include route segments, quiet backs, fixtures and ground. Check `survey/zone-surfaces.json` for exposed owners and arrival height above supporting layers. Examine every concern in `Review/sight.json`. Confirm every placement appears in at least one subject and every intended placement remains in the build. Keep locked views and add accessible angles for hidden details.

Use final keys from `survey/checks.json`. Cover Edge, Front, Block and Return, nominally 2, 8, 30 m and reverse. Add Cross, Foot and Plan for open spaces, Inbound and Outbound for roads, all compass and specialist views, plus support, underside and contact views where needed. Give each attempt a fresh label. For example, with the district atlas active, render a registered camera.

~~~sh
RAW=1 CAMERAS=survey/checks.json VIEWS=StreetEdge PASS=Edge01 RES=1280 SPP=12 blender -b --python-exit-code 1 -P src/render.py
~~~

The raw path avoids the optional Linux oidn dependency. Keep the original unfiltered frame. CLAY=1 also changes lighting and lamps. Use it for geometry at a shared pose. For a matched light, control the lighting explicitly or use stock_lens.py for a diffuse and normal diagnostic. Check highlights, roughness and compressed data separately on exported meshes.

Record each observation using `python src/scrutiny.py record < notes.json`. Preserve `Review/actions.jsonl` append-only. For the captured relative `path`, supply `reviewer`, `findings`, an `open` list and `decision` of rework, inspected or pass. A pass needs all of these.

* Empty open list, source identification in `source`, `observedDimensions` with units and a concrete `retest`.
* Twelve distinct `grid` notes A1–D3. Under `checks` document scale, silhouette, relief, texels, materials, supports, joins, purpose, navigation, lighting, variation and performance individually.
* Under `evidence` supply files for reference, comparison, metrics, route, neutral, contact and each tile ID. Retain the originals for hash checks.

Count shared cameras once. Require every assigned view for each subject. Separate unseen, captured, unverified, stale, inspected, rework and pass in `Review/scrutiny.json`. Historical best counts show earlier work. Check current counts independently. For physical evidence use `python src/material_review.py` with `--record ID --view grey --image FILE --note TEXT`. Repeat for finished, grazing and underside, then run `python src/material_page.py`. Supply repeated `--grain` arguments for Review/grain.csv, Review/grain-far.csv and, when installed, Review/rooms.csv and Review/rooms-far.csv. Verify actual first-hit detail coverage. This records one material group in one role.

Archive rooms with `python src/room_review.py`, adding `--source ROOT` for each external roomset and `--comparison SHELL DIRECTORY` for each comparison. Retain `Review/RoomEvidence`. Submit `python src/room_review.py --record notes.json` with exact `view`, `label` and full `image` digest from `atlas/room-reviews.json`. Use the same proof fields, original reference and registered manifest. The frame must contribute to the comparison. All twelve assignments must be current, matched, defect-free and uncapped. Track planned destinations separately.

## Recheck changed work

Keep `Review/dependencies` and inspect `Review/dependencies-diff.json`. Compare pose, image digest, render settings, visible geometry, finishes, local soil, neighbours, support, terrain, sunlight, shadow casters and relevant lamps. Retain matching captures. Recover missing provenance or recapture. Test an identical rebuild, local door move, individual lamp and global lighting change. Inspect thin fittings, reflections and indirect spill manually. A sampled match can miss them. Recheck each affected placement, including rooms behind changed openings.

## Prove travel and publish the survey

From the repository root run `python tools/city.py review` on a prepared build with required assets. This rebuilds the district, runs the Recast workflow and refreshes the register. After local repairs use `python src/navigate.py` in the workspace with the compiled reach tool. In both the workspace and staged `ProjectDraft`, require nonempty `Review/nav-render.json` and `nav-collision.json` with every destination passable, plus `direct-render.json` and `direct-collision.json` with every corridor continuous. Check origins, worst offsets and actual paths. Gideon's global test requires strong connectivity and at most 0.54 m endpoint error. Local corridors need worst offset below 0.68 m, or 0.38 m for designated gallery paths. A detour can conceal a blocked threshold.

The review also runs the packing gate, `python src/pack.py --check`. Read `Review/pack.json` for the planned references, shapes, camera percentiles, lamps per shape, texture pairs per cell and distant block density. A failure means a placement change made packing unsafe, a view worse than modular or a recorded budget exceeded. Repair it before transfer. After the integrated rebuild is accepted, record the budget as the Skyrim SE chapter describes and transfer that build. The transfer packs and reads back by default.

Sweep centre and shoulders both ways through doors, corners, stairs, bridges, docks, gate approaches and remote destinations. Check support, grade, headroom, waits, follower turns and alternate routes. Test below roofs and across terrain seams. Run `python src/roomcheck.py atlas/rooms --strict` and `python src/clearance.py atlas/rooms --strict --out Review/clearance.json`. Inspect advisory overlaps and missing reservations separately. Retest with reservations occupied, moving leaves and actual game objects. Preserve doorway slots across renumbering. Refit moved connections and verify return activation.

Refresh `python src/almanac.py` after route, service, daylight and review updates. From the repository root query the rebuilt snapshot.

~~~sh
python tools/inspect_city.py --index work/Gideon/survey/index Smithy
python tools/inspect_city.py --index work/Gideon/survey/index --near -43 -40 3
python tools/inspect_city.py --index work/Gideon/survey/index --sql "SELECT name,mode,origin,walkable,error,metres FROM destination WHERE name LIKE 'Giovesse%'"
python tools/inspect_city.py --index work/Gideon/survey/index --sql "SELECT subject,view,status FROM unresolved LIMIT 10"
python tools/inspect_city.py --index work/Gideon/survey/index --sql "PRAGMA integrity_check"
python tools/inspect_city.py --index work/Gideon/survey/index --sql "PRAGMA foreign_key_check"
~~~

For the last two queries expect `ok` then no foreign-key rows. Verify revision, checksum, placement coverage, host links, service omissions and unresolved reviews. Nearby queries intersect horizontal bounds across all elevations. Keep proposals distinct from assigned gameplay records. Publish matching `summary.json`, `hosts.tsv` and `city.sqlite.gz` together under `cities/gideon/index` and repeat queries without the override.

## Renew the complete skills

When evidence changes the method, correct the shared operator and regression first. Rewrite the owning guide under skills/authoring as a complete recipe. Keep one source for each related decision. Read the entry points and relevant chapters in both roles from a fresh checkout. Remove superseded advice and move experiment history to the research record. Never edit an issued SKILL.md or add a change log to a recipe.

Run these commands from the repository root.

~~~sh
python skills/authoring/recipes.py
python skills/authoring/verify_recipes.py
~~~

The equivalent prepared commands are `python src/recipes.py` and `python src/verify_recipes.py`. Inspect both archives, the verification report and the source diff. Exercise the example commands in a clean destination. Keep installed copies, checked-in packages and the published download revision identifiable.

## Monitor and close

Use `python src/stills.py --watch 30` during rendering and `python src/stills.py --sheet` for `Review/Progress.jpg`. Refresh room reviews and run `python src/viewer_manifest.py`. Serve only the atlas with `python -m http.server 8000 --bind 127.0.0.1 --directory atlas`. Check the explorer, work.html, materials.html, inspection.html and stills.html at desktop and phone widths. Audit all published previews and study permissions. Keep private evidence outside the served tree.

Reserve 100% for verified work with current scoped proof, tested evidence and verified prerequisites. Gideon uses `python src/goal.py` and records unresolved criteria in Review/status.json. Each criterion requires its own Review file with current build sha256, passed=true, evidence files, findings and no open issues. Freeze public files before recording the digest. The Gideon checks include sight concerns, reuse trials, fleet and waterline reports. Adapt the criterion list and its checks to each new place. A nonzero exit means work remains. Use `python src/watch.py` for local change polling only. It cannot resume an agent or approve work. Require a clean rebuild, complete view coverage, transfer readback, real engine traversal and performance, and explicit final visual signoff before release.
