# Handover of the Velothi lane

## Current sitting, 01 January 2027 at 13:48 UTC

PR 28 remains open. Use the scores below and the actual comparisons in studies/close. The owner requested a review copy before all art passes. On export/show-velothi check made_at in manifest.json against the lane commit. The standard importer verified all 1045 files of the earlier ff963e6c snapshot at export 83c3ba12. Main is merged through d9612358. Read the lead comments and orders.md before the next scene. The owner stopped all further generation. Work from the 17 existing studies and draw the authored geometry.

| View | Whole | Mean | Counted | Verdict | Weakest area at last reading |
| --- | ---: | ---: | ---: | --- | --- |
| high-doors | 95 | 95.25 | 12 | equal | Passed the study comparison. |
| HighHome | 96 | 95.75 | 12 | equal | Passed the study comparison. |
| HarnessHall | 95 | 95.42 | 12 | equal | Passed the study comparison. |
| sea-tombs | 95 | 96.82 | 11 | equal | Passed the study comparison. |
| FirstTomb | 95 | 95.25 | 12 | equal | Passed the study comparison. |
| SecondTomb | 95 | 95.75 | 12 | equal | Passed the study comparison. |
| BarredHall | 95 | 95.33 | 12 | equal | Passed the study comparison. |
| ash-street | 96 | 96.08 | 12 | equal | Passed the study comparison. |
| AshWalk | 95 | 95.82 | 11 | equal | Passed the study comparison. |
| Founders | 95 | 95.50 | 12 | equal | Passed the study comparison. |
| netch-farm | 95 | 95.82 | 11 | equal | Passed the study comparison. |
| FarmHouse | 95 | 96.25 | 12 | equal | Passed the study comparison. |
| CalfShed | 95 | 95.82 | 11 | equal | Passed the study comparison. |
| StoneBarn | 96 | 96.42 | 12 | equal | Passed the study comparison. |
| CuringHouse | 95 | 95.50 | 12 | equal | Passed the study comparison. |
| silk-courts | 95 | 95.82 | 11 | equal | Passed the study comparison. |
| FeedingPit | 96 | 95.08 | 12 | equal | Passed the study comparison. |

### Player layout check

