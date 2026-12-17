# Work on City Kit Builder

Read [the task map](README.md) first. Use [the source map](docs/layout.md) to find the owner of a change. Make changes to tracked source. Files under work/Gideon/src are disposable. Run python tools/city.py prepare to regenerate them. The working directory for the paths in both skills is work/Gideon unless the recipe explicitly refers to the repository root.

## Choose an entry point

* **New visual brief** — Follow [derive-architecture-kit](skills/derive-architecture-kit/SKILL.md) in full. Establish the new project's axes, units, navigation, material targets and reference authority. Keep a separate city namespace, world transform and review history.
* **Build with existing parts** — Follow [build-with-gideon](skills/build-with-gideon/SKILL.md). Begin with python tools/city.py plan and a copy of an example. Reuse piece IDs and local joints. Verify any new arrangement separately.
* **Use Gideon in skyrim-argonia** — Read [docs/argonia.md](docs/argonia.md). Use the project-coordinate draft as a unit. Never combine a survey transform with registered meshes. Verify world anchors against the current downstream checkout. Report the exact review revision and open defects before import. Staging does not change the mod.
* **Improve quality** — Read [docs/verification.md](docs/verification.md) and the local Review/status.json if present. Work from a failed station, correct the generating operator and inspect affected neighbours in the same camera. Do not grant approval on file counts or route success.

Always regenerate both skills as whole clean recipes. Edit the authoring sources and canonical scripts, then run python tools/refresh_skills.py after a survey. Never patch a SKILL.md or write an amendment section. Keep generated imagery and source references separate from actual model renders. Keep generated game data, credentials and downstream checkouts out of commits. Retain the highest inspection standard on ordinary buildings and remote routes.

The exterior gate is still open. Defer interiors until every exterior item has passed. Interior scope includes unfurnished matched rooms, larger vessel cabins and the researched underground rooms beneath Giovesse. Do not describe this repository as game-ready until the separate runtime, performance, navigation and visual evidence exists.
