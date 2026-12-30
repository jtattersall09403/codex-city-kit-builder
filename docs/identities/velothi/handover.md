# Handover of the Velothi lane

## 30 December 2026, after the change of builder

The old STOP note belongs to the earlier session. The later lead comment on PR 28 gives this lane to Codex. Read orders.md before continuing. The earlier handover is in git history.

The first complete assembly is High doors. The three comparisons in cities/show-velothi/progress/pairs belong to the street, the driver's house and the harness hall. There are twelve review views including four reverse angles in review.json. The captain's stair runs down to the shells and the burial chamber in one cell. The two landings, the street, the camp, house and hall are furnished. Only the kit's own models go into the export. Measured goods, furniture and plants remain references.

From the repository root, activate the environment printed by tools/codex_setup.sh. The following rebuild the first scene on its own in a fresh copy.

```sh
python cities/show-velothi/paint.py
python cities/show-velothi/rooms.py street
python cities/show-velothi/thresholds.py street
python cities/show-velothi/build.py street --clean
python tools/explore.py show-velothi --scenes high-doors --pictures --walk
python cities/show-velothi/inspect_views.py high-doors north
```

For a cumulative build pass every built module to build.py. Run record.py for new views. Add --refresh to update sight lines after a change. Existing rows keep their earlier reading through handover.py cured. Regenerate the furnishing groups with cities/show-velothi/sets.py and the coverage table with requirements.py.

The second assembly is Sea tombs. Build with `python cities/show-velothi/build.py street sea --clean` after running rooms.py for both. Explore sea-tombs and add `python cities/show-velothi/inspect_views.py sea-tombs tide` for the west face, reverse views, road and piers. Run loose.py to test for a group of goods that finds no room in preview.

The third assembly is Dralas Tomb. Build with `python cities/show-velothi/build.py street sea ash --clean` after rooms.py. Explore ash-street and add the mound views. The east door takes the visitor into AshWalk and the high wet sill leads to Founders. The three comparisons are ash-street, AshWalk and Founders. The bank returns use pairs of top points, one pair at each height. Keep the long shell cap off a stepped run.

## Still owed

Netch farm and Silk courts in order. Each needs an original outside study and its room studies before assembly, its own checks, comparisons, reading and push. Then finish USE.md, the register, final checks, export and PR report. No merge to main from this session.