- high-doors: shut off at (-7.2, -0.3, 1.4): 7.8 m2 of floor about (-6.2, 4.0, 1.5) cannot be reached: ARGVsStorey80AAAAFr1 leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- high-doors: in the door at (-7.3, 4.0, 9.4): the way in by velothi/high-home is not clear: ARGVsStorey72WDAAr1 leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- high-doors: in the door at (7.5, 11.0, 9.4): the way in by velothi/harness-hall is not clear: ARGVsStorey88WAADr leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- sea-tombs: door cut off at (260.0, -0.9, 9.6): who comes through velothi/roof-0 gets no farther than 29.0 m2: no way joins it to the way in. Cure: see what is shut off, or a flight that fails, near it; else it wants a stair or a path
- sea-tombs: door cut off at (260.0, 16.6, 17.6): who comes through velothi/roof-1 gets no farther than 29.0 m2: no way joins it to the way in. Cure: see what is shut off, or a flight that fails, near it; else it wants a stair or a path
- sea-tombs: in the door at (260.0, -7.1, 1.6): the way in by velothi/sea-0 is not clear: ARGVsSalt0Storey80DASPr10 leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- AshWalk: shut off at (1.6, 22.2, -0.0): 4.9 m2 of floor about (3.1, 22.3, -0.0) cannot be reached: ARGVsStreetTomb8 leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- AshWalk: floats at (-5.3, 11.1, 1.4): 2 parts of ARGVsBankShade touch nothing, the largest 1.01 m long and 0.08 m from anything. Cure: hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall
- BarredHall: no way at (0.0, 4.5, -2.4): 3.3 m2 of floor at (0.0, 4.5, -2.4) are seen and no way leads to them. Cure: give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor
- CuringHouse: shut off at (-3.5, 1.0, -0.0): 6.8 m2 of floor about (1.2, 0.8, 0.9) cannot be reached: tied sack (lime) leaves a way 0.5 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- FirstTomb: door cut off at (2.2, -1.5, 4.0): who comes through velothi/roof-0/in gets no farther than 21.4 m2: no way joins it to the way in. Cure: see what is shut off, or a flight that fails, near it; else it wants a stair or a path
- FirstTomb: shut off at (2.2, 1.7, 4.0): 20.4 m2 of floor about (-0.2, -0.6, 4.0) cannot be reached: ARGVsRockLoft leaves a way 0.1 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it
- HarnessHall: no way at (-1.6, -9.3, 2.0): 4.6 m2 of floor at (-1.5, -9.3, 2.0) are seen and no way leads to them. Cure: give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor
- HarnessHall: no way at (-0.5, -21.1, 1.9): 4.4 m2 of floor at (-0.5, -21.1, 1.9) are seen and no way leads to them. Cure: give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor
- HarnessHall: no way at (-1.5, -15.1, 2.4): 3.1 m2 of floor at (-1.5, -15.1, 2.4) are seen and no way leads to them. Cure: give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor
- SecondTomb: door cut off at (2.4, -1.6, 4.0): who comes through velothi/roof-1/in gets no farther than 25.8 m2: no way joins it to the way in. Cure: see what is shut off, or a flight that fails, near it; else it wants a stair or a path
- SecondTomb: shut off at (3.1, 1.8, 4.0): 23.9 m2 of floor about (-0.2, -0.7, 4.0) cannot be reached: ARGVsPilotLoft leaves a way 0.3 m wide; a body needs 0.59. Cure: make the way 0.9 m wide, or move what stands in it

### Blind inspection findings by space

AshWalk 14, BarredHall 8, CalfShed 14, CuringHouse 29, FarmHouse 7, FeedingPit 0, FirstTomb 18, Founders 11, HarnessHall 1, HighHome 1, SecondTomb 0, StoneBarn 5, ash-street 15, high-doors 6, netch-farm 33, sea-tombs 17, silk-courts 0. Numbers count reports by square, so one issue may appear several times. New pictures await a fresh comparison.

### Continue here

The table reports the last study comparisons. The new blind inspection also applies to the previously passed builds. Resolve its findings before accepting a space. A missing score on a square is excluded from the mean. Zero counts. Give each new render set to a fresh reader using tools/closeup.py steps 1 to 3. Preserve the square assignments in the same cut directory. Do not declare completion until all 17 have passed, the checks including handover are clean and the new export is verified.

Use the five-module rebuild below. A fresh checkout needs the full sheet build. For another material pass repaint the named maps before packing. Use the explorer at 2560 pixels for the last comparisons. In the sea scene use the lower water view and the seven shoal cameras. For Dralas use the first three approach views, the southern slope in mound and the bank and votive cameras. The comparison sheets and scores are tracked. The individual full-sized renders stay local.

```sh
python cities/show-velothi/inspect_views.py ash-street mound
python cities/show-velothi/inspect_views.py ash-street bank
python cities/show-velothi/inspect_views.py ash-street votive
python cities/show-velothi/inspect_views.py sea-tombs shoal
QUICK=1 SIZE=2560x1440 python cities/show-velothi/look.py work/drawings sea BarredHall --review shoal
python -m pytest -q tests/test_velothi*.py tests/test_explorer.py
python tools/solved.py check show-velothi
python kits/core/lite/cost.py show-velothi
python tools/handover.py check show-velothi
```

The lamp on the outer jamb left the gifts in darkness. The fire alone hid the ship. One bracket now lights both from the split. The earlier bank plants floated forward of the wall. The corrected roots meet the paving and the ivy follows each step. The dense repeated flowers cost too much across 25 squares. The last build thins the repeated locks. The lower roots now have folded side branches with trapped litter, the silk hangs on a cord and cinders run down in small trains. The gate remains on the east as required.

