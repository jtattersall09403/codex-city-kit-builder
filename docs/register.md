# Read the field register

After [building and reviewing Gideon](../README.md), open [the field register](http://127.0.0.1:8000/inspection.html) from the local atlas server. A fresh checkout starts with an empty review history. Keep the local log and evidence together when moving a survey.

## Find the most complete work

**Completion · most first** puts current passes first, followed by current reviews, earlier reviews, renders and views awaiting capture. Within each stage, current notes rank first, then the most crop and visual check notes in one review, retests, reviews, renders and recency. This measures documented work. Visual quality still requires inspection.

* [Subject completion for buildings](http://127.0.0.1:8000/inspection.html?kind=building&sort=subject) groups cameras by building. It ranks subjects by the share of views passed, then reviewed, then rendered.
* [All 12 crops recorded](http://127.0.0.1:8000/inspection.html?state=grid) finds cameras with a complete set of notes in at least one review.
* [Current evidence first](http://127.0.0.1:8000/inspection.html?sort=current) prioritises work that still applies to the current build.
* [Rework first](http://127.0.0.1:8000/inspection.html?sort=priority) brings current rework and flagged sightlines to the top.

Search names, camera identifiers, defects and crop notes. Expand a row for the latest available render, camera measurements and dated findings. Use **This record** to link to the exact subject and camera. The address also preserves filters, sorting and pagination for anyone with access to the same atlas.

## Interpret the counts

A camera may serve several subjects. The summary counts it once. Each subject still needs every required view to pass. **Best crops** and **Best checks** each count the most documented observations in a single review across revisions. The expanded row shows current counts separately.

| Status | Next step |
| --- | --- |
| Unseen | Capture the camera. The subject may already be built and measured. |
| Captured | Inspect the current render. |
| Unverified | Recover the original capture or dependency survey if possible. Otherwise render again. |
| Stale | A changed pose, image or sampled dependency requires a new render. Compare against earlier findings. |
| Inspected | Complete outstanding evidence and record the decision. |
| Rework | Repair the defects and retest. |
| Pass | Keep the verified evidence with the build. |

**Retained** identifies an earlier capture with matching image, camera and sampled local dependencies. Sightline tests and estimated geometry costs are automated measurements. Neither grants visual approval.

## Check what changed

A build change triggers a comparison with the saved camera survey. The sampler traces the visible scene and sunlight, includes nearby supports, and tests sightlines from sampled surfaces to the oil lamps. It stores the positions and power of relevant lamps alongside each camera signature. Neutral and clay captures use the survey without oil lamps. Global changes to the lighting recipe require fresh evidence.

Read the reason on each record and the lists in `Review/dependencies-diff.json`. Keep `Review/dependencies` with the log. Earlier surveys made with an incompatible sampling method cannot establish whether a view changed. A sample can miss small changes and indirect light. Inspect affected neighbours manually when changing a feature that casts shadows or reflects light.

## Update the evidence

From `work/Gideon`, use `CAMERAS=survey/checks.json` and the exact camera key in `VIEWS` when rendering. Give every attempt a fresh `PASS` folder. Follow the [verification procedure](verification.md) to inspect the render and submit an individual review. Run `python src/scrutiny.py` to refresh the JSON, CSV and local previews, then reload the register.

Keep `Review/actions.jsonl` append-only. Serve only `atlas`. The register makes previews from hash-matched render files and keeps source studies out of those previews.

## Review interiors

Open [Interiors](http://127.0.0.1:8000/inspection.html?kind=interior) for room plans and camera evidence. [Built rooms](http://127.0.0.1:8000/inspection.html?state=built) have individual cameras. [Planned destinations](http://127.0.0.1:8000/inspection.html?state=planned) have a design brief and a door slot. They count toward destination coverage and have no camera denominator until built.

Run these commands from the city workspace after rendering. Supply additional roomset roots with repeated `--source` options. Each root must contain the camera files and `SHELL/Review/LABEL/pass.json`. Give each pass a fresh label.

~~~sh
python src/room_review.py
python src/stills.py
python src/room_review.py
python src/viewer_manifest.py
~~~

The first run archives room passes and the second links published gallery frames. Keep `Review/RoomEvidence` with the survey. Its receipts preserve camera images, settings, review history and the actual comparison crops across room rebuilds. Earlier captures missing required fingerprints remain unverified unless a specific change is known.

New room captures record the camera, visible material groups, exact mesh bytes, placement transforms, surface inputs, exposure and nearby lights. The register checks these again on refresh. A matching capture can survive a separate change to a reservation, distant fixture or unused mesh level. The camera bounds include likely shadow blockers and can miss some indirect light effects. Check reflections and light spill visually. Older room captures retain their original whole-room checks.

Use the feature matching tool to map each reference tile to an actual camera. Register the completed comparison against its shell.

~~~sh
python src/correspondence.py study.png matches.json Review/Compare/Shopfloor01
python src/room_review.py --comparison Shopfloor Review/Compare/Shopfloor01
~~~

The [Sales camera](http://127.0.0.1:8000/inspection.html?view=Room%2FShopfloor%2FSales) shows all assignments for its room. Open a feature to see its source camera, actual crop, pixel bounds, checksums and findings. The comparison totals cover all registered studies across revisions. Current matches require an unchanged frame. A feature may be absent, or the camera may have provided no evidence. These outcomes are recorded separately. Matching a feature leaves the visual decision open.

Submit a camera review using `python src/room_review.py --record notes.json`. Use the [usual review fields](verification.md) plus the exact `view`, `label` and full `image` SHA-256 from the chosen frame in `atlas/room-reviews.json`. The label identifies the pass. Include `reviewer`, `findings`, `decision` and an `open` list. The tool supplies the archived path. Each `grid` entry documents an observation on that actual camera. Every pass also requires the full proof set, a current frame, the registered comparison manifest as `evidence.comparison` and the exact original study as `evidence.reference`. All twelve comparison assignments must be current, matched and clear of defects. Use uncapped textures for the camera and each matched source. A capped preview preserves earlier findings. Approve each camera independently.


## Inspect native textures

In the 3D viewer open **?** then **Surface maps**. Each link shows the loaded texture width and the original source width in pixels. Open the link to check the complete colour, normal or roughness image. The viewer measures projected UV size after the camera settles. Nearby surfaces receive more detail and distant surfaces retain smaller mip levels. The map budget estimates GPU memory for these textures and their mip levels only. It excludes geometry, shadows and temporary decoding buffers.

In the gallery and register, **Native source** means the room render used uncapped texture inputs. **Capped preview** gives the recorded texture limit in pixels. These captions describe renderer inputs. They make no claim of full visual approval.

## Physical stock

The review task measures both detail levels for the exterior and any installed rooms. Open materials.html beside inspection.html. Filter by material, piece, assembly and level, then sort by geometric findings or visual coverage. One construction detail may have several placements. An excessive weld count or long line is a lead to inspect, including possible hidden contacts. It is not a visible failure by itself. Grey, finished, grazing and underside observations each need a real image and note. Keep full evidence outside the public atlas.

Run material_review.py with the four CSVs produced by review.sh to refresh the detailed ledger. Its --record option accepts a detail ID and requires --image, --view and --note. Run material_page.py afterwards to publish the condensed index. The placement register remains independent of this inspection.

When retaining rooms across an exterior rebuild, set ROOM_EXPORT to the matching game room folder if one exists. The normal site build checks the source links, retains Review/before-rebuild.json and reissues links by stable door slot for pure renumbering. A changed door location requires refitting. Keep previous builds outside the served atlas until the new build passes.

## Work by level

The durable [Gideon task list](../cities/gideon/work.json) complements the visual and material records. Run `python tools/city.py prepare`, then from work/Gideon run `python src/work.py --publish`. Use work.html in the local explorer. Browse by level, status, task ID or text. The linked Estuary image is a distance render of build 133 and should be refreshed after layout changes.

Record every unresolved problem and review area, its owner level, evidence so far, next action and acceptance condition. Tests are independent of status. Use queued, active, retest, blocked or verified. The tracker sets paused itself on an active row that waits for unfinished lower-level work it requires, and returns it to queued when that work is done; tools/new_work.py starts level 2 and 3 rows paused. The owner may accept a named remaining limit and record a row at 90; the milestone's remaining field names the limit, the date and the reason. Each requires list references earlier work by stable ID. Missing or circular dependencies fail validation. Each gates list names the corresponding criteria from goal.py. For a verified row add a proof object with reviewer, result, scope from `python src/work.py --item ID` and two nonempty dictionaries called inputs and evidence. Each maps a relative filename in the build to its SHA-256. Use scope-specific files. Keep the private evidence archive with the project. The public page does not receive those dictionaries. A changed input, missing proof or reopened dependency returns the affected task to retest. The completion checker also independently requires the site, kit and runtime acceptance records.

A stage review and final verification have different lifetimes. The 90% stage requires measurements, a visual comparison, no major unresolved defect in scope, and an explicit list of remaining work. Preserve the mark with `work.record(root, row, review)`. This checks the scope, input and evidence digests before assigning a receipt. Persist the edited plan and publish again. Page totals count the highest earned mark and show current assessment separately. A lower explicit review of a real defect retains earlier attainment in reviewHistory. A build alone cannot lower a recorded milestone.

When a reviewed file changes, first examine the specific affected result. If its checks reproduce the prior result, attach an evidence file and use `work.replay(root, row, reviewer, comparison, [relative_path])` to document the match. That record applies to the new inputs and the original assessment together. Future changes to either require another check. Unrelated changes and equivalent replays leave progress intact. These records never sign off a final build or lift the separate gameplay and engine checks.

A source-only checkout has no generated browser maps. The timber streaming milestone stays earned. Its six oak WebP inputs can be checked against the stored hashes after building the atlas. Until then, the verification page lists those files for comparison.
