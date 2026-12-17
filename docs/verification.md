# Verify a build

A clean build creates a survey. The review tools record observations and identify failures. Do not grant visual approval by running a script.

1. Check Review/inspection.json for parcel overlap, party wall alignment and actual road obstructions. Check texels.csv, inventory.csv, refit.json and support.json. The second-site test counts transformed placements. Independently inspect joins, physical fit and visual variation.
2. Compare direct-render.json and direct-collision.json to the global nav-render.json and nav-collision.json. The two local tests must clear thresholds and turns without detours. Inspect open spaces, alleys, bridges and boat connections separately. Check survey/spaces.json against actual visibility and contact. Coverage in plan is one test.
3. Inspect Review/sight.json and correct blocked viewpoints. Register.json is generated as Review/register.json with poses in survey/checks.json. Set CAMERAS=survey/checks.json and VIEWS to the exact comma-separated keys for renders. Capture untextured and finished views, then compare actual evidence at each of the twelve original regions.
4. Record observations individually using python src/scrutiny.py record with a JSON object on standard input. Read observed and sufficient in [scrutiny.py](../review/scrutiny.py) for the fields and mandatory evidence. Review/actions.jsonl is local append-only history. Read scrutiny.csv and scrutiny.json for unresolved items. Missing, old, mismatched and uninspected captures stay open.
5. Run python src/goal.py for the outstanding criteria. It exits nonzero while incomplete. The optional watcher repeats evidence checks locally. It cannot wake a remote author, approve an image or launch an autonomous agent. Review current failures and retest after each repair.
6. Require manual signoff against the brief and real engine evidence before releasing. No exterior milestone authorizes automatically approving interiors.
