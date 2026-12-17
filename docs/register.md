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
