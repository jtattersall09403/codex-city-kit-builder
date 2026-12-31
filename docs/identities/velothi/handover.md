# Handover of the Velothi lane

## Current sitting, 31 December 2026 at 01:27 UTC

PR 28 remains open. Use the scores below and the actual comparisons in studies/close. The owner requested a review copy before all art passes. On export/show-velothi check made_at in manifest.json against the lane commit. The standard importer verified all 768 files of the earlier bdb19663 snapshot at export 66ba918d. Main is merged through ff6e8294. Read the lead comments and orders.md before the next scene. The owner stopped all further generation. Work from the 17 existing studies and draw the authored geometry.

| View | Whole | Mean | Counted | Verdict | Weakest area at last reading |
| --- | ---: | ---: | ---: | --- | --- |
| high-doors | 87 | 89.17 | 12 | short | C1 · Only the growth on masonry counts. The study has thick foliage breaking several joints and long tendrils over stained stone. Most joints here stay bare. |
| HighHome | 96 | 95.75 | 12 | equal | Keep the approved build. |
| HarnessHall | 95 | 95.42 | 12 | equal | Keep the approved build. |
| sea-tombs | 68 | 73.27 | 11 | short | B4 · The strip obscures the stone joints. The study layers flecked salt, green staining and orange colonies over visible wet masonry. |
| FirstTomb | 94 | 93.58 | 12 | short | C4 · The study's broken salt trails merge into moss at the joints. The same broad folded root shapes recur in a row with sharp gaps against clean paving. |
| SecondTomb | 95 | 95.75 | 12 | equal | Keep the approved build. |
| BarredHall | 95 | 95.33 | 12 | equal | Keep the approved build. |
| ash-street | 86 | 87.08 | 12 | short | C3 · Repeated wedges have steep dark faces and clean tops. The ash meets them abruptly with little fine grit or powder banked against their edges. |
| AshWalk | 95 | 95.82 | 11 | equal | Keep the approved build. |
| Founders | 95 | 95.50 | 12 | equal | Keep the approved build. |
| netch-farm | 63 | 64.08 | 12 | short | B2 · The study layers steps, tied fabric, angled supports and a jar around the landing. The approach here has little depth or shelter. |
| FarmHouse | 86 | 90.08 | 12 | short | B3 · The bail is nearly invisible edge on, so the chain appears to end inside the pot. The study has clearer suspension, rounded worn edges and raised trim around the hearth. |
| CalfShed | 80 | 82.08 | 12 | short | B3 · Study opening has much deeper rims and a worn sill integrated into irregular courses. The unbroken seam across the disc makes the ring look applied. |
| StoneBarn | 67 | 61.17 | 12 | short | C1 · Cannot see the plank construction, hardware or edge. |
| CuringHouse | 73 | 73.25 | 12 | short | C4 · Study weave has deeper ridges, with curled strips spilling across the rim and bindings around the leg. |
| silk-courts | 58 | 58.27 | 11 | short | B1 · The awning nearly disappears against the wall. It lacks the study’s legible folds, lashed supports and weight at the corners. |
| FeedingPit | 70 | 67.83 | 12 | short | A2 · Opaque streaks overwhelm the silk. The study resolves individual strands across gaps and rounded links all the way to the crown. |

### Continue here

Keep the passed builds. Revisit the remaining short rows scene by scene. A missing score on a square is excluded from the mean. Zero counts. Give each new render set to a fresh reader using tools/closeup.py steps 1 to 3. Preserve the square assignments in the same cut directory. Do not declare completion until all 17 have passed, the checks including handover are clean and the new export is verified.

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
python cities/show-velothi/paint.py VsLeaf VsIvy VsBrine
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
python cities/show-velothi/paint.py VsLeaf VsIvy VsBrine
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

## Checkpoint on 31 December 2026 at 01:27 UTC

CalfShed rose from 61 / 58 to 80 / 82.1. Eight views checked. Bound the roof, gate, troughs and stair, pegged the treads, bedded five round lights over the back wall and scattered broken stalks at the salt licks. Combined daylight to stay within four contacts and moved a camera out of the bed. The stretched panels still show hide seams and need deeper sills. Rib sockets at the crown are the next weakness. Shared sacks left intact. The previous curing house export verified all 768 files. The owner asked to stop for this sitting near the allowance limit and deliver every scene for review even where short. Reserved the remaining time for import and browser verification. See PR 28 for the matched hashes and results. No short study is signed off.

6 of 17 pass. All 120 tests pass. All walks returned zero faults with the nonfinite subtraction warning in walked.py. Only the 11 short readings block handover.

There are 631 models, 110 far models and 34 textures. Dralas reaches 246,550 triangles, 38 joined draws, 11 sheets and 7 lights across 25 squares. The heaviest standard view has 246,550 triangles. Four lights touch a model at most. No outdoor lamp casts a shadow.

### Refresh the owner's page

Run `bash cities/show-velothi/stage_review.sh` with the explorer dependencies. This stages a new copy under work, without replacing the previous review, your working tree or the owner's notes. The source comes from the latest export manifest, so a later source push cannot mix new placements with old models. The local committed explorer packs and draws all five scenes and walks their doors. Use the resulting work/explore/show-velothi directory with the stage's review.json and docs/identities/velothi/studies/studies.json. Carry the owner's notes forward by scene and room ID.

A partial checkout's Git alternates broke temporary imports, so the script clears the variable for take. Two simultaneous scenes hit a browser timeout on this CPU. One at a time passed all 28 door checks, produced all 40 pictures and indexed all 17 scores for 731c25aa. The latest verified pair is posted on PR 28. Keep it until the next pair verifies.
At 01:30 UTC source 5c780b69 and export 34e9ceac verified 775 files by hash, including 741 near and far models. During the clean review run two packers shared temporary prop textures. Sea Tombs read an incomplete PNG in props.sheets. Keep the all-scenes check for centres and pack each scene separately in stage_review.sh to avoid concurrent writes. No asset or score changed. See PR 28 for the new pair and clean rerun.
