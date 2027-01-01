# Work on City Kit Builder

Read [the task map](README.md) first. Use [the source map](docs/layout.md) to find the owner of a change. Make changes to tracked source. Files under work/Gideon/src are disposable. Run python tools/city.py prepare to regenerate them. The working directory for the paths in both skills is work/Gideon unless the recipe explicitly refers to the repository root.

## Locate the work

Run `python tools/inspect_city.py` for the bundled revision, then `python tools/inspect_city.py --list` and a host query such as `python tools/inspect_city.py Smithy`. Follow [the survey guide](docs/survey.md) for neighbouring plots, slot keys, local poses, functions, trial shells and review status. Compare live work with `--index work/Gideon/survey/index` after review. Preserve the original map pins. Giovesse is shifted by (+21, +45.38) metres from the design anchor, with one northern approach along Castle Road into Giovesse.

## Reuse the generator

No kit is made for one place alone. Before you build a place or a part, settle whether to use a kit, extend one or make a new one, and ask what the general case is: [Use, extend or make new](docs/light-kit.md#use-extend-or-make-new).

Read [the new site walkthrough](docs/new-settlement.md). Translate a verified brief or image archive to a measured plan. Test it with the independent new-site command before loading any Gideon geometry. Correct recurring faults at their shared source and add a regression test on an unseen arrangement. Keep changes to local geography and narrative in the site documents. Run the full skill writers after verified changes. Build another city with python tools/city.py --site cities/NAME. Split large reviews into parallel lanes with [tools/lanes](tools/lanes/README.md).

## Choose an entry point

* **New visual brief** — Follow [derive-architecture-kit](skills/derive-architecture-kit/SKILL.md) in full. Establish the new project's axes, units, navigation, material targets and reference authority. Keep a separate city namespace, world transform and review history.
* **Build with existing parts** — Follow [build-with-gideon](skills/build-with-gideon/SKILL.md). Begin with python tools/city.py plan and a copy of an example. Reuse piece IDs and local joints. Verify any new arrangement separately.
* **Use Gideon in skyrim-argonia** — Read [docs/argonia.md](docs/argonia.md). Use the project-coordinate draft as a unit. Never combine a survey transform with registered meshes. Verify world anchors against the current downstream checkout. Report the exact review revision and open defects before import. Staging does not change the mod.
* **Improve quality** — Read [verification](docs/verification.md), the [field register](docs/register.md), [performance trials](docs/performance.md) and the local Review/status.json if present. Work from a failed station, correct the generating operator and inspect affected neighbours in the same camera. Do not grant approval on file counts or route success. Fix every clear defect at its owner. Never restyle work that has no defect behind it. A printed skip in a review is not a pass.

Always regenerate both skills as whole clean recipes. Edit the authoring sources and canonical scripts, then run python tools/refresh_skills.py after a survey. Never patch a SKILL.md or write an amendment section. Keep generated imagery and source references separate from actual model renders. Keep generated game data, credentials and downstream checkouts out of commits. Retain the highest inspection standard on ordinary buildings and remote routes.

## Work in parallel

Keep the exterior review open. Develop matched interiors where the footprint, floor levels and entrance have stabilised. Resolve each exterior slot against the interior return and arrival. Recheck both directions, including the full way down to any below-grade space, whenever a host changes. The Ruction Ring under the public arena has its own door in West arena yard. Keep its hidden fixer off public signage. The underground rooms at Giovesse have a separate hatch. Check cabin and hold geometry against the matching vessel.

Before designing any dungeon, cellar, hideout or other quest-linked interior, run python review/quest_brief.py with the place name and follow [the dungeon guide](skills/authoring/guide-dungeons.md). Meet each recorded promise or report it open.

Every Skyrim SE export is packed and read back by default (src/pack.py, with policy in cities/<city>/pack.json). Run it on the final integrated build. After an accepted rebuild run python src/pack.py --check --record and store the budget. Use --modular only for editing. Generate object LOD from the staged LOD folder, never from the mid-tier _lod_0 models in Data. Read [performance](docs/performance.md) before changing export, distant models or lamps.

Use permanent structure and fitted joinery. Reserve equipment, container and furniture footprints, actor access and the full animation sweep for separate Skyrim objects. Leave project IDs, inventories, ownership and gameplay behaviour unset until authored downstream. The survey and prototypes remain drafts. Report outstanding visual, navigation, performance and runtime checks.