In the flooded hall, salt ribbons stood off the bracket and beads made a dotted waterline. The shared river stone now carries the wet band and the shelf has an eroded edge. Earlier trials stretched the grain near the turn and left a bright seam beside the dip. Inspect the coping from the door as well as at arm’s length. Quick renders can obscure the flood line. Reread the current scores before deciding the next change.

## 30 December 2026, after the change of builder

The old STOP note belongs to the earlier session. The later lead comment on PR 28 gives this lane to Codex. Read orders.md before continuing. The earlier handover is in git history.

The first complete assembly is High doors. The three comparisons in cities/show-velothi/progress/pairs belong to the street, the driver's house and the harness hall. There are twelve review views including four reverse angles in review.json. The captain's stair runs down to the shells and the burial chamber in one cell. The two landings, the street, the camp, house and hall are furnished. Only the kit's own models go into the export. Measured goods, furniture and plants remain references.

From the repository root, activate the environment printed by tools/codex_setup.sh. The following rebuild the first scene on its own in a fresh copy.

```sh
python cities/show-velothi/paint.py VsLeaf VsIvy VsBrine VsHide VsPlank VsPanel VsSilk VsMetal VsTrim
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

The fourth assembly is Crooked Causeway. Run rooms.py farm, then build.py street sea ash farm --clean. Explore netch-farm and add the crop views. Use the doorway on the left at dusk for the Vandrels’ house, the next on the right for the brine room. Take the stairs in the last dome to Saveri’s bed. The bare barn is under lock round the bend. The branch includes both a single selection by group and furnish_many for distinct inventories. It tests a hundred choices apiece for the two houses, ash street and the harness hall. Run thresholds.py farm to check that the slabs stop at each foundation and carry the arrivals. Run loft_walk.py on a built draft to sample the farm floors and check the stair reaches the bed. Run budget.py for each light contact and inventory.py for the export list. The field rows carry rice locations and the explorer uses grass there. Add the herd and its behaviour at the place.

The fifth assembly is Virtluush. Start on the reed path. Take the south gate, the east gate and then the north gate. Beyond the bronze door the landing is 6.6 m above the feeding floor. Follow the rings to the two empty cages, keeper offerings and the apprentice’s bed. The kit demonstrates one stretch. Build the four halls, cistern and vault for the actual place.

## Rebuild all five

Run these from the root after setup. For a single assembly pass its module name to rooms.py and thresholds.py. Keep the cumulative list for build.py to preserve the other models.

```sh
python cities/show-velothi/paint.py VsLeaf VsIvy VsBrine VsHide VsPlank VsPanel VsSilk VsMetal VsTrim
python cities/show-velothi/paint.py
python cities/show-velothi/rooms.py street sea ash farm silk
python cities/show-velothi/thresholds.py street sea ash farm silk
python cities/show-velothi/build.py street sea ash farm silk --clean
python cities/show-velothi/requirements.py
python cities/show-velothi/sets.py
python cities/show-velothi/check_goods.py
python cities/show-velothi/loft_walk.py
python cities/show-velothi/court_walk.py
python cities/show-velothi/pit_walk.py
python cities/show-velothi/budget.py
python cities/show-velothi/inventory.py
python tools/explore.py show-velothi --all --pictures --walk
python cities/show-velothi/inspect_views.py silk-courts web
```

Four scenes are marked for review in the original brief. Always pass --all for the owner's page so that Silk Courts and FeedingPit are included. The additional camera groups in order are north, tide, mound, crop and web. The paired right images show the actual kit in the explorer or the local room renderer. The water crew can take the six basin and shore records in water.json. The held furnishings, plants and goods remain measurement references. See viewer.md for the differences in preview. The lead handles merging into main.

All five assemblies cover the 51 requirements. The 17 reusable sets include single goods at an exact pose in room.held. Read their item once. The items list on that same row identifies the goods in the reusable set. Check takeable.json with `python tools/loose.py check show-velothi` and the placement links with `python -m pytest -q tests/test_velothi_sets.py`. The reader's terms describe the stand-ins. Each name and ID give what the player actually finds.

The first walkthrough cleared the twelve revised views of Virtluush. All 68 walkthrough readings are in draft/seen.json. The later study comparison is a separate check, still under way. For a new place start with the six outlines in kits/velothi-stone/USE.md and add the place-specific dressing in requirements.md. The export contains the kit’s own geometry and sheets. The lead can identify the corresponding source commit in its manifest.

## Review under the owner's new rule

Use the latest verdicts in studies/close, with the matching rows of studies/studies.json. Each of the 17 views needs both the whole and the mean of the counted squares at 95 or better. The earlier walkthrough and the original pairs alone cannot clear that check. Keep the original squares through revisions. The further groups in review.json include riders, porters, shoal, island, nets, coast and robbers. Each gives a closer view of the work behind another piece or below the edge of the main frame.

The new shared checker uses tools/loose.py during a build. The lane's own test of the placement of every goods row is now check_goods.py. Run both. The shelf's foot and board thickness now add up to its former elevation. Its head field gives the free space for the goods.

## Checkpoint on 01 January 2027 at 13:48 UTC

Silk Courts now reaches 95 whole and 95.82 detail. The pit reaches 96 and 95.08. Both also clear all sixteen per-view scores and have no wrong squares. The large tear now carries its own thick rim. A leaf on a broken rib appeared to hang clear of its branch, so the twigs turn away from the stone and a stalk reaches into each leaf. In the pit the wheel and drum have separate rims and pin heads and the hoops carry two courses of rivets. The new body check found 17 lines in other spaces. The next High Doors trial cleared the outside by letting the wall solids follow the door reveals and reducing the spread of the landing foot. There the remaining three reports coincide with the inaccessible tops of the three suspended riding shells. Check those against the room brief. Finish the remaining four scenes in turn with the new view levels, player check and comparisons.

17 of 17 last study readings reached 95 on both measures. All 126 tests passed. The point walks returned zero faults with the nonfinite subtraction warning in walked.py. The new player layout check reports 17 findings. The latest blind inspections cover 17 of 17 spaces. 16 of 16 views scored under the revised rule reached 95. Views without levels still require scoring. Repeat any comparison after correcting its findings.

There are 870 models, 137 far models and 38 textures. The heaviest block contains 400,982 triangles, 20 joined draws, 13 sheets and 4 lights across 25 squares. The heaviest scene view has 400,982 triangles. Four lights touch a model at most. No outdoor lamp casts a shadow.

### Refresh the owner's page

Run `bash cities/show-velothi/stage_review.sh` with the explorer dependencies. This stages a new copy under work, without replacing the previous review, your working tree or the owner's notes. The source comes from the latest export manifest, so a later source push cannot mix new placements with old models. The local committed explorer packs and draws all five scenes and walks their doors. Use the resulting work/explore/show-velothi directory with the stage's review.json and docs/identities/velothi/studies/studies.json. Carry the owner's notes forward by scene and room ID.

A partial checkout's Git alternates broke temporary imports, so the script clears the variable for take. Two simultaneous scenes hit a browser timeout on this CPU. One at a time passed all 28 door checks, produced all 40 pictures and indexed all 17 scores for 731c25aa. The latest verified pair is posted on PR 28. Keep it until the next pair verifies.
At 01:30 UTC source 5c780b69 and export 34e9ceac verified 775 files by hash, including 741 near and far models. During the clean review run two packers shared temporary prop textures. Sea Tombs read an incomplete PNG in props.sheets. Keep the all-scenes check for centres and pack each scene separately in stage_review.sh to avoid concurrent writes. No asset or score changed. See PR 28 for the new pair and clean rerun.